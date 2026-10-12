*Saved verbatim by the orchestrating hand from worker 4953's SubagentHandback message (round 3; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:10 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4953, round 3: CHECKER_CHANGES entry 32 and journey 1's stranger re-binding, at `3762bdd41`

The entry is accurate except for two lines, corrected below. The re-binding is exact, and `test_stranger` is now `Ran 34 tests in 6.164s` / `OK`. Verdict SAFE.

`3762bdd41` is one commit over `b39d25eb1` and changes no code, test, migration or web file. The worktree was clean before and after (0 porcelain lines, the same three ignored paths). Containers for 4953: `0`. I created no scratch files this round.

**The re-binding**
- `shasum -a 256` of journey 1 at `a2eed0dfb` is `65c7ab56d8c6ad366f6eeae3b5251f36aafa3f26684996eb72f0b0303713c51d`.
- At `3762bdd41` it is `361c512a582780acfb86ecea42a23d97ef97a3aab2f8a5d795122eaba3adeb95`, the value the index now holds.
- The index diff is 1/1, that line only. `files` still has 14 entries, `required_ids` 6, and `reviewed_base` is untouched.
- Journey 1 has not changed since `8d3990a42`, so these are the bytes I reviewed in both earlier rounds.

**What I checked line by line**
- **R1, R2 and S1 citations:** every one points at the line it quotes in the saved reports.
- **Product and test numstat, `a2eed0dfb..b39d25eb1`:** matches all 11 files.
- **The four base assertions:** match my enumeration verbatim.
- **The ALWAYS pin:** 106 / 106 / 107, as measured.
- **Counts by my definition:** match.
- **Controls and sabotages:** match.
- **Doors line:** door 4954 reviewed `8d3990a42`, per its own header.
- **The five conditions of ruling 123** (RULINGS_2026-09-30.md:15): listed correctly. Condition 2 is honestly marked "not met on record".
- **My answer to condition 2's question:** NO. The re-binding binds exactly the reviewed bytes and does not weaken the instrument. But I am the door that signed the file under condition 1, so I do not claim to be the second door. That call is the hand's.
- **Revert and digest lines:** accurate.

## Verdict on the entry and the re-binding

Two corrected lines. Both concern record accuracy only; neither changes a behaviour, the base-assertion count or the re-binding.

1. **The eleven.** One error is my own: R1:90's "each present exactly once in both" was wrong. Corrected line:
   "**The eleven repeat-contract assertions are untouched:** 11 occurrences of 10 distinct statements (`self.assertTrue(s2.json()['already_sealed'])` occurs twice in `test_api`), the same counts on main and the tip, and `git diff` touches none of their lines (R1:90, corrected by door 4953 in its round 3; R2:58). At `b39d25eb1` the write-once witness adds an identical `self.assertEqual(self._web_success(report, already=True), first)`, so that text now occurs twice in `test_deflection_channel`; this is an addition, counted in R2:55."
2. **The renumber debt.** The entry drops the condition in R2:66. Corrected clause:
   "…and three comment mentions in `app.py` (R1:48–54); the ALWAYS anchor only if the units landing ahead add ALWAYS triggers (R2:66); and the dated re-measure notes in `test_migrations.py` that name 0129 (door 4953, round 3). FD-1's bundle sha re-binds at integration (R1:107)."

SAFE
