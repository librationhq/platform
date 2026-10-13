*Saved verbatim by the orchestrating hand from maker 5007's round-6 SubagentHandback message (AC-16 round 6 on `claude/ac16-shield-5007`, `002fd26e9..d24978d4f` — the doors' advisories and ruling 277; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:58 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5007 — AC-16, round 6. All six items are built and every listed run is green at the tip `d24978d4ffe9dd01128f96e753dc362b20ea680c`. One part of item 3 was not done as written: I did not touch the lexicon's `BUILD_AUTHORED` or its header count (reason below). Nothing pushed, no gh, no fetch, nothing written in H.

**State.** I built on `002fd26e9`, measured at 17:37:46 IST: porcelain 0, `.pyc` 0, 5007 containers 0. I read both round-5 door reports whole and ruling 277 at `exchange/RULINGS_2026-10-13.md:53`. Closed at 17:57:13 IST: `status --porcelain --ignored` 0 lines, `.pyc` 0 (journey 4's 69 removed by marker), containers named 5007: 0.

## Commits, oldest first (all carry the URL trailer `Claude-Session: https://claude.ai/code/session_01Chhd87BjKWtsAk8BrQpneN` and `Co-Authored-By: Claude Opus 5.5`)
1. `bcc94d65a` — item 1, door 5028's A1. F11 already reaches all four seals; it now also asserts `shield_answers` on the other three:
   - success branch `{"machine": False, "human": []}`;
   - no-owner refusal `{"machine": True, "human": []}`;
   - placement `{"machine": None, "human": []}`.
   No product change.
2. `956ca5fa0` — item 2, door 5029's A1. F10 also ratifies a second card with no claim over a machine "yes". It expects `elevated`, `routing_exception`, and `(shield_judged, shield_answers) == ("implicating", {"machine": True, "human": []})`.
3. `83ed963a9` — item 3. A new DRAFT sentence, `OUTRANKED_NO`, sits in `console_api.py` next to `UNJUDGED_RATIFY`.
   - The ratify response returns it under the existing `shield` key when the human answered `False` and `human_lane_implicating` is `True`.
   - It cannot collide with `UNJUDGED_RATIFY`: that one needs the lane to be `None`, this one needs it `True`.
   - New witness: `AbstainingJourneyTest.test_an_OUTRANKED_no_is_TOLD_that_the_earlier_answer_stands`. A machine "yes" then a "no" is told, and an earlier human "yes" then a "no" is told. A "yes" over a "yes" is told nothing. A "no" over no machine answer is told nothing (the existing console test).
4. `ea8e5e4a5` — item 4, the nits. Comments and a test message only.
   - The console test's message, before: "the operator was not told the card will be shielded until the claim is answered". After: "the operator was not told what to do next and who can place the card".
   - The "unchanged" comments in `apply.py` and `worker.py` now say what is true: `_LIVE_PARAMS` is "the same value, spelled through `REFINEMENT["operator_ratify"]`".
5. `d24978d4f` — items 5 and 6 (records).
   - Item 5: one dated line is inserted right after the register's copy of the activation sentence, with zero deletions. It says either active seat can place, so placement waits only until he seats one, and that both are what §5.0 requires, quoting door 5029: "'Both' is what §5.0 requires, not what unblocks placement".
   - Item 6: the round-6 note under entry 32 (contents listed below).

## The DRAFT words for his lock (class 3; the branch has no SHEET-DRAFTS.md, so the note carries them)
- `OUTRANKED_NO` (new), one sentence, **18 words**, counted by python: "Your answer is recorded, but an earlier answer says this report implicates a person, and that answer stands. (DRAFT, not locked)"
  - It deliberately promises no shield state. A card that resolves no owner waits at `default` until someone places it, which is the round-4 lesson.
- `UNJUDGED_RATIFY` is unchanged since round 5, at 14 and 16 words.

## Not done as written: the lexicon
I touched neither `web/src/console/lexicon.ts`'s `BUILD_AUTHORED` nor its header count.
- That file maps registry literals (`axis:literal`) to sentences, and its totality test refuses a key for a word no registry admits. This sentence belongs to no literal.
- `BUILD_AUTHORED` was deleted on 2026-08-14, and the guard holds it gone.
- The web renders no ratify-response sentence.

So I followed the pattern the brief named (`UNJUDGED_RATIFY`) and ran `test_console_lexicon` to show nothing moved. The note says this.

## Every red, verbatim
Every sabotage was restored afterwards, and the restore printed "restored: clean".
- **Item 1**, each `shield_answers` line deleted in turn; each run ended `Ran 1 test` · `FAILED (failures=1)`:
  - success branch: "AssertionError: None != {'machine': False, 'human': []} : the success branch sealed no answers" (18.661s)
  - no-owner exception: "AssertionError: None != {'machine': True, 'human': []} : the no-owner refusal sealed no answers" (19.552s)
  - placement: "AssertionError: None != {'machine': None, 'human': []} : the placement sealed no answers" (18.940s)
- **Item 2**, under "an empty answer list hands on None": `Ran 15 tests in 20.630s` · `FAILED (failures=2)`.
  - F10: "AssertionError: Tuples differ: ('no_determination', {'human': [], 'machine': True}) != ('implicating', {'machine': True, 'human': []})"
  - F11: "AssertionError: 'no_determination' != 'not_implicating'"
- **Item 2**, under "an empty answer list drops the machine's yes": the same F10 message, and F10 is the only red in the whole module: `Ran 41 tests in 207.322s` · `FAILED (failures=1)`.
- **Item 3**, red first: "AssertionError: 'shield' not found in {'ratified': True, 'card_id': '…'} : an operator whose 'no' was outranked was not told" · `Ran 1 test in 20.838s` · `FAILED (failures=1)`. Then green: `Ran 6 tests in 25.134s` · `OK`.
- **Item 3**, under "every lane-True ratification is told": "AssertionError: 'shield' unexpectedly found in {…, 'shield': 'Your answer is recorded, but an earlier answer says this report implicates a person, and that answer stands. (DRAFT, not locked)'}" · `Ran 6 tests in 20.195s` · `FAILED (failures=1)`.

Items 1 and 2 pin behaviour that already existed, so their reds come from sabotage, not from a red-first run.

## Runs at the tip (one per shell call, `SPINE_TEST_WORKER=5007`)
| Run | Result |
|---|---|
| `test_reporter_shield` | `Ran 42 tests in 158.771s` · `OK` (42, not 41: the new item-3 test) |
| journey 4 | `Ran 1 test in 28.296s` · `OK` (69 `.pyc` removed after) |
| `test_route` | `Ran 29 tests in 49.500s` · `OK`; `spine-intake-test-pg-5007` removed by name |
| `test_console` | `Ran 54 tests in 17.012s` · `OK` |
| `test_console_lexicon` | `Ran 17 tests in 0.381s` · `OK` |
| journey 1 | `Ran 1 test in 20.450s` · `OK` |
| `test_suite_integrity` | `Ran 6 tests in 36.719s` · `OK` |
| `test_fictional_register` | `Ran 13 tests in 11.841s` · `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 17.715s` · `OK` |
| `tools/archmap.py --check` | "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" |
| person-data guard, `002fd26e9..HEAD` | "• person-data: ✓ clean over 188 added line(s) in 5 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)" |
| stranger contract | accepted; journey 4 still `20cffd4a069d4fea`, no re-binding |
| `npm --prefix web test` | not run: no web file moved (`git diff --name-only 002fd26e9 HEAD -- web` printed 0) |

## Numstat, `002fd26e9..HEAD`
| File | Added | Deleted | sha256/16 |
|---|---|---|---|
| `exchange/CHECKER_CHANGES.md` | 67 | 0 | `46e17006a76009c1` |
| `packages/spine/api/console_api.py` | 19 | 3 | `6337ee69b9c49281` |
| `packages/spine/route/apply.py` | 4 | 1 | `81b7447609da4371` |
| `packages/spine/tests/test_reporter_shield.py` | 94 | 2 | `40b7d7a2f7014598` |
| `packages/spine/worker.py` | 4 | 2 | `86c05142093440a9` |

Every other file of the unit is byte-unchanged since round 5, including journey 4, `test_workorder`, `test_verification`, `test_migrations` and `stranger_sources.json`.

## The round-6 note (under entry 32 in `exchange/CHECKER_CHANGES.md`)
- Ruling 277 quoted from `exchange/RULINGS_2026-10-13.md:53`: the heading, the selected option's words "the human lane may raise or answer an abstention, never lower", and the "Selected … Meaning …" sentence.
- Both round-5 verdicts, with their saved paths:
  - `floors/DOOR-AC16-a-r5-5028.md`: "Verdict: **SAFE**."
  - `floors/DOOR-AC16-b-r5-5029.md`: "**Verdict: SAFE. B1 is cured exactly as option 1 states.**" and "RULING 123: **NO.**"
- Every red above, every changed assertion before and after (none removed or narrowed), the DRAFT words, and the reason the lexicon is untouched.
- The REG-1 re-cut and the re-key are named as not in this round.

## Doors owed
Doors 5029 and 5028 on round 6, read together with the REG-1 re-cut. Neither has run.

## Revert, newest first (none run)
1. `git revert d24978d4f ea8e5e4a5 83ed963a9 956ca5fa0 bcc94d65a`
2. `git revert 002fd26e9 6b52890fe 7c2998edf f1aac85e2 3e878e983`
3. `git revert f3fa94030 844085f1c bbfa865e0 0e2c04d9a`
4. `git revert 1c3d0ca53 70eaabe31 555c36bea 4c40647e1 83d659d01 cc3a8fd18`
5. `git revert c1e878570`, then the eighteen in entry 32's correction: `b9975e136 5bbe48131 5ed8449a0 189e32104 6e57c90d9 8a2d91623 2fc331091 f5475ddb4 80ee4896e 883d18324 7415d1631 1587f2f1f d47384022 55029bdff 1d9f9611c 4e0304942 47e66debe 37fe59825`

**Tip:** `d24978d4ffe9dd01128f96e753dc362b20ea680c`, local only. **Branch sha pushed:** none.
