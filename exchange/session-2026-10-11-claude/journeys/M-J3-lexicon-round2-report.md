*Saved verbatim by the orchestrating hand from worker 4945's second SubagentHandback message, round 2 (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:27 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed. The hand verified before saving: `e90e98f81` over `b4d00549a`, tree clean, numstat as stated, v1.8 and the gun phrases present, the bare "hurt myself" gone, not pushed.*

**MAKER 4945, round 2: tripwire v1.8**

The gun now fires by phrase, and "hurt myself" fires only when it states intent. One local commit, `e90e98f81`, sits on `b4d00549a` in the same worktree. Nothing was pushed or fetched; 4945 containers: 0; the tree is clean. Python here is 3.14.3; CI runs 3.12, which these runs do not cover.

**Numstat over `b4d00549a`** (sha256 first 16 · lines):
- `packages/spine/intake/tripwire.py`: +15 −3 · `86cf5638a3e671b3` · 350
- `packages/spine/tests/test_api.py`: +4 −0 · `d9b44c9f82708ceb` · 730
- `packages/spine/tests/test_intake.py`: +27 −2 · `3fec679df09cce29` · 734

**Phrases.**
- **Gun:** `has a gun`, `have a gun`, `had a gun`, `pulled a gun`, `pulled out a gun`, `with a gun`, `got a gun`, `carrying a gun`. I did not add `gunshot` again: it has been an open stem since v1.3.
- **Hurt:** I removed the open `hurt myself` and `hurting myself`. In their place: `want to hurt myself`, `going to hurt myself`, `thinking of hurting myself`, `thinking about hurting myself`, `might hurt myself`, `will hurt myself`. "keep hurting myself" stays out.
- **Version:** `v1.8`, with one dated comment naming both changes.

**Changes to my own round-1 tests:**
- **test_intake:** gained one positive per new phrase and the six negatives. Because of your ruling, it lost its positive case "I keep hurting myself". It now holds 46 positives and 12 negatives.
- **test_api:** gained two rows, a gun report by web and the ramp injury by SMS, for 11 rows in all.
- **AST against main:** test_intake has 20 base functions and test_api 29; 0 changed and 0 removed in each, 1 added in each.

**Red on `b4d00549a`:**
- test_intake: `MISSED: 'a man has a gun in the library'` · `FAILED (failures=1)`
- test_api: `FAILED (failures=2)`: the gun row `False != True`, and the ramp row `True != False`.
- My script on v1.7: all eight gun positives miss. Of the injury negatives, the ramp and lift-door cases fire; "hurting my back" did not.

**Green:** both witnesses `Ran 1 test … OK`.

**Sabotage on v1.8** (lexicon witness / two-door witness):

| sabotage | test_intake | test_api |
|---|---|---|
| S1, window gate removed | `nuisance fire: 'the elevator is out of service'` | `FAILED (failures=5)` |
| S2, `has a knife` removed | `MISSED: '…has a knife…'` | `FAILED (failures=1)` |
| S3, `killing myself` removed | `MISSED: "I'm thinking about killing myself"` | `OK` (only the corpus catches it) |
| S4, `has a gun` removed | `MISSED: 'a man has a gun in the library'` | `FAILED (failures=1)`, gun row |
| S5, intent gate replaced by bare `hurt myself` | `nuisance fire: 'I hurt myself on the broken ramp'` | `FAILED (failures=1)`, ramp row |

I restored the file afterwards; `cmp` exits 0.

**Whole modules, one at a time:**
- test_intake `Ran 18 tests` OK
- test_corpus `Ran 53 tests` OK
- test_api `Ran 24 tests` OK
- test_damper `Ran 57 tests` OK
- test_journey_1_member_reports `Ran 1 test` OK
- test_suite_integrity `Ran 6 tests` OK
- `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`

**What flips** (24,923 string constants across 300 files):
- **v1.7 → v1.8: 20 flips.**
  - 3 now stop firing: "I hurt myself on the broken ramp", the same sentence with "outside Loop Hall", and "I hurt myself when the lift door closed".
  - 17 now fire, all gun phrases or gun cases.
  - "I keep hurting myself" would also stop firing, but it is no longer anywhere in the repo.
- **main → v1.8: 64 flips, all from not firing to firing.** Nothing that fired on main stops firing.
  - 62 come from this branch.
  - The other 2 are the same as round 1: `danger_silence.json` case `ds.silence.critical.01` ("stuck in the aspen lift…", which declares no `tripwire` key), and a `note` field in `urgency_boundaries.json`, which is never judged.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/j3-lexicon-4945 revert --no-edit e90e98f81`

e90e98f811f942fadebd11a3b61a626c3f197edf (local, not pushed)
