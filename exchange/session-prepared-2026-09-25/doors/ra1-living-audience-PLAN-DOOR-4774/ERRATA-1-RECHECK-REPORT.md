*Saved by the orchestrator from door 4774 (RA-1 plan, re-check of Errata 1)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 2 of 2 in that transcript.*

# DOOR 4774: a delta re-check of the RA-1 plan's ERRATA 1 (investigator 4763), against my first report's A1–A16 and rulings 175 and 178

## Basis
- **Who I am.** DOOR 4774, running as Claude Opus 5.5 (`claude-opus-5-5`). My definition pins extra-high effort; the founder asked for high. I ran at extra-high.
- **Clock** (from `date`): the delta began at Thu Oct 1 02:27:08 IST 2026 and was handed back at 02:36:22 IST.
- **What I made.** I made none of the errata and none of the plan. The only product-shaped bytes I wrote were an uncommitted prototype of the errata's own §1.1–§1.4 (migration and COMMENT texts, the seeds check, the living-audience module, and `_sweep`), built in my own scratch worktree as a measurement. I reverted it and removed the worktree. My drivers are under `<S>/4774/probe/` and `<S>/4774/proto-e1/`.
- **Tips.**
  - r17: `d3c31be4c45adb9e415cb00cef0437f7988480dd`. I made my own detached worktree from `<W2>` again.
  - C HEAD: `ac20fec60`. From it I read `PLAN-ERRATA-1.md` whole (680 lines by `wc -l`; the coordinator's message says 678).
  - I also read `exchange/RULINGS_2026-09-30.md` BATCH 15 and BATCH 16 whole: rulings 175–179 with the hand's readings.
- **What I ran.** Everything ran one at a time in my one container, `spine-intake-test-pg-4774`. Python ran with my worktree first on `sys.path`, and every imported module's `__file__` was asserted to be under it.
  - Three drivers: W1 at 20; σ2 at W1's leg 2; the edge witnesses with the resolve race.
  - One module run: six modules.
- **Harness.** It refused nothing this round.

## Delta, advisory by advisory (my first report's numbering)

**A1: applied as decided, and now ruled.**
- §0 names `notify/audience_delta.py`. D-14 reuses `_SEEDS["D048-row6"]` (1, 20, 25) and writes the guard as `changed * q > baseline * p or changed > absolute`.
- Checked against the bytes: `audience_delta.py:35` (the seeds); `:484` (`_ne("zero-denominator") if n == 0 else _known(d * q > n * p)`); `:5-6` (the "UNEVALUATED" header).
- This is ruling 178's letter: per direction, on n = |B|, and n = 0 parks any addition. The errata's F-7 was written before 178 was recorded (02:16–02:22 against 02:20:43), so F-7 is now answered. That is new A3 below.
- `test_audience_delta` ran 14 tests, OK, with the prototype importing its seed.

**A2: applied, and σ2 now bites. Measured.**
- W1 on the errata's fixture (4 + 15 + the declaration-only member), 02:31:10–02:31:31 IST. Leg 2 printed `('within_guard', {'added': 1, 'dropped': 0}, 20, 21, None)` and no park task, which is approved_count 20 and observed_count 21.
- The same fixture with σ2 (`>=` in the percent term) applied only for leg 2's beat, 02:31:38–02:31:59 IST: `leg 2 UNDER sigma-2 (>= in the percent term): [('parked', {'added': 1, 'dropped': 0}, 20, 21)] | park tasks [True]`. Leg 2's assertion (within_guard, no park) goes red.

**A3: applied (D-16 at 250 ms, provisional; W5; σ13). Driven through the route, 02:32:06–02:32:28 IST.**
- **Setup.** The card's only open task was its first park. I paused the organ inside its record step until `pg_blocking_pids` showed the human's resolve blocked behind it, then released it.
- **With the yield:**
  - organ: `'errors': [{'notice_id': '2a038091-…', 'error': 'LockNotAvailable'}]`;
  - human: `(200, 0.319, '{"resolved":true,…}')`;
  - organ released 0.057 s after the block was seen.
  - After the race: the old park was resolved, and the attempt left no seal (organ seals: 1).
  - Next beat: `{'observed': 1, 'recorded': 1, 'parked': 1, …}`, with a new open park and 2 seals.
- **σ13, the yield removed:** human `(500, 1.024, 'Internal Server Error')`, driven through a `TestClient` with `raise_server_exceptions=False`. So the 500 my first report took from reading is now driven.
- **Other checks.** No product file sets `deadlock_timeout`; the only mentions are in door evidence. `triage/handoff.py:212` sets `SET LOCAL lock_timeout = '250ms'` and `:800` lists 55P03 as contention. The errata's ceiling sentence is true.

**A4: applied.** W2 uses keyword-only `exceeds_guard(*, changed, baseline)`, with a table of `baseline=` and `changed=` values that matches my boundary set.

**A5: applied.**
- New symbols are imported inside W2, W4 and W5.
- W3's and W6's first red is a KeyError, confirmed by reading r17's `_sweep`: the key is absent.
- §8's done lines are corrected, and leg 7's revocation is named as a fixture write.

**A6: applied (three classes, own places, filtering by notice id).** Two gaps remain: new A1 (the beat helper) and new A2 (how a card lands on its own place).

**A7: applied (inline `is_name_shaped`).**
- The census the errata cites exists: `test_workorder`'s `test_the_SHIELD_is_DERIVED_from_the_dataclass_not_ENUMERATED` pins a set that already includes `people.seal_assessment`.
- With the inline check, `test_workorder` ran 76, OK, and `test_criteria_seal` ran 34, OK.
- The refusal has no witness (new A6).

**A8: applied.** The COMMENT is true by reading. `compose.py` states that the shred clock is unbuilt (around lines 214–233). With the errata's exact COMMENT text in the prototype 0129, `test_migrations` ran 10, OK.

**A9: applied.**
- The payload is `approved_count`/`observed_count`, the cause says "observed, not applied", the vocabulary is disjoint, and the `ratified_by` reasoning is stated.
- The verified export carries the keys `['approval_id', 'approved_count', 'cause', 'classification', 'delta', 'notice_id', 'observed_count', 'task_id']`. Measured, leg 9: skeptic GREEN, with `['within_guard', 'parked', 'parked']`.

**A10: applied.** F-2 now covers additions (ruling 175, with the RED ride row drafted) and departures (options 1 and 2).

**A11: applied.** The enclosure is F-1's first option and D-12 builds it meanwhile. Measured on W6: `living_audience {'enclosed': 'not_fictional'} | seals 0 | park []`. See new A1 for the beat's other error.

**A12: applied.** `assert_active_card` runs before the B read, with the code `inactive_card`. That code cannot fire while 0126 holds: a live notice cannot sit on a terminal card. It is a belt.

**A13: applied (§1.6, D-13).** I did not run D-13's predicate.

**A14: applied. Measured.** Leg 3 ran with `understanding=None`: `understanding = {'unconfigured': …} | errors {}`, a parked seal of `{'added': 3, 'dropped': 0}` with approved 20 and observed 23, and `wire.sent []`.

**A15: applied, and reproduced with the errata prototype.**
- `test_confession`'s single beat observed 10, recorded 9 and parked 9 (0.2218 s). The module ran 53, OK, 26.9 s.
- `test_living_loop` (bound) ran 20, OK, with no organ record.

**A16: applied.**
- References are now by symbol. The ⚑ lines are byte-identical, checked with `git diff`.
- The escalation quote is whole, and the count is 12. The r17 anchors I re-read are true: `console_api.py:1320/1340/1357`, `Holds.tsx:534/540/541`.

**Rulings 175 and 178.** The errata carries 175, and its design is 178's option word for word. Nothing of his is decided by the errata. F-1 as amended and F-2's departures go back to him, and the errata says so.

**Other measurements this round:**

| Measure | Earlier prototype (first report) | Errata prototype |
|---|---|---|
| Organ time per observation | 14.3 ms | 19.6 ms |
| Organ time in total | 1.91 s over 111 beats | 2.55 s over 53 beats (`test_living_loop` + `test_confession`) |
| `test_living_loop` wall | 39.5 s (r17 baseline 38.0 s) | 47.7 s |

The per-observation rise comes from the three additions: the enclosure read, `assert_active_card` and `SET LOCAL`. The organ accounts for at most 2.55 s of the wall; I did not measure what the remainder was.

## What a person sees
- **The operator.** An answer to a park now succeeds (200) even while a new delta is recording on the same card; the machine yields and retries on the next beat. Without the yield it was a 500. The park and its task behave as measured in legs 3–6.
- **Members, recipients and the reporter:** unchanged. Within-guard additions are recorded and nothing is sent to them (ruling 175).
- **The verifier:** GREEN, with `approved_count`/`observed_count` and "observed, not applied" in the sealed cause.

## BLOCKING
**None.**

## Advisory
- **A1. W6's beat carries a second, lawful error.**
  - On a non-synthetic tenant the beat reports `errors == {'emergency_handoff': 'HandoffRefused: This handoff unit serves the fictional enclosure only.'}` (measured). The errata names no beat helper for W6, and the precedent `_beat` in `test_walked_reach` asserts `errors == {}`.
  - Cure: W6 asserts exactly that one error key, or uses a beat that does not assert empty errors. Otherwise both W6's r17 red and its green fail for the wrong reason.
- **A2. How a card lands on its own place is unnamed for W3–W6.**
  - `_confident`'s U3 always answers `space-loop-hall`, so the report route cannot reach another place.
  - Measured pattern: `test_confession::_a_signed_notice`. Insert a `triaged` card, run `assess_and_draft(entities=[own place])`, then `record_approval` and one wired beat, which reaches `notice_active`. The park is then the card's only open task (W5's precondition, measured).
  - Cure: name this pattern in §5.
- **A3. F-7 is answered by ruling 178, with exactly the reading that is built.**
  - Cure: mark F-7 RULED in the records and in the next errata, and cite 178 on W2's `(0,1)` row. No design change.
- **A4. The sealed cause restates row 6's numbers as prose.**
  - It reads "more than 1/20 or more than 25", while ruling 178's reading asks for one copy of the numbers.
  - Cure: format the cause string from `_SEEDS["D048-row6"]`.
- **A5. `audience_delta.py`'s header will no longer be fully true.**
  - It says "Pure, unused audience diagnostics" and "No caller … is connected here", and it stays unedited while production reads its private `_SEEDS`. An edit to the diagnostic's seed table would silently move production parks.
  - Cure: add a dated, words-only line naming RA-1 as the reader of `_SEEDS["D048-row6"]` and put the file on U-B's paths, or give the seed a public name.
- **A6. The seeds refusal has no witness.**
  - The refusal (`is_name_shaped`, a trust-boundary check on model-derived refs sealed into an INSERT-only row) has no named witness and no σ. W1 and W3 would stay green if it were removed.
  - Cure: one witness — a non-name-shaped seed is refused before the transaction and nothing is sealed — with its σ. Or state why none is owed.
- **A7. `approved_count` means "approved and still owed".**
  - After leg 7's revocation it is 19, for an approval that bound 20. The cause says this; the key does not.
  - Cure: say so in §3's verifier line (or name the key `owed_count`).

## Could not verify
- **σs not driven:** I drove only σ2 and σ13. σ1, σ3–σ12 and σ14 were not driven.
- **W4** was not re-driven with the 250 ms timeout. Its earlier measurement ran without it. By reading, the second worker waits only for the first's short transaction.
- **D-13's predicate** was not run.
- **A real deployment's `deadlock_timeout`** is not measured. The errata names the ceiling.
- **The race** was measured in one interleaving for each arm (with the yield, and σ13).
- **Line counts:** the errata's 678 lines against my 680, by `wc -l`.

## Closure
- **Container:** `spine-intake-test-pg-4774` was removed with its volume at the end of every run. At 02:36:06 IST the container count read 0.
- **Processes:** no process of mine is running (0).
- **Worktree:** the prototype was reverted before removal (0 status lines at `d3c31be4`), and the worktree was removed. Worktrees for 4774: 0.
- **What I wrote:** only under `<S>/4774/`, in `probe/` and `proto-e1/`.
- Nothing was committed or pushed. No `gh`, no network, no harness refusals.

SAFE
