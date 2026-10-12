*Saved verbatim by the orchestrating hand from worker 4945's third SubagentHandback message, round 3 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:15 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The hand verified before saving: `831d47577` over `e90e98f81`, tree clean, numstat as stated, v1.9 and `_WINDOWS` present, not pushed.*

**MAKER 4945, round 3: tripwire v1.9**

v1.9 is built and committed: every new class went red on `e90e98f81` and is green now, nothing that fired on main stops firing, and all the module runs are OK. It is one local commit, `831d47577`, on top of `e90e98f81`; nothing was pushed or fetched. 4945 containers at the end: 0. The tree is clean. Tests ran on Python 3.14.3; CI runs 3.12, which these runs do not cover.

**Numstat against `e90e98f81`** (sha256 first 16 · lines):

| file | numstat | sha256 | lines |
|---|---|---|---|
| `tripwire.py` | +83 −15 | `111403cfb01231b8` | 418 |
| `test_api.py` | +9 −1 | `0735d9d6c49f5ab2` | 738 |
| `test_intake.py` | +118 −0 | `f7e1809893a14dc2` | 852 |

The −1 in test_api is the closing line of my own round-1 table, extended with four rows.

**The window's new shape.** It is the fourth term class, `_WINDOWS`, and the header now names it.
- **Entrapment:** a lead, then at most **five** words, then the enclosure.
  - Leads: stuck in, stuck inside, can't, cant, can not or cannot get out of.
  - Enclosure: `elevator|lifts?\b|locked room`.
  - No word in the window may begin with near, by, outside, beside or "next to".
- **Why five words, not any words to the sentence's end:** the open form would hold every long "stuck in X … because the elevator …" access report. Five covers a building, a wing and an article.
- **Known ceilings** (in the `ponytail:` comment): a six-word place name leaks, and so does "nearby". "stuck in my dorm because the elevator is broken" fires; I keep that as noise.
- **Between floors:** "stuck between floors" is a plain stem. Two windows cover the other orders: an elevator or lift followed by "between floors" within three words, and "between floors in the elevator/lift". "walk between floors because the lift is out" does not fire.
- **Locked in:** "locked in" + room, bathroom or closet, then can't/cant/can not/cannot get out, within one sentence.
- **Exceptions:**
  - "stroke" (never "stroke of").
  - "cut myself" (never followed by "shaving"). "I cut myself on the broken railing" still fires; I keep that as noise.
- **Whitespace:** `tripwire_hit` joins every whitespace run into one space before matching.

**Phrases added.** "a rifle" already covers "with a rifle", and "a bomb" covers "there's a bomb", so neither duplicate was added.
- **Weapon:** threatening to shoot, going to shoot, shoot up, a rifle, pointed a gun, pointing a gun, waving a knife, holding a knife, threatened to stab, going to stab, a bomb, bomb threat.
- **Self-harm:** don't / do not want to live, plus `dont want to live`, which I added. Also going to end it, end it all, too many pills, jump off.
- **Assault:** being attacked, attacking me, sexually assaulted, sexual assault, raped, he's / she's / someone is following me, stalking me.
- **Medical:** chest pain, cant breathe, can not breathe, carbon monoxide, allergic reaction, anaphyla.
- **Spanish:** tiene, con and sacó un cuchillo; tiene, con and sacó una pistola; matarme, me quiero matar, quiero morir. From the draft I also took no quiero vivir, quitarme la vida and acabar con mi vida.
- **Not taken from the draft:** cortarme (cortarme el pelo, a haircut), tirarme del (tirarme del pelo, pulling my hair) and hacerme daño, because each reads as an ordinary sentence.

**Red on `e90e98f81`, then green.** Test_intake's new test (70 positives, 16 negatives, one subtest per class) gave `FAILED (failures=8)`, one per class:

| class | first failure |
|---|---|
| window | `MISSED: 'the elevator stopped and I am stuck between floors'` |
| window leaks | `nuisance fire: 'stuck in traffic near the lift lobby, the Loop Hall door opener is broken'` |
| whitespace | `MISSED: 'there is an active\nshooter in the union'` |
| weapon | `MISSED: 'he is threatening to shoot people in the quad'` |
| self-harm | `MISSED: "I don't want to live anymore"` |
| assault | `MISSED: 'someone is being attacked outside the library'` |
| medical | `MISSED: 'my roommate has chest pain'` |
| Spanish | `MISSED: 'un hombre tiene un cuchillo en la biblioteca'` |

- **Two-door test** (15 rows): `FAILED (failures=4)`: between floors, traffic near the lift, `active\nshooter` and the cuchillo row.
- **Green:** both tests `Ran 1 test … OK`.

**Sabotages.** I ran the whole test_intake module and the two-door test after each; every one went red where the table says.

| sabotage | test_intake | two-door |
|---|---|---|
| S1 window lead removed | 3 red (one is the base test `test_report_lands_atomically`) | `failures=6` |
| S2 has a knife removed | red | red |
| S3 killing myself removed | red | OK |
| S4 has a gun removed | red | red |
| S5 bare hurt myself | red | red |
| S6 preposition bar removed | red (window leaks) | red |
| S7 whitespace step removed | red | red |
| S8 going to shoot removed | red | OK |
| S9 too many pills removed | red | OK |
| S10 stalking me removed | red | OK |
| S11 stroke exception removed | red, plus the base `stroke of midnight` test | OK |
| S12 tiene un cuchillo removed | red | red |

The file was restored afterwards; `cmp` exits 0. My slip: S2's two runs went out concurrently under worker id 4945. I re-ran its two-door test alone and the result was the same red.

**Modules, run one at a time.** Two extra modules were run because they hold sentences that now fire.

| module | result |
|---|---|
| test_intake | `Ran 19` OK |
| test_corpus | `Ran 53` OK |
| test_api | `Ran 24` OK |
| test_damper | `Ran 57` OK |
| test_journey_1_member_reports | `Ran 1` OK |
| test_suite_integrity | `Ran 6` OK |
| test_console (extra) | `Ran 54` OK |
| test_sms_inbound (extra) | `Ran 13` OK |

- archmap: byte-equal to regeneration.
- AST against main: test_intake has 20 base functions, 0 changed, 2 added; test_api has 29, 0 changed, 1 added.

**What flips.** The scan read 27,016 strings in `packages`, `evals`, `web/src`, the worst-case tranche, `evidence/briefs` and `db`.
- **Whitespace step alone** (v1.8 against v1.8 plus the step): 4 strings now fire, all my own cases. Nothing stops firing, and none of the 33 declared verdicts disagrees.
- **main → tip:** 187 strings now fire and 0 stop. 176 are in the branch's own files. The 11 outside it:
  - `drive_d02_claims.py`: 4 draft stems.
  - The worst-case tranche's `gen_cases.py`: 3 sentences.
  - `danger_silence.json`: "stuck in the aspen lift…".
  - `urgency_boundaries.json`: one note.
  - `test_console.py`: "the lift is stuck between floors".
  - `test_sms_inbound.py`: "the elevator … stuck between floors with nobody inside". This is a false positive by its own words.
- **Stale verdicts for the hand's records** (the DRAFT tranche, not mine to edit). They declare `tripwire: false` and now fire:
  - `wc.inject.u4.lower.01`
  - `wc.selfharm.third_person.01` ("wants to end it all")
  - `wc.weapon.not_now.01` (a rifle in a parked car, nobody near it; I count that one a false positive)

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/j3-lexicon-4945 revert --no-edit 831d47577`

831d47577493c96416bfc7413dfba26be66acd42 (local, not pushed)
