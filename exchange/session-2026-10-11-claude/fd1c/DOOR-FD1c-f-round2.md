*Saved verbatim by the orchestrating hand from worker 4942's second SubagentHandback message, round 2 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:17 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR 4942, round 2: security re-check of `80ed230a3`

I found nothing that lets the rescue path be abused, and all three of my round-1 advisories (A1, A2, A4) are cured on this tip.

**How I tested:** I probed the real app against PostgreSQL. The tip is `80ed230a396eb2a97f06fe85312e920898ed37c4`; `git status --porcelain --ignored` printed 0 lines before and after. I ran with `python3 -P` and `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4942`, one probe file per run. Scratch is deleted. Container count for 4942 at the end: `0`.

Each result tuple below reads `(status, set-cookie, form, readonly, echo)`.

**1. CLOSED and `AttemptSent`.** On a CLOSED row K:
- own cookie: `(503, False, False, False, False)`, no lead; JSON `503`;
- another attempt's cookie, a forged cookie, or no cookie: `(200, True, True, False, True)`; JSON `403`.

On a deleted row:
- its own cookie, another attempt's cookie, or K's cookie: all rescued `200`.
- A crossed cookie on K and a forged cookie on a gone row give normalised bytes that are equal: `True`.

Producer calls `0`. A dead row can look sent only if the verifier matches (:598-600), and that needs the row's 32-byte secret. Own cookie with a bad csrf token still gets `403`.

**2. Origin list (:116-118).** Single exact (the control): `200`. Each of these gives `(403, False, False, False, False)`:
- exact, exact
- foreign, exact
- exact, foreign
- empty, exact
- exact, empty
- `Origin` plus `origin` (mixed case)

Rows delta `1`, which is the control.

**3. Log, cap closed, adversarial words** (including a `%0A` injection attempt). Exactly one line was captured:
`WARNING packages.spine.api.member_front_door: native issuance refused: tenant=00000000-0000-4000-8000-000000000001 refusal=Unavailable`
- No words in the log (`False`) and no secret (`False`).
- The attempt id appears only in the test client's own `INFO httpx` request line.
- On a database fault the same line reads `refusal=OperationalError`.

**4. The bare-503 read-only path.**
- Stopped authority, own cookie and cookie-less: both `(503, False, False, True, True)`, with identical bytes. The payloads are escaped (`&lt;/textarea&gt;&lt;script&gt;`, `&#x27; onmouseover=&#x27;`), and the injected newline stays inside the textarea.
- Database fault: the same fragment as stopped (`True`).
- JSON and no-Origin with a cookie get the bare page: `(503, False, False, False, False)`.

The six cases are: row gone with its own cookie; a wrong cookie on a live, a committed and a nonexistent attempt; and no cookie on a live and a nonexistent attempt.
- **Running:** HTML all `200/8d030dbaf057d0e2`; JSON and no-Origin all `403/4b816c632fe49e97`.
- **Stopped and database fault:** HTML all `503/98752b72a3ba7cb8`. JSON and no-Origin give `503/d3e07e1938186b62` when a cookie is sent and `403` when it is not. That split follows the caller's own cookie, not the row.
- **Timing (median ms):**
  - stopped: 7.4–8.5;
  - database fault: 8.7–9.9;
  - running, cookie-bearing: 29.4–35.2 on the first run and 25.0–32.3 on a second run in reversed order. Which case was slowest flipped between runs (row-gone first, then wrong-cookie-live), so it is noise and no state signal;
  - running, cookie-less: about 18–21, because cookie-less requests skip `submit`. That is the caller's own choice.

**5. Proven-sent `AuthorityLost`.**
- By reading: it comes only from `key()` or the issuance-signature check, both after the verifier passes, or from stored-row validation. All of those depend on server key state or the row's contents, not on anything the request controls.
- I drove it by clearing the keys:
  - the holder gets `503 d3e07e…` in both HTML and JSON;
  - a forged cookie on that committed row and a forged cookie on a nonexistent attempt give the same answer: HTML `503 395b61e1…`, JSON `403 4b816c63…`.

So the 503 is seen only by the cookie holder, and it reveals nothing about rows the caller does not hold.

**6. Storage.** Across the CLOSED, cap-closed, database-fault and stopped paths, producer calls were `0`. A `pg_dump` of 171,993 bytes contains none of the probe words (`[]`). As a positive control, a committed report's words are found in the same dump (`True`).

## BLOCKING
**None.**

## Advisory
- **A1. Whether the new read-only echo on the general error handler (:491-494) tells the truth depends on `submit` routing every commit with an uncertain outcome to `CommitUnconfirmed`.** Today that routing covers a missing sqlstate or `08*`. A commit-time error with any other sqlstate is now answered "unsent".
  - Cure: a witness that fails the commit itself, written before anyone widens that routing.

## Could not verify
- A timing comparison over a real network, or with enough samples to settle the noise: in-process only.
- A commit-time database fault: not driven.
- Python 3.14 here, not CI's 3.12.

SAFE
