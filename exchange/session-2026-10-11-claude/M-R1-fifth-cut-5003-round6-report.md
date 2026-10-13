*Saved verbatim by the orchestrating hand from maker 5003's round-6 SubagentHandback message (M-R1-recut round 6: door 5026's round 2 listed in the message, the window re-pinned, `r1-5/*.cure2.*`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:40 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5003, round 6 (cure2): the one entry is added and the window re-pinned, in S/r1-5/ beside the cure1 files; everything earlier is kept. The dry run passes at `659efeedd` and all seven controls refuse. Nothing pushed, no `gh` write, nothing written in H. H's working tree changed during the run, but not by me: HEAD `36d6b11c8`, 4 status lines.

**Where the entry went.** The message has no "Each review" section. Door 5026's round 1 sits in line 24, the single-line history paragraph, so the round-2 entry goes in that line directly after round 1's sentence. It still reads "this cut's line 24", because the whole paragraph is line 24.

**The new sentence, verbatim:**
> Door 5026's round 2, on the fifth cut (exchange/session-2026-10-11-claude/DOOR-R1-fresh-r2-5026.md, a file not on main), refused on one item, in its own heading: “B1. Message line 24 relays the founder's ruling 259, class 1, without the condition that decides this case.”, and found that otherwise “every payload fact, every state sentence, the window and the pins hold”; this cut's line 24 answers it, and door 5026 re-reads under §4.8b (ruling 272).

**Two departures from your wording:**
- **The bold markers on the heading are dropped.** The heading's text bytes come from line 129 of the report. Every other door heading in this message is quoted the same way, so I kept them consistent. Say if you want the `**` kept in this one.
- **"Every other fact, the window and the pins verified" is replaced by the door's own words** from line 137 of its report, so that §4.7(3) holds for this clause too.

All 26 quoted fragments in the message were checked by script against their sources; none is missing.

**Every changed line, old → new**
- **`land-msg-r1-5.cure2.txt`:** only line 24 changes (`diff`: `24c24`). The new sentence is inserted after "…and the hand paged him at 19:40 IST on 2026-10-11 (its batch item 35)." and before "His ruling 259 of 2026-10-13, class 1…". Every other byte of the line, and every other line, is identical to cure1.
- **`free-tree-window-r1-5.cure2.sh`** changes lines 5 and 36 against cure1:
  - line 5, the usage line, now names `land-msg-r1-5.cure2.txt` and `free-tree-window-r1-5.cure2.sh`;
  - line 36, the message pin, `716fde8582daf202…` → `242191987dbe0d0fa89747a4dca268027ea833aa5ce89c93b77d633039e7edc4`, hashed with `__BASE_SHA__` mapped back as before.
  - The banner pin and the entry pin are unchanged.
  - EXPECT is unchanged and still re-verified against the third cut's window: `2,3c2,6 6c9 8,14c11,21 16,22c23,26 24,32c28,38 34,48c40,64 50,51c66,67 54c70,82 56,73c84 75,80c86,91`.
- **`SENTENCE-RECORD-TABLE-r1-5.cure2.tsv`:** row M29b added for the new sentence. It cites the round-2 report's line 129 for the heading (bold dropped), its line 137 for the second quotation and its line 169 for REFUSED, the report's sha256 `4c1d68c292d1d410…`, and ruling 272 at line 39 of the rulings file. 68 rows.

**New sha256/16**
- message: **242191987dbe0d0f** (34 lines, 14589 bytes)
- window: **f5b41d12dc6304a8** (91 lines, 11367 bytes); full `f5b41d12dc6304a8f69d279faf2096831a1833219cfb29d4f69adeeb593c6292`
- table: 4f7972b6738d43bf
- `CUT-DIFF-cure2-vs-cure1.txt`: 0c04913dc23feeaf
- unchanged: the entry, `log-entry-landing-r1-5.cure1.txt` `02a7201ffe90ba35`; the banner `cb2ed56dc49aee77`

**Dry run** (12:37:35 IST). The clone sits at `659efeedd`; `ls-remote` also reads `659efeedd`. `EXPECT_BASE=659efeedd`, and `LANDMSG` is a copy filled with that sha.
```
hits 66; unlisted 0
DRY RUN — nothing written. Would insert 30 banner lines + 1 blank (+31 -0) at fix_plan.md line 19, directly under the Now anchor, above: > **⟢ 2026-10-12 · THE RI HARDENER NAMES ITS CATALOGS AND PI
  first: > **⟢ 2026-10-11 · THE CODEX CLOSEOUT AND THE THREE SETTLED ANSWERS JOIN
  last:  > follow; it has not yet been gated.
  longest line 78 chars
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-11 — records landing: the Codex closeout and the three settled answers join mai
DRY RUN — every refusal passed; the window was not opened
exit 0
```

**Controls** (copies piped to `bash`, `DRY_RUN=1`). Afterwards the clone's porcelain is still 11 `A`, with 0 ignored files.
| control | change | result |
|---|---|---|
| C1 | `EXPECT_BASE` absent | `bash: line 12: EXPECT_BASE: EXPECT_BASE required: the 9-hex sha of main the clone sits on`, exit 1 |
| C2 | `EXPECT_BASE=e397136c5` | `REFUSE: HEAD 659efeedd != e397136c5`, exit 1 |
| C3 | the unfilled cure2 message | `REFUSE: placeholder left`, exit 1 |
| C4 | banner pin c→d | `REFUSE: the banner is not the pinned bytes`, exit 1 |
| C5 | filled message, one word moved | `REFUSE: the message differs from the pinned bytes beyond its base sha`, exit 1 |
| C6 | R-2 list with the register's sha altered | `hits 66; unlisted 0` then `REFUSE: R-2's exchange/digests/cost-ledger-2026-10-11.md is not on main at its sha`, exit 1 |
| C7 | piped copy, every input right | `hits 66; unlisted 0` then `REFUSE: this window differs from the third cut's beyond the named hunks (or is not run as a file)`, exit 1 |

**Other checks**
- **check_landing:** `python3 -I <clone>/evals/check_landing.py --message land-msg-r1-5.cure2.txt` exited 0 and printed one line, which I have not reprinted. The trailers are Landing-Basis, Claude-Session and Co-Authored-By.
- **pii:** `non_fictional_pii` over the banner, the cure2 message, the cure1 entry and the eleven staged files (14 files) found 1 line: message line 34, `['email']`, the attribution trailer.
- **door 4960's patterns** over the cure2 message: the same lines as before (22, 32, 33). The new sentence adds no hit.

**Note for the door on ruling 241 and the class-1 quotation, as the hand's reading.** The class texts are the hand's own words in the brief that ruling 259 granted. Ruling 272's option words are the operative approval that ruling 241 lets a public record carry. The door judges both.

**Revert:** `rm` the `*.cure2.*` files, `CUT-DIFF-cure2-vs-cure1.txt` and `dryrun-cure2/` under `<scratchpad>/r1-5`. The cure1 files and the fifth cut's files are untouched.

Files are in /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/r1-5/:
- land-msg-r1-5.cure2.txt
- free-tree-window-r1-5.cure2.sh
- SENTENCE-RECORD-TABLE-r1-5.cure2.tsv
- CUT-DIFF-cure2-vs-cure1.txt
- dryrun-cure2/
