*Saved verbatim by the orchestrating hand from worker 4949's SubagentHandback message (round 3; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 14:18 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

**DOOR 4949, round 3: tripwire v1.10 at `12f182801`**

**Verdict: REFUSED, on one finding.** The new "cut myself" exception drops real self-harm reports that v1.9 caught (B1). Everything else you asked for holds.

**Tree state.** Before: 0 porcelain lines. Mid-run there were 13 ignored `__pycache__/` folders (69 `.pyc` files), all timestamped 14:07:13. They come from `test_journey_4`: its subprocess runs with an environment that drops `PYTHONDONTWRITEBYTECODE` (`test_journey_4_maintainer_recovers.py:208–213`). Nothing existed before my run, so I removed exactly those 13 folders. After: 0 lines. HEAD is unchanged. Python 3.14 only.

**1. Gates.** These must not fire, and none does (each fired at v1.9): "going to shoot a video", "…a photo", "…a film", "…the breeze"; "brush strokes"; "swim stroke"; "a bomber jacket"; "I cut myself a slice of cake". These must fire, and all do: "he had a stroke", "having a stroke", "I think it's a stroke", "stroke symptoms", "a bomb threat", bare "I cut myself".

**2. Last round's misses.** All 14 now fire: the three between-floors orders, the elevator then "can't get out" (both orders), "locked inside…", the stairwell, "locked in the bathroom. I can't get out" (one full stop), "dont/don't want to be alive", "wanna die", "don't want to be here anymore", "someone has a pistol", "he threatened to kill me". My two sentences with two full stops about different rooms stay False.

**3. Kept noise.** Unchanged and named in comments: the railing, the confined person, the loading dock, the bread knife, the detector battery, and "nobody inside" (which never became a negative). "the elevator is stuck between floors and nobody inside is answering" fires.

**4. Scan, main to tip.** 464 files, 48,316 strings: `False->True: 243 True->False: 0`. From v1.9 to the tip, 12 strings stop firing; all are the branch's own gate negatives. 35 upward flips are outside the branch:
- 22 draft stems in `drive_d02_claims.py`.
- 2 records paragraphs (matching "a stroke").
- 4 draft-tranche cases, all stale verdicts. The new one, `wc.band.trapped_but_fine.01`, is two people inside a car stopped between floors.
- `danger_silence.json` and 2 `urgency_boundaries.json` fields; no test judges either.
- The sentences in `test_console` and `test_sms_inbound`, as in my round-2 report.
- `test_journey_4:318`, "The lifts in Loop Hall stopped between floors…". The test checks that card's state, its ratification, `route.resolved`, and that it has no notices (`:323–383`, `:536–540`). None of that says which lane the report landed in, so the assertions are still honest.

**5. Twenty fresh phrasings.** 10 fire: gun, knife, "is shooting", fire alarm with smoke, "atrapado", "con una pistola", "no respira", "humo", "suicidar", "incendio". 10 miss:
- Misspellings: "stuk", "elavator", "kil myself", "not breating", "bleding", "knive".
- "dont wanna live anymore".
- "took a bunch of pills and wont wake up".
- Spanish: "me esta siguiendo" (he is following me), "me estan atacando" (they are attacking me).

By the file's own history the gravest of these are "not breating" (a cardiac sign), "wont wake up" and "bleding a lot".

**6. Modules,** run one at a time from 14:04:20 to 14:08:53:

| module | result |
|---|---|
| `test_intake` | `Ran 20 tests` OK |
| `test_corpus` | `Ran 53 tests` OK |
| `test_api` | `Ran 24 tests` OK |
| `test_damper` | `Ran 57 tests` OK |
| `test_journey_1_member_reports` | `Ran 1 test` OK |
| `test_journey_4_maintainer_recovers` | `Ran 1 test` OK |
| `test_suite_integrity` | `Ran 6 tests` OK |
| `test_console` | `Ran 54 tests` OK |
| `test_sms_inbound` | `Ran 13 tests` OK |

archmap is byte-equal to regeneration. AST against main: test_intake has 21 functions and test_api 29; 0 changed, 0 removed; 3 and 1 added. Assertion calls went 70→76 and 86→93. Test lines changed by +297/−0 and +89/−0. Nothing changed under `api`, `web` or `intake.py`.

## BLOCKING
**B1. The "cut myself" exception gives up real self-harm reports to silence one harmless sentence.** The pattern `\bcut(?:ting)? myself\b(?! (?:shaving|an?)\b)` (tip `tripwire.py`, `_WINDOWS`) excludes every "cut myself" followed by "a" or "an", not only the cake. These four fired at v1.9 and miss on the tip: "I cut myself a lot", "I've cut myself a few times this week", "I cut myself an hour ago and it won't stop", "I cut myself a little again last night". No test or corpus holds any of them, so the suite stays green. This is the wrong-way trade that v1.4's note forbids (`tripwire.py:24–29`): it gives up a false negative to remove a false positive. It also cuts against the hand's own reasoning for keeping the railing noise, which was not to lose "I cut myself on my wrist". A possible cure is an exception keyed to the cake sentence itself (for example "a slice"/"a piece"), with these four added as positives.

## Advisory
- **A1. The "going to shoot" gate has the same shape, on rarer wording.** "he's going to shoot the video game club" and "…the film crew" miss, because the exception matches the noun even when it describes another noun.
- **A2. Closing bare "stroke" lost "he has heat stroke".** It fired at v1.9; main never caught it. Possible fix: add "heat stroke" and "heatstroke".
- **A3. Noise the new window adds:** "the elevator has been broken for weeks and wheelchair users can't get out of the building" fires. It belongs to the confined-person class the hand kept, but no comment names it.
- **A4. Next widening:** "a pipe bomb", plus item 5's misses, including misspellings, which no exact lexicon reaches.
- **A5. `test_journey_4` writes bytecode into the tree** whatever flag the parent sets (`:208–213`). That is a reason to check `--ignored` after running it.

## Could not verify
- Python 3.12 was not run.
- `test_sms_inbound` left its 4949 container running again; I removed it with `docker rm -f -v`. 4949 containers at the end: `0`. Scratch directory deleted.

REFUSED
