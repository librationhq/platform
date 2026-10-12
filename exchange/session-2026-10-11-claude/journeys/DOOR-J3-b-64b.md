*Saved verbatim by the orchestrating hand from worker 4989's SubagentHandback message (DOOR-J3-b, the ruling-64(b) third vantage over the J3 lexicon unit; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:40 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

**DOOR 4989 — the ruling 64(b) bypass door for J3, the tripwire lexicon v1.7 → v1.12, on `claude/j3-lexicon-4945` at `b06d639ad`, compared with main `a2eed0dfb`**

I worked report-only and edited nothing. The worktree had 0 `--ignored` porcelain lines before my runs and 0 after; HEAD is unchanged. Containers named for 4989 at the end: 0. Scratch was deleted. I did not run `test_journey_4` or `test_sms_inbound`, so there was no bytecode or container of theirs to remove.

## 64(b)

**1. The checks in the two test modules.** I counted every call whose name starts with `assert` or `fail`, as a multiset of `ast.unparse`, inside each `def test*`. Helper functions are counted separately. There are no bare `assert` statements at either end.
- **test_intake:** test functions go from 17 to 22, helpers stay at 4. Checks go from 70 to 80. Helpers hold 0 checks at both ends. Nothing is lost from main's multiset, and all 10 new checks sit in the 5 added tests.
- **test_api:** test functions go from 23 to 24, helpers stay at 6. Checks go from 86 to 93. Nothing is lost, and all 7 new checks sit in the 1 added test.
- I stripped the added functions from each tip module and compared the rest to main with `ast.dump`: identical. **0 base statements changed or missing**, module level included.

**2. The corpus as a checker.** `H.load()` reads `corpus/*.json`. Three files declare a `tripwire` verdict: 33 declarations in all, 3 true at main and 4 at the tip. The ids are the same at both ends, and each end agrees with its own lexicon (0 disagreements).
- **One verdict moved:** `tw2.notbreathing.01`, false → true. Its report text and route are unchanged.
- **It is the designed path.** The test's own docstring says "this REDS and the case moves" (`test_corpus.py:1461–1463`). The move adds a firing assertion; it takes nothing away.
- **Could the same mechanism hide a regression?** In `test_corpus` alone, yes. That module pins the case count, at least 12 declarations and at least one true verdict, but not how many verdicts are true. So a lost lexicon phrase plus a verdict moved back to false would pass it.
- **What guards against that:** `test_intake.py:728–729` holds "my roommate won't wake up" and "he wont wake up" as positives. In scratch I removed both stems, and all three strings went false. A hidden regression would therefore also need an edit to a base test, which this enumeration catches.

**3. The scan.** I collected every string from both trees under `packages`, `evals`, `web/src`, `db`, `evidence/briefs` and the worst-case tranche: `.py` string constants (by AST), JSON strings and keys, every line, and every paragraph. That is 1,306 files and 227,693 unique strings.
- **main → tip:** 554 strings now fire, **0 stop firing**.
- **v1.11 → v1.12:** 0 stop.
- **v1.10 → v1.12:** only the four food negatives stop ("some bread / cake / pie / toast").
- Main's terms are all still present at the tip; `_EXACT` and `_fold` are byte-unchanged. The whitespace step cannot remove a match.

**4. The gates.** I drove 10 frightened and 10 benign sentences through each gate.
| gate | frightened sentences that fire | benign sentences that stay silent | frightened sentences that fall through |
|---|---|---|---|
| shoot a video | 7 | 9 | "…shoot a photo of me and then kill me", "…shoot a video of himself shooting people", "…shoot a video and then shoot everyone" |
| stroke | 5 | 9 | "had a minor stroke", "showing stroke signs", "possible stroke in room 204", "having a mini stroke", "a stroke of some kind" |
| bomber | 7 | 8 | "there is a bomber in the library", and two more like it |
| cut myself | 8 | 7 | two contrived sentences only |

- **None of the 15 fall-throughs fired on main.** Every one except "a stroke of some kind" fired at v1.9, an intermediate commit.
- So no gate gives up anything the landed floor caught.

**5. The misspelling table.** It cannot remove a match.
- No term contains any of the six words as a whole word. "kil" does sit inside four terms as a substring ("kill myself" and the like), but the table only replaces the whole word `\bkil\b`.
- Across 210,290 strings, the table removed 0 matches. I also inserted each misspelling at every word gap of 2,110 firing strings (124,518 sentences): 0 matches lost.
- It can add false ones: "het stuk in de lift is kapot" fires. That is disclosed at `tripwire.py:527–532`.

**6. The modules,** run with Python 3.14.3 between 15:34 and 15:37 IST: `test_intake` Ran 22 OK; `test_corpus` Ran 53 OK; `test_api` Ran 24 OK; `test_suite_integrity` Ran 6 OK.

## The entry
- The entry only appends (+21/−0).
- Its test counts (21 and 29 functions, 0 changed, checks 70→80 and 86→93) match mine.
- Its string counts use a narrower definition (325 files, 27,168 strings), but agree with mine on 0 downward flips and on the four food negatives.
- The corpus move is recorded with its note, its unchanged route and its paired revert.
- It names both owed doors: the door on v1.12 and this one. Neither has answered in the entry yet.

## BLOCKING
**None.**

## Advisory
- **A1. Three gates are wider than the harmless sentences they exist to silence.** That is the shape door 4949 refused twice on "cut myself".
  - It is not a 64(b) weakening, because main caught none of these sentences.
  - The file's own v1.5 rule — "a cheap recall gain always beats carrying a known miss" — argues for taking these at the next touch.
  - Possible cures:
    - bomber: change `(?!er)` to exclude only the jacket and the plane;
    - stroke: exclude "a stroke of" only before the benign nouns (luck, genius, the pen, midnight), and add the minor-stroke, mini-stroke and stroke-signs phrasings;
    - shoot: take "of" and "and" off the follower list.
  - The hand decides.
- **A2. `test_corpus` does not pin how many declared verdicts fire.** The guard today is the `test_intake` positives plus this register-and-door procedure.
- **A3. "No lexicon term contains any of the six words" is true only word for word.** "kil" is inside "kill". This is harmless, because the table replaces whole words only.
- **A4. Entry 32 should get this door's verdict appended**, append-only.

## Could not verify
- Python 3.12, which CI runs, was not run.
- Door 4949's fifth round on v1.12: I found no report for it in `journeys/`.
- I did not drive the gate sentences through the HTTP doors.

SAFE
