*Saved verbatim by the orchestrating hand from maker 5007's round-5 SubagentHandback message (AC-16, the reporter shield floor, round 5 on `claude/ac16-shield-5007`, `f3fa94030..002fd26e9`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:04 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5007 — AC-16, round 5. Branch `claude/ac16-shield-5007`, worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/ac16-shield-5007`.

All five items are built, except one sentence that I could not write where the brief said. Door 5029's A2 sentence is not in `exchange/SHEET-DRAFTS.md`; it is in the register note and below. Every listed run is green at the tip. Nothing was pushed.

## State
- **Built on:** `f3fa94030`. Measured at `12:29:14 IST` by `date`: porcelain 0, `.pyc` 0, 5007 containers 0. W was already clean (door 5028's deletion of the bytecode held), so I removed nothing at the start.
- **Tip:** `002fd26e9a363e707dfff8c8f6514b8c3ed982ee`, measured `13:02:31 IST`.
- **At close:** `status --porcelain --ignored` 0 lines, `.pyc` 0, containers named 5007: 0.
- **Pins in W:** CARD_SHA256 `e6859954…23923a`; `1_Vision.md` sha256 starts `512407f882187748`.

## Commits, oldest first
1. `3e878e983` (B1, option 1, plus 5029's A4) — a human "no" never lowers a "yes":
   - `human_lane_implicating` now returns the maximum of the answers on record: any `True` (machine U1/U4 or a live ratification) wins, else any `False`, else `None`, which fails safe.
   - It reads only live ratifications. The worker's one liveness spelling (`_REENTRY`, `_LIVE_RATIFICATION`, `_LIVE_PARAMS`) moved unchanged into `route/apply.py`, and the worker imports it, so there is still one spelling.
   - New public `human_answers()`.
   - F10 is renamed so its name measures its claim; F13 (probe B) and F14 (a disowned ratification) are new.
2. `f1aac85e2` (5028's A2) — every routing seal carries both answers. `route_card`'s three sealing branches and `override`'s placement seal `shield_answers: {"machine": True/False/None, "human": [live answers, oldest first]}`. New `shield_answers()`.
3. `7c2998edf` (5028's A1 and A4) — the console sentence is rewritten, and a witness for the no-owner case is added.
4. `6b52890fe` (5029's A1 and A5):
   - F12 now asserts that an inactive officer's placement is refused.
   - `override()`'s docstring says `actor_ref` is trusted as given, and names the console's `/route` (`operator.handle`; `ManualRouteIn` forbids extra fields) as the authenticated boundary, with a `ponytail:` comment for a signed actor token. No code change.
5. `002fd26e9` (records) — the round-5 note under entry 32 in `exchange/CHECKER_CHANGES.md`.

## The decisions, recorded in the register
- **B1:** the hand's decision under ruling 259 class 2. The note quotes door 5029's three options and gives the reasons for option 1: it is the most protective, it widens nothing a person is shown, and it is TRV-1's "may raise, never lower" carried onto the human lane.
- **A4:** I chose to make the sentence true of both cases rather than raise the no-owner card at route.
  - A card ratified unanswered that resolves no owner waits at `default`, because §5.0 raises only when an owner resolves.
  - When someone places it, the placement raises it (an unanswered lane is `None`, and `None` raises), so only a shield seat can place it either way.
  - Raising at route would widen the route-time raise beyond §5.0's words.

## The DRAFT sentence (class 3), verbatim
`UNJUDGED_RATIFY` = "Answer whether this report implicates a person by ratifying again before the card routes. Once it routes unanswered, only the campus shield officer or its named backup can place it. (DRAFT, not locked)"
- Word counts, measured with python: 14 and 16.
- The words "will be shielded" are gone.

## Every red, verbatim
- **B1 witnesses against `f3fa94030`'s product:** `Ran 3 tests in 19.857s` · `FAILED (failures=3)`
  - F10: "AssertionError: 'default' != 'elevated'"
  - F13: "AssertionError: 'default' != 'elevated'"
  - F14: "AssertionError: False is not None : a ratification the re-entry disowned was handed on"
- **F13 reshaped, red again:** "AssertionError: 'default' != 'elevated'" · `Ran 1 test in 19.297s` · `FAILED (failures=1)`. Disclosure: its first shape deleted `spine.provider_health` and still left a machine answer, so I moved it to a card with no U-step answer.
- **B1 green:** `Ran 19 tests in 43.125s` · `OK`
- **Sabotage "newest human answer wins":** F10 and F13 each "AssertionError: 'default' != 'elevated'" · `Ran 15 tests in 25.230s` · `FAILED (failures=2)` · "restored: clean"
- **Sabotage "liveness dropped":** F14 "AssertionError: False is not None : a ratification the re-entry disowned was handed on" · `Ran 1 test in 20.688s` · `FAILED (failures=1)` · "restored: clean"
- **A2:** `Ran 2 tests in 18.988s` · `FAILED (failures=2)`, then `Ran 19 tests in 49.323s` · `OK`
  - F10: "AssertionError: None != {'machine': True, 'human': [False]}"
  - F13: "AssertionError: None != {'machine': None, 'human': [True, False]}"
- **A1 (5028), against the old sentence:** "AssertionError: 1 != 2 : ['No one has said whether this report implicates a person, so the card will be shielded and no notice drafted.']" · `Ran 1 test in 19.939s` · `FAILED (failures=1)`, then `Ran 4 tests in 22.949s` · `OK`
- **Two witnesses were not red first**, because the behaviour they pin already existed. I show each biting by sabotage instead:
  - No-owner witness: first run `Ran 5 tests in 23.002s` · `OK`. Under "placement raises only on True": "AssertionError: ValueError not raised" · `Ran 5 tests in 20.926s` · `FAILED (failures=1)`.
  - F12's inactive-officer assertion: under "drop `active` from the seat check": "AssertionError: ValueError not raised" · `Ran 1 test in 20.050s` · `FAILED (failures=1)`, then `Ran 1 test in 20.348s` · `OK`.

## Changed assertions (all in the unlanded `test_reporter_shield.py`; full before and after are in the note)
- **F10:**
  - Before: ratified with no claim; asserted `failures == []`, `elevated`, `routing_exception`.
  - After: ratified with `person_implicating=False`; asserts `(drafted, failures) == (0, [])`, `elevated`, `routing_exception`, `shield_judged == "implicating"`, and `shield_answers == {"machine": True, "human": [False]}`.
- **Console test:**
  - Before: `assertLessEqual(len(UNJUDGED_RATIFY.split(" (DRAFT")[0].split()), 20)`.
  - After: exactly two sentences of 20 words or fewer each, the two required phrases present, and "shielded" absent.
- **F12:** the inactive-officer assertion is added; nothing removed.

No landed checker changed in round 5. Journey 4 is untouched at `20cffd4a…`, so there is no re-binding. The stranger contract `check_source` accepts.

## Runs at the tip (one per shell call, `SPINE_TEST_WORKER=5007`)
The product modules ran at `6b52890fe`; the only later commit is the register note.

| Run | Result |
|---|---|
| `test_reporter_shield` | `Ran 41 tests in 171.030s` · `OK` |
| journey 4 | `Ran 1 test in 29.368s` · `OK` (69 `.pyc` written by its worker; removed) |
| `test_route` | `Ran 29 tests in 54.181s` · `OK`; `spine-intake-test-pg-5007` removed by name |
| `test_workorder` | `Ran 76 tests in 23.517s` · `OK` |
| `test_verification` | `Ran 47 tests in 198.736s` · `OK` |
| `test_triage_exits` | `Ran 36 tests in 22.577s` · `OK` |
| `test_living_loop` | `Ran 20 tests in 46.942s` · `OK` |
| `test_console` | `Ran 54 tests in 19.232s` · `OK` |
| journey 1 | `Ran 1 test in 22.350s` · `OK` |
| journey 2 | `Ran 1 test in 20.661s` · `OK` |

These ran at `002fd26e9`:

| Run | Result |
|---|---|
| `test_suite_integrity` | `Ran 6 tests in 39.752s` · `OK` |
| `test_fictional_register` | `Ran 13 tests in 11.948s` · `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 18.440s` · `OK` |
| `tools/archmap.py --check` | "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" |
| person-data guard, `f3fa94030..HEAD` (`check_landing.check_person_data`) | "• person-data: ✓ clean over 340 added line(s) in 6 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)" |

## Numstat, round 5 (`f3fa94030..HEAD`): added, deleted, sha256/16
| File | + | − | sha256/16 |
|---|---|---|---|
| `ARCHITECTURE_MAP.md` | 3 | 1 | `dd6b5464e20e055e` |
| `exchange/CHECKER_CHANGES.md` | 59 | 0 | `2daa3f56c4b3cd17` |
| `packages/spine/api/console_api.py` | 11 | 5 | `5d90843e5cd744a7` |
| `packages/spine/route/apply.py` | 109 | 18 | `31babc6f684d9fc3` |
| `packages/spine/tests/test_reporter_shield.py` | 152 | 8 | `c79f13d3e95a942b` |
| `packages/spine/worker.py` | 6 | 27 | `ab4a4d00f5efc22e` |

Whole unit (`a2eed0dfb..HEAD`) adds:
- 0129: 119/0
- `test_journey_4_maintainer_recovers.py`: 27/2 (`20cffd4a069d4fea`)
- `test_migrations.py`: 15/1
- `test_verification.py`: 11/0
- `test_workorder.py`: 15/0
- `ratify.py`: 13/1
- `walk.py`: 6/2
- `stranger_sources.json`: 1/1

These files' hashes are unchanged from round 4.

## What I did not do as asked
- **5029's A2 activation sentence is not in `exchange/SHEET-DRAFTS.md`.** That file is your record: it is not on `main` `a2eed0dfb` or on this branch, so creating it here would collide with your copy at merge, and your worktree is not mine to touch. The sentence is in the round-5 note. To append under a dated heading (class 9):
  > On a real campus no shield seat exists until the founder seats one: migration 0129 refuses a seat outside the fictional enclosure, and only an active shield officer or its named backup may place an elevated card, so every elevated card there waits, unplaceable, until he seats both. Seat the officer and the named backup before the first real report routes.
- **REG-1 is said, not done:** the re-cut drops 0129's seed and the `shield_seat` column and re-points `shield_holder()`, `_refuse_unless_a_shield_seat` and entry 34's two fixtures to `roles.holders`. 5029's A3 (seat by a sealed act) rides with it.

## Other disclosures
- Commits `3e878e983` and `f1aac85e2` carry `Claude-Session: libration-phase-1-784211`. The later three carry `Claude-Session: https://claude.ai/code/session_01Chhd87BjKWtsAk8BrQpneN`, because a harness attribution reminder arrived mid-round. Every commit carries `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.
- I did not write the compact hook's `.oriented` marker, because it sits in your worktree. I re-verified the pins in W instead.

## Doors owed
Door 5029 first, under §4.8b, on round 5; then door 5028. Neither has run.

## Revert, newest first (none run)
1. `git revert 002fd26e9 6b52890fe 7c2998edf f1aac85e2 3e878e983`
2. `git revert f3fa94030 844085f1c bbfa865e0 0e2c04d9a`
3. `git revert 1c3d0ca53 70eaabe31 555c36bea 4c40647e1 83d659d01 cc3a8fd18`
4. `git revert c1e878570`, then the eighteen in entry 32's correction: `b9975e136 5bbe48131 5ed8449a0 189e32104 6e57c90d9 8a2d91623 2fc331091 f5475ddb4 80ee4896e 883d18324 7415d1631 1587f2f1f d47384022 55029bdff 1d9f9611c 4e0304942 47e66debe 37fe59825`

## Branch sha pushed
None. The tip is local at `002fd26e9a363e707dfff8c8f6514b8c3ed982ee`.
