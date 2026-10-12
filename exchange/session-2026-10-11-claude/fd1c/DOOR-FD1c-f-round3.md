*Saved verbatim by the orchestrating hand from worker 4942's third SubagentHandback message, round 3 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:40 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR 4942, round 3: security re-check of `217e84054`

The commit-time cure holds: nobody else's state leaks, the receipt is always the person's own, and no report is lost or doubled.

**How I tested:** the tip is `217e84054d0514811bfbedde067aee60ca9d7c05`, with 0 porcelain lines before and after. I ran with `python3 -P` and `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4942`. To fail the COMMIT I patched `psycopg.Transaction.__exit__` on `submit`'s main transaction only, with `AdminShutdown` (57P01). Scratch is deleted. Container count for 4942: `0`.

**1. The window.**
- **Error after the last write, before the flag:** the transaction rolls back (rows `ISSUED`, reports delta `0`).
  - `RuntimeError`, no sqlstate: goes to `CommitUnconfirmed`, then `503 d3e07e1938186b62`, the bare page.
  - `SerializationFailure` 40001: read-only words under "unsent". That is true, because nothing committed.
  - In both cases, resending the same attempt gives `303` and reports +1 exactly.
- **Fault at COMMIT, report landed:** HTML `200` receipt, JSON `200`, row `COMMITTED`, +1, no words echoed.
- **Fault at COMMIT, not landed:** `503 d3e07…`, no words, row `ISSUED`, the words appear 0 times in the dump. Resend gives `303`/`201` and +1 once.
- **Fault inside the fresh read:** landed or not, `503 d3e07…`, bare. Resend gives `303` to `/report/attempts/<own>/receipt`, and the total delta stays `1`.

The producer only nests a savepoint on the caller's connection (`damper.py:742ff`, `conn.transaction()`), so a rollback undoes its writes.

**2. Inducing the commit path.** `committing` is set only after `eligible` and `authenticate_challenge` have passed, so a caller without the cookie never reaches it. With the fault armed, strangers (forged cookie, another attempt's cookie, no cookie) all see:
- fault fired `0`;
- HTML `200 91b7444086f6dd76`, identical normalised bytes for all three;
- JSON `403 4b816c632fe49e97`.

Only the holder ever sees a branch difference, and that difference is about the holder's own attempt.

**3. Whose receipt.**
- `receipt(conn, ctx.tenant_id, attempt, secret, …)` re-verifies the request's own cookie against the request's own attempt (`eligible(secret=…)`).
- On the landed answers, `own id in body True`. Besides the campus id, HTML carries one id and JSON carries two (the attempt and the report).
- A crossed cookie never reaches this read: `C id in body False`.

**4. Storage and logs.**
- Producer: `1` per holder send (it runs before the commit), `0` for strangers.
- `pg_dump`: words from not-landed sends `0`, stranger words `0`. Landed words are present, as they should be.
- No `member_front_door` log line was emitted on these paths, and no words appear in any server log line.

**5. Round-2 rescue checks, re-run on this tip.**
- Origin: exact `200`; exact,foreign `403`; empty,exact `403`. The 403s carry no cookie, form or echo.
- CLOSED with its own cookie: `503`, no form, no words.
- Six cases:
  - HTML all `200/8d030dbaf057d0e2`, the same hash as round 2;
  - JSON and no-Origin all `403/4b816c632fe49e97`;
  - medians: cookie-bearing 26.0–27.7 ms, cookie-less 18.9–21.2 ms. The split follows the caller's own cookie.

## BLOCKING
**None.**

## Advisory
- **A1. After a commit-time fault that landed, the JSON answer is `200`, where an ordinary send answers `201` or `202`.** The status comes from the existing `CommitUnconfirmed` handler (`member_front_door.py` :465-471). Only the holder sees it.
  - Cure: answer `201` or `202` from `initial_disposition`, if clients key on the status.

## Could not verify
- A real lost COMMIT acknowledgement over a network; I simulated the fault in-process.
- Whether a holder's content could make the deferred `card_hold_consistency` trigger fail at COMMIT (`0126:174-175`). Either way it would touch only the holder's own attempt.
- Python 3.14 here, not CI's 3.12.

SAFE
