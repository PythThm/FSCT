# Demo Script – FSCT 8561 Final

About 15 minutes. **Say** lines are short on purpose: say them, then let the screen show the detail.
Test steps are condensed from the Manual Test Guide (section numbers in brackets).

---

## 0. Before the session (10 min early)

Open 3 terminals side by side. In each one, run:

```bash
cd /media/costhm/Hard-Disk/FSCT8561-Labs-Alvin-Sin/finals && source /media/costhm/Hard-Disk/bin/activate
```

| Terminal | Start with |
|---|---|
| A | `python server.py` (do **not** start the listener yet) |
| B | `python client.py` |
| C | free (manual_test_client.py, tcpdump, sha256sum) |

Checklist:
- [ ] Server menu shows `config/: users.json OK, evidence.key OK, server.crt OK, server_tls.key OK`
- [ ] Authenticator app open with the `alice` code (and `demo`, if you might show T09 without TLS)
- [ ] Run `sudo -v` in terminal C once, so tcpdump won't stop to ask for a password mid-demo
- [ ] Optional, for a clean `STORED` line in the end-to-end run: `rm received/architect_manifesto.txt`
- [ ] Figure 1 (architecture diagram) open on screen, from the report PDF
- [ ] Font size big enough to read when screen-sharing

**Timing rules to remember while demoing:**
- You have 30 s per step before login, or the server drops the connection.
- Each code works only once, so wait for a new code between logins.
- 5 failures lock the user for 60 s. Fix it by restarting the server: Ctrl+C, then option 2.

---

## 1. Introduction (30 s)

> "This is an evidence recovery and delivery system with two Python programs. The client finds the server, extracts the hidden manifesto from evidence.png, and sends it encrypted. The server only accepts evidence after a password and a TOTP code on the same connection, then decrypts it, verifies it and stores it. Everything runs on localhost."

## 2. Architecture (1–2 min) — show Figure 1

Point at the diagram from left to right:

> "**Client** side: discovery with nmap, steganography extraction, then delivery."
> "**One network link:** a TLS connection with a pinned self-signed certificate."
> "**Server** side: login check, then decrypt, verify and store."
> "The AES key and the certificate are copied out of band, never over the network."

Design choices: one line each, and only expand if asked.

| Choice | One-liner |
|---|---|
| TLS + AES-GCM | TLS protects the password and code; AES-GCM protects the evidence even if TLS is off. |
| Pinned certificate | No CA in the lab, so the client trusts only this exact server. |
| Session state machine | EVIDENCE is only allowed once AUTHENTICATED. There's no path around the login. |
| Length-prefixed frames | TCP is a stream; a 4-byte length tells the server exactly where each message ends. |
| Hash in AAD | Ties the ciphertext to the user, file name and hash, so it can't be relabelled. |

---

## 3. End-to-end demo (3 min) — T12 (Guide T12)

**Terminal A:** choose `2`.
> "Server listening on 5050 with TLS."

**Terminal B:** choose `4` (full pipeline), press Enter for the default range, then type the username, password and code.

Narrate as it runs:
1. **Scan:**
   > "nmap finds 5050 open, but calls it 'mmcc', which is just the port's registered name. So the client also does a TLS handshake, and the certificate matches the pinned one. That confirms this is the real server."
2. **Extract:**
   > "LSB steganography in the stepic layout. Two decoders agree on 263 bytes. The message ends with the signature 'The Architect', and the stop flag is set, so it's complete. The image hash is the same before and after."
3. **Login:**
   > "Password, then TOTP. Two separate steps."
4. **Send:**
   > "Encrypted with AES-256-GCM, sent, and the server replies with its SHA-256 hash. DELIVERED AND VERIFIED only shows when the hashes match."

**Terminal C:** prove the files are identical.

```bash
sha256sum evidence.png extracted/architect_manifesto.txt received/architect_manifesto.txt
```

```bash
cmp extracted/architect_manifesto.txt received/architect_manifesto.txt && echo IDENTICAL
```

> "The extracted and stored files are byte-for-byte identical, and evidence.png hasn't changed."

Point at the terminal A log lines: `LOGIN_SUCCESS`, `EVIDENCE_STORED`.

---

## 4. Security tests (5–7 min)

The instructor will likely pick tests. Use the quick reference below. If they don't pick, do these four in this order: **T08 → T10 → T09 → S01**. They show access control, integrity, confidentiality and replay protection.

### Quick reference

| Test | Terminal | Keys | Expected | One-liner |
|---|---|---|---|---|
| **T01** scan OK | B | `1`, Enter | `evidence service ready (TLSv1.3)` | "nmap finds the port, the TLS check proves it's my server." |
| **T02** server down | A: Ctrl+C. B: `1`, then `3` | | `NOT available` / `Evidence NOT sent` | "Nothing is sent if the service isn't verified." Restart A with option `2`. |
| **T03** no manifesto | C: `python -c "from PIL import Image; Image.new('RGB',(300,300),'white').save('/tmp/clean.png')"`. B: `2`, `/tmp/clean.png` | | `No valid manifesto: signature ... not found` | "No signature means no extraction; nothing is saved." |
| **T04** extraction | B: `2`, Enter | | 263 bytes, signature at byte 248, preserved YES | "The two decoders agree and the image is unchanged." |
| **T05** valid login | B: `3` | | `Authenticated`, A: `LOGIN_SUCCESS` | |
| **T06** wrong pw + valid code | C: `python manual_test_client.py`: `1`, `2` (wrong pw), `3` (valid code), `4` | | ACCESS_DENIED, ACCESS_DENIED, AUTH_REQUIRED | "A valid code doesn't rescue a wrong password." |
| **T07** expired code | Note a code, wait for 2 new ones. B: `3`, then the old code | | `Authentication failed`, A: `OTP_FAILED` | "±1 step of drift allowed, so 90 s is too old." |
| **T08** no MFA | C tool: `1`, `4`, `2` (correct pw), `4`, `3` `000000`, `4` | | AUTH_REQUIRED ×3 | "Evidence is refused in every state before AUTHENTICATED." |
| **T09** interception | see below | | nothing readable / password readable | |
| **T10** tamper | C tool: `1`, `2`, `3`, then `5`+`1`, `5`+`2`, `5`+`3` | | `ERROR\|INTEGRITY` ×3, then closed | "GCM tag fails on any bit flip; 3 rejects close the connection." |
| **T11** cut transfer | C tool: `1`, `2`, `3`, `7`, then `ls received/` | | A: `INCOMPLETE_FRAME`, no temp file | "Half a frame is detected and nothing is stored." |
| **S01** code replay | B: `3` with code X; C: `python client.py`, `3`, same code X | | C: `Authentication failed`, A: `OTP_REPLAY_REJECTED` | "Each time step works once per user." |
| **S03** overwrite | C tool: `1`, `2`, `3`, `6` (fake text), `4` | | `ERROR\|EXISTS`, then `OK` | "Chain of custody: stored evidence can't be replaced." |
| **S02** brute force | B: `3`, wrong pw ×3, then ×2 more, then the correct pw | | connection closed; `Too many failures` | **Do last**: it locks you out for 60 s. |

`C tool` = `python manual_test_client.py`. For T06 the username is asked in step `2`. For T08, the first `4` asks for it.

> If asked why there's a separate tool: "The normal client never sends a code after a wrong password, or a corrupted payload. The test tool sends one raw protocol message at a time, so I can show what the server does with bad input."

### T09 interception (Guide T09)

**With TLS (default).** Terminal C:

```bash
sudo tcpdump -i lo -w /tmp/demo_tls.pcap 'tcp port 5050'
```

Terminal B: `3`, log in and deliver. Then Ctrl+C the capture, and search it:

```bash
strings /tmp/demo_tls.pcap | grep -E 'AUTH|OTP|vault|Architect' || echo 'nothing readable'
```

> "With TLS on, nothing is readable: no password, no code, no manifesto."

**Without TLS (only if asked).** Use the `demo` user, never `alice`.
- Terminal A: Ctrl+C, then `3`, then `yes`.
- Terminal B: `5`, then `yes`, then `3`, and log in as `demo`.

Capture to `/tmp/demo_plain.pcap` and grep it the same way.

> "Without TLS the password is visible: that's the documented exposure. But the manifesto still isn't, because AES-GCM protects it separately."

Restore afterwards: server option `2`, client option `5`.

**Backup:** if tcpdump fails, show the saved captures in `docs/t09_tls.pcap` and `docs/t09_plain.pcap` with the same `strings | grep`.

---

## 5. Limitations (1 min)

> "It works end to end, but working isn't the same as secure. The main weaknesses are:"

1. **Static pre-shared AES key.** If it leaks, every capture can be decrypted. *Fix: per-transfer key exchange (ECDH).*
2. **TOTP secret stored in plaintext** in users.json; only file permissions protect it. *Fix: HSM or OS keyring.*
3. **Self-signed certificate,** with no revocation. *Fix: internal CA and mutual TLS.*
4. **Lockout and replay state is in memory,** so a restart clears it. Also, anyone who knows the username can trigger the lockout. *Fix: database plus per-IP rate limiting.*
5. **Localhost only.** Not tested across a real network.

---

## 6. Likely questions: short answers

| Question | Answer |
|---|---|
| Why AES-GCM and not CBC + HMAC? | One step gives confidentiality and integrity; no separate MAC to get wrong. |
| What if the nonce repeats? | GCM breaks with key+nonce reuse. It's 12 random bytes per message, and the server rejects nonces it has seen (ERROR\|REPLAY). |
| How does the server get the key? | Setup generates it in config/ (mode 600); it's copied to the client out of band, never sent over the socket. |
| How do you know the message is complete? | The stop flag is set right after the last byte, the signature "The Architect" is at the end, and both decoders return the same 263 bytes. |
| Why is the image unchanged? | Opened read-only, converted in memory, and its SHA-256 is checked before and after. |
| How are passwords stored? | PBKDF2-SHA256, 600k iterations, random 16-byte salt, compared in constant time. Unknown users are hashed against a dummy salt to hide timing. |
| How do you handle TCP stream boundaries? | 4-byte length prefix; `recv` loops until it has exactly that many bytes. Size limits: 1 KiB before login, 1 MiB after. A 10 s limit to finish a frame catches half-sent frames. |
| What stops a DoS? | Small frames before login, a 30 s pre-login idle timeout, 10 s handshake timeout, max 4 clients. There's no per-IP limit, which is a weakness. |
| What if TLS is off? | Credentials are exposed (T09), but the evidence is still encrypted. TLS on is the default; turning it off needs typing `yes`. |
| Why the TLS check after nmap? | nmap can't identify a custom protocol. The pinned certificate is the real proof. |

**If asked to make a small change live**, the likely places:
- Port and allowed targets: top of `common.py` (`SERVER_PORT`, `ALLOWED_TARGETS`)
- Login limits: the constants at the top of `server.py`:
  - `MAX_CONNECTION_FAILURES`
  - `MAX_USER_FAILURES`
  - `LOCKOUT_SECONDS`
  - `PREAUTH_IDLE_TIMEOUT`
- OTP drift window: `check_totp()` in `server.py`, the line `for step in (current - 1, current, current + 1)`

Restart the server after any change.

---

## 7. If something goes wrong

| Problem | Fix |
|---|---|
| "Too many failures, try again later" | Terminal A: Ctrl+C, option `2` (clears lockouts). |
| Connection dropped while typing | You were over 30 s. Reconnect, and be quicker. |
| "Authentication failed" with a correct code | The code was already used. Wait for the next one. |
| Port already in use | `ss -ltnp | grep 5050`, then stop the old server. |
| Client still in no-TLS mode | Client option `5` → TLS ON. |
