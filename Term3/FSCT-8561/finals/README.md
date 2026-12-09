# FSCT 8561 Final – The Architect Investigation



The client (investigator workstation) finds the evidence server, recovers the hidden manifesto from `evidence.png`, and sends it encrypted. The server (evidence receiver) only accepts evidence after a password and a TOTP code have both been verified on the same connection. Everything runs on `127.0.0.1`; no outside system is scanned or contacted.



## Architecture

| Component | Runs on | Responsibility | Key security controls |
|---|---|---|---|
| Menu and delivery (`client.py`) | Client | Menu, login prompts, encrypts and sends evidence, checks the returned hash | `getpass` for passwords, pinned TLS certificate, never reports success without a matching hash |
| Network discovery (`client.py`) | Client | nmap scan of a port range, then a TLS check of each open port | Targets limited to 127.0.0.1, max 1,000 ports, fixed nmap arguments |
| Evidence recovery (`client.py`) | Client | Decodes the LSB data, finds the signature, saves the manifesto | Image opened read-only, hash before/after, two decoders must agree |
| Shared module (`common.py`) | Both | Config, 4-byte length framing, SHA-256, AES-256-GCM, logging | Frame size limits, timeouts, log fields cleaned, no secrets logged |
| Listener and dispatcher (`server.py`) | Server | Accepts TLS connections, reads frames, sends each command to its handler | Localhost only, max 4 clients, handshake and idle timeouts |
| Authentication and session (`server.py`) | Server | Checks password and TOTP, keeps per-connection state | PBKDF2 hashes, constant-time compare, lockout, single-use OTP |
| Evidence store (`server.py`) | Server | Decrypts, verifies and stores evidence in `received/` | GCM tag check, nonce replay check, atomic write, no overwrite |

### Sequence of operations

1. **Setup (server, once):** create the user (salted hash + TOTP secret), the AES key and the TLS certificate in `config/`. Copy `evidence.key` and `server.crt` to the client out of band.
2. **Scan:** nmap finds open ports, then a TLS handshake confirms which one is the real server.
3. **Extract:** decode the image, find the signature, save `extracted/architect_manifesto.txt` and its SHA-256.
4. **Login:** TLS handshake, then `AUTH`, then `OTP`.
5. **Send:** encrypt with AES-256-GCM and send one `EVIDENCE` frame.
6. **Verify:** the server decrypts, checks the hash, stores, re-hashes the file and returns `OK|<sha256>`. The client compares it with its own hash.

Each step depends on the one before. The full pipeline (client option 4) stops at the first failure.

### Protocol

Every message is a 4-byte big-endian length followed by the payload.

| Message | Reply |
|---|---|
| `AUTH\|username\|password` | `OTP_REQUIRED` or `ACCESS_DENIED` |
| `OTP\|123456` | `ACCESS_GRANTED` or `ACCESS_DENIED` |
| `EVIDENCE\|filename\|sha256\|blob` | `OK\|<sha256>` or `ERROR\|<code>` |
| `EXIT` | connection closed |

The server keeps one state per connection, and each state has an allowlist of commands:

| State | Allowed commands | Transition |
|---|---|---|
| CONNECTED | AUTH, EXIT | Valid AUTH → PASSWORD_VERIFIED |
| PASSWORD_VERIFIED | OTP, AUTH (retry), EXIT | Valid OTP → AUTHENTICATED |
| AUTHENTICATED | EVIDENCE, EXIT | EXIT, timeout or disconnect → closed |
| Any state | anything else | Rejected with ERROR and logged; repeated errors close the connection |

## Security design

**Network discovery.** `python-nmap` with `-sT -sV` over a port range (default 5040–5060, max 1,000 ports). nmap cannot identify the custom service (it reports `mmcc` or `unknown`), so the client also does a TLS handshake against each open port. A port is only marked ready if its certificate matches `config/server.crt`. If no port is ready, sending is disabled and `SERVICE_UNAVAILABLE` is logged.

**Evidence recovery.** The PNG uses the stepic LSB layout: every 3 pixels (9 RGB values) hold one byte, and the lowest bit of the 9th value is a stop flag. Two independent decoders (`decode_parity` and the `stepic` library) must return the same bytes. The message is complete when the stop flag is set and the text ends with the signature "The Architect". The image's SHA-256 is checked before and after, and the manifesto is written in binary mode.

**Authentication.**
- Password: PBKDF2-HMAC-SHA256, 600,000 iterations, random 16-byte salt per user, compared in constant time. No plaintext passwords are stored.
- TOTP: RFC 6238 via `pyotp` (30 s step, 6 digits, ±1 step for clock drift). Each step is accepted only once per user (replay guard).
- Limits: 3 failed logins closes the connection; 5 failures in 5 minutes locks the username for 60 s; 5 invalid requests or 3 rejected uploads closes the connection.

**Credentials in transit.** All traffic runs inside TLS 1.2+ (TLS 1.3 negotiated in testing) with a pinned self-signed certificate. A no-TLS mode exists only to demonstrate the exposure (T09) and must be confirmed by typing `yes`.

**Encryption.** AES-256-GCM from the `cryptography` library. Fresh random 12-byte nonce per message; blob = nonce (12) ‖ ciphertext ‖ tag (16). The AAD is `FSCT8561-EVIDENCE-v1|username|filename|sha256`, so changing any of those fields breaks decryption.

**Key distribution.** `config/evidence.key` (32 random bytes as hex, mode 600) is created by server Setup and copied to the client out of band (for example by USB). It is never sent over the network and is not part of the submission.

**Server-side evidence checks.**

| Step | Check | On failure |
|---|---|---|
| 1 | AES-GCM decrypt (tag and AAD) | `ERROR\|INTEGRITY`, logged as `EVIDENCE_TAMPERED` |
| 2 | Nonce not seen before | `ERROR\|REPLAY` |
| 3 | SHA-256 of plaintext equals the claimed hash | `ERROR\|INTEGRITY` |
| 4 | Atomic write: temp file, fsync, rename | Different file with the same name: `ERROR\|EXISTS` |
| 5 | Re-hash the stored file and reply `OK\|<sha256>` | – |

The client prints `DELIVERED AND VERIFIED` only if the server's hash equals the hash taken at extraction.

## Requirements

- Python 3.10+ (tested on 3.12)
- `nmap` installed on the system (`sudo apt install nmap`)

```bash
python3 -m venv venv
```

```bash
source venv/bin/activate
```

```bash
pip install -r requirements.txt
```

## Setup (generates all secrets – none are included)

```bash
python server.py
```

Choose **1. Setup**. It will:

1. Ask for a username and password and store a salted PBKDF2 hash in `config/users.json`.
2. Print a TOTP secret / setup URI once – add it to an authenticator (see [TOTP setup](#totp-setup-with-pass-otp) below).
3. Create `config/evidence.key` (AES-256 key, mode 600).
4. Create `config/server.crt` and `config/server_tls.key` (self-signed TLS certificate).

Use test credentials only. If the client runs on a different machine, copy `config/evidence.key` and `config/server.crt` into its `config/` folder out of band (not over the network).

### TOTP setup with pass-otp

Setup prints the TOTP secret once and never logs it:

```
Enroll an authenticator app NOW (shown once, never logged):
  Secret key: <BASE32 SECRET>
  Setup URI : otpauth://totp/FSCT8561%20Evidence:<username>?secret=<BASE32 SECRET>&issuer=FSCT8561%20Evidence
```

The codes are standard RFC 6238 (SHA-1, 30 s, 6 digits), so any authenticator works. These steps use [`pass`](https://www.passwordstore.org/) with the [`pass-otp`](https://github.com/tadfisher/pass-otp) extension in the terminal.

1. Install it once, and create a password store if you don't have one (use your own GPG key ID):

   ```bash
   sudo apt install pass pass-extension-otp
   ```

   ```bash
   pass init <your-gpg-key-id>
   ```

2. Store the Setup URI. The command prompts for it, so paste the whole `otpauth://...` line at the prompt (this keeps the secret out of your shell history):

   ```bash
   pass otp insert fsct8561/investigator
   ```

3. Get the current 6-digit code whenever the client or `manual_test_client.py` asks for it:

   ```bash
   pass otp fsct8561/investigator
   ```

   Add `-c` to copy it to the clipboard instead (cleared after 45 s).

Each code is accepted only once and expires after about 30–90 s, so generate a new one for every login. If you run Setup again for the same user, it creates a new secret; replace the old entry with `pass otp insert --force fsct8561/investigator`.

## Run

Terminal 1 – server:

```bash
python server.py
```

| Option | Action |
|---|---|
| 1 | Setup (user, evidence key, TLS certificate) |
| 2 | Start server (TLS) on `127.0.0.1:5050` |
| 3 | Start server WITHOUT TLS (lab exposure demo only) |

Terminal 2 – client:

```bash
python client.py
```

| Option | Action |
|---|---|
| 1 | Scan target for the evidence service (default 5040–5060) |
| 2 | Extract manifesto from `evidence.png` → `extracted/architect_manifesto.txt` |
| 3 | Log in (password + 6-digit code) and send evidence |
| 4 | Full pipeline: 1 → 2 → 3 |
| 5 | Toggle TLS (lab exposure demo only) |

The server stores the evidence in `received/architect_manifesto.txt`.

## Configuration

- Host, port and allowed targets: top of `common.py` (`SERVER_HOST`, `SERVER_PORT`, `ALLOWED_TARGETS`).
- The port can also be set with the environment variable `FSCT_EVIDENCE_PORT`.
- Only scan `127.0.0.1` or an authorized lab VM (add its IP to `ALLOWED_TARGETS`).

## Logs

| File | Contents |
|---|---|
| `logs/discovery.log` | Scan results |
| `logs/client_events.log` | Client events |
| `logs/security_events.log` | Server security events |

Passwords, OTP codes, TOTP secrets, keys and evidence text are never logged.

## Manual test client (`manual_test_client.py`)

`client.py` always follows the protocol correctly, so it cannot send a code after a wrong password, evidence without a login, or a broken payload. `manual_test_client.py` sends one protocol message at a time and prints the server's raw reply, so those cases can be tested by hand.

Start `server.py` (option 2) first, and run client option 2 once so `extracted/architect_manifesto.txt` exists. Then:

```bash
python manual_test_client.py
```

| Option | What it sends | Used for |
|---|---|---|
| 1 | Opens a connection (TLS by default) | – |
| 2 | `AUTH\|username\|password` (password typed hidden) | T06, T08 |
| 3 | `OTP\|code` – any 6 digits, valid or not | T06, T08 |
| 4 | Correctly encrypted evidence | T08 (before login) |
| 5 | Evidence with one bit flipped in the nonce, ciphertext or tag | T10 |
| 6 | Different text under the name `architect_manifesto.txt` | S03 |
| 7 | Half of an evidence frame, then closes the socket | T11 |
| 8 | Disconnect | – |
| 9 | Change port or turn TLS off | – |

How the code works:

- **`Session`** holds the open connection, port, TLS setting and username. It reuses `open_connection()` from `client.py`, so the TLS certificate pinning is the same as the real client.
- **`exchange()`** sends one frame with `send_frame()` and waits up to 15 s for one reply with `recv_frame()`. If the server closes the connection (for example after too many failures), it says so instead of crashing.
- **`evidence_blob()`** reads the manifesto (or custom text), loads the key and encrypts it with the same AAD the real client uses. `evidence_frame()` joins it into `EVIDENCE|name|sha256|blob`.
- **`send_tampered()`** XORs one byte of the blob with `0x01` at the chosen position (nonce, ciphertext or tag) before sending.
- **`send_half()`** builds the full length-prefixed frame, sends only the first half with `sendall()`, and closes the socket without waiting for a reply.

Before login the server closes a silent connection after 30 s, so do each step promptly.

## Testing

All tests in the final report were run by hand on 127.0.0.1 with three terminals (server, client, tools), using `client.py` for normal operation and `manual_test_client.py` for abnormal messages. Traffic for T09 was captured with `tcpdump` on the loopback interface.

| ID | Scenario | Result |
|---|---|---|
| T01 | Server reachable, service available | PASS |
| T02 | Server unavailable | PASS |
| T03 | Image with no manifesto | PASS |
| T04 | Evidence image | PASS |
| T05 | Correct password + valid OTP | PASS |
| T06 | Wrong password + valid OTP | PASS |
| T07 | Correct password + expired OTP | PASS |
| T08 | Evidence without MFA | PASS |
| T09 | Traffic interception | PASS |
| T10 | Modified encrypted payload | PASS |
| T11 | Connection cut during transfer | PASS |
| T12 | Full end-to-end run | PASS |
| S01 | TOTP code replay | PASS |
| S02 | Password lockout | PASS (username lockout after 5 failures not captured) |
| S03 | Overwriting stored evidence | PASS |

## Known limitations

- One static pre-shared AES key, copied by hand and never rotated.
- Self-signed pinned certificate with no revocation or rotation.
- TOTP secret stored in plaintext in `users.json` (protected only by file permissions).
- Lockout, used OTP steps and seen nonces are kept in memory and reset when the server restarts.
- Anyone who knows the username can lock the investigator out for 60 s.
- No per-IP connection limit, no password policy, no client certificate.
- First upload wins: no evidence versioning or sender signature.
- Tested on localhost only.

## Do not commit

`config/` (`users.json`, `evidence.key`, `server_tls.key`), `logs/`, `received/` and packet captures. They are listed in the repository `.gitignore`. Regenerate secrets with Setup.
