*Saved verbatim by the orchestrating hand from worker 4958's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:04 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

MAKER 4958: LED-2 records round. Built on `5394d7f0e`. Worktree `/Users/deepankerseth/Work/.libration-platform-worktrees/led2-guard-witness-4861`: 0 lines of `status --porcelain` before I started and 0 lines of `--porcelain --ignored` at the end. Local only: no push, no fetch, no `session.py`, no `land.sh`.

**The guard allowed step 1.** I made the edit with one ordinary Edit call. The harness answered, verbatim:
`The file /Users/deepankerseth/Work/.libration-platform-worktrees/led2-guard-witness-4861/tools/stranger_sources.json has been updated successfully. (file state is current in your context — no need to Read it back)`

**Commits**
1. `679c23255a51f8d3f9ba5b0066a7924d98485975`: re-binds the register. `3 2 tools/stranger_sources.json`. The file is 28 lines, sha256 `6802d3fdd25b3b10`, and `cmp` against `REGISTER-POSTIMAGE.json` gave rc 0.
2. `a484ed2c842097d48e12674c3b810a695972499e`: the register entry. `47 0 exchange/CHECKER_CHANGES.md`. The file is 791 lines, sha256 `febec6d87c53c825`.

**The 15 digests compared.** I recomputed every one from the worktree files with `shasum -a 256`. All 15 equal the `5394d7f0e` blobs and the postimage (Y/Y on every row). The three that move agree with door c's figures (c:19–21): the checker `66defa4a48d8d23f`, `tools/ledger_disposition.py` `b990539eb0d25c26` (added) and `tools/stranger.py` `400c897000ede200`. The other 12 are unchanged. This matches door c line 30, `postimage digests != TIP files: []`. One digest per file, 14 → 15.

**Module lines**
- Before the edit (red first), the frozen caller: rc=1, `packages.spine.tests.stranger_capture.Refused: source contract coverage changed`, with the traceback in the LED-2 worktree's `tools/stranger.py`, line 150.
- After the edit, the caller: rc=0, `check_source OK; files bound: 15`.
- `test_stranger`: `Ran 34 tests in 4.748s` / `OK` (rc 0).
- `test_suite_integrity`: `Ran 6 tests in 38.545s` / `OK` (rc 0).
- `archmap.py --check`: rc 0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Containers for 4958: 0.

**Entry heading**
`## 32 · 2026-10-11 — the LED-1 guard's own witness joins the ledger checker's self-check, and the named replay's source contract binds the guard: 14 → 15 files (LED-2; rulings 64, 89, 123 and 235)`
The line under it says the number 32 is provisional. Every count cites a door report and line. Lines that rest on my own measurement are marked "maker 4958's measurement": the commit, the `cmp`, the allowed Edit, my red and green runs, and the checker's blob at each commit.

**Disclosures and departures**
- **My own error, corrected without rewriting history.** The message of `679c23255` names `git revert <this commit> 5394d7f0e` as the revert, and that is incomplete. Reverting only those two leaves the register pinning the checker at `dc209f8b` while the checker stays at `66defa4a`: that checker blob moved in `3ce4f232a` and again in `30436a3b5`. I measured each commit's blob, and door c:19 agrees. Entry 32 names the right revert and says that message is incomplete. I did not amend.
- **How I ran the caller.** I ran its command string with `PYTHONPATH=<worktree> python3 -P -B`, not from the worktree as cwd, to keep a `cd` out of the command chain. `ROOT` comes from `__file__`, and the traceback shows the code loaded from the worktree.
- **Two slips, both read-only, neither changed anything.**
  - One command began `cd /dev/null 2>/dev/null;`. That is the E-3 class; the `cd` failed.
  - A zsh `"$c:tools"` modifier ate a path. I re-ran it with braces.
- **Extra check.** I ran `pii.non_fictional_pii` over the entry text: `[]`, with 0 phone and 0 email hits. This was a function call, not a test module.
- **Not established.** I did not record the interpreter version. The door reports and ruling 235 are not carried by this branch; the entry cites them by path.
- **Owed.** No door has read `679c23255` or entry 32. Under ruling 235 the ordinary door and the ruling-64(b) door read both against the bytes.
- **Scratch.** Everything outside the worktree is in `<scratchpad>/4958/`.

**Revert**
- My two commits: `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/led2-guard-witness-4861 revert --no-edit a484ed2c8 679c23255`. This returns the branch to `5394d7f0e`, which is red by construction, as the doors recorded.
- The whole unit, newest first: `679c23255 5394d7f0e 30436a3b5 3ce4f232a`, as entry 32 states.

Branch `claude/led2-guard-witness-4861` at `a484ed2c842097d48e12674c3b810a695972499e` (local, not pushed)
