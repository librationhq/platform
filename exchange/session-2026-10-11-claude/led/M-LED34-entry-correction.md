*Saved verbatim by the orchestrating hand from worker 4966's round-2 SubagentHandback message (M-LED34 entry correction on doors 4981/4982; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:18 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4966, round 2. Entry 32 is corrected on `claude/led3-shadow-refusal-4873` in one new commit, local only. Nothing was pushed or fetched.

**Commit.** `4de8301b8aeb5c476886080679fa1041562df2b7`, "Correct entry 32 on the reading of doors 4981 and 4982 (LED-3/4)", with the session trailer. Numstat: `19 0 exchange/CHECKER_CHANGES.md`. The diff removes no line (0 `-` lines).

**How the corrections are written.** One dated note is appended after entry 32, at lines 792–810. Each bullet points back to the entry line it corrects, by its line number at `f8ff567d8`. Entry 32's own sentences are left as written.

**Each correction, by line**
- **:794, 4981 A1.** The door's corrected line, verbatim: "Assertions (`assert*`/`fail*` calls plus `assert` statements anywhere in the module, door 4885's definition; one each in the helpers `populated_capture` and `rewrite_synthetic_stream`): 99, 103, 106 and 114 over 34/35/35/38 test methods; in test methods alone, 97/101/104/112."
  - Added after it: the other defs that hold assertions (four `body` defs and one `wrong_story_body`, six assertions in all) are nested inside test methods, so they are counted with them.
- **:795–798, 4981 A2.** The three B1 headings, each re-found with `grep -nF` at `DOOR-LED3-a-ordinary.md:115`, `DOOR-LED3-b-bypass.md:89` and `DOOR-LED3-c-ruling123.md:75`. They are quoted exactly as the brief gave them.
- **:799, 4981 A3.** "door 4909 only simulated CI's subTest set, on macOS, and ran no CI (`DOOR-LED4-a-ordinary.md:59`, `:135`)". I checked both line numbers: :59 reads "For CI this rests on the simulation alone." and :135 reads "CI's subTest set was only simulated, on macOS."
- **:800, 4981 A4.** Door 4884's A3 moves to the open routes: its route rests on `stranger.__file__`, which a shadow module controls; the door reasoned it and did not drive it.
- **:801–803, 4981 A4.** Two records, each sorted by what the bytes show:
  - `HANDOFF.md:138` is superseded: doors have read the HANDOFF (`DOOR-LED3-a-ordinary.md:93`, `DOOR-LED4-c-ruling123.md:47`).
  - Door 4911's A1 still stands for the HANDOFF: it names `5ad0f492` nowhere (`grep -c` gives 0), and it still calls `288e0021` current at `:31–33` and `:203`. Entry 32's line 754 already records the fact.
- **:804, 4981 A6.** `RULINGS_2026-10-11.md:5` and `FOUNDER-BATCH-2026-10-11.md:146` are untracked in the hand's checkout (`??`) and absent at the tip (`git ls-tree` lists 0).
- **:805–808, 4981 A5 and 4982 A2.** The revert, quoted as each door states it. #10, this correction, is named as standing in #9's position. The paragraph concludes: "no revert driven on this branch alone lands green". The E-7 collision is named as the hand's landing-order matter; nothing in the branch was changed for it.
- **:809, 4982 A1.** `9a16394b5`'s message wrongly credits LED-3 and LED-4 with LED-2's step `e5bb2bbf→400c8970` (`DOOR-LED2-c-ruling123.md:21`). The message itself is not rewritten.

**Enumeration.** Command:
`python3 -I -B <scratchpad>/4966/asserts2.py /Users/deepankerseth/Work/.libration-platform-worktrees/led3-shadow-4873 5394d7f0e b51c980b4 a0b48b8a8 9279bf362`

Output:
```
5394d7f0e module 99 | test methods 34 | in test methods 97 | other defs {'populated_capture': 1, 'rewrite_synthetic_stream': 1, 'body': 2, 'wrong_story_body': 1}
b51c980b4 module 103 | test methods 35 | in test methods 101 | other defs {'populated_capture': 1, 'rewrite_synthetic_stream': 1, 'body': 2, 'wrong_story_body': 1}
a0b48b8a8 module 106 | test methods 35 | in test methods 104 | other defs {'populated_capture': 1, 'rewrite_synthetic_stream': 1, 'body': 2, 'wrong_story_body': 1}
9279bf362 module 114 | test methods 38 | in test methods 112 | other defs {'populated_capture': 1, 'rewrite_synthetic_stream': 1, 'body': 2, 'wrong_story_body': 1}
```
That dict is keyed by name, so it collapses the four `body` defs into one entry. A per-def listing at `9279bf362` gives: `populated_capture` (:203) 1 and `rewrite_synthetic_stream` (:635) 1, both class-level; `body` at :63/:337/:566/:745 with 1/1/1/2; `wrong_story_body` (:732) 1. Each `body` and `wrong_story_body` sits inside a test method.

**Runs** (the brief's command, one module per call):
- `test_capability_ledger`: `Ran 4 tests in 5.200s` / `OK`, exit 0.
- `test_stranger`: `Ran 38 tests in 5.977s` / `OK`, exit 0.

**Person-data scan.** Main's `pii.non_fictional_pii` over the 17 non-blank added lines and over the note file both gave `[]`. No line carries either founder mark.

**State at the end.** The tree is clean (`status --porcelain --ignored` 0 lines), there are 0 `__pycache__` directories, and `docker ps -a --filter name=4966` lists 0 containers (exit 0). There is no remote ref (rc 1).

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/led3-shadow-4873 revert 4de8301b8`

4de8301b8aeb5c476886080679fa1041562df2b7
