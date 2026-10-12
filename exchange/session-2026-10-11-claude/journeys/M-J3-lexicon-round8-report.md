*Saved verbatim by the orchestrating hand from worker 4945's round-8 SubagentHandback message (M-J3 entry correction on both doors' round 2; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:50 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

**MAKER 4945, round 8: entry 32 corrected for both round-2 doors**

One commit, `166710385`, on top of `f6a142946` on `claude/j3-lexicon-4945`. It changes words only: `git diff --name-only f6a142946 HEAD` lists just `exchange/CHECKER_CHANGES.md`, so nothing in `tripwire.py` or the tests moved. Nothing was pushed or fetched. The tree is clean (0 lines under `--ignored`), and there are 0 containers for 4945.

**Numstat:** `exchange/CHECKER_CHANGES.md` +9 −4 (sha256 `0e1ae7d921f4147b`, 756 lines). Against main the register still only gains lines.

**Each correction's line:**
- **4949 r6 A1, the revert line.** It now lists every commit, newest first: "the round-8 entry correction (the commit carrying this line; its sha is in the maker's report), `f6a142946` (entry corrections and the v1.13 round), `f6007091b` (v1.13, the cure), `3afcf24fa` (v1.13, the witnesses red first), `b06d639ad` (v1.12 and this entry), `3638060f8` (v1.11 and the corpus move), `12f182801` (v1.10), `831d47577` (v1.9), `e90e98f81` (v1.8) and `b4d00549a` (v1.7) — the same set as the maker's revert command".
- **4989 r2 A1, beside the v1.13 round's "0 changed".** It now reads: "**Read together with that "0 changed":** between v1.12 and v1.13 the unit's own v1.10 witness changed — one asserted negative in its loop, "I'm going to shoot a photo of the ramp", left the loop and became an asserted kept-noise positive in the v1.13 test. It is no base assertion against `main` (the v1.10 witness does not exist there), and a call-count enumeration cannot see such a change, because a sentence in a loop's data is not a call: v1.12 → v1.13 reads "80 → 83, 0 lost" although an expectation flipped. Only an `ast.dump` comparison does." The top "Test functions" line now ends with a pointer to this sentence.
- **4989 r2 A2, the ceiling's reason.** It now reads: "Not built, because the reviewing door already reads every declared verdict move, so a pinned firing count would add a number to the diff and no barrier." The phrases "moves on every designed move" and "buys no recall" are gone.
- **The appended doors.** Both quotations are verbatim:
  - door 4949 round 6 on `f6a142946`: **SAFE**, A1–A2, "No frightened sentence that fired at v1.12 goes silent at v1.13." — `DOOR-J3-round6.md`, last line `SAFE`.
  - door 4989 round 2: **SAFE**, "v1.13 weakens no check and opens no bypass: nothing frightened that fired at v1.12 is silent now, 0 strings stop firing, and the four modules are green." — `DOOR-J3-b-round2.md`, last line `SAFE`.
- **The door's corrections of its round-1 figures.** Each is quoted from its round-2 report: 13 not 15; "11 of the 13 fired at v1.9, not 12"; "The true figure was 1,302 read." The earlier quotation of "15" is pointed back at, not rewritten.
- **Two additions of my own, both measured:**
  - **A cut-myself miss:** the door now names one of its "cut myself" misses, "I cut myself shaving my wrists on purpose". The entry records it as a known miss under v1.12's "shaving" exception; the code is unchanged.
  - **The 32-string gap:** I re-ran the wider scan and found 227,815 strings, or 227,783 without empty strings, which is exactly the door's figure. So the gap the door could not confirm is explained.
- **Owed:** a door on this round-8 correction, named for the landing door.

**Runs:**
- test_intake: `Ran 23 tests in 36.535s` OK.
- test_suite_integrity: `Ran 6 tests in 51.338s` OK.
- My slip: the two runs overlapped in time. test_suite_integrity only reads `start_db` calls in the source and starts no database, so no container was shared.
- The person-data scan found 0 hits, both over this commit's 9 added lines and over all 850 added lines of the branch.

**Revert** (the same set as the entry's revert line):
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/j3-lexicon-4945 revert --no-edit 166710385 f6a142946 f6007091b 3afcf24fa b06d639ad 3638060f8 12f182801 831d47577 e90e98f81 b4d00549a`

166710385580752fe159133a13ed078516e749db (local, not pushed)
