*Saved verbatim by the orchestrating hand from worker 4937's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:38 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The hand verified before saving: HEAD `e31361ace` on `claude/fd1c-python-4937` over `410cb41a0`, tree clean (0 lines with --ignored), numstat 9/6 53/12 23/2 197/0 as the table says, journey 1 unchanged at `fb3aea824dd8ecfc`, no upstream (not pushed).*

# MAKER 4937: FD1c follow-up, door 4897's B2 option 2. A dead attempt keeps the person's words

**Where and how.** Worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-r3`, branch `claude/fd1c-python-4937`, built on `410cb41a0`. HEAD is **`e31361ace3ad5c98b1fcc892747d4d236453735f`**: local only, **not pushed**, nothing fetched, no `session.py`, no full oracle. `git status --porcelain --ignored` prints 0 lines and the 4937 container count is 0 (11:36 IST by `date`). Python here is 3.14.3 and CI runs 3.12, so this is not the same oracle. Every run used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4937`, one module per shell call.

## Commit

`e31361ace` "FD1c: a dead attempt keeps the person's words …", ending with the brief's unbroken trailer paragraph.

| numstat | file | sha256[:16] | lines |
|---|---|---|---|
| 9/6 | ARCHITECTURE_MAP.md (regenerated) | `6bab10f2807f9eee` | 1684 |
| 53/12 | packages/spine/api/member_front_door.py | `dd9a956d882556bb` | 495 |
| 23/2 | packages/spine/intake/web_attempts.py | `7491ec9285e69aa9` | 827 |
| 197/0 | packages/spine/tests/test_fd1c_native_gate.py | `fb898e80df6b10e9` | 1043 |

Journey 1 is unchanged at `fb3aea824dd8ecfc`.

## What was built

- **`web_attempts.submit`.** A new `AttemptDead(Unavailable)` is raised when the row lookup or `eligible` fails: the row is gone, the cookie does not verify, the attempt is CLOSED or expired, or its generation is old. It is **not** raised for a COMMITTED row that the request's own cookie proves (`verifier` matches). That attempt was sent, so the existing 503 stays. A wrong cookie gets the same answer whatever the row is, so nothing about the attempt's state leaks.
- **`report_submit`.**
  - A cookie that is missing or malformed no longer refuses before the body is read. The body is parsed first, then `AttemptDead` is raised.
  - On `AttemptDead`, a page request whose `Origin` equals the campus origin goes to `rescued()`.
  - JSON requests and requests with no Origin answer exactly as before: 403 when the cause was `AuthorityLost`, otherwise 503.
- **`rescued()`.**
  - It calls `attempts.issue` (the same rules as `GET /report`) and `form_state`.
  - It renders "Send a report" with the sentence, then `correction_form(fresh, challenge, values)`. That is the 422 refill path, escaped. It sets the new attempt's cookie.
  - If issuance fails for any reason, it renders `unavailable(RESCUE + readonly_words(values))`.
- **Two helpers lifted out of existing code, output unchanged:** `readonly_words` (from the 409 path) and `attempt_cookie` (from `report_entry`).

## Witnesses: red first, then green (verbatim)

Five new tests. Red (5 run): `Ran 5 tests in 16.484s` / `FAILED (failures=4)`.

- **(a)** `test_a_dead_attempt_keeps_the_words_in_a_fresh_form`. Red: `AssertionError: 403 != 200 : <!doctype html>…<title>Request unavailable</title>…`. It covers:
  - row deleted as superuser, then POST: 200, words refilled, the sentence above the form, a fresh cookie, delta 0;
  - a cookie-less POST on a live attempt: the same answer;
  - another attempt's cookie on a COMMITTED attempt: the same answer;
  - the resend: 303 to the fresh receipt, delta 1, fresh row COMMITTED.
- **(b)** `test_a_restart_keeps_the_words_in_a_fresh_form`, using `_serve(T1)` as the existing restart witnesses do. Red: `AssertionError: 503 != 200 : …<title>Receipt cannot be confirmed</title>…`. After a restart, the old attempt's POST is rescued with delta 0; the resend gives 303 and delta 1; an attempt committed before the restart still answers 503 with no form.
- **(c)** `test_a_dead_attempt_with_issuance_closed_echoes_the_words`. The cap is closed with `dataclasses.replace(profile, live_issued_limit=1)` plus one live attempt. Red: `AssertionError: 403 != 503 : …Request unavailable…`.
- **(d)** `test_the_rescued_words_are_escaped_and_nothing_is_stored`, using family 6's `ADVERSE` string. The producer's call_count is 0. Red: `AssertionError: 403 != 200 : …`.
- **(e)** `test_every_refusal_still_answers_on_a_dead_attempt` was green before, as a guard. On a dead attempt each of these answers as before, with no set-cookie, no form and no echo: wrong Origin 403, no Origin 403, JSON 403, missing token 403, oversize 413, unknown field 400, text/plain 415. A forged token on a live attempt gives 403 and the row stays ISSUED.

Green: `Ran 5 tests in 16.904s` / `OK`.

## Sabotages (one test each; each restored, `cmp` 0 after every one)

| sabotage | test | result |
|---|---|---|
| S1: the rescue call restores the 403 | (a) | `Ran 1 test in 16.292s` / `FAILED (failures=1)`, `AssertionError: 403 != 200` |
| S2: the closed branch restores the 403 | (c) | `Ran 1 test in 16.872s` / `FAILED (failures=1)`, `AssertionError: 403 != 503` |
| S2b: the closed branch drops the words (`unavailable()`) | (c) | `Ran 1 test in 16.324s` / `FAILED (failures=1)`, `AssertionError: Lists differ: [] != ['<script>alert(\'fictional\')</script>&"\' 🧭', 'member@example.edu', '']` |
| S3: submit re-raises instead of `AttemptDead` | (b) | `Ran 1 test in 16.940s` / `FAILED (failures=1)`, `AssertionError: 503 != 200` |
| S4: a lost cookie restores the 403 | (a), line 715 (cookie-less leg) | `Ran 1 test in 17.459s` / `FAILED (failures=1)`, `AssertionError: 403 != 200` |
| S5: the proven-commit exclusion disabled | (b) | `Ran 1 test in 16.681s` / `FAILED (failures=1)`, `AssertionError: 200 != 503 : …<title>Send a report</title>` |
| S5b: the exclusion trusts state without the cookie | (a), line 728 (crossed leg) | `Ran 1 test in 16.346s` / `FAILED (failures=1)`, `AssertionError: 403 != 200` |
| S6: every dead request is rescued | (e) | `Ran 1 test in 16.255s` / `FAILED (failures=2)`: `(refusal='no Origin') 200 != 403` and `(refusal='JSON') 200 != 403` |

## Modules on HEAD

| module | rc | result |
|---|---|---|
| test_fd1c_native_gate | 0 | `Ran 21 tests in 49.342s` / `OK` |
| test_journey_1_member_reports | 0 | `Ran 1 test in 19.357s` / `OK` |
| test_health_seam | 0 | `Ran 31 tests in 16.564s` / `OK` |
| test_damper | 0 | `Ran 57 tests in 19.940s` / `OK` |
| test_api | 0 | `Ran 23 tests in 35.751s` / `OK` |
| test_suite_integrity | 0 | `Ran 6 tests in 35.703s` / `OK` |
| test_tenancy_guard (added: my test adds one SQL statement, `_kill`'s DELETE, which carries `tenant_id = %s`; the inherited wall requires this run) | 0 | `Ran 11 tests in 16.923s` / `OK` |
| `tools/archmap.py --check` | 0 | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. Before regenerating it read `542` vs `545` public symbols; three new symbols were added and five route lines moved. |
| test_access_matrix | 1 | `Ran 6 tests in 16.095s` / `FAILED (failures=3)`: the standing three (no-write, granted-cell, totals `6 != 5`) |
| test_stranger | 1 | `Ran 34 tests in 1.367s` / `FAILED (errors=44)`. `uniq -c`: `44 Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py` |

## Prose added (every sentence)

**Member-facing:** "Your earlier draft could not be sent as it was; your words are below, unsent. Check them and send again." (`member_front_door.py` `RESCUE`)

**Comments and docstrings:**
- `RESCUE` comment: "Door 4897's B2, option 2: above the words a dead attempt's POST gives back."
- `rescued` docstring: "Door 4897's B2, option 2: the person's words, from their own request, in a fresh attempt's form; if none can be issued (the same rules as GET /report), read-only on the 503 page. Nothing from the dead attempt is sent or stored."
- Lost-cookie comment: "a browser that lost the cookie still holds the words".
- `AttemptDead` handler comment: "Only a well-formed page request from the campus's own Origin gets its words back (no pre-filled form for another site); anything else answers exactly as before."
- `AttemptDead` docstring, quoted in the commit.
- `submit`: "Door 4897's B2, option 2. A wrong cookie gets the same answer whatever the row, so it learns nothing."
- `submit` ponytail: "a row deleted with its clock cannot say it was COMMITTED, so a resend after that clock is offered as unsent; keeping the attempt id and state past it is the upgrade, and a retention decision."
- The new tests' docstrings.

No existing sentence changed.

## The sentence-register question

- **Console guard.** `test_console_panel_sentences` scans only `web/src/console/*.tsx` (`CONSOLE`, line 132; `console_surfaces()`). `UNRULED_SURFACES` names six console TSX files. The native pages are outside its subject, so I did not run it.
- **Member surface floor.** `test_member_surface_floor` scans `web/src` for the SPA's 911 line, not the native pages.
- **Who pins native sentences.** Only `test_fd1c_native_gate` pins them; the receipt set is at :472, and family 12 is unchanged.
- **Notice register.** `notice_templates` is the store for notice bodies (selection by notice shape, cite required). Page copy is not in it, so **by reading, no register row is needed, and I did not stop.**
- **Where the sentence stands under the rulings.** It renders inside `<main>` beside the existing "DRAFT — not seated" mark. Ruling 147 (`exchange/RULINGS_2026-09-30.md:174`, the hand's reading) has member pages built functional, carrying the mark until his design round. Ruling 214 (`:504`) names the emergency line, the receipt, the status door and the STOP confirmations; this sentence is none of those by a plain reading. Whether it needs a design round or reviewed variants is the hand's decision.

## Not done, or done differently, and why

- **The brief's "matrix the module already has" does not exist.** The module had no POST refusal tests, so I wrote one: witness (e).
- **"Foreign cookie" read as the GET refusals.** Families 4 and 12 still answer 503, unchanged. On a POST, a cookie that does not verify is a dead-attempt case, as the design lists. If the hand meant the POST too, it is a one-line change, and S5b is the witness.
- **Not offered as unsent: a commit the cookie proves (my addition).** Without this, a restart would offer a sent report as "unsent". S5 witnesses it.
- **Origin required for the rescue (my addition).** Modern browsers send Origin on every POST. Without it, the old 403/503 answers.
- **JSON keeps its old answers.**
- **Unbound deployment (no campus context):** not rescued. There is no trusted origin to check, so the POST answers the existing 503 without reading the body.
- **Authority stopped (`stop_and_wait`):** the lease fails outside the wrap, so the old 503 stands. This is outside the brief's four cases.
- **One status changed for a combined fault:** a missing cookie together with a malformed body now gets the body's status (413/415/400/403) instead of 403. It is still refused and echoes nothing.
- **Known ceiling (marked `ponytail:`).** A COMMITTED row deleted at its metadata clock, about 30 days, is rescued as "unsent" if resent after that.
- **On the 503 page,** the sentence's "send again" has no form beside it. This is the hand's wording, kept verbatim.
- **No log line on a failed rescue issuance.** `GET /report` already logs a closed cap.
- **Other paths I did not touch:** CHECKER_CHANGES, PROVISIONAL_SETTINGS, stranger_sources, 0129, canon. Not pushed.
- **Disclosed slip:** test commands use `cd W || exit 1` inside scratch scripts, guarded so nothing runs if the `cd` fails.

## Revert

`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-r3 revert --no-edit e31361ace3ad5c98b1fcc892747d4d236453735f`

**Branch sha:** `e31361ace3ad5c98b1fcc892747d4d236453735f` (local, not pushed).
