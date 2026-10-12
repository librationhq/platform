*Saved verbatim by the orchestrating hand from worker 4950's second SubagentHandback message, round 2 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:11 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

DOOR 4950, round 2: all four fixes hold at `8b2f31ff1` (one commit over `76f099ea3`), and every module run is green; the verdict is SAFE. The worktree's `git status --porcelain --ignored` was 0 lines before and after, I changed no file in any checkout, and every run used Python 3.14.3.

**A6, the reply contract.** `SMS_REPLY_CONTRACT` is defined at `app.py:349`. It appears in the route's docstring right after "Nothing here SENDS" and in the 503 description, as rendered in the OpenAPI document: `503: Nothing was saved. The outbound seam sends the reply of every answer that carries one, 2xx or 503: a 503 whose reply does not reach the wire drops the standing 911 line, so the wire gate's acceptance must check that the adapter sends it.` The OpenAPI test pins both places (`test_api.py:550–553`). Read as the builder of the outbound seam would read it, the sentence says plainly that a 503's `reply` must be sent, and it names the wire gate's check. Two gaps remain, both advisory (A1 below).

**A1 (my D1 and D1b).** Both refusals now bite.
- D1, the sender's number added to the report-outage log line: `AssertionError: '15550149' unexpectedly found in 'DEBUG:…` (`FAILED (failures=1)`).
- D1b, the number added to the consent-outage log line: `AssertionError: '15550141' unexpectedly found in '…WARNING:packages.spine.api.app:a member_sms consent act could not be recorded: OperationalError from +15550141…`.

**A2 (my D2, the web catch widened to `Exception`).** It now goes red: `FAIL: test_a_ROW_shaped_error_inside_the_submit_stays_a_500_on_both_doors` with `AssertionError: 503 != 500 : {"detail":"The report could not be recorded right now; nothing was saved. …"}`.

**A3, the SMS door's after-save guard.** I drove a WORLD error after the commit myself: a mock calls the real `submit_report`, then makes `conn.close()` raise `OSError`.
- `A3 sms plain: 500 Internal Server Error reports 0->1`
- `A3 sms tripwire: 500 Internal Server Error reports 1->2`
- `A3 sms HELP: 500 Internal Server Error reports 2->3`

The same mock on `76f099ea3` answered 503 with the row landed (my round 1). My D3 sabotage, which disables the guard, turns the maker's test red: `AssertionError: 503 != 500 : {"reply":"If this is an emergency, … nothing was saved. …"}`. After every sabotage `app.py` was restored byte-equal (`03317ebc998ab619`).

**Modules whole** (worker 4950, all exit 0):

| Module | Result |
|---|---|
| `test_api` | `Ran 29 … OK` |
| `test_sms_help` | `Ran 4 … OK` |
| `test_sms_inbound` | `Ran 13 … OK` |
| `test_deflection_channel` | `Ran 12 … OK` |
| `test_overlay_release` | `Ran 11 … OK` |
| `test_journey_1_member_reports` | `Ran 1 … OK` |
| `test_suite_integrity` | `Ran 6 … OK` |

`test_journey_1_member_reports.py` hashes to `65c7ab56…13c51d`, equal to its pin in `tools/stranger_sources.json`. Archmap: `ARCHITECTURE_MAP.md is byte-equal to regeneration`.

## BLOCKING
**None.**

## Advisory
- **A1. The contract does not yet say how the reply reaches the provider, and the wire gate's checklist does not carry it.**
  - The reason a provider drops a reply on a non-2xx answer is written only in the code comment, not in the contract sentence. A builder could still connect the provider straight to this route and pass the 503 through. Cure: add one clause, "the provider must receive a 2xx carrying the reply, or the reply goes out through the provider's send API".
  - `WIRE_GATE_CHECKLIST.md` is unchanged, as the maker says. Cure: the hand adds a row under 2b.
- **A2. Carried from round 1.**
  - The web page ignores the 503 detail (`ReportPage.tsx:76`).
  - The hand owes the `exchange/CHECKER_CHANGES.md` entry for the HELP test's 500→503 assertion change.

## Could not verify
- Python 3.12, which CI runs.
- What a real provider does with a reply carried by a non-2xx answer.
- A connection lost during the commit itself; I did not induce it.
- The full oracle (not run, by the never-line).
- My scratch directory is deleted. The final count of 4950 containers, pasted: `0`.

SAFE
