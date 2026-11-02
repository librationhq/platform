*Saved verbatim from the report of door 7033 on LANDING-FOLLOWUP-1; nothing below this line is added or removed.*

#7033 DOOR-LANDING-FOLLOWUP-1-banner-r2: the signing door's round-2 reading of LANDING-FOLLOWUP-1's third dry package against the record

PACKAGE a576a04c330d2174

Worker 7033, a door of the banner vantage, round 2, fresh. I made no part of LANDING-FOLLOWUP-1 and judged no earlier round of it. I am none of the units the brief excludes (6593, 6596, 7002, 7003, 7004, 7008, 7012, 7013, 7014, 7021, 7030), and my folder holds no RETIRED file. The final maker's report, the claim I read, is `M-LANDING-FOLLOWUP-1-prep-7021-report.md` (35,345 bytes, sha256 `a2b3502486fb0dcbd6d3a275bedd584921c1f8a435ef399ddecc69449a75f5d4`). My start file records 2026-10-31T18:03:39Z, so my mandatory stop is 21:03:39Z. Every time below is UTC, read from the system clock.

**Clock note for root, measured.** The engine reads the texts' date from the local clock (`__main__.today`), and `run` refuses when the stamp's date differs (`__main__.py:113-114`). This package's stamp is dated 2026-10-31. At 18:31:34Z `date` read `Sun Nov  1 00:01:34 IST 2026`, so `run` on this host would now refuse this package and ask for a new dry. A new dry writes 2026-11-01 into the banner, the log entry, the READMEs and the evidence directory, so it gets a new PACKAGE line, which this report does not quote. My verdict covers package a576a04c330d2174 only (A12).

Notation. `<H>` is the hand's checkout, `<E>` root's ceremony folder for this unit (its clone of main and its dry output), `<W>` the reviews folder and `<S>` my own scratch folder. Each is named in words only. Everything I did in `<H>` and `<E>` was read-only. I ran git status there only with `--no-optional-locks`. At 18:27Z, a `find -newer` of my start file over `<E>` (walls and `.git` pruned) and over the hand's REC folder printed nothing. I imported the engine from `<E>`'s clone with `python3 -I -B` and `PYTHONDONTWRITEBYTECODE=1`, from a working directory in `<S>`. The ruling-241 instrument is worker 6509's `r241_6509.py` (sha256 `52c7294d196ffd55ebe27cd0103b9a31357568ffa8d0d84bafdd2d1e46233ee2`, the version that carries root's R241-MARKER class of 2026-10-31 22:53 IST). I ran it as `python3 -I -u r241_6509.py <H> 029dfb7f175f6b45dd6539b794fff385b06fb052 --textfile <file> --json <S>/…`. Because it keeps its own constant M (`7d9185ace`), I also ran a copy in `<S>` whose only change is M set to `029dfb7f1` (sha256 `f9d8f5bc8860b8fb513a43b4cbf03a96cdc9c29127f9364ebff0bd4b0f8d02be`; `diff` → one line, line 13). In each result line below I cut only the trailing peak-RSS and seconds fields.

## 0. The package is the one root's dry wrote (mandate 1)

| item | measured | command → result |
|---|---|---|
| tip and main on origin | `834255204fc69648e323e08b563a1029f2707dd6` and `029dfb7f175f6b45dd6539b794fff385b06fb052` | `git ls-remote origin refs/heads/claude/engine-followup-prep-7021 refs/heads/main` in `<E>`'s clone → those two lines, `exit=0` |
| the clone | main, clean | `git rev-parse HEAD` → `029dfb7f175f6b45dd6539b794fff385b06fb052`; `git --no-optional-locks status --porcelain \| wc -l` → `0`. The one ignored entry, `tools/landing/__pycache__/`, is dated 22:04:39 local time, before my start, so not mine |
| the tip's commits over the READY head, and the merge base | `6761b489e` (parent `7390939a7`), `5054bec4d`, `834255204`; merge base `964299d78c11338a511fc40f236834f342b7ef0b` | `git log --format='%H %P' 7390939a7..834255204`; `git merge-base 029dfb7f1 834255204` |
| DRY-STAMP | sha256 `c1cc25c9a644d5e7816648bec78deb2ee02561ef682c02e2dad5e70db2b4bb67`, as the brief gives; date 2026-10-31, base `029dfb7f1`, tip `834255204`, final maker `a2b35024…`, manifest `aaa07476…`, package `a576a04c330d2174` | `shasum -a 256` on the stamp; the stamp read as JSON |
| the eight texts and the package | each text's sha256 equals its stamp entry, and the engine's own `package_digest` over the eight texts the stamp lists gives the stamp's package | read-only import → `texts match stamp: True 8`, `package: a576a04c330d2174 stamp: a576a04c330d2174` |
| the manifest copy | 392 lines, 18,900 bytes, file sha256 `b31a21b22faf6d47f24ffdb64ff50dabe72daa5e2bfc2cc42bab0cb09c6b8386`, byte-equal to the tip's blob; `manifest.load` then `manifest.digest` gives the stamp's field | `git show 834255204:tools/landing/manifests/landing-followup-1.toml \| cmp - <copy>` → `cmp=0`; → `manifest digest: aaa07476a10eb87a824f20223b919765878eed6ae81f7ae2de25ecdbf6f6e852 stamp: aaa07476a10eb87a824f20223b919765878eed6ae81f7ae2de25ecdbf6f6e852` |
| the second copy of the land message | `out/dry/land-msg.txt` is byte-equal to `out/land-msg.txt` | → `dry copy equal: True 568edcd67c7a83c3729cbed50923b1dfde4bbd45a0b02c6d0452073ac344d579` |
| the wrapped banner | 94 lines: 92 prefixed `> ` (longest 78), one blank, the final newline. Its words equal the banner's but one: "23" becomes "twenty-three" at a line start | a word diff after stripping the prefixes → `[('replace', ['23'], ['twenty-three'])]` |
| the stamp's date against the local clock | the stamp says 2026-10-31; the host's local date became 2026-11-01 at 18:30Z | `date` at 18:31:34Z → `Sun Nov  1 00:01:34 IST 2026`; `__main__.py:113-114` on main refuses `run` when the two differ (A12) |
| root's consoles | check: every pre-merge refusal passed, register entry 40 next; dry: 92 banner lines + 1 blank, code PR diff 251,879 bytes under the 400,000-byte threshold, the records lane 8 reports in 1 part | read with the console's private path masked |

## 1. Door 7030's grounds, each cured at its root, and nothing else changed (mandate 2)

**Only the manifest moved.** `git diff --stat 6761b489e 834255204` → `tools/landing/manifests/landing-followup-1.toml | 14 ++++++++------`, `1 file changed, 8 insertions(+), 6 deletions(-)`. `git diff --name-only 7390939a7 834255204` → that one path (rule R1). I read every hunk of `git diff 6761b489e 834255204`. There are four, and they hold exactly the lead's five items:
- the lane comment (old lines 22-24 → new 22-25);
- `[basis].session` and `[basis].co_author`;
- one new `[records].lane` row (7030's save);
- the decisions row for door 7004's round-2 A5.

Per commit, `5054bec4d` changes three lines (session, co-author, the A5 row) and `834255204` changes the comment and adds the lane row. No other byte changed.

- **7030's B1: cured.**
  - `git rev-parse --disambiguate=e6623b7c9` → one commit, `e6623b7c9de8f517a82f7b049dfbbc755387e943`. Both `1a1f7318c` and `e6623b7c9` are in `964299d78..7390939a7` (`rev-list … \| grep -c` → `1` each).
  - `1a1f7318c` changes five files, not the register. Its texts.py diff replaces the docstring's words (texts.py:379 at the tip) and the comment's words (texts.py:387) with "before the decision's route reads its report".
  - `e6623b7c9` changes only `exchange/CHECKER_CHANGES.md` (`git show --stat` → `1 file changed, 13 insertions(+), 9 deletions(-)`).
  - I counted both phrasings in the register's appended span (base lines 2238 onward), whitespace-joined. At `1a1f7318c`, `a3a81404f` and `e6623b7c9^` → `old: 1 new: 0`. At `e6623b7c9`, `7390939a7` and `834255204` → `old: 0 new: 1`.
  - The row now credits each change to the commit that made it.
  - Every other "answered by commit X" row, re-measured, is true of its commit's diff (section 4).
- **7030's B2: cured.** The land message ends with `Claude-Session: https://claude.ai/code/session_01RY4PqMGdXLPUnMFHHEmPek` and a `Co-Authored-By: Claude Opus 5.5` line with the trailer's noreply address. What the record shows:
  - **Root's two cure commits.** `5054bec4d` and `834255204` each end with those same two lines (`git log -1 --format=%B`). Root's 23:19 and 23:24 IST entries record that root made them.
  - **register.py's trailer as it now stands (lines 20-21).** It names `Co-Authored-By: Claude Opus 5.5` and the same session. Against its backup of 17:45:20Z, `diff` shows one changed line, the session (from `session_01BemyGKSXVWXtkBLkSTAej5` to `session_01RY4PqMGdXLPUnMFHHEmPek`). The co-author line was Claude Opus 5.5 before and after.
  - **Root's 23:19 IST entry.** It records the co-author corrected to Claude Opus 5.5 and the session to this one, which the commit `5054bec4d` calls the session that carries the landing.
  - **The A43 founder-rulings file's header line.** Dated 2026-10-31, it gives the model of its recorder, root 6319, as Opus 5.5 (the xhigh setting), in Claude Code.
  - **Main's three engine landings.** `e8f0f0e6b`, `964299d78` and `029dfb7f1` each carry a Claude-Session line and a co-author trailer naming Claude Fable 5.1, with three sessions: `…01YU286HZGotaSPXtW4kmAR3`, `…01RY4PqLTnTHjWqZHRphG3Lm` and `…01BemyGKSXVWXtkBLkSTAej5`. None is this session. The second shares only a prefix with it. These are earlier sessions' attributions, not a record of today's writer.
  - **Corroboration only.** The attribution the harness gave this door names the same two lines. It is not an admitted record, and the finding does not rest on it.

  Both lines are supported by the record as it stands, and nothing in the record contradicts either. The record cannot settle a future fact: that root runs `run` in this session on this model. If either changes, the manifest changes, and `run` refuses a moved manifest (could-not-verify).
- **7030's A9: cured.**
  - **The save.** It is the one-line save header ("door 7030"), one empty line, then 7030's FINAL.md byte for byte (`hdr True blank True body==FINAL True`). It is 49,783 bytes, sha256 `bbcbd304e1bd3c50d3804b739d1375fdf72f9264d88ca66a4a22e3ab0ac281bb`, the pinned digest, and its last line is `REFUSED`.
  - **The lane pin.** The lane pins it at that sha256 with `last = "REFUSED"` (manifest :112).
  - **The glob.** Main's `checks.inputs` (checks.py:118-127) globs `*-LANDING-FOLLOWUP-1-*` over REC. The glob matches 11 saves, and none is unnamed (`untold now []`). With this report saved as `DOOR-LANDING-FOLLOWUP-1-banner-r2-7033.md` and named as the signing door, none is unnamed either (`untold with 7033 saved as signing door: []`). That name matches the engine's signing-door rule (checks.py:107, `name rule: True`).
  - **The counts.** They include 7030 (section 6).
  - **The re-worded comment (manifest :21-25), read clause by clause.**
    - "the reports named under not_carried stay out, each with its own reason": true (two rows, two reasons).
    - "The final maker's report and the signing door's report are named where the engine names them, never here": true in its paragraph, whose subject is the lane. The final maker is named in `final_maker` (:103) and the signing door in `signing_door` before `run`, never in the lane. The engine enforces both: `checks.inputs` refuses a final maker that is also a lane row, and a signing door that is a fixed carried row. Read as "never in this file", the clause would be false of :103. The same comment block says at :14 that `signing_door` is named in the manifest before `run`, so the comment itself supports the lane reading (A2).
    - "is a report on the unit like any other": "like any other" qualifies "a report on the unit". It does not claim that every report is in the lane.
    - "is named in the lane": true (:112).
    - "as K1's manifest names its refused banner door 6595": main's `k1-native-refusal.toml:82` is the lane row of `DOOR-K1-NATIVE-REFUSAL-banner-6595.md` with `last = "REFUSED"` (`git show 029dfb7f1:… \| sed -n 82p`).
    - The lane paragraph's opening claim, that the lane names the reports the screen finds clean in file mode with no private reference and a passing guard, holds for all eight lane reports, 7030's included (sections 3 and 7).
- **The text diff, word by word** (difflib over whitespace-split words, every text of `out-r1-39681fdf` against `out`). Every changed word is one of the lead's list:
  - land-msg.txt, 21 runs:
    - the tip's sha, twice (line 18, and the merge command at :20);
    - 29 → 31 commits and 29 → 31 trailers;
    - +1,414 → +1,416, and the manifest's +390 → +392;
    - 5/7/1 → 6/8/2 in the doors count;
    - 7030's doors line inserted;
    - 7 → 8 reports, 4 → 5 door, 9 → 10 others, part 1's 7 → 8 files and "(4" → "(5" door;
    - the A5 row's words;
    - the session and the co-author.
  - banner.txt, 10 runs: the tip twice, 31, +1,416, 6/8/2, 7030's block, 8 and 10.
  - banner-wrapped.txt: the same 10, plus three `>` moves from re-wrapping.
  - log-entry.txt, 7 runs: the tip with 31, +1,416, 8, 5, 10, 8 and "(5".
  - README-doors.md and README-makers.md, 3 runs each: 9 → 10, 7 → 8, and the manifest digest `bb766be4…` → `aaa07476…`.
  - README-records-1-doors.md: "4 reports" → "5 reports", and 7030's row.
  - README-records-1-makers.md: no change.
  - The same diff against `out-r2-1df8dae9` shows only A9's consequences (the tip, 30 → 31, +1,416, +392, 7030's line, block and row, and the counts).
  - Nothing changed that the cures and their mechanical consequences do not explain.

## 2. Every sentence against its source (mandate 3)

### What changes, the merge and the numbers (land-msg.txt:18-27, the banner, the log entry)

| claim | measured | command → result |
|---|---|---|
| 31 commits over `964299d78`, none a merge | 31 and 0 (28 to the READY head, plus three prep commits) | `git rev-list --count 964299d78..834255204` → `31`; with `--merges` → `0`; `..7390939a7` → `28` |
| the trailer count, 31 | every one of the 31 commits names Claude Opus 5.5 as its co-author, and no other name appears; none has a Landing-Basis trailer | a per-commit scan of each message → `31 of 31`, names `{'Claude Opus 5.5': 31}`, `Landing-Basis: 0` |
| 11 files (1 added, 10 modified), +1,416 −178, each file's figures | equal, file for file (the manifest `A` +392, the test module +780 −46, texts.py +144 −76, carry.py +31 −19, the map +22 −22, the register +22, `__init__.py` +9 −6, gate.py +9 −6, `__main__.py` +4, checks.py +2 −2, manifest.py +1 −1) | `git diff --shortstat --no-renames 964299d78 834255204` → `11 files changed, 1416 insertions(+), 178 deletions(-)`; `--numstat`, `--name-status` |
| 10 files land at the tip's blob, 1 resolved | main's side since the base is 16 files (K1's); the one file on both sides is `exchange/CHECKER_CHANGES.md` | → `main side files 16 both sides: ['exchange/CHECKER_CHANGES.md'] branch-only: 10` |
| the register: 22 lines appended, none dropped; every earlier line kept | the base register is a byte prefix of the tip's and of main's; 22 lines, 9,118 bytes appended, one `## ` heading among them | → `base prefix of tip: True appended bytes: 9118 appended lines: 22 \| base prefix of main: True`; `git diff --numstat … -- exchange/CHECKER_CHANGES.md` → `22 0` |
| entry 40, after 32 (HARDENER-1 #327) … 39 (K1-NATIVE-REFUSAL #347) | the engine's own `facts.register_number` | → `register_number: 40 [(32, 'HARDENER-1 #327'), (33, 'AC-10 #332'), (34, 'STAGING-1 #334'), (35, 'MB-1 #336'), (36, '#339'), (37, 'LANDING-ENGINE #345'), (38, 'LIVING-LOOP-CLOCK #346'), (39, 'K1-NATIVE-REFUSAL #347')]` |
| no migration; 0133 stays main's last | the unit touches no migration | → `unit migrations: [] main last: db/migrations/0133_native_refusal_reaches_triage.sql` |
| ENABLE ALWAYS anchor 112, RLS anchor 64 | over the merged corpus (main's 133 migrations, since the unit adds none), stripped by the tree's `packages/spine/tests/sqltext.strip_comments`, counted with the test's own patterns (`test_migrations.py:1968-1976` on main) | → `migrations 133 last 0133_native_refusal_reaches_triage.sql`, `ALWAYS TRIGGER 112 RLS 64` |
| 14 bound files, none touched; no sealed path; no ledger row | 14 bound, 0 touched; 12 sealed paths in `tools/session.py`'s `SEALED`, 0 touched; neither the ledger nor the contract among the eleven | → `bound 14 touched [] \| sealed 12 touched [] \| ledger False contract False` |
| 23 `def test_` added (23 of the module's 117) | the engine's `facts.py_tests` parse: base 94, tip 117, 23 added, 0 removed. A line regex counts 118 at the tip, because the parse excludes a `def test_` inside a fixture string | → `tests base 94 tip 117 added 23 removed 0` |
| the map merges clean and regenerates | at the tip and on the merged tree, the map is byte-equal to its regeneration | `python3 -I -B tools/archmap.py --check` in a `git archive` export of the tip (walls excluded by pathspec) → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `tip exit=0`; on the merged tree → the same line, `merged exit=0` |

The merged tree I built in `<S>` is main's export (walls excluded), with the ten branch-side files copied from the tip's export and the register's 22 appended lines added after main's whole register (`main prefix of merged: True appended 9118`). That is what the resolved-file line says the landing does. `diff -rq` against the tip's export then differs only in K1's files and the register, fix_plan.md and the log.

The merge note (`[substance].merge_note`, land-msg.txt:25) is true as worded:
- the other side since the base is K1 alone;
- the one file on both sides is the register;
- the map changes on main's side only and regenerates byte-equal.

### The law (land-msg.txt:29-40, the Landing-Basis line, the log entry's Basis)

I read each cited line on main with `git show 029dfb7f1:exchange/<file> | sed -n '<line>p'`. Each opens the ruling or rule it is cited for:
- ruling 64 (exchange/RULINGS_2026-09-24.md:78);
- rulings 278, 279, 286, 287 and 290 (exchange/RULINGS_2026-10-14.md, lines 7, 9, 31, 33 and 43);
- ruling 241 (exchange/RULINGS_2026-10-11.md:29);
- ruling 13 (exchange/RULINGS_2026-09-12.md:262);
- ruling 123 (exchange/RULINGS_2026-09-30.md:15);
- rules 36 and 38 (exchange/STANDING_AUTHORITY.md, lines 143 and 158).

I quote none of them. No rulings file changed between `964299d78` and `029dfb7f1` (`git diff --name-status … -- exchange/ | grep -i rulings` → no line, `rc=1`). The glosses are the hand's words and true of what they gloss:
- 64's: the bypass doors 7004 and 7014 each answered ruling 64(b) in writing, as their headings say.
- 278's: the engine's own landing #345 lists 278.
- 279's: `RECORDS_STATEMENT` at the tip (texts.py:295) equals the base's (texts.py:254).
- 286's, 287's and 290's: each names what the cited line rules and what the unit does with it.
- 241's: the engine's comments that cited "root's rule" now cite ruling 241 by file and line. `git grep -c -i "root's rule"` over `tools/landing/*.py` → 4 lines at the base, none at the tip.
- rule 36's engine gloss is narrower than the rule (A7).
- `[basis].statement` is the hand's summary of ruling 64's selected option. It is true as a summary, and it names its door by task rather than by vantage (A10).

### The doors (land-msg.txt:42-48, the banner, the log entry)

- **"6 door reports carried, of the 8 door reports on this unit, 2 ending REFUSED and 4 ending SAFE."**
  - The 8 are 7002, 7003, 7004, 7012, 7013, 7014, 7030 and the signing report (this one, a placeholder at dry). The 6 carried are 7003, 7004, 7013, 7014 and 7030 (records lane) and the signing report (code lane).
  - REFUSED: 7003 and 7030. SAFE: 7004, 7013, 7014 and the signing report.
  - The engine's `carry.code_lane` refuses a signing report that does not end SAFE, so the fourth SAFE can only land true.
- **The opening lines and B headings.** Each opening line quoted for 7003, 7004, 7013, 7014 and 7030 is its report's first line under the save header (whitespace-collapsed containment → `heading-in-msg True` for each). 7003's one B heading and 7030's two are quoted exactly, in the message and in the banner (`B 1 … B-in-msg True B-in-banner True`; `B 2 … True True`).

### The records: every named report's bytes and digest (land-msg.txt:50, the log entry, the four READMEs)

I measured the hand's REC saves with `wc -c` and `shasum -a 256`. "Carried" means the engine's `carry.report`, then `carry.carried_bytes`, at main. Every save is a one-line save header naming its role and number, one empty line, then its unit's FINAL.md bytes (`hdr True blank True body==FINAL True` for all eleven).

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
| `DOOR-LANDING-FOLLOWUP-1-banner-7030.md` | 49,783 | `bbcbd304e1bd3c50d3804b739d1375fdf72f9264d88ca66a4a22e3ab0ac281bb` | 0 | 49,783 `bbcbd304e1bd3c50` | REFUSED | records lane |
| `DOOR-LANDING-FOLLOWUP-1-precheck-r2-7002.md` | 63,265 | `41942c8d0f1f75fa875e9f5bee8434cfd1682629744838b36b36f213c89b5cba` | 0 | — | SAFE | held |
| `DOOR-LANDING-FOLLOWUP-1-precheck-r3-7012.md` | 60,869 | `d1e7fb3dae039ccc4e159a31cdbf96eb2d68202a3b76f55670728e803bae2a7e` | 0 | — | SAFE | held |

- The eight `[records].lane` pins equal the table's sha256 values. The stamp's `final_maker` is the 7021 save's digest.
- The carried bytes equal every README row in bytes, sha256 (16), round and verdict cell: README-records-1-doors.md (five rows), README-records-1-makers.md (three) and README-makers.md (one). No substitution was made, so no "original sha256" cell is filled, and the redaction sentence's conditions hold vacuously.
- The eight lane reports total 359,507 carried bytes. The engine's own `carry.part_bytes` estimate for its one part is 378,012 (files, READMEs and the fixed reserve), under the 400,000-byte threshold (`carry.lanes` → one part of eight; limit 400,000, cap 800,000).
- **Held reports, each with its reason.** No word of either is quoted. 7002 and 7012 are each held because they write working folders as leading-tilde paths: 8 lines and 3 lines. `carry.redact` never replaces that form; it replaces only the home path and its dash-encoded spelling. Their only absolute-path-shaped matches are the rule labels of their own scans (2 lines each). Each screens NEW 0 (section 3) and passes the engine's guard. Both reasons are true as worded.

### What it is, what it does not do, what does not change (the `[substance]` fields; land-msg.txt:3-16 and :96; the banner; the log entry)

These describe the tip's code, judged against `git diff 964299d78 834255204`:
- **The re-worded fixed words.** The diff re-words the records message's opening and correction paragraph, the reversal paragraph, the code basis statement, the home-path gloss, the redaction sentence, the carried-file header, the verdict cell's fallback and the README lines. `RECORDS_STATEMENT` is unchanged, as above. The corpus witness `test_every_generated_text_copies_no_ruling_in_its_own_words` exists at the tip.
- **The counts sentence.** `SAVED` and `LATER` (texts.py at the tip) say what is counted. `LATER` names the CI door's review of this pull request (`1a1f7318c`).
- **The carried-refusal sentence.** Commit `4438415d7` and its witness `test_every_carried_refusal_the_texts_name_is_retold_or_quoted_where_they_say_so`. Door 7013 measured it (B1 cured, 04:49Z entry).
- **The id sentence.** `ADVISORY_ID` is checked before the decision's route reads its report (texts.py:387). The refusal names 1 to 99 with no leading zero. The id test covers four routes: held-lane, held-file, carried and main-copy (`dc4bee571`).
- **The guard sentence.** `one_pass` and `records` each run `carry.guard` over the message before it is written (`__main__.py`, `da81f42bf`).
- **The size-line sentence.** Under the cap, `size_line` returns "within that cap" with no remainder clause. Over the cap it is the remainder (`1a1f7318c`; the witness asserts both sides).
- **The gate sentence** (`f36aa135`, which changes gate.py and its test) **and the label sentence.** At the tip, the message's label for what a unit does not do (texts.py:490), the log entry's label for the checker moves (:619), and the banner's five labels for what it is, what it does not do, the checker moves, the merge and what does not change (:576-606) each say the hand's words follow.
- **The catalogue sentence:** section 5.
- **`what_it_does_not_do`.**
  - The unit changes no landed manifest: its only manifest is new.
  - It changes no evidence record, and no checker outside the engine and its test module.
  - The records log entry is still written under the at-sign and account-name checks only (`write.append_entry`, unchanged).
  - No text quotes a held report's words.
  - Texts dried on the earlier engine differ, and this package is one (A11).
- **`what_does_not_change`.** Over the 94 tests common to base and tip, no test's count of assert, fail, refuses or passes calls fell, no test was removed and no skip was added (an AST count → `common tests 94 decreased: {} skips base 0 tip 0 removed tests []`).
- **`checker_moves`.** Only the engine's test module moves among the checkers. The register gains one entry, one `## ` heading among the 22 lines, appended after main's whole register, its number in the provisional form "39 (provisional, engine-followup) · 2026-10-29".
- **`revert`.** It names the engine's files, the map and the test module together, and keeps the entry. It is true of the eleven files.

At this depth every `[substance]` sentence is true of the tip's code. Its behaviour under test rests on the doors and the gate (A8).

## 3. The ruling-241 screen (mandate 4)

Every run exited 0 (`exit=0` in all 42 outputs). Both variants of the instrument gave the same class counts on every file.
- **The shipped instrument's corpus lines.** `corpus: rulings blobs 18 founder files 13 normalized chars 1387099 distinct windows 1311944` and `main landed text (brief): 1911 text blobs of 1931 non-walled names; corpus blobs left out 18; binary or non-UTF-8 left out 2`.
- **The M-set copy's corpus lines.** The same corpus line, and `main landed text (brief): 1942 text blobs of 1962 non-walled names; …`.

The lines below are the shipped instrument's.

| file | result line | NEW |
|---|---|---|
| land-msg.txt | `FAILING HITS: 20 \| by class: {'PRIOR': 20} \| T1 0 T2 20 \| messages 0` | 0 |
| banner.txt | `FAILING HITS: 7 \| by class: {'PRIOR': 7} \| T1 0 T2 7 \| messages 0` | 0 |
| banner-wrapped.txt | `FAILING HITS: 7 \| by class: {'PRIOR': 7} \| T1 0 T2 7 \| messages 0` | 0 |
| log-entry.txt | `FAILING HITS: 9 \| by class: {'PRIOR': 9} \| T1 0 T2 9 \| messages 0` | 0 |
| README-doors.md | `FAILING HITS: 8 \| by class: {'PRIOR': 8} \| T1 0 T2 8 \| messages 0` | 0 |
| README-makers.md | `FAILING HITS: 6 \| by class: {'PRIOR': 6} \| T1 0 T2 6 \| messages 0` | 0 |
| README-records-1-doors.md | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` | 0 |
| README-records-1-makers.md | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` | 0 |
| the manifest copy | `FAILING HITS: 14 \| by class: {'PRIOR': 14} \| T1 0 T2 14 \| messages 0` | 0 |
| the register's 22 appended lines | `FAILING HITS: 1 \| by class: {'PRIOR': 1} \| T1 0 T2 1 \| messages 0` | 0 |
| 6593's carried bytes | `FAILING HITS: 2 \| by class: {'PRIOR': 2} \| T1 0 T2 2 \| messages 0` | 0 |
| 6596's carried bytes | `FAILING HITS: 9 \| by class: {'PRIOR': 9} \| T1 0 T2 9 \| messages 0` | 0 |
| 7003's carried bytes | `FAILING HITS: 9 \| by class: {'PRIOR': 9} \| T1 0 T2 9 \| messages 0` | 0 |
| 7004's carried bytes | `FAILING HITS: 10 \| by class: {'PRIOR': 10} \| T1 0 T2 10 \| messages 0` | 0 |
| 7008's carried bytes | `FAILING HITS: 6 \| by class: {'PRIOR': 6} \| T1 0 T2 6 \| messages 0` | 0 |
| 7013's carried bytes | `FAILING HITS: 10 \| by class: {'PRIOR': 10} \| T1 0 T2 10 \| messages 0` | 0 |
| 7014's carried bytes | `FAILING HITS: 12 \| by class: {'PRIOR': 12} \| T1 0 T2 12 \| messages 0` | 0 |
| 7030's carried bytes (new to the lane) | `FAILING HITS: 14 \| by class: {'PRIOR': 14} \| T1 0 T2 14 \| messages 0` | 0 |
| 7021's carried bytes (final maker) | `FAILING HITS: 12 \| by class: {'PRIOR': 12} \| T1 0 T2 12 \| messages 0` | 0 |
| held 7002 (class only) | `FAILING HITS: 11 \| by class: {'PRIOR': 11} \| T1 0 T2 11 \| messages 0` | 0 |
| held 7012 (class only) | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` | 0 |

- **Counts per class over the 19 files that enter main.** PRIOR only, 166 rows: the eight texts 67, the manifest and the register lines 15, the nine carried reports 84. There is no NEW, SEALED, BASE, ATTRIBUTION or BRANCH-MESSAGE row. A count of NEW rows over all 42 JSON outputs → `0`. 7030's save measures PRIOR 14, as root's 23:24 IST entry records.
- **R241-CITE.** The instrument's citation patterns (the `ruling N (path:line)` form and the R241-MARKER form) pass a whole cited span. The instrument does not list passed rows by class. No row is NEW, so no citation question arises.
- **SCREEN LEFT.** I copied the lead instrument into my unit folder as `r241_lead.py`, with only its M changed to `029dfb7f1` (sha256 `b2e45067465c157f10bcdc259274acd296d01c3e182da5e07f6bc78a035a5b81`, the same bytes door 7030 used). I ran it over `<H>` and the tip, with my scratch folder as the working directory, so its pickle of spans stays out of my unit folder. It read `T1 lines 456 T2 added non-empty lines 1432`, `rulings files 18 founder files 13`, `T1 window>=24 runs 31` and `T2 window>=24 runs 69`. Result: `FAILING HITS: 33`, `exit=0`.
  - **T1 (messages): none.** All 31 messages' window runs pass as session URLs, and their 3 quoted spans are in no corpus file.
  - **T2: 33 rows** (23 runs, 10 quoted): the manifest 16, texts.py 7, the test module 7, carry.py 1, CATALOGUE_MAP.md 1, the register 1.
  - **Classing.** The lead tool does not class a row PRIOR or NEW. I classed the same population with the M-set copy of the 6509 instrument in range mode (`--frm 029dfb7f175f6b45dd6539b794fff385b06fb052`, head `834255204`): `FAILING HITS: 32 | by class: {'PRIOR': 32} | T1 0 T2 32 | messages 31`, `exit=0`. Its rows fall per file as the lead's do, except one: manifest :97 (14 characters), the forced cite opening of ruling 241's row, which the 6509 instrument passes as a citation under root's R241-MARKER class (22:53 IST entry) and the older lead tool has no class for. Every other location and length matches.
  - **NEW 0, and no T1 row.**

## 4. The typed manifest fields (mandate 5)

- **`[unit].title`** is true of the code (section 2). Its "every commit message it writes" covers the code message and each records message, the two messages the engine writes. **`[unit].rulings`** (`64 278 279 286 287 290 241`): each is cited in the law list, at a line that opens it.
- **`[basis].statement`** is a summary (A10), and it screens PRIOR only, inside the manifest's 14. **`[basis].session`** and **`[basis].co_author`**: section 1, 7030's B2.
- **`[[basis.cites]]` what:** true as worded (section 2).
- **The 42 `[[decisions]]` rows over 59 advisory ids.** I scanned each door's FINAL.md for its A ids:

  | door | rows | ids |
  |---|---|---|
  | 7002 | 8 | A1-A14 (14) |
  | 7003 | 12 | A1-A12 |
  | 7004 | 7 | A1-A7 |
  | 7012 | 2 | A1-A11 (11) |
  | 7013 | 7 | A1-A9 (9) |
  | 7014 | 6 | A1-A6 |

  The script reports `rows 42 ids 59`, every id decided once with no duplicate (`decided True`, `dupes 0` for each door). 32 rows quote their door's heading and 10 are id-only (the held prechecks'), as the message says. Each of the 34 quoted A headings is in its carried report (`quoted A headings 34 not contained 0`). 7030's eleven advisories have no row. The message says only that the rest of a door's advisories stand in its carried report, which is true of 7030's.
- **"Answered by commit X" rows.**
  - Every named commit is in `964299d78..7390939a7` (`1a1f7318c`, `dc4bee571`, `4438415d7`, `2d981a843`, `da81f42bf`, `50599b10a`, `e6623b7c9` → `in-range=1` each). Every named test exists at the tip as a `def` (all nine names → `tip=1`).
  - Every row's claim is true of its commit's diff:
    - **7003's A1, A4, A5 and A6** (`1a1f7318c`). `LATER` names this pull request's review. The doors label says "cut at 240 characters" and gives the `<HOME>` form. The size line's under-cap branch adds "within that cap", and its test asserts both the under-cap and the over-cap result. The id refusal says "from 1 to 99 with no leading zero". Each string is in the named test's added lines.
    - **7003's A3, A8 and A12, and 7004's A4 and A6** (`dc4bee571`, the test module only). It adds the law-list witness. `r241_runs`' docstring loses its campaign locations. The id test gains main's copy as its fourth route. The corpus witness's docstring names the four shapes it does not check and keeps the instrument as the screen of record. The network witness treats a `run` whose program is not a string literal as unread unless `allow` names it.
    - **7003's A7** (`1a1f7318c` and `4438415d7`). Both change the catalogue map. No test reads the map's contents: the one test line naming it (test module :730) asserts that a path string is in another manifest's field.
    - **7004's A1** (`2d981a843`). `RECORDS_STATEMENT` returns to the base's words.
    - **7004's A2** (`da81f42bf`). It adds `carry.guard` over the code message in `one_pass` and over each records message in `records`.
    - **7004's A3** (`50599b10a`). carry.py's B-heading pattern admits one line break inside the CI form's words.
    - **7004's A5.** Section 1.
- **"Routed by the hand" rows.**
  - 7013's A1, A2 and A9, and its A7 first: root's 04:49Z entry routes them to the next engine follow-up, as the rows say.
  - 7014's A5 is not named in that entry. Its row states its own basis, "with the ordinary door's A7", and the two are one defect (A1).
- **"Left as …" and "noted" rows.** I read each against its door's report; the held reports were read and are not quoted.
  - **7002's rows.** A1/A2, A4 and A12 are that precheck's questions put to the doors. A3 is answered by `pii.non_fictional_pii`'s own docstring. A5 is answered by maker 7008's whole-module sabotages. A6 by the bypass doors. A7 by ruling 286's generated number. A8-A11, A13 and A14 are the precheck's measurements.
  - **7012's rows.** A1-A3 were put to the doors, and neither round-3 door wrote a blocking finding: each one's `## BLOCKING` section reads `**None.**`. A4-A11 are measurements.
  - **7003's rows.** A2 the door accepted in its own words. A9 and A11 are as maker 7008 records. A10 is not done, as 7008 records with its reason.
  - **The others.** 7004's A7 is as 7008 records. 7013's A3, A4, A5, A6 and A8, and 7014's A1, A2, A3, A4 and A6, each say what their door wrote and measured.
- **The two `not_carried` reasons:** true as worded (section 2). **The eight `[records].lane` pins:** equal the saves. **`[substance]`:** true of the tip's code (section 2).
- **The comments.**
  - The id, door tag and glob hold no capitalised form of the engine's name. The landed engine manifest's glob is `*ENGINE*` (`landing-engine.toml:135`), and `fnmatch` over REC → `matches *ENGINE*: 67 of them this unit: 0`. The glob `*-LANDING-FOLLOWUP-1-*` matches exactly the eleven saves.
  - Every save opens with the stated line, role and number (eleven of eleven).
  - "The final maker: the report of the landing-prep maker whose commit adds this manifest" is true of 7021 and `6761b489e`.
  - The lane comment: section 1.
  - "The prep that wrote this file added this one file to the unit's branch and changed nothing else in the tree" holds whether "the prep" is 7021's commit alone or all three prep commits. Each changes only this file, and together they add it (`git diff --name-only 7390939a7 834255204` → the one path). It does not say that 7021 wrote the file as it now stands, and no text does.
  - `[deps]`' "no migration, no settings row and moves no sealed path" holds over the eleven files.

## 5. The anticipated refusal classes (mandate 6)

- **A decisions row's attribution (7030's B1).** Every "answered by commit" row: section 4. Each change a row names is in a commit the row names.
- **The attribution lines (7030's B2).** Section 1: supported.
- **A refused signing door joins the population (7030's A9).** Section 1 and section 6.
- **An addition falsifies its neighbours.** I swept every sentence in the manifest and the texts about the lane, the carried set, "clean", REFUSED reports, the doors, or what the manifest names. Each is true against the eleven saves and the lane as it now stands:
  - the lane comment (section 1);
  - "Every save opens with the line" (eleven of eleven);
  - the signing-door comment (:12-14). It describes the signing door's name. 7030's save also fits that pattern, but `checks.inputs` refuses a lane row as the signing door;
  - "the two it holds" and "each with its own reason";
  - the doors count and list;
  - the records paragraph (8 of the other 10, 5 door and 3 maker);
  - "No carried record contains the home path" (0 substitutions over the nine carried reports);
  - the log entry's refusal sentence. "Every refusal in its door's own words" holds: 7003's B1 and 7030's B1 and B2 are quoted, and both held reports end SAFE;
  - the README counts ("5 reports", "Of the unit's other 10 reports, 8 follow … and 2 … are not carried").
- **Catalogue rows (6546's B1 class).** `git diff 964299d78 834255204 -- tools/landing/CATALOGUE_MAP.md` changes 22 tip lines:
  - the count line (:11);
  - 17 rows that listed no witness at the base (each base cell opens with `—`) and name one now: H2, H9, H10, H11, H18, H21, H24, H27, I10, I12, T14, T15, W2, W3, W5, W6 and W7;
  - four rows that already named witnesses: carry sentences :231, retold refusals :232, :257 and :269.

  For every changed row, each named test exists at the tip and asserts a refusal. Each subTest label a row names (H10, H11, H18, I12; H24, H27; T14, T15; W2, W3, W5, W6, W7) appears in its test's source. That each witness refuses on the check it names rests on maker 7008's recorded runs and doors 7013 and 7014: I ran no test.

  The count line, re-counted by a script over the rows at the tip → `{'implemented': 116, 'generated away': 31, 'dropped': 1} total 148`. Of the implemented, 25 name no witness (`A1, B5, D7, H1, H7, H12, H13, H16, H20, H22, H23, H26, H32, I1, I2, I3, I4, I8, J1, J2, J5, J6, T5, T9, T12`). Their E2E-only rows are B5, H20, I1, I2, I3 and I8, as the line says, and its second group is fourteen rows, as it says.
- **The appended entry's form (6595's B1 class).** I read every sentence about the entry, over the manifest and the eight texts:
  - the `checker_moves` bullet;
  - the resolved-file line (main's file whole, then the unit's 22 lines);
  - the numbers paragraph ("39 (provisional, engine-followup) · 2026-10-29" lands as 40);
  - the merge note, the reversal, and 7002's A7 and 7004's A5 rows.

  Each is true of the 22 lines as they merge. The first appended line is the span's one `## ` heading, with that number, tag and date, and nothing is dropped. 7004's A5 row now credits the entry's words to `e6623b7c9`, which made them.
- **Unstated qualifiers.** Section 7.
- **Carried refusals.**
  - **7003's B1.** It is carried in records part 1, marked REFUSED, its heading quoted exactly and counted. Round 3 cured it (maker 7008, `4438415d7`), and door 7013 found it cured (04:49Z).
  - **7030's B1 and B2.** They are carried the same way, both headings quoted. Root's `5054bec4d` cured them, as section 1 measures.
  - **What the texts say.** No text calls any of the three set aside, overruled or withdrawn. No typed field or generated sentence says any of them was cured.
  - **7030's B2 heading.** It says that the land message's last line names Claude Fable 5.1, and it stands inside a land message whose last line now names Claude Opus 5.5. It reads as a carried refusal of an earlier package, not as this message's claim:
    - it is quoted under "The doors, in their reports' own words";
    - it sits beside the report's own opening, which says the door read "LANDING-FOLLOWUP-1's dry package", and its REFUSED verdict;
    - the carried report itself names PACKAGE 39681fdf9188e867 on its third line;
    - the message's own sentence is only that door 7030's report ends REFUSED with these headings, which is true.

    7030's B1 heading reads the same way beside the corrected row. No falsehood is hidden; the missing cure sentence is the engine's gap (A3).
- **The log heading's class.** "product landing" is main's engine's fixed word for every code landing (texts.py:548 on main). It is also the tip's word (texts.py:614). Main's log holds it for #345, #346 and #347 (`session/HANDOFF_LOG.md` lines 1689, 1695 and 1701 on main). It is the code lane's label, not a claim about ruling 64's class (A4).
- **7021's INCOMPLETE ground.** No text states or implies a local Linux verdict or a complete prep. Over the eight texts and the manifest, `grep -c -i linux` → 0 each, "complete" or "INCOMPLETE" → 0 each, `V.6` → 0 each. The final maker's carried report opens with its INCOMPLETE line, as written.

## 6. The population, measured (mandate 7)

- **Method.** `grep -l -i -E "engine-followup|engine follow-up|LANDING-FOLLOWUP-1|b4dd29bd6|a3a81404f|7390939a7|6761b489e|834255204"` over every folder's BRIEF.md, FINAL.md and REPORT.md in `<W>` (1,850 folders). Then I read each matched brief's first line and checked for RETIRED files.
- **On this unit: 12 reports.**
  - makers 6593, 6596 and 7008, and prep maker 7021;
  - prechecks 7002 and 7012;
  - doors 7003, 7004, 7013 and 7014;
  - banner door 7030;
  - this report.

  The first eleven are saved in REC, each byte-equal to its FINAL.md under the save header. Each is carried, held and named, or the final maker. Root's measure of eleven saves equals mine, and this report makes twelve once root saves it. None of these folders holds a RETIRED file.
- **CI reviews: none.** `gh pr list --repo librationhq/platform --state all --search "head:claude/engine-followup" --json number,headRefName,state` → `[]`, `exit=0`.
- **Exclusions, each judged.**
  - The ones 7030 judged still hold:
    - engine-followup-2's 7015, 7016, 7018, 7019, 7022 and 7029;
    - rulings-record-a42's 7017, 7020, 7024, 7025 and 7028;
    - LANDING-ENGINE's 6516, 6519, 6523, 6524, 6531, 6532 and 6557;
    - K1's 6591, 6595, 6599 and 7000;
    - NA-1's 7001;
    - EM-1+J6's 7023;
    - the cross-unit investigators;
    - root's folder.
  - Registered since 7030:
    - 7031 (t3-trail-ledger maker) does not match.
    - 7032 (rulings-record-a42, round 3) matches only through a line about engine-followup-2's cite.
    - 7034 (t3-trail-ledger precheck) and 7036 (reseal-ci-314 maker) match only through a line noting that LANDING-FOLLOWUP-1 also carries a provisional register entry 40.
    - 7035 (precheck of engine-followup-2's cure round) matches because that item is stacked on this unit's head `7390939a7`.

    Each is another item, rightly excluded (A5).
- **The texts' counts equal mine.** Each is over the reports saved and named as of the landing commit, with this signing report included where the code lane counts it:
  - "6 door reports carried, of the 8 door reports on this unit, 2 ending REFUSED and 4 ending SAFE": section 2;
  - "8 reports, 5 door and 3 maker or investigator, of the unit's other 10": the 12 reports less the signing report and the final maker's;
  - "Of the unit's other 10 reports, 8 follow in the records lane and 2 named in the landing message are not carried": the same ten;
  - "5 reports" in README-records-1-doors.md: 7003, 7004, 7013, 7014 and 7030;
  - "part 1, 8 files (5 door, 3 maker or investigator: …)": the part's eight reports (A6);
  - "This commit carries 4 files": the signing report, the final maker's, and the two code-lane READMEs;
  - "32 rows … 10 rows": section 4.
- **Verdict on the population.** No report on this unit is unsaved, and none is unnamed.

## 7. My own sweep of counts and universals (mandate 8)

I measured each over its whole population, this report and later saves included.
- **Held as worded, in the texts.**
  - the commit, file, line, trailer and test counts of section 2;
  - "10 branch-side files", "1 file is resolved by one rule each" and "0 clean merges carrying both sides' patches";
  - "22 lines … no line dropped" and "keeps every earlier line as written: the unit only appends";
  - "every one on main at this landing's base";
  - "of the 14 files … it touches none";
  - "23 `def test_` … (23 of the module's 117)", by the engine's parse;
  - "no sealed path, no migration, no stranger-source binding and no capability-ledger row";
  - "no existing test assertion is removed or skipped";
  - "the unit's one entry", "One file changes on both sides" and "only the engine's own test module moves";
  - "it changes no landed manifest, no landed record" (no landed manifest or evidence file is touched; the register is only appended to, as the same message says);
  - "it quotes no word of a held report";
  - "the code message and each records message" and "on every route" (four routes witnessed);
  - the door, record, part, file and row counts of section 6;
  - "Each carried file is the hand's saved bytes", "No carried record contains the home path of the account" and "each named in the landing message with the hand's reason";
  - "every ruling it cites with its line and every refusal in its door's own words".
- **Held as worded, in the manifest's typed fields and comments.**
  - "Every save opens with the line …";
  - the lane comment's clauses (section 1);
  - "the two it holds" and "each with its own reason";
  - "added this one file … and changed nothing else";
  - "each is a missing witness on code the door found right today, and none blocks";
  - "each entry of that list admits exactly one call today, as the door measured";
  - "the door measured each clause true";
  - "no manifest names a file outside the four prefixes, as the door measured";
  - "each now says the id is checked before the decision's route reads its report". I checked it at the tip: the docstring :379, the comment :387, and the register entry's span, which holds the new words once.
- **Held only under a reading the same text gives** (main's forms, already landed three times):
  - "part 1, 8 files (…)", whose parenthesis says what the eight are (A6);
  - the counts "on this unit", which are as of the landing commit (A6);
  - "never here" in the lane comment, read by its paragraph's subject (A2).
- **Failed as worded:** none.

## 8. The carried reports and the guard (mandate 9)

- **The nine carried reports.** I measured the lane's eight and the final maker's after carry, with the engine's `carry.report`, `carry.carried_bytes` and `carry.guard` from `<E>`'s clone. The guard ran over a merged tree in `<S>` (main's export plus the unit's files, with a git index so that `carry.identifiers` reads it). It applies the tree's person-data guard with the trailer address removed, the receipt and digest-claim shapes, and the account-name check.
  - Substitutions: 0.
  - Carried bytes and sha256: equal to the README rows (section 2).
  - Guard: `guard pass` for all nine.
  - A line scan for the account's home path, its dash-encoded spelling, a leading-tilde path, the account name, an absolute home-rooted path, a temporary path, and the names of the reviews folder, the ceremony folder, the hand's worktree and the scratch folder → 0 lines in each.
- **7030's report, new to the lane:** 0 substitutions, 49,783 carried bytes `bbcbd304e1bd3c50`, `guard pass`, 0 lines on every pattern. Its at-signs are none.
- **The worktrees folder.** Two carried maker reports, 6593 and 6596, name the worktrees folder in relative form, 5 and 6 lines, with no home prefix, tilde or account name. Under root's rule E2-P (2026-10-27T12:54Z), a private reference is an absolute path into the home or a private folder, so these pass (A9).
- **The two held prechecks.** Guard pass. Tilde lines: 8 (7002) and 3 (7012). Their other path-shaped matches are their own scan labels, or lie inside those tilde lines. NEW 0 each. Each reason is true as worded.
- **The eight texts, the manifest and the register lines.** Run through the same guard and the same scan, also for `W/<unit>` and `E/` forms. Every guard passes, and every pattern finds 0. The land message holds two at-signs: the trailer's address, and the quoted heading of 7014's A1, which names the at-sign character itself. `<HOME>` appears in the READMEs and the register lines only as the literal token in a sentence about it.

## 9. The prep commits (mandate 10)

- `git diff --name-only 7390939a7 834255204` → `tools/landing/manifests/landing-followup-1.toml` only (rule R1), so the tree is otherwise the READY head's.
- `archmap --check` at the tip → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `tip exit=0`.
- The three prep messages are each in their own words: a subject, then one paragraph on what the commit changes and why. Each carries the two trailers:
  - `6761b489e` (7021) carries `Co-Authored-By: Claude Opus 5.5` and the earlier session `…session_01BemyGKSXVWXtkBLkSTAej5`, which register.py's trailer held when 7021 was briefed;
  - `5054bec4d` and `834255204` (root) carry `Co-Authored-By: Claude Opus 5.5` and `…session_01RY4PqMGdXLPUnMFHHEmPek`.
- All 31 messages screen with no T1 row (section 3).
- The READY head `claude/engine-followup-7008` is a local branch of `<H>` at `7390939a7`. The clone holds `refs/remotes/origin/claude/engine-followup-prep-7021` at `834255204`, from root's check.

## 10. This report (mandate 11)

This file's frozen bytes have their own result line, guard result and private-reference scan, recorded in COMPLETION.json. The instrument and command are those of section 3, with this file as `--textfile`. The guard is `carry.guard` over the save form: the one-line header, one empty line, then these bytes. The first line holds no at-sign, double quotation mark, backtick or path. This report names no home path and no path into the reviews folder, root's ceremony folder or the temporary directory. It quotes no ruling text and no word of a held report.

## Slips, disclosed

- **`cd` in a command chain.** My first clone command began with `cd` into `<E>`'s clone, followed by read-only `ls-remote`, `rev-parse` and `status --no-optional-locks`. Several later read-only commands began with `cd <S>`, or `cd` into an export in `<S>`, followed by `&&`. After the first, I used `git -C` for the clone.
- **zsh's colon modifier.** One loop wrote `$r:tools/…`, which zsh read as a modifier, and git refused it twice. I re-ran it with `${r}` braced. Nothing was written.
- **An `echo` of equals signs** that zsh rejected. Harmless.
- **Two `grep` patterns over the complexity limit.** I re-did them in Python.
- **A safety check refused one summarizing command.** Its nested zsh expansion was misparsed as a possible removal. No removal was intended or made. I re-did the summary in Python.
- **The held prechecks' path matches.** To judge their class, I printed the path-shaped matches of the two held prechecks, about 30 characters of context each, to my own terminal. None of it is quoted here.
- **Pipes.** Several read-only outputs went through `head`, `cut`, `grep`, `sed` or `tr`, which hides an exit status. Where an exit status mattered (the archives, every screen, archmap, ls-remote, gh), I printed it directly.
- **Background launches.** I launched the screens and the lead screen with `nohup … &`, as the brief directs for long runs. One `ps` count of `r241_lead.py` processes read 9: other units' copies were running too, and I touched none.
- **Earlier output files.** An early `ls` of my scratch output folder showed results written within a minute, faster than 7030's timing. I confirmed each by its own exit line.

## BLOCKING

**None.**

## Advisory

- **A1. 7014's A5 row says "routed by the hand", and root's 04:49Z entry names only 7013's A7** (7030's A1, still open).
  - The row states its own basis, "with the ordinary door's A7". The two are one defect in `write.append_entry`, with one cure.
  - Root may record 7014's A5 by name beside 7013's A7.
- **A2. The lane comment's "never here" (manifest :23) is true of its paragraph's subject, the lane, and would be false read as "never in this file".**
  - The final maker is named at :103, and :14 says `signing_door` is named before `run`.
  - The engine enforces the lane reading. A later manifest could say "never in the lane".
- **A3. No generated text says that 7003's B1 or 7030's B1 and B2 were cured** (door 7000's A5 form; 7030's A2).
  - 7030's B2 heading, about "the land message's last line", now sits inside a message whose last line differs. It reads as a carried refusal of an earlier package, with its opening naming a dry package and its report naming PACKAGE 39681fdf9188e867.
  - No decision row can name a B id, so the engine has no field for a cure. A row type for a carried refusal and its cure, and the package a refused signing door read, belong to the engine follow-up.
- **A4. The log heading's "product landing" is main's engine's code-lane label** (texts.py:548), on all three of main's engine landings and kept at the tip (texts.py:614).
  - It is not a falsehood of this package.
- **A5. I judged five units registered since 7030: 7031, 7032, 7034, 7035 and 7036.** Four of them mention this unit, and none is on it.
  - 7031 does not match the search at all.
  - 7034 and 7036 note that this unit also carries a provisional entry 40. Ruling 286's generated number resolves the order at each landing.
- **A6. Main's count forms** (door 7000's A3; 7030's A4 and A5).
  - "part 1, 8 files (5 door, 3 maker or investigator: …)" counts the part's reports. That pull request also adds its two `README-records-1-*.md` files, and the parenthesis lists only the three maker files after its colon.
  - The door counts are as of the landing commit. The CI door's review of the code pull request will be a door report on this unit written after these texts, and main's engine does not say so in this package's words. The tip's `LATER` does.
- **A7. The engine's gloss for rule 36** (texts.py:416 on main) is narrower than the rule.
  - Every ruling this package cites is on main at its base, so no claim here is false (7030's A6).
- **A8. The behavioural claims rest on doors 7013 and 7014, on maker 7008's and prep maker 7021's recorded runs, and on the gate and CI.**
  - I read at diff and AST level, and ran no test. No test run is required.
  - Root's 22:03 IST ruling records the Linux leg of 7021's witness 3 as not established locally, with CI's Linux run on the landing PR as that leg.
- **A9. Carried makers 6593 and 6596 name the worktrees folder in relative form,** 11 lines in all.
  - Rule E2-P makes these no private reference (7030's A7).
- **A10. The basis statement is the hand's summary of ruling 64,** naming its door by its task rather than by its place and vantage (7030's A10).
  - This landing meets the ruling's form: the bypass doors 7004 and 7014 answered 64(b) in writing.
- **A11. The texts were generated by main's engine, the engine before this unit** (7030's A11).
  - The `what_it_does_not_do` bullet says so. After this unit merges, every other unit's package must be dried again on the new engine.
  - This package therefore still carries main's labels: "What it does not do, as the code names it" over the hand's bullets (land-msg.txt:9), and the banner's "IN THE UNIT'S OWN WORDS", "AS THE CODE NAMES IT" and bare "THE CHECKER MOVES.". These are the labels the unit re-words, and its own `what_it_is` says so.
- **A12. This package can no longer pass `run` on this host's clock, and a new dry needs a fresh signing read.**
  - The stamp is dated 2026-10-31. The host's local date became 2026-11-01 at 18:30Z, and `run` refuses a changed date (`__main__.py:113-114`).
  - A new dry changes every dated text and the evidence directory's name, so it writes a new PACKAGE line. `run` then refuses any signing report that does not quote that line (`__main__.py:123-124`).
  - The texts do not hide this, and no text claims the run's date. My SAFE is on package a576a04c330d2174. Whether to re-dry and re-door is the orchestrator's call.

## Could not verify

- I did not run `check`, `dry` or `run`. Instead I reproduced, read-only, the package digest, the manifest digest, the register number, the carried bytes and README rows, the anchors, the numstat, archmap and the screens.
- That each catalogue witness refuses on the check it names, and every behavioural claim of the `[substance]` fields. I read them; I ran no test.
- That root runs `run` in session `session_01RY4PqMGdXLPUnMFHHEmPek` on Claude Opus 5.5. The record holds both today. It cannot hold a future act. If either changes, the manifest must change, and `run` refuses a manifest that moved since the dry.
- That `run` can use this package at all. The local date has rolled past the stamp's (A12).
- That root's `run` carries this report's saved bytes unchanged and fills the placeholders (`__SIGNING_NAME__` and the rest) with this report's name, round and heading.

SAFE
