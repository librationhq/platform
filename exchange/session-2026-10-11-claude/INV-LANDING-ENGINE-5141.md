*Saved verbatim by the orchestrating hand from investigator 5141's SubagentHandback message (the landing engine's requirements: every check and refusal of the eight unit windows and their resolvers, the gate and after, the derivable-or-substance split of two units' texts; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 12:43 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed.*

# INVESTIGATOR 5141: what the landing engine must do, catalogued from the eight windows, their resolvers, the gate and two units' texts

## FINDINGS FIRST (each is measured in the sections below)

1. **MB-1's window, as pinned, will refuse once STAGING-1 lands with its current banner.**
   - What MB-1 expects:
     - `mb1-land/round9/free-tree-window-mb1.sh:166` refuses, and `:314` asserts, unless the block directly under the Now anchor starts with `> **⟢ 2026-10-13 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER`.
     - That literal is exactly 78 characters long.
   - What STAGING-1 now carries: its round 10 moved the banner date from 2026-10-13 to 2026-10-14 (`5100/land/r10-banner-edits.txt:2-3`). The pinned banner opens `**⟢ 2026-10-14 · …` (`5100/land/banner-staging1.txt:1`, and `free-tree-window-staging1.sh:299`).
   - How I tested it: I ran the windows' own `textwrap.fill(width=78, "> ", …)` over the pinned banner.
     - It returns False with the 2026-10-14 date.
     - It returns True only when the date is put back to 2026-10-13.
   - The failing refusal is `free-tree-window-mb1.sh:167`: "REFUSE: STAGING-1's banner is not directly under the Now anchor: MB-1 lands directly after STAGING-1".
   - The plan this breaks: the hand's transition rule (STATE-2026-10-11.md:1933) lands MB-1 "as cut", in the order its window enforces. I found no mention of this coupling in the state file (grep for `mb1.sh:166`, `:314` and the refusal text: 0 hits).
   - What I did not do: I simulated the check; I did not run the window.
2. **STAGING-1's window accepts an insteadOf-rewritten origin on a real run.**
   - Lines `:124-125` only print the rewrite. The push side then passes, because `get-url --push` follows the same rewrite (`:130-131`).
   - The other seven windows refuse this on real runs.
   - STAGING-1 is the next landing (fresh door 5140 is reading it). A fresh GitHub clone carries no rewrite, so the gap is real but the planned run would not hit it.
3. **The sealed-set check ("a sealed path is staged") is missing from STAGING-1, EM-1 and AC-10.** It is in MB-1, the appeals, J6 and REG-1. LOGIN-LOG-1 has the stricter form, exactly five sealed paths.
4. **Five classes of text sentence were refused by doors today, and no window checks any of them.** They are: stale round descriptors, carry-location sentences, retold refusals, dates, and counts without their splits. Today's descriptor check is a separate script with a hand-bumped constant (`5100/land/descriptors_5100.py:9`).
5. **Every window hard-codes the strict landing queue.** Each one types predecessor facts as literals:
   - migration numbers;
   - register headings;
   - one predecessor's banner head (MB-1 only).

   Finding 1 is that pattern already gone stale. Under rulings 282 and 286 these facts must be read from main or from the predecessor's manifest at landing, never typed.

## STATE

### Clock and tip

- **Clock (IST, `date`):** opened Wed 2026-10-14 12:04:53 (06:34:53 UTC); closed 12:34:33.
- **Worktree tip when read:** `482f0bbdf`. The session snapshot said `e5c77353c`; the hand committed records during my run.
- **Main:** `4de20a160`, according to STATE-2026-10-11.md:1934. I did not measure main myself (no fetch, no gh).

### What I read

- exchange/THE_HANDOFF.md §4 (997–1422) and §8 with its index 8.8 (1932–2110).
- exchange/RULINGS_2026-10-14.md:7 (ruling 278) and exchange/RULINGS_2026-09-12.md:262–272 (ruling 13).
- exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1885–1934, plus the incident lines found by grep (:811, :836, :1182, :1301, :1338, :1655, :1691, :1709, :1739, :1768, :1846, :1848).
- exchange/session-2026-10-11-claude/DOOR-STAGING1-records-5135.md:191–242.
- scripts/land.sh: header, §0a, §3b and §4–§6, by grep and sed.
- evals/run_evals.py:328, evals/check_landing.py (by grep), and the job names in .github/workflows/*.yml.
- In full:
  - the eight live windows;
  - the eight resolvers (the seven named in the brief, plus AC-10's);
  - J6's and STAGING-1's five texts each;
  - all eight banners;
  - descriptors_5100.py.
- In part: the head of SUMS-staging1.txt and STAGING-1's round-10 edit notes (by grep).

### What I wrote

- Only under `<S>/5141/`: extraction, segmentation and classification scripts and their outputs.
- All of it was deleted at close; `ls` now reports "No such file or directory".
- The worktree is untouched: `git status --porcelain` was empty at close.

### Slips, disclosed

1. Two read-only command chains began with a `cd` into the scratchpad. That is §8.8 E-3's class; nothing was written by them.
2. A zsh loop (`set -- $p`, which zsh does not word-split) printed "MATCH" for all eight resolver pins over empty hashes. I caught it from the output and re-ran it under bash: 8 of 8 match.
3. The harness's safety check refused one read-only `bash -c` grep. Its words: "This command passes a shell -c script that runs rm, and Claude Code could not check the script for dangerous removals." The script contained no rm. I did not retry it through `bash -c`; I took the same reading with a plain grep.

No walled path was opened. No fetch, no gh call, no container, no module run.

### The live windows

In each package exactly one `free-tree-window-*.sh` has no suffix, so the newest-of-two rule never applied. Figures from `shasum -a 256 | cut -c1-16` and `wc -l`:

| unit (abbreviation) | live window | sha256 (16 hex) | lines | excluded variants |
|---|---|---|---|---|
| STAGING-1 (STG) | 5100/land/free-tree-window-staging1.sh | f4dff8f508dfc632 | 331 | none |
| MB-1 (MB1) | mb1-land/round9/free-tree-window-mb1.sh | 38841ff63f968374 | 348 | .r5–.r8 and .template(.r5–.r8); `staging1-window-for-stand.sh` does not match the pattern |
| the appeals (APL) | 4976/land/free-tree-window-appeals.sh | 7ee6cd2b71b25557 | 444 | .pre15, .r13, .r14 |
| EM-1 (EM1) | 5072/land/free-tree-window-em1.sh | f67670523c823cba | 335 | .template |
| J6 (J6) | 4956/land/free-tree-window-j6.sh | 306a250067030d38 | 444 | .template |
| REG-1 (REG) | 5103/land/free-tree-window-reg1.sh | afcd0624155e5487 | 369 | .r3–.r6, .r5b, .template* |
| LOGIN-LOG-1 (LOG) | 5105/land/free-tree-window-login1.sh | 51de08f23f3f9600 | 383 | .r5, .r5b, .r6, .r6a, .r6b, .round6b, .template* |
| AC-10 (A10) | 5021/land/free-tree-window-ac10.sh | fe8fc111395bebe7 | 352 | .r12 |

Total: 3,006 lines (`wc -l`).

### Pins checked

- **Resolvers:** each resolver's sha256 equals its window's `PIN_RESOLVER`, 8 of 8, measured under bash.
  - AC-10's resolver is `<S>/5021/r6/resolve_5021.py`, outside its land directory (named at `free-tree-window-ac10.sh:37`).
  - For the appeals, `resolve_4976_r15.py` is the pinned resolver; `resolve_4976_r13*.py` are not used.
- **Texts:** all 40 texts (5 × 8) equal their window pins, 40 of 40. The land-msg files are the unfilled placeholder copies, which is what `PIN_MSG` pins.

## 1. THE CHECK CATALOGUE

### Definitions

- **Refusal site:** any one of these:
  - a line that prints `REFUSE: …` (a bash `echo`, or Python `sys.exit` or `refuse()`);
  - a Python `assert` with a message;
  - a bash `${X:?…}` guard;
  - one implicit exit: `tools/stranger.py`'s `check_source` raising.
- **Row:** one check meaning, merged across the windows that carry it.
- **GENERIC:** the same code shape in every window that carries it, with unit data coming only from a table or variable (data a manifest can supply).
- **VARIANT:** the same intent, but the condition or the message hard-codes something unit-specific: a count, a name, a heading, a migration number, a regex alternation or a method.
- **UNIT-ONLY:** the check exists in one window only.
- Line numbers are the live windows' (`unit:line`). "all 8" means STG MB1 APL EM1 J6 REG LOG A10.

### Totals

- **148 rows:** GENERIC 77, VARIANT 40, UNIT-ONLY 31.

| group | rows | GENERIC | VARIANT | UNIT-ONLY |
|---|---|---|---|---|
| inputs | 21 | 11 | 7 | 3 |
| the hand's checkout and pins | 9 | 4 | 3 | 2 |
| base shape | 14 | 12 | 2 | 0 |
| remote anchoring | 7 | 7 | 0 | 0 |
| sealed set and §22 | 8 | 1 | 0 | 7 |
| rule 36 cites | 3 | 2 | 1 | 0 |
| turn and dependency guards | 13 | 0 | 7 | 6 |
| merge and resolver | 32 | 11 | 15 | 6 |
| the carry | 12 | 8 | 1 | 3 |
| person-data guard | 6 | 5 | 1 | 0 |
| the texts | 15 | 9 | 3 | 3 |
| the write | 7 | 7 | 0 | 0 |
| anything else | 1 | 0 | 0 | 1 |

- **How many windows carry each row:**

| windows carrying the row | 8 | 7 | 6 | 5 | 4 | 3 | 2 | 1 |
|---|---|---|---|---|---|---|---|---|
| rows | 65 | 5 | 5 | 5 | 11 | 10 | 16 | 31 |

- **Rows each window carries:** STG 92, MB1 94, APL 97, EM1 83, J6 100, REG 97, LOG 99, A10 85.
- **UNIT-ONLY rows by window:** LOG 11, MB1 8, A10 4, STG 2, APL 2, REG 2, EM1 1, J6 1.
- **Raw extractor count (hedged):** my extractor regex found 756 refusal sites (STG 93, MB1 96, APL 100, EM1 84, J6 101, REG 96, LOG 97, A10 89). Treat this as scale only, not a verified site count:
  - it can count one line twice (for example STG:77 holds two `:?` guards);
  - it does not see the implicit exits.

### A. Inputs (21 rows)

| ID | check | condition | refusal string (verbatim; variants noted) | carried by | class |
|---|---|---|---|---|---|
| A1 | clone argument | no `<clone>` argument | bash `${1:?usage: ... bash free-tree-window-<unit>.sh <the landing clone>}` | STG:41 MB1:33 APL:41 EM1:31 J6:43 REG:39 LOG:38 A10:33 | VARIANT |
| A2 | EXPECT_BASE required | unset | `${EXPECT_BASE:?EXPECT_BASE required: the 9-hex sha of main the clone sits on}` | STG:73 MB1:70 APL:113 EM1:78 J6:119 REG:80 LOG:79 A10:85 | GENERIC |
| A3 | EXPECT_BASE is 9 hex | not `^[0-9a-f]{9}$` | "REFUSE: EXPECT_BASE is not 9 hex" | STG:74 MB1:71 APL:114 EM1:79 J6:120 REG:81 LOG:80 A10:86 | GENERIC |
| A4 | LANDMSG required | unset | `${LANDMSG:?LANDMSG required: the message with its two placeholders filled}`. STG:75 says "three"; EM1:80 says "its one placeholder"; A10:87 says "with __BASE_SHA__ filled" | MB1:72 APL:115 J6:121 REG:82 LOG:81, plus STG, EM1, A10 | VARIANT |
| A5 | LANDMSG exists | not a file | "REFUSE: no such message: $LANDMSG" | STG:76 MB1:73 APL:116 EM1:81 J6:122 REG:83 LOG:82 A10:88 | GENERIC |
| A6 | BANNER_DOOR required | unset | `${BANNER_DOOR:?BANNER_DOOR required}` | STG:77 MB1:74 APL:117 EM1:82 J6:123 REG:84 LOG:83 A10:89 | GENERIC |
| A7 | BANNER_DOOR path shape | not `^exchange/session-2026-10-11-claude/(<subdir>/)?DOOR-[A-Za-z0-9-]+\.md$` | "REFUSE: not a door report path under exchange/session-2026-10-11-claude/: $BANNER_DOOR". STG:78 and MB1:75 say "…under $X/: …". The subdirectory alternation differs: STG `(floors/)?`, MB1 `([a-z]+/)?`, APL `(appeals/)?`, EM1 `((journeys\|floors)/)?`, J6 `(journeys/)?`, REG `(journeys/\|floors/\|appeals/)?`, LOG `((journeys\|floors\|appeals)/)?`, A10 `(floors/)?` | STG:78 MB1:75 APL:118 EM1:104 J6:127 REG:85 LOG:84 A10:90 | VARIANT |
| A8 | BANNER_DOOR exists in the hand's checkout (H) | missing | "REFUSE: no such report in the hand's checkout: $BANNER_DOOR" | STG:79 MB1:76 APL:119 EM1:105 J6:128 REG:86 LOG:85 A10:91 | GENERIC |
| A9 | BANNER_DOOR ends SAFE | `tail -n 1` is not SAFE | "REFUSE: the report does not end SAFE: $BANNER_DOOR". MB1:77 says "the banner door's report does not end SAFE" | STG:80 MB1:77 APL:120 EM1:106 J6:129 REG:87 LOG:86 A10:92 | GENERIC |
| A10 | named as this unit's banner-door report | basename fails the unit's pattern | STG:85 "REFUSE: BANNER_DOOR is not a STAGING-1 banner-door report by name: $BD"; REG:89 "REFUSE: the banner door's report is not named DOOR-REG1-banner-[rN-]NNNN.md: $BN"; LOG:89 "REFUSE: $BN is not a LOGIN-LOG-1 banner door report (DOOR-LOGIN-banner[-rN]-NNNN.md)"; MB1:83, real runs only: "REFUSE: the banner door's report is not one of door 5126's rounds 4 to 9 (DOOR-MB1-banner-r[4-9]-5126.md): $BD" | STG MB1 REG LOG | VARIANT |
| A11 | basename at most 38 characters | `${#BN}` > 38 | "REFUSE: the banner door's basename is ${#BN} characters; the banner's wrap admits at most 38" | LOG:88 | UNIT-ONLY |
| A12 | input not already named in the banner | `grep -F` finds the path (J6 also the basename) in the banner | "REFUSE: the banner already names $BANNER_DOOR" (J6:134 uses `$BN`) | J6:132,134 A10:95 | GENERIC |
| A13 | input is no fixed carried row | basename is in FIXED_NAMES or CARRY_FIXED | "REFUSE: $BN would overwrite a carried file" (MB1:79 APL:122 EM1:107 J6:135 REG:90 LOG:90). STG:87: "REFUSE: $BD is a fixed carried row, never the signing door's report". A10:98: "REFUSE: $BD is already a carried record; the banner door's report on this cut must be a new one" | all 8 | GENERIC |
| A14 | input is not door 5126's round 2 | basename equals it | "REFUSE: $BD is door 5126's round 2, a SAFE report on round 6's bytes, not on these" | MB1:80 | UNIT-ONLY |
| A15 | second run-time report required | unset | STG:77 `${MAKER_R7:?MAKER_R7 required}`; J6:124 `${MAKER_R13:?MAKER_R13 required: maker 4956s round-13 report, as the hand saved it}` | STG J6 | VARIANT |
| A16 | second report pinned by name or path | wrong path | STG:81 "REFUSE: MAKER_R7 is not a maker-5100 STAGING-1 report path: $MAKER_R7"; STG:88 "REFUSE: MAKER_R7 must be the maker-round-7 report the texts name (the round-7 cut): $R7"; J6:125 "REFUSE: MAKER_R13 is not exchange/session-2026-10-11-claude/journeys/M-J6-4956-round13-report.md" | STG J6 | VARIANT |
| A17 | second report exists in H | missing | "REFUSE: no such report in the hand's checkout: $MAKER_R7" (J6: `$MAKER_R13`) | STG:82 J6:126 | GENERIC |
| A18 | second report is no fixed row | name collides | "REFUSE: $R7 would overwrite a carried file" | STG:89 | UNIT-ONLY |
| A19 | no ANCHOR input | ANCHOR is set | STG:72 "REFUSE: this window takes no ANCHOR input; the assertion's literal must equal the measured count"; MB1:68 "…; MB-1 adds no migration and moves no anchor"; APL:112 "REFUSE: there is no ANCHOR input; the ALWAYS count is measured (door 5075's A2)" | STG MB1 APL | VARIANT |
| A20 | SKIP_LEDGER only in a dry run | set without DRY_RUN | MB1:69 "REFUSE: SKIP_LEDGER is admitted only with DRY_RUN"; APL:111 "REFUSE: SKIP_LEDGER is a dry-run switch only" | MB1 APL | GENERIC |
| A21 | H_DRY only in a dry run | set without DRY_RUN | "REFUSE: H_DRY is a dry-run switch only". EM1:30 reads H_DRY only under DRY_RUN but has no refusal, so a real EM-1 run silently ignores it | J6:42 REG:38 LOG:37 A10:84 | GENERIC |

### B. The hand's checkout and pins (9 rows)

| ID | check | refusal string | carried by | class |
|---|---|---|---|---|
| B1 | fixed row present in H | "REFUSE: a carried record is missing from the hand's checkout: $src". In STG, MB1, EM1 and A10 a missing file instead fails `shasum` under `set -e`, with no REFUSE line | APL:124 J6:137 REG:92 LOG:97 | GENERIC |
| B2 | fixed row at its pinned sha256 | "REFUSE: $src in the hand's checkout is not the pinned bytes" (MB1:89: "REFUSE: $src is not the pinned bytes") | STG:91 MB1:89 APL:125 EM1:113 J6:138 REG:93 LOG:98 A10:101 | GENERIC |
| B3 | fixed row ends with its pinned last line | APL:126 J6:139 REG:94 LOG:99: "REFUSE: $src does not end with its pinned last line". MB1:90 EM1:114 A10:102: "REFUSE: $src does not end $last", with `-` exempting maker rows. LOG compares the last non-empty line. STG has no last-line column at all | 7 windows (all but STG) | VARIANT |
| B4 | CARRY_FIXED row count | "REFUSE: CARRY_FIXED is not 42 rows" (APL:107); 48 (J6:115); 11 (REG:76); 12 (LOG:75) | APL J6 REG LOG | VARIANT |
| B5 | originals of redacted copies pinned | "REFUSE: the original $src is not the bytes its labelled copy names" | MB1:92-94 | UNIT-ONLY |
| B6 | package files exist | "REFUSE: missing $f" | STG:96 MB1:96 APL:129 EM1:117 J6:142 REG:97 LOG:102 A10:105 | GENERIC |
| B7 | resolver pinned | "REFUSE: the resolver is not the pinned bytes" | STG:101 MB1:101 APL:134 EM1:122 J6:147 REG:102 LOG:107 A10:110 | GENERIC |
| B8 | extra package file pinned | MB1:102 "REFUSE: the packaged ledger is not the pinned bytes"; EM1:123 "REFUSE: the register's landing note is not the pinned bytes"; REG:103 "REFUSE: the resolver's headings file is not the pinned bytes" | MB1 EM1 REG | VARIANT |
| B9 | cited state-file line in H opens as cited | "REFUSE: $X/STATE-2026-10-11.md:1332 does not open FOLD-ROLE-1 as cited" | STG:94 | UNIT-ONLY |

### C. Base shape (14 rows)

| ID | check | refusal string | carried by | class |
|---|---|---|---|---|
| C1 | on main | "REFUSE: not on main" | STG:115 MB1:116 APL:148 EM1:86 J6:161 REG:117 LOG:121 A10:124 | GENERIC |
| C2 | HEAD equals EXPECT_BASE | "REFUSE: HEAD $(git rev-parse --short=9 HEAD) != $EXPECT_BASE" | STG:116 MB1:117 APL:149 EM1:87 J6:162 REG:118 LOG:122 A10:125 | GENERIC |
| C3 | remote main equals EXPECT_BASE (`git ls-remote`) | "REFUSE: the remote's main is not $EXPECT_BASE" | STG:132 MB1:134 APL:167 EM1:136 J6:180 REG:136 LOG:142 A10:142 | GENERIC |
| C4 | tree clean | "REFUSE: tree dirty" | STG:133 MB1:135 APL:168 EM1:137 J6:181 REG:137 LOG:143 A10:143 | GENERIC |
| C5 | no MERGE_HEAD | "REFUSE: a merge is already in progress" | STG:134 MB1:136 APL:169 EM1:138 J6:182 REG:138 LOG:144 A10:144 | GENERIC |
| C6 | no open pull request (`gh pr list`) | "REFUSE: a PR is open". EM1 refuses only on real runs (EM1:139-144) | STG:135 MB1:199 APL:170 EM1:143 J6:183 REG:139 LOG:145 A10:192 | GENERIC |
| C7 | tip present | "REFUSE: the tip $TIP is not in this clone" | STG:137 MB1:138 APL:172 EM1:146 J6:185 REG:141 LOG:156 A10:146 | GENERIC |
| C8 | branch refs equal the tip | "REFUSE: $r is <sha9>, not the tip" | STG:139 MB1:140 APL:175 EM1:148 J6:188 REG:144 LOG:158 A10:148 | GENERIC |
| C9 | the unit's base is an ancestor of main | "REFUSE: the branch's base $BASE0 is not an ancestor of main" (APL:177 "the unit's base"; J6:190 "the base"; REG:146 "REG-1's base") | STG:141 MB1:142 APL:177 EM1:150 J6:190 REG:146 LOG:160 A10:150 | GENERIC |
| C10 | tip not already on main | "REFUSE: the tip is already on main" | STG:142 MB1:143 APL:179 EM1:152 J6:192 REG:149 LOG:161 A10:151 | GENERIC |
| C11 | merge base of main and tip equals the unit's base | "REFUSE: the merge base of main and the tip is not $BASE0" | EM1:151 REG:148 LOG:162 | GENERIC |
| C12 | predecessor tip (or base commit) present | APL:173 "REFUSE: MB-1's tip $MB1 is not in this clone"; J6:186 "REFUSE: EM-1's tip $EM1 is not in this clone"; REG:142 "REFUSE: REG-1's base $BASE0 is not in this clone" | APL J6 REG | VARIANT |
| C13 | predecessor tip (or base) in the tip's history | APL:178 "REFUSE: MB-1's tip is not in the appeals' history"; J6:191 "REFUSE: EM-1's tip is not in J6's history"; REG:147 "REFUSE: REG-1's base is not in the tip's history" | APL J6 REG | VARIANT |
| C14 | fix_plan and the log untouched before the window | "REFUSE: fix_plan.md or the log was touched before the window" | STG:174 MB1:198 APL:249 EM1:189 J6:269 REG:196 LOG:230 A10:191 | GENERIC |

### D. Remote anchoring (7 rows, all GENERIC)

The anchor regex is identical in all 8: `^(https://github\.com/|git@github\.com:)librationhq/platform(\.git)?$` (STG:121 MB1:49 APL:151 EM1:50 J6:164 REG:120 LOG:128 A10:47).

| ID | check | refusal string | carried by |
|---|---|---|---|
| D1 | configured origin URL is exactly one | "REFUSE: origin has no URL or more than one". MB1:119 combines D1 and D2: "REFUSE: origin's configured URL is not exactly one GitHub remote: …" | MB1:119 APL:152 J6:165 REG:121 LOG:129 |
| D2 | configured URL anchored (read with `git config`, not insteadOf-expanded) | "REFUSE: origin is not the GitHub remote: $ORIGIN_URL" | STG:123 MB1:119 APL:154 J6:167 REG:123 LOG:131 |
| D3 | insteadOf-expanded fetch URL anchored on real runs | APL:157 J6:170 REG:126 LOG:134: "REFUSE: git rewrites origin to $EFFECTIVE_URL (a url.<base>.insteadOf), which is not the GitHub remote". MB1:126: "REFUSE: origin's fetch URL is not the GitHub remote (an insteadOf rewrite): $FETCH_URL". EM1:93 and A10:131: "REFUSE: origin is not the GitHub remote: $ORIGIN_URL" (their ORIGIN_URL is `get-url`, already expanded). STG has no such refusal (finding 2) | MB1 APL EM1 J6 REG LOG A10 |
| D4 | every configured `remote.origin.pushurl` anchored | "REFUSE: a configured push URL of origin is not the GitHub remote: $u" | STG:128 MB1:130 |
| D5 | no `url.*.pushinsteadof` rule | "REFUSE: a pushInsteadOf rule would send the gate's push elsewhere" | STG:129 MB1:131 |
| D6 | push URL(s) equal the fetch URL | "REFUSE: origin's push URL(s) $PUSH_URLS are not its fetch URL $FETCH_URL" | STG:131 MB1:133 |
| D7 | every expanded push URL anchored, on real runs | "REFUSE: a push URL of origin is not the GitHub remote: …" | APL:164 EM1:100 J6:177 REG:133 LOG:139 A10:140 |

### E. Sealed set and §22 (8 rows)

| ID | check | refusal string | carried by | class |
|---|---|---|---|---|
| E1 | no sealed path staged (SEALED read by ast from the merged tree's tools/session.py) | "a sealed path is staged: …" | MB1:264 APL:337 J6:362 REG:287 (absent from STG, EM1, A10) | GENERIC |
| E2 | SEALED is the twelve | "REFUSE: tools/session.py's SEALED is not the twelve paths" | LOG:171 | UNIT-ONLY |
| E3 | main moved no sealed path since the unit's base | "REFUSE: main moved a sealed path since $BASE0, so the unit's seal must be re-derived first: …" | LOG:173 | UNIT-ONLY |
| E4 | the tip moves exactly the declared sealed paths | "REFUSE: the tip's sealed paths are not the five" | LOG:174 | UNIT-ONLY |
| E5 | staged sealed paths equal the admitted set | "the staged sealed paths are …, not the five the basis admits" | LOG:312 | UNIT-ONLY |
| E6 | check_pins.py exits 0 on the merged tree | "REFUSE: evals/check_pins.py refuses the merged tree:" | LOG:254 | UNIT-ONLY |
| E7 | check_pins.py prints the exact line `• §22 seal: ✓ intact (5 blocks)` | "REFUSE: check_pins.py did not print the §22 seal intact" | LOG:255 | UNIT-ONLY |
| E8 | the §22 manifest sha and `CANON_SECTION22_SHA256` both equal the unit's pin | "REFUSE: the merged tree's §22 manifest and seal are not the unit's <pin16>: …" | LOG:257 | UNIT-ONLY |

### F. Rule 36 cites (3 rows)

| ID | check | refusal string | carried by | class |
|---|---|---|---|---|
| F1 | RULINGS_2026-10-13.md on main at its pin (the same `475970897b525c61…` in all 8) | "REFUSE: exchange/RULINGS_2026-10-13.md is not on main at its pinned bytes (rule 36)" | STG:149 MB1:173 APL:191 EM1:165 J6:241 REG:173 LOG:206 A10:164 | GENERIC |
| F2 | each `(file, line, opening)` in CITES opens as cited at HEAD | "REFUSE: {f}:{n} does not open {want!r}". CITES table rows (awk count): STG 12, MB1 12, APL 22, EM1 14, J6 18, REG 13, LOG 14, A10 17 | STG:168 MB1:192 APL:220 EM1:186 J6:266 REG:193 LOG:227 A10:188 | GENERIC |
| F3 | quoted ruling words present in the cited line | STG:171 "REFUSE: ruling 262's line does not carry {need!r}"; MB1:195 "REFUSE: ruling 144's selected option does not carry the quoted sentence once" | STG MB1 | VARIANT |

### G. Turn and dependency guards (13 rows)

| ID | check | refusal string | carried by | class |
|---|---|---|---|---|
| G1 | main's last migration is N | e.g. STG:144 "REFUSE: main's last migration is not 0130, so 0131 is not this landing's number". N per window: STG 0130, MB1:147 0131, APL:183 0131, EM1:162 0132, J6:197 0132, REG:154 0132, LOG:180 0133, A10:155 0129 | all 8 | VARIANT |
| G2 | the new migration file absent on main | "REFUSE: main already holds $NEW_MIG" | REG:155 | UNIT-ONLY |
| G3 | no register entry N on main | "REFUSE: main already holds a register entry 34" (STG:146). Others: MB1:164 "main's register already holds an entry 35"; APL:187 (36); EM1:160 (37); J6:233-234 (38); REG:165-166 (39); LOG:198-199 (40); A10:157 (33). The match pattern itself varies: `^## 34[ (]`, `^## 36[ (·]`, `^## 37[ (·a-z]`, `startswith("## 38") and l[5:6] in " (·"`, `startswith("## 35")` | all 8 | VARIANT |
| G4 | predecessors' register headings stand once on main | MB1:161 "main's register holds {name}'s entry heading {n} times, not once: MB-1 lands after AC-10 and STAGING-1"; APL:186 "REFUSE: main's register does not hold STAGING-1's entry heading once" (with MB-1's addition checked at APL:244/246); EM1:157 (MB-1's 32a–32e) and EM1:159 ("REFUSE: main does not hold the appeals' register entries (read as entry 36), so this is not EM-1's turn"); J6:227 (EM-1's three headings and landing note); REG:161 (J6's 25 headings, from headings-5103.json); LOG:192 (REG-1's heading as a literal) | MB1 APL EM1 J6 REG LOG | VARIANT |
| G5 | the unit's own register lines absent on main | MB1:163, EM1:161 ("REFUSE: main already holds EM-1's register entries"), J6:232, REG:164, LOG:197 | MB1 EM1 J6 REG LOG | VARIANT |
| G6 | a later or held unit's entries or records absent | A10:158 "REFUSE: main already holds MB-1's register entries (## 32a): AC-10 lands before MB-1"; A10:160 "REFUSE: main already holds R-1's records (exchange/CODEX-CLAUDE-CLOSEOUT-2026-10-11.md): the texts say R-1 is held"; A10:161 "REFUSE: main already holds evidence/doors/mb-1-2026-10-12/: AC-10 lands before MB-1" | A10 | UNIT-ONLY |
| G7 | the unit's evidence directories absent on main | "REFUSE: main already holds $ED or $EM" (STG:147 MB1:148 APL:188 A10:162). EM1:163 "REFUSE: main already holds EM-1's records" (also checks the 2026-10-01 directories). J6:237 REG:169 LOG:202 "REFUSE: main already holds an evidence directory for <unit>" (a prefix grep) | all 8 | VARIANT |
| G8 | predecessor's banner directly under the Now anchor | MB1:167 "REFUSE: STAGING-1's banner is not directly under the Now anchor: MB-1 lands directly after STAGING-1", plus the assert at MB1:314. **This literal has gone stale (finding 1)** | MB1 | UNIT-ONLY |
| G9 | main's state file predates the cited line | STG:120 "REFUSE: main's STATE-2026-10-11.md now carries FOLD-ROLE-1; the message's 'predates the line' would be false"; J6:214 "REFUSE: main's copy of the state file reaches the cited lines ($STATE_LINES lines; the texts cite :1729)" | STG J6 | VARIANT |
| G10 | provisional settings are PS-1..PS-105, contiguous | "REFUSE: main's provisional settings are not PS-1..PS-105 (…): AC-10's PS-104/PS-105 have not landed or PS-106 is taken, so this is not J6's turn" | J6:207 | UNIT-ONLY |
| G11 | main's capability ledger is the one MB-1's rows were drafted on | "REFUSE: main's capability ledger is not the one MB-1's rows were drafted on" | MB1:171 | UNIT-ONLY |
| G12 | predecessor's ledger rows on the base | APL:244 "REFUSE: MB-1's ledger rows are not on this base (…)"; APL:246 "REFUSE: MB-1's register lines stand $MB1_N times in main's register" | APL | UNIT-ONLY |
| G13 | the tip leaves the stranger-source contract, the capability ledger (and REG-1 the settings) alone | J6:239 LOG:204 "REFUSE: the tip changes the stranger-source contract or the capability ledger"; REG:171 "…, the capability ledger or the provisional settings" | J6 REG LOG | VARIANT |

### H. The merge and the resolver (32 rows)

| ID | check | refusal string | carried by | class |
|---|---|---|---|---|
| H1 | the merge exits 1 | STG:185 and A10:203 "REFUSE: the merge exited $rc, not 1 (the three conflicts the probe met)"; MB1:212 "(the two conflicts the stand-in met)"; EM1:200 "(the five …)"; REG:209 "(the stand-in's four conflicts)"; LOG:241 "(the stand-in's two conflicts)"; APL:261 "REFUSE: git merge-tree exited $rc, not 1 (the map and the contract always conflict)"; J6:281 "…(the stand-in's four conflicts)" | all 8 | VARIANT |
| H2 | merge-tree printed a tree | "REFUSE: git merge-tree printed no tree" | APL:263 J6:283 | GENERIC |
| H3 | conflicted set as expected | STG:186 and A10:204 "REFUSE: the conflicted set is not the three files:"; MB1:213 "…not the map and the register:"; APL:264 "…neither the three files nor the map and the contract:"; EM1:201 "…not the five files:"; J6:284 and REG:211 "…neither the four files nor the three without the register:"; LOG:245 "…not within the map and the register:" | all 8 | VARIANT |
| H4 | conflict hunk counts per file | "REFUSE: $1 has N conflict hunks, not $2 (the probe's shape)" ("the stand-in's shape" in MB1 and EM1) | STG:188 MB1:215 EM1:203 A10:206 | VARIANT |
| H5 | resolver run; its own refusals in §2 | runs under `set -e`; arguments differ: STG and A10 pass `<clone>` only; MB1 APL J6 REG LOG pass `W MB TIP`; EM1 also passes NOTE | STG:191 MB1:217 APL:267 EM1:205 J6:287 REG:213 LOG:248 A10:208 | VARIANT |
| H6 | `archmap --check` byte-equal | "REFUSE: archmap --check is not byte-equal after regeneration" | STG:194 MB1:219 APL:269 EM1:207 J6:289 REG:217 LOG:250 A10:211 | GENERIC |
| H7 | merge quit, no merge state left | "REFUSE: the merge did not quit" (STG:196 MB1:223 EM1:209 REG:219 A10:213); "REFUSE: a merge state exists" (APL:270 J6:290 LOG:252) | all 8 | GENERIC |
| H8 | resolver's written bytes pinned | EM1:211 "REFUSE: the resolver wrote $1 at <sha16>, not the pinned bytes the round-5 doors read" (three files); J6:291 (handoff.py); REG:221 (migration 0133) | EM1 J6 REG | VARIANT |
| H9 | re-keyed old migration gone | REG:220 "REFUSE: $OLD_MIG is still on disk"; REG:268 "{OLD} is still in the index" | REG | UNIT-ONLY |
| H10 | branch-side file is the tip's blob on disk | "{p} on disk is not the tip's blob" | STG:236 MB1:249 APL:321 EM1:254 J6:346 REG:267 LOG:296 A10:256 | GENERIC |
| H11 | branch-side file is the tip's blob in the index | "{p} in the index is not the tip's blob" | STG:237 MB1:250 APL:320 EM1:255 J6:345 REG:266 LOG:295 A10:257 | GENERIC |
| H12 | deletion policy | STG:233 "{p} is deleted at the tip; this unit deletes nothing"; MB1:248 "…; this landing names no deletion"; APL:323 and A10:260 "{p}, deleted at the tip, is present" (deletions admitted if absent). In J6, REG and LOG a deleted path falls to H11 | STG MB1 APL A10 | VARIANT |
| H13 | a both-sided clean merge carries the branch's patch (three methods) | STG:240,242, ordered +/- lines: "{p}: main changed it too, and the merged change over HEAD is not the branch's change over …". APL:315-317 and J6:340-342, multisets both ways: "{p}: the clean merge does not carry both sides' patches line for line". EM1:250-251, `git patch-id`: "{p} does not carry exactly the branch's patch over main's file". REG:272 (apply_harness, multiset) | STG APL EM1 J6 REG | VARIANT |
| H14 | branch-side file count | MB1:241 30; EM1:243 28; J6:332 11; REG:261 10; LOG:291 12 | MB1 EM1 J6 REG LOG | VARIANT |
| H15 | both-sides file set as expected | STG:228 and A10:251 "the three are not all branch-side files"; APL:307 "the three are not all changed on both sides"; J6:331 "the four are not all changed on both sides"; EM1:245 "the files main changed too are not the nine the package was cut for: …"; REG:260 "…are not the four: …"; LOG:290 "the files both sides changed are …, not the map and the register" | 7 windows (all but MB1) | VARIANT |
| H16 | no conflict marker left | "a conflict marker is left in {f}" | STG:251 MB1:266 APL:334 EM1:264 J6:359 REG:284 LOG:309 A10:270 | GENERIC |
| H17 | contract, ledger (and settings) are main's after the merge | "{p} is not main's after the merge" | J6:350 REG:275 LOG:300 | VARIANT |
| H18 | contract working tree equals the index | "{SRC}: the working tree differs from the index" | MB1:252 | UNIT-ONLY |
| H19 | register base is a prefix of the sides | "the base's register is not a prefix of both sides'" (APL:342: "the merge base's register is not a prefix of the tip's") | STG:256 APL:342 EM1:269 A10:275 | GENERIC |
| H20 | merged register is HEAD's whole plus the addition | STG:257-258 and A10:276-277: "HEAD's register is not a byte-prefix of the merged one" / "the merged register's tail is not the branch's entry, byte for byte". APL:343-344. EM1:270-271: "…tail is not the branch's addition and the landing note, byte for byte". MB1:270: "the merged register is not HEAD's, then the branch's addition, once". J6:367 and REG:292: "{f} is not HEAD's file whole, then the tip's addition, byte for byte" (J6 applies it to PROVISIONAL_SETTINGS.md too). LOG:316 | all 8 | GENERIC |
| H21 | named headings stand once in the merged register | APL:347 (MB-1's lines and its five headings); J6:372 "J6's register headings do not stand once each in the merged register" | APL J6 | VARIANT |
| H22 | migrations contiguous | "the merged migrations are not contiguous" (STG:267 APL:358 A10:286); J6:377 "…to 0132"; REG:297 "…to 0133"; LOG:320 "…to {LAST}" | STG APL J6 REG LOG A10 | VARIANT |
| H23 | the last migration is the unit's file | "the last migration is {migs[-1]}" | STG:268 APL:359 A10:287 | VARIANT |
| H24 | exactly one ALWAYS assertion | "test_migrations.py holds {n} ALWAYS anchor assertions, not one" | STG:263 APL:354 A10:282 | GENERIC |
| H25 | anchor literal equals the measured corpus count | STG:270 "the ALWAYS anchor: the assertion says {v}, the tree's own stripper counts {m}"; A10:289 "…the assertion's literal {v} is not the measured {m}"; APL:363 "…assertion {v}, measured {m}, main's corpus {h}: all three must agree"; REG:302 "test_migrations.py does not assert the merged corpus's anchors ({alw}, {rls})" | STG APL REG A10 | VARIANT |
| H26 | ALLOWED_WEAKENINGS keys | "ALLOWED_WEAKENINGS not found" / "ALLOWED_WEAKENINGS: duplicates …" | STG:277,279 A10:296,298 | VARIANT |
| H27 | L6: migration 0132 lawful with no key | APL:366 "L6 no longer reads ALLOWED_WEAKENINGS.get(version, [])"; APL:368 "L6: 0132's key …, its weakening spellings …" | APL | UNIT-ONLY |
| H28 | no migration staged | "a migration is staged" | MB1:261 | UNIT-ONLY |
| H29 | `check_source` passes (implicit exit) | no REFUSE string; `tools/stranger.py` raises | APL:372 J6:381 REG:306 LOG:323 | GENERIC |
| H30 | router POST count | "the merged router has {n} POST decorators, not 31" | EM1:276 | UNIT-ONLY |
| H31 | ledger rows as the texts say | MB1:275 "the ledger differs from main's on lines {diff}, not 113, 114, 222, 230 and 238"; :277 "the ledger's counts are not AMBER 60 → 61 and RED 63 → 62"; :279; :281; :282 | MB1 | UNIT-ONLY |
| H32 | test_capability_ledger green on the merged tree | "REFUSE: test_capability_ledger is red on the merged tree: $LEDGER_LINES". Run in a checkout-index copy with the walled paths excluded (MB1:300, APL:390) | MB1:304 APL:399 | GENERIC |

### I. The carry (12 rows)

| ID | check | refusal string | carried by | class |
|---|---|---|---|---|
| I1 | carried fixed rows cmp-equal to H | "REFUSE: the carried $(basename "$src") is not byte-equal to the hand's" (MB1:230: "…to its source") | STG:214 MB1:230 APL:287 EM1:229 J6:310 REG:239 LOG:275 A10:236 | GENERIC |
| I2 | carried banner-door report cmp-equal | "REFUSE: the carried banner door's report is not byte-equal to the hand's" (STG:215 and MB1:232 combine it with other files; A10:237 says "banner-door report") | all 8 | GENERIC |
| I3 | carried second report cmp-equal | STG:215 "REFUSE: the carried banner-door or round-7 report is not byte-equal to the hand's"; J6:312 "REFUSE: the carried round-13 report is not byte-equal to the hand's" | STG J6 | GENERIC |
| I4 | carried banner-door report ends SAFE after the copy | "REFUSE: the carried banner-door report does not end SAFE" | A10:238 | UNIT-ONLY |
| I5 | README fill: placeholder exactly once | "{ph} is not exactly once in {src}" (A10:227: "…in the doors README") | STG:209 APL:282 EM1:224 J6:305 REG:234 LOG:270 A10:227 | GENERIC |
| I6 | README fill: no placeholder left | "a placeholder is left in {dst}" | STG:211 APL:284 EM1:226 J6:307 REG:236 LOG:272 | GENERIC |
| I7 | README fill maps back to its pin | A10:228 "the doors README already holds the banner door's basename or sha256/16"; A10:231 "the filled doors README does not map back to its pinned bytes" | A10 | UNIT-ONLY |
| I8 | carried README bytes equal their source | MB1:232 (combined refusal); A10:239 "REFUSE: a carried README is not its filled or pinned bytes" | MB1 A10 | GENERIC |
| I9 | carried record count (and directory split) | STG:245 "the carried records are {n} files, not 16: …"; MB1:254 "…not 12 (ten records and two READMEs)"; EM1:258 25; APL:327 45 (30 + 15); J6:353 52 (37 + 15); REG:278 14 (10 + 4); LOG:303 15 (9 + 6); A10:264 33 (25 + 8) | all 8 | VARIANT |
| I10 | staged set equals branch-side files plus records (plus extras) | "the staged set is not the branch-side files and the records: extra …, missing …" (MB1:257: "…not the branch's 30, the ledger and the 12 carried") | STG:248 MB1:257 APL:331 EM1:261 J6:356 REG:281 LOG:306 A10:267 | GENERIC |
| I11 | staged added/modified split | "the staged split is {A} added and {M} modified of {n}, not 33 and 10 of 43" | MB1:259 | UNIT-ONLY |
| I12 | working tree equals the index after staging | "the working tree differs from the index after staging" | STG:249 MB1:260 APL:332 EM1:262 J6:357 REG:282 LOG:307 A10:268 | GENERIC |

### J. Person-data guard (6 rows)

| ID | check | refusal string | carried by | class |
|---|---|---|---|---|
| J1 | `pii.non_fictional_pii` returns nothing for each carried file once the one trailer address is removed | "the person-data guard returns {net} for {p}" | STG:286 MB1:289 APL:380 EM1:283 J6:394 REG:319 LOG:333 A10:305 | GENERIC |
| J2 | raw result empty for the READMEs (MB1 also for the banner door's report) | "the person-data guard returns {raw} for {p}" | STG:287 MB1:290 APL:381 EM1:284 J6:395 REG:320 LOG:334 A10:306 | GENERIC |
| J3 | no receipt-shaped 43-character run | APL:383 "{p} holds {n} receipt-shaped string(s)"; J6:398 REG:323 LOG:337 "…that name nothing in the tree's code" (an identifier allowlist read from tracked *.py) | APL J6 REG LOG | VARIANT |
| J4 | no `^[0-9a-f]{64}  \S+$` line | "{p} holds a line check_landing would read as a digest claim" | APL:384 EM1:287 J6:399 REG:324 LOG:338 | GENERIC |
| J5 | person-data empty for the banner and the entry | assert "the person-data guard finds a kind in the banner or the entry" | STG:314 MB1:331 APL:427 EM1:317 J6:427 REG:352 LOG:366 A10:334 | GENERIC |
| J6 | no at-sign | STG:304 "an at-sign in the banner" plus the entry at :311; MB1:324,328; APL:425 J6:425 REG:350 LOG:364 "an @ in the banner or the entry". EM1:314 checks the entry only; A10 checks neither | 7 windows | GENERIC |

### T. The texts (15 rows)

| ID | check | refusal string | carried by | class |
|---|---|---|---|---|
| T1–T4 | banner, log entry, doors README and makers README each at its pin | "REFUSE: the banner is not the pinned bytes" / "…the log entry…" / "…the doors README…" / "…the makers README…" | all 8 (STG:97-100 MB1:97-100 APL:130-133 EM1:118-121 J6:143-146 REG:98-101 LOG:103-106 A10:106-109) | GENERIC ×4 |
| T5 | no `__[A-Z0-9_]*__` left in the entry or the message | "REFUSE: placeholder left in the entry or the message" (MB1:103 adds the READMEs; A10:111 adds the makers README) | STG:102 MB1:103 APL:135 EM1:124 J6:148 REG:104 LOG:108 A10:111 | GENERIC |
| T6 | doors README placeholders are exactly the two | "REFUSE: the doors README's placeholders are not __BANNER_NAME__ and __BANNER_SHA16__, once each" | A10:112 | UNIT-ONLY |
| T7 | the message names each fill once | "REFUSE: the message names {want!r} {n} times, not once". Fills: STG 3 (the base sentence, the banner-door path, the round-7 name); MB1 APL J6 REG LOG 2; EM1 A10 1 | STG:109 MB1:110 APL:142 EM1:131 J6:155 REG:111 LOG:115 A10:118 | GENERIC |
| T8 | the message equals its pin once the fills are mapped back to placeholders | "REFUSE: the message differs from the pinned bytes beyond its <three\|two\|one> fill(s)" (A10:120: "…beyond its base sha") | STG:111 MB1:112 APL:144 EM1:133 J6:157 REG:113 LOG:117 A10:120 | GENERIC |
| T9 | banner head literal | assert "banner head" | STG:299 MB1:316 APL:411-412 EM1:302 J6:411-412 REG:336-337 LOG:350-351 A10:320 | VARIANT |
| T10 | banner not already present (a probe phrase searched in fix_plan with `"\n> "` replaced by a space) | assert "banner already present" | STG:300 MB1:317 APL:413 EM1:303 J6:413 REG:338 LOG:352 A10:321 | VARIANT |
| T11 | one `__BANNER_DOOR__`, and its fill not already in the text | assert "one __BANNER_DOOR__, and its fill not already in the text" (EM1:305 in loop form) | all 8 | GENERIC |
| T12 | no placeholder after the fill | assert "a placeholder is left" | all 8 | GENERIC |
| T13 | wrap and opener rule | assert "banner lines that break the wrap rule: {bad}" (rule text in §5) | STG:306-307 MB1:322-323 APL:418-419 EM1:309-310 J6:418-419 REG:343-344 LOG:357-358 A10:326-327 | VARIANT |
| T14 | the declared basis parses | "REFUSE: check_landing.py --message reads no basis in the message" | LOG:124 | UNIT-ONLY |
| T15 | the basis opens with the founder's dated word | "REFUSE: the message's basis does not open with the founder's dated word of ruling 274: …" | LOG:125 | UNIT-ONLY |

### W. The write (7 rows, all GENERIC, all 8 windows)

| ID | check | refusal string | where |
|---|---|---|---|
| W1 | `"## Now (top unchecked item = next pass's work)\n\n"` appears exactly once | assert "Now anchor" | STG:297 MB1:313 APL:409 EM1:300 J6:409 REG:334 LOG:348 A10:318 |
| W2 | the banner is an insertion only | assert "insertion only" | STG:309 MB1:326 APL:421 EM1:312 J6:421 REG:346 LOG:360 A10:329 |
| W3 | the entry opens `"\n## "`, holds exactly 6 newlines, and the log ends in `"\n"` | assert "the entry is six lines and appends after a blank line" (STG, MB1 and EM1 add a no-@ clause) | STG:311 MB1:328 APL:423 EM1:314 J6:423 REG:348 LOG:362 A10:331 |
| W4 | the entry is not already in the log | assert "the entry is already in the log" | STG:312 MB1:329 APL:424 EM1:315 J6:424 REG:349 LOG:363 A10:332 |
| W5 | the log is appended only | assert "append only" | STG:315 MB1:332 APL:428 EM1:318 J6:428 REG:353 LOG:367 A10:335 |
| W6 | numstat deletions of fix_plan.md plus the log equal 0 | "REFUSE: a line was removed; discard the clone's edits" | STG:327 MB1:339 APL:440 EM1:325 J6:440 REG:365 LOG:379 A10:342 |
| W7 | porcelain equals the staged name-status plus ` M fix_plan.md` and ` M session/HANDOFF_LOG.md` | "REFUSE: the residue is not the staged files and the two edits" | STG:329 MB1:341 APL:442 EM1:327 J6:442 REG:367 LOG:381 A10:344 |

### X. Anything else (1 row)

| ID | check | refusal string | where | class |
|---|---|---|---|---|
| X1 | bcrypt 5.0.0 in the gate's python3 (asked with `-P`) | "REFUSE: this python3 does not import bcrypt 5.0.0, so the gate's oracle would fail on import; install bcrypt==5.0.0 in it (ruling 270's pin) and record that before the gate". Real runs only; a dry run prints | LOG:152 | UNIT-ONLY |

### Behaviour differences that are not refusals but bind the engine

**Two dry-run designs.**
- STG, APL, J6, REG and LOG exit before writing fix_plan and print "Would insert…" (STG:316-320).
- MB1, EM1 and A10 write the banner and the entry into the temporary clone and read them back there (MB1:337-346, EM1:323-333, A10:340-350).

**What DRY_RUN downgrades to a printed line:**
- EM1: the origin, the push URLs and `gh pr list` (EM1:90-101, 139-144).
- A10: the origin and the push URLs (A10:128-141).
- APL, J6, REG and LOG: only the expanded fetch and push URL mismatch.
- MB1: the fetch rewrite (MB1:121-127) and the banner-door name (MB1:82-85).
- LOG: bcrypt.

**Two merge mechanics.**
- A plain `git merge --no-ff --no-commit <tip>` then `git merge --quit`: STG, MB1, EM1, REG, LOG, A10.
- `git merge-tree --write-tree --merge-base=<predecessor's doored tip> HEAD <tip>` then `git read-tree -m -u HEAD <tree>`: APL:260-266 and J6:280-286. They need it because the predecessor landed squashed, so its doored tip is not an ancestor of main.

**Resolver refusal prefix.**
- "REFUSE (resolver): " in MB1, APL, EM1, J6 and REG.
- "REFUSE: " in STG, A10 and LOG.

## 2. THE RESOLVERS

Eight files: the seven of the brief plus AC-10's. Each is pinned by its window (8 of 8 sha256 match).

**`5100/land/resolve_5100.py`** — STAGING-1, 69 lines; takes `<clone>`.
- Register: hunk concatenation, ours + `"\n"` + theirs (`:44-45`), with no assertion in the resolver. The window asserts afterwards that HEAD is a byte-prefix and the tail is the branch entry (STG:252-259).
- test_migrations.py has four hunks (`:48-65`):
  - hunks 1 and 2: ours + theirs;
  - hunk 3: ours + `"\n"` + theirs;
  - hunk 4: main's ALWAYS `assertEqual` head is dropped, which must match `ANCHOR_HEAD` exactly once (`:57-62`, two refusals); main's comment lines stay; the unit's assertion is kept.
- Map: untouched. The window regenerates it (STG:192).

**`5021/r6/resolve_5021.py`** — AC-10, 55 lines; takes `<clone>`.
- Register: `both(True)` (`:53`).
- Map: the `amap` Total-row rule (`:29-33`). It is overwritten when the window regenerates the map (A10:209), so it is dead code at landing.
- test_migrations.py: as STAGING-1, but with the head typed as a literal including `107` (`:42-44`), plus a refusal if any non-comment line of main's is kept above the anchor (`:48-49`).

**`mb1-land/round9/resolve_5092.py`** — MB-1, 132 lines; takes `W MB TIP`.
- Exactly two conflicted files (`:51-53`); no marker elsewhere unless HEAD or the tip carries one (`:54-64`).
- Register (`:67-90`):
  - one hunk, with nothing after it;
  - pre + ours equals HEAD's register;
  - theirs equals the tip's addition over the merge base, up to its joining blank line;
  - the addition's headings are 32a–32e in order;
  - the result is `rh + x`, with the addition and each heading standing once.
- Map (`:93-108`): HEAD's side, then regenerated by the tree's own archmap.py. Every dropped line must be a count or Total line, and every migration row must be kept.
- Contract `tools/stranger_sources.json`, which merges clean (`:111-132`):
  - its non-file fields are HEAD's, and the tip moved none of them;
  - the bound keys are equal everywhere;
  - a key moved by both sides refuses;
  - the moved sets must equal `FROM_TIP` = journey 1 and `FROM_HEAD` = journeys 3 and 4 (`:26-27`);
  - each digest is taken from the side that moved it.

**`4976/land/resolve_4976_r15.py`** — the appeals, 179 lines; takes `W MB TIP`.
- No conflict outside the three files (`:58-73`).
- Register in both shapes, a hunk or a clean merge (`:81-113`). The result is `rh + x`, and MB-1's addition (hard-coded `MB1_BASE`/`MB1_TIP` at `:26-27`) must stand once with its five `## 32` headings.
- Map: MB-1's rule (`:116-133`).
- Contract, conflicted (`:136-179`): line by line from the mover. A key both sides moved to the same value is kept (`:158-161`). **This differs from MB-1's rule, which refuses any key both sides moved.**

**`5072/land/resolve_5072.py`** — EM-1, 259 lines; takes `W MB TIP NOTE`.
- `hunks(p, n)` asserts exact hunk counts.
- Register: `rh + x +` a pinned landing note (`:80-100`). This is the only resolver that writes a register text no branch carries.
- Map: regenerated; the only lines it may drop are count lines, including "routes"; HEAD's route rows and the tip's added rows must stay (`:103-126`).
- console_api.py: literal hunk texts (`API_HUNKS`) and literal resolutions (`API_RES`), a word-preservation check, 31 POST decorators and "THIRTY-ONE" twice (`:129-183`).
- Journey 1 docstring: each bullet comes from the side that moved it, and the expected sides are pinned (`:186-226`).
- Contract: journey 1's digest is re-bound to the merged file. `check_source` must first refuse with an exact message, then print "PASS: 14 files, required_ids 6" (`:229-259`).

**`4956/land/resolve_4956.py`** — J6, 195 lines; takes `W MB TIP`.
- No conflict outside the four files (`:54-69`).
- `appended(p)` handles the register and PROVISIONAL_SETTINGS.md (`:73-118`): both shapes, result `rh + x`; J6's entry heading is a typed prefix (`:107`); EM-1's three headings must stand once (`:112-116`).
- handoff.py: literal hunk texts H1–H4 and composed outputs (`H2_OUT`, `H3_OUT`); pass 1c must come before 1d; each side's block must stand once (`:121-171`).
- Map: regenerated, with count/Total-only drops; migration rows and the tip's added rows kept (`:174-195`).

**`5103/land/resolve_5103.py`** — REG-1, 267 lines; takes `W BASE TIP`, and reads `headings-5103.json` beside itself.
- Register: a faithful two-sided hunk (checked through context) or a clean merge; `rh + add`; J6's 25 headings and REG-1's 2 must stand once (`:109-133`).
- db/apply_harness.py (`:136-158`):
  - ours must be one whole top-level probe that main added after the base;
  - theirs must be REG-1's whole `probe_0129_operator_roles`;
  - they are joined with two blank lines;
  - each must be defined once and called once inside `main()`.
- test_migrations.py (`:161-229`):
  - the corpus counts are taken at base, HEAD and tip with sqltext;
  - each side's assertions must equal its own corpus;
  - the delta must be (1, 1);
  - the new anchors are main's plus the delta;
  - hunks are recognised by typed first lines ("Re-measured 2026-10-13 (maker 5103 …)");
  - dated notes are written with the typed date 2026-10-14 (`:186-198`).
- Map: HEAD's side; the window regenerates it (`:232-235`).
- Migration re-key (`:238-263`):
  - the next free number must be 0133;
  - the held files are named as literals (`:240-243`);
  - the old file must be the tip's blob, with its shape and self-record line as typed;
  - `NOTE_M` (typed text, including "round 3") is inserted;
  - the new file is written and the old one unlinked.
- A final marker sweep (`:266-267`).

**`5105/land/resolve_5105.py`** — LOGIN-LOG-1, 91 lines; takes `W BASE TIP`.
- The conflicted set must be a subset of {register, map} (`:29-31`).
- Register: faithful hunk or clean merge; `rh + add`; the entry heading and the round-2 note (typed prefixes, `:16-17`) must stand once (`:34-67`).
- Map: regenerated. Against main's map, exactly one line may be removed (the tests' count line) and two added (that count plus one, and the typed `ROW`, `:18`) (`:70-91`).

### Distinct strategies, and which units use them

1. **Register append** (HEAD's whole + the tip's addition over the merge base): all 8. Variants:
   - asserted only by the window afterwards: STG, A10;
   - hunk faithfulness asserted in the resolver: MB1, APL, EM1, J6, REG, LOG;
   - a clean merge admitted: APL, J6, REG, LOG;
   - a landing note appended: EM1;
   - headings-once checks: MB1, APL, J6, REG, LOG.
2. **Map regenerated by tools/archmap.py**: all 8.
   - Who does it: the window in STG, REG and A10; the resolver in MB1, APL, EM1, J6 and LOG. All 8 windows then run `--check`.
   - Drop audit:
     - count/Total-only drops with migration rows kept: MB1, APL, J6;
     - count-only drops with route rows kept: EM1;
     - an exact diff (one line removed, two added): LOG;
     - none: STG, REG, A10.
3. **ALWAYS anchor**:
   - take the unit's literal value and drop main's one head: STG, A10, with the window asserting the literal equals the measured count;
   - main's value plus the unit's delta, for both ALWAYS and RLS: REG;
   - unmoved: APL asserts literal = measured = main's; J6 and LOG check contiguity only.
4. **Second append-only file** (PROVISIONAL_SETTINGS.md): J6.
5. **Stranger-source contract**:
   - clean merge, key by key, moved sets pinned: MB1;
   - conflicted, line by line, alike moves kept: APL;
   - re-bound, then `check_source` must refuse and then pass: EM1;
   - must stay main's: the J6, REG and LOG windows.
6. **Bespoke literal hunk texts with written bytes pinned**: EM1 (console_api.py, journey 1), J6 (handoff.py).
7. **Function-block concatenation**: REG (apply_harness). STAGING-1's apply_harness merges clean, and its window checks the change line for line (STG:239-243).
8. **Migration re-key at landing**: REG, 0129 → 0133. STAGING-1's re-key was made on the branch in maker round 5.
9. **Merge mechanics**: a plain merge (STG MB1 EM1 REG LOG A10) or merge-tree over the predecessor's tip (APL J6), as listed under §1's behaviour differences.

## 3. THE GATE AND AFTER

### Before the gate

`docker info > /dev/null && echo "daemon up" || open -a Docker` (THE_HANDOFF:1057-1059).

### The invocation

- **Every window's READY line:** "gate: in the background, with the clone $D as the working directory (§4.3): scripts/land.sh $LANDMSG > $L/land-capture-<unit>.txt 2>&1" (STG:331, MB1:348, APL:444, EM1:335, J6:444, REG:369, LOG:383 adding the bcrypt precondition, A10:352).
- **§4.3's form:** `nohup scripts/land.sh /ABS/PATH/land-msg-<name>.txt > /ABS/PATH/land-capture-<name>.txt 2>&1 &` (THE_HANDOFF:1066).
- **land.sh's usage** (land.sh:150-152): `scripts/land.sh <message-file>`, optionally with `FOUNDER_HELD='…'`.

### What land.sh does

Its stated order (land.sh:48-50): "READ THE DECLARED BASIS → derive → stage → BIND → NAME THE BRANCH → verify → BIND again → commit → push → open the pull request → STOP."

| step | what happens | where |
|---|---|---|
| §0a | the basis is read through `check_landing --message`, and must be `Landing-Basis:` in the last paragraph | :237; check_landing.py:13, 35 |
| §0 | the held list: names, never a pattern | :367 |
| §1 | the staging set is derived from the tree | :381 |
| §2 | that set is staged | :401 |
| §3 | the binding, printing "BINDING HOLDS" | :406-442 |
| §3b | the branch name is derived from the subject (`tr` slug, at most 60 characters); it refuses an empty name, `main`, or a collision | :446-470 |
| §4 | verify with the index locked: `npm --prefix web ci` (skipped under LAND_VERIFY), `npm --prefix web test`, `npm --prefix web run build`, `python3 evals/run_evals.py` | :505-537 |
| §5 | `git commit -F <msg>` on the branch | :556-575 |
| §6 | `git push -q -u origin <branch>`; `gh pr create --base main --head <branch> --title <subject> --body-file -` (the body is the commit's `%b`); then STOP. It warns if the branch was not current with origin/main | :577-613 |

- **A healthy capture** (THE_HANDOFF:1077) shows "RESULT: GREEN" (printed by `run_evals.py:328` as "== RESULT: GREEN ✅ =="), "BINDING HOLDS" exactly twice, and a `pull/<n>` line.

### CI check runs

- **§4.5** lists ten names (THE_HANDOFF:1189-1195).
- **The workflows define eleven:**
  - in ai-code-gates.yml: "shard ${{ matrix.shard }} of 6" ×6 (:41), "console witnesses (vitest)" (:121), "success-condition (the oracle)" (:146), "AI code review (advisory)" (:177);
  - in door.yml: "the deterministic checker" (:156) and "the door (libration-door)" (:175).
- **Corroboration:** STATE:1910 records eleven runs on #332.
- **Required:** "success-condition (the oracle)" and "the deterministic checker", with strict, linear history, admins enforced and 0 reviews. This is the hand's reading of the branch protection at 09:50 IST (STATE:1896); **I did not measure it.**
- **Gap:** §4.5's count of ten is stale against the workflows. The engine should derive the list from the workflows, not type it.

### The merge (§4.6)

The conditions, in order:
1. the records door returned SAFE;
2. ten runs, all `completed|success`, read through the raw API (§4.5);
3. `gh pr view <n> --json state,mergeStateStatus,reviews` reads OPEN and CLEAN, every review is by libration-door, and the latest is APPROVE.

Then:
```
gh pr merge <n> --squash --delete-branch
git checkout main
git pull --ff-only
```
Never `--admin`, never `--auto` (THE_HANDOFF:1200-1228).

**Today's practice (STATE:1912):**
- The CI door's could-not-judge is recorded under ruling 28 ("A checker that cannot judge is recorded as could-not-judge and does not block, provided the oracle is green and at least two checkers that built none of it signed").
- The hand states that §4.6(2) and (3) yield where the door cannot read a diff over its 800,000-byte cap.
- After the merge, an explicit `git fetch origin main` in every landing clone.

### Ruling 13's three conditions

From RULINGS_2026-09-12.md:264-266: "A landing merges when the suite is green, a checker that did not build it has signed, and the landing declares its basis in its own commit."

### The records door's mandate (§4.7, THE_HANDOFF:1230-1290)

1. **Shape:** exactly the expected paths; fix_plan.md append-only (zero deletions, every base line present in order); one blockquote directly under the Now anchor.
2. **The doored files are the doored bytes:** each file's sha256 at the landed commit equals the code door's.
3. **Banner facts, sentence by sentence:** every count, ordinal, PR number, sha, byte count and date checked against its evidence; another door's refusal copied from that door's own text.
4. **Commit = PR:** the commit body equals the landing message, the PR body equals it modulo trailers, and the subject equals the title.
5. **Nothing of his:** no `-` line with ⌁ or ⚑; no `sheets/` or `exchange/founder-lane/` path; no blank filled.
6. **The capture:** one complete run, RESULT: GREEN, BINDING HOLDS twice, the PR number, and the index tree equal to `<commit>^{tree}`.
7. **The model that judged:** the meta line's served model and effort recorded, with whether the served model was the most capable available (`DOOR_MODEL`/`DOOR_EFFORT`, ruling 7 of 2026-09-10).
8. **The declared basis:** read as git trailers with `git interpret-trailers --parse` over the last paragraph. A founder basis is verified against his review, comment or dated ruling, or reported NOT ESTABLISHED. An unattended basis names its checker. A sealed path may move under founder, never under unattended.

## 4. THE TEXTS: DERIVABLE OR SUBSTANCE

### Method

**Unit.** One of: a heading, a list item, a table row, or one prose sentence.
- Quoted spans (`"…"`, `“…”`, backticks, `**…**`) are masked before splitting, so a quoted door heading never splits a sentence.
- A quoted span that itself ends in `."`, `.**"` or `.”` ends the unit when a capital follows.

**Manual corrections** to the mechanical split:
- J6's message: unit 41 is the tail of 40 and was merged into it.
- J6's doors README: unit 66 holds two sentences.
- STAGING-1's message: units 12 and 28 each hold two sentences.

**Classes.**
- **S (SUBSTANCE):** what the unit is and why, in the hand's or the unit's own words. A quoted docstring opening counts as the unit's own words.
- **M (mixed):** a substance clause beside derivable figures. M is counted as SUBSTANCE.
- **DM:** derivable, but only given a decision field in the manifest (advisory dispositions, the Landing-Basis choice). Counted as DERIVABLE.
- **D:** everything else. That is: counts, shas, dates, path lists, carry sentences, signing rows, quoted door headings and verdicts, run figures, register and migration numbers, ruling cites with their glosses, round histories, and constant template sentences.

**Caveat:** this classification is my judgement, and a door should re-read it.

### Counts

| text | units | SUBSTANCE (S + M) | DERIVABLE (D + DM) |
|---|---|---|---|
| land-msg-j6.txt | 105 | 16 (S 12, M 4) | 89 (D 80, DM 9) |
| banner-j6.txt | 20 | 6 (S 4, M 2) | 14 (D 14) |
| log-entry-landing-j6.txt | 11 | 4 (S 2, M 2) | 7 (D 6, DM 1) |
| README-doors-j6.md | 95 | 4 (S 4) | 91 (D 88, DM 3) |
| README-makers-j6.md | 47 | 0 | 47 |
| **J6, all five** | **278** | **30 (S 22, M 8), 10.8%** | **248 (D 235, DM 13)** |
| land-msg-staging1.txt | 83 | 18 (S 12, M 6) | 65 (D 56, DM 9) |
| banner-staging1.txt | 27 | 7 (S 5, M 2) | 20 (D 20) |
| log-entry-landing-staging1.txt | 11 | 4 (S 1, M 3) | 7 (D 6, DM 1) |
| README-doors-staging1.md | 42 | 3 (S 3) | 39 |
| README-makers-staging1.md | 27 | 0 | 27 |
| **STAGING-1, all five** | **190** | **32 (S 21, M 11), 16.8%** | **158 (D 148, DM 10)** |

The **DM units** are:
- J6's message #86–#93 (advisories) and #104 (Landing-Basis);
- J6's entry #8 (Basis);
- J6's doors README #67, #68 (re-cut disclosures) and #86 (advisory left);
- STAGING-1's message #65–#72 (advisories) and #79 (Landing-Basis);
- STAGING-1's entry #7 (Basis).

**Observation:** each unit's substance is told three or four times in different words. J6's product paragraph appears at message #26–30, banner #4–5, entry #3 and doors README #9–12. STAGING-1's schema appears at message #15–17, banner #4, entry #3 and doors README #8.

### J6's SUBSTANCE units, by file:line and unit number, quoted

- [land-msg-j6.txt:1 #1 M] land: a web distress card whose page never confirmed the guidance is paged, and a named human's own recorded attempt moves it — J6 (rulings 246 265 276; 64 89 123 235)
- [land-msg-j6.txt:3 #3 M] Its witness class, NeverRenderedWebCardIsOwnedAndEnds in packages/spine/tests/test_overlay_release.py (17 of the module's 33 tests), opens: "Ruling 246: a web distress card whose page never confirmed the guidance is found and paged once it is older than the provisional clock, a named human may then record their own attempt exactly as on a texted card, and a claimed owner's silence escalates on ruling 189's cadence."
- [land-msg-j6.txt:3 #4 S] The act it widens, record_contact_attempt in packages/spine/triage/release.py, carries in its module docstring: "**(J6, 2026-10-11 — the founder's ruling 246: the same act, for a web card whose page never confirmed the guidance.)**"
- [land-msg-j6.txt:11 #19 M] - packages/spine/triage/handoff.py: the appeals' pass 1d and J6's pass 1c were written beside each other on two branches, and the appeals' own comment there says "whichever lands second keeps both". J6 lands second and keeps both: pass 1c's query and its nomination loop come before pass 1d's, every line of each side stands, and two docstring hunks are composed so that every word of both sides stands and the phrases both sides share are written once. The window pins the resolver's bytes. Doors 5040 and 5041 read this resolution on the stand-in in their round 10, SAFE (paths below).
- [land-msg-j6.txt:15 #26 S] Pass 1c of the governed handoff's sweep (packages/spine/triage/handoff.py) takes an engaged card holding a member_web report whose page never confirmed the guidance once its card is UNRENDERED_MINUTES old (PROVISIONAL, 2 minutes), records it manual_required / no_compatible_predecessor / discovery_only as pass 1b does, and pass 5 pages the on-call human where a contact is configured; nothing is sent.
- [land-msg-j6.txt:15 #27 S] Ruling 126's act, record_contact_attempt, accepts such a card exactly as a texted card once the clock has run, and refuses a younger one, saying when it opens.
- [land-msg-j6.txt:15 #28 S] The holds read (packages/spine/console/holds.py) serves attempt_open, rendered_after_attempt, unrendered_web and unrendered_minutes, and the console's emergency-hold row (web/src/console/Holds.tsx) offers the attempt on such a card behind the witnessed seat.
- [land-msg-j6.txt:15 #29 S] The floor-4 clock (packages/spine/escalation.py) opens a handoff_unconfirmed task when a claimed owner stays silent past ruling 189's cadence (HANDOFF_MINUTES_PER_CONTACT = 2, HANDOFF_ATTEMPTS_PER_RUNG = 3).
- [land-msg-j6.txt:15 #30 S] The machine never asserts the contact.
- [land-msg-j6.txt:17 #32 S] - the sweep does not re-read pass 1c's predicate under the card lock (handoff.py, pass 1b's ceiling);
- [land-msg-j6.txt:18 #33 S] - the clock's two constants are not a read of 0127's settings row (escalation.py);
- [land-msg-j6.txt:19 #34 S] - web_unrendered spells pass 1c's clauses a second time, so a change to one must be made in the other (release.py).
- [land-msg-j6.txt:20 #35 M] J6's console sentences are the hand's DRAFT under ruling 147's mark, which shows on exactly the states that show them and on no state of a wholly texted card, whose words ruling 267 seated; his weekly lock put J6's new sentences in its next frames (exchange/RULINGS_2026-10-13.md:27).
- [land-msg-j6.txt:23 #38 S] - the console holds witness re-pins two base assertions on the engaged overlay sentence, which ruling 246 makes false, each kept struck beside its replacement;
- [land-msg-j6.txt:74 #101 S] Revert: git revert of this one commit takes J6 out whole: pass 1c and its page, the widened act, the holds read's fields, the console row's act and words, the clock arm, the checker moves with their register entry, the merged sweep's pass 1c lines, and the carried records.
- [land-msg-j6.txt:74 #102 S] EM-1's own commit and the appeals' pass 1d stay.
- [banner-j6.txt:1 #1 M] **⟢ 2026-10-14 · A WEB DISTRESS CARD WHOSE PAGE NEVER CONFIRMED THE GUIDANCE IS PAGED, AND A NAMED HUMAN'S OWN RECORDED ATTEMPT MOVES IT (J6, UNDER RULING 246).**
- [banner-j6.txt:1 #3 S] Its witness class opens: "Ruling 246: a web distress card whose page never confirmed the guidance is found and paged once it is older than the provisional clock, a named human may then record their own attempt exactly as on a texted card, and a claimed owner's silence escalates on ruling 189's cadence."
- [banner-j6.txt:1 #4 S] The governed handoff's new pass 1c takes such a card once it is two minutes old (`UNRENDERED_MINUTES`, provisional) and pages the on-call human; the act of ruling 126, `record_contact_attempt`, then accepts the card exactly as a texted one, and refuses a younger one with the moment it opens; the console's emergency-hold row offers the act behind the witnessed seat, and a claimed owner's silence opens a `handoff_unconfirmed` task on ruling 189's cadence.
- [banner-j6.txt:1 #5 S] The machine never asserts the contact.
- [banner-j6.txt:1 #6 S] J6's console sentences land under ruling 147's DRAFT mark, on exactly the states that show them, and on no state of the texted row whose words ruling 267 seated.
- [banner-j6.txt:1 #11 M] On the stand-in five files land at the tip's blob, two merge clean with both sides' patches, and four conflict and are resolved by one rule each: the register and the provisional settings, main's file whole and then J6's addition; the map, regenerated; and the governed handoff's sweep, where pass 1d of the appeals and pass 1c of J6 were written side by side and J6, landing second, keeps both, pass 1c first, in bytes the window pins, which the ordinary and the ruling-64(b) doors read in their round ten.
- [log-entry-landing-j6.txt:2 #1 M] ## 2026-10-14 — product landing: a web distress card whose page never confirmed the guidance is paged, and a named human's own recorded attempt moves it (J6, ruling 246; register entry 38, no migration)
- [log-entry-landing-j6.txt:4 #3 S] The governed handoff's new pass 1c takes an `engaged` web card whose page never confirmed the guidance once it is two minutes old (`UNRENDERED_MINUTES`, provisional) and pages the on-call human; ruling 126's act, `record_contact_attempt`, then accepts the card as it accepts a texted one, and refuses a younger one with the moment it opens; the holds read and the console's emergency-hold row offer the act behind the witnessed seat; and a claimed owner's silence opens a `handoff_unconfirmed` task on ruling 189's cadence.
- [log-entry-landing-j6.txt:4 #4 S] J6's console sentences carry ruling 147's DRAFT mark, and the texted row whose words ruling 267 seated carries none.
- [log-entry-landing-j6.txt:4 #5 M] Four files both sides changed are resolved by one rule each, each hunk's drop asserted: the register and `exchange/PROVISIONAL_SETTINGS.md` (main's whole, then J6's addition), the map (regenerated), and the governed handoff's sweep, where J6, landing second, keeps the appeals' pass 1d beside its own pass 1c, in bytes the window pins, which doors 5040 and 5041 read in their round 10.
- [README-doors-j6.md:6 #9 S] - pass 1c of the governed handoff's sweep, `packages/spine/triage/handoff.py`, and its clock, `UNRENDERED_MINUTES` (provisional);
- [README-doors-j6.md:7 #10 S] - ruling 126's act widened to such a web card, `packages/spine/triage/release.py`, and the holds read's new fields, `packages/spine/console/holds.py`;
- [README-doors-j6.md:8 #11 S] - the console's emergency-hold row and its words under the DRAFT mark, `web/src/console/Holds.tsx`;
- [README-doors-j6.md:9 #12 S] - the floor-4 clock's `handoff_unconfirmed` arm, `packages/spine/escalation.py`;

### STAGING-1's SUBSTANCE units, by file:line and unit number, quoted

- [land-msg-staging1.txt:1 #1 M] land: every staged event is kept by the schema, for every writer — STAGING-1 (rulings 262 265 276; 64 89 123 235)
- [land-msg-staging1.txt:3 #3 S] Its witness, packages/spine/tests/test_staging_kept.py, opens: "STAGING-1 — EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER."
- [land-msg-staging1.txt:3 #4 S] Its migration, db/migrations/0131_a_staged_event_is_kept.sql, is headed "STAGING-1: EVERY STAGED EVENT IS KEPT, FOR EVERY WRITER. No staged event is rewritten, deleted or truncated; the one write a staged row admits is the fold's flip of `folded`, false to true, with every other column byte-equal."
- [land-msg-staging1.txt:7 #15 S] One function, spine.a_staged_event_is_kept(), and two ENABLE ALWAYS triggers on spine.event_staging, for spine_app and the owner alike (spine_app's DELETE and TRUNCATE die by privilege, 42501, before the triggers) and on folded and unfolded rows alike, since the staged copy is the product's read model after the fold:
- [land-msg-staging1.txt:8 #16 S] - staging_rows_are_kept (BEFORE UPDATE OR DELETE, per row) admits only `folded` false to true with every other column equal, compared whole as the text of to_jsonb(row) minus `folded`, and refuses every other UPDATE, a no-op included, and every DELETE;
- [land-msg-staging1.txt:9 #17 S] - staging_never_truncated (BEFORE TRUNCATE, per statement) refuses unconditionally, so it reads no row that row security could hide.
- [land-msg-staging1.txt:10 #18 S] Each refusal is ERRCODE 23514 with CONSTRAINT set to the refusing trigger's name.
- [land-msg-staging1.txt:10 #19 S] The two names sort after 0127's and AC-10's guards on the same table, so their refusals keep their own names when they fire first.
- [land-msg-staging1.txt:10 #20 M] From BEGIN; the file's SQL is unchanged since maker round 5; its sha256 begins c429cad1bbebb4e9, and the apply harness reconciles that digest at apply time.
- [land-msg-staging1.txt:13 #22 S] - the hide: a writer's own flip of `folded` before the fold is the fold's own write, so it is admitted and the fold then never seals that row;
- [land-msg-staging1.txt:14 #23 S] - a forged or backdated INSERT;
- [land-msg-staging1.txt:15 #24 S] - spine_app's direct INSERT into spine.events and UPDATE of chain_state, which no staging guard can see;
- [land-msg-staging1.txt:16 #25 S] - the table owner's DISABLE TRIGGER, and a superuser.
- [land-msg-staging1.txt:17 #26 S] Ruling 262 commits the deployment-side closure of the chain write and of the owner's DISABLE TRIGGER as a hardening before the first real campus.
- [land-msg-staging1.txt:17 #27 M] The hand's docket carries it as FOLD-ROLE-1 (exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1332 in the hand's checkout; main's copy of that file predates the line), which adds the spine.tenants.synthetic flip guard.
- [land-msg-staging1.txt:19 #29 M] Maker round 1's six sabotages (the comparison by jsonb equality, the trigger order, a conditional TRUNCATE, any change of `folded` admitted, ENABLE without ALWAYS, folded rows left writable) each turn a witness red, and so do maker round 3's whole-row comparison narrowed by each column in turn, the re-flip admitted and a no-op admitted, and maker round 4's case-folded comparison.
- [land-msg-staging1.txt:22 #34 M] - test_schema_immutability.py's new class, a_staged_event_is_kept, with its owner and replica-mode leg;
- [land-msg-staging1.txt:67 #77 M] Revert: git revert of this one commit takes the unit out whole: the migration with its checker moves and their register entry, the re-shaped cleanups, and the carried records.
- [banner-staging1.txt:1 #1 M] **⟢ 2026-10-14 · EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER (STAGING-1).**
- [banner-staging1.txt:1 #3 S] Its witness, `packages/spine/tests/test_staging_kept.py`, opens "STAGING-1 — EVERY STAGED EVENT IS KEPT, BY THE SCHEMA, FOR EVERY WRITER."; its migration, `db/migrations/0131_a_staged_event_is_kept.sql`, opens "STAGING-1: EVERY STAGED EVENT IS KEPT, FOR EVERY WRITER. No staged event is rewritten, deleted or truncated; the one write a staged row admits is the fold's flip of `folded`, false to true, with every other column byte-equal."
- [banner-staging1.txt:1 #4 S] One function, `spine.a_staged_event_is_kept()`, and two ENABLE ALWAYS triggers on `spine.event_staging` hold it for `spine_app` and the owner alike, on folded and unfolded rows alike, since the staged copy is the product's read model after the fold: `staging_rows_are_kept` refuses every other UPDATE and every DELETE, and `staging_never_truncated` refuses every TRUNCATE, each by its own name (`spine_app`'s DELETE and TRUNCATE die by privilege, 42501, before the triggers).
- [banner-staging1.txt:1 #7 M] Its six tests drive eighty-two refusals in a run, every column rewritten alone and beside the fold's flip, for both roles; the sabotages of maker rounds one, three and four each turn a witness red, among them the whole-row comparison narrowed by each column in turn and a case-folded comparison.
- [banner-staging1.txt:1 #9 S] A writer's own flip of `folded` before the fold is admitted, and the fold then never seals that row; a forged or backdated INSERT is admitted; `spine_app` can still append to `spine.events` and advance `chain_state` directly; and a table owner or a superuser can disable the triggers.
- [banner-staging1.txt:1 #10 S] Ruling 262 commits, before the first real campus, the deployment-side closure of the chain write and of the owner's DISABLE TRIGGER (the fold under its own role, the chain closed to the app role, the owner's DISABLE TRIGGER refused), which the hand's docket carries as FOLD-ROLE-1; a superuser stays outside any schema guard, and the hide and the forged INSERT are later work, as the header names it.
- [banner-staging1.txt:1 #25 S] The branch alone fails `test_migrations` by construction.
- [log-entry-landing-staging1.txt:2 #1 M] ## 2026-10-14 — product landing: every staged event is kept by the schema, for every writer (STAGING-1)
- [log-entry-landing-staging1.txt:4 #3 M] It adds migration 0131 (`0131_a_staged_event_is_kept.sql`; HARDENER-1 holds 0129 and AC-10 0130), whose function `spine.a_staged_event_is_kept()` and two ENABLE ALWAYS triggers keep every staged event for `spine_app` and the owner alike (`spine_app`'s DELETE and TRUNCATE die by privilege, 42501, before the triggers), folded or not: `staging_rows_are_kept` admits only the fold's flip of `folded`, false to true, with every other column equal, and refuses every other UPDATE and every DELETE; `staging_never_truncated` refuses every TRUNCATE.
- [log-entry-landing-staging1.txt:4 #4 M] Its witness `test_staging_kept` drives 82 refusals in a run; seven owner-run cleanups in six test modules that deleted staged rows are re-shaped with every assertion identical.
- [log-entry-landing-staging1.txt:4 #5 S] The hide by a writer's own flip, a forged or backdated INSERT, the app role's direct write of the chain, and the owner's DISABLE TRIGGER stay open, by name; ruling 262 commits the deployment-side closure of the last two (the fold under its own role, the chain closed to the app role, the owner's DISABLE TRIGGER refused), which the hand's docket carries as FOLD-ROLE-1; the hide and the forged INSERT are later work, as the migration's header names it.
- [README-doors-staging1.md:6 #8 S] - migration `0131_a_staged_event_is_kept.sql`: one function, `spine.a_staged_event_is_kept()`, and two ENABLE ALWAYS triggers on `spine.event_staging`, `staging_rows_are_kept` and `staging_never_truncated`;
- [README-doors-staging1.md:7 #9 S] - the witness `test_staging_kept.py`, the new class in `test_schema_immutability.py` and the apply harness's named probe;
- [README-doors-staging1.md:8 #10 S] - seven owner-run test cleanups re-shaped, which had deleted staged rows;

### DERIVABLE kinds refused by doors today

Each class is listed with the incidents, then where the two units' current, cured texts still carry that kind of sentence.

**1. Stale round descriptors** ("as maker N's round X left/leaves it")
- Incidents:
  - door 5131's round 2 B1 on REG-1 (STATE:1902);
  - door 5132's round 1 B1 (:1892) and round 2 B1 (:1925) on LOGIN-LOG-1;
  - door 5134's B1, REG-1's third refusal, with the founder paged (:1928);
  - door 5133's round 3 B1 on J6 (:1924);
  - door 5129's round 1 B3 and round 2 B1 on J6 (quoted at banner-j6 #17 and land-msg-j6:49);
  - records door 5135's A6 (DOOR-STAGING1-records-5135.md:216).
- Still present in the current texts:
  - README-doors-j6.md:50-55 (six descriptors, the signing row naming round 19) and README-makers-j6.md:10, :32-34;
  - README-doors-staging1.md:21-26, README-makers-staging1.md:3 and :5, land-msg-staging1.txt:42-45.
- The only check today is the after-the-fact `descriptors_5100.py`, with `PACKAGE_ROUND = 10` bumped by hand (:9).

**2. Carry-location and carry-scope sentences**
- Incidents:
  - door 5131's round 2 B2 (:1902);
  - door 5132's round 1 B2 (:1892);
  - door 5133's round 3 B2 (:1924);
  - door 5129's round 1 B2 (banner-j6 #17).
- Still present in the current texts:
  - land-msg-j6.txt:36 (#52), banner-j6 #17, entry #10, README-doors-j6.md:3-4, README-makers-j6.md:40;
  - banner-staging1 #22, land-msg-staging1.txt:35, :41, :47-50, entry #10, README-doors-staging1.md:3.

**3. Retold refusals and attributions**
- Incidents:
  - records door 5135's B1, after which #333 was closed (STATE:1927);
  - door 5129's round 1 B1 and B4;
  - door 5130's A1, the save-header rule (STATE:1912).
- Still present in the current texts: every refusal sentence now quotes headings, so each is a paste from the door file:
  - banner-j6 #17; land-msg-j6.txt:40, :49, :57-61; README-doors-j6.md:57, :65-69;
  - banner-staging1 #15, #17, #19; land-msg-staging1.txt:36, :42, :44; entry #8-9; README-doors-staging1.md:33-34.

**4. Dates**
- Incidents:
  - records door 5135's A2: "The banner head and the entry header say 2026-10-13. The commit is `2026-10-14 10:45:53 +0530`…" (door file :200-203). Records door 5130 left the same item as A7 on AC-10.
  - Round 10b dropped "11:18 IST", which sits in no carried record (STATE:1932).
  - The hand's label "09:4x" was restored to 09:44 (:1925).
- Still present in the current texts: the banner heads and entry headers of both units (STAGING-1 moved to 2026-10-14 in round 10); README-doors-staging1.md:3 "Written by maker 5100 on 2026-10-13 and last re-cut on 2026-10-14"; banner-staging1 #20 "The hand closed it the same day."
- **Still live in the packages waiting to land as cut:** the head dates at MB1:316 "2026-10-12", APL:411 "2026-10-13" and EM1:302 "2026-10-13".

**5. Counts without splits, or over-reaching quantifiers**
- Incidents (records door 5135):
  - A3, "28 commits by maker 5100" (now "18 … and 10 …" at land-msg-staging1.txt:5; r10-msg-edits.txt:1 tags it "[5 A3]");
  - A4, "every checker move with its refusal first" (now "save the last item below" at :19; "[19 A4]");
  - A5, round 6 "comments only" (now "4 files, +59 −22: …" at README-makers-staging1.md:19).

  Also:
  - door 5132's round 2 B2, controls credited to the wrong round (:1925);
  - door 5121's round 1 B2, "the closure of all four open ceilings" against two (STATE:1739).
- Still present in the current texts: entry-j6 #10 "(35: …)"; land-msg-j6.txt:54 "52 files: 50 reports and two READMEs, 37 … and 15 …"; land-msg-staging1.txt:50 "these sixteen".

## 5. THE BANNER'S SHAPE, as the windows enforce it

- **The head.** The banner text, `.strip()`ped, must start with a literal `**⟢ <YYYY-MM-DD> · <TITLE IN CAPITALS> (<UNIT TAG>[, UNDER RULING(S) …]).**` (T9; STG:299 MB1:316 APL:411 EM1:302 J6:411 REG:336 LOG:350 A10:320). The unit tags seen:
  - (STAGING-1), (MB-1), (AC-10), (EM-1);
  - (THE APPEALS, RULING 252);
  - (J6, UNDER RULING 246);
  - (REG-1, UNDER RULING 259, CLASS 5);
  - (LOGIN-LOG-1, UNDER RULINGS 259, 270 AND 274).
- **One paragraph.** All eight banner files are a single line (`wc -l` = 1; 3,727–9,058 bytes). `textwrap.fill` would join any newlines anyway.
- **Sections are a convention only; no window checks them.** Labels measured across the 8 banners:

  | label | banners carrying it |
  |---|---|
  | "THE DOORS." | 8 of 8 |
  | "WHAT DOES NOT CHANGE." | 8 of 8 |
  | "WHAT IT IS, IN THE UNIT'S OWN WORDS." | 7 of 8 (MB-1 uses "WHAT CHANGED.") |
  | "THE NUMBERS." | 7 of 8 |
  | "A MERGED STATE." | 6 of 8 (the appeals: "A MERGED STATE ON MB-1.") |
  | "WHAT IT DOES NOT DO, AS THE CODE NAMES IT." | APL, EM1, A10 |
  | "WHAT IT DOES NOT CLOSE, AS ITS HEADER NAMES IT." | STG |
  | unit-specific labels ("THE WITNESS.", "THE SEALED FILES.", "THE FLOOR TABLE.", "THE ROW'S WORDS.", "THE LEDGER'S CONDITION.", "THE BANNER DOOR.") | one each |

- **The fill.**
  - `__BANNER_DOOR__` must appear exactly once.
  - It becomes `evidence/doors/<dir>/<basename>`, and the fill must not already be in the text (T11).
  - No `__[A-Z0-9_]+__` may remain (T12).
- **The wrap.** All 8 use the identical `textwrap.fill(t, width=78, initial_indent="> ", subsequent_indent="> ", break_long_words=False, break_on_hyphens=False) + "\n\n"` (STG:295 MB1:311 APL:407 EM1:298 J6:407 REG:332 LOG:346 A10:316).
- **Line rules.** Every line must be at most 78 characters, and must not open with a forbidden token (T13):
  - generic regex `> ([0-9]|[-*+] |#|>)`, refusing any digit, list marker, heading or quote: STG:306 APL:418 EM1:309 J6:418 REG:343 A10:326;
  - MB1:322 is broader but narrower on digits: `> ?([0-9]+[.)](\s|$)|[-*+]\s|#|>|\||```|~~~|=+\s*$|-+\s*$)`, refusing only numbered-list digits but also tables, fences and setext underlines;
  - LOG:357 adds `\"`, an opening quotation mark.
- **Consequences** (my inference from the rule, not a stated cause):
  - The generic rule refuses a wrapped line that begins with a number. This is consistent with the banners spelling numbers as words ("eighty-two refusals", "Pull request three hundred thirty-three") where the message uses "82" and "#333".
  - Because `break_long_words=False`, a token longer than 76 characters cannot wrap. LOG:88's 38-character cap on the basename makes `evidence/doors/login-log-1-2026-10-14/` (38) plus the basename fit in 76.
- **Measured wrapped sizes.** With an assumed fill name per unit, the line counts are STG 67, MB1 86, APL 82, EM1 68, J6 73, REG 59, LOG 52, A10 126. Every banner's longest line is 78, and none breaks the generic opener rule. STG's 67 matches STATE:1932.
- **Insertion.** Directly after `"## Now (top unchecked item = next pass's work)\n\n"`, which must appear exactly once (W1), above the previous ⟢ block. The banner must not already be present (T10, a probe phrase compared against fix_plan with `"\n> "` → `" "`). The insertion must be an insertion only (W2), and fix_plan's numstat deletions must be 0 (W6).
- **Guards on the text.** No "@" in the banner (STG MB1 APL J6 REG LOG; not EM1, not A10). Person-data returns nothing for the banner and the entry (all 8).
- **The log entry's shape.**
  - Byte layout: `"\n## <date> — product landing: <title> (<unit>, ruling(s) …; register entry N[, migration …])\n\n<summary>\n\n<Basis: …>\n"`.
  - Exactly 6 newlines; appended after a log that ends in `"\n"`; its heading line must not already be in the log (W3–W5).

## 6. WHAT THE ENGINE MUST NOT LOSE

### Checks in one or two windows that guard a real failure

| check | windows | why it must stay, with the incident |
|---|---|---|
| A12 — the input is not already named in the banner | J6:132,134; A10:95 | AC-10's round 14b (STATE:1848): "round 2's report as the window's input is refused only after the merge, the carry and the staging — the class round 1's B1 named". The fix was an early refusal |
| G9 + B9 — a sentence about main's state must be true of main | STG:94,120; J6:214 | banner door 5121's round 1 B1 on STAGING-1 (STATE:1739): "the message's 'a file not on main' of the state notes is false (main carries a 427-line copy; only line 1332 is absent)". AC-10's R-1 hold (G6, A10:160) is the same class; it came from banner door 5120's round-3 A1, in a round that refused (A10:8-12, :69) |
| D4–D6 — configured pushurl anchored, no pushInsteadOf, push URL equals fetch URL | STG:128-131; MB1:130-133 | banner door 5121's A1 on STAGING-1 (STATE:1739: "the window lacks the push-URL check AC-10's gained"), and AC-10's door 5074 round 7 B1, a blocking refusal on origin anchoring (A10:15; `DOOR-AC10-a-r7-5074.md` REFUSED at A10:63). The engine should carry the union: D1, D2, D3 on real runs, D7, and D4–D6. **STAGING-1 lacks D3 (finding 2)** |
| H32 — test_capability_ledger on the merged tree | MB1:296-306; APL:388-402 | a real red: "the merged state carries MB-1's known red in `test_capability_ledger` (`CAPABILITY_LEDGER.md:238` cites `GET /api/reports/{report_id}` …)" (STATE:1655; APL:225; door 5063's round-9 A2) |
| F3 — quoted ruling words present in the cited line | STG:171; MB1:195 | the relay error in THE_HANDOFF §8: his words carried in quotation marks for two days with no file holding them (THE_HANDOFF:1996-2000) |
| B5 — the original of a redacted copy pinned | MB1:92-94 | the only existing guard that a redacted carry names its original's sha. Ruling 287 (STATE:1933) now mechanises account-name redaction at carry. Related incident: records door 5135's A9 (account-name paths in four carried records) |
| I7 + T6 — a filled README maps back to its pin | A10:112, :222-234 | PR #331 was refused by records door 5127 and the CI door (`DOOR-AC10-records-5127.md` REFUSED, `DOOR-CI-331-libration-door.md` "RECORDS REFUSED", A10:71-72); the round-15 cure added the run-time carry with the README fill and this map-back (A10:17-18) |
| I11 — staged added/modified split | MB1:259 | the "counts without splits" class (records door 5135's A3, STATE:1927). The engine should generate every count with its split and check it |
| G8 — predecessor's banner under the anchor | MB1:166-167, :314 | keep the intent (an order guard), drop the literal. **It is the live defect of finding 1** |
| A11 — basename at most 38 characters | LOG:88 | a mechanical consequence of `break_long_words=False` (§5). The constraint is recorded at STATE:1691; I found no refusal string from it in the tail |
| E2–E8, T14–T15 — sealed moves and the §22 seal | LOG only | §4.7(8): a sealed path may move under founder, never under unattended. The land.sh §0a history (THE_HANDOFF:1353-1357: five commits on which git parsed one trailer) and STATE:1302 (a sealed file's law colliding with his rulings, settled by ruling 274). No landing failure has happened on it; it guards a law |
| G10 (PS contiguity), X1 (bcrypt) | J6:207; LOG:152 | preconditions that were predicted (door 5041's round-10 A1) or recorded (STATE:1301, :1338), not failures that happened |

### Classes with incidents and no window check at all (the engine must add or generate these)

- **Descriptors:** door 5131 rounds 1–2, 5132 rounds 1–2, 5134, 5133 round 3, 5129 rounds 1–2.
- **Carry-location sentences:** doors 5131 round 2, 5132 round 1, 5133 round 3, 5129 round 1.
- **Retold refusals:** records door 5135's B1 (PR #333 closed, :1927); door 5129 round 1 B1 and B4.
- **Save headers that summarise a refusal:** door 5130's A1 (:1912).
- **Dates:** records doors 5135 (A2) and 5130 (A7).
- **The CI door's 800,000-byte cap:** no window measures the diff. #332 got a could-not-judge (:1896); ruling 290 now splits records PRs.
- **The load hold:** the 1-minute load reached 14.04 during STAGING-1's oracle (:1918); ruling 284 sets the pacing.
- **The sealed-set guard** (§2.1 law, no incident): missing from STG, EM1 and A10.

### What the manifest must therefore carry, at minimum (implied by the rows above)

- The tip, branch and base.
- Any predecessor's doored tip, with the merge mechanics.
- The expected conflict set with its hunk counts.
- One resolution strategy per file, chosen from §2's nine.
- The bytes of any bespoke resolution.
- The carried records: source, sha and last line, or generated.
- The unit tag and title, plus the substance blocks (about 11–17% of units in the two samples).
- The rulings cited, with file:line and any quoted words.
- The evidence directory names.
- Advisory dispositions and the Landing-Basis choice (the DM units).
- Everything else should be generated at landing from main and the record: migration and register numbers (ruling 286), dates, counts with splits, descriptors, carry sentences and quoted headings.

## COULD NOT DETERMINE

- **Branch protection's required checks:** taken from STATE:1896, not measured (no gh).
- **The CI run count on main today:** inferred from the worktree's workflow files and STATE:1910.
- **MB-1's refusal:** shown by simulating its exact wrap and `startswith`; the window itself was not run.
- **Whether STAGING-1's rewrite admission is intended:** its header (`:27-31`) describes printing the rewrite, but it does not say that real runs should accept it.
- **The S/M/D/DM classification:** my judgement; it should be doored.
- **The extractor's 756 sites:** unverified as a site count.
- **The wrapped line counts in §5:** they use assumed fill basenames, so the counts depend on those names.

INVESTIGATION COMPLETE
