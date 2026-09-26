### test: the route census keeps a HEAD- or OPTIONS-only route (door 4550's A15)

The shared census `test_console_route_guard._resolved()` dropped HEAD and
OPTIONS from every route, so a route whose only methods were those two had
no row: door 4550's D17, an OPTIONS-only `/api/console/reports/{report_id}`,
served a card's words with no session while the route guard ran green.
`verbs()` now drops them only beside another method (a Starlette `Route`
adds HEAD beside GET) and keeps them where they are all a route has. All
three consumers (the route guard, journey 1, the capability ledger) read
the one function; the census at this base is unchanged (53 rows, 42
console routes, the same eight ungated).

A new witness, written and run red first on the old census, builds three
ungated HEAD/OPTIONS-only probe routes under the console prefix in memory
and requires each verb in the census as ungated. Journey 1's three
sentences that stated the old rule are corrected. A checker change under
rulings 64 and 89: ordinary door, bypass door and a register entry at the
landing. Revert: `git revert` of this commit.

(cherry picked from commit 561332f2f7e56ea12e22463ceadfd69b65425d34)

### test: the route census keeps a HEAD- or OPTIONS-only route (door 4550's A15)

The route census's blindness is cured under rulings 64 and 89 (green CI; the ordinary door 4605 SAFE and the bypass door 4606 SAFE on 561332f2 — door 4605's A1 corrects the brief's figures to numstat (52/1 and 14/9), its A3 asks that J-1.interrupted, J-all.privacy and R-OP.census move in this landing — they do, by the hand's step — its A4 asks the cut from current main with the modules re-run on it, its A5 names the consumers' pre-existing divergences (opaque mounts by design; duplicate method+path keys by reading); bypass door 4606 drove every lie main's guard refuses and the tip refuses each, its A1 names a shadowed-duplicate blindness that predates this unit, its A2 the root catch-all outside the guard's reach by design, its A3 the fold ceiling unchanged; the register entry appended to exchange/CHECKER_CHANGES.md). The finding: door 4550's A15 — an OPTIONS-only console route (its plant D17) served a card's words with no session, live-probed 200, while test_console_route_guard stayed green, because the census's verbs() dropped HEAD and OPTIONS on every route. The cure (packages/spine/tests/test_console_route_guard.py, +53/−1): verbs() drops HEAD and OPTIONS only beside another method and keeps them where they are all a route has; the one function is read by the route guard, journey 1 and the ledger test's Tree.routes; a committed witness builds OPTIONS-only, HEAD-only and both-only probe routes under the console prefix in memory and requires each in the census as ungated (the module 7 → 8 tests). Journey 1's three docstring sentences stating the old rule are corrected (+23/−10). Can it fail, driven by the maker with door 4550's own plants byte-identical: D17 red at the totality tooth naming the route; a HEAD-only plant red; the pre-cure line with D17 planted → the witness red and the totality tooth green over D17, the finding reproduced; the subtraction removed entirely → journey 1 red on the four HEAD schema-page rows. Disclosed ceilings (the register entry): a HEAD or OPTIONS beside another method folds into that method's row; what a mount serves is seen by no census. Cost in the register.

The doored bytes are the landed bytes, measured at the cut (git rev-parse <commit>:<path>, the blob id of each file the unit's commits touch, at the last picked commit touching it, the generated map excepted): identical for 2 of 2 compared files between the picked commits and this landing's head; 0 generated file(s) not compared — regenerated at the landing head and checked byte-equal by tools/archmap.py --check.
- `packages/spine/tests/test_console_route_guard.py` — blob `a9fb4e642817` at the maker commit `561332f2` (the last of the picked commits touching it), `a9fb4e642817` at the landing head (identical)
- `packages/spine/tests/test_journey_1_member_reports.py` — blob `421cccfb9b57` at the maker commit `561332f2` (the last of the picked commits touching it), `421cccfb9b57` at the landing head (identical)

The landing checker over this cut (evals/check_landing.py --base origin/main --head HEAD): check_landing: ✓ all five checks clean — exit 0 over c990f6ce..42db8a7e, the commit as first made; it ran again, exit 0, over the amended commit that carries this sentence, before the push, which was gated on that exit status. The regenerated map at this base reads: 137 files** (`*.py` directly under the directory; 131 match `test*.py`, the glob `evals/statespec_shards.py` sweeps into the `spine-statespec` shards (a maker commit body that names other counts names them at the maker's own base).



🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE
