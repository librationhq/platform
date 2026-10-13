*Saved verbatim by the orchestrating hand from maker 5003's round-8 SubagentHandback message (R-1's fifth cut, cure4: door 5026's round-4 A1 and A2 applied; not yet read by a door); the harness refuses sub-agent report writes; extracted by scratchpad/handback.py at 13:20 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5003, round 8 (cure4): door 5026's round-4 A1 and A2 are applied, and the window is re-pinned. The dry run passes at `659efeedd`, and all four controls refuse as they should. Files are in S/r1-5/ beside cure3; every earlier file is unchanged. No push, `gh` write, fetch or commit; nothing in H; nothing under `/tmp` (the run used `TMPDIR=<S>/r1-5`, which holds 39 entries before and after). I read door 5026's round-4 report whole (129 lines, SAFE) at 13:15:42 IST.

## Changed lines, old → new

### `land-msg-r1-5.cure4.txt` (from cure3)
`diff`: line 22 only.
- **"Them" narrowed.** Old: "The competing reading puts them in the class ruling 241 withholds, his selected option texts." New: "The competing reading puts the two lines that carry his selected option's label, the release record's line 73 and the packet's line 9, in the class ruling 241 withholds, his selected option texts."
- **The antecedent fixed.** Old: "The hand put that reading to the founder for his word". New: "The hand put its reading to the founder for his word".
- **Departure from your suggested wording:** your example, "those three record lines", would still include the Q94 r3 packet's line 7, which is question text. That inclusion is the very point of the door's A1. So I limited the class to the two lines that carry the label of his selected option (release record line 73, key `selected_label_exact`; Q94 r3 line 9, the first of its options). Nothing new is quoted.
- **A2 does not touch the message:** it contains no "carried by MB-1" phrase, so there was nothing to anchor there.

### `banner-r1-5.cure4.txt` and `log-entry-landing-r1-5.cure4.txt` (from cure3), A2
Both texts get the same replacement inside the dated clause.
- Old: "(`exchange/RULINGS_2026-10-13.md:39`, a file not on main, carried by MB-1's prepared package)"
- New: "(`exchange/RULINGS_2026-10-13.md:39`, a file not on main; MB-1's prepared package carries that file, as its maker's round-3 report records at lines 52 and 55, `exchange/session-2026-10-11-claude/M-MB1-LAND-5092-round3-report.md`, a file not on main, and as the hand's `cmp` of the staged file against its own confirms, in the state notes' section of 12:56 IST, line 1365, not on main)"
- **The 12:49 clock is not in the record.** The state notes' 12:56 section (heading at line 1361, the sentence at line 1365) says "the rulings file `cmp`-equal to H's (`1ad36a6e443eacf2`)", with no 12:49 clock and no exit code for the `cmp`. The anchor therefore cites the section's own clock and line, not "12:49".
- MB-1's report does name the file at lines 52 and 55, checked by count.
- **Wrap:** the banner now wraps to 39 lines (it was 34), longest line 78. The entry is still 6 lines. The window pins bytes by sha, not counts.

### `free-tree-window-r1-5.cure4.sh` (from cure3)
`diff`: lines 5, 24, 32, 34–36, 52, 67 and 72.
- **Line 5:** usage now names the cure4 message and window.
- **Lines 24, 32, 52, 67, 72:** banner and entry paths → `.cure4`.
- **Lines 34–36, the three pins:**
  - banner `f4f1a814…` → `c6376885b6730e1d8bdc3d352494f589f8df1b7313a4b27c800a0e2e186bf558`
  - entry `3afed03f…` → `3d337120561fd68fb80f8bd820a74bf8257f9e2d59ce2d0234971bfbdd695b13`
  - message `a232cba8…` → `1a96c5b984123c67f8bb211cfd52b2607323e6fab833c44a082a5af445351fb2`, with `__BASE_SHA__` mapped back
- **Kept:** 91 lines; line 49's guard; line 60's `python3 -I`; `bash -n` OK. The self-check against the third cut's window passes on the same hunks: `2,3c2,6 6c9 8,14c11,21 16,22c23,26 24,32c28,38 34,48c40,64 50,51c66,67 54c70,82 56,73c84 75,80c86,91`.

### `SENTENCE-RECORD-TABLE-r1-5.cure4.tsv`
- Rows M16b, M16c, B10b and L4b re-mapped (75 rows).
- New pointers: MB-1's report lines 52 and 55, the state notes at lines 1361 and 1365, and the round-4 report's lines 41 and 108–114.

## New digests
| file | lines | bytes | sha256/16 |
|---|---|---|---|
| message | 34 | 15672 | 1a96c5b984123c67 |
| entry | 6 | 4445 | 3d337120561fd68f |
| banner | 1 | 2787 | c6376885b6730e1d |
| window | 91 | 11547 | e01cb42ce36ca3fe |
| table | 77 | 28698 | 4aa73ff8ae41f9b7 |
| `CUT-DIFF-cure4-vs-cure3.txt` | 138 | 54421 | 734b7e720a3434d6 |

Window full sha256: `e01cb42ce36ca3fe8c6afe6fe9b64df9011f94979a7e41c392d57a1705233507`.

## Dry run (13:17:37 IST)
Command: `EXPECT_BASE=659efeedd LANDMSG=<filled copy> DRY_RUN=1 TMPDIR=<S>/r1-5 bash free-tree-window-r1-5.cure4.sh`
```
hits 66; unlisted 0
DRY RUN — nothing written. Would insert 39 banner lines + 1 blank (+40 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PI
  first: > **⟢ 2026-10-11 · THE CODEX CLOSEOUT AND THE THREE SETTLED ANSWERS JOIN
  last:  > follow; it has not yet been gated.
  longest line 78 chars
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-11 — records landing: the Codex closeout and the three settled answers join mai
DRY RUN — every refusal passed; the window was not opened
exit 0
```

## Controls (copies piped to `bash`, `DRY_RUN=1`)
| control | what was changed | result |
|---|---|---|
| Placeholder | the unfilled cure4 message | `REFUSE: placeholder left`, exit 1 |
| Tampered word | filled message, one word moved | `REFUSE: the message differs from the pinned bytes beyond its base sha`, exit 1 |
| Wrong base | `EXPECT_BASE=e397136c5` | `REFUSE: HEAD 659efeedd != e397136c5`, exit 1 |
| Guard at a present file | line 49's test pointed at `RULINGS_2026-10-11.md` | `hits 66; unlisted 0` then `REFUSE: exchange/RULINGS_2026-10-13.md is on main, and the texts call it a file not on main`, exit 1 |

## Checks
- **check_landing:** `python3 -I <clone>/evals/check_landing.py --message land-msg-r1-5.cure4.txt` exited 0; I did not print the value.
- **Trailers:** `git interpret-trailers --parse` exited 0 with exactly 3: Landing-Basis, Claude-Session, Co-Authored-By.
- **pii:** banner `[]`, message `[(34, ['email'])]` (the attribution trailer), entry `[]`.
- **Quotes:** all 26 quoted fragments are verbatim in their sources by count.
- **Door 4960's span-list classes:** message lines 22, 32 and 33 only, as before.
- **Clone untouched:** 11 `A`, 0 ignored, HEAD `659efeedd`.

## Not done, and why
- **Round-4 A3** (a text cannot name the round that reads it) is not taken, by the hand's decision.
- **Round-4 A4** (check the window's sha before the run; the freeze date) is the hand's.
- **The 12:49 clock is not written,** because the record holds no such clock; see the banner and entry section above.

**Revert:** `rm` the `*.cure4.*` files, `CUT-DIFF-cure4-vs-cure3.txt` and `dryrun-cure4/` under `<scratchpad>/r1-5`.

Files are in /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/r1-5/:
- land-msg-r1-5.cure4.txt
- log-entry-landing-r1-5.cure4.txt
- banner-r1-5.cure4.txt
- free-tree-window-r1-5.cure4.sh
- SENTENCE-RECORD-TABLE-r1-5.cure4.tsv
- CUT-DIFF-cure4-vs-cure3.txt
- dryrun-cure4/
