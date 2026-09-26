*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

*Saved by the hand from bypass door 4620's hand-back message, verbatim: the harness refused the door's write of this file, so the door returned the report as text (its first line says so) and the hand wrote it here unchanged.*

**I did not write the report file.** The brief names `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/route-guard-duplicates-BYPASS-4620.md`. My harness instructions forbid a sub-agent writing report or findings `.md` files, and I have no Write tool. I did not route around that with a shell heredoc. This message is the whole report; the hand may save it verbatim. The verdict is on the last line.

# BYPASS DOOR 4620: does the route guard's duplicate-key change let through a lie the old guard refused? (maker 4618, commit `1111bdc1`; ruling 64)

I am bypass door 4620 (Opus 5.5, xhigh). I made nothing and spawned no agents. I worked only in two throwaway worktrees of my own, both now removed. I read `exchange/THE_HANDOFF.md` §2, §3, §5 and §8 (with the curated index) and `exchange/TESTING_DOCTRINE.md` §1–§3 before any command chain. I used no `cd`, no `&`, and no pipe decided anything. Clock: 12:17:12 IST (06:47:12Z) at my first `date`, and 06:57:12Z at the last clock read before writing.

## 1. The tip and the bytes

**What I measured on:**
- `origin/main` = `7d940962681be8d09cf7192fc9d949617dcb50a5`, after `git fetch`.
- The maker's branch `origin/claude/route-guard-duplicates-4618` = `1111bdc1e6f37fe190933b8e542f6af4ec987abb`, before and after my work.

**The "after" worktree (the landing's shape):**
- Made with `git worktree add --detach …/bypass-4620-after 7d940962…`, then `git cherry-pick -x 1111bdc1…`.
- The pick printed `[detached HEAD 31cccf93] … 1 file changed, 86 insertions(+), 15 deletions(-)`, exit 0.
- The guard's blob after the pick is `d1d747f0b004efcca1f78a8766b2d4803830caa4`, the same blob as at `1111bdc1` (`git rev-parse` on both).
- File: sha256 `187e733fd138537749852b4261f7174429f697ff638b6dd031adf281b3ab6fe3`, 634 lines. This matches the maker's `187e733fd1385377`.

**The "before" worktree:** `…/bypass-4620-before` at `7d940962`. The guard's blob there is `a9fb4e642817487131460cc8f030b1757ac76efd`.

**Base drift:** `git diff --stat 53eee491 7d940962 -- packages/spine/api packages/spine/tests/test_console_route_guard.py packages/spine/tests/test_journey_1_member_reports.py packages/spine/tests/test_capability_ledger.py` printed nothing. Nothing the unit reads moved between the maker's base and main.

**What changed, by AST** (my `astcmp.py`, comparing the top-level and class-level definitions of both files):
- **Identical: 19.** These include `_resolved`, `_is_gated`, `_under_console`, `_could_reach_console`, `unclassifiable_console_shapes`, `CONSOLE_PREFIXES`, `RATIFIED_PUBLIC`, `DOCKETED_OPEN`, the omission tooth, the reasons test and the docket test.
- **Changed:** `console_routes`, the totality tooth, the inverse trap, the HEAD/OPTIONS witness, the walk-not-vacuous test and the outlives test (plus the class that holds them).
- **Only after:** `shadowed_console_routes` and `test_a_SHADOWED_DUPLICATE_route_is_REFUSED`.

The changed code lines, from `git diff -U0`:
- the tooth now reads every row: `console_routes().items()` became `console_routes()`;
- three lookups became `dict(console_routes())`: the inverse trap, HEAD/OPTIONS, and the walk test;
- the outlives test's `set(console_routes())` became `{key for key, _gated in console_routes()}`.

## 2. The refusals the old eight tests carry

Read assertion by assertion from the "before" file:

| # | refusal | refused by, before |
|---|---|---|
| 1 | an ungated console route not declared | totality tooth |
| 2 | a declared route no longer served (or no longer ungated) | totality tooth (left column); outlives |
| 3 | a route the walk cannot classify | `test_NOTHING_THE_APP_SERVES_IS_SILENTLY_OMITTED` |
| 4 | a HEAD- or OPTIONS-only ungated route | totality tooth (app side); `test_a_route_made_ONLY_of_HEAD_or_OPTIONS_is_IN_the_census` (walk side) |
| 5 | an exemption without a reason | `test_every_exemption_carries_a_REASON` |
| 6 | an exemption outliving its route | `test_no_exemption_OUTLIVES_the_route_it_was_written_for` (and the tooth) |
| 7 | the docket read as a ratification | `test_the_DOCKET_is_not_a_ratification` |
| 8 | a vacuous walk | `test_the_WALK_IS_NOT_VACUOUS` (floor and two controls) |
| 9 | the inverse trap: an included route missing from the census | inverse trap, `assertIn` |
| 10 | the include-gated route reading as gated | inverse trap, `assertTrue` |

## 3. The sabotage table (item 1): every refusal, before and after

**How it was run.**
- Driver: `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4620/drive.py`, with full logs under `…/4620/logs/`.
- Each sabotage is one hunk. The driver aborts unless its anchor occurs exactly once.
- Each run is its own process: `python3 -P -m unittest -v packages.spine.tests.test_console_route_guard`, with `PYTHONPATH` set to the worktree and `SPINE_TEST_WORKER=4620`.
- After each run the file is restored, and the driver asserts `git hash-object` equals `HEAD:<path>` and that porcelain is empty. **Every one of the 59 guard runs printed `restored blob==HEAD:True porcelain-empty=True`, and every driver invocation exited 0.**
- Plant bodies are constants (`{"b4620": …}`). There is no person-data.
- Clean runs: before `exit 0 · Ran 8 tests · OK`; after `exit 0 · Ran 9 tests · OK`.

| σ (refusal #) | the lie | before: exit · failures · red tests | after: exit · failures · red tests |
|---|---|---|---|
| S1 (1) | ungated `GET /api/console/b4620-open` planted in `app.py` | 1 · 1 · tooth | 1 · 1 · tooth |
| S2 (2, 6) | the declared `GET /api/console/queue` moved to `/api/b4620-queue` | 1 · 2 · tooth, outlives | 1 · 2 · tooth, outlives |
| S2b (2) | the declared `send-posture` gated (`dependencies=[Depends(require_operator)]`) | 1 · 1 · tooth | 1 · 1 · tooth |
| S3 (3) | opaque `app.mount("/api/console/b4620-mount", <raw ASGI fn>)` | 1 · 1 · NOTHING_OMITTED | 1 · 1 · NOTHING_OMITTED |
| S4 (4) | door 4550's D17: ungated OPTIONS-only `/api/console/reports/{report_id}` | 1 · 1 · tooth (`+  'OPTIONS /api/console/reports/{report_id}',`) | 1 · 1 · tooth (same row) |
| S4m (4) | `verbs()` drops HEAD/OPTIONS always (`… - {"HEAD", "OPTIONS"})`) | 1 · 4 · HEAD/OPTIONS witness | 1 · 4 · HEAD/OPTIONS witness |
| S5 (5) | the logout reason cut to `"drops the cookie"` | 1 · 1 · REASON | 1 · 1 · REASON |
| S6 (6) | a phantom exemption `GET /api/console/b4620-gone` in `RATIFIED_PUBLIC` | 1 · 2 · tooth, outlives | 1 · 2 · tooth, outlives |
| S7 (7) | `DOCKETED_OPEN` gains `GET /api/console/send-posture` | 1 · 1 · DOCKET | 1 · 1 · DOCKET |
| S8a (8) | `_is_gated` returns True first | 1 · 6 · tooth, HEAD/OPTIONS, WALK | 1 · 7 · tooth, SHADOWED, HEAD/OPTIONS, WALK |
| S8b (8) | the walk reaches nothing (`app.routes[:0]`) | 1 · 15 · tooth, inverse trap, HEAD/OPTIONS, outlives, WALK | 1 · 16 · the same plus SHADOWED |
| S8c (8) | `_is_gated` never true (`dep.call is None`) | 1 · 3 · tooth, inverse trap, WALK | 1 · 4 · the same plus SHADOWED |
| S9 (10) | the walk takes the pre-include route with the include's prefix: `take(kid, mount + route.include_context.prefix)` over `route.original_router.routes` | 1 · 1 · inverse trap: `False is not true : a route whose guard sits on the INCLUDE reads as OPEN` | 1 · 1 · inverse trap, same message |
| S10 (9) | the retired descent without the prefix: `take(kid, mount)` over `route.original_router.routes` | 1 · 1 · inverse trap: `'GET /api/console/inverse-trap-probe' not found in {…}` | 1 · 1 · inverse trap, same message |

**Every refusal the old module carried is red before and red after, in the same tests.** After the change, S8a–S8c also redden the new witness.

## 4. The consumers of the census (item 2)

**Who reads the census.** I ran `git grep` for `console_routes`, `test_console_route_guard`, `shadowed_console_routes`, `unclassifiable_console_shapes`, `RATIFIED_PUBLIC`, `DOCKETED_OPEN` and `_is_gated`, over non-markdown files. It excluded the walled paths and the module itself. There are only two importers outside the module:
- `packages/spine/tests/test_capability_ledger.py:199` imports `_resolved`;
- `packages/spine/tests/test_journey_1_member_reports.py:146-147` imports `_is_gated, _resolved`.

`console_routes()` has no importer outside the module. So its change of type (dict to list) cannot turn an outside `key in console_routes()` into a silent False. Both imported functions are AST-identical before and after.

**The ledger.** `test_capability_ledger` gave `exit 0 · Ran 3 tests in 0.542s · OK` before and `exit 0 · Ran 3 tests in 0.541s · OK` after. So the ledger at `7d940962` plus the pick, which the maker's §5a said was not measured, is now measured, and it is green.

**Why the four lookups cannot have changed.**
- `dict(console_routes())` builds the same mapping as the old dict: the last row per key wins, and keys keep first-insertion order. The key set equals `set(old dict)`.
- So each of the four lookups reads **exactly the row the old dict read**. When a key has two rows, that is the last row, which the witness labels "shadowed".

**The duplicate-key plants (two rows on one key, with different gating):**

| plant (placement) | first row in walk order (the witness's "served" label; not live-probed) | before | after |
|---|---|---|---|
| D1: ungated `GET /api/console/escalations` twin, above the console include | UNGATED twin | 0 · OK | 1 · 2 · tooth, SHADOWED |
| D2: the same twin, below | gated real row | 1 · 2 · tooth, WALK | 1 · 3 · tooth, SHADOWED, WALK |
| D3: gated `POST /api/console/session/login` twin, above the session include | gated twin | 0 · OK | 1 · 1 · **SHADOWED only** |
| D4: the same twin, below | UNGATED real row | 1 · 2 · tooth, WALK | 1 · 2 · SHADOWED, WALK |
| D5: gated `GET /api/console/send-posture` twin, below | UNGATED real row | 1 · 1 · tooth | 1 · 1 · **SHADOWED only** |
| D6: the same twin, above the console include | gated twin | 0 · OK | 1 · 1 · **SHADOWED only** |
| D10: ungated `send-posture` twin, above | UNGATED twin | 0 · OK | 1 · 2 · tooth, SHADOWED |
| D11: the same twin, below | UNGATED real row | 0 · OK | 1 · 2 · tooth, SHADOWED |
| D7: a real ungated `GET /api/console/inverse-trap-probe` | the real row (the probe follows during the test) | 1 · 1 · tooth | 1 · 1 · tooth |
| D8: a real gated OPTIONS `/api/console/verb-probe-options` | the real gated row (the probe follows during the test) | 0 · OK | 0 · OK |

**Lookup by lookup.**
- **The inverse trap (D7).** It reads the probe's gated row, which sits behind the real ungated route. The old dict read the same row. The test is green before and after; the tooth refuses the real route before and after.
- **The HEAD/OPTIONS witness (D8).** It reads the probe's ungated row, which sits behind a real gated route. The old dict read the same row. It is green before and after. The route that is first in the walk is gated, so nothing is exposed.
- **The walk test.**
  - D1 and D3: it reads the real row behind a twin that is first in the walk, and stays green, as the old dict did.
  - D2 and D4: it reads the twin behind, and is red before and after.
- **The outlives test.** It reads the key set, which ignores gating, and is identical before and after (green on D5 and D6 both times).

**Can one of the four pass on a lie that the module refuses only through the new witness?** Yes.
- The walk test passes on D3, where the login is gated first in walk order. The outlives test passes on D5 and D6.
- After the change, each of those is refused only by `test_a_SHADOWED_DUPLICATE_route_is_REFUSED`.

**Is that a loss?** No, because the module runs as one. Before and after:
- **D3 and D6 were refused by nothing before.** They are new refusals.
- **D5 was refused before only by the tooth.** The tooth read the shadowed gated twin, and its message ("a declaration that has gone stale") was false about the route first in the walk, which is ungated and declared. After the change, the tooth is green on D5 and the witness refuses it by name, `GET /api/console/send-posture — served: UNGATED; shadowed behind it, never served: gated`. The refusal moved to another test; it was not lost.

**The general argument.** The old and new teeth differ only on a key that has two or more rows, and the witness refuses exactly those keys. In detail:
- Suppose every console key has exactly one row, which is what the witness's final assertion requires. Then a key's last row is its only row. The old tooth's set `{key : last row ungated}` then equals the new tooth's multiset of ungated rows. So "new tooth green and witness green" implies "old tooth green".
- The one way to hide a duplicate from the witness's final assertion is its own cleanup: `routes[:]` filtered on `path != "/api/console/shadow-probe"`. So a real duplicate would have to sit at the probe key, and the control refuses that. I drove it with `drive2.py`:
  - **D9** (two gated real rows at the probe key): before `0 · OK`; after `1 · 1 · SHADOWED`, at line 526 (the control).
  - **D9b** (a two-hunk plant: a real `[ungated, gated]` pair at the probe key, below, plus a `RATIFIED_PUBLIC` entry for it): before `1 · 1 · tooth`; after `1 · 2 · SHADOWED` (line 529, the control) and outlives (line 619).
  - **D9c** (the same pair above the console include): before `1 · 1 · tooth`; after `1 · 2 · SHADOWED` (529) and outlives (619).

## 5. The new witness's teeth (item 3; after only)

| sabotage | result |
|---|---|
| sD1: the detector silenced, `len(seen) > 99` | exit 1 · failures=1 · SHADOWED, line 526 (the control): `Lists differ: ['GET /api/console/shadow-probe — served: [45 chars]ted'] != []` |
| sD2: the census collapsed to one row per key, `list({key: _is_gated(dep) …}.items())` | exit 1 · failures=1 · SHADOWED, line 526 (the control) |
| sD3: the control's probes left in place (the cleanup replaced by `pass`) | exit 1 · failures=1 · SHADOWED, line 534. The hunk removes one line, so this is the final assertion: `Lists differ: [] != ['GET /api/console/shadow-probe — served: [45 chars]ted']` |

All three are red.

## 6. The oracle's shape (item 4)

**The shard runner, by import only.** `shards.py` imports `evals/statespec_shards.py` from each worktree by file path. It calls `discover()`, `partition(mods, 6)` and `check_complete()`, and never `main`. The workflow's matrix is `shard: [1, 2, 3, 4, 5, 6]`.
- before: `REAL_SUITE=True modules=131 guard discovered=True guard shard=[0] check_complete problems=[]`
- after: `REAL_SUITE=True modules=131 guard discovered=True guard shard=[0] check_complete problems=[]`
- `module set equal: True` and `partition equal (n=6): True`; exit 0.

**The landing checker.** `python3 -P <after>/evals/check_landing.py --base origin/main --head HEAD` was run as its own command, with output to a file, and gave **exit 0**:
- `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`
- `append-only: ✓ … 2 standing`
- `trailers: ✓ 1 commit(s)` and `31cccf9 declares: unattended · rulings 64 89 99 110 · exchange/RULINGS_2026-09-25.md`. The `(cherry picked from commit …)` line that `-x` appends did not break trailer parsing.
- `digests: ✓ 0 claim(s)`
- `person-data: ✓ clean over 86 added line(s) in 1 file(s)`
- `check_landing: ✓ all five checks clean`

The maker's §0 refusal on ancestry does not recur on the landing's shape.

## 7. The walls (item 5)

- **Fictional constants only.** The plants carry `b4620` bodies. No key and no person-data was printed.
- **No sealed file edited.** `evals/statespec_shards.py` was imported, read-only, and the checker confirms no sealed path in the pick.
- **No container made.** `docker ps -a --filter name=spine-intake-test-pg-4620` counted 0, before the end and at the end.
- **Both worktrees clean, then removed.**
  - Before removal: porcelain 0 lines in each, `app.py` blob equal to HEAD's, and guard blobs `a9fb4e64…` (before) and `d1d747f0…` (after).
  - `git worktree remove` exited 0 for both. `git worktree list | grep -c bypass-4620` then gave 0.
- **The local pick commit.** `31cccf93` was never pushed. It is now an unreferenced local object.
- **Nothing else touched.** Main and the maker's branch and worktree were not touched. Scratch files are only under `…/383a960a-…/scratchpad/4620/`.

## BLOCKING
*(This section is the brief's FINDINGS: each would be a lie refused before and by nothing after.)*

**None.** Every refusal of the old eight tests was re-driven by a one-hunk sabotage and is red before and after (§3). The four lookups read exactly the row the old dict read (§4). Every duplicate-key shape where the tooth's verdict changed is refused after the change by the new witness (D5), and the one place the witness's own cleanup could hide a duplicate is refused by its control (D9, D9b, D9c).

## Advisory

- **A1. The witness is now the only refusal in this module for D3, D5, D6 and D9.**
  - A signal review under the testing doctrine must not read it as redundant with the totality tooth; the tooth is green on each of those plants after the change.
  - Its place in `R-OP.census`'s witness union therefore matters. The maker proposed that delta, and the ledger is not in this unit.
  - I did not measure whether journey 1 refuses D3, D5 or D6.
- **A2. On D5 the refusal moved rather than disappeared.**
  - The shape: a declared key whose first row in the walk is ungated, with a gated twin behind it.
  - The old tooth refused it by reading the twin, with a false message. After the change the tooth is green and the witness names the pair correctly.
  - A reader of a red run will now find the cause in the witness, not the tooth. The tooth's added message clause points there.
- **A3. The cleanups filter the shared `app.router.routes` by path, a pattern that predates this change** (the HEAD/OPTIONS witness uses `not in probes`; the new witness uses `!= path`).
  - So a real route at a probe path is removed from the in-process app for every later test. The shard runs its modules in one `python -m unittest` process (`evals/statespec_shards.py` `run_shard`).
  - Under unittest's default order the new witness runs third, and its control refuses any real row at its own key (D9, D9b, D9c). In D9b and D9c the later outlives test also went red.
  - Under a non-default test order, a duplicate at a HEAD/OPTIONS probe path could be removed before the witness's final assertion runs. I did not drive this; the oracle uses the default order.

## Could not verify

- **Journey 1:** not run, on the landing's shape or on any plant. It needs Docker and the brief does not name it. I established only that the two functions it imports (`_is_gated`, `_resolved`) are AST-identical before and after.
- **Serving order:** not live-probed. The "served" labels in §4 are the witness's walk-order labels; the maker disclosed walk order as a stand-in for serving order. Low-priority `frontend()` routes were not driven.
- **Cross-key shadowing** (a `{a}`/`{b}` twin, or a catch-all): not driven. By reading, it is unchanged before and after, because both versions key on exact `"VERB path"` strings. It is the maker's disclosed ceiling.
- **CI's Python 3.12:** not run. I ran only local Python 3.14.3 with FastAPI 0.141.1 and Starlette 1.3.1.
- **The full oracle:** not run; it is on the never-line.
- **Test orders other than unittest's default:** not driven (A3).

## Cost

- **Tokens:** about 182,810 by the session counter (15,000,000 at spawn; 14,817,190 at the last reading before composing this report). That is the counter's figure, not a per-call meter, and composing the report adds to it.
- **Tool uses:** 43, counted by hand, including this hand-back.
- **Wall time:** 06:47:12Z to 06:57:12Z at the last clock read, plus composing the report.
- **Runs:**

| what | runs | breakdown |
|---|---|---|
| route guard | 59 | 2 clean; 28 item-1 (14 on each side); 16 for D1–D8; 3 for sD1–sD3; 6 for D9, D9b, D9c; 4 for D10, D11 |
| capability ledger | 2 | – |
| `check_landing` | 1 | – |
| shard-module import | 1 | – |
| agents spawned | 0 | – |
| containers made | 0 | – |

- **Scratch files:** `drive.py`, `drive2.py`, `drive3.py`, `astcmp.py`, `shards.py`, `check_landing.log` and `logs/`, all under `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4620/`.

Verdict on the bypass question ("does the guard, or any consumer of its census, now let through a lie it refused before?"): none found. In the door's SAFE/REFUSED vocabulary that is SAFE.
NO
