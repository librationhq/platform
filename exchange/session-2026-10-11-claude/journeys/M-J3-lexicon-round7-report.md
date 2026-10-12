*Saved verbatim by the orchestrating hand from worker 4945's round-7 SubagentHandback message (M-J3 tripwire v1.13 and the entry's corrections; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:33 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

**MAKER 4945, round 7: tripwire v1.13 and entry 32's corrections**

v1.13 is done in three commits on `claude/j3-lexicon-4945`, on top of `b06d639ad`. All eleven named fall-throughs now fire, both scans show 0 strings that stop firing, and every module is green. Nothing was pushed or fetched. The tree is clean (`git status --porcelain --ignored` prints 0 lines), and 4945 containers at the end: 0. Tests ran on Python 3.14.3; CI runs 3.12, which these runs do not cover.

**Commits and numstats:**
- `3afcf24fa`: red first, `test_intake.py` +54 −0
- `f6007091b`: the cure, `tripwire.py` +26 −7 and `test_intake.py` +8 −1
- `f6a142946`: the entry, `exchange/CHECKER_CHANGES.md` +14 −9

File hashes at the tip (sha256 first 16 · lines):
- `tripwire.py` `711d8f073177e145` · 568
- `test_intake.py` `d92b55aa14af1415` · 1100
- `CHECKER_CHANGES.md` `43ea04daa1d5fce4` · 751

**Red first** (whole test_intake on v1.12 with the new witness):
```
FAIL ('shoot')  MISSED: "he said he's going to shoot a photo of me and then kill me"
FAIL ('stroke') MISSED: 'my roommate had a minor stroke'
FAIL ('bomber') MISSED: 'there is a bomber in the library'
Ran 23 tests … FAILED (failures=3)
```
The door's shoot and stroke sentences are written whole; it elides their opening words, so those words are mine. Two bomber companions and all the harmless sentences are also mine, because the report gives only counts for them.

**The cure:**
- **shoot:** "of" and "and" come off the follower list.
- **stroke:** "a stroke of" is silent only before luck, genius, the pen or midnight. "minor stroke", "mini stroke", "mini-stroke", "stroke signs" and "possible stroke" are added.
- **bomber:** "a bomb" is silent only before "bomber jacket" or "bomber plane".
- **One change to my own v1.10 test:** "I'm going to shoot a photo of the ramp" now fires. I moved it out of the v1.10 negatives into an asserted kept-noise line, because silencing it would lose "shoot a photo of me and then kill me".
- "cut myself" is unchanged from v1.12.

**The gate drives** (main / v1.12 / v1.13):
- **Now fire** (`- - T`): "shoot a photo of me and then kill me"; "shoot a video of himself shooting people"; "shoot a video and then shoot everyone"; "had a minor stroke"; "showing stroke signs"; "possible stroke in room 204"; "having a mini stroke"; "a stroke of some kind"; "there is a bomber in the library"; "a bomber just walked into the dining hall"; "there's a bomber on campus".
- **Still miss, kept:** "I cut myself a slice of my arm" and "I cut myself a piece of skin off". The entry names these as a recall ceiling.
- **The door's count doesn't add up:** its table rows sum to 13 (3 + 5 + 3 + 2), but its text says 15.
- **Harmless sentences:** all silent except the kept-noise ramp sentence.

**Scan in the entry's definition** (`.py` constants by AST plus JSON strings), run once from main and once from v1.12:
`python3 -I -B -W ignore $SP/flips2.py OLD NEW $W packages evals web/src exchange/worst-case-cases-2026-09-03 evidence/briefs db`
```
main→v1.13:  files 325 strings 27194 up 300 down 0
v1.12→v1.13: files 325 strings 27194 up 17 down 0   (5 new stems, 11 fall-throughs, the ramp sentence)
```
- Partitions at v1.12: 15 strings with no occurrence in any branch file; 34 with an occurrence outside the branch, 23 of them in `drive_d02_claims.py` alone.
- The 27,168 count includes empty and whitespace-only strings; without them it is 27,136. v1.13 gives the same partitions.

**Scan in the door's wider definition**, over both trees:
`python3 -I -B -W ignore $SP/flips3.py OLD NEW $SP/tree_main $W -- packages evals web/src db evidence/briefs exchange/worst-case-cases-2026-09-03`
```
main→v1.13:  files 651 unique strings 227815 up 599 down 0
v1.12→v1.13: files 651 unique strings 227815 up 41 down 0
```
651 is text files per tree, with 2 undecodable files skipped in each. The door counted 653 per tree, about 1,306 in all.

**Module runs**, one per call:

| module | result |
|---|---|
| test_intake | `Ran 23` OK |
| test_corpus | `Ran 53` OK |
| test_api | `Ran 24` OK |
| test_damper | `Ran 57` OK |
| test_journey_1_member_reports | `Ran 1` OK |
| test_journey_4_maintainer_recovers | `Ran 1` OK; I removed the 13 `__pycache__` folders it wrote |
| test_suite_integrity | `Ran 6` OK |
| test_console | `Ran 54` OK |
| test_sms_inbound | `Ran 13` OK; I removed its container |

- test_intake also ran once more as the red-first run.
- archmap is byte-equal.
- AST against main: test_intake 21 and test_api 29 base functions; 0 changed, 0 removed; 6 and 1 added. Assertion calls went 70→83 and 86→93.
- The person-data scan over all 845 added lines of the branch found 0.

**Entry 32**, corrected in place before landing:
- the ruling-235 citation, in door 4949's wording, with the note that it resolves once `RULINGS_2026-10-11.md` lands with R-2;
- the partitions and the empty-string count;
- the six-word place name moved to a labelled "Recall ceilings" line;
- door 4989's A2 recorded as the check's stated ceiling, with the one-sentence reason;
- both doors' verdicts, with their files and last lines (`SAFE`);
- the v1.13 round, pointing back, with the door owed on these commits.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/j3-lexicon-4945 revert --no-edit f6a142946 f6007091b 3afcf24fa`

f6a142946b7279d60902bae5e1f45d5f9fd4acfd (local, not pushed)
