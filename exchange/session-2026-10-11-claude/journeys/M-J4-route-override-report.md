*Saved verbatim by the orchestrating hand from worker 4946's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:42 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The hand verified before saving: `651ff8e81` on `claude/j4-route-override-4946` over `a2eed0dfb`, tree clean, numstat as stated, `reroute` and `override_reason` present in `route/apply.py`, not pushed.*

**MAKER 4946: J4 route override (P1-b).** Built on `a2eed0dfb`, branch `claude/j4-route-override-4946`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/j4-route-override-4946`. Committed locally and **not pushed**, as the brief says. Tree is clean. Container count for 4946 is `0`. Python here is 3.14.3; CI runs 3.12.

**Files** (numstat · lines · sha256/16)
- `packages/spine/route/apply.py` 84/7 · 701 · `c0b5a859d9453504`
- `packages/spine/api/console_api.py` 16/5 · 3654 · `07edf300c4b7dd89`
- `packages/spine/workorder/store.py` 6/1 · 881 · `ff5aad1c8014791c`
- `packages/spine/tests/test_route_override.py` 241/0 (new) · 241 · `1cbf691ce3b7b81c`
- `ARCHITECTURE_MAP.md` 2/1 · 1619 · `ed5b45657679efd1` (regenerated)

**Design: (i), and why.** Option (ii) would have mixed up two layers. The notice owner is a routed *desk*, a graph duty seat. Reassign moves *operator* seats, and the schema links no operator to any desk. So I took (i): `POST …/route` takes `override: true` (StrictBool). `override()` gains `reroute=`.
- On an `(active, owner_assigned)` card it seals `route.resolved`, which is `_literal("manual_route")`, so no new word and no migration.
- In the same transaction it moves `owner_ref` on the card's live, ordinary notices. Confession notices keep their approving human.
- The card's state tuple does not move, so no statespec action runs.
- A `routing_exception` card is placed exactly as before.

**The sealed event:** `{"owner_ref": <new desk>, "override_reason": <reason>, "overrides": "route.resolved", "_actor": {"type": "human", "ref": <session handle>}}`.

**Red on main** (`red1.log`, 8 failures):
- `-  "'manual_route' expected the card in 'routing_exception' and found 'active': "` / `'something else has moved it, …'`
- `- (422, [{'loc': ['body'], 'msg': 'Invalid input.', 'type': 'extra_forbidden'}])`
- `FAILED (failures=8)`

**Green:** `Ran 2 tests in 37.670s` / `OK`. The test checks:
- 200 and the exact payload above.
- The notice now names the new desk.
- The card's state is unchanged.
- The work order row and packet are unchanged.
- The escalation already open stays open, and no second one is opened.
- `_skeptic`: the published verifier, run in its own process with the CA and the chain head pinned, says GREEN. The chain shows `system_job` routing to `seat-loop-desk`, then `human dean-rivera` routing to `seat-loop-annex-desk` with the reason.

**Sabotage reds:**
1. Notice owner not moved: `AssertionError: Lists differ: ['seat-loop-desk'] != ['seat-loop-annex-desk']`
2. Reason dropped from the seal: `+  'override_reason': '…', … : the override is not recorded with its reason and its seat`
3. Session guard replaced: `AssertionError: 200 != 401`, plus `{'_actor': {'ref': 'anonymous', …`
4. My packet-reader fix reverted: `Redac[…]ons=(), … != …ons=('space-loop-hall',) … : the work order lost the place it describes`

After each sabotage the file was restored and its hash matched the cured copy again.

**Operator-facing sentences changed** (409 refusals, pinned in the test):
- "this card is already routed (it is 'active'): moving it to another desk overrides that routing, and the act must say so (`override: true`) with its reason. Nothing was written"
- "this card is not routed yet (it is '<base>'): the graph routes a card once its claims are settled, and there is no owner to override. Nothing was written"
- "this card is closed (it is '<base>', a §5.9 terminal): a closed card has no live owner to change. Nothing was written"
- "this card's work has been acknowledged (resolve '<r>'): taking work off someone who said 'I have it' is a different decision from correcting a routing, and this act does not make it. Nothing was written"
- Two more that the test does not pin: unknown card, and any other base.
- The success response now says `routed: "override"` for a re-route; a placement still says `"manual"`.

**Module runs** (all exit 0):
- route_override `Ran 2` OK
- triage_exits `Ran 36` OK
- route `Ran 29` OK
- workorder `Ran 76` OK
- journey_2_operator_accepts `Ran 1` OK
- governed_handoff `Ran 91 tests in 622.738s` OK
- tenancy_guard `Ran 11` OK
- access_matrix `Ran 6` OK
- suite_integrity `Ran 6` OK
- human_act_actor `Ran 10` OK
- console_text_boundary `Ran 8` OK
- stale_clock `Ran 21` OK
- verification `Ran 47` OK
- reason_visible `Ran 22` OK
- console_route_guard `Ran 9` OK

The last six are beyond the brief's list; I ran them because they cover the modules I touched. `archmap --check` reported drift at first (only the test-file count and the new name); I regenerated it and it then said "byte-equal to regeneration". No existing test module was changed. The stranger-pinned files are unchanged.

**What the brief asked that I did not do, and why**
- **Acknowledgment clocks are not restarted.** Founder ruling 74 makes the routed clock the graph's policy value per urgency, and this act does not hold the urgency. The seal carries no `ack_deadline`, which is how `escalation.py` already documents override seals (the 0115 birth-age row, W14-4). Restarting would let a card bounced between desks keep re-zeroing its escalation. The ways to restart are a typed `ack_minutes`, as the assign route does, or reading the urgency; that choice is yours.
- **The work order is not moved to the new desk.** Neither `work_orders` nor `RedactedPacketView` carries a desk; the D2.3 log shows only `["linked", <wo_id>]`. The real risk was different: the newer override seal emptied the packet's locations. I fixed that by having the reader select only seals carrying `reached`. This also changes manual-placement cards, which now keep their locations.
- **"Always" is narrower than canon.** Cards past `owner_assigned` are refused. That follows the 4AM council's reassign ruling; it is marked with a `ponytail:` comment and may be a fork for the founder against canon's word "always". An open, unacknowledged dispatcher assignment is left as it is.
- **The test command differs.** The brief's command failed with `ModuleNotFoundError: No module named 'packages'` because `-P` drops the working directory from the import path. Every run used `PYTHONPATH=<worktree>` with `-P`.
- Canon, the capability ledger (L-S3), the web UI and `stranger_sources.json` are untouched. `test_capability_ledger` was not run.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/j4-route-override-4946 revert --no-edit 651ff8e812b5443d96e57fbf441ba4aa51729703`

651ff8e812b5443d96e57fbf441ba4aa51729703
