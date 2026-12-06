# client.py - investigator side of the evidence recovery system.
#
# Run:  python client.py   and choose from the menu:
#   1. Scan the target          nmap service discovery + TLS check -> discovery.log
#   2. Extract the manifesto    recover the hidden message from an image (read-only)
#   3. Send evidence            TLS + password + TOTP, AES-GCM upload, hash confirmation
#   4. Run full pipeline        1 -> 2 -> 3, stopping at the first failure
#   5. Toggle TLS               lab exposure demonstration only
#   0. Exit

import itertools
import os
import re
import socket
import ssl
from dataclasses import dataclass, field
from datetime import datetime
from getpass import getpass

from PIL import ExifTags, Image, UnidentifiedImageError

from common import (ALLOWED_TARGETS, CERT_FILE, CLIENT_LOG, EVIDENCE_IMAGE, EXTRACTED_DIR, LOG_DIR,
                    MANIFESTO_NAME, MAX_REPLY_FRAME, SERVER_HOST, SERVER_PORT,
                    ConnectionClosed, IdleTimeout, KeyFileError, ProtocolError, build_aad,
                    encrypt, load_key, log_event, recv_frame, send_frame, sha256_bytes,
                    sha256_file)

try:
    import stepic          # Lab7 library; used as an independent second decoder
except ImportError:
    stepic = None

try:
    import nmap            # python-nmap (needs the nmap binary installed)
except ImportError:
    nmap = None

# ---------------------------------------------------------------------------
# Settings
# ---------------------------------------------------------------------------
SIGNATURE = b"The Architect"            # investigative clue: marks the end of the manifesto
CLOSING_CHARS = b"\"' \t\r\n.!"         # quote / whitespace allowed after the signature
MAX_MESSAGE_BYTES = 64 * 1024           # stop decoding after this many bytes
LOSSLESS_FORMATS = {"PNG", "BMP", "TIFF"}   # LSB data does not survive JPEG compression
Image.MAX_IMAGE_PIXELS = 50_000_000     # refuse decompression bombs

DISCOVERY_LOG = os.path.join(LOG_DIR, "discovery.log")
DEFAULT_SCAN_RANGE = (5040, 5060)
MAX_SCAN_PORTS = 1000
NMAP_ARGUMENTS = "-sT -sV"              # TCP connect scan + service/version detection
SCAN_TIMEOUT = 180

CONNECT_TIMEOUT = 5
RESPONSE_TIMEOUT = 30
USERNAME_PATTERN = re.compile(r"[A-Za-z0-9_.\-]{1,32}")
OTP_PATTERN = re.compile(r"[0-9]{6}")
MAX_PASSWORD = 128


def log(event, outcome="-", addr=None, username=None):
    log_event(event, outcome, addr, username, log_file=CLIENT_LOG)


# What the client has learned so far in this run.
@dataclass
class ClientState:
    host: str = SERVER_HOST
    port: int = SERVER_PORT
    service_verified: bool = False      # set by the scan / readiness check
    use_tls: bool = True
    manifesto: bytes = b""              # exact recovered bytes
    manifesto_sha256: str = ""
    manifesto_path: str = ""


# ===========================================================================
# 1. Evidence recovery
# ===========================================================================
# Raised when the image cannot be analysed at all (missing, unreadable, unsupported).
class ExtractionError(Exception):
    pass


# Everything the extraction found, used for the printed report.
@dataclass
class ExtractionResult:
    recovered: bool = False
    message: bytes = b""
    reason: str = ""
    image_sha256_before: str = ""
    image_sha256_after: str = ""
    manifesto_sha256: str = ""
    signature_offset: int = -1
    stop_flag_found: bool = False
    decoders: dict = field(default_factory=dict)    # decoder name -> raw bytes (or None)
    metadata: dict = field(default_factory=dict)    # field name -> short description
    notes: list = field(default_factory=list)


# Lab6 triage: lists EXIF / PNG text / XMP fields that could carry a message.
def inspect_metadata(img):
    found = {}
    for tag_id, value in img.getexif().items():
        name = ExifTags.TAGS.get(tag_id, tag_id)
        found[f"EXIF:{name}"] = f"{len(str(value))} chars"
    for key, value in img.info.items():
        if isinstance(value, (bytes, str)):
            found[f"INFO:{key}"] = f"{len(value)} bytes"
        else:
            found[f"INFO:{key}"] = type(value).__name__
    return found


# Hand-written decoder. Returns (raw bytes, stop_flag_found).
# The evidence uses the stepic layout: each hidden byte occupies 3 pixels
# (9 RGB values). The LSBs of values 1-8 are the byte (most significant bit
# first); the LSB of value 9 is a stop flag (0 = more data, 1 = last byte).
def decode_parity(rgb_bytes, max_bytes=MAX_MESSAGE_BYTES):
    out = bytearray()
    for start in range(0, len(rgb_bytes) - 8, 9):
        group = rgb_bytes[start:start + 9]
        value = 0
        for channel in group[:8]:
            value = (value << 1) | (channel & 1)
        out.append(value)
        if group[8] & 1:
            return bytes(out), True
        if len(out) >= max_bytes:
            break
    return bytes(out), False


# Library decoder (Lab7). Returns raw bytes, or None if stepic is not
# installed or no stop flag was found.
def decode_stepic(img, max_bytes=MAX_MESSAGE_BYTES):
    if stepic is None:
        return None
    raw = img.tobytes()
    pixels = zip(raw[0::3], raw[1::3], raw[2::3])   # (R, G, B) tuples, row by row
    chars = stepic.decode_imdata(pixels)
    try:
        text = "".join(itertools.islice(chars, max_bytes))
    except RuntimeError:
        # stepic's generator raises StopIteration internally when the image runs
        # out of pixels; Python turns that into RuntimeError. No stop flag found.
        return None
    # stepic yields chr(byte) for each byte, so latin-1 maps it back 1:1.
    return text.encode("latin-1")


# Checks decoded bytes for a complete manifesto. Returns (message, offset, reason);
# message is None when invalid. The manifesto ends at the signature plus any
# closing quote/whitespace.
def locate_manifesto(raw):
    offset = raw.find(SIGNATURE)
    if offset < 0:
        return None, -1, "signature 'The Architect' not found in decoded data"

    end = offset + len(SIGNATURE)
    while end < len(raw) and raw[end] in CLOSING_CHARS:
        end += 1
    message = raw[:end]

    try:
        text = message.decode("utf-8")
    except UnicodeDecodeError:
        return None, offset, "decoded data before the signature is not valid UTF-8 text"
    if not all(ch.isprintable() or ch in "\r\n\t" for ch in text):
        return None, offset, "decoded data contains non-printable characters"
    return message, offset, ""


# Analyses an image read-only and returns an ExtractionResult.
# Raises ExtractionError if the file cannot be analysed at all.
def extract_manifesto(image_path):
    result = ExtractionResult()
    if not os.path.isfile(image_path):
        raise ExtractionError("image file not found")

    result.image_sha256_before = sha256_file(image_path)
    try:
        with Image.open(image_path) as img:
            if img.format not in LOSSLESS_FORMATS:
                raise ExtractionError(f"unsupported format {img.format}; LSB data needs a lossless image")
            result.metadata = inspect_metadata(img)
            rgb = img.convert("RGB")      # in-memory copy; the file itself is never written
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as problem:
        raise ExtractionError(f"cannot read image ({type(problem).__name__})")

    manual, result.stop_flag_found = decode_parity(rgb.tobytes())
    library = decode_stepic(rgb)
    result.decoders = {"manual-parity": manual, "stepic": library}

    if library is None:
        result.notes.append("stepic unavailable or found no stop flag; manual decoder only")
    elif library != manual:
        result.reason = "the two decoders disagree; result not trusted"
        result.image_sha256_after = sha256_file(image_path)
        return result

    message, result.signature_offset, reason = locate_manifesto(manual)
    if message is None:
        result.reason = reason
    elif not result.stop_flag_found:
        result.reason = "signature found but no stop flag; message may be truncated"
    else:
        result.recovered = True
        result.message = message
        result.manifesto_sha256 = sha256_bytes(message)
        trailing = len(manual) - len(message)
        if trailing:
            result.notes.append(f"{trailing} byte(s) after the signature were excluded")

    # Evidence preservation: the image must be byte-for-byte unchanged.
    result.image_sha256_after = sha256_file(image_path)
    return result


# Writes the exact recovered bytes atomically, then verifies them on disk.
def save_manifesto(message, out_dir, image_path):
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, MANIFESTO_NAME)
    if os.path.realpath(path) == os.path.realpath(image_path):
        raise ExtractionError("output path would overwrite the original image")
    temp = path + ".tmp"
    with open(temp, "wb") as handle:     # binary: no newline translation
        handle.write(message)
    os.replace(temp, path)
    if sha256_file(path) != sha256_bytes(message):
        raise ExtractionError("saved manifesto does not match the recovered bytes")
    return path


# Menu option 2. Returns True when a manifesto was recovered and saved.
def do_extract(state, image_path=EVIDENCE_IMAGE, out_dir=EXTRACTED_DIR):
    image_path = os.path.abspath(image_path)
    print(f"\n[*] Evidence image: {image_path}")
    try:
        result = extract_manifesto(image_path)
    except ExtractionError as problem:
        print(f"[!] Extraction failed: {problem}")
        log("EXTRACT_FAILED", "ERROR")
        return False

    print(f"[*] Image SHA-256 before: {result.image_sha256_before}")
    print(f"[*] Metadata fields:      {', '.join(result.metadata) or 'none'}")
    for name, raw in result.decoders.items():
        print(f"[*] Decoder {name:<14} {'n/a' if raw is None else f'{len(raw)} bytes'}")
    for note in result.notes:
        print(f"[i] {note}")

    preserved = result.image_sha256_before == result.image_sha256_after
    print(f"[*] Image SHA-256 after:  {result.image_sha256_after}")
    print(f"[*] Original preserved:   {'YES' if preserved else 'NO'}")
    if not preserved:
        print("[!] The image changed during analysis; evidence integrity lost.")
        log("EVIDENCE_IMAGE_MODIFIED", "ERROR")
        return False

    if not result.recovered:
        print(f"[-] No valid manifesto: {result.reason}")
        log("EXTRACT_NO_MANIFESTO", "NOT_FOUND")
        return False

    try:
        path = save_manifesto(result.message, out_dir, image_path)
    except (ExtractionError, OSError) as problem:
        print(f"[!] Could not save manifesto: {problem}")
        log("EXTRACT_SAVE_FAILED", "ERROR")
        return False

    state.manifesto = result.message
    state.manifesto_sha256 = result.manifesto_sha256
    state.manifesto_path = path

    print(f"[+] Signature at byte {result.signature_offset}; stop flag present")
    print(f"[+] Manifesto: {len(result.message)} bytes -> {path}")
    print(f"[+] Manifesto SHA-256:    {result.manifesto_sha256}")
    print("-" * 70)
    print(result.message.decode("utf-8"))
    print("-" * 70)
    # Hash and length only; the evidence text itself is not written to the log.
    log("EXTRACT_SUCCESS", f"LEN_{len(result.message)}_SHA256_{result.manifesto_sha256[:16]}")
    return True


# ===========================================================================
# 2. Network discovery and readiness
# ===========================================================================
# Trusts ONLY the server's own certificate (pinned), TLS 1.2 or newer.
def make_tls_context():
    context = ssl.create_default_context(cafile=CERT_FILE)
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    return context


# TCP connect, plus the TLS handshake when TLS is on.
# Raises OSError / ssl errors to the caller.
def open_connection(state):
    sock = socket.create_connection((state.host, state.port), timeout=CONNECT_TIMEOUT)
    if not state.use_tls:
        return sock
    try:
        return make_tls_context().wrap_socket(sock, server_hostname=state.host)
    except BaseException:
        sock.close()
        raise


# Readiness check on one port: TCP reachable and the TLS certificate matches
# the pinned server.crt. Returns (available, detail).
def check_service(state, port=None):
    probe = ClientState(host=state.host, port=port or state.port, use_tls=state.use_tls)
    try:
        conn = open_connection(probe)
    except (ConnectionRefusedError, socket.timeout, TimeoutError):
        return False, "unavailable (connection refused or timed out)"
    except ssl.SSLCertVerificationError:
        return False, "open, but the certificate does NOT match server.crt (wrong service or impostor)"
    except (ssl.SSLError, ConnectionResetError) as problem:
        return False, f"open, but not the evidence service ({type(problem).__name__})"
    except FileNotFoundError:
        return False, "config/server.crt not found; copy it from the server first"
    except OSError as problem:
        return False, f"unreachable ({type(problem).__name__})"
    detail = conn.version() if state.use_tls else "plaintext (TLS disabled)"
    conn.close()
    return True, f"evidence service ready ({detail})"


# Asks for a port range and validates it (1-65535, start <= end, max 1000 ports).
def ask_port_range():
    default = f"{DEFAULT_SCAN_RANGE[0]}-{DEFAULT_SCAN_RANGE[1]}"
    text = input(f"Port range to scan [{default}]: ").strip() or default
    match = re.fullmatch(r"(\d{1,5})(?:-(\d{1,5}))?", text)
    if not match:
        raise ValueError("use the form 5040-5060 or a single port")
    start = int(match.group(1))
    end = int(match.group(2) or start)
    if not (1 <= start <= 65535 and 1 <= end <= 65535):
        raise ValueError("ports must be between 1 and 65535")
    if start > end:
        raise ValueError("start port must be less than or equal to end port")
    if end - start + 1 > MAX_SCAN_PORTS:
        raise ValueError(f"at most {MAX_SCAN_PORTS} ports per scan")
    return start, end


def write_discovery_log(lines):
    os.makedirs(LOG_DIR, exist_ok=True)
    with open(DISCOVERY_LOG, "a", encoding="utf-8") as handle:
        for line in lines:
            handle.write(line + "\n")


# Menu option 1: nmap scan, then a TLS check of each open port.
# Returns True when the evidence service was found and verified.
def do_scan(state, port_range=None):
    if state.host not in ALLOWED_TARGETS:
        print(f"[!] {state.host} is not an authorized target.")
        return False
    if nmap is None:
        print("[!] python-nmap is not installed (pip install python-nmap).")
        return False
    try:
        start, end = port_range or ask_port_range()
    except ValueError as problem:
        print(f"[!] Invalid range: {problem}")
        return False

    print(f"\n[*] Scanning {state.host} ports {start}-{end} ({NMAP_ARGUMENTS}) ...")
    stamp = datetime.now().isoformat(timespec="seconds")
    try:
        scanner = nmap.PortScanner()
        scanner.scan(state.host, f"{start}-{end}", arguments=NMAP_ARGUMENTS, timeout=SCAN_TIMEOUT)
    except Exception as problem:     # nmap missing, timeout, permission ...
        print(f"[!] Scan failed: {type(problem).__name__}: {problem}")
        log("SCAN_FAILED", type(problem).__name__, (state.host, 0))
        return False

    ports = scanner[state.host].get("tcp", {}) if state.host in scanner.all_hosts() else {}
    open_ports = {p: info for p, info in ports.items() if info.get("state") == "open"}
    entries = [f"=== {stamp} scan {state.host} {start}-{end} args='{NMAP_ARGUMENTS}' ==="]

    if not open_ports:
        print("[-] No open ports in range.")
    for port, info in sorted(open_ports.items()):
        service = info.get("name") or "unknown"
        product = " ".join(x for x in (info.get("product"), info.get("version")) if x) or "-"
        print(f"    {port}/tcp open  service={service}  product/version={product}")
        entries.append(f"{state.host}:{port}/tcp open service={service} version={product}")

    # Nmap only sees "a TLS service"; the pinned certificate proves it is ours.
    found = None
    for port in sorted(open_ports):
        ok, detail = check_service(state, port)
        print(f"    {port}: {detail}")
        entries.append(f"{state.host}:{port} readiness: {detail}")
        if ok and found is None:
            found = port

    if found is None:
        print(f"[-] Evidence service NOT available on {state.host}:{start}-{end}. Sending is disabled.")
        entries.append("RESULT: evidence service unavailable")
        state.service_verified = False
        log("SCAN_COMPLETE", "SERVICE_UNAVAILABLE", (state.host, 0))
    else:
        state.port, state.service_verified = found, True
        print(f"[+] Evidence service verified on {state.host}:{found}; client configured to use it.")
        entries.append(f"RESULT: evidence service at {state.host}:{found}")
        log("SCAN_COMPLETE", f"SERVICE_FOUND_{found}", (state.host, found))
    write_discovery_log(entries)
    print(f"[*] Findings appended to {os.path.basename(DISCOVERY_LOG)}")
    return found is not None


# ===========================================================================
# 3. Authentication and evidence delivery
# ===========================================================================
def request(conn, payload):
    send_frame(conn, payload)
    return recv_frame(conn, RESPONSE_TIMEOUT, max_size=MAX_REPLY_FRAME).decode("utf-8", "replace")


# Password, then TOTP. Returns the username on success, else None.
def login(conn):
    while True:
        username = input("Username: ").strip()
        if not USERNAME_PATTERN.fullmatch(username):
            print("Username must be 1-32 letters, digits, '_', '.' or '-'.")
            continue
        password = getpass("Password: ")          # not echoed, never printed or logged
        if not 1 <= len(password) <= MAX_PASSWORD:
            print(f"Password must be 1-{MAX_PASSWORD} characters.")
            continue
        reply = request(conn, f"AUTH|{username}|{password}")
        del password

        if reply == "OTP_REQUIRED":
            code = input("6-digit authenticator code: ").strip()
            if not OTP_PATTERN.fullmatch(code):
                print("The code must be exactly six digits.")
                continue
            reply = request(conn, f"OTP|{code}")
            if reply == "ACCESS_GRANTED":
                print("[+] Authenticated (password + TOTP).")
                return username
        if reply == "ACCESS_DENIED":
            print("[-] Authentication failed.")
            continue
        if reply.startswith("ERROR|"):
            print("[-] Server:", reply.split("|", 2)[-1])
            if "LOCKED" in reply:
                return None
            continue
        print("[-] Unexpected reply from server.")
        return None


# Menu option 3. Returns True only when delivery is confirmed by matching hashes.
def do_send(state):
    # Evidence must exist, and the saved file must still match what was extracted.
    if not state.manifesto:
        print("[*] No evidence extracted yet in this session; extracting first.")
        if not do_extract(state):
            return False
    if sha256_file(state.manifesto_path) != state.manifesto_sha256:
        print("[!] architect_manifesto.txt changed since extraction; refusing to send.")
        log("EVIDENCE_FILE_CHANGED", "SEND_ABORTED")
        return False

    try:
        key = load_key()
    except KeyFileError as problem:
        print(f"[!] Evidence key problem: {problem}")
        return False

    if not state.use_tls:
        print("[!] WARNING: TLS is OFF. Password and OTP will cross the network in plain text.")

    print(f"\n[*] Connecting to {state.host}:{state.port} ...")
    ok, detail = check_service(state) if not state.service_verified else (True, "")
    if not ok:
        print(f"[-] Server {detail}. Evidence NOT sent.")
        log("SEND_ABORTED", "SERVICE_UNAVAILABLE", (state.host, state.port))
        return False
    try:
        conn = open_connection(state)
    except (OSError, ssl.SSLError) as problem:
        print(f"[-] Cannot connect ({type(problem).__name__}). Evidence NOT sent.")
        state.service_verified = False
        log("SEND_ABORTED", type(problem).__name__, (state.host, state.port))
        return False

    addr = (state.host, state.port)
    delivered = False
    try:
        username = login(conn)
        if username is None:
            print("[-] Not authenticated. Evidence NOT sent.")
            return False

        aad = build_aad(username, MANIFESTO_NAME, state.manifesto_sha256)
        blob = encrypt(key, state.manifesto, aad)
        frame = b"|".join([b"EVIDENCE", MANIFESTO_NAME.encode(), state.manifesto_sha256.encode(), blob])
        print(f"[*] Sending {len(blob)} encrypted bytes (AES-256-GCM) ...")
        reply = request(conn, frame)

        if reply.startswith("OK|"):
            server_sha = reply.split("|", 1)[1]
            if server_sha == state.manifesto_sha256:
                delivered = True
                print("[+] DELIVERED AND VERIFIED")
                print(f"    local  SHA-256: {state.manifesto_sha256}")
                print(f"    server SHA-256: {server_sha}")
                log("EVIDENCE_DELIVERED", f"SHA256_{server_sha[:16]}", addr, username)
            else:
                print("[!] Server stored evidence with a DIFFERENT hash. Delivery not verified.")
                log("EVIDENCE_HASH_MISMATCH", "NOT_VERIFIED", addr, username)
        else:
            print("[-] Server rejected the evidence:", reply.split("|", 2)[-1])
            log("EVIDENCE_REJECTED", reply.split("|", 2)[1] if "|" in reply else "-", addr, username)

        try:
            request(conn, "EXIT")
        except (OSError, ConnectionClosed, ProtocolError, IdleTimeout):
            pass
    except (ConnectionClosed, ProtocolError, IdleTimeout, OSError, ssl.SSLError) as problem:
        # Interrupted or timed-out: never claim success without the server's hash.
        print(f"[-] Connection lost ({type(problem).__name__}). Delivery NOT confirmed.")
        log("SEND_INTERRUPTED", type(problem).__name__, addr)
        state.service_verified = False
    finally:
        conn.close()
    return delivered


# ===========================================================================
# Menu
# ===========================================================================
# Menu option 4: scan -> extract -> send, stopping at the first failure.
def do_pipeline(state):
    print("\n=== Full pipeline: scan -> extract -> send ===")
    if not do_scan(state):
        print("[-] Pipeline stopped at discovery.")
        return
    if not do_extract(state):
        print("[-] Pipeline stopped at evidence recovery.")
        return
    if do_send(state):
        print("\n[+] Pipeline complete: evidence recovered, protected, delivered and verified.")
    else:
        print("[-] Pipeline stopped at delivery.")


def menu():
    state = ClientState()
    while True:
        status = "verified" if state.service_verified else "not verified"
        evidence = f"{len(state.manifesto)} bytes" if state.manifesto else "not extracted"
        print("\n=== Evidence Recovery Client ===")
        print(f"Target: {state.host}:{state.port} ({status}) | TLS: {'ON' if state.use_tls else 'OFF'}"
              f" | Evidence: {evidence}")
        print("1. Scan target for the evidence service")
        print("2. Extract manifesto from image")
        print("3. Log in and send evidence")
        print("4. Run full pipeline (1 -> 2 -> 3)")
        print("5. Toggle TLS (lab exposure demo only)")
        print("0. Exit")
        choice = input("Choose: ").strip()

        if choice == "1":
            do_scan(state)
        elif choice == "2":
            path = input(f"Image path [{os.path.relpath(EVIDENCE_IMAGE)}]: ").strip() or EVIDENCE_IMAGE
            do_extract(state, path)
        elif choice == "3":
            do_send(state)
        elif choice == "4":
            do_pipeline(state)
        elif choice == "5":
            if state.use_tls:
                if input("Disable TLS? Credentials will be exposed. Type 'yes': ").strip() != "yes":
                    continue
            state.use_tls = not state.use_tls
            state.service_verified = False
            print(f"TLS is now {'ON' if state.use_tls else 'OFF'}.")
        elif choice == "0":
            print("Goodbye.")
            return
        else:
            print("Please choose 0-5.")


def main():
    try:
        menu()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")


if __name__ == "__main__":
    main()
