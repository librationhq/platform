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

## Round 3: re-check of 32eb2789 (#250)

### Q0. What was run

Round three by door 4562 (Opus 5.5, xhigh), which made nothing in this landing and spawned no agents. After `git fetch origin` at 2026-09-25T18:18:35Z, the tip was `origin/claude/land-records-8v3-2026-09-25` = `32eb2789a5049b40ef0f609673174c46580d5627`, one commit, with parent and merge-base `96a6c05129f70a03cc4f224ec58ea096cd113305` = `origin/main` (unmoved). I worked in a throwaway detached worktree of that tip, and nothing was written into it.

The sources were:
- the evidence branch at `a29fc4f6`;
- the second cut `91a110bc`;
- the hand's `cut-records-8v3.sh` and the lines it captured (`copies-records-8v3.txt`).

The diff has 16 paths: 5 `M` and 11 `A`, the same paths as #249. It adds 8,676 lines and deletes 0. Against 91a110bc:
- 11 files are the same blob.
- My report and the docket are byte-prefix extensions: my second round appended, and D25:330–340.
- Three files changed in place: the evening note, the register and the log line.

Written 2026-09-25T18:28:54Z.

### Q1. The six grounds at 32eb2789

| ground | state | evidence |
|---|---|---|
| B1 | **CURED** (unchanged) | The account name, in any case, occurs 0 times in the 8,676 added lines, and so does its given-name part. All twelve copies are byte-equal to their sources at `a29fc4f6` with the redaction applied, plus the first-line header when the count is non-zero. |
| B2 | **CURED** (G5 unchanged) | main's 169,090 bytes are a byte-prefix (cmp 0), and 6,984 bytes are appended. |
| B3 | **CURED** (D25:327 unchanged) | |
| B4 | **CURED** | DOOR-4537 is unchanged. `evidence/doors/records-8-2026-09-25/DOOR-4562.md` is byte-equal to this file as it stood at the end of round two (309 lines, both rounds). |
| B5 | **CURED** | I extracted the generator block from `cut-records-8v3.sh` and ran it over the captured lines with 15 scanned. It printed "12 copies; 7 redacted; 15 occurrences", and its whole message equals the commit's. The copy account matches the bytes: seven first-line counts summing to 15, four copies with none and no line, and G5's appended section with 0 occurrences and no line. The guard reads `git status --porcelain --untracked-files=all` and prints its count. 15 = 4 modified + 11 new, since the log line is written after the guard. D25:338 points back to 320 and 326, and both of its quotations are verbatim there. |
| B6 | **CURED as stated** | The v2 sentence is gone. D25:339 names D25:262, 293 and 324's "What holds" and "Could not verify" spans as hand-back text, and its quotations are verbatim in those lines and in DOOR-4549.md. Its last sentence brings in a new rule (B7). |

### Q2. The advisories at 32eb2789

| advisory | state |
|---|---|
| A1–A10 | As in round two (cured or recorded); the bytes behind them are unchanged. |
| A11 | CURED. D25:338 corrects 320, D25:340 corrects 244, the evening note's #234–#236 row is amended before landing (the note is not on main), and the message says "had gone in". A residue remains in D25:340 (A17). |
| A12 | CURED. The derived row is added at the tail, and 4558's row is filled. Q3 gives the lawfulness, and A16 the residues. |
| A13 | RECORDED at D25:340 and in the message. With the walls excluded, the counts hold at `d68cc7ad` and at `origin/main`: 327 files and 1,073 occurrences case-sensitive, 328 and 1,088 in any case. The handle was also on main before door 4537's B4. A residue remains (A18). |
| A14 | The notes land with my report. |

### Q3. The two register questions

- **Is filling a row that has not landed, in place, lawful?** **Yes.**
  - The append-only law binds landed bytes, and main's 17,292 bytes of the register remain a byte-prefix (cmp 0).
  - The register's own header, line 1 and already on main, says "every dispatch writes its row before the agent starts". A row therefore exists before its figures do, and completing it before it lands is the register's stated procedure.
  - The placeholder survives in the evidence branch's history and in #249's cut (`91a110bc`, L108).
  - It is lawful only while the row is off main. Once a row lands, only a dated row or line can correct it.
  - The fill is disclosed for its figures (the message and D25:340). It also rewrote the row's outcome cell, and nothing says so (A16).
- **Is a derived figure labelled as derived lawful?** **Yes, under THE_HANDOFF §3.18** ("A figure in a record is produced by a command over its source … and the command is kept beside the figure").
  - The row keeps 381,075 − 288,885 − 29,948 = 62,242 beside the figure and labels the cell "(derived, see task)".
  - It says "not recovered" where it has nothing.
  - I re-derived it (§3.4), and door 4537's chain now closes: 288,885 + 62,242 + 29,948 = 381,075.
  - Two conditions follow. First, the header defines the register's tokens as "from the harness's task notifications", so the row's own label is what keeps it honest, and the label is there. Second, §3.15 requires that the sentence announcing the register's figures change with them, and it did not (B7).

### Q4. The other checks

- **Byte-prefix, driven by cmp:**

```
exchange/DOCKET-2026-09-25.md                        main=56799   tip=177113  appended=120314 cmp=0
exchange/TESTING_DOCTRINE.md                         main=18619   tip=24363   appended=5744   cmp=0
exchange/digests/cost-ledger-2026-09-25.md           main=17292   tip=50103   appended=32811  cmp=0
exchange/investigations/dispositions-G5-INV-4520.md  main=169090  tip=176074  appended=6984   cmp=0
session/HANDOFF_LOG.md                               main=113998  tip=114637  appended=639    cmp=0
```

  The log line is one entry at 23:47 IST, after the 18:52 entry, and matches the author date `23:47:14 +0530`. It says "the copies redacted where the account name occurred and disclosed on those copies", which is true.
- **The four new docket lines against my report's words.**
  - D25:337's six headings (B5, B6, A11–A14) are verbatim in my report. Its "Its R1, copied" is not (A15).
  - D25:338's and 339's quotations of D25:262, 293, 320, 324 and 326 and of DOOR-4549.md are verbatim, and their facts hold. The exception is 339's last sentence (B7).
  - D25:340's facts hold, apart from "landed on #249" (A17) and the digest (A18). Its quotation of the evening row's old words is, by design, no longer in the landed note.
- **The message, sentence by sentence.** These are true:
  - the three cuts and their grounds;
  - B1–B5 as stated;
  - B6's first two clauses and "61 of 152 spans unmatched";
  - the advisories' dispositions;
  - A13's counts;
  - the copy account and the guard's 15 paths (generated, and matched to the bytes);
  - the three extensions (+120,314, +5,744, +32,811, each a byte-prefix);
  - E\* = 195;
  - the seven reports with G3b as wave 1's final report;
  - "the deletion batch's four shares are built and with their doors" (D25:331: 4554 and 4555 handed back, doors 4565 and 4566 dispatched; D25:334: 4556 and 4557 handed back, doors 4569 and 4570 dispatched);
  - "no product, test or map file moves".

  Two are false: the parenthetical rule on "copied" and the closing "Every figure … was copied" (B7). "Go to the founder as a fork in the 09:00 IST digest" reads as intent (A18). The PR title equals the commit subject, the body equals the commit body without its trailers, plus the footer, and Landing-Basis names both refusals.
- **Walls.**
  - `SEALED` (12 entries, `tools/session.py:108`) ∩ the 16 paths = ∅, and no walled path is in the diff.
  - The added lines mention `founder-lane` 7 times, `sealed-lane` 7, `ANSWERS` 6, and `DOSSIER`, `sheets/` and `.env` twice each. Each is one more than at 91a110bc, and the extra one is my round-two count sentence, now landing in DOOR-4562.md.
  - `non_fictional_pii` over the 8,676 added lines finds 0 hits.
  - My account-name counts this round excluded the walled paths.
- **CI at 18:25Z.** The deterministic checker passed. Shard 6 of 6 passed and shards 1–5 were pending. The CI door commented (exit 2 → COMMENT). #250 is open and mergeable.

### BLOCKING at 32eb2789

**B7. The message's two sentences on where the docket's and the register's words and figures come from are each refuted by this landing's own bytes.**

(a) The message's parenthetical "where a line says "copied" without naming a report, the source is the hand-back" is also D25:339's last sentence: "Where a docket line says "copied" without naming a report, the source is the agent's hand-back message." It fails at the lines that report this door:
- D25:324 says "its headings copied:" and names no report. Its four B quotations are verbatim in my landed report, and my first hand-back worded the grounds differently (for example "The build machine's account name lands 15 times, on 11 lines, in 7 of the 9 new files").
- D25:337 says "its headings copied:", "Its R1, copied:" and "headings copied:" and names no report. My second hand-back was the report's path alone, so every word it quotes comes from the report.
- D25:321 says "Copied:" and quotes the CI door's review on #247, which is not a hand-back message. Its words are in that review ("eight legs, in the module"; "the universal that the carried door report A6 measured false").

(b) The closing sentence reads: "Every figure in the docket and the register was copied from the report, the hand-back or the harness that produced it, as each line says". It is false for the register row this same message announces as "derived by subtraction and labelled so" (62,242). It is also false for the two time labels in A15 and A16, which nothing was copied from. This is §3.15's second site: the population of figures changed, and the sentence that announces it did not. The docket's corrections at D25:327 already carried derived arithmetic under the same sentence at 91a110bc, and I did not flag it then.

This is the third form of one failure. Round one's B3 falsified a universal about the figures, and round two's B6 a universal about the quotations. Here one universal is replaced by another, and neither was produced by a command over the lines it describes (§3.18). The substance under both sentences is sound. **Cure:**
- Drop the parenthetical rule from the message, and add a dated docket line pointing back to D25:339's last sentence.
- State only what was measured, for example: "the docket quotes agents' hand-back messages as well as their landed reports; D25:262, 293 and 324's 'What holds' and 'Could not verify' spans are hand-back text (D25:339)".
- Give the closing sentence its derived figures ("… or derived from such figures by the arithmetic its line shows"), or drop "every".

Nothing else in this landing needs to change for SAFE.

### Advisory at 32eb2789

- **A15. D25:337, the line that reports this door, carries two slips.**
  - "Its R1, copied: "The substance holds: no person-data lands."" is my B5's sentence, not R1's. My text reads "The substance holds: no person-data lands (R1).", so the quotation drops "(R1)" and closes on a period my text does not have there.
  - "the docket's 02:xx IST lesson at line 202": D25:202 is stamped 08:40 IST.
- **A16. The register's new and filled rows have three residues.**
  - The derived row cites "(docket 12:1x IST lines 209 and 243)". D25:209 is stamped 08:44 IST and D25:243 12:40 IST.
  - The in-place fill of maker 4558's row also rewrote its outcome cell, from "for door 4563" to "for door 4563 (REFUSED on B1; cured by maker 4567)". The added words are true (D25:332, 336), but neither the message nor D25:340 mentions the change.
  - Doors 4565 and 4566 (dispatched 23:21 IST, D25:331) and 4569 and 4570 (dispatched 23:33 IST, D25:334) have no row. The header says every dispatch writes its row before the agent starts, and the evidence branch's register at `a29fc4f6` has none either.
- **A17. Two statements about #249 still stand uncorrected.**
  - D25:340 says maker 4558's row "landed on #249". #249 closed unmerged, so the row was cut, not landed. This is the class of A11's third point, which the message cured as "had gone in".
  - D25:330, new in this landing, describes the v2 guard as "the cut's own check that no changed file carries the account name (0 left)". D25:338 corrects the guard's reach but points back to 320 and 326 only.
- **A18. The fork is not yet in a digest.**
  - D25:340 says "the digest for 09:00 IST carries the fork". No digest on the evidence branch at `a29fc4f6`, and none in the hand's scratchpad, carries 327, 1,073 or 1,088. The 09:00 digest of 2026-09-25 last changed at 08:37 IST, and its one account-name passage concerns the M-3 files.
  - The same line records that D25:325 spoke ahead of the digest, and then does so again.
  - The message's "go to the founder as a fork in the 09:00 IST digest" holds as intent.

### Could not verify at 32eb2789

- The harness's figures in the new and filled register rows, because the task notifications are not in the repository. These include 4558's 281,724, 87 and 23 min 52 s, my second round's 238,682, 66 and 23 min 46 s, and the rows for 4554–4567.
- The hand-back quotations in D25:331–336, from makers 4554–4557, 4561 and 4567 and doors 4563 and 4564. They are not in this landing, and I did not check them against any report.
- That the derived 62,242 is one run. DOOR-4537.md holds two re-check sections (lines 123 and 235), so one run lies between the rows. A run that wrote no section would sit inside the figure unseen.
- D25:330's `check_landing` output for #249. I did not run it; its figures (8,527 lines, 16 files) match my count at 91a110bc.
- Where else B7(a)'s rule fails beyond D25:321, 324 and 337. The scan is as noisy as in round two.

### Cost of round 3

- Tokens: I give no figure. The counter in my view read 14,762,325 left when this round began, and across all of round two it moved by only about 9,800, so it does not track my use. The harness's figure governs.
- Tool uses: about 21 by my own tally.
- Wall time: 2026-09-25T18:18:35Z to 2026-09-25T18:28:54Z.
- No agents spawned. No push, merge, comment or pull request action. I did not run the oracle, the gate or `check_landing`.
- The throwaway worktree is removed after this section is written.
- To test "generated", I ran the hand's own generator block (`cut-records-8v3.sh`, lines between `<<'PY'` and `PY`). I read it first: it reads the captured lines and writes one message file. I pointed it at my scratch copy and my scratch output path.
- Slips, disclosed: one command again put a `cd` into my scratch directory in a chain, before that run. It was read-only as to every repository.

REFUSED

## Round 4: re-check of bbbb8531 (#251)

### P0. What was run

Round four by door 4562 (Opus 5.5, xhigh), which made nothing in this landing and spawned no agents. After `git fetch origin` at 2026-09-25T18:32:19Z, the tip was `origin/claude/land-records-8v4-2026-09-25` = `bbbb8531002fe749266f4a003dc9af87258b9891`, one commit, with parent and merge-base `96a6c05129f70a03cc4f224ec58ea096cd113305` = `origin/main` (unmoved). I worked in a throwaway detached worktree of that tip, and nothing was written into it.

The sources were:
- the evidence branch at `2e2a0682`;
- the third cut `32eb2789`;
- the hand's `cut-records-8v4.sh` and the lines it captured (`copies-records-8v4.txt`).

The diff has 17 paths: 5 `M` and 12 `A`, the new one being `exchange/DOCKET-2026-09-26.md`. It adds 8,834 lines and deletes 0. Against 32eb2789:
- 12 files are the same blob.
- My report (round three appended) and the 2026-09-25 docket (D25:341–342) are byte-prefix extensions.
- The register and the log line changed.
- D26 is new.

Written 2026-09-25T18:38:31Z.

### P1. The grounds at bbbb8531

| ground | state | evidence |
|---|---|---|
| B1–B4 | **CURED** (unchanged) | The account name, in any case, occurs 0 times in the 8,834 added lines, and so does its given-name part. Each of the 13 copies equals its source at the cut with the redaction applied, plus the header when the count is non-zero. Against `2e2a0682`, D26 is a byte-prefix of the evidence copy, which has a fifth line since. The evidence branch's copy of my report is round two's 309 lines (`2b0c29ec`), a byte-prefix of the landed 455 lines, and the landed copy equals my file at the end of round three. |
| B5 | **CURED** | I re-ran the generator block over the captured lines with 16 scanned. It printed "13 copies; 7 redacted; 15 occurrences", and its whole message equals the commit's. The guard's 16 = 4 modified + 12 new. |
| B6 | **CURED** | |
| B7 | **CURED** | The parenthetical rule and "Every figure …" are gone. D26:4 withdraws D25:339's last sentence and gives my three counterexamples. The message now names the hand-back spans of 262, 293 and 324, the one derived figure, the four "in flight" rows and the two in-place corrections, each true of the bytes (P3). The one figure the new sentence carries is B8. |

### P2. The advisories at bbbb8531

| advisory | state |
|---|---|
| A1–A14 | As in round three; the bytes behind them are unchanged. |
| A15 | CURED in D26:4: the R1 misattribution with the dropped "(R1)" named, and line 202 "stamped 08:40 IST". |
| A16 | CURED. The derived row now reads "docket lines 209, stamped 08:44 IST, and 243, stamped 12:40 IST", corrected in place, which is lawful because the row is not on main (Q3 of round three). D26:4 names 4558's outcome cell. Doors 4565, 4566, 4569 and 4570 have rows whose cells read "in flight", with dispatch times matching D25:331 and 334. |
| A17 | CURED in D26:4 ("cut on #249"; line 330's guard description). |
| A18 | CURED. `12f722e0` (2026-09-25 23:50:34 IST, after `a29fc4f6`, on the evidence branch) adds `exchange/digests/2026-09-26-0900.md` (57 lines). It carries 327 files and 1,073 occurrences case-sensitive, 328 and 1,088 with the handle, and 0 occurrences of the account name. |

### P3. The other checks

- **Byte-prefix, driven by cmp:**

```
exchange/DOCKET-2026-09-25.md                        main=56799   tip=179589  appended=122790 cmp=0
exchange/TESTING_DOCTRINE.md                         main=18619   tip=24363   appended=5744   cmp=0
exchange/digests/cost-ledger-2026-09-25.md           main=17292   tip=52077   appended=34785  cmp=0
exchange/investigations/dispositions-G5-INV-4520.md  main=169090  tip=176074  appended=6984   cmp=0
session/HANDOFF_LOG.md                               main=113998  tip=114714  appended=716    cmp=0
```

  - The 2026-09-25 docket ends at D25:342 (23:55 IST, 342 lines).
  - D26 opens with its title line, a blank line and the two 00:00 IST lines. It came through `copy-report.py` with 0 occurrences and so no header.
  - The log line reads 00:01 IST, comes after the 18:52 entry, and matches the author date `2026-09-26 00:01:23 +0530`.
- **The two 00:00 IST lines against my round-three words.**
  - D26:3's seven quotations are verbatim in my report: the B7 heading, the "third form" paragraph, "Nothing else …" and the A15–A18 headings. Its heading's label now says "copied from the report".
  - D26:4's quotations match their sources (D25:339, 330 and 340, my report, the register), and its facts are my round-three findings. The exception is one time label (A20).
- **The message, sentence by sentence.** These are true:
  - the four cuts and their grounds, with my round-three sentence quoted verbatim;
  - B1–B6 as stated;
  - "The docket quotes agents' hand-back messages as well as their landed reports";
  - the three lines' spans named at D25:339 and D26:4, and D26:4's withdrawal of the rule;
  - the midnight turn;
  - the advisories' dispositions and the fork, whose draft now exists;
  - the copy account and the guard's 16 paths (generated, and matched to the bytes);
  - the three extensions (+122,790, +5,744, +34,785);
  - E\* = 195;
  - the seven reports;
  - the deletion batch's four shares and their doors;
  - "no product, test or map file moves";
  - the derived row "says so";
  - the four "in flight" rows;
  - the two in-place corrections of rows not on main (4558's, v2→v3; the derived row, v3→v4; no other register row changed in place);
  - "Corrections to landed lines stand as dated docket lines pointing back" (no byte of main is rewritten, by cmp).

  One is false: "the door matched 61 of 152 quoted spans to landed reports in its first round" (B8). The PR title equals the commit subject, the body equals the commit body without its trailers, and Landing-Basis names the three refusals.
- **Walls.**
  - `SEALED` ∩ the 17 paths = ∅, and no walled path is in the diff.
  - Each hold-close word count is one more than at 32eb2789 (`founder-lane` 8, `sealed-lane` 8, `ANSWERS` 7, and `DOSSIER`, `sheets/` and `.env` 3 each). The extra one is my round-three count sentence.
  - `non_fictional_pii` over the 8,834 added lines finds 0 hits.
- **CI at 18:36Z.** The deterministic checker and the vitest witnesses passed, and the oracle's shards were pending. The CI door failed in 24 s, as on the earlier cuts. #251 is open and mergeable.

### BLOCKING at bbbb8531

**B8. The one figure in the message's new sentence of measured facts is inverted.** The message says "the door matched 61 of 152 quoted spans to landed reports in its first round". My first round, landing in this same commit, says the opposite at `evidence/doors/records-8-2026-09-25/DOOR-4562.md:52`: "found **91 of 152** spans verbatim in the landed reports. The other 61 are not in the landed report text". Three other places in the record give the figure the right way round:
- the v3 message ("61 of 152 spans unmatched in the door's first round");
- D25:324's quotation of my hand-back ("61 of 152 quoted spans in the door and maker lines match no text");
- the register's L110 ("61 of 152 quoted spans matched no landed report text").

The v4 rewrite turned "unmatched" into "matched". That is §3.15's family, a number true of one population stated as true of another. It also breaks §3.18: the figure was retyped, not copied from its source by a command. It sits in the one sentence the hand wrote to state only what was measured, and it attributes the figure to this door, whose review the Landing-Basis names. **Cure:** make that clause read "the door matched 91 of 152 quoted spans to landed reports in its first round; 61 matched none", copied from DOOR-4562.md:52 by a command kept beside it. No docket line carries the inverted figure (0 matches for "152" in D25:341–342 and in D26), so the message is the only site. Nothing else in this landing needs to change for SAFE.

### Advisory at bbbb8531

- **A19. The register's header and its practice disagree on re-checks.**
  - "every dispatch writes its row before the agent starts" is kept for new workers, which is how the four "in flight" rows came to exist.
  - A re-check of an existing worker gets its row on hand-back. Door 4563's re-check, asked at 23:44 IST (D25:336), and this round, asked at 00:01 IST, have none at the cut.
  - Either the header's sentence or the practice should say which (§3.15's announcing sentence).
- **A20. D26:4 dates the digest draft as "00:00 minus a few minutes".**
  - `git log` stamps `12f722e0` at 23:50:34 IST.
  - The label is loose rather than false, but it was not copied from the clock.

### Could not verify at bbbb8531

- The harness's figures in the new rows: door 4568's 168,111, 69 and 29 min 0 s, and my round three's 332,259, 21 and 11 min 17 s.
- Door 4568's hand-back quotations at D25:342, because the hand-back is not in the repository.
- That every quoted span of D25:262 and 293 is hand-back text, the wording I proposed in round three. I traced two spans at 262 and one at 293, one span at each also appears elsewhere in the record, and the hand-backs are not in the repository.
- That none of doors 4565, 4566, 4569 and 4570 had handed back by the cut, which the "in flight" cells assert.
- D25:341's `check_landing` output for #250. I did not run it; its figures (8,676 lines, 16 files) match my count at 32eb2789.

### Cost of round 4

- Tokens: I give no figure, because the counter in my view does not track my use. The harness's figure governs; for round three the register records 332,259.
- Tool uses: about 22 by my own tally.
- Wall time: 2026-09-25T18:32:19Z to 2026-09-25T18:38:31Z.
- No agents spawned. No push, merge, comment or pull request action. I did not run the oracle, the gate or `check_landing`.
- The worktree is removed after this section is written.
- I re-ran the hand's generator block from `cut-records-8v4.sh` after reading it. It wrote only to my scratch path.
- Slip, disclosed: one command put a `cd` into a chain (`cd /dev/null` before `gh pr view`). It failed, so no directory changed, and the command was read-only.
- A second slip, disclosed and corrected before hand-back: I first typed two figures from memory rather than copying them: the log line's appended bytes in P3 as "639+77" (cmp printed 716), and P0's count of unchanged blobs as 13 (the comparison printed 12 SAME). This is the same slip as B8, caught in my own text.

REFUSED

## Round 5: re-check of c84cd882 (#252)

### V0. What was run

Round five by door 4562 (Opus 5.5, xhigh), which made nothing in this landing and spawned no agents. After `git fetch origin` at 2026-09-25T18:41:31Z, the tip was `origin/claude/land-records-8v5-2026-09-25` = `c84cd8826e7e2b54edc4da62ad1a051fc316b3bc`, one commit, with parent and merge-base `96a6c05129f70a03cc4f224ec58ea096cd113305` = `origin/main` (unmoved). I worked in a throwaway detached worktree of that tip, and nothing was written into it.

The sources were:
- the evidence branch at `9e5196af`;
- the fourth cut `bbbb8531`;
- the hand's `cut-records-8v5.sh` and `copies-records-8v5.txt`.

The diff has 17 paths: 5 `M` and 12 `A`. It adds 8,959 lines and deletes 0. Against bbbb8531:
- 14 files are the same blob.
- My report grows from 56,974 to 67,401 bytes, round four appended.
- The 2026-09-26 docket grows from 3,336 to 6,249 bytes, D26:5–8 appended. Both are byte-prefix extensions.
- Only the log line changed.

Written 2026-09-25T18:47:19Z.

### V1. The grounds at c84cd882

| ground | state | evidence |
|---|---|---|
| B1–B7 | **CURED** (unchanged) | The account name, in any case, occurs 0 times in the 8,959 added lines, and so does its given-name part. The 11 new copies other than D26 are byte-equal to their sources at `9e5196af` with the redaction applied, plus the header when the count is non-zero. G5 is the same blob as at bbbb8531. D26 is a byte-prefix of the evidence copy (6,249 of 6,748 bytes). DOOR-4562 equals my file at the end of round four. |
| B8 | **CURED** | The clause is generated. The script reads line 52 of my report, requires the regex to parse, and asserts matched + unmatched = total. The line at the tip reads "found **91 of 152** spans verbatim in the landed reports. The other 61 are not in the landed report text". I re-ran the generator over the captured lines, which are identical to v4's, with 16 scanned. It printed "13 copies; 7 redacted; 15 occurrences", and its whole message equals the commit's. |

### V2. The advisories at c84cd882

| advisory | state |
|---|---|
| A1–A18 | As in round four; the bytes behind them are unchanged. |
| A19 | CURED at D26:8. The practice is stated: a new worker's row at dispatch, with its cells "in flight"; a re-check's or further round's row at hand-back. The rows it names exist: round two's and round three's rows in this landing's register, and door 4563's re-check and my round four in the 2026-09-26 register on the evidence branch (A22). |
| A20 | CURED at D26:8. `12f722e0` is "stamped 2026-09-25 23:50:34 +0530 by `git log`", which matches git. |

### V3. The other checks

- **Byte-prefix, driven by cmp:**

```
exchange/DOCKET-2026-09-25.md                        main=56799   tip=179589  appended=122790 cmp=0
exchange/TESTING_DOCTRINE.md                         main=18619   tip=24363   appended=5744   cmp=0
exchange/digests/cost-ledger-2026-09-25.md           main=17292   tip=52077   appended=34785  cmp=0
exchange/investigations/dispositions-G5-INV-4520.md  main=169090  tip=176074  appended=6984   cmp=0
session/HANDOFF_LOG.md                               main=113998  tip=114725  appended=727    cmp=0
```

  The log line reads 00:10 IST, comes after the 18:52 entry, and matches the author date `2026-09-26 00:10:50 +0530`.
- **The two new docket lines against my round-four words, and D26:5–6.**
  - D26:7's four quotations are verbatim in my report: the B8 heading, line 52, and the A19 and A20 headings. Its "the v4 message wrote "matched 61 of 152"" is verbatim in that message.
  - D26:8's facts hold (V2).
  - D26:5's "pass=10, the advisory CI door fail=1" for #250 matches gh (10 pass, 1 fail; closed 18:31:19Z).
  - D26:6's seven quotations are door 4563's words in its report on the evidence branch (`…/doors/rls-probe-DOOR-4563.md`). Five are verbatim. Two join the report's bulleted sentences with the list markers dropped (markup ignored).
  - The D26 lines run in time order: 00:00, 00:00, 00:01, 00:07, 00:10 and 00:10 IST.
- **The message and the log line, every count checked against the bytes.** These hold:
  - fifth cut; the four refused tips and their grounds; "'matched 61 of 152' for 91 matched and 61 not";
  - the four grounds and the two; seven copies and the limit note; four of twenty-three names; four labels and a fifth; lines 262, 293 and 324 and "those three";
  - 91, 152 and 61, generated;
  - line 339, D26's "fourth line", and "the two lines written at 00:00 IST";
  - A1–A13 as disposed; 327, 1,073, 328 and 1,088;
  - 13, 7, 15, 5 and the named copies, and 169,090, 6,984 and 0, all generated;
  - 16 paths, generated;
  - +122,790, +5,744 and +34,785, generated and equal to cmp;
  - twenty-three tests and E\* = 195; the seven reports and their numbers; eleven groups; four shares;
  - the derived row; the four "in flight" rows; two rows corrected in place and lines 340 and D26:4;
  - the trailer's four refused tips;
  - in the log line: fifth cut; B1–B4, B5–B6, B7, B8; twenty-three; seven reports (six plus G3b); two doors' reports; main `96a6c051`.

  Two do not hold (B9). The PR title equals the commit subject, and the body equals the commit body without its trailers.
- **Walls.**
  - `SEALED` ∩ the 17 paths = ∅, and no walled path is in the diff.
  - Each hold-close word count is one more than at bbbb8531 (`founder-lane` 9, `sealed-lane` 9, `ANSWERS` 8, and `DOSSIER`, `sheets/` and `.env` 4 each). The extra one is my round-four count sentence.
  - `non_fictional_pii` over the 8,959 added lines finds 0 hits.
- **CI at 18:45Z.** Two checks had passed and six were pending, and the CI door failed as before. #252 is open and mergeable.

### BLOCKING at c84cd882

**B9. Two counts in this landing's own words were written for earlier cuts and were not re-derived when their files grew.**
- The message says "door 4562's own report (both rounds) at evidence/doors/records-8-2026-09-25/DOOR-4562.md". The landed report holds four rounds: the first (its sections from line 7), and three further sections at line 183 ("## Re-check of 91a110bc (#249)"), line 311 ("## Round 3: re-check of 32eb2789 (#250)") and line 457 ("## Round 4: re-check of bbbb8531 (#251)").
- The log line says "the 2026-09-26 docket (new: its first two lines)". The landed D26 carries six dated lines, D26:3–8, from 00:00 to 00:10 IST.

Each count was true at an earlier cut: two rounds at 32eb2789, and two lines at bbbb8531. Each sits in template prose outside the generator. This is §3.15's family: the text that announces a population did not change when the population did. **The first is my miss:** "(both rounds)" was already false at bbbb8531, whose copy held three rounds. My round four listed B1–B6 as "true as stated" and said nothing else needed to change for SAFE. That was wrong, and it cost this round. **Cure:** generate both counts from the bytes at the cut, as the copies and the 91 of 152 now are (for example, one plus the number of `^## (Re-check|Round)` headings in the copied report, and the number of `^- (` lines in the copied D26), or drop them ("door 4562's own report"; "the 2026-09-26 docket (new)"). V3 lists every other count in the message and the log line, each checked against the bytes this round. Nothing else in this landing needs to change for SAFE.

### Advisory at c84cd882

- **A21. D26:5 (00:01 IST) says the v4 message "states only what was measured about sources".**
  - B8 found that message's one figure inverted.
  - D26:7 records B8 without pointing back to D26:5.
- **A22. D26:6 names the new register by its landing path, `exchange/digests/cost-ledger-2026-09-26.md`, which does not exist at this commit.**
  - The register is on the evidence branch at `exchange/session-prepared-2026-09-25/cost-ledger-2026-09-26.md`. It was opened by `dfb982cd` (00:07:49 IST), and my round four's row was added by `4e7ce1f2` (00:10:42 IST).
  - D26:4 says of the digest draft that it is on the evidence branch; this line should say the same.
  - D26:8's "door 4562's rounds 2–4 have theirs so" leans on the register for round four's row.
  - For its own landing: its header copies the 2026-09-25 header whole, including "rebuilt after the reboot of 07:30 IST from the session's transcript", which is not true of a register opened at 00:07 IST.

### Could not verify at c84cd882

- The harness's figures in the 2026-09-26 register: door 4563's re-check, and my round four's 389,915, 22 and 7 min 39 s.
- D26:5's `check_landing` output for #251. I did not run it.
- That doors 4565, 4566, 4569 and 4570 were still in flight at the cut, as the unchanged register's cells say. No docket line records a hand-back.

### Cost of round 5

- Tokens: I give no figure, because the counter in my view does not track my use. The harness's figure governs.
- Tool uses: about 17 by my own tally.
- Wall time: 2026-09-25T18:41:31Z to 2026-09-25T18:47:19Z.
- No agents spawned. No push, merge, comment or pull request action. I did not run the oracle, the gate or `check_landing`.
- The worktree is removed after this section is written.
- I re-ran the hand's generator block from `cut-records-8v5.sh` after reading it. It reads my report file without changing it and wrote only to my scratch path.
- No `cd` in any chain this round.

REFUSED

## Round 6: re-check of 5b492752 (#253)

### X0. What was run

Round six by door 4562 (Opus 5.5, xhigh), which made nothing in this landing and spawned no agents. After `git fetch origin` at 2026-09-25T18:50:34Z, the tip was `origin/claude/land-records-8v6-2026-09-25` = `5b492752100008b5592f67bb38850041f5cb35be`, one commit, with parent and merge-base `96a6c05129f70a03cc4f224ec58ea096cd113305` = `origin/main` (unmoved). I worked in a throwaway detached worktree of that tip, and nothing was written into it.

The sources were:
- the evidence branch at `2d134ff2`;
- the fifth cut `c84cd882`;
- the hand's `cut-records-8v6.sh` and `copies-records-8v6.txt`.

The diff has 18 paths: 5 `M` and 13 `A`, the new one being `exchange/digests/cost-ledger-2026-09-26.md`. It adds 9,079 lines and deletes 0. Against c84cd882:
- 14 files are the same blob.
- My report grows from 67,401 to 76,697 bytes (round five appended), and D26 from 6,249 to 8,320 bytes. Both are byte-prefix extensions.
- The 2026-09-26 register is new (2,073 bytes, 6 lines).
- The log line changed.

Written 2026-09-25T18:55:16Z.

### X1. The grounds at 5b492752

| ground | state | evidence |
|---|---|---|
| B1–B8 | **CURED** (unchanged) | The account name, in any case, occurs 0 times in the 9,079 added lines, and so does its given-name part. The 11 new copies other than D26 and the new register are byte-equal to their sources at `2d134ff2` with the redaction applied, plus the header when the count is non-zero. G5 is the same blob as before. D26 is a byte-prefix of the evidence copy (8,320 of 8,856 bytes). The new register is byte-equal to the evidence copy (2,073 bytes) and has 0 occurrences. DOOR-4562 equals my file at the end of round five. Line 52 is unchanged. |
| B9 | **CURED** | All three counts are computed. The message's "5 sections: its first round and 4 further rounds, counted by the script from its headings" comes from a regex over the report's `## Re-check of` / `## Round N:` headings, plus one; the tip holds 4 such headings. "9 dated lines" counts D26's lines that begin `- (`, and the tip holds 9. "3 rows" counts register rows that begin `| 4`, and the tip holds 3. The log line's "(new, with 9 dated lines)" comes from `grep -c "^- ("` in the shell. I re-ran the generator with its three live inputs pointed at the landed copies and 17 scanned. It printed "14 copies; 7 redacted; 15 occurrences", and its whole message equals the commit's. |

### X2. The advisories at 5b492752

| advisory | state |
|---|---|
| A1–A20 | As in round five; the bytes behind them are unchanged. |
| A21 | CURED at D26:11, which points back to the 00:01 IST line with round four's B8. |
| A22 | CURED. `exchange/digests/cost-ledger-2026-09-26.md` is a new file in this landing, so D26:6's and D26:8's references hold at this commit. D26:11 discloses that its header was rewritten before landing, while the file was not on main. The header now says what the file is, that it was opened at 00:07 IST (`dfb982cd`, 00:07:49 IST), and what the row practice is. A24 notes one clause of it. |

### X3. The other checks

- **Byte-prefix, driven by cmp:**

```
exchange/DOCKET-2026-09-25.md                        main=56799   tip=179589  appended=122790 cmp=0
exchange/TESTING_DOCTRINE.md                         main=18619   tip=24363   appended=5744   cmp=0
exchange/digests/cost-ledger-2026-09-25.md           main=17292   tip=52077   appended=34785  cmp=0
exchange/investigations/dispositions-G5-INV-4520.md  main=169090  tip=176074  appended=6984   cmp=0
session/HANDOFF_LOG.md                               main=113998  tip=114805  appended=807    cmp=0
```

  The log line reads 00:19 IST, comes after the 18:52 entry, and matches the author date `2026-09-26 00:19:51 +0530`. Its "(new, with 9 dated lines)" and "the two registers (the 2026-09-25 register extended; the 2026-09-26 register new)" are true.
- **The two new docket lines against my round-five words, and D26:9.**
  - D26:10's five quotations are my report's words: the B9 heading, the two "Each count …" sentences, "The first is my miss: …", and the A21 and A22 headings. Markup is dropped, and my inner double quotation marks are rendered as single ones.
  - D26:11's facts hold.
  - D26:9's clause is verbatim in the v5 message.
  - The nine dated lines run in time order, from 00:00 to 00:19 IST.
  - The new register's three rows describe their runs as the docket and the reports do. Its quotation of door 4563 joins that report's bulleted sentences, as D26:6 does.
- **The message and the log line, every count against the bytes.** Every count holds, and each generated one equals the bytes. The one slip is a summary of my round five that places both B9 counts in the v5 message (A23). PR #253 is open and mergeable. Its title equals the commit subject, and its body equals the commit body without its trailers. Landing-Basis names the five refused tips.
- **Walls.**
  - `SEALED` ∩ the 18 paths = ∅, and no walled path is in the diff.
  - Each hold-close word count is one more than at c84cd882 (`founder-lane` 10, `sealed-lane` 10, `ANSWERS` 9, and `DOSSIER`, `sheets/` and `.env` 5 each). The extra one is my round-five count sentence.
  - `non_fictional_pii` over the 9,079 added lines finds 0 hits.
- **CI at 18:53Z.** Two checks had passed and six were pending, and the CI door failed as before.
- **The landed report.** The landed DOOR-4562.md ends at round five (REFUSED). This section, the verdict on this cut, is not in it; it can land later as a byte-prefix extension.

### BLOCKING at 5b492752

**None.**

### Advisory at 5b492752

- **A23. Two summaries in the landing's own words lag the bytes.**
  - The message says that #252's B9 was "two counts in the v5 message's template prose … the door report's rounds and the 2026-09-26 docket's lines". The second count stood in the v5 log line ("the 2026-09-26 docket (new: its first two lines)"). The v5 message's only D26 count, "the two lines written at 00:00 IST", was true.
  - The subject and the PR title name "the docket, the register". The landing carries two dockets and two registers, as its body and its log line say.
- **A24. The two registers disagree about the orchestrator's use.**
  - The 2026-09-25 header, on main, says "the orchestrator's own are in /usage".
  - The new 2026-09-26 header says "the orchestrator's own use is not metered".
  - One of them should change, or "not metered" should say "not in this register".
- **A25. Worker id 4571 is named before dispatch, and the header rule would give it away.**
  - D25:334 names the bypass door as 4571 before it is dispatched, and no register row holds 4571.
  - Both headers say the next free id is the largest id in the registers plus one, and the largest is 4570.
  - A dispatch before the bypass door's would take 4571 by that rule. Either write the named door's "in flight" row when its id is named, or name ids only at dispatch.

### Could not verify at 5b492752

- The harness's figures in the new register:
  - 4563's re-check: 236,224, 29, 24 min 9 s;
  - my round four: 389,915, 22, 7 min 39 s;
  - my round five: 436,012, 17, 6 min 22 s.
- D26:9's `check_landing` output for #252. I did not run it.
- That doors 4565, 4566, 4569 and 4570 were still in flight at 00:19 IST. No docket line records a hand-back.
- Whether the orchestrator's use is metered (A24).
- The earlier rounds' could-not-verify items stand.

### Cost of round 6

- Tokens: I give no figure, because the counter in my view does not track my use. The harness's figure governs.
- Tool uses: about 15 by my own tally.
- Wall time: 2026-09-25T18:50:34Z to 2026-09-25T18:55:16Z.
- No agents spawned. No push, merge, comment or pull request action. I did not run the oracle, the gate or `check_landing`.
- The worktree is removed after this section is written.
- I ran a scratch copy of the hand's generator block from `cut-records-8v6.sh`, with its three live input paths (my report, the evidence worktree's D26, the scratch register) pointed at the landed copies. It wrote only to my scratch path.
- No `cd` in any chain, and no content search over a walled path.

SAFE
