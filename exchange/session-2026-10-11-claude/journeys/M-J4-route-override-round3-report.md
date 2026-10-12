*Saved verbatim by the orchestrating hand from worker 4946's SubagentHandback message (round 3; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 14:43 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

**MAKER 4946, round 3: A1 and A2 done; A3 not done because it would break existing tests.** One local commit `f60cb8705` on top of `ad3427108`. Not pushed. Tree is clean. Container count for 4946 is `0`, including `test_stale_clock`'s leftover, which I removed.

**Numstat**
- ARCHITECTURE_MAP.md 1/2
- console_api.py 4/5
- escalation.py 3/1
- route/apply.py 9/8
- test_route_override.py 1/1

**A1: a desk outside the release now answers 409.** The refusal takes the same 409 path as the assign route, with the same sentence. The `UnknownDesk` class that carried the 422 is removed.
- Red, the updated witness run on `ad3427108`'s code: `AssertionError: Tuples differ: (422, 'that owner is not a duty seat in the[146 chars]ten') != (409, …)`
- Green: `Ran 3 tests in 52.534s` / `OK`

**A2:** the `escalation.py` comment now says only a hand-placed card falls to the 240-minute row; a re-routed card keeps the graph's sealed deadline. The old words are struck, not deleted.

**A3: not done.** The precondition you set fails. Six existing store-level placements name `seat-locksmith-day`, which no graph release in their tests holds: test_route:837, test_stale_clock:450, test_verification:800 and :944, test_workorder:2664 and :2763. In test_console_text_boundary, `test_A1_…` runs first and seeds a newer release (`u2i-graph/v1`) without `seat-facilities-oncall`, so the later lawful placement would be refused.
- I measured it with a probe that applied the check to placements, then reverted it:
  - `test_stale_clock`: `FAILED (errors=1)`, on `test_an_OVERRIDE_routed_card_falls_to_the_RATIFIED_240_minute_row`
  - `test_console_text_boundary`: `FAILED (failures=2)`, on `control='the lawful body'`
- So a ghost placement still answers 200. That limit is written as a `ponytail:` note in `override()`'s docstring. The fix is for those fixtures to add their desk as a duty seat, which means editing existing tests; that is your call.

**Modules, all exit 0**
- governed_handoff (background, first) `Ran 91 tests in 616.398s` OK
- route_override 3 · route 29 · triage_exits 36 · workorder 76 · journey_2 1 · stale_clock 21 · tenancy_guard 11 · suite_integrity 6
- archmap: "byte-equal to regeneration"

**AST check of the test module:** 52 assertions before and after. The only base assertion changed is `(422, UNKNOWN_DESK)` → `(409, UNKNOWN_DESK)`.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/j4-route-override-4946 revert --no-edit f60cb8705abfeea76adbab265b6b6e4ae1296587`

f60cb8705abfeea76adbab265b6b6e4ae1296587
