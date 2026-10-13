*Saved verbatim by the orchestrating hand from maker 5003's round-10 SubagentHandback message (R-1's fifth cut, cure5b: the window's content pin re-set to the frozen rulings file; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:48 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5003, round 10 (cure5b): only the window's content pin and the sentence table moved; the texts are unchanged. At `659efeedd` the window refuses on the inverted guard, as it should. On a fresh probe whose stand-in commit carries the frozen rulings file, every refusal passes, and all five controls refuse. Files are in S/r1-5/ beside cure5. No push, `gh` write or fetch; no commit in `<S>/r1-5/clone`; nothing in H; nothing under `/tmp` (`TMPDIR=<S>/r1-5`, and no temporary directory is left behind).

**The rulings file (17:45:04 IST, `date`).** H's `exchange/RULINGS_2026-10-13.md` is 59 lines, 20989 bytes, sha256 `b3483eb55ae9513cf8077e3872cb59d85dd1a16c905d76d624583ed61642af36`, matching your figures. Every line the texts cite still holds:
- ruling 259 at line 7, ruling 272 at line 39, ruling 275 at line 49 (batch 5 opens at line 47);
- the five batches at lines 5, 15, 25, 35 and 47;
- rulings 259–277;
- the two dated notes at lines 57 and 59.

## Changed lines, old → new
**`free-tree-window-r1-5.cure5b.sh` (from cure5).** `diff` shows line 49 only. Its content pin, which appears twice on that line (once for the file at `RULINGS_SHA`, once at HEAD), changes:
- old `d6962e99429e8485163159f8a84a88f8da3ea0228c70255009e3a2c0df55f8ba`
- new `b3483eb55ae9513cf8077e3872cb59d85dd1a16c905d76d624583ed61642af36`

Nothing else in the window moved. It is still 91 lines and `bash -n` passes. Line 60 keeps `python3 -I -`. The self-check against the third cut's window passes on the same hunks: `2,3c2,6 6c9 8,14c11,21 16,22c23,26 24,32c28,38 34,48c40,64 50,51c66,67 54c70,82 56,73c84 75,80c86,91`. Because nothing else moved, the usage line (line 5) still names `free-tree-window-r1-5.cure5.sh`.

**`SENTENCE-RECORD-TABLE-r1-5.cure5b.tsv` (from cure5).** `diff` shows lines 1, 13, 33, 49, 56, 68 and 69:
- In the key line, "RUL13 is now 57 lines, sha256 d6962e99…" becomes "was". A CURE5b note is appended: the file is frozen at 59 lines, `b3483eb5…`, and every cited line holds, as listed above.
- The six cells that cited the content pin `d6962e99…` now cite `b3483eb5…`.
- There are still 75 rows.

`CUT-DIFF-cure5b-vs-cure5.txt` holds both diffs.

## Digests (lines · bytes · sha256/16)
- **Window:** 91 lines, 12880 bytes, **347004edfa154979**. Full sha `347004edfa154979a22d1dced5d890f99dcde71c968da565d16236a55fb7bd4b`.
- **Table:** 77 lines, 31305 bytes, 7e75c4221d78f7ba.
- **CUT-DIFF:** 71 lines, 33434 bytes, 5ededc79582e3efe.
- **Texts, unchanged:**
  - message `land-msg-r1-5.cure5.txt` `c3f12a49683299a4`
  - entry `log-entry-landing-r1-5.cure5.txt` `7ce9432d80289909`
  - banner `banner-r1-5.cure5.txt` `44c4ffd62153b380`

## Dry run 1 — the package clone at `659efeedd`, expected to refuse (17:46:09 IST)
Inputs: `EXPECT_BASE=659efeedd RULINGS_SHA=659efeedd`, with the message filled by both.
```
hits 66; unlisted 0
REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (added at 659efeedd at the pinned bytes, unchanged at HEAD)
exit 1
```

## The probe
- **Path:** `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/r1-5/clone-cure5b-probe`.
- **How it was made:** a local `git clone` of `<S>/r1-5/clone`, at `659efeedd`. I copied in H's frozen file (`b3483eb5…`) and committed it as a scratch commit, never pushed.
- **Stand-in sha:** `07c61e24600a6d62bc8f47be1f47173199951855` (`07c61e246`), parent `659efeedd`.
- **The eleven files are re-staged:** 11 `A`, all 11 at their pinned shas in the index.
- **The window copy:** `dryrun-cure5b/probe-window-r1-5.cure5b.sh` differs from the cure5b window only at lines 20–21. The origin check is stubbed, and the `ls-remote` check is replaced by a check of HEAD. `gh pr list` ran for real. Its self-check hunks are the same as the real window's.
- **The old probe** `clone-cure5-probe` is deleted.

## Dry run 2 — the probe (17:46:13 IST)
Inputs: `EXPECT_BASE=07c61e246 RULINGS_SHA=07c61e246`, with the message filled by both.
```
hits 66; unlisted 0
DRY RUN — nothing written. Would insert 35 banner lines + 1 blank (+36 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PI
  first: > **⟢ 2026-10-11 · THE CODEX CLOSEOUT AND THE THREE SETTLED ANSWERS JOIN
  last:  > Q93, is planned to follow; it has not yet been gated.
  longest line 78 chars
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-11 — records landing: the Codex closeout and the three settled answers join mai
DRY RUN — every refusal passed; the window was not opened
exit 0
```

## Controls on the probe (all exit 1)
Afterwards the probe is still 11 `A` at `07c61e246`.

| control | what was changed | what it printed |
|---|---|---|
| P1 | `__BASE_SHA__` filled, `__RULINGS_SHA__` left | `REFUSE: placeholder left` |
| P2 | both shas filled, one word moved | `REFUSE: the message differs from the pinned bytes beyond its two filled shas` |
| P3 | `EXPECT_BASE=659efeedd`, the parent | `REFUSE: HEAD 07c61e246 != 659efeedd` |
| P4 | content pin's first hex digit changed b→c, piped | `hits 66; unlisted 0`, then `REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (added at 07c61e246 at the pinned bytes, unchanged at HEAD)` |
| P5 | the old pin `d6962e99…f8ba` planted, piped | `hits 66; unlisted 0`, then `REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (added at 07c61e246 at the pinned bytes, unchanged at HEAD)` |

**The package clone is untouched:** 11 `A`, 0 ignored, HEAD `659efeedd`.

## Not done, and why
- **No `check_landing`, trailer or person-data re-run on the message.** The texts did not change this round; cure5's results stand.
- **The usage line is unchanged** and still names cure5's filename, as above. Say if you want it renamed; that changes the window's sha.
- **The new probe stays for door 5026,** and you delete it afterwards.

**Revert:** `rm` `free-tree-window-r1-5.cure5b.sh`, `SENTENCE-RECORD-TABLE-r1-5.cure5b.tsv`, `CUT-DIFF-cure5b-vs-cure5.txt`, `dryrun-cure5b/` and `clone-cure5b-probe/` under `<scratchpad>/r1-5`.

Files are in /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/r1-5/:
- free-tree-window-r1-5.cure5b.sh
- SENTENCE-RECORD-TABLE-r1-5.cure5b.tsv
- CUT-DIFF-cure5b-vs-cure5.txt
- dryrun-cure5b/
- clone-cure5b-probe/
