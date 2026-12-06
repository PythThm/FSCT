# common.py - code shared by client.py and server.py.
#
# Sections:
#   1. Configuration      - host, port, file names, size limits
#   2. Security logging   - event log that never records secrets   (from Sentinel security_log.py)
#   3. Framing            - 4-byte length-prefixed binary frames   (from Sentinel protocol.py)
#   4. Hashing            - SHA-256 of files and bytes             (from Lab7 sha256_file)
#   5. Encryption         - AES-256-GCM with associated data       (Lab8 F3 recommendation)

import hashlib
import os
import re
import socket
import struct
import threading
from datetime import datetime

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

# ---------------------------------------------------------------------------
# 1. Configuration
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SERVER_HOST = "127.0.0.1"          # lab environment only
SERVER_PORT = int(os.environ.get("FSCT_EVIDENCE_PORT", "5050"))   
# Hosts the client may scan/connect to. Add an authorized target-VM IP here if used.
ALLOWED_TARGETS = ("127.0.0.1",)

# Folder layout (sub-folders are created on first use):
#   config/     users.json, evidence.key, server.crt, server_tls.key  (secrets, never committed)
#   logs/       client_events.log, security_events.log, discovery.log
#   extracted/  architect_manifesto.txt recovered by the client
#   received/   evidence stored by the server
CONFIG_DIR = os.path.join(BASE_DIR, "config")
LOG_DIR = os.path.join(BASE_DIR, "logs")
EXTRACTED_DIR = os.path.join(BASE_DIR, "extracted")

EVIDENCE_IMAGE = os.path.join(BASE_DIR, "evidence.png")
MANIFESTO_NAME = "architect_manifesto.txt"
KEY_FILE = os.path.join(CONFIG_DIR, "evidence.key")     # never committed
CERT_FILE = os.path.join(CONFIG_DIR, "server.crt")      # public TLS certificate, pinned by the client
CLIENT_LOG = os.path.join(LOG_DIR, "client_events.log")
SERVER_LOG = os.path.join(LOG_DIR, "security_events.log")


# Creates CONFIG_DIR (owner-only, it holds secrets) if missing.
def ensure_config_dir():
    os.makedirs(CONFIG_DIR, mode=0o700, exist_ok=True)

HEADER_SIZE = 4
MAX_PREAUTH_FRAME = 1024           # largest frame accepted before MFA succeeds
MAX_EVIDENCE_FRAME = 1024 * 1024   # largest frame accepted after MFA (encrypted evidence)
MAX_REPLY_FRAME = 64 * 1024        # largest server reply the client accepts


# ---------------------------------------------------------------------------
# 2. Security logging
#    Logged:     time, remote address, username, event name, outcome.
#    NEVER:      passwords, OTP codes, TOTP secrets, keys, evidence text.
# ---------------------------------------------------------------------------
_log_lock = threading.Lock()


# Strips characters that could forge extra log lines or columns.
def _clean(value, limit=64):
    if value is None or value == "":
        return "-"
    return re.sub(r"[^A-Za-z0-9_.:\-]", "?", str(value))[:limit]


def format_addr(addr):
    try:
        return f"{addr[0]}:{addr[1]}"
    except (TypeError, IndexError):
        return "-"


# Appends one line to the log file and echoes it to the console.
def log_event(event, outcome="-", addr=None, username=None, log_file=SERVER_LOG):
    line = " | ".join([
        datetime.now().isoformat(timespec="seconds"),
        format_addr(addr),
        _clean(username, 32),
        _clean(event),
        _clean(outcome, 128),
    ])
    try:
        os.makedirs(os.path.dirname(log_file), exist_ok=True)
        with _log_lock, open(log_file, "a", encoding="utf-8") as handle:
            handle.write(line + "\n")
    except OSError:
        pass  # logging must never crash the program
    print("[LOG]", line)


# ---------------------------------------------------------------------------
# 3. Framing: [4-byte big-endian length][payload bytes]
#    TCP is a byte stream, so one send() may arrive as several recv() chunks
#    (or several sends as one). The length prefix tells the receiver exactly
#    where each message ends.
# ---------------------------------------------------------------------------
# Raised when the peer breaks the framing rules (bad length, incomplete frame).
# `event` is the name written to the security log.
class ProtocolError(Exception):

    def __init__(self, message, event="MALFORMED_FRAME"):
        super().__init__(message)
        self.event = event


# Raised when no new frame starts within the idle timeout.
class IdleTimeout(Exception):
    pass


# Raised when the peer closes the connection cleanly between frames.
class ConnectionClosed(Exception):
    pass


# Reads exactly `size` bytes, looping because recv() may return less.
# Raises ConnectionClosed if the peer disconnects first.
def _recv_exact(sock, size):
    chunks = []
    remaining = size
    while remaining > 0:
        chunk = sock.recv(min(remaining, 65536))
        if not chunk:
            raise ConnectionClosed()
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


# Sends bytes (or str, encoded as UTF-8) as one length-prefixed frame.
def send_frame(sock, payload, max_size=MAX_EVIDENCE_FRAME):
    if isinstance(payload, str):
        payload = payload.encode("utf-8")
    if not payload or len(payload) > max_size:
        raise ProtocolError("Frame empty or too large to send", "FRAME_TOO_LARGE")
    sock.sendall(struct.pack(">I", len(payload)) + payload)


# Receives one complete frame and returns its payload bytes.
#   idle_timeout:  wait for the first byte of a new frame.
#   frame_timeout: time allowed for the rest of the frame once it has started,
#                  so a half-sent frame cannot hold the connection open forever.
#   max_size:      oversized length headers are rejected BEFORE reading the body,
#                  so the peer cannot make us allocate a huge buffer.
def recv_frame(sock, idle_timeout, frame_timeout=10.0, max_size=MAX_PREAUTH_FRAME):
    sock.settimeout(idle_timeout)
    try:
        first = _recv_exact(sock, 1)
    except socket.timeout:
        raise IdleTimeout()

    sock.settimeout(frame_timeout)
    try:
        header = first + _recv_exact(sock, HEADER_SIZE - 1)
        (length,) = struct.unpack(">I", header)
        if length == 0 or length > max_size:
            raise ProtocolError("Invalid frame length", "MALFORMED_FRAME")
        return _recv_exact(sock, length)
    except socket.timeout:
        raise ProtocolError("Frame not completed in time", "INCOMPLETE_FRAME")
    except ConnectionClosed:
        # Closed after the frame started: data was lost in transit.
        raise ProtocolError("Connection dropped mid-frame", "INCOMPLETE_FRAME")


# ---------------------------------------------------------------------------
# 4. Hashing
# ---------------------------------------------------------------------------
def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


# SHA-256 of a file's exact bytes, read in chunks.
def sha256_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(65536), b""):
            digest.update(block)
    return digest.hexdigest()


# ---------------------------------------------------------------------------
# 5. Encryption: AES-256-GCM
#    Blob format: nonce (12 bytes) || ciphertext || tag (16 bytes)
#    The associated data (AAD) is authenticated but not encrypted. It binds
#    the ciphertext to the sender, file name and plaintext hash, so a blob
#    cannot be re-labelled or replayed under different metadata.
# ---------------------------------------------------------------------------
KEY_BYTES = 32       # AES-256
NONCE_BYTES = 12     # 96-bit nonce, the GCM standard size
TAG_BYTES = 16
AAD_PREFIX = b"FSCT8561-EVIDENCE-v1"


# Raised when decryption fails: wrong key, or the ciphertext/AAD was modified.
class IntegrityError(Exception):
    pass


# Raised when the key file is missing, malformed or unsafe.
class KeyFileError(Exception):
    pass


# Creates a new random AES-256 key as hex text, readable by the owner only.
def generate_key_file(path=KEY_FILE):
    key = AESGCM.generate_key(bit_length=256)
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    # O_EXCL: never silently overwrite an existing key.
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w", encoding="ascii") as handle:
        handle.write(key.hex() + "\n")
    return path


# Reads and validates the shared AES-256 key (64 hex characters).
# Warns if other users can read the key file.
def load_key(path=KEY_FILE):
    try:
        with open(path, encoding="ascii") as handle:
            text = handle.read().strip()
    except (OSError, UnicodeDecodeError) as problem:
        raise KeyFileError(f"cannot read key file ({type(problem).__name__})")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", text):
        raise KeyFileError("key file must contain exactly 64 hex characters")
    if os.name == "posix" and os.stat(path).st_mode & 0o077:
        print(f"Warning: {os.path.basename(path)} is readable by other users; run chmod 600.")
    return bytes.fromhex(text)


# Builds the associated data (authenticated, not encrypted) for an evidence blob.
# Client and server must build it identically or decryption fails.
def build_aad(username, filename, plaintext_sha256):
    return b"|".join([AAD_PREFIX, username.encode("utf-8"),
                      filename.encode("utf-8"), plaintext_sha256.encode("ascii")])


# Encrypts with AES-256-GCM and returns nonce || ciphertext || tag.
# A fresh random nonce is used on every call.
def encrypt(key, plaintext, aad):
    nonce = os.urandom(NONCE_BYTES)
    return nonce + AESGCM(key).encrypt(nonce, plaintext, aad)


# Decrypts nonce || ciphertext || tag and returns the plaintext.
# Raises IntegrityError if the key is wrong or anything was altered.
def decrypt(key, blob, aad):
    if len(blob) < NONCE_BYTES + TAG_BYTES:
        raise IntegrityError("ciphertext too short")
    nonce, body = blob[:NONCE_BYTES], blob[NONCE_BYTES:]
    try:
        return AESGCM(key).decrypt(nonce, body, aad)
    except InvalidTag:
        raise IntegrityError("authentication tag check failed")
