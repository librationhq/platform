*Saved verbatim by the orchestrating hand from maker 5003's round-11 SubagentHandback message (R-1's fifth cut, cure5c: the content pin re-set to the re-frozen rulings file; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 18:14 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5003, round 11 (cure5c): only the window and the sentence table moved; the three texts are unchanged. At `659efeedd` the window refuses on the inverted guard, as it should. On a fresh probe whose stand-in commit carries the re-frozen rulings file, every refusal passes, and all five controls refuse, including both planted old pins. Files are in S/r1-5/ beside cure5b. No push, `gh` write or fetch; no commit in the package clone; nothing in H; nothing under `/tmp` (`TMPDIR=<S>/r1-5`, no temp directory left).

**The rulings file, measured at 18:11:32 IST (`date`).** H's `exchange/RULINGS_2026-10-13.md` is 61 lines, 22582 bytes, sha256 `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`, matching yours. I re-checked it at 18:13:31 and it had not moved. Every line the texts cite still holds:
- ruling 259 at line 7, 272 at 39, 275 at 49;
- the batches at lines 5, 15, 25, 35 and 47;
- the dated notes at lines 57, 59 and 61.

## Changed lines, old → new

**`free-tree-window-r1-5.cure5c.sh` (from cure5b).** `diff` shows lines 5 and 49 only.
- **Line 5 (usage):** "bash free-tree-window-r1-5.cure5.sh [clone]" → "bash free-tree-window-r1-5.cure5c.sh [clone]". The window's sha moves anyway, so the stale name from round 10 is fixed here.
- **Line 49:** the content pin changes in both occurrences:
  - old `b3483eb55ae9513cf8077e3872cb59d85dd1a16c905d76d624583ed61642af36`
  - new `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b`
- **Unchanged:** 91 lines, `bash -n` OK, `python3 -I -` kept, and the self-check against the third cut's window passes on the same hunks: `2,3c2,6 6c9 8,14c11,21 16,22c23,26 24,32c28,38 34,48c40,64 50,51c66,67 54c70,82 56,73c84 75,80c86,91`.

**`SENTENCE-RECORD-TABLE-r1-5.cure5c.tsv` (from cure5b).** `diff` shows lines 1, 13, 33, 49, 56, 68 and 69.
- **Key line, door 5026's A6.** The cure5b note had carried "17:4x IST", an estimate. It now says so: "written at about 17:46 IST, an estimate, not a clock; corrected by CURE5c below".
- A CURE5c note is added, written at **18:13:21 IST on 2026-10-13, by `date`**. It records: 61 lines, sha `47597089…` in full; line 21's sentence withheld by reference; the notes at 57, 59 and 61; every cited line holding; and the window's two changes.
- The six cells that cited the content pin now cite `47597089…`. Still 75 rows.

`CUT-DIFF-cure5c-vs-cure5b.txt` holds both diffs.

## Digests (lines · bytes · sha256/16)
- **Window:** 91 lines, 12881 bytes, **a5612d0890353e67**. Full sha `a5612d0890353e67af7be9bb7ee0b06b75faa59b620b8046625bfb71cbcd21e0`.
- **Table:** 77 lines, 31654 bytes, 875a8ef44645bf33.
- **CUT-DIFF:** 80 lines, 35786 bytes, 3f3edf2abafb5b48.
- **Texts, unchanged:**
  - message `land-msg-r1-5.cure5.txt` `c3f12a49683299a4`
  - entry `log-entry-landing-r1-5.cure5.txt` `7ce9432d80289909`
  - banner `banner-r1-5.cure5.txt` `44c4ffd62153b380`

## Dry run 1: the package clone at `659efeedd` (18:12:28 IST)
Inputs: `EXPECT_BASE=659efeedd RULINGS_SHA=659efeedd`, with the message filled by both.
```
hits 66; unlisted 0
REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (added at 659efeedd at the pinned bytes, unchanged at HEAD)
exit 1
```

## The probe
- **Path:** `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/r1-5/clone-cure5c-probe`. It is a local clone of `<S>/r1-5/clone` at `659efeedd`.
- **Stand-in commit:** `6efcff0d535dcb4135626509c4b66153fa9fe36a` (`6efcff0d5`), parent `659efeedd`. It carries H's file at `47597089…` and was never pushed.
- **The eleven:** re-staged as 11 `A`, all 11 at their pinned shas in the index.
- **Window copy:** `dryrun-cure5c/probe-window-r1-5.cure5c.sh` differs from the real window only at lines 20–21: the origin check is stubbed, and `ls-remote` is replaced by a HEAD check. `gh pr list` runs for real, and the self-check hunks are the same.
- **`clone-cure5b-probe` is deleted.**

## Dry run 2: the probe (18:12:31 IST)
Inputs: `EXPECT_BASE=6efcff0d5 RULINGS_SHA=6efcff0d5`, with the message filled by both.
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
| control | what was changed | refusal |
|---|---|---|
| P1 | `__BASE_SHA__` filled, `__RULINGS_SHA__` left | `REFUSE: placeholder left` |
| P2 | both shas filled, one word moved | `REFUSE: the message differs from the pinned bytes beyond its two filled shas` |
| P3 | `EXPECT_BASE=659efeedd`, the parent | `REFUSE: HEAD 6efcff0d5 != 659efeedd` |
| P4 | cure5's old pin `d6962e99…f8ba` planted in line 49, piped | `hits 66; unlisted 0`, then `REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (added at 6efcff0d5 at the pinned bytes, unchanged at HEAD)` |
| P5 | cure5b's old pin `b3483eb5…af36` planted in line 49, piped | `hits 66; unlisted 0`, then the same refusal as P4 |

**Afterwards:** the probe is still 11 `A` at `6efcff0d5`. The package clone is untouched: 11 `A`, 0 ignored, HEAD `659efeedd`.

## Not done, and why
- **No check_landing, trailer or person-data re-run.** The texts are unchanged; cure5's results stand.
- **The probe stays for door 5026,** and you delete it afterwards.

**Revert:** `rm` `free-tree-window-r1-5.cure5c.sh`, `SENTENCE-RECORD-TABLE-r1-5.cure5c.tsv`, `CUT-DIFF-cure5c-vs-cure5b.txt`, `dryrun-cure5c/` and `clone-cure5c-probe/` under `<scratchpad>/r1-5`.

Files are in /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/r1-5/:
- free-tree-window-r1-5.cure5c.sh
- SENTENCE-RECORD-TABLE-r1-5.cure5c.tsv
- CUT-DIFF-cure5c-vs-cure5b.txt
- dryrun-cure5c/
- clone-cure5c-probe/
