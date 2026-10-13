*Saved verbatim by the orchestrating hand from maker 5003's round-5 SubagentHandback message (M-R1-recut round 5 under ruling 272: the cure of door 5026's round-2 B1 in `r1-5/*.cure1.*`, the clone fast-forwarded to `659efeedd`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:36 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

MAKER 5003, round 5: the cure for door 5026's round-2 B1 is ready in S/r1-5/, beside the fifth cut, which is kept untouched. Nothing pushed, no `gh` write, nothing written in H. The clone is fast-forwarded to `659efeedd` with the eleven staged files carried. The dry run passes, and all seven refusal controls refuse.

## Starting state
- **Clock:** 12:28:45 IST, 2026-10-13 (`date`).
- **H** was at `ee828ab2a` with the session's own changes. At the end it is at `36d6b11c8`; that is the hand's own commit, not mine.
- **Inputs read whole:** `RULINGS_2026-10-13.md` (45 lines; batch 4 is lines 35–45, ruling 272 at line 39) and `DOOR-R1-fresh-r2-5026.md` (169 lines; REFUSED on B1 only).

## The clone
- `git -C clone fetch origin main` moved `origin/main` to `659efeedd`: one parent `e397136c5`, committed 2026-10-13T12:20:50+05:30, "…HARDENER-1 … (#327)".
- `git diff --name-only e397136c5 origin/main` lists 12 paths. None is one of R-1's eleven, one of R-2's six, or `session/HANDOFF_LOG.md`.
- `git merge --ff-only origin/main` exited 0 with the index staged, so no `read-tree` fallback was needed.
- **After the merge:** HEAD `659efeedd`. Porcelain is exactly the eleven `A` entries, 0 ignored. All 11 files are at their pinned sha in the index (`git show ":${rel}"`) and on disk. Staged `+2647 -0`, nothing committed.

## Every changed line, old → new

**`land-msg-r1-5.cure1.txt` (from `land-msg-r1-5.txt`)**

Line 24, B1. Old:
> His ruling 259 of 2026-10-13, class 1 (exchange/RULINGS_2026-10-13.md:7, a file not on main), puts a refusal confined to a landing text into §4.8b's loop under the hand's authority, and the hand's decision of 02:11 IST that day (the session's state notes, line 1183, not on main) re-cuts R-1 on the same road with its texts describing only what the frozen records show; the plan the hand recorded at 02:54 IST (line 1239) is that door 5026 re-reads this cut under §4.8b.

New:
> His ruling 259 of 2026-10-13, class 1 (exchange/RULINGS_2026-10-13.md:7, a file not on main), reads: “a fresh door's refusal confined to a landing text, after it signed the cut itself and every fact is verified, is §4.8b's loop; a refusal on a fact, a count, a file or a claim pages the founder”. Door 5026 had not signed R-1's cut (its round 1 ended REFUSED), so the hand's decision of 02:11 IST that day (the session's state notes, line 1183, not on main) to re-cut R-1 under class 1 on the same road, with its texts describing only what the frozen records show, read the class more broadly than he granted it; the hand put the re-cut's authority to him (its batch item 35, re-asked at 12:20 IST on 2026-10-13), and his ruling 272 (exchange/RULINGS_2026-10-13.md, batch 4, a file not on main) chose this road: door 5026 re-checks the cure under §4.8b. The plan the hand recorded at 02:54 IST (line 1239, not on main) is that door 5026 re-reads this cut under §4.8b.

The class-1 quotation is verbatim against `RULINGS_2026-10-13.md:7`. All 24 curly-quoted fragments in the message were checked by script against their sources; none is missing. The new sentence also carries A1's "(line 1239, not on main)".

Line 22, A1. Old: "his rulings of 2026-10-13 (exchange/RULINGS_2026-10-13.md, 259 to 270) answer other items." New: "…(exchange/RULINGS_2026-10-13.md, 259 to 270, a file not on main) answer other items."

Every other line is byte-identical, including the trailer block.

**`log-entry-landing-r1-5.cure1.txt`, A3.** Old: "door 5026, the fresh door the founder's ruling 237 names". New: "door 5026, the fresh door ruling 237 calls for". Nothing else changed.

**Banner:** unchanged and still pinned (`banner-r1-5.txt`, `cb2ed56d…`); it names class 1 only.

**A2 not done.** Naming the competing reading in his own option words would put a selected option text into the public message, which is the class ruling 241 withholds. The sentence already cites R-2's redactions of that class.

**`free-tree-window-r1-5.cure1.sh` (from `free-tree-window-r1-5.sh`).** Its diff against the fifth cut's window is lines 5, 24, 32, 35–36, 52, 60 and 72:
- usage line names the cure files;
- entry path → `log-entry-landing-r1-5.cure1.txt`, at lines 24, 32, 35, 52 and 72;
- entry pin `c431c1d4…` → `02a7201ffe90ba354caf24d26457c591199506c70d5e42f0a2bda990d660edcd`;
- message pin `156ec8a6…` → `716fde8582daf202b58d8ff7684122fe72e5fe57af1b347bc612114257de0b7c` (hashed with `__BASE_SHA__` mapped back, as before);
- A5: `python3 -` → `python3 -I -`. It works with the clone as the working directory and stdlib-only imports; the dry run below ran through it.
- The self-check is still anchored to the third cut's window (`993198901faffea8…`). EXPECT is unchanged, `2,3c2,6 6c9 8,14c11,21 16,22c23,26 24,32c28,38 34,48c40,64 50,51c66,67 54c70,82 56,73c84 75,80c86,91`, because every edit kept its line count.

**`SENTENCE-RECORD-TABLE-r1-5.cure1.tsv`:** rows M30, M16b and L3 re-mapped, M30d added, 67 rows. New pointers: the class-1 words at RULINGS line 7; round 1 REFUSED at `DOOR-R1-fresh-5026.md:186`; door 5026's round-2 report lines 129–137, 141–143 and 147–148; batch 4 at RULINGS lines 35 and 39.

## Products (lines · bytes · sha256/16)
| file | lines | bytes | sha256/16 |
|---|---|---|---|
| `land-msg-r1-5.cure1.txt` | 34 | 14128 | **716fde8582daf202** |
| `log-entry-landing-r1-5.cure1.txt` | 6 | 3708 | **02a7201ffe90ba35** |
| `free-tree-window-r1-5.cure1.sh` | 91 | 11367 | **a4bf7e8befe9a662** (full `a4bf7e8befe9a6623b5210f76b5a258f88e7e3457a4ed254dfa42a563fc03e09`) |
| `SENTENCE-RECORD-TABLE-r1-5.cure1.tsv` | 69 | 22828 | 9120f1aa6c8f8de7 |
| `CUT-DIFF-cure1-vs-r1-5.txt` | 134 | 47468 | 145f3f048dd2307a |

Unchanged and reused: `banner-r1-5.txt` cb2ed56dc49aee77, `scan-r1-5.sh` f8472b8446dbe7d9, `PAYLOAD-SHAS-r1-5.txt` ead0201e2448a05d.

## Dry run (12:32:13 IST)
`EXPECT_BASE=659efeedd`; `LANDMSG` is a copy filled with `659efeedd`.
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
With no pull request open, nothing refuses. R-2's presence checks pass on the new main, and R-1's banner goes in above HARDENER-1's.

## Refusal controls
Copies piped to `bash`, `DRY_RUN=1`. Afterwards the porcelain is still 11 `A`.
| control | what was changed | result |
|---|---|---|
| C1 | `EXPECT_BASE` absent | `bash: line 12: EXPECT_BASE: EXPECT_BASE required: the 9-hex sha of main the clone sits on`, exit 1 |
| C2 | `EXPECT_BASE=e397136c5` | `REFUSE: HEAD 659efeedd != e397136c5`, exit 1 |
| C3 | the unfilled cured message | `REFUSE: placeholder left`, exit 1 |
| C4 | banner pin c→d | `REFUSE: the banner is not the pinned bytes`, exit 1 |
| C5 | filled message, one word moved | `REFUSE: the message differs from the pinned bytes beyond its base sha`, exit 1 |
| C6 | R-2 list with the register's sha altered | `hits 66; unlisted 0` then `REFUSE: R-2's exchange/digests/cost-ledger-2026-10-11.md is not on main at its sha`, exit 1 |
| C7 | piped copy, every input right | `hits 66; unlisted 0` then `REFUSE: this window differs from the third cut's beyond the named hunks (or is not run as a file)`, exit 1 |

## Checks
- **check_landing:** `python3 -I <clone>/evals/check_landing.py --message land-msg-r1-5.cure1.txt` exited 0 and printed one line; I am not reprinting it.
- **Trailers:** `git interpret-trailers --parse` exited 0 with Landing-Basis, Claude-Session and Co-Authored-By, and the trailer block is byte-identical to the fifth cut's.
- **Person-data:** main's `pii.non_fictional_pii` over the banner, the two cured texts and the eleven staged files (14 files) found 1 line: the cured message's line 34, `['email']`, the attribution trailer.
- **Scan:** `sh scan-r1-5.sh payload <clone>` gave `hits 66; unlisted 0`, exit 0.
- **Pattern check of the cured texts:** the same three message lines as before (22 `sheets/` named, 32 the trailer, 33 the session trailer). The class-1 quotation hits no span-list phrase.

## What I could not establish, and what is left
- **Door 5026's round-2 refusal is not quoted in the message.** You told me to keep every other sentence byte-identical. A records door applying §4.7(3) may ask for round 2's B1 heading beside round 1's.
- **Ruling 241 may reach the quotation itself.** The message now quotes the class-1 text, which was offered in the brief behind ruling 259, and names ruling 272's selected road in its option's words. Both are the authority this cure rests on, as you directed; whether ruling 241 reaches them is yours.
- **A4 still stands.** The self-check compares diff hunk headers, so the window's bytes are bound only by its sha above; check that sha before the run.
- **Each new pull request blocks the window.** Every new main needs the same fast-forward and the hand's new `EXPECT_BASE`.
- **The freeze is still 02:58:25 (A6), as you directed.**

**Revert:** delete the cure files, `rm` the `*.cure1.*`, `CUT-DIFF-cure1-vs-r1-5.txt` and `dryrun-cure1/` under `<scratchpad>/r1-5`; the fifth cut's files are untouched. The clone's fast-forward is local to the scratch clone.

Files are in /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/r1-5/:
- land-msg-r1-5.cure1.txt
- log-entry-landing-r1-5.cure1.txt
- free-tree-window-r1-5.cure1.sh
- SENTENCE-RECORD-TABLE-r1-5.cure1.tsv
- CUT-DIFF-cure1-vs-r1-5.txt
- dryrun-cure1/
- clone/ (at 659efeedd, the eleven still staged)
