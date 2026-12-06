# Final Report – Missing and Inconsistent Parts

Checked against `final_instructions.pdf` (sections 2–5) on 2026-11-30.
Each item says **where** it goes in the report and gives text you can paste.

---

## 1. G2 table is missing two required columns (Status, Supporting Evidence)

Section 4.3 requires: **Test ID | Test Description | Expected Result | Actual Result | Status | Supporting Evidence**.
Your G2 table only has ID, description, expected and actual. The screenshots are there, but they have no Status and no explanation, and the instructions say *"Screenshots without meaningful explanations are not sufficient."*

Add a **Status** column and put this caption under each screenshot (or in a Supporting Evidence column):

| ID | Status | Supporting evidence (caption under the screenshot) |
|---|---|---|
| T01 | PASS | Client option 1 scan of 5040–5060. nmap lists 5050 open, the TLS check matches the pinned certificate, and the client selects 127.0.0.1:5050. Result written to logs/discovery.log. |
| T02 | PASS | Server stopped. The scan reports "Evidence service NOT available", sending is refused and the client logs SERVICE_UNAVAILABLE / SEND_ABORTED. |
| T03 | PASS | Extraction run on a plain image with no hidden data. Client reports "signature 'The Architect' not found", logs EXTRACT_NO_MANIFESTO, and writes no file. Image hash is unchanged. |
| T04 | PASS | Extraction on evidence.png: 263 bytes, signature at byte 248, both decoders agree, image SHA-256 identical before and after. |
| T05 | PASS | Correct password then a current code. Server log shows PASSWORD_OK then LOGIN_SUCCESS (AUTHENTICATED). |
| T06 | PASS | manual_test_client.py sends a wrong password, then a valid code, then evidence. Replies: ACCESS_DENIED, then AUTH_REQUIRED. Server log shows LOGIN_FAILED and UNAUTHORIZED_COMMAND. Nothing stored. |
| T07 | PASS | Correct password with a code from 60 s and 90 s earlier. Both get ACCESS_DENIED and the server logs OTP_INVALID. |
| T08 | PASS | Evidence sent with no login, after password only, and after a wrong code. Each reply is AUTH_REQUIRED, the server logs UNAUTHORIZED_COMMAND, and received/ is unchanged. |
| T09 | PASS | tcpdump capture on port 5050. With TLS, `strings | grep` finds no manifesto text, password or code. Without TLS (throwaway demo user), the password is visible but the manifesto is still AES-GCM ciphertext. |
| T10 | PASS | One bit flipped in the nonce, ciphertext and tag in turn. Each gets ERROR\|INTEGRITY (EVIDENCE_TAMPERED). After the third, the server closes the connection (TOO_MANY_REJECTED_UPLOADS). Nothing stored. |
| T11 | PASS | manual_test_client.py sends half an evidence frame and cuts the connection. The server logs INCOMPLETE_FRAME and stores nothing. The client prints "Delivery NOT confirmed". |
| T12 | PASS | Full pipeline: scan, extract, log in, send. The client prints DELIVERED AND VERIFIED, and the local and server SHA-256 hashes match (254fd090…2f88). |

> Before pasting, check each caption against your screenshot. They are written from what the tests produce, and some of your screenshots may show slightly different lines.

---

## 2. G1 Method still describes the automated pytest run

G1 says the tests are automated with pytest and use a TCP relay. Your tests were run by hand, so replace the whole G1 paragraph with:

> All tests were run by hand on 127.0.0.1 on 2026-11-30, using three terminals: the server, the client, and a third for tools. Normal operations used client.py. Tests that need messages the normal client never sends used manual_test_client.py, which sends one protocol message at a time and prints the server's raw reply. Examples are a code after a wrong password, evidence without a login, a payload with one bit flipped, half an upload, and different evidence under the same name. Traffic for T09 was captured with tcpdump on the loopback interface. Each screenshot shows the client output next to the server's security log, so both sides of every result are visible. The results below come from these manual runs.

Also replace the line after the G2 table, *"All evidence files are in test_results/mandatory/ and test_results/logs/."*, with:

> Each screenshot pairs the client terminal with the server's security log (logs/security_events.log) from the same run.

---

## 3. G3 is missing "failed or partial results" and "changes made after testing"

Section 4.4 says: *"Any failed or partially successful tests must be reported and explained … document any changes made following testing."* G3 has neither. Add these bullets to G3:

> - **Failed or partial results:** No test failed. T11 is partly limited when done by hand: a 291-byte upload is too fast to cut by hand, so manual_test_client.py sends half of the frame and then closes the socket. This tests the same server-side detection, but the cut is simulated, not a real network failure. T01 is partly limited because nmap reports port 5050 as "mmcc", which is wrong. The service is only correctly identified by the TLS certificate check.
> - **Changes made following testing:**
>   - After T01 showed nmap could not identify the service, a TLS readiness check against the pinned certificate was added.
>   - After T03 showed that stepic raises an error on images with no stop flag, that error is now caught and reported as "no manifesto found".
>   - After a T12 hash mismatch caused by line-ending conversion, the manifesto is now written in binary mode and re-hashed on disk.
>   - After S03 was designed, the server was changed to refuse different content under an existing name (EVIDENCE_CONFLICT) instead of overwriting it.

Only keep the "changes" bullets that are true for your development. Delete any you don't remember happening.

---

## 4. Leftover placeholder in G3

Page 12 still says **"[Screenshot: T09a TLS capture vs T09b plaintext capture]"**, with the caption *"Intercepted traffic with and without TLS."* The T09 row already has a screenshot, so either:
- delete the placeholder and its caption, or
- insert a screenshot of the two `strings | grep` results side by side.

H2 refers to "T09b", so if you delete it, change *"as T09b shows"* in H2 to *"as T09 shows"*.

---

## 5. Student tests (G4)

### S01 – Actual result has only a screenshot, and the expected result has a typo

Fix **Expected result**: it says "Terminal 2 … Terminal 3" but there are only two terminals. Change it to:

> Terminal 1: ACCESS_GRANTED and evidence delivered. Terminal 2 (same code): "Authentication failed" (ACCESS_DENIED). Server log shows OTP_REPLAY_REJECTED for the second login.

Add this text in **Actual result**, above the screenshot:

> Terminal 1 logged in with code 454006 and delivered the evidence (DELIVERED AND VERIFIED, hashes match). Terminal 2 then used the same code 454006 and got "Authentication failed". The server logged OTP_REPLAY_REJECTED | FAILURE at 01:12:14.

Add a **Supporting evidence** row:

> Screenshot: server log (left), first client (middle) and second client (right) from the same run.

### S02 – The screenshot only covers half of the test

The screenshot shows connection 1 only: three LOGIN_FAILED entries, then TOO_MANY_LOGIN_FAILURES | CONNECTION_CLOSED. The expected result also promises:
- the username lockout after the 5th failure ("Too many failures, try again later" for the correct password), and
- login working again after 60 s.

Pick one of these:
- **(a)** Redo the second half, connecting again with 2 wrong passwords and then the correct one, and add that screenshot. The server log should show the lockout. Then use this Actual result:
  > Connection 1: three wrong passwords, each "Authentication failed". After the third, the server logged TOO_MANY_LOGIN_FAILURES and closed the connection (the client shows "Connection lost … Delivery NOT confirmed"). Connection 2: two more wrong passwords, then the correct password was refused with "Too many failures, try again later" (username locked). After 60 s, login succeeded normally.
- **(b)** Keep the one screenshot, set **Status** to **PARTIAL**, and use this Actual result:
  > Connection 1: three wrong passwords, each "Authentication failed". After the third the server logged TOO_MANY_LOGIN_FAILURES | CONNECTION_CLOSED and dropped the connection. The username lockout after 5 failures was not captured in this run.

  Section 4.4 says partial results must be reported, so add this to G3 as well.

Add a **Supporting evidence** row:

> Screenshot: server security log (left) and client (right) during the password-guessing attempts.

### S03 – Actual result text and supporting evidence are missing

Add this text in **Actual result**, above the screenshot:

> After login, sending the text "fake" as architect_manifesto.txt got ERROR|EXISTS ("Different evidence with this name is already stored"), and the server logged EVIDENCE_CONFLICT | REFUSED. Sending the real manifesto again got OK|254fd090…2f88, logged as EVIDENCE_STORED | DUPLICATE. The stored file was not changed.

The **Supporting evidence** row still says **"[Insert screenshot]"**. The screenshot is already in Actual result, so replace the placeholder with:

> Screenshot: server log (left) and manual_test_client.py (right). The screenshot does not show the `sha256sum` before/after that "How it was tested" mentions. Either add that screenshot, or remove the sha256sum sentence from "How it was tested".

### Naming mismatch: S03 vs S08

G4 and H1 call the overwrite test **S03**, but H4 item 9 says **"(S08)"**. Change H4 item 9 to **(S03)**.

---

## 6. Conclusion – update to match manual testing

The conclusion says *"all 12 mandatory tests passed"*, which is fine, but it doesn't mention the student tests. Suggested last part:

> … and all 12 mandatory tests and the three student-designed tests passed when run by hand. The main weaknesses left are in key and secret management (static shared key, plaintext TOTP secret, self-signed certificate) and in the lockout, which an attacker can also use to lock out the real investigator. These would need to change before real-world use.

If you chose option (b) for S02, write "two of the three student-designed tests passed, and one was partially shown" instead.

---

## 7. Length: 15 pages, the limit is 10–12

The instructions say the final report should be 10–12 pages. Ways to cut about 3 pages without losing required content:
- **G2:** crop each screenshot to the 5–10 relevant lines. Most are full terminal windows with menus. This is the biggest saving.
- **S01–S03:** shorten "Why it matters here" to one sentence each.
- **Part F:** drop the last row (files spread across the folder). It's housekeeping, not an integration challenge.
- **A3 Information Flows:** can be dropped, since Figure 1 and A4 already show the flow.
- Delete the G3 T09 placeholder (item 4).

---

## 8. Smaller things

- **Cover date:** says 2026-Nov-28th. Change it to your submission date.
- **Figure 1:** check the caption stays on the same page as the diagram after you crop screenshots (Google Docs sometimes splits them).
- **Status column vs actual runs:** S01 and S03 already say PASS, which matches the screenshots. S02 depends on item 5.

---

## 9. Remove references to conftest.py and test_mand.py

The old pytest files (`conftest.py`, `test_mand.py`, `test_std.py`) are not part of the submission, but the report still names two of them. Update these two places so the report only describes code that is in the ZIP.

### Part F – Integration Challenges table

Replace the row:

| Challenge | How it was solved |
|---|---|
| Tests need real TOTP codes and a running server | conftest.py starts a server on a random port with a throwaway test user. Real secrets are never used. |

with:

| Challenge | How it was solved |
|---|---|
| Some tests need messages the normal client never sends (wrong order, tampered payload, half a frame) | Wrote manual_test_client.py, which sends one protocol message at a time and prints the server's raw reply. Tests use a throwaway test user; real secrets are never used. |

### G1 – Method (last two sentences)

Replace:

> An automated pytest suite (test_mand.py) was used during development as a regression check. The results below come from the manual runs.

with:

> The results below come from these manual runs.

(Item 2 above already uses the new wording.)

---

## Already covered (no action needed)

| Requirement (instructions) | Where in your report |
|---|---|
| Architecture diagram + design rationale (§2) | A1, A6 |
| Client/server responsibilities, sequence, data flow (§2) | A2, A3, A4 |
| Handling of failures (§2) | A5, B3, E4, H3 |
| Discovery, service/version, log file, unavailable service (§3.1) | Part B |
| Password + TOTP, salted hash, enforcement, credentials in transit (§3.2) | Part D |
| Extraction method, completeness, image preserved (§3.3) | Part C |
| AEAD choice, key distribution, framing, tamper rejection, hash check (§3.4) | Part E |
| ≥3 student tests with threat / relevance / method / expected-actual / implication (§4.2) | G4 (after fixes above) |
| Evaluation questions: satisfied, weaknesses, transit, responses, improvements (§4.4) | H1–H5 |
| Integration challenges, limitations (§5) | Part F, H4 |
