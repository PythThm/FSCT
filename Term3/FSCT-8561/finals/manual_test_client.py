# manual_test_client.py - step-by-step protocol client for MANUAL security testing.
#
# The normal client (client.py) always does the right thing: it logs in first,
# sends correct evidence, and never sends half a frame. Some tests need the
# opposite, so this tool lets you send each protocol message yourself and see
# the raw server reply.
#
# Used for: T06, T08, T10, T11 (mandatory) and S03 (student test).
# Run:  python manual_test_client.py      (server.py must be running)
#
# Notes
#   - Before login completes the server closes a silent connection after 30 s,
#     so do each step promptly. After login the limit is 120 s.
#   - Evidence is read from extracted/architect_manifesto.txt (run client.py
#     option 2 first).

import os
import ssl
import struct
from getpass import getpass

from common import (EXTRACTED_DIR, MANIFESTO_NAME, MAX_REPLY_FRAME, SERVER_HOST, SERVER_PORT,
                    ConnectionClosed, IdleTimeout, KeyFileError, ProtocolError, build_aad,
                    encrypt, load_key, recv_frame, send_frame, sha256_bytes)
from client import ClientState, open_connection

NONCE_BYTES, TAG_BYTES = 12, 16
REPLY_TIMEOUT = 15


class Session:
    def __init__(self):
        self.conn = None
        self.port = SERVER_PORT
        self.use_tls = True
        self.username = None

    # --- connection ---------------------------------------------------------
    def connect(self):
        self.close(quiet=True)
        state = ClientState(port=self.port, use_tls=self.use_tls)
        try:
            self.conn = open_connection(state)
        except (OSError, ssl.SSLError) as problem:
            print(f"[-] Cannot connect to {SERVER_HOST}:{self.port} ({type(problem).__name__})")
            self.conn = None
            return
        detail = self.conn.version() if self.use_tls else "plaintext"
        print(f"[+] Connected to {SERVER_HOST}:{self.port} ({detail})")

    def close(self, quiet=False):
        if self.conn is not None:
            self.conn.close()
            self.conn = None
            if not quiet:
                print("[*] Connection closed by this tool.")

    def require_conn(self):
        if self.conn is None:
            print("[!] Not connected. Choose option 1 first.")
            return False
        return True

    # --- one request / reply ---------------------------------------------------
    def exchange(self, payload, label):
        if not self.require_conn():
            return None
        try:
            send_frame(self.conn, payload)
            reply = recv_frame(self.conn, REPLY_TIMEOUT, max_size=MAX_REPLY_FRAME).decode("utf-8", "replace")
        except (ConnectionClosed, ProtocolError, IdleTimeout, OSError, ssl.SSLError) as problem:
            print(f"[-] {label}: connection lost ({type(problem).__name__}). The server closed it.")
            self.close(quiet=True)
            return None
        print(f"    sent:  {label}")
        print(f"    reply: {reply}")
        return reply

    # --- protocol steps ------------------------------------------------------
    def auth(self):
        username = input("Username: ").strip()
        password = getpass("Password (hidden): ")
        self.username = username
        self.exchange(f"AUTH|{username}|{password}", f"AUTH|{username}|<password hidden>")

    def otp(self):
        code = input("6-digit code (any digits, valid or not): ").strip()
        self.exchange(f"OTP|{code}", f"OTP|{code}")

    def evidence_blob(self, text=None):
        # Returns (plaintext, sha256, blob) or None.
        if text is None:
            path = os.path.join(EXTRACTED_DIR, MANIFESTO_NAME)
            try:
                with open(path, "rb") as handle:
                    text = handle.read()
            except OSError:
                print(f"[!] {path} not found. Run client.py option 2 first.")
                return None
        try:
            key = load_key()
        except KeyFileError as problem:
            print(f"[!] Key problem: {problem}")
            return None
        if not self.username:
            self.username = input("Username to bind into the AAD: ").strip()
        sha = sha256_bytes(text)
        blob = encrypt(key, text, build_aad(self.username, MANIFESTO_NAME, sha))
        return text, sha, blob

    @staticmethod
    def evidence_frame(sha, blob):
        return b"|".join([b"EVIDENCE", MANIFESTO_NAME.encode(), sha.encode(), blob])

    def send_evidence(self):
        made = self.evidence_blob()
        if made:
            _, sha, blob = made
            self.exchange(self.evidence_frame(sha, blob), f"EVIDENCE ({len(blob)} encrypted bytes, sha {sha[:16]}...)")

    def send_tampered(self):
        made = self.evidence_blob()
        if not made:
            return
        _, sha, blob = made
        print("Which part to modify?  1. nonce   2. ciphertext   3. authentication tag")
        choice = input("Choose: ").strip()
        positions = {"1": ("nonce", 0),
                     "2": ("ciphertext", NONCE_BYTES + 5),
                     "3": ("tag", len(blob) - 1)}
        if choice not in positions:
            print("[!] Choose 1, 2 or 3.")
            return
        name, index = positions[choice]
        changed = bytearray(blob)
        changed[index] ^= 0x01                    # flip one bit
        print(f"[*] Flipped 1 bit in the {name} (byte {index}): {blob[index]:02x} -> {changed[index]:02x}")
        self.exchange(self.evidence_frame(sha, bytes(changed)), f"EVIDENCE with modified {name}")

    def send_custom(self):
        text = input("Different evidence text to send: ").encode("utf-8")
        if not text:
            print("[!] Text must not be empty.")
            return
        made = self.evidence_blob(text)
        if made:
            _, sha, blob = made
            self.exchange(self.evidence_frame(sha, blob), f"EVIDENCE '{MANIFESTO_NAME}' with DIFFERENT content")

    def send_half(self):
        if not self.require_conn():
            return
        made = self.evidence_blob()
        if not made:
            return
        _, sha, blob = made
        payload = self.evidence_frame(sha, blob)
        frame = struct.pack(">I", len(payload)) + payload
        half = len(frame) // 2
        try:
            self.conn.sendall(frame[:half])
        except OSError as problem:
            print(f"[-] Send failed ({type(problem).__name__})")
        print(f"[*] Sent {half} of {len(frame)} bytes of the evidence frame, then cut the connection.")
        print("    Delivery NOT confirmed (no reply from the server). Check the server log for INCOMPLETE_FRAME.")
        self.close(quiet=True)


def menu():
    s = Session()
    while True:
        status = "connected" if s.conn else "not connected"
        print(f"\n=== Manual Test Client === {SERVER_HOST}:{s.port} | TLS {'ON' if s.use_tls else 'OFF'} | {status}"
              f" | user {s.username or '-'}")
        print("1. Connect")
        print("2. Send AUTH (username + password)")
        print("3. Send OTP code")
        print("4. Send evidence (correct)")
        print("5. Send TAMPERED evidence (flip 1 bit)")
        print("6. Send DIFFERENT evidence under the same file name")
        print("7. Send HALF an evidence frame, then cut the connection")
        print("8. Disconnect")
        print("9. Settings (port, TLS)")
        print("0. Exit")
        choice = input("Choose: ").strip()
        actions = {"1": s.connect, "2": s.auth, "3": s.otp, "4": s.send_evidence,
                   "5": s.send_tampered, "6": s.send_custom, "7": s.send_half, "8": s.close}
        if choice in actions:
            if choice in "234567" and not s.require_conn():
                continue
            actions[choice]()
        elif choice == "9":
            port = input(f"Port [{s.port}]: ").strip()
            if port.isdigit() and 1 <= int(port) <= 65535:
                s.port = int(port)
            s.use_tls = input("Use TLS? (Y/n): ").strip().lower() != "n"
            s.close(quiet=True)
        elif choice == "0":
            s.close(quiet=True)
            return
        else:
            print("Please choose 0-9.")


if __name__ == "__main__":
    try:
        menu()
    except (KeyboardInterrupt, EOFError):
        print("\nExiting.")
