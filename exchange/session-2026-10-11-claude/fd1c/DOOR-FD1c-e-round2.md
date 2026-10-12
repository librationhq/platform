*Saved verbatim by the orchestrating hand from worker 4941's second SubagentHandback message, round 2 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:22 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR 4941, round 2: `80ed230a3` over `e31361ace`

**Tree:** HEAD `80ed230a396eb2a97f06fe85312e920898ed37c4`, `0` porcelain lines before and after. Numstat 7/6, 29/11, 17/9, 101/7, matching the brief.

**Method:** the same probe run on `git archive` copies of the new tip and of round 1 (r1), with `PYTHONPATH` as in round 1. Local Python is 3.14.3.

**Verdict: SAFE, with one advisory (A1) that the hand should read before landing.** In three cases the 503 page calls a received report "unsent". It is a wording fix, and the wording is the hand's, so it is advisory and does not block.

## 1. CLOSED counts as sent
- Code: `web_attempts.py:598` tests `in ("COMMITTED", "CLOSED")`, `:601` raises `AttemptSent`, and the `AttemptDead` docstring no longer lists CLOSED.
- New tip: `CLOSED own cookie: status=503 lead=- forms=0 readonly=0 delta=0`, `set-cookie: False`, title `['Receipt cannot be confirmed']`.
- r1, same case: `200 lead=OLD forms=1`.

## 2. The two leads, read as the person
- **Fresh form gets `RESCUE` (:51), and it is true in every case:**
  - deleted ISSUED, lost cookie on COMMITTED, crossed cookie, expired ISSUED, restart ISSUED: each `status=200 lead=RESCUE forms=1 delta=0`.
  - restart, proven COMMITTED: `503 lead=-`.
  - cap closed, deleted ISSUED: `503 lead=RESCUE_CLOSED readonly=3`.
- **`RESCUE_CLOSED` (:54) says something false in three cases where the earlier send landed:**
  - `cap closed, lost cookie on COMMITTED: status=503 lead=RESCUE_CLOSED readonly=3`
  - `stopped, COMMITTED own-cookie resend: status=503 lead=RESCUE_CLOSED readonly=3`
  - `db fault, COMMITTED own-cookie resend: status=503 lead=RESCUE_CLOSED readonly=3`
- In those three cases the page says "Your words are below, unsent … send them later from the report page", which invites a duplicate. It also contradicts the standing line beneath it: "does not establish whether an earlier submission was received".
- **The last two are a regression.** On r1 both answered `503 lead=- readonly=0`, the bare and honest page.

## 3. The bare 503 now keeps the words
| fault | same-Origin page request | JSON | no Origin |
|---|---|---|---|
| stopped authority | `503 lead=RESCUE_CLOSED readonly=3` | `503 lead=- readonly=0` | `503 lead=- readonly=0` |
| database fault | `503 lead=RESCUE_CLOSED readonly=3` | `503 lead=- readonly=0` | `503 lead=- readonly=0` |

On r1, every one of these was `lead=- readonly=0`.

## 4. `AttemptSent` (:57)
- **Reachable without tampering:** yes, but only under a read owner that certifies an earlier generation whose key is gone. I drove that and got `status=503`, title `['Receipt cannot be confirmed']`; r1 gave `403 ['Request unavailable']`.
- **Not reachable in the fictional binding,** because its read owner refuses old generations (`app.py` `read_owner`).
- **No leak:** `AttemptSent` needs the request's own cookie to verify, so only the owner can see the difference. A stranger's request gets `AttemptDead` whatever the row's state.
- **Not weakened:** the 503 page is the more honest answer to a proven-sent request.

## 5. AST comparison of the test module
- **What I counted:** every method of `NativeFrontDoor` and the `Page` class, compared with `ast.dump` with no attributes.
- **Base (`410cb41a0`):** 31 `NativeFrontDoor` methods plus `Page` (4 methods). Changed in the new tip: `0`; missing: `0`.
- **Test counts, base / r1 / new tip:** `16 21 23`.
- **Round-1 functions:** I compared statement lines, with whitespace stripped. Exactly one line is removed: `self.assertLess(main.index(RESCUE), main.index('<textarea readonly'))` in (c).
- **Assertions added:** (b) `+2`; (c) `+5`, plus `assertLogs`.
- **(e):** its `cases` dict shows as one changed line. r1 had 7 entries and the new tip has 8; all 7 old entries are identical, and the one added is `two Origin headers`.

## 6. Modules on the new tip
| run | result |
|---|---|
| test_fd1c_native_gate | `Ran 23 tests in 57.460s` / `OK` |
| test_journey_1_member_reports | `Ran 1 test in 22.048s` / `OK`; sha256 `fb3aea824dd8ecfc…` |
| test_api | `Ran 23 tests in 39.127s` / `OK` |
| test_health_seam | `Ran 31 tests in 18.219s` / `OK` |
| test_suite_integrity | `Ran 6 tests in 39.568s` / `OK` |
| test_tenancy_guard | `Ran 11 tests in 18.999s` / `OK` |
| archmap `--check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |

## BLOCKING
**None.**

## Advisory
- **A1. `RESCUE_CLOSED` calls a received report "unsent" in the three COMMITTED cases in item 2.**
  - The lead is shown wherever a fault stops the server from reading the row, so it cannot know whether the earlier send landed.
  - My own round-1 A3 wording and A4 cure caused this.
  - I weighed it as blocking. I hold it advisory because the wording is the hand's, no words are lost, and the cases are rare. It is still a regression from r1 for two of them.
  - **Cure (hand's wording):** add "If you already have a receipt for it, it was received." after the first sentence of `RESCUE_CLOSED`, plus a witness for a COMMITTED own-cookie resend under a stopped authority.

## Could not verify
- Behaviour under Python 3.12.
- Real-browser behaviour.
- End state: container count for 4941 `0`, scratch deleted (`0`), tree `0` lines (12:21 IST).

SAFE
