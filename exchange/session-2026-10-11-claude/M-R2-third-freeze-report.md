*Saved verbatim by the orchestrating hand from worker 4983's SubagentHandback message (M-R2-freeze, R-2's third freeze prepared for the hand; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 15:58 IST, 2026-10-11. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 4983: R-2 third freeze, prepared. Nothing landed, pushed or fetched; no branch made. Built on local main a2eed0dfb. The worktree's `git status` is the same as at the start.

**Freeze clock:** 2026-10-11 15:14:20 IST, read from `date` (`r2-3/FREEZE-TIME.txt`). The six files were copied with one `cp` loop at that clock.

**Scan:** `sh r2/scan-r2-3.sh r2-3/payload <worktree>` (sha 21ad0d29… checked), output verbatim:
```
hits 53; unlisted 0
exit 0
```

**Redactions:** door 4960's own `redact.py` made the five replacements: STATE:49, BATCH:52/70/92, REFUSALS:60. The redacted STATE and REFUSALS are byte-identical (`cmp`) to door 4960's redacted copies. Each of the three copies ends with a dated note (15:15 IST) giving the original's sha256 and how many replacements were made.

**Lines changed since 4960:** 47 lines differ, none deleted:
- 36 the session wrote after 15:03: 2 in BATCH (:197 blank, :198 a correction); 34 in the register (8 rows completed in place at :206–208, :211–212, :218, :220, :223, and 26 rows added at :226–251);
- 5 redacted lines;
- 6 note lines.

Door 4960's reading does not cover the 36. I read them and found none of the 21 withheld spans. But register :237 and :241 repeat phrases from rulings 253 and 254's option texts, which the rulings file landing in the same commit also carries. A door should read them.

**check_landing:** `python3 evals/check_landing.py --message r2-3/land-msg-r2-3.txt` printed the Landing-Basis value (`founder 2026-10-11 · rulings 235–256 given in session … the disclosure review is door 4960's`) and exited 0. `git interpret-trailers --parse` finds all 3 trailers.

**Products** (all in `<scratchpad>/r2-3/`; sha256 first 16 hex):
- `payload/` holds the six frozen copies; their shas are in `PAYLOAD-SHAS.txt` (6 lines, 67ab044948c8ea0d)
- `land-msg-r2-3.txt`: 50 lines, 25c8fe6cba44f741
- `banner-r2-3.txt`: 1 line, afb73d41af6f8b45
- `log-entry-landing-r2-3.txt`: 8 lines, b789a477229c946e
- `free-tree-window-r2-3-clone.sh`: 68 lines, 321ff27b3c01b522
- `CHANGED-SINCE-4960.txt`: 59 lines, 2a9298c8acee1714
- `SENTENCE-RECORD-TABLE.tsv`: 128 lines, 6288a79fa0bb1672
- also `scan-output.txt`, `check-landing-output.txt`, `window-diff-vs-r2.txt`

**Window test:** I ran a copy of the window against a sparse local clone holding only `fix_plan.md` and the log. The copy had the origin, ls-remote and gh lines stubbed out, so no network was used.
- Result: exit 0; both scans `53/0`; 8 residue lines; fix_plan +26/−0 with the widest line 78 characters; log +20/−0.
- The real script refused that clone with `REFUSE: origin is not the GitHub remote`, as designed.
- The window checks its own diff against the doored second-freeze script (pinned at 85611860…). It expects exactly the 12 hunks it embeds.
- Run it with bash, never with zsh: its loop variable `path` would clobber PATH in zsh.

**Not done as briefed, and why:**
1. **Door 4960's report is not copied by the window.** It quotes the spans ruling 241 withholds: its span list at :126–133, and :38, :47–48, :88–91. It needs a labelled redacted copy and its own scan before it can land.
2. **No REPORT.md.** The harness forbids sub-agent report .md files, so the sentence-to-record table is the TSV above (127 fragments, all mapped) and the rest of the report is this message.
3. **The window still appends the resume entry.** STATE:421 says R-2's window appends it.
4. **R-1 and ACT-0 are not called "cleared".** They are written as staying held until each takes ruling 237's road, which neither had at the freeze: the register has no fresh-door row for either. The rulings' option texts are not quoted; only the section-8 clause appears, in the trailer, taken from BATCH:163.

**Could not establish:**
- The message's clause "a door that has not reviewed this landing reads these texts" is a process claim. The hand must make it true.
- Which bytes of the second-freeze window door 4923 read. The pinned 10:23 bytes include round 3's capture-name rename, which was made after that round.
- The remote's main and whether a PR is open. I did not query them; the window checks both when it runs.
- Door 4960's advisories A2–A4 are not cured in the frozen bytes. The message carries them as not applied.
- On "door 4920's five scans": its report holds its reading plus five scans, two of them over the ACT-0 copies. The texts say exactly that. The labels collide ("Third scan" vs "Scan 3").

**My slips:**
- One read-only `cd` inside a command chain, in scratch (the §8 E-3 class).
- One badly formed note append, trimmed and redone, then checked with `cmp`.
- One zsh `path` loop that broke PATH; re-run cleanly.
- Two sparse shared test clones made and removed under `<scratchpad>/4983/`. No walled path was checked out or read.

**Revert:** `rm -rf <scratchpad>/r2-3 <scratchpad>/4983` (scratch only; no repository was touched).

PREPARED
