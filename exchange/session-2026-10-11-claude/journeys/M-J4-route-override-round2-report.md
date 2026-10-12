*Saved verbatim by the orchestrating hand from worker 4946's second SubagentHandback message, round 2 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:46 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The hand verified before saving: `ad3427108` over `651ff8e81`, tree clean, numstat as stated, the deadline predicate present in `escalation.py`, `UnknownDesk` present, not pushed.*

**MAKER 4946, round 2: B1 is cured and A1–A4 are done.** One local commit `ad3427108` on top of `651ff8e81`, branch `claude/j4-route-override-4946`. Not pushed. Tree is clean. Container count for 4946 is `0`. Runs were on Python 3.14.3; CI uses 3.12.

**Numstat**
- `packages/spine/route/apply.py` 41/17 · 725 lines · `5f9821b7788dc189`
- `packages/spine/escalation.py` 8/0 · 436 · `1fae75714206f1f8`
- `packages/spine/api/console_api.py` 5/2 · 3657 · `38f8dc5c5a096685`
- `packages/spine/tests/test_route_override.py` 120/13 · 348 · `be841af5fe4ed446`
- `ARCHITECTURE_MAP.md` 2/1 · 1620 · `65e291fb0fefa998` (regenerated for the new `class UnknownDesk`)

**The SQL hunk (B1), in `escalation.py`'s routed-unassigned subselect**
```
             "    AND s.literal = 'route.resolved' "
+            "    AND s.payload ? 'ack_deadline' "
             "  ORDER BY s.created_at DESC, s.staging_seq DESC LIMIT 1) r "
```
- A re-routed card now keeps the graph's sealed clock; the override restarts nothing.
- A hand-placed card still falls to the 240-minute row: none of its seals carries a deadline.
- No existing flow changes: before this branch, no card had a newer seal without a deadline sitting over one with it.
- The docstring that said a re-route "cannot hold off its escalation" is corrected in place, and the correction names the false first cut.

**Other changes**
- **A1:** the refusal comment now calls the decision unruled, quoting "someone is working; that decision is unruled" (checked at `fix_plan.md:21275–21276`). It names item 16 of the founder's batch (checked at `FOUNDER-BATCH-2026-10-11.md:183`).
- **A3:** acknowledgment is checked before the flag, and the unused `reroute` parameter is dropped from `_no_override`.
- **A4:** a re-route must name a duty seat in the graph release in force, or it is refused 422 with a new `UnknownDesk` (a `ValueError`). The assign route answers a ghost seat with 409 ("a CONFLICT with the directory"), so 422 here departs from that precedent; I followed your instruction. Placement from `routing_exception` stays unvalidated, as before.

**Red first, on `651ff8e81`** (`FAILED (failures=2, errors=1)`)
- B1: `AssertionError: 1 != 2 : {'notice_tasks': 0, 'card_tasks': 0, 'ack_tasks': 0, 'routed_tasks': 1}`
- A3: `Tuples differ: (409, "this card is already routed (it is 'active'): movi[122 chars]ten") != (409, "this card's work has been acknowledged (resolve 'a[158 chars]ten")`
- A4: `KeyError: 'detail'` (an unknown desk answered 200)

**Green:** `Ran 3 tests in 56.469s` / `OK`

**Sabotages, each restored to the cured hash afterwards**
- Deadline predicate removed: `AssertionError: 1 != 2 : {… 'routed_tasks': 1}`
- `NOT harm_correction` removed (A2, which survived the door's sabotage before): `Lists differ: [(False, 'seat-loop-annex-desk'), (True, 'seat-loop-annex-desk')] != [(False, 'seat-loop-annex-desk'), (True, 'dean-rivera')] … the confession lost the human who approved it`
- Duty-seat check disabled: `KeyError: 'detail'`

**The new witness** (`AReRouteKeepsWhatItDoesNotOwn`): two cards are routed with a deadline already due. One gets a real confession: notice approved, correction by `dean-rivera`, apology posted by `ops-lead`. A named human answers both clocks, then re-routes the confessed card. After the re-route the confession's owner is still `dean-rivera`, and the next beat escalates both cards.
- Each class now adds `seat-loop-annex-desk` as a duty seat in the campus's release.

**AST check of the test module:** 33 base assertions, all present at the tip; 19 added. One expected *value* changed, as A3 requires: the plain refusal on an acknowledged card is now `ACKNOWLEDGED` where it was `ALREADY_ROUTED`. No other test module was touched.

**Module runs, all exit 0**
- governed_handoff, run first in the background and waited for: `Ran 91 tests in 614.552s` OK
- route_override 3 · route 29 · triage_exits 36 · workorder 76 · journey_2_operator_accepts 1 · tenancy_guard 11 · access_matrix 6 · console_route_guard 9 · human_act_actor 10 · suite_integrity 6 — each OK
- No `test_escalation*` module exists. I ran `test_stale_clock` instead, since it is the routed-unassigned arm's own witness: `Ran 21` OK.
- `archmap --check`: "byte-equal to regeneration".

**Operator-facing sentences changed**
- New 422: "that owner is not a duty seat in the graph release in force: a re-route hands the card to a desk the graph knows, because every live notice shows the owner it seals. Nothing was written"
- An acknowledged card now gets the acknowledgment sentence whether or not the body carries `override: true`. It no longer points at the flag.

**Problem found and fixed: `test_stale_clock` leaks its database.** Its `tearDownClass` never calls `stop_db`, so `spine-intake-test-pg-4946` was still up after its run (created 13:43:45 IST). I removed my own container with `docker rm -f -v` (db_util's `_RM`) and the count is now 0. In round 1 a later module's `start_db` had removed it silently. The leak is outside this unit, and I did not fix it.

**Not run:** test_living_loop, test_paging and test_console_dispatch, which also read the routed clock (the brief did not list them); test_capability_ledger; the full oracle.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/j4-route-override-4946 revert --no-edit ad342710825410a8587d73a5fcc728071aa9d109`

ad342710825410a8587d73a5fcc728071aa9d109
