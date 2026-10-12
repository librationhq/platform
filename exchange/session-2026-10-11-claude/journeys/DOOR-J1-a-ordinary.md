*Saved verbatim by the orchestrating hand from worker 4950's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:51 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

DOOR 4950: I reviewed `claude/j1-intake-doors-4943` at `76f099ea3`, two commits over `a2eed0dfb`. Every run used Python 3.14.3. The worktree's `git status --porcelain --ignored` showed 0 lines both before and after. I changed no file in any checkout.

**1. The outage, driven by me.** I used my own script, with the container stopped by `docker stop` and a matched number (+15550142) and an unmatched one (+15550147). The brief names `test_health_seam` for the stop helper, but that pattern actually lives at `test_worker_seams.py:731`.
- `web: 503 {"detail":"The report could not be recorded right now; nothing was saved. Please try again in a few minutes. If this is an emergency, call 911 or campus safety now."}`
- An SMS report (matched or not), a fire message, and HELP (matched or not) all got `503 {"reply":"If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your message could not be recorded right now; nothing was saved. Please send it again in a few minutes."}`
- STOP and UNSUBSCRIBE got `503 {"reply":"If this is an emergency, call 911 or campus safety now. Your STOP could not be recorded right now. Please send STOP again in a few minutes."}`. START and YES got the same reply with START in place of STOP.
- INFO got `200` with the normal help reply.
- `matched==stranger bytes: True` held for HELP, STOP, START, UNSUBSCRIBE and YES. `received in any 503: False`.
- After restart I counted all 77 tables: `rows after restart == before: True {}`.
- Log at DEBUG, 44 lines, from three loggers (`asyncio`, `httpx`, `packages.spine.api.app`). Every sent body, `member-d4950`, `example.edu`, `15550142` and `15550147` grepped `False`. `INFO` matched only as httpx's log-level name, which a second run without the database confirmed. The only WARNING lines were `a member_web report could not be recorded: OperationalError` and the member_sms report and consent lines, each naming the error class only.

**2. The save boundary.** `except WORLD` wraps `_conn()` plus `submit_report` (web `app.py:715`, which also covers the overlay read; SMS `:905`). Consent is wrapped at `:843`. Driven by mock:
- A WORLD error raised inside `submit_report` (`OperationalError`, `InterfaceError`, `OSError`) answers 503 on both doors, with no new rows.
- `IntegrityError` and `ValueError` raised there answer 500 on both doors.
- A WORLD error after the save returned answers 500 with the row landed (+1 report), on both web (`AFTER submit (conn closed)` and `(elevated raises)`) and SMS (`(elevated raises)`). This is the maker's S6.
- `submit_report` commits inside its own `conn.transaction()` on an autocommit connection (`damper.py:782`). The `ponytail:` ceiling is honest and named: if the commit's answer is lost, a "nothing was saved" may sit beside a saved row, and a resend costs a duplicate, never a loss. Consent writes only on a change (`app.py:1060–1094`), so a resend changes nothing.

**3. Red first.** I took a `git archive a2eed0dfb` copy of `packages` and `db` only, so no walled path was extracted, and laid the tip's two test files over it. `diff -rq` against the tip copy showed only `app.py`.
- On main's code: `test_api` gave `FAILED (failures=12)`: `500 != 503`, the four consent subtests `500 != 503`, the six blank-body subtests `500 != 422` / `500 != 400`, and the tripwire `…was still received. Your report was received.…`. `test_sms_help` gave `AssertionError: 500 != 503`.
- On the tip: green (item 7).
- S2: 2 failures (outage test and HELP test), `{'reply': 'Your message could not be recorded right [59 chars]…`.
- S3b: `'j1-dead' unexpectedly found in '…`.
- S8a: 2 failures (STOP, both numbers).
- My D1 (log the sender's number in the 503 warning): `Ran 41 tests … OK`, so nothing caught it.
- My D2 (widen the web catch to `except Exception`): `Ran 41 tests … OK`, so nothing caught it.
- After each sabotage `app.py` was restored byte-equal (`cc131a13b02b3093`).

**4. Empty bodies.** `" "`, `"​"`, `"\n\t"` and `""` each got `422 {"detail":"Invalid report input."}` on the web door and `400 {"detail":"Invalid inbound message."}` on SMS. In every case `conn_opened=False`, `rows_unchanged=True` and `has_reply=False`. The docstring at `app.py:807` now lists the case. The door uses the same `has_visible_character` as `damper._validate:450`.

**5. The redirect constant.** On the tip, "still received" appears only in history: the comment at `app.py:254`, the docstring at `test_api.py:684`, a code comment at `test_journey_1…:442`, and `evidence/maps/personas-2026-09-24.md:138`. No code reads the dropped clause. The tripwire reply is `200 {"reply":"If this is an emergency, call 911 or campus safety now — do not wait for this channel. Your report was received.",…}` and equals `REDIRECT + " Your report was received."` (`True`), with `count('received'): 1`.

**6. Anti-oracle.** The comment at `app.py:270–282` is unchanged. The 503 replies for a matched and an unmatched number are byte-identical (item 1). On the normal path, STOP and START are byte-identical for matched and unmatched numbers (`True`), and `SMS_STOP_REPLY` is unchanged in the diff.

**7. Modules whole on the tip** (each exit 0):

| Module | Result |
|---|---|
| `test_api` | `Ran 28 … OK` |
| `test_sms_help` | `Ran 4 … OK` |
| `test_sms_inbound` | `Ran 13 … OK` |
| `test_deflection_channel` | `Ran 12 … OK` |
| `test_overlay_release` | `Ran 11 … OK` |
| `test_health_seam` | `Ran 31 … OK` |
| `test_damper` | `Ran 57 … OK` |
| `test_journey_1_member_reports` | `Ran 1 … OK` |
| `test_tenancy_guard` | `Ran 11 … OK` |
| `test_suite_integrity` | `Ran 6 … OK` |

`test_journey_1…` hashes `65c7ab56…13c51d`, which is its pin in `tools/stranger_sources.json`. `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.

**8. Prose.** The member-facing sentences are pasted verbatim in items 1 and 5 and match the hand's design. Test data is fictional (`+1555014x`, `example.edu`). OpenAPI: both routes declare `503 {"description": "Nothing was saved."}`, using `Refusal` for web and `SmsUnrecorded` (`reply`, required) for SMS. That is honest apart from the ceiling named in item 2.

## BLOCKING
**None.**

## Advisory
- **A1. No test checks the sender's number in the log.** My sabotage D1 survived 41 tests.
  - Cure: add the numbers (`"15550149"`, `"+15550141"`, `"+15550148"`) to the outage tests' `assertNotIn` checks over `logs.output`. The consent test also needs to capture logs.
- **A2. No test witnesses the error-class boundary.** My sabotage D2 survived 41 tests.
  - Cure: one mock test showing that an `IntegrityError` raised inside `submit_report` stays 500 on both doors.
- **A3. The SMS route has no `out is not None` guard.** By mock, a WORLD error from `conn.close()` after the commit answered 503 while the row had landed.
  - With psycopg 3.3.4 this cannot happen: `close()` → `pgconn.finish()`, which does not raise.
  - Cure: add the web route's two-line guard for symmetry.
- **A4. The web page ignores the 503 detail.** `ReportPage.tsx:76` throws on `!r.ok` and shows its own "Not received…" banner. The web page is outside this delta.
- **A5. The hand owes an `exchange/CHECKER_CHANGES.md` entry** for the `test_sms_help` base assertion (500→503, now with the whole reply). The branch does not touch the register.
- **A6. The wire gate should check the real adapter.** `WIRE_GATE_CHECKLIST.md` does not say the adapter must deliver a 503's reply. Without that, the 911 line may again fail to reach the phone (see Could not verify).

## Could not verify
- Python 3.12, which CI runs; I ran nothing on it.
- A connection lost during the commit itself; I did not induce it.
- Whether a real SMS provider sends a reply carried by a non-2xx answer. From general knowledge Twilio does not, but I did not check it here.
- The full oracle (not run, by the never-line).
- My scratch directory is deleted. The final count of 4950 containers, pasted: `0`.

SAFE
