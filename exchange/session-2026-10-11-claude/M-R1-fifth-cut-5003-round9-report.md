*Saved verbatim by the orchestrating hand from maker 5003's round-9 SubagentHandback message (R-1's fifth cut, cure5 under ruling 275: the rulings file lands first; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 17:41 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5003, round 9 (cure5): R-1's texts and window are re-cut for ruling 275's order, in which the rulings file lands first in RULINGS-1 and R-1 lands after it. At `659efeedd` the window refuses on the inverted guard, as it should. On a probe clone where a scratch commit stands in for RULINGS-1, the dry run passes, and all four probe controls refuse. Files are in S/r1-5/ beside cure4; every earlier file is untouched. No push, `gh` write or fetch; no commit in `<S>/r1-5/clone`; nothing in H; nothing under `/tmp` (`TMPDIR` was set to `<S>/r1-5`, and no temporary directory is left behind). H's HEAD moved to `b60a13a79` during the round; that was the hand, not me.

## Inputs read
- **Clock:** 17:35:18 IST, 2026-10-13 (`date`).
- **The rulings file:** 57 lines, 20291 bytes, sha256 `d6962e99429e8485163159f8a84a88f8da3ea0228c70255009e3a2c0df55f8ba`.
  - Batch 5 opens at line 47; ruling 275 is at line 49.
  - Rulings 259 to 277 sit in five batch sections, at lines 5, 15, 25, 35 and 47.
  - Its dated correction of 17:33 IST says the file stays local until RULINGS-1 lands it under ruling 275.

## Changed lines, old → new

### `land-msg-r1-5.cure5.txt` (from cure4)
`diff`: lines 22 and 24 change.

**Line 22**
- Old: "his rulings of 2026-10-13 (exchange/RULINGS_2026-10-13.md, 259 to 270, a file not on main) answer other items."
- New: "his rulings of 2026-10-13 (exchange/RULINGS_2026-10-13.md, 259 to 270 at this cut; the file, with rulings 259 to 277 in five batches, landed on main first, at __RULINGS_SHA__, under his ruling 275 at its line 49) answer other items."

**Line 24**
- Old: "His ruling 259 of 2026-10-13, class 1 (exchange/RULINGS_2026-10-13.md:7, a file not on main), reads:". New: "…class 1 (exchange/RULINGS_2026-10-13.md:7), reads:".
- Old: "and his ruling 272 (exchange/RULINGS_2026-10-13.md, batch 4, a file not on main) chose this road:". New: "and his ruling 272 (exchange/RULINGS_2026-10-13.md:39, batch 4) chose this road:".
- Exceptions clause. Old: "…the founder's re-ask of 12:20 IST and his ruling 272, are each read from the file it names." New: "…the founder's re-ask of 12:20 IST and his rulings 272 and 275, are each read from the file it names, and the rulings file's landing on main is read from main itself."
- "(line 1239, not on main)" is unchanged; it points at the state notes, which are still not on main.

The message now carries two placeholders, `__BASE_SHA__` and `__RULINGS_SHA__`, each exactly once.

### `banner-r1-5.cure5.txt` and `log-entry-landing-r1-5.cure5.txt` (from cure4)
Both texts get the same replacement:
- Old: "(`exchange/RULINGS_2026-10-13.md:39`, a file not on main; MB-1's prepared package carries that file, as its maker's round-3 report records at lines 52 and 55, `…M-MB1-LAND-5092-round3-report.md`, a file not on main, and as the hand's `cmp` of the staged file against its own confirms, in the state notes' section of 12:56 IST, line 1365, not on main)"
- New: "(`exchange/RULINGS_2026-10-13.md:39`; that file, with rulings 259 to 277 in five batches, landed on main first under his ruling 275 at its line 49)"

The entry also changes "Under class 1 of his ruling 259 (`exchange/RULINGS_2026-10-13.md:7`, a file not on main)" to "…(`exchange/RULINGS_2026-10-13.md:7`)".

The MB-1 anchor is dropped from both. Neither text now contains "a file not on main" or "MB-1".

The banner and the entry name no sha. The window inserts them unfilled, so `__RULINGS_SHA__` lives only in the message.

The banner wraps to 35 lines, longest 78; the entry is still 6 lines. The window pins bytes, not line counts.

### `free-tree-window-r1-5.cure5.sh` (from cure4)
`diff`: lines 5, 13–14, 24, 30–36, 49, 52, 67 and 72.
- **Line 5:** usage names the second input, `RULINGS_SHA`, and the cure5 files.
- **Line 13:** adds `: "${RULINGS_SHA:?…}"` and refuses unless `RULINGS_SHA` is 9 hex.
- **Line 14:** `LANDMSG` must have both placeholders filled.
- **Lines 30–31:** the comment describes both fills being mapped back before hashing.
- **Line 32:** the placeholder check now reads the cure5 banner and entry.
- **Line 33:** adds a check that "landed on main first, at $RULINGS_SHA, under his ruling 275" occurs exactly once in the message.
- **Lines 34–36, pins:**
  - banner `44c4ffd62153b380c941c57b025809fe7dff674443235f36b3d8234f53c968ca`
  - entry `7ce9432d80289909b809ba16e47fec207a5afd08e3420b2b342057345b6a6608`
  - message `c3f12a49683299a4a683a072eb311ec2fd74731876fc89872b378b64684c271f`, hashed after two `sed -e` expressions map both fills back
- **Line 49, the guard inverted.** It refuses unless all of these hold:
  - `git merge-base --is-ancestor "$RULINGS_SHA" HEAD`;
  - the file at `RULINGS_SHA` hashes `d6962e99…f8ba`;
  - the file is absent at `RULINGS_SHA^`. This is my addition: the texts say the file landed at that commit;
  - the file at `HEAD` hashes `d6962e99…f8ba`.
- **Lines 52, 67, 72:** the entry and banner paths change to cure5.
- **Kept:** 91 lines, line 60's `python3 -I`, and `bash -n` OK. The self-check against the third cut's window passes on the same hunks: `2,3c2,6 6c9 8,14c11,21 16,22c23,26 24,32c28,38 34,48c40,64 50,51c66,67 54c70,82 56,73c84 75,80c86,91`.

### `SENTENCE-RECORD-TABLE-r1-5.cure5.tsv`
Rows M16b, M30, M30h, B10b, L4 and L4b re-mapped; 75 rows. The file's "on main" is cited to window lines 33 and 49, rulings line 49, and the five batch sections.

## Digests (lines · bytes · sha256/16)
| file | lines | bytes | sha256/16 |
|---|---|---|---|
| message | 34 | 15831 | c3f12a49683299a4 |
| entry | 6 | 4188 | 7ce9432d80289909 |
| banner | 1 | 2550 | 44c4ffd62153b380 |
| window | 91 | 12880 | ab5ebdaee8478cdb |
| table | 77 | 30873 | ebb32bb1897449f3 |
| `CUT-DIFF-cure5-vs-cure4.txt` | 176 | 76497 | bfecf07a0524ae3f |

The window's full sha256 is `ab5ebdaee8478cdbd45d373fd30294f0fac847e8374175033e70f20daabd319c`.

## Dry run 1: package clone at `659efeedd`, expected to refuse (17:37:44 IST)
Inputs: `EXPECT_BASE=659efeedd RULINGS_SHA=659efeedd`, with both placeholders filled by `659efeedd`.
```
hits 66; unlisted 0
REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (added at 659efeedd at the pinned bytes, unchanged at HEAD)
exit 1
```

## Dry run 2: the probe (17:38:37 IST)
- **The probe clone:** `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/r1-5/clone-cure5-probe`, made with a local `git clone` of `<S>/r1-5/clone`, at `659efeedd`.
- **The stand-in commit:** H's rulings file (`d6962e99…`) was copied in and committed as a scratch commit, never pushed: `637b897cf`, parent `659efeedd`.
- **The eleven files:** re-staged; 11 `A`, all 11 at their pinned shas in the index.
- **The window copy:** `dryrun-cure5/probe-window-r1-5.cure5.sh` differs from the real window only at lines 20–21. The origin check is stubbed, because the probe's origin is a local path. The `ls-remote` check is replaced by a HEAD check. `gh pr list` ran for real, with no shim. The copy's hunks against the third cut's window are the same, so its self-check ran and passed.

Inputs: `EXPECT_BASE=637b897cf RULINGS_SHA=637b897cf`, with the message filled by both.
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

## Probe controls (all exit 1; afterwards the probe is still 11 `A` at `637b897cf`)
| control | what was changed | refusal |
|---|---|---|
| P1 | `__BASE_SHA__` filled, `__RULINGS_SHA__` left in place | `REFUSE: placeholder left` |
| P2 | both shas filled, one word moved | `REFUSE: the message differs from the pinned bytes beyond its two filled shas` |
| P3 | `EXPECT_BASE=659efeedd`, the parent | `REFUSE: HEAD 637b897cf != 659efeedd` |
| P4 | the content pin's first hex digit changed d→e, piped | `hits 66; unlisted 0`, then `REFUSE: exchange/RULINGS_2026-10-13.md is not on main as the texts say (added at 637b897cf at the pinned bytes, unchanged at HEAD)` |

## Checks
- **check_landing:** `python3 -I <clone>/evals/check_landing.py --message land-msg-r1-5.cure5.txt` exited 0. The value is not printed.
- **Trailers:** `git interpret-trailers --parse` exited 0 with exactly 3: Landing-Basis, Claude-Session, Co-Authored-By.
- **pii:** banner `[]`; message `[(34, ['email'])]`, the attribution trailer only; entry `[]`.
- **Quotations:** all 26 quoted fragments are verbatim in their sources by count.
- **Door 4960's span-list classes:** they hit message lines 22, 32 and 33 only, as before.
- **The package clone is untouched:** 11 `A`, 0 ignored, HEAD `659efeedd`.

## What I added or left out, and why
- **Three checks beyond the brief:**
  - line 49 refuses unless the rulings file is absent at `RULINGS_SHA^`, because the texts say it landed at that commit;
  - line 33 checks that the `RULINGS_SHA` sentence occurs exactly once;
  - the probe adds the placeholder-left control for the second placeholder (P1).
- **Why the banner and entry name no sha:** the window writes them unfilled into `fix_plan.md` and the log, so only the message names `__RULINGS_SHA__`.
- **"259 to 270 at this cut" is kept in line 22.** The sentence speaks of the 02:58:25 freeze. Rulings 271–277 also answer nothing on ruling 241, but saying so would add a new post-freeze claim.
- **Not established:**
  - **RULINGS-1's actual sha:** it does not exist yet; the hand fills both placeholders at the window.
  - **Bytes may drift:** the window refuses if the file that lands differs from `d6962e99…`, for example if the hand appends another correction before RULINGS-1. That would need a re-pin and a re-cut.
- **The probe clone** stays for door 5026 to read; the hand deletes it afterwards.

**Revert:** `rm` the `*.cure5.*` files, `CUT-DIFF-cure5-vs-cure4.txt`, `dryrun-cure5/` and `clone-cure5-probe/` under `<scratchpad>/r1-5`.

Files are in /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/r1-5/:
- land-msg-r1-5.cure5.txt
- log-entry-landing-r1-5.cure5.txt
- banner-r1-5.cure5.txt
- free-tree-window-r1-5.cure5.sh
- SENTENCE-RECORD-TABLE-r1-5.cure5.tsv
- CUT-DIFF-cure5-vs-cure4.txt
- dryrun-cure5/
- clone-cure5-probe/
