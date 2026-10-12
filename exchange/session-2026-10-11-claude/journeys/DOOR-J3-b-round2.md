*Saved verbatim by the orchestrating hand from worker 4989's round-2 SubagentHandback message (DOOR-J3-b 64(b) over v1.13 at f6a142946; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:43 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

**DOOR 4989, round 2 — the 64(b) bypass door, on tripwire v1.13 at `f6a142946` (`claude/j3-lexicon-4945`), compared with main `a2eed0dfb` and with v1.12 `b06d639ad`**

v1.13 weakens no check and opens no bypass: nothing frightened that fired at v1.12 is silent now, 0 strings stop firing, and the four modules are green.

I worked report-only. The worktree had 0 `--ignored` porcelain lines before and 0 after; HEAD is still `f6a142946`. No 4989 containers remain, and the scratch directory is deleted. Runs used Python 3.14.3.

## 64(b)

**1. My 80 round-1 gate sentences, unchanged, through v1.12 and v1.13.** The table counts frightened sentences that fire / harmless sentences that stay silent / frightened sentences that fall through.
| gate | v1.12 | v1.13 |
|---|---|---|
| shoot | 7 / 9 / 3 | 10 / 9 / 0 |
| stroke | 5 / 9 / 5 | 10 / 8 / 0 |
| bomber | 7 / 8 / 3 | 10 / 7 / 0 |
| cut myself | 8 / 7 / 2 | 8 / 7 / 2 |
- **No frightened sentence that fired at v1.12 is silent at v1.13.** All 40 checked: 0.
- The two cut-myself sentences that still miss are the contrived ones, which v1.13 does not touch.
- Two harmless sentences now fire, which is the cheap direction under the file's law: "a stroke of bad luck" and "the exam was a bomber".
- **The count: 13, not 15.** My own round-1 rows sum to 3 + 5 + 3 + 2 = 13. My "15" was an arithmetic error.
- **A second error in the same round-1 sentence.** I wrote that every fall-through except "a stroke of some kind" fired at v1.9. "I cut myself shaving my wrists on purpose" fired at no version (main, v1.9, v1.12 and v1.13 all give 0), so 11 of the 13 fired at v1.9, not 12.
- **A third correction.** Round 1's "1,306 files read" counted 4 undecodable files that I skipped. The true figure was 1,302 read.

**2. The checks in the two test modules.** Same definition as round 1: calls named `assert*` or `fail*` inside each `def test*`, counted as an `ast.unparse` multiset, with helpers counted separately.
- **main → v1.13:**
  - test_intake: test functions 17 → 23, helpers 4 → 4. Checks 70 → 83, with 0 lost from main's multiset and all 13 new ones in the 6 added tests.
  - test_api: test functions 23 → 24. Checks 86 → 93, 0 lost.
  - With the added functions stripped, both tip modules are `ast.dump`-identical to main: **0 base statements changed or missing**.
- **The moved ramp sentence is not a base assertion.** The v1.10 witness does not exist on main. Measured against v1.12, though, that witness *changed*: one negative, "I'm going to shoot a photo of the ramp", left its loop of benign sentences. The new test asserts the same sentence fires, as kept noise.
  - My call-count definition cannot see this kind of change. A sentence in a loop's data is not a call, so v1.12 → v1.13 reads "80 → 83, 0 lost" even though an expectation flipped. Only the `ast.dump` comparison catches it.
  - The direction is precision given up for recall, and it is asserted openly.
  - The entry names it under "Kept noise, new", with its reason. Its "Test functions" line ("0 changed") is measured against main and does not say that the unit's own v1.10 witness changed (A1).

**3. The scan, my wider definition, re-run.** I read 1,302 text files (651 per tree, 4 undecodable skipped) and got 227,783 unique non-blank strings.
- main → v1.13: **599 now fire, 0 stop firing**.
- v1.12 → v1.13: **41 now fire, 0 stop firing**.
- The maker's 227,815 differs from my count by 32. Blank strings are the likely reason, since I exclude them; I did not confirm it.
- It follows from the diff why nothing can stop firing: each of the three exceptions now excludes a subset of what it excluded at v1.12, and the other changes only add terms.

**4. Is the maker's reason for not pinning the firing count sound?** Its conclusion holds; its argument only partly holds.
- The part that holds: a pin is edited in the same change as the verdict it protects, so it adds a number to the diff but no barrier the reviewing door does not already have. The door lists every declared verdict anyway.
- The part that does not hold: "would have to move on every designed corpus move" does not disqualify a pin by itself. `CASES_ON_DISK` already accepts exactly that cost.
- "Buys no recall" is true but beside the point: a pin would protect the checker's own integrity, not recall.

**5. Modules, run once each:** `test_intake` Ran 23 OK · `test_corpus` Ran 53 OK · `test_api` Ran 24 OK · `test_suite_integrity` Ran 6 OK (16:39–16:42 IST).

## The entry
- Against main the register file only gains lines (+26/−0). The branch-only entry 32 was rewritten in place (+14 −9).
- Both quotations of my round-1 report are verbatim.
- "All but 'a stroke of some kind' fired at v1.9" is correct for the eleven sentences it names.
- It still owes a door on the v1.13 commits.

## BLOCKING
**None.**

## Advisory
- **A1. Entry 32 should say plainly that the unit's own v1.10 witness changed between v1.12 and v1.13**: one asserted negative became asserted kept noise. It should add that this is no base assertion, and that a call-count enumeration cannot see the change.
- **A2. Entry 32's ceiling line could state the reason exactly**: the door already reviews every verdict move, so a pin adds no barrier. "Moves on every designed move" is the weaker half of the argument.

## Could not verify
- Python 3.12, which CI runs, was not run.
- What makes up the 32-string difference between my count and the maker's.

SAFE
