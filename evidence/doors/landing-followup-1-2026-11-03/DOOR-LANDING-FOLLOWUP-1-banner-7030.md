*Saved verbatim from the report of door 7030 on LANDING-FOLLOWUP-1; nothing below this line is added or removed.*

#7030 DOOR-LANDING-FOLLOWUP-1-banner: the signing door's reading of LANDING-FOLLOWUP-1's dry package against the record

PACKAGE 39681fdf9188e867

Worker 7030, a door of the banner vantage, round 1, fresh. I made no part of LANDING-FOLLOWUP-1 and judged no earlier round of it; I am none of the units the brief excludes (6593, 6596, 7002, 7003, 7004, 7008, 7012, 7013, 7014, 7021), and my folder holds no RETIRED file. The final maker's report, the claim I read, is `M-LANDING-FOLLOWUP-1-prep-7021-report.md` (35,345 bytes, sha256 `a2b3502486fb0dcbd6d3a275bedd584921c1f8a435ef399ddecc69449a75f5d4`). Clock: my start file records 2026-10-31T16:54:18Z, so my mandatory stop is 18:24:18Z; every time below is UTC from the system clock.

Notation. `<H>` is the hand's checkout, `<E>` root's ceremony folder for this unit (its clone of main and its dry output), `<W>` the reviews folder and `<S>` my own scratch folder; each is named in words only. Everything I did on `<H>` and `<E>` was read-only (git status was run only with `--no-optional-locks`); at 17:41Z a `find -newer` of my start file over `<E>` (walls pruned) and over the hand's REC folder printed nothing. The engine was imported from `<E>`'s clone with `python3 -I -B` and `PYTHONDONTWRITEBYTECODE=1`, from a working directory in `<S>`. The ruling-241 instrument is worker 6509's `r241_6509.py` (sha256 `13e5a2c31186ef10134f2093e2d945a6827f435cfa210e6429620dc5da3522a4`), run as door 7000 ran it: `python3 -I r241_6509.py <H> 029dfb7f175f6b45dd6539b794fff385b06fb052 --textfile <file> --json <S>/…`. Because that instrument keeps its own constant M (`7d9185ace`) for the corpus and for main's landed text, I also ran a copy in `<S>` whose only change is M set to `029dfb7f1` (sha256 `55dd0e3f91ad3a613c442bf3e947cb10c1265d832aa3962f8300dc25e2d56727`; `diff` → one line, line 13). In every result line quoted below I cut only the trailing peak-RSS and seconds fields.

## 0. The package is the one root's dry wrote (mandate 1)

| item | measured | command → result |
|---|---|---|
| tip and main on origin | `6761b489e8ded8d21c2da93559d096712e3fab64` and `029dfb7f175f6b45dd6539b794fff385b06fb052` | `git ls-remote origin refs/heads/claude/engine-followup-prep-7021 refs/heads/main` in `<E>`'s clone → `6761b489e8ded8d21c2da93559d096712e3fab64	refs/heads/claude/engine-followup-prep-7021`, `029dfb7f175f6b45dd6539b794fff385b06fb052	refs/heads/main`, exit 0 |
| the tip's parent and the merge base | parent `7390939a7698ccd4c2f719c4c12e6a4bfcc38256`; merge base with main `964299d78c11338a511fc40f236834f342b7ef0b` | `git log --format='%H %P' -1 6761b489e`; `git merge-base 029dfb7f1 6761b489e` |
| the clone | main, clean | `git rev-parse HEAD` → `029dfb7f175f6b45dd6539b794fff385b06fb052`; `git --no-optional-locks status --porcelain \| wc -l` → `0`; the only ignored entry is `tools/landing/__pycache__/`, dated before my start (not mine) |
| DRY-STAMP | sha256 `41ecf7c4130c27b0a7b14aecff3adf8f00eeb879c42d5b49d889728a71c8a34b`, as the brief gives; date 2026-10-31, base `029dfb7f1`, tip `6761b489e`, final maker `a2b35024…` (the REC save's sha256) | `shasum -a 256` on the stamp; the stamp read as JSON |
| the eight texts and the package | each text's sha256 equals its stamp entry; the engine's own `package_digest` over the eight texts the stamp lists gives the stamp's package | read-only import → `texts match stamp: True 8`, `package: 39681fdf9188e867 stamp: 39681fdf9188e867` |
| the manifest copy | file sha256 `722f5832b00ee189b887269d3c1c177759921e8a1ff12fa0e8f332e3854b1820`, byte-equal to the tip's blob; `manifest.load` then `manifest.digest` gives the stamp's field | → `manifest digest: bb766be428d17d60dd746d2bb0c339b61afffb2cd94018fbaa0373a4bf7a5870 stamp: bb766be428d17d60dd746d2bb0c339b61afffb2cd94018fbaa0373a4bf7a5870` |
| the second copy of the land message | `out/dry/land-msg.txt` is byte-equal to `out/land-msg.txt` | `shasum -a 256` → `ed2ba9ec222636072eeb15b70a6f995bb74c6396f04cc67e7ae17425f0cf4ba0` for both |
| the wrapped banner | the banner's words, 87 lines prefixed `> `, then one blank line; one word differs: the wrapped form writes "twenty-three" where `banner.txt` writes "23", at a line start | a word-level diff after whitespace collapse → one `replace` opcode, `['23']` → `['twenty-three']` |

## 1. Every sentence against its source (mandate 2)

### What changes, the merge and the numbers (land-msg.txt:18-27, the banner, the log entry)

| claim | measured | command → result |
|---|---|---|
| 29 commits over `964299d78`, none a merge | 29, 0 (28 to the READY head, plus the prep) | `git rev-list --count 964299d78..6761b489e` → `29`; with `--merges` → `0`; `..7390939a7` → `28` |
| 29 own commits carry a Co-Authored-By trailer naming Claude Opus 5.5 | 29 of 29; none carries a Landing-Basis trailer | per commit, `grep -c '^Co-Authored-By: Claude Opus 5.5'` → `29 × 1`; `grep -c -i '^Landing-Basis'` → `29 × 0` |
| 11 files (1 added, 10 modified), +1,414 −178, each file's figures | equal, file for file | `git diff --shortstat --no-renames 964299d78 6761b489e` → `11 files changed, 1414 insertions(+), 178 deletions(-)`; `--numstat` and `--name-status` give the eleven rows the message lists (the manifest `A`, the other ten `M`) |
| 10 files land at the tip's blob, 1 resolved | one file changes on both sides, `exchange/CHECKER_CHANGES.md` | `comm -12` of the name lists of `964299d78..029dfb7f1` (16 files, K1's) and `964299d78..6761b489e` → that one name |
| the register: the unit's 22 lines, no line dropped; every earlier line kept | the base register is a byte prefix of the tip's (9,118 bytes appended, 9,113 characters) and of main's | `git diff --numstat` → `22 0 exchange/CHECKER_CHANGES.md`, one hunk, after the base's line 2238, adding lines 2239-2260; read-only Python → `base prefix of tip: True appended bytes: 9118`, `base prefix of main: True` |
| entry 40, after 32 (HARDENER-1 #327) … 39 (K1-NATIVE-REFUSAL #347) | the engine's own `facts.register_number` on the clone | → `register_number: 40`, landings `(32, 'HARDENER-1 #327')`, `(33, 'AC-10 #332')`, `(34, 'STAGING-1 #334')`, `(35, 'MB-1 #336')`, `(36, '#339')`, `(37, 'LANDING-ENGINE #345')`, `(38, 'LIVING-LOOP-CLOCK #346')`, `(39, 'K1-NATIVE-REFUSAL #347')`, the eight the texts name |
| no migration; 0133 stays main's last | the unit touches no migration; main's list ends with K1's 0133 | `git diff --name-only 964299d78 6761b489e -- db/migrations \| wc -l` → `0`; `git ls-tree --name-only 029dfb7f1 db/migrations/ \| tail -1` → `db/migrations/0133_native_refusal_reaches_triage.sql` |
| ENABLE ALWAYS anchor 112, RLS anchor 64 | 112 and 64 over the 133 merged migrations, with the tree's `packages.spine.tests.sqltext.strip_comments` and the test's own patterns (`test_migrations.py:1968`, `:1974`) | in a merged tree built in `<S>` → `migrations 133 last 0133_native_refusal_reaches_triage.sql`, `ALWAYS TRIGGER 112 RLS 64` |
| of the 14 bound files none touched; no sealed path; no ledger row | 14 bound, 0 touched; 12 sealed paths in `tools/session.py`'s `SEALED`, 0 touched; ledger and contract not among the eleven | → `bound 14 touched []`, `sealed 12 touched []`, `ledger touched False contract touched False` |
| 23 `def test_` added (23 of the module's 117) | by the engine's own `facts.py_tests` parse: base 94, tip 117, 23 added, 0 removed (a bare text grep counts 118 at the tip; the parse excludes the one `def test_` inside a fixture string, `migrations_test_file`'s at line 90) | → `base 94 tip 117 added 23 removed 0` |
| the map merges clean and regenerates | at the tip and on the merged tree the map is byte-equal to its regeneration | `python3 -I -B tools/archmap.py --check` in a `git archive` export of the tip (walls excluded by pathspec) → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `tip exit=0`; on the merged tree → the same line, `merged exit=0` |

The merged tree I built in `<S>`: main's export (walls excluded), with the ten branch-side files copied from the tip's export and the unit's 22 register lines appended to main's register, which is what the resolved-file sentence says the landing does. `diff -rq` against the tip's export then differs only in K1's files.

The merge note (`[substance].merge_note`, land-msg.txt:25): since the merge base the other side is one commit, K1 (#347), the native-refusal checker change (`git log --oneline 964299d78..029dfb7f1` → one line); the one file on both sides is the register; the architecture map changes on main's side only and the merged map regenerates byte-equal. True as worded.

### The law (land-msg.txt:29-40, the Landing-Basis line, the log entry's Basis)

Each cited line was read on main with `git show 029dfb7f1:exchange/<file> | sed -n '<line>p'`, and each opens the ruling or rule it is cited for: ruling 64 (exchange/RULINGS_2026-09-24.md:78), rulings 278, 279, 286, 287 and 290 (exchange/RULINGS_2026-10-14.md lines 7, 9, 31, 33 and 43), ruling 241 (exchange/RULINGS_2026-10-11.md:29), ruling 13 (exchange/RULINGS_2026-09-12.md:262), ruling 123 (exchange/RULINGS_2026-09-30.md:15), and rules 36 and 38 (exchange/STANDING_AUTHORITY.md lines 143 and 158). I quote none of them. No rulings file changed between `7d9185ace` and `029dfb7f1` (`git diff --name-status … -- exchange/ | grep -i rulings` → no line). The glosses are the hand's words and true of what they gloss:
- `[basis].statement`: the hand's short summary of the option ruling 64 selected, which I read on main. It is not K1's statement (the two `statement` lines differ: `shasum` → `4129476b…` against K1's `b1d48fa0…`). It is true of that option as a summary, though it names its door by that door's task rather than by its place and vantage (A10);
- 64's gloss: the bypass doors 7004 and 7014 were each set ruling 64(b)'s question and answered it in writing (their headings say so);
- 278's, 279's, 286's, 287's and 290's glosses each name what the cited line rules and what this unit does with it; 279's "whose basis statement the records texts keep" is true of the tip (`RECORDS_STATEMENT` at the tip equals the base's, texts.py:295 and :254);
- 241's gloss: the unit re-words the engine's fixed words, and its comments cite a ruling by number with its file and line (the R241-CITE form);
- rule 36's engine gloss is narrower than the rule (A6).

### The doors (land-msg.txt:42-47, the banner, the log entry)

- "5 door reports carried, of the 7 door reports on this unit": the 7 are the six written doors and prechecks (7002, 7003, 7004, 7012, 7013, 7014) and the signing door's report, a placeholder at dry; the 5 carried are 7003, 7004, 7013 and 7014 (records lane) and the signing report (code lane).
- "1 ending REFUSED and 4 ending SAFE": 7003's last line is `REFUSED`; 7004's, 7013's and 7014's are `SAFE`; the fourth SAFE is the signing report's last line. The engine's `carry.code_lane` refuses a signing report that does not end SAFE, so that count can only land true. This report ends REFUSED, so it cannot be the signing report of this package, and a re-dried package must count and name it (A9).
- The opening lines quoted for 7003, 7004, 7013 and 7014 are each report's own first line under its save header (containment in land-msg.txt → `True` for each).
- 7003's one B heading is quoted exactly (the engine's `carry.report` → `B 1`; containment, whitespace-collapsed → `True`).

### The records: every named report's bytes and digest (land-msg.txt:49, the log entry, the four READMEs)

Measured on the hand's REC saves with `wc -c` and `shasum -a 256`; "carried" is the engine's `carry.report` then `carry.carried_bytes` at main. Every save is a one-line save header, one empty line, then its unit's FINAL.md bytes (`hdr True body==FINAL True` for all ten).

| save | bytes | sha256 | subs | carried bytes, sha256 (16) | last | placed |
|---|---|---|---|---|---|---|
| `M-LANDING-FOLLOWUP-1-prep-7021-report.md` | 35,345 | `a2b3502486fb0dcbd6d3a275bedd584921c1f8a435ef399ddecc69449a75f5d4` | 0 | 35,345 `a2b3502486fb0dcb` | not a verdict word | code lane, final maker |
| `M-LANDING-FOLLOWUP-1-6593-report.md` | 31,165 | `655e7cbf3e0cfccaf10bdfee1134581d6cf2071c13794183c75a8f5cbf639ece` | 0 | 31,165 `655e7cbf3e0cfcca` | not a verdict word | records lane |
| `M-LANDING-FOLLOWUP-1-r2-6596-report.md` | 38,162 | `89c0263b82f6aa420a9a78e228240bc1f8c47087068995b663b207231f737105` | 0 | 38,162 `89c0263b82f6aa42` | not a verdict word | records lane |
| `M-LANDING-FOLLOWUP-1-r3-7008-report.md` | 31,851 | `27dbee95d3b4a739f35f2026fc076093d161bc8fc5651d4912faf8b6f9f4adba` | 0 | 31,851 `27dbee95d3b4a739` | not a verdict word | records lane |
| `DOOR-LANDING-FOLLOWUP-1-ordinary-r2-7003.md` | 58,767 | `472320d37a7aa4d930d66ed8f5efc1cb63c17781cba050f14a7a07f1d182d96a` | 0 | 58,767 `472320d37a7aa4d9` | REFUSED | records lane |
| `DOOR-LANDING-FOLLOWUP-1-bypass-r2-7004.md` | 39,374 | `2539e35ccd3d9ead635017f2fcbc0faf9f79ef94f280612e156e6dc623529701` | 0 | 39,374 `2539e35ccd3d9ead` | SAFE | records lane |
| `DOOR-LANDING-FOLLOWUP-1-ordinary-r3-7013.md` | 61,001 | `79102ac9d0acdf58ad2dfab87aa1f59e05b26fd4782cd39ba68bdf8bd89d14a5` | 0 | 61,001 `79102ac9d0acdf58` | SAFE | records lane |
| `DOOR-LANDING-FOLLOWUP-1-bypass-r3-7014.md` | 49,404 | `210558bf77a308c2458f9fddb57fc49574dbb239e40786af7e12cde234f2e6d7` | 0 | 49,404 `210558bf77a308c2` | SAFE | records lane |
| `DOOR-LANDING-FOLLOWUP-1-precheck-r2-7002.md` | 63,265 | `41942c8d0f1f75fa875e9f5bee8434cfd1682629744838b36b36f213c89b5cba` | 0 | — | SAFE | held |
| `DOOR-LANDING-FOLLOWUP-1-precheck-r3-7012.md` | 60,869 | `d1e7fb3dae039ccc4e159a31cdbf96eb2d68202a3b76f55670728e803bae2a7e` | 0 | — | SAFE | held |

- The seven `[records].lane` pins equal the table's sha256 values, and the stamp's `final_maker` is the 7021 save's digest.
- The carried bytes equal every README row (bytes, sha256 16, round, verdict cell): README-records-1-doors.md:11-14, README-records-1-makers.md:11-13 and README-makers.md:13. No substitution was made, so no "original sha256" cell is filled, and the redaction sentence's conditions hold vacuously.
- The seven lane reports total 309,724 carried bytes, under the 400,000-byte threshold the size sentence names.
- Held reports, each with its reason (no word of either is quoted): 7002 and 7012 are each held for leading-tilde working-folder paths, 8 lines and 3 lines respectively, a form `carry.redact` never replaces (it replaces only the home path and its dash-encoded spelling). Each measures NEW 0 (section 2) and passes the engine's guard. Their other path-shaped matches are rule labels of their own scans or lie inside the tilde lines; neither holds an absolute path into the home or a private folder (E2-P). Both reasons are true as worded.

### The advisories the manifest decides (land-msg.txt:51-93) — judged in section 3

### What it is, what it does not do, what does not change (the `[substance]` fields, land-msg.txt:3-16 and :95; the banner; the log entry)

These describe the tip's code, judged against `git diff 964299d78 6761b489e`:
- the re-worded fixed words: the diff re-words the records message's opening and correction paragraph, the reversal paragraph, the code basis statement, the home-path gloss, the redaction sentence, the carried-file header, the verdict cell's fallback (`IN_REPORT` = "see its last line", carry.py:186) and the README lines (spot-checked in the `-U0` diff of texts.py and carry.py: the carried-file header, `IN_REPORT`, the README's redaction sentence, the code message's redaction sentence, the records correction paragraph and the doors label each change; doors 7013 and 7014 judged the whole); `RECORDS_STATEMENT` is unchanged (texts.py:295 at the tip equals :254 at the base); the corpus witness `test_every_generated_text_copies_no_ruling_in_its_own_words` exists at the tip;
- the counts sentence: `SAVED` and `LATER` (texts.py:177-178) say what is counted and that a later report such as the CI door's review of this pull request is not;
- the carried-refusal sentence: commit `4438415d7` and its witness, as door 7013 measured (B1 cured, 04:49Z entry);
- the id sentence: `ADVISORY_ID` is checked before the decision's route reads its report (texts.py at the tip, commit `1a1f7318c`), witnessed on four routes;
- the guard sentence: `one_pass` and `records` each run `carry.guard` over the message before it is written (`__main__.py`, commit `da81f42bf`);
- the gate sentence (`gate.interpreter`, commit `f36aa135`), the size-line sentence (`carry.size_line`, commit `1a1f7318c`), and the label sentence (commits `3f29eb13`, `1a1f7318c`, `de77dd55`);
- the catalogue sentence: section 4;
- `what_it_does_not_do`: the unit changes no landed manifest (its only manifest is new), no evidence record, and no checker outside the engine and its test module; the records log entry is still written under the at-sign and account-name checks only (`write.append_entry`, unchanged, as doors 7013 and 7014 measured); no text quotes a held report's words; texts dried on the earlier engine differ (this package is one);
- `what_does_not_change`: over the 94 tests common to base and tip no test's count of `assert…`/`fail…` calls fell, and no skip was added (an AST count → `assert-call count decreased in: {}`, `skips base 0 tip 0`);
- `checker_moves`: only the engine's test module moves among the checkers; the register gains one entry (one `## ` heading among the 22 lines), appended after main's whole register, in the provisional form;
- `revert`: names the engine files, the map and the test module together and keeps the entry; true of the eleven files.

At this depth every `[substance]` sentence is true of the tip's code. Its behaviour under test is the doors' and the gate's (A8).

## 2. The ruling-241 screen (mandate 3)

Every run exited 0. Shipped instrument: `corpus: rulings blobs 18 founder files 13 normalized chars 1387099 distinct windows 1311944` and `main landed text (brief): 1911 text blobs of 1931 non-walled names; …`. The M-set copy: the same corpus line and `main landed text (brief): 1942 text blobs of 1962 non-walled names; …`. Both variants gave the same result line on every file; the line below is the shipped instrument's.

| file | result line | NEW |
|---|---|---|
| land-msg.txt | `FAILING HITS: 21 \| by class: {'PRIOR': 21} \| T1 0 T2 21 \| messages 0` | 0 |
| banner.txt | `FAILING HITS: 7 \| by class: {'PRIOR': 7} \| T1 0 T2 7 \| messages 0` | 0 |
| banner-wrapped.txt | `FAILING HITS: 7 \| by class: {'PRIOR': 7} \| T1 0 T2 7 \| messages 0` | 0 |
| log-entry.txt | `FAILING HITS: 9 \| by class: {'PRIOR': 9} \| T1 0 T2 9 \| messages 0` | 0 |
| README-doors.md | `FAILING HITS: 8 \| by class: {'PRIOR': 8} \| T1 0 T2 8 \| messages 0` | 0 |
| README-makers.md | `FAILING HITS: 6 \| by class: {'PRIOR': 6} \| T1 0 T2 6 \| messages 0` | 0 |
| README-records-1-doors.md | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` | 0 |
| README-records-1-makers.md | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` | 0 |
| the manifest copy (lands at the tip's blob) | `FAILING HITS: 16 \| by class: {'PRIOR': 16} \| T1 0 T2 16 \| messages 0` | 0 |
| the register's 22 appended lines | `FAILING HITS: 1 \| by class: {'PRIOR': 1} \| T1 0 T2 1 \| messages 0` | 0 |
| 6593's carried bytes | `FAILING HITS: 2 \| by class: {'PRIOR': 2} \| T1 0 T2 2 \| messages 0` | 0 |
| 6596's carried bytes | `FAILING HITS: 9 \| by class: {'PRIOR': 9} \| T1 0 T2 9 \| messages 0` | 0 |
| 7003's carried bytes | `FAILING HITS: 9 \| by class: {'PRIOR': 9} \| T1 0 T2 9 \| messages 0` | 0 |
| 7004's carried bytes | `FAILING HITS: 10 \| by class: {'PRIOR': 10} \| T1 0 T2 10 \| messages 0` | 0 |
| 7008's carried bytes | `FAILING HITS: 6 \| by class: {'PRIOR': 6} \| T1 0 T2 6 \| messages 0` | 0 |
| 7013's carried bytes | `FAILING HITS: 10 \| by class: {'PRIOR': 10} \| T1 0 T2 10 \| messages 0` | 0 |
| 7014's carried bytes | `FAILING HITS: 12 \| by class: {'PRIOR': 12} \| T1 0 T2 12 \| messages 0` | 0 |
| 7021's carried bytes (final maker) | `FAILING HITS: 12 \| by class: {'PRIOR': 12} \| T1 0 T2 12 \| messages 0` | 0 |
| held 7002 (class only) | `FAILING HITS: 11 \| by class: {'PRIOR': 11} \| T1 0 T2 11 \| messages 0` | 0 |
| held 7012 (class only) | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` | 0 |

- Counts per class, over the 18 files that enter main: PRIOR only, 155 rows (the eight texts 68, the manifest and the register lines 17, the eight carried reports 70); no NEW, SEALED, BASE, ATTRIBUTION or BRANCH-MESSAGE row. A search of all 40 outputs for a NEW row → `0` files.
- R241-CITE: the instrument's citation pattern (`r241_6509.py:112-114`) accepts only a whole span that is a ruling number with a parenthesised `.md` path and line; the instrument does not list the rows it passes by class; no row is NEW.
- SCREEN LEFT (the notes' re-run): I copied the lead instrument into my unit folder as `r241_lead.py`, with only its M changed to `029dfb7f1` (sha256 `b2e45067465c157f10bcdc259274acd296d01c3e182da5e07f6bc78a035a5b81`), and ran it over `<H>` and the tip with my scratch folder as the working directory, so its pickle of spans stays out of my unit folder. Result: `FAILING HITS: 34`, exit 0. Every row is in T2 and none in T1: the 29 messages' 29 window runs all pass as session URLs, and their 3 quoted spans are in no corpus file. The lead tool does not class a row PRIOR or NEW, so I classed the same population with the M-set copy of the 6509 instrument in range mode (`--frm 029dfb7f1`, head `6761b489e`): `FAILING HITS: 34 | by class: {'PRIOR': 34} | T1 0 T2 34 | messages 29`. Its rows fall per file exactly as the lead's do (the manifest 17, texts.py 7, the test module 7, carry.py 1, CATALOGUE_MAP.md 1, the register 1). NEW 0, and no T1 (message) row. This equals the final maker's own range result over `964299d78..6761b489e`.

## 3. The typed manifest fields (mandate 4)

- `[unit].title`: true of the code (section 1). `[unit].rulings` (`64 278 279 286 287 290 241`): each is cited in the law list at a line that opens it.
- `[basis].statement`: the hand's summary of ruling 64's selected option, true of it as a summary (A10); it screens PRIOR only (inside the manifest's 16).
- `[[basis.cites]]` what: true as worded (section 1).
- The 42 `[[decisions]]` rows over 59 advisory ids: 7002 has 8 rows over A1-A14 (14 ids), 7003 12 rows over A1-A12, 7004 7 rows over A1-A7, 7012 2 rows over A1-A11 (11 ids), 7013 7 rows over A1-A9 (9 ids), 7014 6 rows over A1-A6 (a scan of each FINAL.md for advisory bullets, `^- \*\*A(\d+)\.`, gives A1-A14, A1-A12, A1-A7, A1-A11, A1-A9 and A1-A6; 42 rows, 59 ids). Every id is decided once, and no row names an id its door does not hold. The 32 heading rows are 7003's, 7004's, 7013's and 7014's; the 10 id-only rows are the held prechecks'. Each of the 34 quoted A headings is in its carried report exactly (whitespace-collapsed containment → `quoted A headings checked 34 not contained 0`).
- **"Answered by commit X" rows.** Each named commit is in `964299d78..7390939a7` (`1a1f7318c`, `dc4bee571`, `4438415d7`, `2d981a843`, `da81f42bf`, `50599b10a` → in-range `1` each), and each named test exists at the tip as a `def` (all nine names → `tip=1`). Each row's claim is true of its commit's diff, but one:
  - 7003's A1, A4, A5 and A6 (`1a1f7318c`): `LATER` now names the CI door's review of this pull request; the doors label says the 240-character cut and the `<HOME>` form; `size_line` under the cap returns no remainder clause; the id refusal names 1 to 99 and the leading zero. The commit's own test diff carries each new string (`review of this pull request` 5 added lines, `cut at 240` 1, `within that cap` 1, `1 to 99` 1).
  - 7003's A3, A8 and A12 and 7004's A4 and A6 (`dc4bee571`, the test module only): the law-list witness is added; `r241_runs`' docstring loses its two campaign locations; the id test gains main's copy as a route; the corpus witness's docstring names what it does not check and keeps the instrument as the screen of record; the network witness treats a computed program as unread.
  - 7003's A7 (`1a1f7318c` and `4438415d7`): both commits change the catalogue map; no test reads the map's contents (only `tools/landing/__init__.py` and a path string in one test name it).
  - 7004's A1 (`2d981a843`): `RECORDS_STATEMENT` returns to the base's words, and the named witness asserts them. 7004's A2 (`da81f42bf`): `carry.guard` over the code message in `one_pass` and over each records message in `records`. 7004's A3 (`50599b10a`): carry.py's CI-form pattern and its witness.
  - **7004's A5 (`1a1f7318c`) is not true of that commit's diff.** The row says the docstring, the comment and the register entry now say that the id is checked before the decision's route reads its report. `1a1f7318c` changes five files and not the register (`git show --stat 1a1f7318c` → test module, CATALOGUE_MAP.md, `__init__.py`, carry.py, texts.py). The register entry still held the earlier words at `1a1f7318c`, and they changed in the next commit, `e6623b7c` (the register's appended span grepped at `1a1f7318c`, at `a3a81404f` and at `e6623b7c^` → `before a report is read`; at `e6623b7c` → `before the decision's route reads its report`). Door 7004's A5 named the register entry first. This is B1.
- **"Routed by the hand" rows.** 7013's A1, A2, A9 and A7 are routed, A7 first, by root's 04:49Z entry, as the row says. 7014's A5 is not named in that entry; the row routes it "with the ordinary door's A7", and the two are one defect: the same function (`write.append_entry`, write.py:132-134) and the same cure (`carry.guard` over the records entry), as each door wrote. True in substance as the row words it (A1).
- **"Left as …" and "noted" rows**, each read against its door's report (held reports read, not quoted): 7002's A1/A2, A4 and A12 are that precheck's questions put to the doors; its A3 is answered by `pii.non_fictional_pii`'s own docstring, which calls its return distinct, sorted and value-free kinds (pii.py:170-173); its A5 by maker 7008's whole-module sabotage section; its A6 by the bypass doors 7004 and 7014; its A7 by ruling 286's generated number (entry 40, section 1); its A8-A11, A13 and A14 are reported measurements. 7012's A1-A3 are put to the doors, and neither round-3 door wrote a blocking finding (each `## BLOCKING` reads `**None.**`); its A4-A11 are reported measurements. 7003's A2 the door accepted in its own words; A9 and A11 are as maker 7008 records (a routed `pii` cure outside the stream; K1's manifest root's to update); A10 is not done, as 7008 records with its reason. 7004's A7 is as 7008 records. 7013's A3, A4, A5, A6 and A8 and 7014's A1, A2, A3, A4 and A6 each say what their door wrote and measured. Of 7021's "For root" item 3 (the rows no root ruling covers), every row is true as worded except 7004's A5 (B1).
- The two `not_carried` reasons: true as worded (section 1).
- The seven `[records].lane` pins: equal to the saves (section 1).
- `[substance]`: true of the tip's code (section 1).
- The manifest's comments: the id, door tag and glob hold no capitalised form of the engine's name (the landed engine manifest's glob is `*ENGINE*`; `fnmatchcase` over REC → 25 matches, 0 of them this unit's); the glob `*-LANDING-FOLLOWUP-1-*` matches exactly the ten saves; every save opens with the stated line; the lane is exactly the clean set (NEW 0, guard pass, no E2-P private reference) and the held two are held each for its own reason; the prep added this one file (section 8); `[deps]`'s "no migration, no settings row and moves no sealed path" holds over the eleven files.

## 4. The anticipated refusal classes (mandate 5)

- **Catalogue rows (6546's B1 class).** `git diff 964299d78 6761b489e -- tools/landing/CATALOGUE_MAP.md` changes 22 lines: the count line (:11), 17 implemented rows (H2, H9, H10, H11, H18, H21, H24, H27, I10, I12, T14, T15, W2, W3, W5, W6, W7), and four rows that name no tamper witness (carry sentences, retold refusals, :257, :269). Each of the 17 rows listed no witness at the base (each base cell opens with `—`) and names one now. Each named test exists at the tip, and each subTest label the rows name (H10, H11, H18, I12; H24, H27; T14, T15; W2, W3, W5, W6, W7) appears in its test as a string (AST read → all `True`). The sentence "New tamper witnesses make refusals fire that the engine's catalogue listed without one, and the catalogue names them" is true at every changed row it speaks of. That each witness refuses on its named check rests on maker 7008's recorded runs and doors 7013 and 7014 (I ran no test). The count line: a script over the rows at the tip → `{'implemented': 116, 'generated away': 31, 'dropped': 1} total 148`. The 25 implemented rows whose witness cell opens with `—` are the "25 name none", and the six E2E-only rows are B5, H20, I1, I2, I3 and I8, as the line says. The second group is fourteen rows, as the line says.
- **The appended entry's form (6595's B1 class).** Sentences about the entry's form, swept over the manifest and the eight texts (`grep -c -i -E "entry|appended|provisional|register"` → land-msg.txt 18 lines, the manifest 15, the banner 1 (its one long line), the wrapped banner 12, the log entry 3, README-doors.md 1, the other three READMEs 0; I read each line): the `checker_moves` bullet (one entry, appended after main's whole register, heading's number provisional), the resolved-file line (main's file whole, then the unit's 22 lines), the numbers paragraph (heads "39 (provisional, engine-followup) · 2026-10-29", lands as 40), the merge note, the reversal, and 7002's A7 and 7004's A5 rows. Each is true of the 22 lines as they merge: line 2 of the appended span is the one heading, with exactly that number, tag and date; nothing is dropped. The exception is 7004's A5 row's attribution of the entry's words to `1a1f7318c` (B1).
- **Unstated qualifiers.** Section 6.
- **Carried refusals.** 7003's B1 is carried in records part 1, marked REFUSED, its one B heading quoted exactly, and counted ("1 ending REFUSED"). No text calls it set aside, overruled or withdrawn. Round 3 cured it (maker 7008, commit `4438415d7`), and door 7013 found it cured (04:49Z entry). `what_it_is` describes the cured behaviour (a non-door report ending REFUSED has its own line and its own banner block). No sentence says in so many words that this refusal is the one cured, and the record holds no falsehood that this hides (A2).
- **The attribution lines.** The land message ends `Claude-Session: …session_01BemyGKSXVWXtkBLkSTAej5` and `Co-Authored-By: Claude Fable 5.1 <…>`, from `[basis].session` and `[basis].co_author`. What the record shows:
  - main's three engine landings each carry a Claude-Session line and a co-author trailer naming Claude Fable 5.1 (`git log -1 --format=%B` of `e8f0f0e6b`, `964299d78` and `029dfb7f1`), each with its own session: K1's (#347) is `session_01BemyGKSXVWXtkBLkSTAej5`, and its PR head `48cb64c56` (2026-10-29T06:16:51+05:30) already carried both lines before the squash merge of 2026-10-31T19:46:12+05:30;
  - register.py's trailer (the notes: "this session's link") names the same session `session_01BemyGKSXVWXtkBLkSTAej5` and the co-author `Claude Opus 5.5`, for makers' commits;
  - the A43 founder-rulings file's header line (line 3), recorded on 2026-10-31, names root 6319, who will write this landing commit, as Claude Code on Opus 5.5 at extra-high effort;
  - all 29 of the unit's commits name Claude Opus 5.5, and no admitted record names Claude Fable 5.1 as a writer of any byte this landing carries.

  The session line is supported. The co-author line is not supported, and the record's latest statement of root's model contradicts it. This is B2.
- **The log heading's class.** "product landing" is main's engine's fixed word for every code landing (texts.py:548). Main's log holds it for all three engine landings, #345 (LANDING-ENGINE, ruling 278), #346 and #347 (K1, ruling 64) (`git show 029dfb7f1:session/HANDOFF_LOG.md`, lines 1689, 1695 and 1701). It is the code lane's label, not a claim about ruling 64's class (A3).

## 5. The population, measured (mandate 6)

- Method: every folder of `<W>` whose markdown names the unit: `grep -l -i -E "engine-followup|engine follow-up|b4dd29bd6|a3a81404f|7390939a7"`, then `grep -l -i -E "engine's follow-up|LANDING-FOLLOWUP|followup-1|…"`, over `<W>`'s numbered folders, read by each brief's first line, with RETIRED files listed.
- **On this unit (11 reports):** makers 6593, 6596 and 7008; prep maker 7021; prechecks 7002 and 7012; doors 7003, 7004, 7013 and 7014; this report. The first ten are saved in REC, each byte-equal to its FINAL.md under the header, and each is carried, held and named, or the final maker. Root's measure of ten saves equals mine; this report makes eleven once root saves it. None of the ten folders holds a RETIRED file.
- **CI reviews:** none. `gh pr list --repo librationhq/platform --state all --search "head:claude/engine-followup"` → `[]`, exit 0.
- **Exclusions, each judged:**
  - engine-followup-2's units 7015, 7016, 7018, 7019, 7022 and 7029: each brief heads "the landing engine's follow-up 2" on its own branches, stacked on this unit's head. Another item, rightly excluded.
  - 7017 and 7020, and also 7024, 7025 and 7028, which 7021's list predates: rulings-record-a42. Another unit.
  - LANDING-ENGINE's units 6516, 6519, 6523, 6524, 6531, 6532 and 6557: the engine's own landing, saved under ENGINE names. 6523 holds no FINAL.md.
  - 6591, 6595, 6599 and 7000 (K1), 7001 (NA-1), and 7023 (EM-1+J6 prep, not in 7021's list): other units' preps and doors.
  - 6508, 6509 and 6512 (cross-unit investigators) do not match my search terms. Their reports cover many units and no count in the texts is over them.
  - Root 6319's folder matches as the orchestrator, not as a report on the unit.
- **The texts' counts equal mine:**
  - "the 7 door reports on this unit": over the door and precheck reports on the unit, the signing report included (6 written + 1, the dry's placeholder);
  - "5 door reports carried": 7003, 7004, 7013, 7014 and the signing report;
  - "the unit's other 9": over all 11 reports, less the signing report and the final maker's; "7 reports, 4 door and 3 maker or investigator" in the lane; 2 held;
  - "This commit carries 4 files": the signing report, the final maker's, and the two code-lane READMEs;
  - "32 rows … 10 rows": section 3.
- **Verdict on the population:** no report on this unit is unsaved, and none is unnamed.

## 6. My own sweep of counts and universals (mandate 7)

Measured over the whole population, this report and every later save included.
- **Held as worded, in the texts:** the commit, file, line, trailer and test counts of section 1; "10 branch-side files", "1 file is resolved by one rule each", "0 clean merges carrying both sides' patches"; "22 lines … no line dropped", "keeps every earlier line as written: the unit only appends"; "every one on main at this landing's base"; "of the 14 files … it touches none"; "23 `def test_` … (23 of the module's 117)" by the engine's parse; "no sealed path, no migration, no stranger-source binding and no capability-ledger row"; "no existing test assertion is removed or skipped" (section 1); "the unit's one entry"; "One file changes on both sides"; "only the engine's own test module moves" among the checkers; "it changes no landed manifest, no landed record" (no landed manifest or evidence file is touched; the register is only appended to); "it quotes no word of a held report"; "every commit message it writes passes the person-data guard" (the code message and each records message, the two messages the engine writes); "on every route" (four routes witnessed); the door counts, "1 ending REFUSED and 4 ending SAFE" (the fourth SAFE is the signing report's last line, which the engine requires); "the unit's other 9", "7 reports, 4 door and 3 maker or investigator", "1 pull request", "4 files", "32 rows … 10 rows", "each door's report being held from the record"; "Each carried file is the hand's saved bytes"; "No carried record contains the home path of the account" (0 substitutions, 0 home-path lines); "each named in the landing message with the hand's reason"; "every ruling it cites with its line and every refusal in its door's own words" (7003's one B heading, quoted).
- **Held as worded, in the manifest's typed fields and comments:** "Every save opens with the line …" (ten of ten); the lane "names the reports whose text the … screen finds clean …"; "each with its own reason"; "the two it holds"; "the prep … added this one file … and changed nothing else"; "each is a missing witness on code the door found right today, and none blocks"; "each entry of that list admits exactly one call today, as the door measured"; "the door measured each clause true"; "no manifest names a file outside the four prefixes, as the door measured".
- **Held only under a reading the same clause gives:** "part 1, 7 files (4 door, 3 maker or investigator: …)", whose parenthesis says what the seven are (A4); the counts "as of the landing commit" (A5).
- **Failed as worded:** 7004's A5 row's attribution (B1); the co-author trailer (B2).

## 7. The carried reports and the guard (mandate 8)

- Measured after carry, for the eight reports (the lane's seven, plus the final maker's): substitutions 0; carried bytes and sha256 equal the README rows (section 1); the engine's `carry.guard` (from `<E>`'s clone, the tree's person-data guard with the trailer address removed, receipt shapes, digest-claim lines, the account name) → `guard pass` for all eight. A line scan for the account's home path, its dash-encoded spelling, a leading-tilde path and the account name → 0 lines in each.
- Two of the carried maker reports, 6593 and 6596, name the worktrees folder in relative form (5 and 6 lines; the folder's bare name and a worktree name, no home prefix). Under root's rule E2-P (2026-10-27T12:54Z), a private reference is an absolute path into the home or a private folder, so these pass. That folder's name does not occur in main's landed text (`git grep -l` at `029dfb7f1` → no file), though main holds 20 `<HOME>`-rooted working-folder locations of another folder (A7).
- The two held prechecks: guard pass; tilde lines 8 (7002) and 3 (7012); the other path-shaped matches are their own scan labels or inside those lines; NEW 0 each (section 2). Each reason is true as worded.
- The eight texts and the manifest: the same scan, extended to the reviews folder's, the worktrees folder's and the ceremony folder's names, the hand's worktree, temporary and scratch paths → 0 lines in each. The four READMEs and the register lines hold the literal token `<HOME>` once each, in a sentence about the token, not as a path. The engine's guard → `guard pass` for all nine and for the register lines. The only addresses are in the trailer.

## 8. The prep commit (mandate 9)

- `git diff --name-only 7390939a7 6761b489e` → `tools/landing/manifests/landing-followup-1.toml` only (rule R1); the tree is otherwise the READY head's.
- `archmap --check` at the tip → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `exit=0`.
- The prep commit's message is its own words (a subject and one paragraph on what the manifest names) and carries the two trailers, `Co-Authored-By: Claude Opus 5.5 <…>` and `Claude-Session: …session_01BemyGKSXVWXtkBLkSTAej5`.
- The READY head's branch `claude/engine-followup-7008` is a local branch of `<H>` at `7390939a7` (`git for-each-ref`), not a branch on origin (`ls-remote` lists only the prep branch for this unit). The tip's parent is that head, as the brief says.

## 9. This report's own screen (mandate 10)

The result line for these bytes, the guard result and the private-reference scan are recorded in COMPLETION.json. The instrument and command are those of section 2, with this file as `--textfile`. This report names no home path and no path into the reviews folder, root's ceremony folder or the temporary directory. It quotes no ruling text and no words of a held report.

## Slips, disclosed

- **My sequential screen driver, stopped by me.** My first driver ran the forty screens one after another, at about 100 seconds each. After three files I stopped it by its own process id (`kill <pid>`), not `pkill`. Its child for the third file had already finished. The child it had just started for the fourth file (log-entry.txt) ran on as an orphan and finished, and I used its output. I re-ran the rest four at a time. No result was lost or re-typed. Every result line above comes from that file's own output.
- **The lead screen's first launch died silently.** Its output file stayed empty and no process remained. I relaunched it as a background job with unbuffered output; its result is the one quoted.
- **zsh's colon modifier.** One command wrote `$r:exchange/…`, which zsh read as a modifier, and git refused four times. I re-ran it with `${r}` braced. Nothing was written.
- **Two `echo` lines of equals signs** that zsh rejected. Harmless.
- **`cd` in a command chain, and pipes.** Several read-only commands began with `cd` into `<S>` or an export in `<S>` followed by `&&`. Several outputs were piped through `head`, `cut`, `grep` or `sed`, which hides an exit status. Where an exit status mattered (the exports, every screen, archmap, ls-remote, gh) I printed it directly.
- **Two `grep` patterns over the complexity limit**, re-done in Python.

## BLOCKING

**B1. A decisions row that enters main says commit `1a1f7318c` made the register entry say what it says, and that commit does not touch the register.** The manifest's row for door 7004's round-2 A5 (manifest :284-288; land-msg.txt:76) reads that the advisory was answered by commit `1a1f7318c` and that the docstring, the comment and the register entry now say the id is checked before the decision's route reads its report. `git show --stat 1a1f7318c` lists five files, none of them `exchange/CHECKER_CHANGES.md`. The register's appended span still held its earlier words at `1a1f7318c` and at the round-2 head `a3a81404f`. They changed in commit `e6623b7c` ("register: the engine follow-up's provisional entry says what the unit does over its three rounds"), as measured above. Door 7004's A5 named the register entry as its first location. Each other "answered by commit X" row is true of its commit's diff, and so are two of this row's three places. As written, the row assigns to one commit a change it does not hold. The cure is a re-worded row naming both commits, as 7003's A7 row does for two commits, then a re-dry.

**B2. The land message's last line names Claude Fable 5.1 as co-author of the landing commit, and the record says the writer is Claude Opus 5.5.** The line comes from `[basis].co_author`, which maker 7021 copied from K1's manifest ("For root" item 2). The only admitted statement of root's model on this landing's date is the A43 founder-rulings file's header line: root 6319 is Claude Code on Opus 5.5 at extra-high effort, recorded on 2026-10-31. register.py's trailer, which carries the session the message's Claude-Session line names, gives Claude Opus 5.5 as the co-author of that session's maker commits. Every commit the landing carries names Claude Opus 5.5. No admitted record names Claude Fable 5.1 as a writer of anything here. The Fable 5.1 trailers on main's three engine landings are earlier sessions' attributions, or for K1 a message written into its PR head `48cb64c56` on 2026-10-29; they are a form and not evidence of today's writer. The line becomes true only if root runs `run` on Claude Fable 5.1, and no record shows that. If it does, root can record it and this finding falls. Otherwise the cure is `co_author` set to the model that writes the commit, in the same new prep commit as B1's cure, then a re-dry. The Claude-Session line is supported.

## Advisory

- **A1. 7014's A5 row says "routed by the hand", and root's 04:49Z entry names only 7013's A7.**
  - The two are one defect: `write.append_entry` (write.py:132-134), the records log entry written without the tree's guard, with the same cure. The row says it goes "with the ordinary door's A7", so it states its own basis.
  - Root may record 7014's A5 by name beside 7013's A7. The follow-up 2 item already carries 7013's A7.
- **A2. No generated text says in words that 7003's B1 was cured** (door 7000's A5 form).
  - The texts carry it as REFUSED with its heading, and never as set aside. `what_it_is` describes the cured behaviour.
  - No decision row can name a B id (7021's "For root" item 5), so the engine has no field for the cure today. A row type for a carried refusal and its cure belongs to the engine follow-up.
- **A3. The log heading's "product landing" is main's engine's code-lane label** (texts.py:548), on all three of main's engine landings.
  - It is not a falsehood of this package.
  - If the class should say "instrument landing" under ruling 64, the change belongs in the engine.
- **A4. "part 1, 7 files (4 door, 3 maker or investigator: …)" counts the part's reports.**
  - That pull request also adds its two `README-records-1-*.md` files, and the parenthesis lists only the three maker files after its colon (the four doors are listed in the doors paragraph).
  - Main's form; door 7000's A3; routed to the engine follow-up.
- **A5. Counts are as of the landing commit.**
  - The CI door's review of the code pull request will be a door report on this unit written after the texts, and the texts say so.
  - "5 carried door reports, of the 7 … read it" counts the signing report's SAFE in advance, which the engine enforces at `run`.
- **A6. The engine's gloss for rule 36 (texts.py:416) is narrower than the rule.**
  - The rule also admits a GitHub issue or comment authored by the founder's account, and the gloss names only an artifact on main at the base.
  - Every ruling this package cites is on main at its base, so no claim about this package is false. The gloss is main's fixed text, on three landings, and belongs to the engine follow-up.
- **A7. Carried makers 6593 and 6596 name the worktrees folder in relative form**, 11 lines in all, with no home prefix, tilde or account name.
  - Rule E2-P makes these no private reference, and the lane is clean as that rule defines it.
  - Main's landed text holds no instance of that folder's name. Whether bare working-folder names should be carried is root's call under E2-P.
- **A8. The behavioural claims rest on doors 7013 and 7014, on maker 7008's and prep maker 7021's recorded runs, and on the gate and CI.**
  - I read at diff and AST level and ran no test. No test run is required.
  - Root's 22:03 IST ruling records the Linux leg of 7021's witness 3 as not established locally, with CI's Linux run on the landing PR as that leg.
  - No text states a local Linux verdict or a complete prep: `grep -i -c linux` over the eight texts → 0 each, and no text uses "complete" or "INCOMPLETE". The final maker's carried report opens INCOMPLETE, as written.
- **A9. Once root saves this report, it is a door report on this unit that matches the manifest's glob.**
  - Its save name, `DOOR-LANDING-FOLLOWUP-1-banner-7030.md`, falls under `*-LANDING-FOLLOWUP-1-*`, and main's `checks.inputs` refuses a save the glob matches that is neither carried, named not-carried, the final maker nor the signing door (checks.py:118-127).
  - The cure's new prep commit therefore names it, carried or not carried, and the re-dried counts include it: 8 door reports on the unit with a new signing door, 2 of them ending REFUSED.
- **A10. The basis statement (manifest :53; land-msg.txt:101; the log entry's Basis) is the hand's own summary of ruling 64, re-worded from K1's.**
  - It names the door by its task (the checks before set beside those after, none weakened or bypassed). Ruling 64's question names that door by its place among the doors and by its vantage, and the statement says neither.
  - This landing meets the ruling's form: bypass doors 7004 and 7014 each answered ruling 64(b) in writing. So the summary is true of what was done here.
  - A reader of the statement alone could take any door that did not make the change to suffice. K1's landed statement names the vantage.
- **A11. The texts were generated by main's engine, the engine before this unit.**
  - Some of their fixed words (the doors label, the README fallback "in the report", the banner labels) are the words this unit changes. The `what_it_does_not_do` bullet says so.
  - After this unit merges, any later package for any unit must be dried again on the new engine.

## Could not verify

- I did not run the engine's `check` or `dry`, because `dry` writes in root's ceremony folder. I reproduced instead the package digest, the manifest digest, the register number, the carried bytes and README rows, the anchors, the numstat, archmap and the screens, each by the read-only measurement above.
- That each catalogue witness refuses on the check it names, and every behavioural claim of the `[substance]` fields. I read them; I ran no test.
- Root's model at the moment it runs `run`, which decides whether B2 stands. The record I was admitted holds only the A43 header's statement.
- That root's `run` will carry this report's saved bytes unchanged. The placeholders (`__SIGNING_NAME__` and the rest) take a signing report's name, round and heading only at `run`. This report ends REFUSED and is not that report.

REFUSED
