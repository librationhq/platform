# RECORDS DOOR 4562: records part 8 of 2026-09-25, pull request #248

Door 4562 (Opus 5.5, xhigh), a records door. I made nothing in this landing and spawned no agents. I worked in a throwaway detached worktree of `origin/claude/land-records-8-2026-09-25` at `0e42595da55f8a94101eb47ce65cf710df91402b` (parent and merge-base `96a6c05129f70a03cc4f224ec58ea096cd113305` = `origin/main`), created after `git fetch origin` at 2026-09-25T17:25:54Z. Nothing was written into the worktree (`git status --porcelain` printed 0 lines at the end). My scratch files are in `<scratchpad>/4562/` only. The build machine's account name is never printed here. Where it occurs I give its class and its path:line.

**The shape of the diff.** `git diff --name-status origin/main HEAD` shows 13 paths, the 13 the brief names. There are 4 `M` (the docket, the doctrine, the cost ledger and `session/HANDOFF_LOG.md`) and 9 `A` (the two handoff notes and seven dispositions reports). `--numstat` shows 7,988 added lines and 0 deleted.

## Check 1: append-only, driven by cmp

Command (per file): `n=$(git show origin/main:<p> | wc -c)`, then `head -c $n <tip file> | cmp - <main copy>`. The output:

```
exchange/DOCKET-2026-09-25.md               main=56799  tip=151296 cmp_exit=0
exchange/TESTING_DOCTRINE.md                main=18619  tip=24348  cmp_exit=0
exchange/digests/cost-ledger-2026-09-25.md  main=17292  tip=43029  cmp_exit=0
session/HANDOFF_LOG.md                      main=113998 tip=114363 cmp_exit=0
```

For all four files, main's bytes are a byte-prefix of the tip's and nothing is deleted (numstat deletions: 0 on each). The `session/HANDOFF_LOG.md` hunk has no `-` line. It adds 2 lines: one blank separator and one entry, `## 2026-09-25 22:53 IST — records part 8 …`. That entry comes after the 18:52 IST entry, so it is in time order, and it matches the commit's author date `Fri Sep 25 22:53:14 2026 +0530`. **HOLDS.**

## Check 2: the docket's figures against their sources

The docket's appended lines are D25:202–319 (main has 201 lines; the tip has 319). I drove the following:

| # | docket figure | source and command | result |
|---|---|---|---|
| 1 | D25:212 #230 merged "2026-09-25T03:59:03Z fc6859d8" (09:29 IST) | `gh pr view 230 --json mergedAt,mergeCommit` → `2026-09-25T03:59:03Z`, `fc6859d8` | ✓ |
| 2 | D25:227 #233 → `eb0ede4b` (12:04 IST) | gh: `eb0ede4b`, 06:34:29Z = 12:04 IST | ✓ |
| 3 | D25:231 #234 → `9cda4210` (12:17) | gh: `9cda4210`, 06:47:33Z | ✓ |
| 4 | D25:238 #235 → `d107ad49` (12:30) | gh: `d107ad49`, 07:00:26Z | ✓ |
| 5 | D25:244 #236 → `8ca02dcf` (12:43) | gh: `8ca02dcf`, 07:13:46Z | ✓ |
| 6 | D25:269 #237 → `d96e4277` (16:04); CI door "output_tokens: 64000", "stop_reason: stop_sequence", 735 s | gh: `d96e4277`, 10:34:48Z; the comment has `"output_tokens":64000`, `"stop_reason":"stop_sequence"`, `"duration_api_ms":735495` | ✓ |
| 7 | D25:274 #238 → `94a280e3` (16:18); CI door "zero usage" | gh: `94a280e3`, 10:48:43Z; the comment has every usage field at 0 | ✓ |
| 8 | D25:294 #241 → `7ce68558` (18:08); D25:300 #243 → `f714b7ff` (18:40); D25:310 #245 → `96a6c051` (19:41) | gh: 12:38:39Z, 13:10:07Z, 14:11:18Z, with those shas | ✓ |
| 9 | D25:211 and D25:311: the CI door's reason on #230 and #245, "the harness did not answer within the 2,800-second hard timeout (DOOR_HARD_TIMEOUT overrides it)" | both PR comments, verbatim | ✓ (D25:311 corrects D25:310 by pointing back) |
| 10 | D25:231 #234 CI door: "3 occurrence(s) … two `~` … and one `<user>`", "292+5+214+0+18 = 529"; D25:244 "7b $3.63" | the #234 comment has each phrase; its meta line reads `$3.626954` | ✓ |
| 11 | D25:238 #235 CI door "90+4+23+10+5+5 = 137", "Population of added files = 5", "Not falsity — the counted population is outside my range" | the #235 comment | ✓ |
| 12 | D25:317 "Ran 442 tests in 478.188s / FAILED (failures=1)"; `(['breaker_open', 'transport_error'], True)` against `(['transport_error'], True)`; `needs_operator: True`, steps u2…u8 | `gh run view 36164277629 --job 108168113193 --log` (#246, shard 3), log lines 262, 265, 268, 270 | ✓ |
| 13 | D25:283, 298, 304, 306, 307, 309, 312: line counts 1,197 / 1,099 / 1,519 / 422 / 648 / 2,200 / 607 | `wc -l` of the seven files | ✓ (G3b's last line has no newline, so git counts 2,201) |
| 14 | D25:298 G1 table 242 · 146 · 26 · 1 · 15 · 3 · 46 · 8 · 2, total 489 | G1 report lines 37–46; sum = 489 | ✓ (see A9) |
| 15 | D25:309 G3b 3 · 58 · 64 · 102 · 5 · 23 · 12 of 267; "Carved: 111" | G3b report; 3+58+64+102+5+23+12 = 267, 67+44 = 111 | ✓ |
| 16 | D25:306 G6a "| total | 74 | 39 | 23 | 1 | 2 | 9 |"; D25:312 G6b "| total | 74 | 30 | 5 | 39 (15) | 0 | 0 |" | verbatim in both reports; the rows sum to 74 | ✓ |
| 17 | D25:304 G4a "151 firm + 21 candidate", "DELETE 4, DELETE-IF 8, FOLD 15 — 27 of 270 tests" | G4a:15, G4a:1469 | ✓ |
| 18 | D25:283 G2a "37 modules, 832 tests…", "144 σ…", "58 tests…: 43 firm, 15 candidate", "0.195 s" | G2a report | ✓ |
| 19 | D25:284 door 4550 "474,216 tokens (the register)" | cost ledger row `4550 (fourth check)`: 35,537 (474,216 cumulative); the chain 346,317 + 45,800 + 46,562 + 35,537 | ✓ |
| 20 | D25:236 "4535 ×4 checks (478,000 cumulative) and 4536 ×4 (458,681), maker 4534 (534,002)" | register: the token figures ✓. The check count ✗ (B3) | figures ✓, label ✗ |
| 21 | D25:252 "maker 4534 674,530 tokens across §10–§16; door 4535 561,836 across seven checks; bypass door 4536 599,422 across six" | register: the token figures ✓. The populations ✗ (B3) | figures ✓, labels ✗ |
| 22 | D25:258 "maker 4534 697,441; door 4535 589,404; bypass door 4536 647,427" | register rows §17 / re-check 8 / re-check 8 | ✓ |
| 23 | D25:238–239 "#236 … and records door 4537's report on the whole seventh landing" | `gh pr view 236 --json files` lists 4 paths and no door report | ✗ (B4) |
| 24 | D25:243 "(g) … two distinct objects named for the same review" | the #236 comment line 77 reads "two distinct objects named for the same **role**" | ✗ quote (A2) |
| 25 | D25:316 "shard 3 of 6 FAILED after the close" | `gh api …/jobs/108168113193`: completed 17:10:40Z. #246 closed 17:10:49Z | ✗ order (A3) |

**Quotations.** A script extracted every `"…"` span from D25:283–312 and matched it (split on `…`, with markdown emphasis and backticks ignored) against the seven reports. Every span holds, apart from markup and the two points in A8 and A9. The same script over the 36 docket lines that quote the 11 door and maker reports on main under `evidence/` (4535, 4536, 4534, 4549, 4550, 4551, 4552, 4544, 4545, 4546, 4548) found **91 of 152** spans verbatim in the landed reports. The other 61 are not in the landed report text. Most sit in lines that say "Copied from the hand-back" or quote an agent's returned message. Where I could check their figures by hand (24 plants: 21 red + 3 green; 19 = 13 GETs + 6 POSTs; 14 one-hunk; 23 → 26 tuples; 27 sabotages; 40 entries, 40 `FAILED`; lines 249/257), the report holds them. The wording itself I list under Could not verify.

**Corrections.** D25:206, 207, 208, 209, 221, 226, 243, 308 and 311 each point back to the line they correct and rewrite nothing (check 1 proves no landed byte moved). ✓

## Check 3: the redaction disclosures and person-data

The first line of each of the nine new files is its `#` title. **None carries a redaction disclosure.** My counts (`grep -o '~' | wc -l`, `grep -o '<user>' | wc -l`, and a count of the account name):

| file | `~` | `<user>` | account name (lines) | first-line disclosure |
|---|---:|---:|---|---|
| HANDOFF-2026-09-25-evening.md | 0 | 0 | 0 | none |
| HANDOFF-2026-09-25-limit.md | 1 | 0 | 1 (:3) | none |
| dispositions-G1-INV-4540.md | 1 | 0 | 5 (:3, :5 ×2, :9 ×2) | none |
| dispositions-G2a-INV-4541.md | 1 | 0 | 1 (:3) | none |
| dispositions-G2b-INV-4542.md | 3 | 0 | 2 (:3 ×2) | none |
| dispositions-G3b-INV-4518.md | 0 | 0 | 1 (:5) | none |
| dispositions-G4a-INV-4543.md | 2 | 0 | 0 | none |
| dispositions-G6a-INV-4538.md | 4 | 0 | 3 (:7, :11 ×2) | none |
| dispositions-G6b-INV-4539.md | 6 | 0 | 2 (:5, :17) | none |

In total the account name occurs **15 times, on 11 added lines, in 7 of the 9 new files**, inside home-directory and scratchpad paths. None of the 27 `~` is a redaction: each one is the agents' own "~10 h", "~15 s" or "~13:30Z", plus one `~/Work/…` path the investigator wrote itself (G4a:9). The landed blobs of all nine files are identical to the evidence branch's copies (`git rev-parse HEAD:<p>` equals `origin/claude/checkpoint-continuation-20260923:<prepared p>` for 9 of 9), so no redaction step ran on them. There are no declared counts to compare against. The fictional register's own scanner (`packages/spine/pii.py::non_fictional_pii`) run over all 7,988 added lines found **0** email or phone hits. The one `@` domain present is `example.com` in G6a, which is reserved and fictional. By its own header the register checks no names, and that includes an account name. See B1.

## Check 4: doctrine §8.8 against G5's report

- **The nineteen.** For every `#### \`Class.test\` — \`path:range\`` block whose entry carries "E\* status: E\* by §2's letter at this tree, not named", a script built `path:range::Class.test`. It found **19** in main's `exchange/investigations/dispositions-G5-INV-4520.md` (lines 212–311: 11 in `test_third_party_verifier`; lines 666–718: 8 in `test_terminal_organ`). Doctrine items 1–19 **equal that set exactly** (no name missing on either side). ✓
- **The four.** **G5's section appended 18:58 IST is not on main and not in this diff.** `grep -n '18:58'` on main's copy returns nothing. `git grep -l 'The count is four'` over `origin/main` returns nothing, and over the tip it returns only the docket and the doctrine. The section exists only on the evidence branch, at `exchange/session-prepared-2026-09-25/investigations/dispositions-G5-INV-4520.md` lines 988–1018, headed "## Appended 2026-09-25 18:58 IST (13:28Z): the four unnamed console-refusal E\* of §0, named". Against that copy, doctrine items 20–23 match its rows 1–4 **exactly**. The quotes "The count is four, the same four §0 counted" and "None of the four runs `worker.beat` … the 106 refusals already in the named E\*" are verbatim, and "35, not 34" matches its "28 → 34 → 35". One quote is not verbatim (A1). See B2 for the citation.
- **The count and the arithmetic.** There are 23 names, all distinct (`sort | uniq -d` prints 0). None is in the inventory (`grep -c` gives 0 for each in `testing-inventory-INV-4507.md`). Each is defined exactly once in its module at the tip. The base is §8.1's 171 plus §8.7's one = 172, and 172 + 23 = **195**. ✓ The §0 quote matches main's G5:15 apart from bold markup. ✓

## Check 5: the landing message and the log line, sentence by sentence

1. The docket, doctrine and register "are byte-prefix extensions of main's copies (main's bytes compared as a prefix by cmp at the cut; nothing landed is rewritten)": **TRUE** (check 1). "E\* gains twenty-three tests named from investigator 4520's measurements, E\* = 195": the count and the arithmetic are TRUE. Four of the names rest on a section that is not in the repository (B2).
2. The two handoff notes and the seven reports "are new files": **TRUE**, 9 `A` paths. "of the fan-out's second wave": 6 of 7 titles say "wave 2". G3b's says "wave 1 (INV-4518) — FINAL" (A4).
3. "each evidence copy disclosing any redaction of the build machine's account name on its first line (records door 4537, B4)": **FALSE IN EFFECT.** No copy was redacted and none discloses anything. The account name, which B4 makes a person-data class, stands 15 times in 7 files (B1).
4. "the fan-out … is whole on main: eleven groups read": **TRUE by the inventory's §6a** (11 groups; G2 and G6 each read in two halves). All 13 reports are under `exchange/investigations/` at the tip. G5's follow-up section is not among them (B2). "the deletion batch is in four makers' hands": the docket says so at D25:314 (4554–4557), but **could not judge** it against anything outside the docket.
5. "The log line is this part's only other change; no product, test or map file moves": **TRUE.** Twelve `exchange/` paths plus `session/HANDOFF_LOG.md`, and none under `packages/`, tests or the map.
6. "Every figure in the docket and the register was copied from the report or the harness that produced it … corrections stand as dated lines pointing back, never rewrites": the corrections half is **TRUE**. The figures half is **FALSE for the sampled population labels** (B3) and for the 7d carriage claim (B4).
- **Trailers** (`git interpret-trailers --parse`): Landing-Basis `unattended · rulings 89 99 100–118 · exchange/RULINGS_2026-09-25.md (records only)`, Co-Authored-By and Claude-Session are all in the last paragraph. ✓ No checker is named (A6).
- **PR #248 body** equals the commit body apart from the trailers and a leading `### `. ✓ **The PR title is not the commit subject** (A5).
- **The log line**: "the docket (a byte-prefix extension)" ✓, "doctrine §8.8 (E\* gains twenty-three tests)" ✓, "the two handoff notes" ✓, "the seven investigation reports of the fan-out's second wave (G1 … G6b; the fan-out whole)" (A4), "cut from main 96a6c051" ✓ (the merge-base).
- **Accounts of other doors' refusals**: I checked D25:211, 231, 238, 244, 269, 272, 311 against the CI door's own comments; they are its words (apart from D25:243's one misquote, A2). The quotes from doors 4549–4553 and 4535/4536 are largely hand-back text (Could not verify).

## Check 6: the walls

- **Sealed paths:** I parsed the `SEALED` literal (12 entries) from `tools/session.py:108` with `ast` and intersected it with the 13 diff paths: **none**.
- **Hold-close:** the added lines mention `founder-lane` 4 times, `sealed-lane` 4 times and `ANSWERS` 2 times. All 10 are exclusion arguments quoted in the agents' own wall statements, or test names (`…_ANSWERS_…`). None is a path read or a content leak. I opened no walled path, and none of my searches printed a line from one.
- **Fictional data:** 0 email and 0 phone hits by the register's scanner. The account name is B1. I found no real person's name in the added lines apart from inside the account name.
- **Vault:** nothing from the vault appears.

## BLOCKING

**B1. The landing puts the build machine's account name, a person-data class by the campaign's own rule, into seven new files, and its message says the opposite.** The class comes from records door 4537, B4, as main's disclosures word it: "a person-data class by shape". The limit note in this same landing says at `exchange/HANDOFF-2026-09-25-limit.md:29` "evidence copies now land with `~`". The account name occurs 15 times, on 11 added lines:

- `exchange/HANDOFF-2026-09-25-limit.md:3`
- `exchange/investigations/dispositions-G1-INV-4540.md:3`, `:5` (2), `:9` (2)
- `exchange/investigations/dispositions-G2a-INV-4541.md:3`
- `exchange/investigations/dispositions-G2b-INV-4542.md:3` (2)
- `exchange/investigations/dispositions-G3b-INV-4518.md:5`
- `exchange/investigations/dispositions-G6a-INV-4538.md:7`, `:11` (2)
- `exchange/investigations/dispositions-G6b-INV-4539.md:5`, `:17`

It sits inside home-directory and scratchpad paths, unredacted. None of the nine new files carries a first-line disclosure. All nine blobs equal the evidence branch's unredacted copies, so the redaction step never ran. The message's sentence "each evidence copy disclosing any redaction of the build machine's account name on its first line (records door 4537, B4)" is literally vacuous and false in the sense a reader takes from it. The deterministic checker passed only because check 5 reads email and phone shapes, not names. **Cure, the orchestrator's to dispatch:** re-cut with `copy-report.py`'s redaction applied to the new files (the extended files need none: 0 occurrences in their appended bytes), with each disclosure counted on its first line and the message restated from the result.

**B2. Doctrine §8.8 admits four tests to E\* on a citation that the repository cannot follow at the landed commit, and so does the docket line that announces it.** `exchange/TESTING_DOCTRINE.md` §8.8, first bullet, says "the four console refusals are named in its section appended 2026-09-25 18:58 IST" of `exchange/investigations/dispositions-G5-INV-4520.md`. D25:305 says the same ("its appended section, 18:58 IST"). At the tip, that file has no such section: `grep -n '18:58'` finds none, and `git grep 'The count is four'` finds only the docket and the doctrine. The section exists only on the evidence branch's prepared copy (lines 988–1018), and this landing does not carry it. The names themselves are copied exactly (items 20–23 against that section's rows 1–4), so the fault is the record's evidence, not its substance. But E\* is the governing list that decides deletions under rulings 99 and 110. As landed, a reader on `main` who follows the citation finds nothing, which is §3.18's "a claim about [a file] that one search … refutes". This brief also assumed the section was on main. **Cure:** carry G5's appended section to main as a byte-prefix extension of main's copy, in this landing or before it, so the citation holds at the commit that makes it.

**B3. Four population labels the docket attaches to register figures are false, though the figures themselves are copied right.** Every one comes from `exchange/digests/cost-ledger-2026-09-25.md`, whose cumulative figures include each agent's first run.

- D25:252 says "maker 4534 674,530 tokens across §10–§16". The register's 674,530 is cumulative from row `4534` (288,142, "five commits red-first (9f6dbe81 … d1deb55e)"), which is §1–§9 of `evidence/makers/m2b-m3b-2026-09-25/MAKER-4534.md` ("## 10 · The cure" begins §10). §10–§16 is 674,530 − 288,142 = 386,388.
- D25:252 says "door 4535 561,836 across seven checks". 561,836 spans eight rows (`4535` plus re-checks 1–7; 269,526 + 84,742 + 41,620 + 34,595 + 47,517 + 24,177 + 28,139 + 31,697).
- D25:252 says "bypass door 4536 599,422 across six". 599,422 spans seven rows (`4536` plus re-checks 1–6).
- D25:236 says "doors 4535 ×4 checks (478,000 cumulative)". 478,000 spans five rows (`4535` plus re-checks 1–4), while its neighbour "4536 ×4 (458,681)" does count four rows including the first.

These are the family §3.15 names ("a number true of one population stated as true of another"), and they falsify the message's "Every figure … was copied from the report or the harness". **Cure:** a dated correction line pointing back to D25:236 and D25:252, with each label restated from the register rows it sums.

**B4. Two appended docket lines say part 7d (#236) carried records door 4537's report. It did not, and that report is not on main at all.** D25:239 says "#236 …: dispositions-G4b… G5… G8… — … and records door 4537's report on the whole seventh landing (REFUSED, REFUSED, SAFE on 85b84eeb)", and D25:238 says "door 4537's report lands with part 7d". `gh pr view 236 --json files` gives exactly `dispositions-G4b-INV-4519.md`, `dispositions-G5-INV-4520.md`, `dispositions-G8-INV-4521.md` and `session/HANDOFF_LOG.md`. #236's own body names only "the investigation reports named in the subject". `git ls-tree -r --name-only origin/main | grep 4537` is empty, and the report's text ("Both messages are lists measured from the hunk") appears on `origin/main` only in the docket. The report exists at `exchange/session-prepared-2026-09-25/doors/records-7-DOOR-4537.md` on the evidence branch. D25:244 ("the seventh records landing is whole on main in four parts") and the evening note's table row for #234–#236 lean on the same belief. This landing makes the false statement of record and does not correct it. **Cure:** a dated correction line pointing back to D25:238–239. Landing door 4537's report, which the record cites as the law for B1's class, is the orchestrator's decision.

## Advisory

- **A1. The doctrine puts quotation marks around words the source does not contain.**
  - §8.8 renders G5's reason for the other five tests as `"ran no route handler … Their refusals are Python \`ValueError\`s …"`.
  - The source (the evidence copy, the "Why the other five do not qualify" paragraph) reads "None of them ran any route handler".
  - The meaning is kept, but this is the shape of THE_HANDOFF §8's ledger entry on quotation marks around compressed text.
- **A2. D25:243 misquotes the CI door on #236.**
  - The docket has "two distinct objects named for the same review".
  - The door's comment (line 77) has "two distinct objects named for the same role — the door review this landing rests on" (and at line 161: "two distinct shas named for the one review").
- **A3. D25:316 says shard 3 of #246's run "FAILED after the close". It failed before.**
  - Job 108168113193 completed at 2026-09-25T17:10:40Z; #246 closed at 17:10:49Z.
  - What followed the close was the oracle's `success-condition` job, failing at 17:13:39Z.
- **A4. "The seven investigation reports of the fan-out's second wave" (the message, the log line and the PR title's "second-wave") includes G3b, whose own title reads "ruling 99's fan-out, wave 1 (INV-4518) — FINAL".** Six of the seven say wave 2.
- **A5. The PR #248 title is not the commit subject (THE_HANDOFF §4.7 item 4).**
  - The title adds "(E\* = 195)" and "(the fan-out whole)".
  - The body equals the commit body apart from the trailers.
- **A6. The `Landing-Basis: unattended` trailer names no checker.**
  - §4.7 item 8 asks the records door to "check that the landing names which checker signed".
  - With a rebase merge, only the commit lands, so the checker (this door, or its successor on a re-cut) can be named only in a re-cut commit.
- **A7. `exchange/HANDOFF-2026-09-25-evening.md` has two problems.**
  - It says it was "Written by the hand at 2026-09-25 19:20 IST", yet it records #245 as merged and "main is `96a6c051`". gh gives #245's merge as 14:11:18Z = 19:41 IST.
  - Its #245 row says the CI door "could not judge (a stopped run, not a verdict)". The door's comment gives a timeout, a point D25:311 corrects in the docket but not in the note, which lands uncorrected.
- **A8. D25:312 drops a hedge inside an ellipsis.**
  - It renders G6b as "The weightiest … RLS policies and spine_app BYPASSRLS".
  - The source (G6b:236) reads "The weightiest, on my reading: RLS policies …". The elided words are the investigator's qualifier.
- **A9. D25:298 says "Its table, copied:" but reformats it.**
  - The rows are joined by " · " and the test-function-lines column is dropped, all inside quotation marks.
  - Every count is right (242 … 2; total 489).
- **A10. Outside this diff, the same nine unredacted blobs are already on the remote on the evidence branch.**
  - The path is `origin/claude/checkpoint-continuation-20260923`, under `exchange/session-prepared-2026-09-25/` and `exchange/HANDOFF-*`.
  - Whether that remote is public, and what B1's class asks of an append-only working branch, is the orchestrator's and the founder's to weigh. I report the fact only.

## Could not verify

- For 61 of the 152 quoted spans in the 36 docket lines that quote today's door and maker reports on main, I could not verify the wording against the repository. They are not in the landed report text, and most come from the agents' hand-back messages ("Copied from the hand-back", D25:246), which the repository does not hold. The figures in them that I could find in the reports hold (check 2).
- Quotes from maker 4547 and door 4553 (D25:286–288, 296) could not be checked: their reports are not on main, because #246 and #247 closed unmerged.
- The hand's own measurements could not be checked without running what the brief does not name: the ledger counts at `9eebc2f6` (D25:229), the throwaway-worktree verifications, the load figures, the 429 times and the security-review flags.
- I could not establish that "the deletion batch is in four makers' hands" beyond D25:314.
- The partition of #247's shard 3 (D25:317: "22 modules in one process", journey 4 alone asserting `needs_operator`) is the hand's reading and is not checked here. I checked only the log lines of #246's shard 3, and I did not read `shard3-247.log`.
- My own slips, disclosed:
  - One read-only command began with `cd /` before a loop over absolute paths.
  - Two `grep -o` context searches failed on this machine's `ugrep` ("exceeds complexity limits"), and I redid them in Python.
  - One `echo ====245` failed under zsh's `=` expansion.
  - Two `rev-parse "$B:exchange/…"` calls were mangled by zsh's `:e` modifier and redone as `${B}:…`.
  - None of these touched a worktree or any record.

## Cost

- Tokens: about 216,000 by my session counter (15,000,000 at the start and 14,784,xxx at writing; the counter's own reading, not a sum).
- Tool uses: 66.
- Wall time: 2026-09-25T17:25:54Z to about 17:42Z UTC, roughly 16 minutes.
- No agents spawned. I did not run the full oracle, the gate or `check_landing`, and I made no push, merge or comment.
- I removed the throwaway worktree after writing this report (`git worktree remove`).

REFUSED

## Re-check of 91a110bc (#249)

### R0. What was run

Re-check by door 4562 (Opus 5.5, xhigh), which made nothing in this landing and spawned no agents. After `git fetch origin` at 2026-09-25T17:51:06Z, the tip was `origin/claude/land-records-8v2-2026-09-25` = `91a110bc1f037e532e59148aca848963516972c7`, one commit, with parent and merge-base `96a6c05129f70a03cc4f224ec58ea096cd113305` = `origin/main` (unmoved). I worked in a throwaway detached worktree of that tip, and nothing was written into it (`git status --porcelain`: 0 lines before removal).

The evidence sources were:
- the evidence branch `origin/claude/checkpoint-continuation-20260923` at `facf9675`;
- the first cut `0e42595d`;
- the hand's cut sources (`copy-report.py`, `cut-records-8v2.sh`, the register source).

`git diff --name-status origin/main HEAD` shows 16 paths: 5 `M` (the docket, the doctrine, the register, G5, the log) and 11 `A` (the two door reports, the two notes, the seven reports). `--numstat` shows 8,527 added lines and 0 deleted. Written 2026-09-25T18:13:17Z.

### R1. The four grounds at 91a110bc

| ground | state | evidence |
|---|---|---|
| B1 (the account name unredacted; the message false in effect) | **CURED in the bytes.** The account of the cure is B5. | The account name, in any letter case, occurs 0 times in the 8,527 added lines (`grep -o -i`), and so does its first-name part. Twelve copies went through `copy-report.py`. A script over all twelve found each one byte-equal to its evidence-branch source with the redaction applied, plus the first-line header when its count is non-zero. The seven headers count 1 · 5 · 1 · 2 · 1 · 3 · 2 = 15 (the limit note, G1, G2a, G2b, G3b, G6a, G6b), as my first round counted. In every source the count in any case equals the count in the two path shapes, so no third shape was missed. |
| B2 (§8.8's four names cite a section not on main) | **CURED** | main's 169,090 bytes of G5 are a byte-prefix of the tip's (cmp 0). The 6,984 appended bytes are the evidence copy's section; it has 0 occurrences, so redaction changes nothing. `## Appended 2026-09-25 18:58 IST (13:28Z): …` is at G5:990 and "The count is four, the same four §0 counted." at :1003. All 5 quoted spans in §8.8 are found in G5 at the tip (markup ignored), so the citation now holds at the commit that makes it. |
| B3 (four population labels false) | **CURED** | D25:327 restates each label as I measured it. The hand's fifth finding holds: register L65 reads 28,139 (530,139 cumulative) after 502,177, and 502,177 + 28,139 = 530,316. A chain check of the whole register finds that −177 and one further gap (A12). |
| B4 (7d did not carry door 4537's report) | **CURED** | D25:328 points back to 238–239. `evidence/doors/records-7-2026-09-25/DOOR-4537.md` is byte-equal to the evidence copy `…/doors/records-7-DOOR-4537.md` (0 occurrences, so no header). `evidence/doors/records-8-2026-09-25/DOOR-4562.md` is byte-equal to this file as it stood before this section. |

### R2. The advisories at 91a110bc

| advisory | state |
|---|---|
| A1 | CURED. §8.8 now quotes "None of them ran any route handler … Their refusals are Python `ValueError`s …", and both segments are verbatim at G5:1014. The edit is in place in the §8.8 draft, which was never on main; main's 18,619 bytes are still a byte-prefix of the doctrine. |
| A2 | CURED at D25:329. The #236 comment carries "two distinct objects named for the same role — the door review this landing rests on" (1 match). |
| A3 | CURED at D25:329 (17:10:40Z against 17:10:49Z). |
| A4 | CURED in the message, the log line and the PR title. D25:320, which is new in this landing, still says "seven second-wave" (A11). |
| A5 | CURED. The PR title equals the commit subject, and the PR body equals the commit body without its trailers, plus the footer. |
| A6 | CURED. Landing-Basis names "records door 4562 (REFUSED 0e42595d on four grounds, cured here; its re-check of this cut precedes the merge)". |
| A7 | CURED. The stamp names its amendments and the #245 merge at 19:41 IST (gh 14:11:18Z). The #245 row says the 2,800-second hard timeout. |
| A8 | CURED at D25:329. The words stand at G6b:238 at this tip. |
| A9 | CURED at D25:329. |
| A10 | RECORDED at D25:325 as a fork for the founder. Its counts are exact (A13). |

### R3. The other checks

- **Byte-prefix, driven by cmp** (`head -c <main size> <tip file> | cmp - <main copy>`):

```
exchange/DOCKET-2026-09-25.md                        main=56799   tip=163042  appended=106243 cmp_exit=0
exchange/TESTING_DOCTRINE.md                         main=18619   tip=24363   appended=5744   cmp_exit=0
exchange/digests/cost-ledger-2026-09-25.md           main=17292   tip=44563   appended=27271  cmp_exit=0
exchange/investigations/dispositions-G5-INV-4520.md  main=169090  tip=176074  appended=6984   cmp_exit=0
session/HANDOFF_LOG.md                               main=113998  tip=114590  appended=592    cmp_exit=0
```

  The log line is one blank separator and one entry at 23:18 IST. It comes after the 18:52 entry and matches the author date `23:18:57 +0530`.
- **Against the first cut and the evidence branch.** 0e42595d's docket and register are byte-prefixes of this tip's: #248's lines are unchanged, and the docket gains D25:320–329. The tip's docket and register are byte-prefixes of the evidence branch's at `facf9675`, which has since added two docket lines. The doctrine at the tip is the evidence branch's blob.
- **The docket's quotations of this report.** D25:324's four B quotations run 446, 1,266, 253 and 1,277 characters. Each is verbatim in my landed report. They copy each heading and the sentences after it, not the heading alone. The same line's 'What holds' and 'Could not verify' quotations are not from my report (B6).
- **The message, sentence by sentence.** These are true: the re-cut and its four grounds, each accounted in D25:325–328; B3 and B4 as stated; the advisories' cures (R2); A10's counts; "byte-prefix extensions … (cmp at the cut)"; the new files and G3b named as wave 1's final report; "no product, test or map file moves" (16 paths, none under `packages/`, tests or the map); and "corrections stand as dated lines pointing back". These are false: three sentences on the redaction and the guard (B5), the sentence on quotations (B6), and "had landed unredacted" (A11).
- **Walls.**
  - `SEALED` (12 entries, `tools/session.py:108`, parsed with `ast`) ∩ the 16 paths = ∅.
  - No walled path is in the diff.
  - The added lines mention `founder-lane` 6 times, `sealed-lane` 6, `ANSWERS` 5, and `DOSSIER`, `sheets/` and `.env` once each. The two door reports add door 4537's exclusion pattern (`DOOR-4537.md:50`) and my own count sentence (`DOOR-4562.md:96`). The rest are the investigations' exclusion statements that my first round read. None is a path read or a content leak.
  - `non_fictional_pii` over the 8,527 added lines finds 0 hits.
- **CI at 18:09Z.** The oracle's six shards and its success-condition passed, and the deterministic checker passed. The CI door posted "THE DOOR COULD NOT JUDGE" (exit 2 → COMMENT; its check reads fail). #249 is open and mergeable.

### BLOCKING at 91a110bc

**B5. The landing's account of how B1 and B2 were cured says this landing carries disclosures and a guard that its bytes do not.** One look refutes each of the following.
(1) D25:326 says G5's appended section was "redacted and its own disclosure line prepended", and the message says "the section redacted and disclosed". The 6,984 appended bytes begin `\n---\n\n## Appended 2026-09-25 18:58 IST` and hold no disclosure line (`grep -c 'Landed copy, appended section'` → 0). The section had 0 occurrences, and `copy-report.py` writes that line only when the count is non-zero (`if n_tail:`).
(2) The message says "every copy in this landing is redacted and discloses its count on its first line, whatever its path", and the log line says "every copy redacted and disclosed". Seven copies carry a first-line count. The five with nothing to redact carry none (`… if n else b""`): the evening note, G4a, G5's section, DOOR-4537 and DOOR-4562. G5's first line is main's disclosure of the 7d copy.
(3) The message says "the cut refuses if any copied file still carries the account name". The guard in `cut-records-8v2.sh` loops over `git status --porcelain | awk '{print $2}'` and tests `[ -f "$W/$f" ]`. Porcelain lists a new untracked directory as a single `?? dir/` line (in a scratch repository: `?? newdir/`). `evidence/doors/records-7-2026-09-25/` and `evidence/doors/records-8-2026-09-25/` have 0 entries on main, so both door reports were never scanned.
The substance holds: no person-data lands (R1). What is false is the record of the cure, the part my first round refused as "false in effect". D25:202's lesson says "a landing message is generated from the bytes, never written from memory", and `copy-report.py` printed the true counts at the cut. **Cure:**
- Restate those sentences from the printed counts: seven copies redacted, 15 occurrences, each disclosed on its first line; five had none and carry no line; G5's section had none.
- Add a dated docket line correcting D25:326 that also points back to D25:320 (A11).
- Make the guard's claim true (`--untracked-files=all`, or scan `git diff --cached --name-only` after `git add -A`), or drop the claim.

**B6. The message's new sentence on quotations is false at the three lines I checked, one of them the line that reports this door.** The sentence reads: "where a docket line quotes an agent's hand-back message rather than its landed report, the line says "handed back" or "copied from the hand-back"".
- D25:324 quotes 'Could not verify: 61 of 152 quoted spans …' and, under "What holds, copied:", 'main's bytes are a byte-prefix of the tip's …, with zero deletions' and 'the nineteen names from G5's §2 match the doctrine's list exactly …'. All three are my hand-back's words. My report, which lands beside it in this same commit, contains none of them (markup ignored). The only "hand-back" in the line sits inside my quoted words.
- D25:262 reads 'Copied: "B1 is cured. Both of my forged approvals now fail at leg ③, line 255"; "B2, new and blocking. Leg ③ stores the approvals in a dict keyed…"'. Door 4549's landed report (`evidence/doors/m4-j5-2026-09-25/DOOR-4549.md`) words its B2 "**B2. Leg ③'s approvals are a dict keyed by notice id, …**". Neither that report nor any file in the tree, on the evidence branch's prepared copies or among the hand's scratch reports carries "Both of my forged approvals now fail at leg".
- D25:293 quotes maker 4545: "Leg ③ now refuses two real forgeries: …". Neither `evidence/makers/m4-j2-2026-09-25/MAKER-4545.md` nor any other file in the tree, the evidence branch's prepared copies or the hand's scratch reports carries that phrase.
None of the three lines says "handed back" or "hand-back" outside the quoted words. The quotations may be faithful to the messages. What is false is the sentence about them, the one sentence this re-cut added to answer my first round's could-not-verify. This is the family of my first round's B3, a universal in the landing message that one search refutes. **Cure:** add a dated docket line pointing back to D25:262, 293 and 324 that names their quotations as hand-back text, and restate the message's sentence from a measurement, or drop it.

### Advisory at 91a110bc

- **A11. Three statements that this re-cut corrected elsewhere, or only in part, still stand.**
  - D25:320 (22:53 IST), new in this landing, says #248's copies were "new with their first-line redaction disclosures". It also calls the seven reports "second-wave". D25:325 corrects the substance but does not name D25:320.
  - The evening note's #234–#236 row ("the seventh landing whole on main in four parts") and D25:244 keep the belief that D25:328 corrects at 238–239 only. The seventh landing's record is whole only once this part carries door 4537's report.
  - The message says the copies "had landed unredacted". #248 never merged; they were cut, not landed.
- **A12. The register has two more gaps of the kind B3's fifth item names.**
  - L49 (door 4537, third re-check) reads 29,948 (381,075 cumulative). The only earlier 4537 row is L45's 288,885 (on main), and 288,885 + 29,948 = 318,833. That leaves 62,242 tokens in the cumulative with no row, among them door 4537's re-check of 6ccd6c75 (REFUSED, D25:209, 243).
  - L49 was already in #248. I did not recompute the chains in my first round.
  - The same script finds no other mismatch among 87 rows in 29 agents' chains. Twenty rows in other formats are not chained.
  - Maker 4558's row (L108) lands as a placeholder, "(harness figures at hand-back)" with empty cells, although D25:322 records its hand-back at 22:57 IST, before the cut.
- **A13. The founder's fork: the hand's figures hold, and one related shape is outside them.**
  - Case-sensitive, the account name stands on `origin/main` in exactly 327 files, 1,073 occurrences (285 `evidence/`, 29 `exchange/`, 7 `evals/records/`, `GROUNDWORK_VERIFICATION.md`, `session/STATE.toml` and the four `session/harness/` notes).
  - Main at 02:48Z (`d68cc7ad`, the base of door 4537's B4) had the same 327 and 1,073. Nothing was added since.
  - Case-insensitive, the count is 328 files and 1,088 occurrences. The other 15 are the GitHub handle, the same string in mixed case, in 11 files, for example `evidence/cloud/ALLOWED-inventory.md:400`, `:405` and `exchange/RULINGS_2026-09-24.md:1469`, the one file outside the 327. Whether the class covers it is the founder's to weigh.
  - D25:325 says the fork "is in the digest". No digest on the evidence branch at `facf9675`, nor the hand's draft digest, carries it yet.
- **A14. My first report, as it lands here, needs three notes.**
  - Its path:line citations into the seven reports are to 0e42595d's copies. Six now carry a two-line header, so for example G6b:236 is G6b:238 here, and B1's list of positions names lines that are now redacted.
  - Its B3 set eight of door 4535's figures beside 561,836. Those eight sum to 562,013. I did not see the register's −177 at L65, and the hand did.
  - Its cost figures (about 216,000 tokens, 66 tool uses) are my tally. The register's row (L110) copies the harness's 228,066, 94 and 16 min 2 s, labelled "(harness)", and those are the measurement.

### Could not verify at 91a110bc

- Figures the record takes from hand-backs or the harness, because neither is in the repository:
  - B3's fifth item, "copied from the door's hand-back as it wrote them";
  - D25:322–323;
  - my own register row.
- D25:320's `check_landing` "all five checks clean" on #248. I did not run the checker, and the brief names no such run.
- How far B6 reaches beyond its three lines. A scan of D25:202–329 found 134 of 369 quoted spans absent from the tip's record (the docket excluded) and from the saved PR comments. The scan is too noisy to count: nested quotation marks, the founder's words and harness messages all register as absent. The three lines named in B6 are checked by hand. Any others are candidates only.
- That door 4537's landed report is the text the door wrote. It is byte-equal to the evidence branch's copy and to the hand's scratch copy, and I have nothing earlier to compare it with.
- The first round's could-not-verify items stand.

### Cost of the re-check

- Tokens: I cannot give a figure. The counter in my view read 14,773,377 left when the re-check began and has not refreshed since. The harness's figure governs.
- Tool uses: about 63 by my own tally, which is not a measurement (A14).
- Wall time: 2026-09-25T17:51:06Z to 2026-09-25T18:13:17Z.
- No agents spawned. No push, merge, comment or pull request action. I did not run the oracle, the gate or `check_landing`.
- The throwaway worktree is removed after this section is written (`git worktree remove`).
- Scratch files are in my session scratchpad under `4562r/`. The harness moved this session's scratchpad, and the first round's files remain in the hand's scratchpad under `4562/`.
- I read the hand's cut sources there (`copy-report.py`, `cut-records-8v2.sh`, the register source, two digests). Nothing was written there except this section.
- Slips, disclosed:
  - Two commands put a `cd` in a chain (`cd /` before `gh pr view`, and `cd <scratch>` before the PII scan). Both were read-only.
  - Two `git grep` counts of the account name over `origin/main` ran without the walled-path exclusions. 43 walled paths are tracked on main, the result sets held none of them, and no line from one was printed.
  - zsh's `:e` modifier mangled one `$E:exchange/…` and zsh's `=` expansion broke one `echo`; both were redone.
  - `ugrep` refused one context search on complexity; it was redone in Python.
  - One `$?` read after a command substitution was redone with the exit status captured explicitly.
  - The register-chain script ran twice wrong (a wrong cell, then a None format) before the run reported above.

REFUSED
