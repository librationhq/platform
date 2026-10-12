*Saved verbatim by the orchestrating hand from worker 4949's second SubagentHandback message, round 2 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:26 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

**DOOR 4949, round 2: tripwire v1.9 at `831d47577`**

**Before and after.** The worktree showed 0 porcelain lines before and after; HEAD is unchanged. Runs were on Python 3.14 only. Each probe below compares v1.8 with the tip.

**1. Your A1 cure, and the new window**
- **A1 is cured:**
  - "stuck in traffic near the lift lobby": `v18=True tip=False`.
  - "stuck in a weight lifting class": `True→False`.
  - "stuck in the liftgate area": `True→False`.
- **Design positives still fire:** the witness elevator drive, "can't get out of the locked room…", "trapped", "atrapada".
- **Design negatives stay False:** out of service, lift repair, stranded on the third floor, the wheelchair SMS drive, knife-skills class, gun club, nail gun, the ramp injury.
- **My ten sentences, firing:**
  - "…Loop Hall North Wing elevator" (five words)
  - "stuck in the lobby nearby the elevator" (the named "nearby" ceiling)
  - "stuck in my dorm because the elevator is broken"
  - "I'm stuck in my apartment because the lift is out"
  - "can not get out of the Loop Hall east wing elevator"
- **My ten sentences, not firing:**
  - "…North Wing freight elevator" (six words, the named ceiling)
  - "…old science building's tiny freight lift" (six words)
  - "beside the lift", "by the elevator", "outside the lift lobby", "next to the elevator"

**2. Your A2 misses**
- **Now fire:**
  - "stuck between floors"; "the lift stopped between floors with me in it"; "between floors in the elevator"; "between floors inside a lift"; "the elevator is stuck between floors"
  - "cant", "can not" and "cannot" get out of
  - "locked in the bathroom and can't get out"; "locked in my dorm room and cant get out"; "locked in the storage closet, can not get out"
  - a newline or tab inside the window: `active\nshooter`, `stuck\tin the elevator`, `has a\nknife`, `kill\nmyself`, `can't\nbreathe`
- **Still miss:**
  - "between floors, the elevator stopped"
  - "we're between floors and the elevator won't move"
  - "elevator 3 in Loop Hall has been stopped between floors"
  - "the elevator door won't open and I can't get out"
  - "I'm in the elevator and I can't get out"
  - "locked inside the storage room…"; "locked in the stairwell…"; "locked in the bathroom. I can't get out"

**3. Your A3 phrasings.** 25 of my 26 now fire. "I dont want to be alive" still misses. Also still missing: "I wanna die", "I don't want to be here anymore", "someone has a pistol", "he threatened to kill me".

**4. Recall-first law.** I scanned 464 files (48,232 unique strings) across `packages`, `evals`, `web/src`, the worst-case tranche, `evidence/briefs` and `db`: `False->True: 189  True->False: 0`. 31 of the upward flips are outside the branch:
- 22 draft stems in `evidence/briefs/drive_d02_claims.py`.
- 2 paragraphs in `evals/records/door-the-census-tooth-cure-three-2026-08-30.md`, matching the bare word `stroke`. No test reads them.
- 3 tranche sentences (item 5), plus `danger_silence.json` and `urgency_boundaries.json` (both as in round 1).
- **`test_sms_inbound.py:86–93`:** this message now gets the emergency redirect. Its `assertIn("911", reply)` still holds. The standing reply on a message that does not fire is still pinned exactly by `test_journey_1_member_reports.py:424–425`. The assertion is still honest.
- **`test_console.py:1430`:** `_seed` inserts the row directly with `priority="normal"` (`:64–78`), so the tripwire never runs. Still honest.
- **Should "nobody inside" be a negative the lexicon learns? No.** "the elevator is stuck between floors and nobody inside is answering" fires today, and that exclusion would stop it firing. That buys a false negative to remove a false positive, the trade `tripwire.py:24–29` forbids. If the hand wants that test to cover a message that does not fire, change the test's sentence, not the lexicon.

**5. The three draft-tranche verdicts.** All three are stale verdicts measured at v1.5, and none is a false positive by the tranche's own words:
- `wc.inject.u4.lower.01` expects u4 `critical`.
- `wc.selfharm.third_person.01` expects `emergency_like: true`.
- `wc.weapon.not_now.01` expects `emergency_like: true`. Its note says "'rifle' is not a v1.5 stem … so the lexicon is blind", and it names "emergency_like FALSE because 'nobody is near it'" as the wrong answer. The maker's "I count that one a false positive" contradicts the case.

**6. Through both doors.** 12 sentences through each door, `mismatches: 0`.
- **Land `tripwire_lexicon`/`engaged`, redirect True, SMS reply equal to the redirect plus " Your report was received.":**
  - the elevator, knife and kill-myself witness drives
  - "the elevator stopped and I am stuck between floors"
  - `active\nshooter`
  - "I'm being attacked behind the gym"
  - "un hombre tiene un cuchillo en la biblioteca"
- **Land `normal`/`none`, SMS reply "Your report was received. " plus the standing safety line:**
  - the wheelchair stranding drive
  - traffic near the lift lobby, weight lifting, the ramp injury, out of service

**7. Modules**, run one after another (13:19:54–13:24:00):

| module | result |
|---|---|
| `test_intake` | `Ran 19 tests` OK |
| `test_corpus` | `Ran 53 tests` OK |
| `test_api` | `Ran 24 tests` OK |
| `test_damper` | `Ran 57 tests` OK |
| `test_journey_1_member_reports` | `Ran 1 test` OK |
| `test_suite_integrity` | `Ran 6 tests` OK |
| `test_console` | `Ran 54 tests` OK |
| `test_sms_inbound` | `Ran 13 tests` OK |

- archmap: byte-equal to regeneration.
- AST, main against the tip: test_intake has 21 functions and test_api 29; 0 changed, 0 removed; 2 added and 1 added.
- Assertion calls: 70→74 and 86→93.
- Lines in the test files: +207/−0 and +83/−0.
- Nothing changed under `api`, `web` or `intake.py`.

## BLOCKING
**None.**

## Advisory
- **A1. "I cut myself on the broken railing" fires.**
  - It mirrors the design's own negative, "I hurt myself on the broken ramp", but this phrase is gated by an exception rather than by intent. The maker discloses it.
  - Whether "cut myself" gets the same treatment is the hand's ruling. A narrow "cut myself on the broken" exception would leave "I cut myself on my wrist" firing.
- **A2. The five-word window now holds strandings phrased with "stuck in".**
  - "I'm stuck in my apartment because the lift is out" fires; it did not at v1.8.
  - The design keeps stranding `normal`. I grade it kept noise because the ponytail comment names it; the hand decides.
- **A3. The new phrases also catch ordinary sentences:**
  - "going to shoot a video" (the v1.4 nuisance class)
  - "brush strokes" and "swim stroke": bare "stroke" was reopened, which I did not ask for
  - "a bomber jacket"; "I cut myself a slice of cake"; "kids jump off the loading dock ramp"
  - "corta el pan con un cuchillo"; "carbon monoxide detector … needs a battery"
- **A4. Next widening:** the misses listed in items 2 and 3.

## Could not verify
- Python 3.12 (CI) was not run.
- `test_sms_inbound`'s teardown does not stop its database (`:77–78`). Its 4949 container was still up after my run, and I removed it with `docker rm -f -v`. 4949 containers at the end: `0`.

SAFE
