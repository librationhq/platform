*Saved verbatim by the orchestrating hand from worker 4971's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:13 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 4971: LED-2 records round. Subject `claude/led2-guard-witness-4861` at `a484ed2c8`. I built none of it. The worktree printed 0 lines of `status --porcelain --ignored` before and after my work. I wrote nothing in it, ran no Docker container (0 named 4971), used Python 3.14.3, and deleted my scratch.

**The re-binding (`679c23255`).** `git diff 5394d7f0e 679c23255 -- tools/stranger_sources.json` changes only the three digest lines. `reviewed_base` and `required_ids` are untouched. The file has 15 keys and no duplicates. `cmp` against `REGISTER-POSTIMAGE.json` gives rc 0. The sha256 moves from `288e0021` to `6802d3fd`. I hashed each file at `a484ed2c8` with `shasum -a 256`, once from the git blob and once from the worktree file:

| file | index | blob | file | door c |
|---|---|---|---|---|
| test_capability_ledger.py | 66defa4a48d8d23f | Y | Y | c:19 Y |
| tools/ledger_disposition.py (added) | b990539eb0d25c26 | Y | Y | c:20 Y |
| tools/stranger.py | 400c897000ede200 | Y | Y | c:21 Y |
| the other 12 (`__init__`, db_util, local_tsa, stranger_capture, journeys 1–5, living_loop, third_party_verifier, verifier) | unchanged lines | Y ×12 | Y ×12 | c:29 |

The full 64-hex values of the three moved digests equal door c's lines 19–21 character for character. This agrees with c:30.

**The caller.**
- Red, on `5394d7f0e`'s register (a `git archive` copy in scratch): rc 1, `packages.spine.tests.stranger_capture.Refused: source contract coverage changed`.
- Green, in that same copy with the new register swapped in: `check_source OK; files bound: 15`, rc 0.
- Green, in the worktree at HEAD: `check_source OK; files bound: 15`, rc 0, with the module loaded from the worktree.
- `test_stranger`, run with the brief's command: `Ran 34 tests in 5.133s` / `OK`.
- `test_suite_integrity`: `Ran 6 tests in 39.603s` / `OK`.
- `archmap.py --check`: rc 0, `byte-equal to regeneration`.

**The revert.**
- The checker's file digest moved in `3ce4f232a` (`dc209f8b`→`43427ba9`) and again in `30436a3b5` (→`66defa4a`).
- The guard moved in `30436a3b5`; `tools/stranger.py` moved in `5394d7f0e`.
- At `30436a3b5`, the state after reverting `679c23255` and `5394d7f0e`, the caller refuses: `source differs from reviewed contract: packages/spine/tests/test_capability_ledger.py`.
- At `73280ee01`, the state after the full four-commit revert: `OK; files bound: 14`.
- So the message of `679c23255` (lines 21–22) names an incomplete revert, and the entry's joint revert is the correct one.

**The entry, sentence by sentence** (`+47/−0`, appended after line 744; all 47 lines read):
- Heading and numbering: true. The last numbered heading is 31 (line 678); the DL1 and LED entries after it are unnumbered.
- What changed: true. I re-derived the numstat (7 files, +313/−7) and +85/−0 myself; every a:/b:/c: citation matches its line.
- **False as worded** (tail line 11): "The comments now say the id pin moved 212 → 320 …, `d32f7bb4…` → `0aebd073…`". The comments say only 212→320; `d32f7bb4` appears nowhere in the checker. Corrected: "The comments now say the pin covered 212 until the LED-1 integration advanced it to 320; door 4867 found that true, the 212 hashing to `d32f7bb4…` and the 320 to `0aebd073…` (a:64–67)."
- Why: true. The checker imports the guard (:1271, :1351), and the quotes match b:71, a:86 and b:33.
- The refusal: true. I reproduced it.
- The controls: true. The reds are verbatim from a:41–50. :814 is the loader's pin line, and the insertion after :1353 comes before the guard is called.
- Checks before and after: true against b:15–51, b:86, b:92 and a:30. The definition is quoted with its bold dropped.
- Doors: true. The rounds are one each, on `5394d7f0e` plus the postimage. The SAFEs are at a:146, b:137 and c:110, and the None lines are verbatim.
- Ruling 123's five conditions: true. The digest is pledged, not yet given.
- Ceilings: true and faithful to the doors.
- Revert: true (above).
- Fictional data: `pii.non_fictional_pii` over the 47 lines returned `[]`, and a grep for account paths, emails and walled names found 0.

## BLOCKING
**None.**

## Advisory
- **A1. One loose sentence in the entry.** Tail line 11 is false as worded; the corrected text is above. The fact itself stands on a:64–67, so this is wording, not a weakening.
- **A2. The revert names branch shas.** A squash or re-cut landing would change them, so re-derive the shas at landing. Separately, the maker's report reverts `a484ed2c8` too, which would delete a register entry. The entry rightly does not revert itself, which keeps the register append-only.
- **A3. The entry carries a timing (`4.748s`)** although door a:112 says "Carry no timings". It is labelled as the maker's measurement, and my run took 5.133s.
- **A4. Ruling 123's digest is owed** after landing.

## Could not verify
- That the harness allowed the maker's `Edit`, and that "No reversal has been run".
- Door b's own "7 of 7" count. The entry quotes it faithfully; I did not re-drive it.
- Python 3.12, CI and the full oracle.

SAFE
