*Saved verbatim by the orchestrating hand from worker 4967's round-2 SubagentHandback message (M-FD1 entry correction on doors 4987/4988; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 16:21 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4967, round 2. I corrected entry 32 in one new commit, local only, on `claude/fd1-web-4912` in `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure7`. Nothing was pushed or fetched.

**Commit:** `3c75e9caf3ceacf73da3993ec0302ed1e4569f88` on `92198a659`, "Correct entry 32 on the reading of doors 4987 and 4988 (FD-1)". The two trailers parse.
- Numstat: `14 11 exchange/CHECKER_CHANGES.md`. Every hunk is at line 729 or later, all inside entry 32, which starts at :727.
- Against `683fe6269` the register is `61 0`, so no landed line moved.
- The file is now 786 lines, sha256 `2a206ad4588a69dc`.

**Each correction, by line in the register.** I checked every line number the doors gave before writing it; all held.
- **4987 (1)** :732. "it runs first in the root test (:461), and after the hook checks in the router test (:544; the four hook subTests are :508–518); in both it runs before the `<SafetyFrame` checks".
- **4987 (2)** :774. The upgrade sentence is cited at `:260–261` (checker :260 and :261).
- **4987 (3)** :757. Door a's fallback text is cited at `:36–37 and :46`. The line notes that q2 :38 cites :45.
- **4987 (4)** :757. main.tsx is "reviewed by the Codex product door (:11) and read by door a (:50, SAFE :181) and door b (:146), as tabulated at d :79; digest at d :45". The line adds that door d is the ruling-123 door, not the ordinary signature.
- **4987 (5)** :774. The bullet now reads "Hiding by layout or cascade reaches no gate outside both pins", quoting the module's own "Outside both pins" paragraph (:124–130). It adds that a closed `<details>` or `<canvas>` passes FD-PM and FD-PE and has been red at the checker since cure 6 (l :75–76).
- **4987 (6)** :776. "13 census and wiring cases …; F3, off-screen, held by nothing, a named ceiling (o :36–39; j :111)".
- **4987 (7)** :782. "the doors that ran 3.12 used local 3.12.14".
- **4987 (8)** :729 and :784. J2's tip is now `f3700df05`; over `3762bdd41` it changes only `CHECKER_CHANGES.md`, `6 6`. I re-ran the measurements there:
  - `git diff --quiet a2eed0dfb f3700df05 -- web/index.html web/src/main.tsx` gives `pinned-pair diff rc=0`.
  - `git diff --numstat a2eed0dfb f3700df05 -- web/` gives `10 2 web/src/ReportPage.tsx` and `27 0 web/src/a11y.test.tsx`.
  - The ReportPage grep for the mode tokens and `StandingSafetyPresence` gives rc=1.
  - J2's entry heading is still `## 32`.
- **4987 A2** :737 and :738.
  - :737: the `23 18` also carries `11306b25d`'s five lines (`await r.load()`), "so **no assertion changed.**" (b :55–64).
  - :738: `web/vitest.config.ts` `3 0` (envDir, cacheDir, postcss), "nothing is excluded" (b :40–41).
- **4988 A1** :773. P3, C2 and C2b pass the teeth with the page re-pinned and are left to `lineContract`'s hiding walk (rb :48). When last measured, that walk refused P3 (f :44) and C2 and C2b (h :111–114).
- **4988 A2** :777. A named ceiling, not cured here: the inherited `false && <SafetyFrame>` form, quoted from rb :49.
- **4988 A3** :755. "**31 assertions** — 12 in the four test methods, 17 in the helper … and 2 bare asserts in `_root_component` — against main's **14** = 12 + the same 2".
- **Added by me:**
  - :771 records the two records doors over `92198a659`: 4987 SAFE (ra :64) and 4988 SAFE (rb :60). It also says no door has read this version.
  - :734 cites the teeth from `:317`, the first search; :316 is the read.

**The enumeration** counts each `self.assert*`/`self.fail*` call and each bare `assert`, assigned to the function that encloses it. The inputs are `git show <rev>:packages/spine/tests/test_member_surface_floor.py`, saved as `main.py` (sha256 `6b5fbd62…`) and `tip.py` (`4bc06a6c…`). The checker is byte-identical at `3c75e9caf`.

Command: `python3 -I <scratchpad>/4967/split.py a2eed0dfb <scratchpad>/4967/main.py 683fe6269 <scratchpad>/4967/tip.py`, rc=0. Output:
```
a2eed0dfb total 14 | in test* methods 12 | by function {'_root_component': 2, 'test_EVERY_route_PARENTS_to_the_root_so_it_inherits_the_line': 3, 'test_the_ROOT_ROUTE_itself_renders_the_standing_line': 2, 'test_the_router_covers_the_UNMATCHED_and_CRASHED_paths': 4, 'test_the_safety_line_component_exists_and_carries_911': 3}
683fe6269 total 31 | in test* methods 12 | by function {'_assert_the_always_line': 17, '_root_component': 2, 'test_EVERY_route_PARENTS_to_the_root_so_it_inherits_the_line': 3, 'test_the_ROOT_ROUTE_itself_renders_the_standing_line': 2, 'test_the_router_covers_the_UNMATCHED_and_CRASHED_paths': 4, 'test_the_safety_line_component_exists_and_carries_911': 3}
```

**Runs at `3c75e9caf`** (Python 3.14.3, one module per call)
- `test_member_surface_floor`: rc=0, `Ran 4 tests in 0.025s` / `OK`.
- `test_suite_integrity`: rc=0, `Ran 6 tests in 42.164s` / `OK`.
- No web run, as you said.

**Person-data scan:** main's `pii.non_fictional_pii` plus checks for account paths, URLs, IPv4 addresses and emails, over the 14 added lines. The phone and email positive controls fired first. Result: `added lines 14 hits 0`.

**End state:**
- The worktree has 0 porcelain lines; the only ignored files are `web/.cache/`, `web/dist/` and `web/tsconfig.tsbuildinfo`.
- No container for 4967 exists.
- No walled path was opened.
- A file I did not write appeared in the launching worktree: `exchange/FLOOR-ENUMERATIONS.md`, 19,507 bytes, mtime 16:18:38 IST. I did not open it.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/fd1-web-cure7 revert --no-edit 3c75e9caf3ceacf73da3993ec0302ed1e4569f88`

3c75e9caf3ceacf73da3993ec0302ed1e4569f88
