# MAKER 4527 — M-1 (records): THE_HANDOFF §3 four laws, §8.8 curated index, §12 the methods measured

Written 2026-09-25 02:07 IST (`date` at writing). Maker 4527, Opus 5.5. I spawned no agents and used no container.

## 1. The tip, the branch, the commit
- Fetched first. `origin/main` = `2a52b6a9ca79782c3c930cbc2278f7b4e81d6197`, the tip the brief named. It had not moved at commit time (re-fetched just before the checker ran).
- Worktree: `/Users/deepankerseth/Work/.libration-platform-worktrees/m1-4527`, branch `claude/m1-handoff-ledgers-4527`, created from `origin/main` by the brief's command.
- **One commit, pushed:** `336bd8ccdd953ca8a86e453884b7f71d8242c5a7`. `git ls-remote origin refs/heads/claude/m1-handoff-ledgers-4527` returns `336bd8ccdd953ca8a86e453884b7f71d8242c5a7`.
- I did not land it, push to main or open a pull request.
- Revert command: `git revert 336bd8ccdd953ca8a86e453884b7f71d8242c5a7`. Before landing, the branch can simply be left unmerged.

## 2. Files changed
| file | lines | sha256 (16 hex) before → after |
|---|---|---|
| `exchange/THE_HANDOFF.md` | +186 −0 (2368 → 2554 lines) | `0a6686af5725af58` → `e948ab9f8877b7ec` |

No other path. `git show --stat`: `1 file changed, 186 insertions(+)`.

**Where the additions are** (from `git diff -U0 origin/main HEAD | grep '^@@'`):
- `@@ -901,0 +902,93 @@`: **§3**, new lines 902–994. It opens with a dated italic note and then gives `### 3.17` (line 910), 3.18, 3.19 and `### 3.20` (line 970). The block sits after 3.16's last bullet and before the `---` that closes §3.
- `@@ -1977,0 +2071,40 @@`: **§8**, new lines 2071–2110. `### 8.8 · The curated index — 2026-09-24/25` is at line 2072. Its table header is at 2096 and rows E-1…E-12 run 2098–2109. The block sits after §8's last paragraph and before the `---` that closes §8.
- `@@ -2368,0 +2502,53 @@`: **§12**, new lines 2502–2554. `## §12 · THE METHODS, MEASURED` is at line 2505. It holds the seven-row table and two fenced commands.

**The design's "§9" became §12, as the brief ruled.** `THE_HANDOFF.md` already has §9 (THE FIRST FIVE MINUTES), §10 and §11. The methods ledger is therefore a new `## §12 · THE METHODS, MEASURED` at the end of the file. The §12 section says so itself in its first italic note.

**How I numbered the §8 subsection.** The brief wrote "§8.x". §8's existing seven subsections have no numbers, so I titled the new one `### 8.8 · The curated index — 2026-09-24/25`, the eighth subsection. The §3 note and §12 point to it as §8.8. If the hand wants another number, it is a one-heading change.

**Commit trailers.** The brief named two trailer lines. The commit carries four, contiguous:
- `Landing-Basis: unattended · ruling 89 · rulings 100–113 · exchange/RULINGS_2026-09-25.md at 40ab54c6 (records only)`. Check 3 refuses a commit with no basis, and this is the form main's recent commits use.
- `Landing-Append-Only: exchange/THE_HANDOFF.md`. With it, check 2 proves by machine that no existing line was removed or rewritten.
- `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`, exactly as the brief wrote it. The harness reminder suggests an "(1M context)" suffix; I followed the brief and main's convention for makers.
- `Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc`.

## 3. Failure modes, listed before writing (the testing rule for records)
1. A figure typed from memory rather than copied: tokens, counts, times, ranges.
2. An evidence pointer that does not resolve, or that resolves to a line not saying what the row claims. This includes pointers into lines that are not on `main` yet.
3. A cost attributed to the wrong pull request, for example the re-check that #217's refusal forced booked against #218.
4. A hedge promoted. Examples: "nothing lost" written as my own measurement, or "four agents do not hit the limit" written as measured.
5. A range whose population is undefined, such as "door rows" without saying which rows or which figure (increment or cumulative).
6. A time label estimated or converted by hand.
7. A quotation that is not verbatim, or that is cut across a wrap (§3.8).
8. Person data, including long digit runs such as CI run ids, which check 5 can read as phone-shaped. My cure was to keep run ids out of the document.
9. An existing line rewritten (append-only).
10. A table whose shape breaks, for example on a `|` inside a cell (the `check_landing … | tail` text is outside any table).
11. A seed from the design carried over where the docket says something different.

## 4. Commands and their verbatim result lines

**The deterministic checker**, run in the worktree and gated on its own exit status with no pipe:
```
$ python3 evals/check_landing.py --base origin/main --head HEAD > …/check_landing.out 2>&1; rc=$?; cat …; echo "check_landing exit: $rc"
check_landing: base origin/main  head HEAD  1 commit(s)  1 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 3 path(s) checked; 2 standing, 1 declared by this landing's landing-append-only trailer
  · exchange/THE_HANDOFF.md +186 -0
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 336bd8c declares: unattended · ruling 89 · rulings 100–113 · exchange/RULINGS_2026-09-25
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 186 added line(s) in 1 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
check_landing exit: 0
```
- **Before the commit:** `pii.non_fictional_pii` over the added lines gave `pii kinds: []` and `marks: 0` (no ⌁ or ⚑ on any added line).
- **The push:** `push exit: 0`, which is git's own exit status, read through zsh `pipestatus` (`* [new branch] claude/m1-handoff-ledgers-4527 -> claude/m1-handoff-ledgers-4527`). The push line ran only after `python3 evals/check_landing.py … || exit 1`.

**Table shape and every pointer.** `verify.py` (in my scratch directory, sha256 `7b2c58d7c3013cd9`) parses both tables and resolves every `D24:`/`D25:`/`R24:` pointer on the added lines against `git show 40ab54c6:<file>`:
```
§8.8 table at line 2090: 12 rows
§12 table at line 2513: 7 rows
47 distinct pointers in the added lines
SHAPE AND POINTERS: OK
verify exit 0
```
- The script checks that every §8.8 row has 7 cells, its id is `E-n` in order, its class is one of {record, process, tooling, doctrine}, and its date is 2026-09-2[45]. Every §12 row has 3 cells and a verdict from the four-word set.
- The table line numbers above were read before two later prose edits shifted them by six. They are now 2096 (§8.8) and 2519 (§12). I re-ran the script after those edits: `SHAPE AND POINTERS: OK`.
- For each of the 47 pointers the script prints the line's first 150 characters. All 47 resolved to non-empty lines, and each line's text matches what its row claims; I read every one. Examples: `D24:132: - (18:05 IST) **#207 (L2) REFUSED by the CI records door** …`, `D24:164: … **The sixth records landing, first cut (#216), was REFUSED by the local deterministic checker on check 5** …`, `D25:3: - (00:45 IST) **The session limit struck at about 23:3x IST on 2026-09-24** …`, `R24:1411: *Dated note under ruling 98, 15:26 IST: step 0 … refused by the Claude Code auto-mode classifier …`. I also checked `D24:105` for the zero: `D24:105 has 'advisories: 0': True`.

**Quotations.** I joined the added lines (wrap-safe) and searched for each double-quoted span, split on "…", in the flattened dockets and rulings files at `40ab54c6`. Every prose quotation printed ✓, for example `✓ "a could-not-verify rewritten as a measurement … the contradiction is the erasure of a checker's hedge."`. The one ✗ was mine: `"…this time with a consequence."` put a period inside the quote marks where the source has `)`. I fixed it to `consequence".` before the commit. The other ✗ lines were artifacts of quote pairing inside the fenced `awk`/`jq` code, not quotations.

**GitHub, per pull request.** `gh pr view <N> --repo librationhq/platform --json number,state,mergedAt,closedAt,title`, every exit 0:
```
#202 CLOSED merged=null closed=2026-09-24T20:20:13Z
#207 CLOSED merged=null closed=2026-09-24T12:35:07Z
#209 CLOSED merged=null closed=2026-09-24T13:11:58Z
#210 MERGED merged=2026-09-24T13:27:40Z
#212 CLOSED merged=null closed=2026-09-24T14:08:01Z
#213 MERGED merged=2026-09-24T14:06:21Z
#214 MERGED merged=2026-09-24T14:20:43Z
#216 CLOSED merged=null closed=2026-09-24T14:37:59Z
#217 CLOSED merged=null closed=2026-09-24T15:07:59Z
#218 CLOSED merged=null closed=2026-09-24T15:18:39Z
#219 CLOSED merged=null closed=2026-09-24T15:25:15Z
#220 MERGED merged=2026-09-24T15:41:06Z
#223 MERGED merged=2026-09-24T16:56:08Z
```
- Reviews, from `gh api repos/librationhq/platform/pulls/<N>/reviews`: `#202 libration-door[bot]:CHANGES_REQUESTED, libration-door[bot]:CHANGES_REQUESTED` · `#207 …CHANGES_REQUESTED` · `#209 …CHANGES_REQUESTED` · `#212 …APPROVED` · `#216 …APPROVED` · `#217 …APPROVED` · `#218 …CHANGES_REQUESTED` · `#219 …APPROVED`.
- Runs per head branch, from `gh run list --branch <head>`:
  - `#202`: ai-code-gates on `3bbdaec8` and `77c6a1be` (two heads, 2 runs).
  - `#207`: 1 run.
  - `#209`: 1 run.
  - `#212`: 1 run, success, door success.
  - `#216`: 1 run, failure.
  - `#217`: 1 run.
  - `#218`: 1 run.
  - `#219`: 1 run.
  - `#223`: `ai-code-gates 436b08d2 success` created 16:41:31Z and `ai-code-gates ef9cdd41 success` created 16:41:36Z. The door run on `436b08d2` was cancelled.
- The slip's commit, from `gh api …/commits/ef9cdd41`: `ef9cdd41 parent=436b08d2 files=evidence/NEXT_FREE.md,exchange/DOCKET-2026-09-24.md | exchange: docket — door 4522's account (R-1 SAFE); U11i dispatched (4523)`.
- `gh pr view 223 --json headRefOid` gives `ef9cdd41bcb1aa9700be4316e74056a522c4e8e4`. The merged head is therefore the slip's commit, and the run on `436b08d2` is the non-merged head's run, counted as 1 cycle.
- Times in IST were converted by Python, not by hand: `2026-09-24T05:16:00Z -> 10:46:00 IST` (#185, E-11) · `11:53:24Z -> 17:23:24 IST` (#205, E-9) · `13:27:40Z -> 18:57:40 IST` (#210). `gh pr view 194` gives `merged=2026-09-24T07:41:14Z`, which is 13:11 IST as D24:63 and D24:71 say.

**The cost ledger.** I pinned a snapshot, because the ledger changed on disk while I worked: row 4525 was appended. The snapshot is `…/scratchpad/4527/cost-ledger-snapshot.md`, 119 lines, sha256 `26204fb56c1d5e42`. Main's landed `exchange/digests/cost-ledger-2026-09-24.md` has 112 lines and is a byte-prefix of the snapshot (`prefix cmp exit 0`).
- **The population:** rows whose worker id is 4492–4526. A row's figure is the first number in its tokens column, which for a re-check row is the increment and never the cumulative. The 4495 row with shifted columns is dropped in favour of its corrected row.
- **The command** is printed verbatim in §12. Its output on the snapshot:
```
re-check: 3 rows, 23,332 (4515) – 79,084 (4515)
other: 4 rows, 265,705 (4498) – 524,149 (4507)
door: 16 rows, 121,821 (4514) – 487,494 (4492)
maker: 9 rows, 148,834 (4496) – 548,960 (4513)
awk exit 0
```
- The re-check rows, from `awk -F'|' '$2 ~ /4515 \(/'`:
```
111: worker= 4515 (re-check of #218)  tokens= 79,084 (320,909 cumulative)
112: worker= 4515 (second re-check, #219)  tokens= 39,881 (360,790 cumulative)
113: worker= 4515 (third re-check, #220)  tokens= 23,332 (384,122 cumulative)
```
- `grep -n -o '384,122 tokens over one review and three re-checks' …/DOCKET-2026-09-24.md` gives `179:384,122 tokens over one review and three re-checks`.

**The shard-6 race.** The command is printed in §12:
```
[{"after_T1_merge":false,"extra_attempts":4,"runs":61},{"after_T1_merge":true,"extra_attempts":0,"runs":23}]
```
- The attempts by pull request, from `gh run list --workflow ai-code-gates --branch <head>`: `#199 … attempt=2 success` · `#203 … attempt=2 failure` · `#208 … attempt=3 failure`.

**The extractor's cures.** A search for `door-account\.sh|the extractor` in both dockets found cure lines at D24:111, :127, :132, :138, :150, :162 and :170, seven in all. The other hits (D24:148, :152, :171, :180, D25:7) name the extractor or its script without a defect.

## 5. Per-row verification (what each row's pointer and figure rest on)

### §3
- **3.17:**
  - D24:141 carries #209's refusal, the words "I did not observe it", and the CI door's sentence.
  - GitHub shows `#209 CLOSED merged=null`, `CHANGES_REQUESTED` from the door, and `#210 MERGED`.
- **3.18:**
  - D24:174 (#218 refused), D24:178 (#219 refused), D24:173 (the inventory's figures: step means 524.1–661.2 s, job means 538.5–678.3 s, and one database-startup failure on shard 2), D24:175 (the words never carried), D24:179 (the 384,122 figure) and D24:92 (#202, five against seven).
  - GitHub shows #216–#219 closed unmerged and #220 merged, which is five cuts.
- **3.19:**
  - D24:164 (the refusal, `check_landing … | tail`, and "the zsh pipestatus lesson, a second time, this time with a consequence").
  - D24:172: the string was a review id, "a false positive"; the repository is private.
  - D24:169: A9, #216's bytes persist.
  - GitHub shows `#216 CLOSED`, with one run, a failure.
- **3.20:**
  - D24:177 (the `cd` and the order) and D24:151/:157 (side by side; the conflict; "a conflict by construction, not by content"; one CI cycle).
  - GitHub shows the two runs on `claude/land-l6-2026-09-24`, 16:41:31Z and 16:41:36Z, five seconds apart. It also shows #212 closed unmerged with its one run green and the door APPROVED.

### §8.8, row by row
- **E-1:**
  - D24:92 and :96 are #202's two refusals. D24:132 is #207, "the third refusal of a copied account today". D24:105 holds the 4493 zero. D24:169 is #217's refusal of that zero.
  - 4 CI cycles: `#202` has two runs on two unmerged heads, `#207` one and `#217` one.
  - Tokens 79,084 come from ledger line 111, the re-check of #218 that #217's refusal forced. #202 and #207 have no ledger rows, so they are unmeasured.
  - The memory slug: D24:132 says "Memory updated.". I opened `libration-door-accounts-copied.md` in the memory directory; it records the #202 and #207 refusals.
- **E-2:** D24:164, :172 and :169. 1 cycle (the one run on `claude/land-records-6-2026-09-24`). Tokens unmeasured.
- **E-3:**
  - D24:177; D24:188 names `2a52b6a9` as "the out-of-order docket commit".
  - 1 cycle: the run on `436b08d2`, a head that did not merge. `headRefOid` is `ef9cdd41`.
- **E-4:**
  - D24:173, :174, :175 and :178.
  - 2 cycles, one each for #218 and #219.
  - Tokens 39,881 (ledger line 112) and 23,332 (ledger line 113) are the re-checks these two refusals forced.
  - The memory: D24:174 says "the rule is in the docket and in memory". The same memory file carries a paragraph headed "Fifth refusal (… #218 …)".
- **E-5:** D24:141. 1 cycle (#209). Tokens unmeasured.
- **E-6:** D24:153 (the sweep), D24:168 ("the … worktree sweep removed `inv-4507` … mid-run … nothing was lost") and D24:175 (its A1 correction of the 19:28 entry). 0 cycles.
- **E-7:** D24:151 and D24:157. 1 cycle, #212's one run.
- **E-8:** R24:1411 (15:26, the first block), R24:1413 (15:37, lifted), R24:1423 (16:36, the second), R24:1425 (16:45, "Classifier lifted"), and D24:87, :112, :115. 0 cycles.
- **E-9:** D24:131 and R24:1439. GitHub shows #205 merged at 11:53:24Z, which converts to 17:23:24 IST.
- **E-10:** D25:3, committed at `40ab54c6`: "eight sub-agents died mid-run"; "the 2026-09-23 resume note's budget lesson stood and the hand broke it (nine agents at once)".
- **E-11:**
  - D24:33, :34 and :35 are three corrections of #185's label. GitHub gives `#185 merged=2026-09-24T05:16:00Z`, which is 10:46 IST, the third correction's value.
  - D24:179 is the "Cured at 21:1x" slip against 20:48.
- **E-12:**
  - D24:71 (door 4473: SR-7's conditions not met; "the edge landed (#194, 13:11 IST) before the digest"), D24:72 ("The lesson is in the hand's memory") and D24:83 (the conservative reading, U11f-b).
  - The memory slug: I opened `libration-sr7-presumed-ruling-process.md`; it records this case. Ruling 101 is at RULINGS_2026-09-25.md:8 ("amends SR-7").

### §12, row by row
- **Re-check:** the ledger command, re-check 23,332–79,084 (3 rows, all 4515) against door 121,821–487,494 (16 rows).
- **Maker:** 148,834 (4496) – 548,960 (4513), 9 rows.
- **One landing at a time:** D24:151 and :157, plus GitHub for #212.
- **Extractor:** the seven cure lines. The two refusals are D24:132 (#207) and D24:169 (#217). No defect is recorded after D24:170, per the search in §4.
- **T-1:**
  - Six race failures on pull requests: D24:76 (#199), D24:101 and :139 (#203, "twice"), and D24:135, :139 and :143 (#208).
  - GitHub gives 61 runs with 4 extra attempts before the merge, and 23 runs with 0 after.
  - D24:149 says "shard 6 green at last".
- **Classifier:** R24:1411, :1413, :1423 and :1425. Ruling 103 is at RULINGS_2026-09-25.md:14–15 ("your keystrokes stay the only ones on the sealed set").
- **Concurrency:** D25:3, plus RULINGS_2026-09-25.md:20–25 for ruling 105 and "The hand's reading".

## 6. Where I departed from the design or the brief, and why
1. **The extractor's zeros: the design says "three refusals"; the docket gives four refusals.** In the copied-account class the docket shows #202 twice (D24:92, :96), #207 (D24:132) and #217 (D24:169). #202's two refusals came before the extractor existed: a count from a truncated read, then another door's words. The zeros refused #207 and #217. The docket's "the third refusal of a copied account today" at D24:132 is the count as of 18:05, before #217. E-1 states all four with their causes.
2. **"Figures from memory (#218, #219)":** #218's ground was figures. #219's ground was words: a correction of words the docket never carried. 3.18 and E-4 say so rather than calling both figures.
3. **"Three re-runs before T-1, none after" does not match my measurement.** GitHub shows 4 extra attempts before the merge (#199 +1, #203 +1, #208 +2) over 61 runs, and 0 after over 23 runs. The docket names six race failures on pull requests. The shard-6 race also hit three main-push runs (D24:173); §12 does not count those, and says the count is of pull requests.
4. **"The extractor was right only after four misses" does not match the docket.** The docket records seven cures (D24:111, :127, :132, :138, :150, :162, :170). The verdict is conditional, not keep: "right" is established only as "no defect recorded since".
5. **"Nine agents at once hit the limit, four do not":** nothing in the record measures four at once. The row says the cap "has no measurement in the record", and its verdict names the machine as the bound (ruling 105's recorded reading).
6. **Memory slugs appear only where the docket records a memory written** (D24:72, :132, :174). Four more slugs in the memory index were not cited, because the docket does not record their writing: gate-on-exit-status, records-by-absolute-path, landing-branch-rule and time-labels-from-the-clock. Those rows cite the §3 law or the docket's own rule line.
7. **Pointers not yet on main.** D24 lines 177–190 and all of the 2026-09-25 docket exist at the evidence branch's `40ab54c6`, not on `main`. §8.8 says so and names the seventh records landing as where they arrive. **If M-1 lands before that records landing, E-3, E-4, E-5, E-10 and E-11 carry pointers that resolve only on the evidence branch until then.** The rows affected are those citing D24:177, :178, :179, :188 or D25:3; E-5 is not among them, since D24:141 is on main. §12's ledger ranges likewise read differently on main's 112-line ledger until the seventh records landing, and §12 says so.
8. **Rendering.** Before my insertion, §8's last paragraph ("My first assembly … caught it.") was followed directly by `---`, which CommonMark renders as a setext H2 heading. That line is now followed by a blank line and `### 8.8`, so it renders as a paragraph again. No byte of the existing line changed.

## 7. What I could not establish
- **My own token cost.** The harness gives a maker no reading of it.
- **Why #216's CI run failed** in all six shards. I recorded it as 1 cycle without a cause, because I did not open its logs.
- **The CI door's reviews on #216, #217 and #219 show APPROVED** while the records doors refused them (D24:164, :169, :178). The rows cite the docket's refusals. I did not reconcile the two readers further.
- **Main's push run after #223 is red.** The ai-code-gates run on `main` created 2026-09-24T16:56:11Z concluded `failure`: `shard 1 of 6 failure`; its "Run the oracle" step has no conclusion; `gh run view --log-failed` answered `log not found`. It is not the shard-6 race (`shard 6 of 6 success`), so the T-1 row stands. **The orchestrator may want to look;** it is outside this unit.
- **An observation for the hand's memory index.** The `gate-on-exit-status` line in MEMORY.md says a refused file reached "the public remote". D24:172 records that the remote is private and the flagged string a false positive. I did not edit any memory.

## 8. Walls
- I read nothing under `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, any `*DOSSIER*`, `crucible/ANSWERS*`, `.env` or `~/Work/Libration Docs`.
- My one repository search (`git grep`-free: Python over the two docket files only) touched no walled path.
- I touched no sealed file.
- The only files I opened outside the brief's list were two memory files in the orchestrator's memory directory, to match slugs. I copied nothing from them except the slugs and the fact that they record the cases.
- No person data: the checker's check 5 is clean, and the document carries no CI run ids.
- Scratch files are all under `…/scratchpad/4527/`: `cost-ledger-snapshot.md`, `costs.awk`, `verify.py`, `block-*.md`, `commit-msg.txt`, `check_landing.out`, `added.txt`, `R24-40ab.md`, `d24-141-190.txt`, `run-36030799479.log`.
- The worktree stays in place, clean at `336bd8cc`, for the orchestrator.
