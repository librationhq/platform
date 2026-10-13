*Saved verbatim by the orchestrating hand from maker 5092's round-20 SubagentHandback message (MB-1 LAND round 8: door 5126's round-3 B1 cured in the doors README's run-time row; A1 the round-2 report refused as the input and a round-suffix rule for the run-time report; A2 the banner names round 2's left advisories; one count struck in the rewritten sentence; two pins moved, window 5d0abc04…; the dry run on the stand-in; 17 controls; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 04:24 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's answer to the maker's question: the rule of 04:13 reaches MB-1 — the five 'on N findings' phrases are struck in a round 9 before door 5126's round 4.*

# MB-1 LAND round 8 (maker 5092, round 20): ready for door 5126's round 4

Door 5126's round-3 refusal is cured, and its A1 and A2 are taken. The dry run on the stand-in passed and all 17 controls refuse.

One decision needs you before door 5126's round 4 runs.
- **Your rule of `STATE:1830` against "nothing else moves":** five phrases in these texts still count a door's findings beside its heading. I removed one count only, inside the banner sentence this round rewrites.
- **The dry-run admission:** the new banner-report name check admits the stand-in report under `DRY_RUN` only, because door 5126's round-4 report does not exist yet.

Both are under "For you" below.

Clock read from `date` (IST): 04:19:05 to 04:21:34, 2026-10-14. Round 7's files are kept as `*.r7.*` in `<S>/mb1-land/round9/`. The message, the entry and the makers README are unchanged (`cmp` 0 against `*.r7.*`).

**Not done:** nothing pushed, no fetch, no `gh` writes (two `gh pr list` reads, each 0 open PRs), nothing in H, no `cd` in any chain, no shell variable named `path`.

## Each change, before → after, with its source
**Source: door 5126's round 3.** `DOOR-MB1-banner-r3-5126.md:113` reads:

> **B1. The doors README's table names the run-time report's author as "a fresh banner door", while the same README and the banner say it is door 5126's.** Line 18 …

Its A1 asks to refuse round 2's report or pin the run-time report. Its A2 asks the banner to name round 2's left advisories.

**1. B1, the doors README's line 18** (the run-time row).
- Before: `| the banner door's report, named in the banner | a fresh banner door | this package | SAFE |`
- After: `| the banner door's report, named in the banner | banner door 5126, the round the banner names | this package as the round the banner names left it | SAFE |`
- **"fresh" elsewhere:** I searched all five texts. Line 18 was the only place the word appeared, so no other sentence needed fixing.

**2. A2, and your rule, in the banner's THE BANNER DOOR sentence.**
- **First edit (your rule of `STATE-2026-10-11.md:1830`).**
  - Before: `THE BANNER DOOR. Door 5126 refused this package's round-five texts on two sentences, under the headings`
  - After: `THE BANNER DOOR. Door 5126 refused this package's round-five texts, under the headings`
  - Why: the rule allows no count beside a copied heading, and this is the sentence the round rewrites.
- **Second edit (A2).**
  - Before: `…are left to the hand, for the reasons the landing message gives. Its report on the bytes that land is`
  - After: `…are left to the hand, and of its round-two advisories, A2 ("put to the founder" read as ahead of its source) is left as named, for consistency with the other units' signed texts, A4 restates round one's, and A5 (the landing order) is noted, since STAGING-1's banner must sit directly under the Now anchor; the landing message gives the reasons. Its report on the bytes that land is`
  - These are the message's own words for round 2's A2, A4 and A5, from its round-7 paragraph. "round 1's" is written as "round one's" so that no wrapped line opens with a digit.
- **The wrap,** checked with `wrapcheck_r7.py` for basenames of 5 to 42 characters:
  - 86 lines plus a blank, longest 78;
  - no line opens with a digit, a list marker, a heading, a quote mark, a fence, a table bar or a setext rule;
  - `bad []` at every fill length.

## The window diff (round 7 → round 8, `WINDOW-DIFF-r8-vs-r7.txt`)
`40c40 43c43 79a80,85`:
- **`PIN_BANNER`:** `643595ed…` → `174cc31d4842e90743464b265417138c00eb3c18b115a0966ec2d70f1d68f6c3`
- **`PIN_README_DOORS`:** `cdd3f8a2…` → `6fe84711dfe723a2580016874b903ee35154ff6b82ab2e1a57717acf5d5eae5f`
- **A1, added after the existing collision `case`:**
```
case "$BD" in DOOR-MB1-banner-r2-5126.md) echo "REFUSE: $BD is door 5126's round 2, a SAFE report on round 6's bytes, not on these"; exit 1;; esac
# door 5126 round 3's A1: the run-time report's sha cannot be pinned before it exists, so its name must be one of door 5126's rounds 4 to 9
if [[ ! "$BD" =~ ^DOOR-MB1-banner-r[4-9]-5126\.md$ ]]; then
  [ -n "$DRY_RUN" ] || { echo "REFUSE: the banner door's report is not one of door 5126's rounds 4 to 9 (DOOR-MB1-banner-r[4-9]-5126.md): $BD"; exit 1; }
  echo "  banner door: $BD is not one of door 5126's rounds 4 to 9 (a stand-in, admitted under DRY_RUN only; a real run REFUSES it)"
fi
```
- **The regex** is `^DOOR-MB1-banner-r[4-9]-5126\.md$`. A real run refuses any other name. A dry run prints the name and goes on, which lets the stand-in report through, since round 4's report does not exist yet.
- **The window** is now 348 lines, sha256 `5d0abc043b0cbc513829c59320c27f15363fcd32f97315ee627d9224ea8cb5f0`. `bash -n` exits 0.

## Runs
**Dry run on the stand-in** (04:20:22, load 4.31; real `gh`, 0 open PRs, so no set-aside copy was needed).
- Command: `DRY_RUN=1 SKIP_LEDGER=1 EXPECT_BASE=bea2abefc LANDMSG=<filled/land-msg-mb1.r8.stand-bea2abefc.txt> BANNER_DOOR=…/floors/DOOR-AC10-banner-r2-5120.md`. Window exit 0.
- It prints `  banner door: DOOR-AC10-banner-r2-5120.md is not one of door 5126's rounds 4 to 9 (a stand-in, admitted under DRY_RUN only; a real run REFUSES it)`.
- Every other line matches round 7's, apart from the banner's size:
  - `staged: 43 paths = 30 branch-side + the ledger + 12 carried (33 added, 10 modified)`;
  - the banner is 86 lines plus 1 blank, longest 78; `fix_plan: +87 -0   log: +6 -0`;
  - `residue: 45 lines (the 43 staged + fix_plan + log), as expected`;
  - the log entry's sha `db5ad9e1625c8bbc` equals its pin.
- The stand-in's porcelain was 0 afterwards.

**The 17 controls** (04:20:53, `controls_r8.sh`; each exit 1):

| # | control | refusal |
|---|---|---|
| 1 | wrong sha | `HEAD bea2abefc != 1b983a141` |
| 2 | no STAGING-1 | `main's last migration is not 0131` |
| 3 | a `## 32a` on the base | `main's register already holds MB-1's lines or a ## 32a heading` |
| 4 | tampered copy | `carry/makers/INV-MB1-STATUS-5073.redacted.md is not the pinned bytes` |
| 5 | pushurl mirror | `a configured push URL …` |
| 6 | pushInsteadOf | `a pushInsteadOf rule …` |
| 7 | ANCHOR | `this window takes no ANCHOR input …` |
| 8 | SKIP_LEDGER without DRY_RUN | `SKIP_LEDGER is admitted only with DRY_RUN` |
| 9 | a REFUSED banner report | `… does not end SAFE` |
| 10 | real run, insteadOf origin | `origin's fetch URL is not the GitHub remote (an insteadOf rewrite): …` |
| 11 | message off its pin | `the message differs from the pinned bytes beyond its two fills` |
| 12 | example.edu origin | `origin's configured URL is not exactly one GitHub remote` |
| 13 | ledger moved | `main's capability ledger is not the one MB-1's rows were drafted on` |
| 14 | the A5 trailer-address report | `the person-data guard returns ['email'] … on its raw text` |
| 15 | a 13th carried file | `the carried files are 13, not 12 …` |
| 16 | **new:** a real run naming the stand-in report | `REFUSE: the banner door's report is not one of door 5126's rounds 4 to 9 (DOOR-MB1-banner-r[4-9]-5126.md): DOOR-AC10-banner-r2-5120.md` |
| 17 | **new:** door 5126's round-2 report as the banner report | `REFUSE: DOOR-MB1-banner-r2-5126.md is door 5126's round 2, a SAFE report on round 6's bytes, not on these` |

- **Control 10 now runs on a copy of the window.** The new name check refuses a real run before the origin check, so a real run with the stand-in report never reaches it. I widened that copy's regex line to admit the stand-in report, so the run reaches the origin check, whose code is unchanged.
- Control 16 ran on a throwaway clone of the stand-in.
- Afterwards the stand-in's porcelain was 0 and HEAD `bea2abefc`; `ctl` was deleted.

**Text checks:**
- **`check_landing.py --message`:** exit 0.
- **`interpret-trailers --parse`:** the same three trailers. The last blank line is 32 of 35.
- **Person-data guard on the changed texts:**
  - the banner: raw `[]`, net `[]`, 0 at-signs;
  - the doors README: raw `[]`, net `[]`.

## Shas (`SUMS-mb1.txt` rewritten, 21 entries)
| file | lines | sha256 (first 16) |
|---|---|---|
| `banner-mb1.txt` | 1 | `174cc31d4842e907` |
| `README-doors-mb1.md` | 30 | `6fe84711dfe723a2` |
| `free-tree-window-mb1.sh` | 348 | `5d0abc043b0cbc51` |

Unchanged: the message `1280632cb90c39da`, the entry `db5ad9e1625c8bbc`, the makers README `4c66908cd4581de3`, the resolver `8c58b927…`, the ledger `4029e04e…`.

The sentence table has rows B17b and R1 re-recorded and a ROUND 8 key note added.

## For you
- **Your rule against "nothing else moves".** Five phrases outside quoted words still count a door's findings beside its heading. I left them unchanged, as this round's brief says:
  - message: `Door 5113's four findings, as this landing answers them`;
  - entry: `Banner door 5113 refused this landing's earlier package on four findings, the first under rule 36`;
  - doors README: `Door 5088 refused round 1 on two findings`;
  - doors README: `Door 5113 refused the earlier landing package on four findings`;
  - doors README: `Door 5126 refused this package's round-5 texts on two sentences`.

  If the rule applies to MB-1, these should be struck before door 5126's round 4 reads.
- **Running the real window.** Use door 5126's round-4 report as `BANNER_DOOR`; any other name now refuses.

**Revert:** copy each `*.r7.*` back over its live name.

**Branch pushed:** none.
