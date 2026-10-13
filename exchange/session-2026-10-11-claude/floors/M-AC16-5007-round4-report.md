*Saved verbatim by the orchestrating hand from maker 5007's round-4 SubagentHandback message (M-AC16 round 4 on `claude/ac16-shield-5007`, `1c3d0ca53..f3fa94030`: ruling 266's ratify field, the F-2 placement refusal, journey 4's change; cut by the fifth strike after its commits and finished after the resume; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:25 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# MAKER 5007 · AC-16 round 4 · report

**Round 4 is done: ruling 266's ratify field, the F-2 placement refusal, journey 4's change, and the register are all committed on `claude/ac16-shield-5007`.** Tip `f3fa94030`. Nothing pushed, nothing fetched. Clock from `date`: started 02:23 IST; the session limit cut me after the `test_route` run; resumed 07:20 IST; finished 07:22 IST.

## State, measured at each start

- **02:23 IST:** HEAD `1c3d0ca53`; porcelain 0 (with `--ignored`); 0 `.pyc` files; 0 containers named 5007.
- **07:20 IST, after the cut:**
  - HEAD `f3fa94030`; porcelain 0; 0 `.pyc` files; nothing uncommitted.
  - One container, `spine-intake-test-pg-5007`, was still up. It was left by the `test_route` run, whose teardown does not stop the database. I removed it at close.
- **What the coordinator's message missed.** Every round-4 item was already committed before the cut, register included:
  - `0e2c04d9a` — ruling 266's ratify field.
  - `bbfa865e0` — journey 4's change.
  - `844085f1c` — F-2.
  - `f3fa94030` — register entries 33 and 34 and the round-4 note.
- **What remained after the cut:** the safety runs `test_triage_exits` and journeys 1 and 2, the map check, the person-data guard, the revert check, and container cleanup. All done.

## The four commits

| sha | what changed |
|---|---|
| `0e2c04d9a` | **Ruling 266 (fork F-1).** `triage/ratify.py::ratify` gains TRV-2's fourth claim, `person_implicating`: true, false, or `None` (unanswered). It is sealed in the ratification's payload. `human_lane_implicating` now hands on the newest ratification's answer, else the card's sealed U1/U4 answer, else `None`. On `None`, `route_card` and `override` fail safe: the card is raised, refused its chain, and no notice is drafted. The old "not judged" pass is gone. The console's ratify act carries the field. A new `fails_safe()` tells the console when the card has a report and no answer from anyone; then the response carries the DRAFT sentence. The module docstring now records ruling 266. |
| `bbfa865e0` | **Journey 4's human lane (a checker change).** One outage card is ratified with the reporter question unanswered: the response carries `shield`, and the beat gives `(1, 0)` with the card at `routing_exception`. The lifts card is then ratified `"person_implicating": False`, and the next beat gives `(1, 1)` and `("active", "owner_assigned")`, as before. The old comment stays, struck through, and the leg's table row is rewritten. `tools/stranger_sources.json` re-binds that file's digest under ruling 123, with the refusal recorded first. |
| `844085f1c` | **F-2, decided by the hand under ruling 265, on ARCHITECTURE §7.1.** `override` refuses to place an elevated card unless the actor holds an active `shield_seat` (the officer or its named backup). "Elevated" includes a card raised by the placement's own fail-safe. The refusal names the seat, and it undoes the raise. Every other placement is untouched. The module's own placements now use `shield-officer`. Two fixtures seat a fictional shield officer (a checker change). |
| `f3fa94030` | **Register.** Provisional entries 33 (journey 4 and the re-binding) and 34 (the two fixture seatings, plus the dated line answering 0038: the override stays for the shield holder; the boundary is who), and the round-4 note under entry 32. +30 / −0. |

## Every red, then green, verbatim

**F-1 witnesses at `1c3d0ca53`:** `Ran 5 tests in 43.457s` · `FAILED (failures=3, errors=2)`
- no claim: `AssertionError: 'active' != 'routing_exception'`
- the two claimed cases: `TypeError: ratify() got an unexpected keyword argument 'person_implicating'` (×2)
- the console field: `AssertionError: 422 != 200 : {"detail":[{"type":"extra_forbidden",…`
- F11's placement case: `AssertionError: 'not_judged' != 'no_determination'`
- Green after: `Ran 16 tests in 54.463s` · `OK`

**Journey 4 at `0e2c04d9a`:** `AssertionError: Tuples differ: (1, 0) != (1, 1)` · `Ran 1 test in 27.834s` · `FAILED (failures=1)`. Green: `Ran 1 test in 54.951s` · `OK`.

**Stranger contract (ruling 123).** Before the re-binding: `REFUSED — Refused source differs from reviewed contract: packages/spine/tests/test_journey_4_maintainer_recovers.py`. After: `ACCEPTED`. The digest moved `0856af7b…6618` → `20cffd4a…9f0d`; nothing else in the contract changed.

**F12 at `bbfa865e0`:** `AssertionError: ValueError not raised` · `Ran 1 test in 22.965s` · `FAILED (failures=1)`.

**`test_workorder` under F-2, before its fixture change:** `ValueError: dispatch.rivera may not place this shielded card: only the campus shield officer or its named backup may. (DRAFT, not locked)` ×2 · `Ran 76 tests in 57.685s` · `FAILED (errors=2)`. Green: `Ran 76 tests in 39.034s` · `OK`.

**`test_verification` under F-2, before its fixture change:** `ValueError: dean-rivera may not place this shielded card: …` ×1 · `Ran 47 tests in 208.428s` · `FAILED (errors=1)`. Green: `Ran 47 tests in 203.677s` · `OK`.

**Sabotages (each file restored, "restored: clean"):**
- The ratified claim ignored → three FAILs:
  - `'no_determination' != 'implicating'`
  - `'routing_exception' != 'active'`
  - `'shield' unexpectedly found…`
- The console drops the claim → FAIL `'shield' unexpectedly found…`.
- The seat check dropped → F12 FAIL `ValueError not raised`.

## Runs at the tip `f3fa94030` (worker 5007, one per shell call)

The coordinator's list:

| module | result | time |
|---|---|---|
| AC-16 module (`test_reporter_shield`) | `Ran 38 tests in 270.833s` · `OK` | real 272.14 |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 90.626s` · `OK` | real 94.84 |
| `test_living_loop` | `Ran 20 tests in 325.743s` · `OK` | real 329.21 |
| `test_console` | `Ran 54 tests in 115.986s` · `OK` | real 117.30 |
| `test_suite_integrity` | `Ran 6 tests in 93.039s` · `OK` | real 93.66 |
| `test_fictional_register` | `Ran 13 tests in 22.219s` · `OK` | real 22.39 |
| `test_tenancy_guard` | `Ran 11 tests in 50.712s` · `OK` | real 51.12 |

The AC-16 module printed:
- traces: 19 PASS, 8 N/A, 5 FINDING, 0 FAIL
- seeded harness: 100/100 retro-elevation and 100/100 non-elevation, 200 walks in 45.7 s
- log and query scan: 7 captured lines; 727 logged statements; 0 log hits; identifiers at home in 60 statements; 0 leaks besides the 1 control
- abstaining journey, no claim: routed 1, drafted 0; card `routing_exception`; shield `elevated`

**Extra runs, outside the list (disclosed).** I ran these because round 4 changes or directly drives them:

| module | why | result |
|---|---|---|
| `test_workorder` | changed | `Ran 76 tests in 39.034s` · `OK` |
| `test_verification` | changed | `Ran 47 tests in 203.677s` · `OK` |
| `test_route` | drives `override` | `Ran 29 tests in 152.675s` · `OK` |
| `test_triage_exits` | ratify and the console route | `Ran 36 tests in 28.537s` · `OK` |
| `test_journey_1_member_reports` | ratify | `Ran 1 test in 27.342s` · `OK` |
| `test_journey_2_operator_accepts` | ratify and placement | `Ran 1 test in 30.156s` · `OK` |

The first two ran on content identical to the committed tip.

**Other checks:**
- `PYTHONDONTWRITEBYTECODE=1 python3 -P tools/archmap.py --check`: "byte-equal to regeneration", exit 0. The map was regenerated in `0e2c04d9a` for the new `fails_safe`.
- Person-data guard over `1c3d0ca53..HEAD`: 372 added lines (equal to the numstat sum), 0 hit, kinds `[]`.
- Whole-unit revert, measured in scratch: all 29 commits' diffs over the 14 files, reverse-applied newest first, reproduce `a2eed0dfb`'s copies (`equal to base = True`).
- Bytecode: journey 4's worker subprocess wrote 69 `.pyc` files into W in each of the three journey-4 runs. Each time I deleted exactly the files newer than my pre-run marker. W now has 0, and `--porcelain --ignored` shows 0.
- Containers named 5007: 0 at close.

## Files, `a2eed0dfb..f3fa94030` (29 commits)

| file | lines (+/−) | sha256/16 |
|---|---|---|
| `ARCHITECTURE_MAP.md` | +10 / −4 | `4e1ff0437edbf6b1` |
| `db/migrations/0129_the_shield_officer_and_the_named_backup.sql` | +119 / −0 | `f7a4d7fafa496c26` |
| `exchange/CHECKER_CHANGES.md` | +58 / −0 | `5db948e1b10ec710` |
| `packages/spine/api/console_api.py` | +22 / −4 | `717b0f3366c6a380` |
| `packages/spine/route/apply.py` | +224 / −5 | `a5a45ccf6baf4737` |
| `packages/spine/tests/test_journey_4_maintainer_recovers.py` | +27 / −2 | `20cffd4a069d4fea` |
| `packages/spine/tests/test_migrations.py` | +15 / −1 | `e210c219e0e21e00` |
| `packages/spine/tests/test_reporter_shield.py` | +1907 / −0 | `481571fb34621a08` |
| `packages/spine/tests/test_verification.py` | +11 / −0 | `e546ff174191f404` |
| `packages/spine/tests/test_workorder.py` | +15 / −0 | `0ac8c5ffc013a199` |
| `packages/spine/triage/ratify.py` | +13 / −1 | `4a4740edb4a36296` |
| `packages/spine/walk.py` | +6 / −2 | `400ca1bae738a5b3` |
| `packages/spine/worker.py` | +5 / −2 | `f0331a4658c5891d` |
| `tools/stranger_sources.json` | +1 / −1 | `2ed8b5e7e70ead10` |

Round 4 alone (`1c3d0ca53..f3fa94030`):

| file | lines (+/−) |
|---|---|
| map | +2 / −1 |
| `console_api.py` | +19 / −3 |
| `apply.py` | +68 / −14 |
| journey 4 | +27 / −2 |
| `test_reporter_shield.py` | +186 / −47 |
| `test_verification.py` | +11 / −0 |
| `test_workorder.py` | +15 / −0 |
| `ratify.py` | +13 / −1 |
| stranger contract | +1 / −1 |
| register | +30 / −0 |

## DRAFT sentences added (class 3, ruling 147/259; weekly lock pending)

1. `console_api.py::UNJUDGED_RATIFY`, shown on a ratify response when the card has a report and no one has answered the reporter question. 20 words before the mark:
   - "No one has said whether this report implicates a person, so the card will be shielded and no notice drafted. (DRAFT, not locked)"
2. `route/apply.py::SHIELD_PLACEMENT_REFUSED`, the 409 sentence at the placement route. 17 words before the mark:
   - "{actor} may not place this shielded card: only the campus shield officer or its named backup may. (DRAFT, not locked)"

## What I did not do, and why

- **A hold in `triaged` until a human answers the claim.** I did not build it. A ratification that leaves the claim unanswered on a card no U-step judged goes through `route_card`'s existing fail-safe instead: raised, refused into `routing_exception`, no notice drafted.
  - Why: a hold would need either an unsealed raise of the shield or a new event literal (which canon would have to carry). Undoing that raise when a human later answers "not implicated" would also need a lowering path.
  - Cost: raising at ratify time would also have turned `test_verification`'s direct-route fixtures red.
  - Consequence: after a no-claim ratification, the card can no longer be re-ratified with the claim. It waits for a shield seat's placement (F-2). Journey 4 therefore shows the claim on a second card rather than a re-ratification.
  - The coordinator should check this against the ruling's "until a human ratifies".
- **The human's ratified claim overrides the machine's answer in both directions.** That is my reading of "the operator's ratified claim carries the determination" and of §5.0's "operator-correctable". A raised shield is still never lowered.
- **The placement route carries no `person_implicating` field.** The brief names the ratify act only.
- **REG-1, the fictional campus registry.** Not built here. The two fixture seatings are named as its placeholders.
- **Carried open, not in this round's list:**
  - door 5029 A5's restructure (open the outer transaction only when the caller is idle);
  - doors 5028 A3 and 5029 A4: `HOMES` trusts a home statement whole;
  - door 5028 A4: `shield_judged` travels through X-1's channel;
  - door 5028 A6: the unauthenticated queue;
  - door 5029 A6: the correction paragraph's heading;
  - door 5029 A7: the plain `assert` in `_no_owner_card`.
- **Not run:** CI's Python 3.12. I ran Python 3.14 only. Modules outside the two lists above, including journeys 3 and 5, `test_worker*` and `test_tenant_coherence`, were not run.

## Slips, disclosed

- **Commit trailers.** I used the coordinator's `Claude-Session: libration-phase-1-784211` and `Co-Authored-By: Claude Opus 5.5`. I did not add the harness's session-URL line.
- **Extra modules.** The six extra runs above go beyond the round's list; listed there with reasons.
- **Rules held.** No `cd` in any chain. No shell variable named `path`.

## Doors owed

Door 5028 (ordinary) and door 5029 (64(b)) on round 4, and their re-checks of round 3. None has run.

## Revert (newest first)

`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ac16-shield-5007 revert f3fa94030 844085f1c bbfa865e0 0e2c04d9a 1c3d0ca53 70eaabe31 555c36bea 4c40647e1 83d659d01 cc3a8fd18 c1e878570 b9975e136 5bbe48131 5ed8449a0 189e32104 6e57c90d9 8a2d91623 2fc331091 f5475ddb4 80ee4896e 883d18324 7415d1631 1587f2f1f d47384022 55029bdff 1d9f9611c 4e0304942 47e66debe 37fe59825`

## Tip (local, not pushed)

f3fa94030b3b7b9f1a7a0c38c3d2836f9686630f
