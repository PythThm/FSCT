# server.py - authorized evidence receiver.
#
# Run:  python server.py   and choose from the menu:
#   1. Setup        One-time provisioning: user account (salted PBKDF2 hash +
#                   TOTP secret), AES-256 evidence key, self-signed TLS certificate.
#   2. Start (TLS)  A client must pass password + TOTP on the current connection
#                   before any evidence is accepted. Ctrl+C returns to the menu.
#   3. Start without TLS (lab exposure demonstration only)
#   0. Exit
#
# Protocol (each message is one length-prefixed frame, see common.py):
#   AUTH|<username>|<password>         -> OTP_REQUIRED | ACCESS_DENIED | ERROR|LOCKED|..
#   OTP|<6 digits>                     -> ACCESS_GRANTED | ACCESS_DENIED
#   EVIDENCE|<filename>|<sha256>|<blob> -> OK|<sha256 of stored file> | ERROR|<code>|..
#   EXIT                               -> OK|Goodbye
#   blob = nonce || AES-256-GCM ciphertext || tag, AAD = build_aad(user, filename, sha256)

import datetime
import hashlib
import hmac
import ipaddress
import json
import os
import re
import socket
import ssl
import tempfile
import threading
import time
from getpass import getpass

import pyotp
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import NameOID

from common import (BASE_DIR, CERT_FILE, CONFIG_DIR, ensure_config_dir, KEY_FILE, MAX_PREAUTH_FRAME,
                    MAX_EVIDENCE_FRAME, NONCE_BYTES, SERVER_HOST, SERVER_PORT,
                    ConnectionClosed, IdleTimeout, IntegrityError, KeyFileError,
                    ProtocolError, build_aad, decrypt, generate_key_file, load_key,
                    log_event, recv_frame, send_frame, sha256_bytes, sha256_file)

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------
USERS_FILE = os.path.join(CONFIG_DIR, "users.json")        # never committed
TLS_KEY_FILE = os.path.join(CONFIG_DIR, "server_tls.key")  # never committed
RECEIVED_DIR = os.path.join(BASE_DIR, "received")

PBKDF2_ITERATIONS = 600_000
SALT_BYTES = 16

MAX_CLIENTS = 4
PREAUTH_IDLE_TIMEOUT = 30      # silence allowed before login completes (frees slots held by scanners)
IDLE_TIMEOUT = 120             # silence allowed once authenticated
FRAME_TIMEOUT = 10             # seconds to finish a frame once it has started
HANDSHAKE_TIMEOUT = 10
MAX_PROTOCOL_ERRORS = 5        # consecutive bad requests before closing
MAX_CONNECTION_FAILURES = 3    # failed logins on one connection before closing
MAX_USER_FAILURES = 5          # failed logins per username within the window ...
USER_FAILURE_WINDOW = 300      # ... of this many seconds ...
LOCKOUT_SECONDS = 60           # ... lock the username for this long
MAX_INTEGRITY_FAILURES = 3     # rejected evidence uploads before closing

USERNAME_PATTERN = re.compile(r"[A-Za-z0-9_.\-]{1,32}")
OTP_PATTERN = re.compile(r"[0-9]{6}")
FILENAME_PATTERN = re.compile(r"[A-Za-z0-9_\-][A-Za-z0-9_.\-]{0,63}")
SHA256_PATTERN = re.compile(r"[0-9a-f]{64}")
MAX_PASSWORD = 128

# Session states
CONNECTED = "CONNECTED"
PASSWORD_VERIFIED = "PASSWORD_VERIFIED"
AUTHENTICATED = "AUTHENTICATED"

COMMANDS = {"AUTH", "OTP", "EVIDENCE", "EXIT"}
# Default-deny: the only commands each state may use.
ALLOWED = {
    CONNECTED: {"AUTH", "EXIT"},
    PASSWORD_VERIFIED: {"OTP", "AUTH", "EXIT"},
    AUTHENTICATED: {"EVIDENCE", "EXIT"},
}


# Builds a short fixed error reply: no stack traces, paths or echoed input.
def error(code, text):
    return f"ERROR|{code}|{text}"


# ---------------------------------------------------------------------------
# Password hashing and user store
# ---------------------------------------------------------------------------
# Salted PBKDF2-HMAC-SHA256 password hash.
def hash_password(password, salt, iterations=PBKDF2_ITERATIONS):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)


# Builds the stored record for a new user: random salt, password hash, TOTP secret.
def new_user_record(password):
    salt = os.urandom(SALT_BYTES)
    return {
        "salt": salt.hex(),
        "iterations": PBKDF2_ITERATIONS,
        "hash": hash_password(password, salt).hex(),
        "totp_secret": pyotp.random_base32(),
    }


# Read-only view of users.json, loaded once at startup.
class UserStore:

    def __init__(self, path=USERS_FILE):
        with open(path, encoding="utf-8") as handle:
            self._users = json.load(handle)["users"]

    def get(self, username):
        return self._users.get(username)


# Unknown usernames are hashed against this dummy salt so they take as long
# as real ones: response time does not reveal which usernames exist.
_DUMMY_SALT = os.urandom(SALT_BYTES)


# ---------------------------------------------------------------------------
# Shared (cross-connection) security state
# ---------------------------------------------------------------------------
# Counts failed logins per username and applies a temporary lockout.
# Kept in memory only, so restarting the server clears it.
class AttemptTracker:

    def __init__(self):
        self._lock = threading.Lock()
        self._failures = {}
        self._locked_until = {}

    def is_locked(self, username):
        with self._lock:
            return time.time() < self._locked_until.get(username, 0)

    # Records one failure; locks the username after MAX_USER_FAILURES within the window.
    def record_failure(self, username):
        now = time.time()
        with self._lock:
            recent = [t for t in self._failures.get(username, []) if now - t < USER_FAILURE_WINDOW]
            recent.append(now)
            if len(recent) >= MAX_USER_FAILURES:
                self._locked_until[username] = now + LOCKOUT_SECONDS
                recent = []
            self._failures[username] = recent

    def record_success(self, username):
        with self._lock:
            self._failures.pop(username, None)


# Accepts each TOTP time-step at most once per user, so a code cannot be reused.
class OtpReplayGuard:

    def __init__(self):
        self._lock = threading.Lock()
        self._last_step = {}

    def accept(self, username, step):
        with self._lock:
            if step <= self._last_step.get(username, -1):
                return False
            self._last_step[username] = step
            return True


# Remembers accepted GCM nonces so a resent (replayed) evidence frame is refused.
class NonceRegistry:

    def __init__(self):
        self._lock = threading.Lock()
        self._seen = set()

    def accept(self, nonce):
        with self._lock:
            if nonce in self._seen:
                return False
            self._seen.add(nonce)
            return True


# Returns the matching TOTP time-step, or None. Accepts the current 30 s step
# +/- 1 for clock drift; anything older is expired. Every step is compared in
# constant time with no early exit.
def check_totp(secret, code):
    totp = pyotp.TOTP(secret)
    current = totp.timecode(datetime.datetime.now())
    matched = None
    for step in (current - 1, current, current + 1):
        if hmac.compare_digest(totp.generate_otp(step), code):
            matched = step
    return matched


# ---------------------------------------------------------------------------
# Per-connection session
# ---------------------------------------------------------------------------
# State for ONE client connection; destroyed when the connection closes.
class Session:
    def __init__(self, shared, addr):
        self.shared = shared
        self.addr = addr
        self.state = CONNECTED
        self.username = None
        self.login_failures = 0
        self.integrity_failures = 0

    def log(self, event, outcome="-", username=None):
        log_event(event, outcome, self.addr, username or self.username)

    # Shared failure path for password and OTP checks. Returns (reply, close).
    def _login_failed(self, event, username, reset):
        self.shared.tracker.record_failure(username)
        self.login_failures += 1
        if reset:
            # A failed AUTH must not leave an earlier password success usable.
            self.state, self.username = CONNECTED, None
        self.log(event, "FAILURE", username)
        if self.login_failures >= MAX_CONNECTION_FAILURES:
            self.log("TOO_MANY_LOGIN_FAILURES", "CONNECTION_CLOSED", username)
            return "ACCESS_DENIED", True
        return "ACCESS_DENIED", False

    # Factor 1: verifies the password. Returns (reply, close).
    def handle_auth(self, username, password):
        if self.shared.tracker.is_locked(username):
            self.log("LOGIN_LOCKED", "REFUSED", username)
            return error("LOCKED", "Too many failures, try again later"), False

        record = self.shared.store.get(username)
        if record is not None:
            salt = bytes.fromhex(record["salt"])
            iterations = record["iterations"]
            stored = bytes.fromhex(record["hash"])
        else:
            salt, iterations, stored = _DUMMY_SALT, PBKDF2_ITERATIONS, b""
        candidate = hash_password(password, salt, iterations)
        if record is None or not hmac.compare_digest(candidate, stored):
            return self._login_failed("LOGIN_FAILED", username, reset=True)

        self.state, self.username = PASSWORD_VERIFIED, username
        self.log("PASSWORD_OK", "OTP_REQUIRED")
        return "OTP_REQUIRED", False

    # Factor 2: verifies the TOTP code. Only reachable from PASSWORD_VERIFIED.
    # Returns (reply, close).
    def handle_otp(self, code):
        record = self.shared.store.get(self.username)
        step = check_totp(record["totp_secret"], code)
        if step is None:
            return self._login_failed("OTP_FAILED", self.username, reset=False)
        if not self.shared.otp_guard.accept(self.username, step):
            return self._login_failed("OTP_REPLAY_REJECTED", self.username, reset=False)

        self.state = AUTHENTICATED
        self.shared.tracker.record_success(self.username)
        self.log("LOGIN_SUCCESS", "AUTHENTICATED")
        return "ACCESS_GRANTED", False

    # Shared rejection path for evidence; closes after MAX_INTEGRITY_FAILURES.
    def _evidence_rejected(self, event, code, text):
        self.integrity_failures += 1
        self.log(event, "REJECTED")
        close = self.integrity_failures >= MAX_INTEGRITY_FAILURES
        if close:
            self.log("TOO_MANY_REJECTED_UPLOADS", "CONNECTION_CLOSED")
        return error(code, text), close

    # Decrypts, verifies and stores evidence. Returns (reply, close).
    def handle_evidence(self, filename, claimed_sha, blob):
        self.log("EVIDENCE_RECEIVED", f"LEN_{len(blob)}")

        # 1. Authenticated decryption: wrong key or any modified byte fails here.
        aad = build_aad(self.username, filename, claimed_sha)
        try:
            plaintext = decrypt(self.shared.key, blob, aad)
        except IntegrityError:
            return self._evidence_rejected("EVIDENCE_TAMPERED", "INTEGRITY",
                                           "Evidence failed authentication")

        # 2. Replay: the same encrypted frame must not be accepted twice.
        if not self.shared.nonces.accept(blob[:NONCE_BYTES]):
            return self._evidence_rejected("EVIDENCE_REPLAY", "REPLAY", "Evidence already submitted")

        # 3. End-to-end integrity: plaintext must match the sender's extraction hash.
        actual_sha = sha256_bytes(plaintext)
        if not hmac.compare_digest(actual_sha, claimed_sha):
            return self._evidence_rejected("EVIDENCE_HASH_MISMATCH", "INTEGRITY",
                                           "Evidence hash mismatch")

        # 4. Store atomically, never replacing different existing evidence.
        try:
            stored_sha, status = store_evidence(filename, plaintext)
        except OSError as problem:
            self.log("EVIDENCE_STORE_FAILED", type(problem).__name__)
            return error("STORAGE", "Evidence could not be stored"), False
        if status == "CONFLICT":
            self.log("EVIDENCE_CONFLICT", "REFUSED")
            return error("EXISTS", "Different evidence with this name is already stored"), False

        self.log("EVIDENCE_STORED", f"{status}_SHA256_{stored_sha[:16]}")
        return f"OK|{stored_sha}", False


# ---------------------------------------------------------------------------
# Evidence storage
# ---------------------------------------------------------------------------
_store_lock = threading.Lock()


# Writes data to received/<filename> via a temp file + atomic rename, then
# re-hashes the file on disk. Returns (sha256 on disk, STORED|DUPLICATE|CONFLICT).
def store_evidence(filename, data):
    os.makedirs(RECEIVED_DIR, mode=0o700, exist_ok=True)
    path = os.path.join(RECEIVED_DIR, filename)
    expected = sha256_bytes(data)
    with _store_lock:
        if os.path.exists(path):
            existing = sha256_file(path)
            # Chain of custody: identical resend is fine, silent replacement is not.
            return existing, ("DUPLICATE" if existing == expected else "CONFLICT")
        fd, temp = tempfile.mkstemp(dir=RECEIVED_DIR, prefix=".incoming-")
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp, path)
        except BaseException:
            if os.path.exists(temp):
                os.remove(temp)
            raise
    return sha256_file(path), "STORED"


# ---------------------------------------------------------------------------
# Request dispatch
# ---------------------------------------------------------------------------
# Splits EVIDENCE|filename|sha256|blob and validates the fields.
# The blob is binary and may contain '|', so only the first 3 separators count.
def parse_evidence(payload):
    parts = payload.split(b"|", 3)
    if len(parts) != 4 or not parts[3]:
        return None
    try:
        filename, sha = parts[1].decode("ascii"), parts[2].decode("ascii")
    except UnicodeDecodeError:
        return None
    if not FILENAME_PATTERN.fullmatch(filename) or not SHA256_PATTERN.fullmatch(sha):
        return None
    return filename, sha, parts[3]


# Handles one frame. Returns (reply, close, is_protocol_error).
def process_request(session, payload):
    command = payload.split(b"|", 1)[0].decode("ascii", "replace")

    # 1. Exact allowlist match.
    if command not in COMMANDS:
        session.log("UNKNOWN_COMMAND", "REJECTED")
        return error("UNKNOWN_COMMAND", "Unknown command"), False, True

    # 2. Authorization gate BEFORE any field is parsed or any handler runs.
    if command not in ALLOWED[session.state]:
        session.log("UNAUTHORIZED_COMMAND", f"{command}_IN_{session.state}")
        if command == "OTP":
            return "ACCESS_DENIED", False, True
        return error("AUTH_REQUIRED", "Authentication required"), False, True

    if command == "EVIDENCE":
        parsed = parse_evidence(payload)
        if parsed is None:
            return error("FORMAT", "Invalid evidence request"), False, True
        reply, close = session.handle_evidence(*parsed)
        return reply, close, False

    # Remaining commands are text.
    try:
        text = payload.decode("utf-8")
    except UnicodeDecodeError:
        return error("FORMAT", "Invalid request"), False, True

    if command == "EXIT":
        if text not in ("EXIT", "EXIT|"):
            return error("FORMAT", "Invalid request"), False, True
        session.log("LOGOUT", "OK")
        return "OK|Goodbye", True, False

    if command == "AUTH":
        parts = text.split("|", 2)          # password may itself contain '|'
        if len(parts) != 3:
            return error("FORMAT", "Invalid request"), False, True
        username, password = parts[1], parts[2]
        if not USERNAME_PATTERN.fullmatch(username) or not 1 <= len(password) <= MAX_PASSWORD:
            return error("FORMAT", "Invalid request"), False, True
        reply, close = session.handle_auth(username, password)
        return reply, close, False

    if command == "OTP":
        parts = text.split("|", 1)
        if len(parts) != 2 or not OTP_PATTERN.fullmatch(parts[1]):
            return error("FORMAT", "Invalid request"), False, True
        reply, close = session.handle_otp(parts[1])
        return reply, close, False

    return error("SERVER", "Internal error"), True, False   # unreachable


# Runs one connection in its own thread: TLS handshake, then the request loop.
# All session state dies with the connection.
def handle_client(conn, addr, shared, tls_context):
    session = Session(shared, addr)
    protocol_errors = 0
    try:
        if tls_context is not None:
            conn.settimeout(HANDSHAKE_TIMEOUT)
            try:
                conn = tls_context.wrap_socket(conn, server_side=True)
            except (ssl.SSLError, OSError) as problem:
                # Plain-text clients and scanner probes end up here.
                session.log("TLS_HANDSHAKE_FAILED", type(problem).__name__)
                return
            session.log("CONNECT", conn.version())
        else:
            session.log("CONNECT", "PLAINTEXT_INSECURE")

        while True:
            # Limits depend on state: only an authenticated client may make the
            # server buffer a large (evidence-sized) frame or hold a slot for long.
            if session.state == AUTHENTICATED:
                limit, idle = MAX_EVIDENCE_FRAME, IDLE_TIMEOUT
            else:
                limit, idle = MAX_PREAUTH_FRAME, PREAUTH_IDLE_TIMEOUT
            try:
                payload = recv_frame(conn, idle, FRAME_TIMEOUT, max_size=limit)
            except IdleTimeout:
                session.log("IDLE_TIMEOUT", "CLOSED")
                break
            except ConnectionClosed:
                session.log("CLIENT_DISCONNECTED", "CLOSED")
                break
            except ProtocolError as problem:
                # INCOMPLETE_FRAME covers interrupted uploads: nothing was stored.
                session.log(problem.event, "CLOSED")
                break

            reply, close, is_error = process_request(session, payload)
            protocol_errors = protocol_errors + 1 if is_error else 0
            if protocol_errors >= MAX_PROTOCOL_ERRORS:
                session.log("TOO_MANY_ERRORS", "CLOSED")
                send_frame(conn, error("FORMAT", "Too many invalid requests"))
                break
            send_frame(conn, reply)
            if close:
                break
    except (ConnectionResetError, BrokenPipeError, ssl.SSLError):
        session.log("CLIENT_DISCONNECTED", "RESET")
    except Exception as problem:
        session.log("SERVER_ERROR", type(problem).__name__)
        try:
            send_frame(conn, error("SERVER", "Internal error"))
        except OSError:
            pass
    finally:
        conn.close()
        shared.slots.release()
        session.log("DISCONNECT", "SESSION_DESTROYED")


# State shared by all connections: users, key, lockouts, replay guards, slots.
class SharedState:
    def __init__(self, store, key):
        self.store = store
        self.key = key
        self.tracker = AttemptTracker()
        self.otp_guard = OtpReplayGuard()
        self.nonces = NonceRegistry()
        self.slots = threading.BoundedSemaphore(MAX_CLIENTS)


# Server TLS settings: TLS 1.2 or newer, using the self-signed certificate.
def make_tls_context():
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    context.load_cert_chain(CERT_FILE, TLS_KEY_FILE)
    return context


# Menu options 2/3: loads users, key and certificate, then accepts clients
# until Ctrl+C. Refuses to start if setup has not been done.
def cmd_run(insecure_no_tls=False):
    try:
        store = UserStore()
        key = load_key()
        tls_context = None if insecure_no_tls else make_tls_context()
    except (OSError, ValueError, KeyError, KeyFileError, ssl.SSLError) as problem:
        # Refuse to start half-configured: no users, no key, or no certificate.
        print(f"Error: server not provisioned ({type(problem).__name__}: {problem}).")
        print("Choose option 1 (Setup) first.")
        return 1

    if tls_context is None:
        print("WARNING: TLS disabled. Passwords and OTP codes cross the network in plain text.")
        print("         Evidence is still AES-GCM encrypted. Use only for the exposure demonstration.")

    shared = SharedState(store, key)
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    listener.bind((SERVER_HOST, SERVER_PORT))      # localhost only
    listener.listen(5)
    mode = "PLAINTEXT" if tls_context is None else "TLS"
    print(f"Evidence server listening on {SERVER_HOST}:{SERVER_PORT} ({mode}). Ctrl+C to stop.")
    log_event("SERVER_START", mode)

    try:
        while True:
            conn, addr = listener.accept()
            if not shared.slots.acquire(blocking=False):
                log_event("CONNECT", "REFUSED_SERVER_FULL", addr)
                conn.close()
                continue
            threading.Thread(target=handle_client, args=(conn, addr, shared, tls_context),
                             daemon=True).start()
    except KeyboardInterrupt:
        print("\nServer stopping.")
    finally:
        listener.close()
        log_event("SERVER_STOP", "-")
    return 0


# ---------------------------------------------------------------------------
# Setup (provisioning)
# ---------------------------------------------------------------------------
# Creates or replaces a file readable by the owner only (mode 600).
def write_private_file(path, data):
    ensure_config_dir()
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "wb") as handle:
        handle.write(data)
    os.chmod(path, 0o600)


# Creates a self-signed EC P-256 certificate for 127.0.0.1 / localhost,
# valid for 1 year. Returns its SHA-256 fingerprint.
def generate_tls_certificate():
    key = ec.generate_private_key(ec.SECP256R1())
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "FSCT8561 Evidence Server")])
    now = datetime.datetime.now(datetime.timezone.utc)
    cert = (
        x509.CertificateBuilder()
        .subject_name(name).issuer_name(name)
        .public_key(key.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(now - datetime.timedelta(minutes=5))
        .not_valid_after(now + datetime.timedelta(days=365))
        .add_extension(x509.SubjectAlternativeName([
            x509.DNSName("localhost"),
            x509.IPAddress(ipaddress.ip_address(SERVER_HOST)),
        ]), critical=False)
        .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
        .sign(key, hashes.SHA256())
    )
    write_private_file(TLS_KEY_FILE, key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption()))
    with open(CERT_FILE, "wb") as handle:
        handle.write(cert.public_bytes(serialization.Encoding.PEM))
    return cert.fingerprint(hashes.SHA256()).hex()


# Adds or replaces one user in users.json. Returns the new TOTP secret.
def create_user(username, password, path=USERS_FILE):
    users = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            users = json.load(handle).get("users", {})
    record = new_user_record(password)
    users[username] = record
    write_private_file(path, json.dumps({"users": users}, indent=2).encode("utf-8"))
    return record["totp_secret"]


def ask_yes(question):
    return input(f"{question} (y/N): ").strip().lower() == "y"


# Menu option 1: creates the user account, evidence key and TLS certificate.
def cmd_setup():
    print("=== Evidence server setup ===")

    # 1. User account
    if not os.path.exists(USERS_FILE) or ask_yes("users.json exists. Add or replace a user?"):
        username = input("Username (letters, digits, _ . -, max 32): ").strip()
        if not USERNAME_PATTERN.fullmatch(username):
            print("Error: invalid username.")
            return 1
        password = getpass(f"Password (max {MAX_PASSWORD} characters): ")
        if getpass("Repeat password: ") != password:
            print("Error: passwords do not match.")
            return 1
        # No minimum length (lab choice). Non-empty because the AUTH command
        # rejects empty passwords. The maximum bounds PBKDF2 work per attempt
        # and keeps the AUTH frame under the 1 KiB pre-authentication limit.
        if not 1 <= len(password) <= MAX_PASSWORD:
            print(f"Error: password must be 1-{MAX_PASSWORD} characters.")
            return 1
        secret = create_user(username, password)
        uri = pyotp.TOTP(secret).provisioning_uri(name=username, issuer_name="FSCT8561 Evidence")
        print("\nEnroll an authenticator app NOW (shown once, never logged):")
        print("  Secret key:", secret)
        print("  Setup URI :", uri)
        log_event("USER_PROVISIONED", "OK", username=username)

    # 2. Evidence encryption key
    if os.path.exists(KEY_FILE):
        print(f"\n{os.path.basename(KEY_FILE)} exists; keeping it.")
    else:
        generate_key_file()
        print(f"\nCreated {os.path.basename(KEY_FILE)} (AES-256, mode 600).")
        log_event("EVIDENCE_KEY_CREATED", "OK")

    # 3. TLS certificate
    if os.path.exists(CERT_FILE) and os.path.exists(TLS_KEY_FILE) \
            and not ask_yes("TLS certificate exists. Replace it?"):
        print("Keeping the existing TLS certificate.")
    else:
        fingerprint = generate_tls_certificate()
        print(f"Created {os.path.basename(CERT_FILE)} + {os.path.basename(TLS_KEY_FILE)}")
        print(f"  SHA-256 fingerprint: {fingerprint}")
        log_event("TLS_CERT_CREATED", "OK")

    print("\nOut-of-band distribution to the client (not over this channel):")
    print(f"  - config/{os.path.basename(KEY_FILE)}  (secret: copy securely, chmod 600)")
    print(f"  - config/{os.path.basename(CERT_FILE)}   (public: lets the client verify the server)")
    return 0


def provisioning_status():
    items = {"users.json": USERS_FILE, "evidence.key": KEY_FILE,
             "server.crt": CERT_FILE, "server_tls.key": TLS_KEY_FILE}
    return "config/: " + ", ".join(f"{name} {'OK' if os.path.exists(path) else 'MISSING'}"
                                   for name, path in items.items())


def menu():
    while True:
        print("\n=== Evidence Server ===")
        print(f"Listen: {SERVER_HOST}:{SERVER_PORT} | {provisioning_status()}")
        print("1. Setup (user, evidence key, TLS certificate)")
        print("2. Start server (TLS)")
        print("3. Start server WITHOUT TLS (lab exposure demo only)")
        print("0. Exit")
        choice = input("Choose: ").strip()

        if choice == "1":
            cmd_setup()
        elif choice == "2":
            cmd_run()
        elif choice == "3":
            if input("Credentials will cross the network in plain text. Type 'yes': ").strip() == "yes":
                cmd_run(insecure_no_tls=True)
        elif choice == "0":
            print("Goodbye.")
            return
        else:
            print("Please choose 0-3.")


def main():
    try:
        menu()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")


if __name__ == "__main__":
    main()
