*Saved verbatim from the report of door 7055 on LANDING-FOLLOWUP-1; nothing below this line is added or removed.*

#7055 DOOR-LANDING-FOLLOWUP-1-banner-r5: the signing door's reading of LANDING-FOLLOWUP-1's fifth dry package against the record

PACKAGE e7e2610d3830ec9b

Worker 7055, a door of the banner vantage, fresh. I made no part of LANDING-FOLLOWUP-1 and judged no earlier package or round of it. I am none of the units the brief excludes (6593, 6596, 7002, 7003, 7004, 7008, 7012, 7013, 7014, 7021, 7030, 7033, 7038), and my folder holds no RETIRED file. The final maker's report, the claim I read, is `M-LANDING-FOLLOWUP-1-prep-7021-report.md` (35,345 bytes, sha256 `a2b3502486fb0dcbd6d3a275bedd584921c1f8a435ef399ddecc69449a75f5d4`). My start file records 2026-11-02T18:49:46Z, so my mandatory stop is 21:49:46Z. Every time below is UTC, read from the system clock, unless it says IST.

**The host's date at my start.** `date` at 18:49:46Z read `Tue Nov  3 00:19:46 IST 2026`. The stamp is dated 2026-11-03, so on this host `run` can use this package until the local date turns, at 2026-11-03T18:30Z (00:00 IST on 2026-11-04). My date at finish is in section 11.

Notation. `<H>` is the hand's checkout, `<E>` root's ceremony folder for this unit (its clone of main, its dry output and its comparison folders), `<W>` the reviews folder and `<S>` my own scratch folder. Each is named in words only. Everything I did in `<H>` and `<E>` was read-only; I ran git status there only with `--no-optional-locks`. I imported the engine from `<E>`'s clone with `python3 -I -B` and `PYTHONDONTWRITEBYTECODE=1`, putting the clone first on `sys.path` from scripts in `<S>`, with a working directory outside `<E>`. The ruling-241 instrument is worker 6509's `r241_6509.py`, sha256 `52c7294d196ffd55ebe27cd0103b9a31357568ffa8d0d84bafdd2d1e46233ee2`, the sha the brief gives and the one door 7038 used. I ran it as `python3 -I -u r241_6509.py <H> 029dfb7f175f6b45dd6539b794fff385b06fb052 --textfile <file> --json <S>/…`. Because it keeps its own constant M (`7d9185ace`), I also ran a copy in `<S>` whose only change is M set to `029dfb7f175f6b45dd6539b794fff385b06fb052` (sha256 `f9d8f5bc8860b8fb513a43b4cbf03a96cdc9c29127f9364ebff0bd4b0f8d02be`, the same bytes doors 7030, 7033 and 7038 used; `diff` shows one changed line, line 13). In each result line below I cut only the trailing peak-RSS and seconds fields.

## 0. The package is root's (mandate 1)

| item | measured | command, then result |
|---|---|---|
| tip and main on origin | `9ab2ec2fbb5943f45884b0831e1b3361063a8ab1` and `029dfb7f175f6b45dd6539b794fff385b06fb052` | `git ls-remote origin refs/heads/claude/engine-followup-prep-7021 refs/heads/main` in `<E>`'s clone gives those two lines, `exit=0`. The brief's full tip has 39 characters (one `b` fewer after `9ab2ec2f`) and names no object; the short form `9ab2ec2fb` and every text carry the real one (A16) |
| the clone | main, clean | `git rev-parse HEAD` gives `029dfb7f175f6b45dd6539b794fff385b06fb052`; `git --no-optional-locks status --porcelain \| wc -l` gives `0`. The ignored entries are bytecode folders and the web build's outputs (section 11 for their dates) |
| the tip's commits over the READY head | five, each a child of the one before: `6761b489e` (parent `7390939a7`), `5054bec4d`, `834255204`, `0710f36ce`, `9ab2ec2fb`. Merge base with main `964299d78c11338a511fc40f236834f342b7ef0b` | `git log --format='%H %P %s' 7390939a7..9ab2ec2fb`; `git merge-base 029dfb7f1 9ab2ec2fb` |
| DRY-STAMP | sha256 `7eefc2d04551a5f3d5e152c00cad0c3f287ec2b7cc1ef9ba2b7ee8e461ae3c8f`, as the brief gives. Fields: date 2026-11-03, base `029dfb7f1`, tip `9ab2ec2fb` (full form above), final maker `a2b35024…`, manifest `a19197f6…`, package `e7e2610d3830ec9b`, nine texts with the same nine names as package 024f14c16ab48aeb | `shasum -a 256` on the stamp; the stamp read as JSON |
| the nine texts and the package | each text's sha256 equals its stamp entry; the engine's own `package_digest` (`__main__.py:36-37`) over the nine texts the stamp lists gives the stamp's package | read-only import, then `texts match stamp: True 9` and `package: e7e2610d3830ec9b stamp: e7e2610d3830ec9b` |
| the manifest copy | 395 lines, 19,410 bytes, file sha256 `4bf9c8a9b186b0157c995bb3570594e55e6689fb260641e6e3f2ddcc8d89248d`; byte-equal to the tip's blob; `manifest.load` then `manifest.digest` gives the stamp's field | `wc -lc`, `shasum -a 256`, `cmp` against `git show 9ab2ec2fb:tools/landing/manifests/landing-followup-1.toml` (`cmp=0`); then `manifest digest: a19197f68f4d9248568e859be32f2aff17e4d085937827d9565af2411e5edd0e stamp: a19197f68f4d9248568e859be32f2aff17e4d085937827d9565af2411e5edd0e True` |
| the signing door's field dropped from the digest | main's `manifest.digest` (def at `manifest.py:161`, its docstring at :162-166 says so, the drop itself at :170). Adding a `[records].signing_door` row naming my save to the loaded manifest leaves the digest unchanged. Round 4's run copy (the dry copy plus one `signing_door` line naming 7038's save, `diff` shows that one line) digests to round 4's stamp field `111025b0…` | `digest with signing_door added equal: True`; `r4 run copy digest == r4 stamp manifest: True` |
| the round-4 copies | the dry copy is the `0710f36ce` blob (sha256 `9de45bab…`, `cmp=0`); the run copy is sha256 `0eaab089…` | `shasum -a 256`; `cmp` |
| the second copy of the land message | `out/dry/land-msg.txt` and `out/land-msg.txt` are both sha256 `57d67fcc29a3867d1a835a442c8eb086dba8df852fa6b2bf7ac8748e5184be8c` | `shasum -a 256` on both |
| the wrapped banner | 94 split lines: 92 prefixed `> ` (longest 78), one blank, the empty string after the final newline. Its words equal the banner's but two: "23" becomes "twenty-three" at a line start (:58) and "10" becomes "ten" at a line start (:84) | a word diff after stripping the prefixes gives two `replace` runs, at those two words |
| root's consoles (private paths masked when read) | check: every pre-merge refusal passed, register entry 40 next. dry: 92 banner lines + 1 blank at fix_plan.md line 19, the entry after the log's line 1705; code PR diff 252,487 bytes, under the 400,000-byte threshold; "The records lane: 10 reports in 2 part(s)" | read, not re-run. The 252,487 I did not recompute (could-not-verify); main's log has 1,705 lines (`git show 029dfb7f1:session/HANDOFF_LOG.md \| wc -l`) |

## 1. What changed since package 024f14c16ab48aeb, and nothing else (mandate 2)

**Only the manifest moved.** `git diff --stat 0710f36ce 9ab2ec2fb` gives `tools/landing/manifests/landing-followup-1.toml | 5 +++--` and `1 file changed, 3 insertions(+), 2 deletions(-)`. `git diff --name-only 7390939a7 9ab2ec2fb` gives that one path (rule R1). I read every hunk of `git diff 0710f36ce 9ab2ec2fb`. There are two:
- the hunk at old line 22 (8 lines), new line 22 (8 lines): the lane comment, old lines 25-26 becoming new lines 25-26;
- the hunk at old line 112 (6 lines), new line 112 (7 lines): one new `[records].lane` row, new line 115, naming `DOOR-LANDING-FOLLOWUP-1-banner-r4-7038.md` at sha256 `742867c2b51228943de9353786d0ee148c6990aff979b23c6ac16940510370fd` with `last = "SAFE"`.

No other byte changed. Against round 4's stamp (sha256 `abb89c75…`, the figure 7038's report gives), this stamp moves the date (2026-11-01 to 2026-11-03), the tip (`0710f36ce` to `9ab2ec2fb`), the manifest digest (`111025b0…` to `a19197f6…`) and the package, keeps base and final maker, and keeps the nine text names.

**7038's save, carried.**
- **The save.** `DOOR-LANDING-FOLLOWUP-1-banner-r4-7038.md` in the hand's REC folder is 70,669 bytes, sha256 `742867c2b51228943de9353786d0ee148c6990aff979b23c6ac16940510370fd`. It is the one-line save header naming door 7038 (113 bytes), one empty line, then 7038's FINAL.md byte for byte (`header bytes 113 header names door 7038: True blank: True body==FINAL: True`). The body is 70,554 bytes, sha256 `d3a0f9588d1f42c9cde791d016dc4c96fdfd5f3b62b4ba4c260207e8fb892b2f`; 7038's COMPLETION.json records both that digest and the save form's (`COMPLETION names FINAL sha: True save sha: True`). Its last line is `SAFE`.
- **The lane pin.** Manifest :115 pins it at that sha256 with `last = "SAFE"`. `carry.report` reads it as kind door, agent 7038, round 4 (from the name's `-r4-`), last SAFE, no B heading, 0 substitutions.
- **The glob.** Main's `checks.inputs` globs `*-LANDING-FOLLOWUP-1-*` over REC (the glob at `checks.py:119`, the untold refusal at :126). I re-ran its logic read-only. Now: the glob matches 13 saves and none is untold (`glob now: (13, [])`). With my report saved as `DOOR-LANDING-FOLLOWUP-1-banner-r5-7055.md` and named as the signing door: 14 matches, none untold (`(14, [])`). Saved but not named, it would be untold (`(14, ['…banner-r5-7055.md'])`), which is why root names it before `run`. The name passes the signing-door name rule (checks.py:107, `name rule: True`) and the path rule (:102-103, `path rule: True`), is no fixed row (:109-110, `in rows: False`), and no typed field names it (:115-116, `hand words name it: False`).
- **The counts.** They include 7038's report (section 6).

**The re-worded comment (manifest :21-26), clause by clause.**
- "judged an earlier package of this unit": true of all three. 7030 read package 39681fdf9188e867 (the first), 7033 read a576a04c330d2174 (the third) and 7038 read 024f14c16ab48aeb (the fourth); this package is the fifth. Each report quotes its package on its third line.
- "door 7030 refused package 39681fdf9188e867": true. 7030's save ends `REFUSED`.
- "door 7033 signed package a576a04c330d2174 and door 7038 signed package 024f14c16ab48aeb, each of which a turn of the date then stood down":
  - 7033: its FINAL.md ends SAFE, its `## BLOCKING` reads **None.**, and its A12 measured the host's date turning during its run. Root's 2026-11-01 00:18 IST entry records that `run` refuses that package for the date.
  - 7038: its FINAL.md ends SAFE with **None.** under `## BLOCKING`, and its A14 told root that `run` refuses once the local date turns. Root did run `run` on that package the same day (round 4's run console reads READY, on 2026-11-01), and gated it four times; each gate ended RED with a statespec TIMEOUT (the 02:14, 03:50, 04:30 and 05:10 IST entries of 2026-11-01, and the four gate consoles, each refusing on a capture that is not one healthy run). The campaign then paused (the 06:10 IST entry; DRAIN from 00:20:37Z) and resumed on the founder's word (the 2026-11-02 23:17 IST entry), which records that LF1 needs a fresh signing door because its package was dated 2026-11-01. Root's notes on A44 had said that package stayed valid only if LF1 reached its PR that day. Main's `__main__.py:113-114` refuses `run` when the stamp's date is not today's, and main's `gate.py` refuses the same way against the run stamp.
  - So for both packages the date's turn is what made them unusable, and "stood down" is true as worded. For 7038's package, the four RED gates came first and did not end it: it stayed usable after them until the date passed. The comment leaves the gates unsaid; no text says or implies that package was never run or gated, so no text becomes false (A17). "which" takes the packages as its antecedent; each door's verdict stands as written.
- "is a report on the unit like any other": "like any other" qualifies "a report on the unit"; it makes no claim that the lane holds every report.
- "is named in the lane": true of all three (:113, :114, :115).
- "as K1's manifest names its refused banner door 6595": main's `k1-native-refusal.toml:82` is the lane row of `DOOR-K1-NATIVE-REFUSAL-banner-6595.md` with `last = "REFUSED"` (`git show 029dfb7f1:… \| sed -n '80,84p'`). The comparison is in the act of naming an earlier package's banner door in the lane, which K1's row does and which this comment claims; it claims no SAFE precedent, and K1 holds none (A13).
- "named where the engine names them, never here" (:23): still true of its paragraph's subject, the lane. The final maker is named in `final_maker` (:104), and this landing's signing door will be named in `signing_door`, never in the lane; `checks.inputs` refuses either as a lane row (:109-110, and the final maker's own check). 7033 and 7038 are not this landing's signing door: the comment's next sentence names the doors that signed or refused an earlier package as lane rows. Read as "never in this file", the clause would be false of :104, as 7033's A2 and 7038's A2 said (A2).
- :14, "`signing_door` is absent at dry and named before `run`": true. The manifest has no such field, and root's entries say root adds it after a SAFE verdict and before `run`.
- :28, "The prep that wrote this file added this one file to the unit's branch and changed nothing else in the tree": true over five prep commits. Each changes only this file (`git show --stat` of each: 390 insertions; then 3/3, 5/3, 4/2 and 3/2), together they add it, and `git diff --name-only 7390939a7 9ab2ec2fb` gives the one path. It does not say who wrote the file as it now stands; :16 says the final maker is the report of the maker "whose commit adds this manifest", which is 7021 and `6761b489e`. No text says 7021 wrote the manifest as it now stands.

**The text diff, word by word** (difflib over whitespace-split words, each top-level text of `out-r4-024f14c1` against `out`). Every changed word is one the lead listed:
- land-msg.txt, 17 runs (105 to 106 newline-ended lines): the tip's full sha (:18) and the merge command's short sha (:20); 32 to 33 commits and 32 to 33 trailers; +1,418 to +1,419 and the manifest's +394 to +395; the doors count 7/9/5 to 8/10/6 (REFUSED stays 2); 7038's doors line inserted (:49), ending "SAFE — in the records lane, part 2"; three evidence-directory names, `…-2026-11-01/` to `…-2026-11-03/` (the signing line, now :50, and the records paragraph, now :52); 9 to 10 reports, 6 to 7 door and 11 to 12 others; "1 file (1" to "2 files (2".
- banner.txt, 12 runs: the date; the tip twice; 33; +1,419; 8/10/6; two evidence-directory names; 10 and 12. No banner block for 7038: it ends SAFE with no B heading.
- banner-wrapped.txt, 13 runs: the banner's twelve, plus the re-wrap at :84 where "10" opens a line and is written "ten".
- log-entry.txt, 9 runs, at lines 2, 4 and 6: the date; the tip with 33; +1,419; two evidence-directory names; 10, 7 and 12; "2 files (2".
- README-doors.md and README-makers.md, 5 runs each: the evidence-directory name, the generation date, 11 to 12, 9 to 10, and the manifest digest `111025b0…` to `a19197f6…`.
- README-records-1-doors.md and README-records-1-makers.md, 2 runs each: the evidence-directory name and the generation date; "part 1 of 2" is unchanged.
- README-records-2-doors.md, 4 runs: the evidence-directory name, the generation date, "1 report" to "2 reports", and a new row for 7038 (door 7038, round 4, SAFE, 70,669 bytes, `742867c2b5122894`).

Nothing changed that the date, 7038's row, the comment and their mechanical consequences do not explain.

## 2. Every sentence against its source (mandate 3)

The texts were generated by main's engine at `029dfb7f1`. I judged the generated sentences against main's code and the record, and the hand's `[substance]` sentences against `git diff 964299d78 9ab2ec2fb`.

### What changes, the merge and the numbers (land-msg.txt:18-27, the banner, the log entry)

| claim | measured | command, then result |
|---|---|---|
| 33 commits over `964299d78`, none a merge | 33 and 0: the 28 to the READY head, plus the five prep commits | `git rev-list --count 964299d78..9ab2ec2fb` gives `33`; with `--merges`, `0`; `..7390939a7` gives `28` |
| 33 carry a Co-Authored-By trailer naming Claude Opus 5.5 | every one of the 33 names Claude Opus 5.5 and no other name appears; none has a Landing-Basis trailer; the engine's own `facts.facts` agrees | `commits 33 with co-author 33 names {'Claude Opus 5.5': 33} Landing-Basis 0`; `engine facts coauthors: {'Claude Opus 5.5': 33}` |
| 11 files (1 added, 10 modified), +1,419 −178, each file's figures | equal, file for file: the test module +780 −46; the manifest added, +395; texts.py +144 −76; carry.py +31 −19; the map +22 −22; the register +22; `__init__.py` +9 −6; gate.py +9 −6; `__main__.py` +4; checks.py +2 −2; manifest.py +1 −1 | `git diff --shortstat --no-renames 964299d78 9ab2ec2fb` gives `11 files changed, 1419 insertions(+), 178 deletions(-)`; `--numstat`; `--name-status` (one `A`, ten `M`) |
| 10 files land at the tip's blob, 1 resolved | main's side since the base is one first-parent commit, K1's `029dfb7f1`, over 16 files; the one file on both sides is `exchange/CHECKER_CHANGES.md` | `git log --oneline --first-parent 964299d78..029dfb7f1`; `comm -12` of the two name lists gives that one path |
| the register: 22 lines appended, none dropped, every earlier line kept | the base register is a byte prefix of the tip's and of main's; 22 lines, 9,118 bytes appended, one `## ` heading among them. The span opens with an empty line (tip line 2239); the heading is its second line | `base prefix of tip: True appended bytes: 9118 appended lines: 22 \| base prefix of main: True \| headings in appended: 1`; `first appended line empty: True second is heading: True` |
| entry 40, after 32 (HARDENER-1 #327) … 39 (K1-NATIVE-REFUSAL #347) | the engine's own `facts.register_number` | `register_number: 40 [(32, 'HARDENER-1 #327'), (33, 'AC-10 #332'), (34, 'STAGING-1 #334'), (35, 'MB-1 #336'), (36, '#339'), (37, 'LANDING-ENGINE #345'), (38, 'LIVING-LOOP-CLOCK #346'), (39, 'K1-NATIVE-REFUSAL #347')]` |
| no migration; 0133 stays main's last | the unit touches no migration | `migrations touched: []`; the engine's `main_last_mig`: `('0133_native_refusal_reaches_triage.sql', 'K1-NATIVE-REFUSAL #347')` |
| ENABLE ALWAYS anchor 112, RLS anchor 64 | over the merged corpus (main's 133 migrations, the unit adding none), each stripped by the tree's `packages/spine/tests/sqltext.strip_comments`, counted with the test's own patterns (`test_migrations.py:1968-1976`, where the test asserts 112 and 64) | `migrations 133 last 0133_native_refusal_reaches_triage.sql ALWAYS 112 RLS 64`; the engine's `main_always` reads `112` |
| 14 bound files, none touched; no sealed path; no ledger row | 14 bound, 0 touched; 12 sealed paths in `tools/session.py`'s `SEALED`, 0 touched; no capability-ledger or stranger-source file among the eleven | `sealed 12 touched [] \| bound 14 touched []`; `ledger/contract touched: []` |
| 23 `def test_` added (23 of the module's 117) | the engine's `facts.py_tests` parse: base 94, tip 117, 23 added, 0 removed. A line regex counts 118 at the tip, because the parse leaves out a `def test_` inside a fixture string | `tests base 94 tip 117 added 23 removed []`; `line regex at tip: 118`; `witnesses: [('packages/spine/tests/test_landing_engine.py', 23, 117)]` |
| the map merges clean and regenerates | at the tip and on the merged tree the map is byte-equal to its regeneration | `python3 -I -B tools/archmap.py --check` in a `git archive` export of the tip (walls excluded by pathspec) gives `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `tip exit=0`; on the merged tree, the same line and `merged exit=0` |

The merged tree I built in `<S>` is main's export (walls excluded), with the ten branch-side files copied from the tip's export and the register's 22 appended lines added after main's whole register (`main prefix of merged: True appended 9118`), with a git index so that the engine's `carry.identifiers` can read it. That is what the resolved-file line says the landing does.

The merge note (`[substance].merge_note`, land-msg.txt:25) is true as worded: the other side since the base is K1 alone; the one file on both sides is the register; the map changes on main's side only and regenerates byte-equal.

### The law (land-msg.txt:29-40, the Landing-Basis line, the log entry's Basis)

I read each cited line on main with `git show 029dfb7f1:exchange/<file> | sed -n '<line>p'`. Each opens the ruling or rule it is cited for: ruling 64 (exchange/RULINGS_2026-09-24.md:78); rulings 278, 279, 286, 287 and 290 (exchange/RULINGS_2026-10-14.md, lines 7, 9, 31, 33 and 43); ruling 241 (exchange/RULINGS_2026-10-11.md:29); ruling 13 (exchange/RULINGS_2026-09-12.md:262, a heading whose body I also read, for mandate 6); ruling 123 (exchange/RULINGS_2026-09-30.md:15); rules 36 and 38 (exchange/STANDING_AUTHORITY.md, lines 143 and 158). I quote none of them. The code is unchanged since door 7038's package, and no rulings file changed between `964299d78` and `029dfb7f1`.

The glosses are the hand's words, and each is true of what it glosses: 64's names the question the bypass doors 7004 and 7014 answered in writing, as their headings say; 278's, 279's, 286's, 287's and 290's each name what the cited line rules and what the unit does with it; 241's names the re-wording and the comments' citation form ("root's rule" in `tools/landing/*.py`: 4 at the base, 0 at the tip, by a per-file count over the eleven engine modules); 13's "three conditions" are the ruling's three, which section 5 reads against A44.1. Rule 36's engine gloss is narrower than the rule (A7). `[basis].statement` is the hand's summary of ruling 64's selected option (A10).

### The doors (land-msg.txt:42-50, the banner, the log entry)

- **"8 door reports carried, of the 10 door reports on this unit, 2 ending REFUSED and 6 ending SAFE."**
  - The 10: 7002, 7003, 7004, 7012, 7013, 7014, 7030, 7033, 7038 and the signing report (this one, a placeholder at dry). The 8 carried: 7003, 7004, 7013, 7014, 7030, 7033 and 7038 (records lane) and the signing report (code lane).
  - REFUSED: 7003 and 7030. SAFE among the carried: 7004, 7013, 7014, 7033, 7038 and the signing report. The held 7002 and 7012 also end SAFE, so of the 10, eight end SAFE; the split "2 … and 6" is of the 8 carried, as its sum says and the banner's form makes plain ("8 carried door reports, of the 10 …, read it: 2 ending REFUSED and 6 ending SAFE"). Main's form, kept advisory four times (A6).
  - Main's `carry.code_lane` (carry.py:334-336) and `checks.inputs` refuse a signing report that does not end SAFE, so the sixth SAFE can only land true.
- **The opening lines and B headings.** Each opening line quoted for 7003, 7004, 7013, 7014, 7030, 7033 and 7038 equals that report's first line under its save header, its leading `#` dropped, as `carry.report` reads it, and each B heading is quoted exactly in the message and the banner (`opening quoted exactly: True`, `B in msg: True`, `B in banner: True` for all seven; B headings 1, 0, 0, 0, 2, 0, 0).

### The records: every named report's bytes and digest (land-msg.txt:52, the log entry, the five READMEs)

I measured the hand's REC saves with the engine's `carry.report` and `carry.carried_bytes` at main. Every save is a one-line save header naming its role and number, one empty line, then its unit's FINAL.md bytes (`hdr ok: True blank: True` for all thirteen; each body equal to its unit's `FINAL.md` and to no other file in that folder).

| save | bytes | sha256 | subs | carried bytes, sha256 (16) | last | placed |
|---|---|---|---|---|---|---|
| `M-LANDING-FOLLOWUP-1-prep-7021-report.md` | 35,345 | `a2b3502486fb0dcbd6d3a275bedd584921c1f8a435ef399ddecc69449a75f5d4` | 0 | 35,345 `a2b3502486fb0dcb` | not a verdict word | code lane, final maker |
| `M-LANDING-FOLLOWUP-1-6593-report.md` | 31,165 | `655e7cbf3e0cfccaf10bdfee1134581d6cf2071c13794183c75a8f5cbf639ece` | 0 | 31,165 `655e7cbf3e0cfcca` | not a verdict word | records part 1 |
| `M-LANDING-FOLLOWUP-1-r2-6596-report.md` | 38,162 | `89c0263b82f6aa420a9a78e228240bc1f8c47087068995b663b207231f737105` | 0 | 38,162 `89c0263b82f6aa42` | not a verdict word | records part 1 |
| `DOOR-LANDING-FOLLOWUP-1-ordinary-r2-7003.md` | 58,767 | `472320d37a7aa4d930d66ed8f5efc1cb63c17781cba050f14a7a07f1d182d96a` | 0 | 58,767 `472320d37a7aa4d9` | REFUSED | records part 1 |
| `DOOR-LANDING-FOLLOWUP-1-bypass-r2-7004.md` | 39,374 | `2539e35ccd3d9ead635017f2fcbc0faf9f79ef94f280612e156e6dc623529701` | 0 | 39,374 `2539e35ccd3d9ead` | SAFE | records part 1 |
| `M-LANDING-FOLLOWUP-1-r3-7008-report.md` | 31,851 | `27dbee95d3b4a739f35f2026fc076093d161bc8fc5651d4912faf8b6f9f4adba` | 0 | 31,851 `27dbee95d3b4a739` | not a verdict word | records part 1 |
| `DOOR-LANDING-FOLLOWUP-1-ordinary-r3-7013.md` | 61,001 | `79102ac9d0acdf58ad2dfab87aa1f59e05b26fd4782cd39ba68bdf8bd89d14a5` | 0 | 61,001 `79102ac9d0acdf58` | SAFE | records part 1 |
| `DOOR-LANDING-FOLLOWUP-1-bypass-r3-7014.md` | 49,404 | `210558bf77a308c2458f9fddb57fc49574dbb239e40786af7e12cde234f2e6d7` | 0 | 49,404 `210558bf77a308c2` | SAFE | records part 1 |
| `DOOR-LANDING-FOLLOWUP-1-banner-7030.md` | 49,783 | `bbcbd304e1bd3c50d3804b739d1375fdf72f9264d88ca66a4a22e3ab0ac281bb` | 0 | 49,783 `bbcbd304e1bd3c50` | REFUSED | records part 1 |
| `DOOR-LANDING-FOLLOWUP-1-banner-r3-7033.md` | 58,503 | `fefcb7c257eb41cceb5946973f023737ff56614dae0cc2e2d57041079c027e56` | 0 | 58,503 `fefcb7c257eb41cc` | SAFE | records part 2 |
| `DOOR-LANDING-FOLLOWUP-1-banner-r4-7038.md` | 70,669 | `742867c2b51228943de9353786d0ee148c6990aff979b23c6ac16940510370fd` | 0 | 70,669 `742867c2b5122894` | SAFE | records part 2 |
| `DOOR-LANDING-FOLLOWUP-1-precheck-r2-7002.md` | 63,265 | `41942c8d0f1f75fa875e9f5bee8434cfd1682629744838b36b36f213c89b5cba` | 0 | — | SAFE | held |
| `DOOR-LANDING-FOLLOWUP-1-precheck-r3-7012.md` | 60,869 | `d1e7fb3dae039ccc4e159a31cdbf96eb2d68202a3b76f55670728e803bae2a7e` | 0 | — | SAFE | held |

- The ten `[records].lane` pins equal the table's sha256 values (`lane pins equal: True`), and `checks.inputs`' pin and last-line reads would pass on each. The stamp's `final_maker` is the 7021 save's digest.
- The carried bytes equal every README row in bytes, sha256 (16), round and verdict cell: README-records-1-doors.md (five rows), README-records-1-makers.md (three), README-records-2-doors.md (two) and README-makers.md (one). No substitution was made, so no "original sha256" cell is filled, and the redaction sentence's conditions hold vacuously.
- **Held reports, each with its reason.** No word of either is quoted. 7002 and 7012 are each held because they write working folders as leading-tilde paths, every one under the same first folder: 8 lines (10 paths) and 3 lines (4 paths). `carry.redact` replaces only the home path and its dash-encoded spelling (carry.py:34-42), never that form. Their only matches on a bare home-root prefix, 2 lines each, have no name character after the prefix: scan labels, not paths. Neither holds the account name. Each screens NEW 0 (section 3) and passes the engine's guard (section 8). Both reasons are true as worded.

### What it is, what it does not do, what does not change (the `[substance]` fields; land-msg.txt:3-16 and :98; the banner; the log entry)

These describe the tip's code. `9ab2ec2fb` changes only the manifest over `0710f36ce`, so the code diff is the one doors 7033 and 7038 read; I re-measured what each field claims:
- **The re-worded fixed words, and the records statement kept.** `RECORDS_STATEMENT` at the tip equals the base's (`RECORDS_STATEMENT tip==base: True`); the corpus witness `test_every_generated_text_copies_no_ruling_in_its_own_words` exists at the tip.
- **The counts sentence.** `LATER` at the tip names the CI door's review of this pull request (added by `1a1f7318c`, its diff's line `LATER = "a report written after this commit, such as the CI door's review of this pull request, is not counted"`).
- **The carried-refusal sentence.** Commit `4438415d7` and its witness; door 7013 found 7003's B1 cured (04:49Z entry).
- **The id sentence.** `1a1f7318c` adds "before the decision's route reads its report" to the docstring and the comment (its diff, two lines), and "from 1 to 99 with no leading zero" to the refusal; `e6623b7c9` puts the same words in the register entry (one line).
- **The guard sentence.** `da81f42bf` changes `__main__.py` and the test module: `carry.guard` over the code message and each records message.
- **The size-line sentence.** `1a1f7318c`: under the cap, the size line says "and within that cap"; its test asserts both sides.
- **The labels and the catalogue sentence:** section 5.
- **`what_it_does_not_do`.** The unit's only manifest is new, so it changes no landed manifest. It touches no evidence file; the register is only appended to, as the same message says. It changes no checker outside the engine and its test module. The records log entry is still written under the at-sign and account-name checks only (main's `write.append_entry` and `entry_fits`, write.py, unchanged by the unit). No text quotes a held report's words. This package was dried on the earlier engine, as the bullet says (A11).
- **`what_does_not_change`.** Over the 94 tests common to base and tip, no test's count of assert, fail, refuses or passes calls fell, none was removed and no skip was added (`common 94 decreased {} skips base 0 tip 0 removed []`). The engine's comments that cited "root's rule" now cite ruling 241 by file and line (4 at the base, 0 at the tip).
- **`checker_moves` and `revert`.** Only the engine's test module moves among the checkers. The register gains one entry, its heading in the provisional form "39 (provisional, engine-followup) · 2026-10-29". The revert names the engine's files, the map and the test module together and keeps the entry, which covers the eleven files.

At this depth every `[substance]` sentence is true of the tip's code. Its behaviour under test rests on the doors and the gate (A8).

## 3. The ruling-241 screen (mandate 4)

Every run exited 0 (`exit=0` in all 48 text-mode outputs: 24 files, two variants). Both variants of the instrument gave the same result line on every file (`variants differ on: []`).
- **The shipped instrument's corpus lines.** `corpus: rulings blobs 18 founder files 14 normalized chars 1389738 distinct windows 1314544` and `main landed text (brief): 1911 text blobs of 1931 non-walled names; corpus blobs left out 18; binary or non-UTF-8 left out 2`. Door 7038's corpus line read 13 founder files (1,387,099 characters, 1,311,944 windows); the fourteenth is A44's file, which the instrument now reads.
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
| README-records-2-doors.md | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` | 0 |
| the manifest copy | `FAILING HITS: 14 \| by class: {'PRIOR': 14} \| T1 0 T2 14 \| messages 0` | 0 |
| the register's 22 appended lines | `FAILING HITS: 1 \| by class: {'PRIOR': 1} \| T1 0 T2 1 \| messages 0` | 0 |
| 6593's carried bytes | `FAILING HITS: 2 \| by class: {'PRIOR': 2} \| T1 0 T2 2 \| messages 0` | 0 |
| 6596's carried bytes | `FAILING HITS: 9 \| by class: {'PRIOR': 9} \| T1 0 T2 9 \| messages 0` | 0 |
| 7003's carried bytes | `FAILING HITS: 9 \| by class: {'PRIOR': 9} \| T1 0 T2 9 \| messages 0` | 0 |
| 7004's carried bytes | `FAILING HITS: 10 \| by class: {'PRIOR': 10} \| T1 0 T2 10 \| messages 0` | 0 |
| 7008's carried bytes | `FAILING HITS: 6 \| by class: {'PRIOR': 6} \| T1 0 T2 6 \| messages 0` | 0 |
| 7013's carried bytes | `FAILING HITS: 10 \| by class: {'PRIOR': 10} \| T1 0 T2 10 \| messages 0` | 0 |
| 7014's carried bytes | `FAILING HITS: 12 \| by class: {'PRIOR': 12} \| T1 0 T2 12 \| messages 0` | 0 |
| 7030's carried bytes | `FAILING HITS: 14 \| by class: {'PRIOR': 14} \| T1 0 T2 14 \| messages 0` | 0 |
| 7033's carried bytes | `FAILING HITS: 11 \| by class: {'PRIOR': 11} \| T1 0 T2 11 \| messages 0` | 0 |
| 7038's carried bytes (new to the lane) | `FAILING HITS: 16 \| by class: {'PRIOR': 16} \| T1 0 T2 16 \| messages 0` | 0 |
| 7021's carried bytes (final maker) | `FAILING HITS: 12 \| by class: {'PRIOR': 12} \| T1 0 T2 12 \| messages 0` | 0 |
| held 7002 (class only) | `FAILING HITS: 11 \| by class: {'PRIOR': 11} \| T1 0 T2 11 \| messages 0` | 0 |
| held 7012 (class only) | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` | 0 |

- **Counts per class over the 22 files that enter main.** PRIOR only, 198 rows: the nine texts 72, the manifest and the register lines 15, the eleven carried reports 111. There is no NEW, SEALED, BASE, ATTRIBUTION or BRANCH-MESSAGE row. A count of rows classed NEW over all 48 JSON outputs gives `0`. 7038's save measures PRIOR 16. The nine texts, the manifest, the register lines and the ten earlier carried reports measure exactly as door 7038 recorded them for its package (texts 72, manifest and register 15, 7033's 11 and the rest as its table), the new corpus file adding no row.
- **R241-CITE and R241-MARKER.** The instrument passes a whole `ruling N (path:line)` citation, and a span that is exactly a rulings file's heading marker, as citations, and does not list passed rows by class. No row is NEW, so no citation question arises.
- **SCREEN LEFT.** I copied the lead instrument into my unit folder as `r241_lead.py`, with only its M changed to `029dfb7f175f6b45dd6539b794fff385b06fb052` (sha256 `b2e45067465c157f10bcdc259274acd296d01c3e182da5e07f6bc78a035a5b81`, the same bytes doors 7030, 7033 and 7038 used; the shipped copy is `48d8afe6…`, and `diff` shows the one line, line 9). I ran it over `<H>` and the tip `9ab2ec2fb`, with my scratch folder as the working directory (`<H>` holds both commits: `git cat-file -t` gives `commit` for each). It read `T1 lines 472 T2 added non-empty lines 1435`, `rulings files 18 founder files 14`, `T1 window>=24 runs 33` and `T2 window>=24 runs 71`. Result: `FAILING HITS: 33`, `exit=0`.
  - **T1 (messages): none.** All 33 messages' window runs pass as session URLs, root's four prep messages (`5054bec4d`, `834255204`, `0710f36ce`, `9ab2ec2fb`) among them, and their 4 quoted spans of 12 or more characters fail none.
  - **T2: 33 rows** (23 runs, 10 quoted): the manifest 16, texts.py 7, the test module 7, carry.py 1, CATALOGUE_MAP.md 1, the register 1, the distribution door 7038 measured.
  - **Classing.** The lead tool does not class a row PRIOR or NEW. I classed the same population with the M-set copy of the 6509 instrument in range mode (`--frm 029dfb7f175f6b45dd6539b794fff385b06fb052`, head `9ab2ec2fb`): `FAILING HITS: 32 | by class: {'PRIOR': 32} | T1 0 T2 32 | messages 33`, `exit=0`. Every location and length matches the lead's but one: manifest :98 (14 characters), the forced cite opening of ruling 241's row, which the 6509 instrument passes as a citation under root's R241-MARKER class (22:53 IST entry) and the older lead tool has no class for, as 7038 found at the same line.
  - **NEW 0, and no T1 row.**

## 4. The typed manifest fields (mandate 5)

- **`[unit].title`** is true of the tip's code (section 2). **`[unit].rulings`** (`64 278 279 286 287 290 241`): each is in the law list at a line that opens it.
- **`[basis].statement`** is the hand's summary (A10). **`[basis].session`** (`https://claude.ai/code/session_01RY4PqMGdXLPUnMFHHEmPek`) and **`[basis].co_author`** (`Claude Opus 5.5`), judged against the record as it stands now:
  - register.py's trailer (lines 20-21) names `Co-Authored-By: Claude Opus 5.5` and that session. Against its backup of 17:45:20Z, `diff` shows one changed line, line 21, the session;
  - root's four prep commits `5054bec4d`, `834255204`, `0710f36ce` and `9ab2ec2fb` each end with those two lines (`git log -1 --format=%B`);
  - the land message's last two lines (:105-106) are exactly those two lines. Door 7033 found 7030's B2 cured on this record, door 7038 found it unmoved, and it has not moved since. Corroboration only, not an admitted record: the attribution the harness gave this door names the same two lines.
- **`[[basis.cites]]` what:** true as worded (section 2).
- **The 42 `[[decisions]]` rows over 59 advisory ids.** I scanned each door's FINAL.md for its `- **A<n>. ` lines (the held two read, not quoted):

  | door | rows | ids decided | ids in its report | equal, no duplicate |
  |---|---|---|---|---|
  | 7002 | 8 | 14 | 14 | yes |
  | 7003 | 12 | 12 | 12 | yes |
  | 7004 | 7 | 7 | 7 | yes |
  | 7012 | 2 | 11 | 11 | yes |
  | 7013 | 7 | 9 | 9 | yes |
  | 7014 | 6 | 6 | 6 | yes |

  `rows 42 ids 59`. 32 rows quote their door's heading and 10 are id-only (the held prechecks' 8 + 2), as the message says. 7030's eleven advisories, 7033's twelve and 7038's fifteen have no row; the message says only that the rest of a door's advisories stand in its carried report, which is true of all three.
- **"Answered by commit X" rows.** Every named commit resolves to one object in `964299d78..7390939a7` (`1a1f7318c`, `dc4bee571`, `4438415d7`, `2d981a843`, `da81f42bf`, `50599b10a`, `e6623b7c9`, each `in range True`). Every named test exists at the tip as a `def` (each `True`). For each named test, the named commit's diff adds lines inside that test's span at that commit (from 2 to 24 lines each), and the row's words are in the commit's diff:
  - 7003's A1, A4, A5 and A6 (`1a1f7318c`): `LATER` gains "of this pull request"; the doors label gains "(cut at 240 characters)" and the home-path form; the size line's under-cap branch says "within that cap"; the id refusal says "from 1 to 99 with no leading zero".
  - 7003's A3, A8 and A12, and 7004's A4 and A6 (`dc4bee571`, the test module only).
  - 7003's A7 (`1a1f7318c` and `4438415d7`): both change the catalogue map.
  - 7004's A1 (`2d981a843`): `RECORDS_STATEMENT` returns to the base's words (its diff's removed and added lines), and its test gains 14 lines in its span.
  - 7004's A2 (`da81f42bf`), A3 (`50599b10a`, carry.py and the test module).
  - 7004's A5 (`1a1f7318c` for the docstring and the comment, `e6623b7c9`, which changes only `exchange/CHECKER_CHANGES.md`, for the register entry). Each change the row names is in a commit the row names.
- **"Routed by the hand" rows.** 7013's A1, A2 and A9, and its A7 first: root's 04:49Z ruling routes them to the next engine follow-up, A7 first, none blocking. 7014's A5 is not named there; its row states its own basis, "with the ordinary door's A7" (A1).
- **"Left as …" and "noted" rows.** Each says what its door's report says, as door 7038 measured; I re-read 7003's, 7004's, 7013's and 7014's advisory headings, which the message quotes exactly, and the held two's without quoting them. No word of either held report is quoted here.
- **The two `not_carried` reasons:** true as worded (section 2). **The ten `[records].lane` pins:** equal the saves. **`[substance]`:** true of the tip's code (section 2).
- **The comments.**
  - :6-10, the name: the id, door tag and glob hold no capitalised form of the engine's name, and this unit's glob matches exactly the thirteen saves.
  - :12-14, the signing door: the name pattern and "absent at dry" are true; 7030's, 7033's and 7038's saves also fit that pattern, and `checks.inputs` refuses a lane row as the signing door (:109-110).
  - :16-19: "the report of the landing-prep maker whose commit adds this manifest" is 7021 and `6761b489e`. "Every save opens with the line" holds for thirteen of thirteen.
  - :21-26, the lane: section 1. Its opening, that the lane names the reports the screen finds clean in file mode with no private reference and a passing guard, holds for all ten lane reports, 7038's included (sections 3 and 8).
  - :28: section 1.
  - `[deps]`' "no migration, no settings row and moves no sealed path" holds over the eleven files.

## 5. The anticipated refusal classes (mandate 6)

- **A decisions row's attribution (7030's B1).** Section 4: every change an "answered by commit" row names is in a commit it names.
- **The attribution lines (7030's B2).** Section 4: supported by the record as it stands.
- **A signing door joins the population once its report exists (7030's A9, now for a second SAFE door).** 7038's report is saved, pinned in the lane with `last = "SAFE"`, counted (8 of 10, 6 SAFE), and the glob leaves nothing untold now or with my report as the signing door (section 1, section 6).
- **No claim of a green local gate (A44.1).** I swept every text that enters main: the nine texts, the manifest, the register's 22 appended lines and the eleven carried reports, for every sentence on the gate, the oracle, its capture, CI, a timeout, statespec, or a pass or green word beside them (a regex sweep, then each hit read). I read ruling 13 at its cited line on main and its body below. Main's own `gate.py` reads its first condition from two places: the capture must be one healthy run (`gate.py:161-164`), and the suite is read GREEN or NOT GREEN from CI's check runs (:165-177). Under A44.1, root's notes say that a capture whose only red leg is a TIMEOUT of the statespec leg may go to a pull request, where CI's six statespec shards, green on that head, stand in for that leg; root's bridge script then commits the run's message unchanged (`bridge_a44.py:207`, `commit -q -F` of the run's land-msg.txt, after :120-121 refuse a message whose sha256 is not the run stamp's; the brief's :197, which root says moved when door 7049's A8 and A9 were cured) and appends its bridge section to the pull request's body only (:152-164 build it; :213 joins it to the commit body; :215-216 pass it to `gh pr create`). The script itself writes no file (no `write_text`, `write_bytes` or `open(` call in it); what it changes is the clone's branch and commit, the push and the pull request. So no bridge words enter main's tree through any text I judge. Each place where a text that enters main speaks of the gate:
  - land-msg.txt:100, "The full oracle's verdict is the gate capture's, not this message's.": it says where the local oracle's verdict lives and that the message holds none. It states no verdict, green or red, and stays true under A44.1, where the capture holds that run's verdict, a TIMEOUT included.
  - land-msg.txt:104 and log-entry.txt:6, the first of ruling 13's three conditions glossed as "the oracle's verdict in the gate's capture and in CI": the gloss names two places, joined by "and", and says nothing of either being green on every leg. Under A44.1 the verdict this landing rests on is exactly the capture's legs together with CI's run, CI standing in for the one statespec leg. The gloss is true as worded on both routes; it does not say that the capture alone carries a green verdict, nor that every leg of it passed.
  - The five READMEs' closing paragraph, "is never a verdict on the landing commit, which the gate and CI judge": it names the judges and no verdict.
  - land-msg.txt:20, "The gate's commit is one commit on main.": the sentence is about the merge's shape (one commit, no merge state). Under A44.1 that commit is made by the bridge with land.sh's own commit command after land.sh died at its oracle step, so "the gate's" names the commit by the ceremony step whose commit the bridge performs. It names no capture and no verdict (A14).
  - The banner, the manifest and the register's lines hold no sentence on the local gate's result. The register's "The gate" line is about `gate.interpreter`'s code.
  - The eleven carried reports: five lines pair a gate or oracle word with a pass or green word (7003 one, 7013 two, 7014 two); each is about a witness or a code route at the head that door read, written before this landing's gate existed, and none reads as a claim about this landing's gate. The final maker's report speaks of the gate only as the engine's `gate.py`, its brief's gate-wait rule and the commands it did not run.

  **Result: no text that enters main states, or by implication claims, that the local gate's capture is green on every leg.** No cure is owed. The same gate sentences stood, word for word, in package 024f14c16ab48aeb (a `grep -c` of the three land-message sentences gives 3 in each package, and each README's closing sentence is in both), the package root's notes on A44 named as one that could still reach its pull request under the bridge that day; the text diff of section 1 changes none of them. The commit and the log entry carry no word that the bridge was used; that disclosure lives only in the pull request's body (A14).
- **The rounds the texts print.** Measured: the land message gives 7003 and 7004 "round 2", 7013 and 7014 "round 3", 7030 "its first read", 7033 "round 3", 7038 "round 4" and the signing report the round placeholder, which `run` fills from my save name's `-r5-` as 5; the banner gives 7003 "round 2" and 7030 "its first read"; the records READMEs give 2, 2, 3, 3, "first" (part 1 doors), "first", 2, 3 (part 1 makers) and 3, 4 (part 2 doors); README-makers.md gives 7021 "first". Main's engine reads a round from the file name only (`carry.door_of`, carry.py:55-65, whose docstring says a heading's round is as often the maker's round it read). Measured against what each read: 7002, 7003 and 7004 read maker round 2's head `a3a81404f`; 7012, 7013 and 7014 read round 3's `7390939a7`; 7030 read the first package, 7033 the third, 7038 the fourth and I the fifth, each over round 3's code plus the prep commits. So "round 3" is true of 7033 on either reading, "round 4" of 7038 as the fourth package, and my "round 5" will be true as the fifth package; my heading, quoted beside it, says "fifth dry package". No text that enters main states a false round (A5).
  - **7038's heading beside a different signing door.** land-msg.txt:49 quotes 7038's opening, which calls its report the signing door's reading of the "fourth dry package"; :48 quotes 7033's, which says the same of the third; the real signing line follows at :50, and :52 names the signing door as the one whose report is carried in this commit. Each quoted heading is introduced by "which opens", is that report's own words about itself, and names its own package by ordinal; each line ends "in the records lane, part 2", while the signing line ends "carried in this commit". The heading is true of 7038: it was the signing door of the fourth package. No sentence is false, and the texts tell a reader which report the basis rests on (land-msg.txt:52 and :104). README-records-2-doors.md's two rows give "3 | SAFE" and "4 | SAFE" with no heading; its closing rule ties each verdict to what its heading says it read. A reader of those rows alone must open the file to learn which package each covered (A12).
- **The records split.** The engine's `carry.lanes` (greedy, in the manifest's order) puts the first eight lane reports in part 1 and 7033's and 7038's in part 2. Carried bytes: part 1, 359,507; part 2, 129,172; the lane, 488,679. The engine's own `carry.part_bytes` estimates (files, READMEs and its fixed 8,000-byte reserve): part 1, 378,012, and part 2, 141,131, each under the 400,000-byte threshold; part 1 with 7033 added would be 437,459, over it, which is why the lane splits there. The lane's total is over the threshold, and no text says otherwise: each sentence speaks of each part. Every sentence about parts, pull requests, file counts or the threshold, swept over the land message, the log entry, the banner, the two code-lane READMEs and the three records READMEs, is true of that split:
  - "in 2 pull requests after this one, each split under the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000)": each part is under it by the engine's estimate, and `records` refuses a part over it with more than one file (`carry.size_line`);
  - "part 1, 8 files (5 door, 3 maker or investigator: …); part 2, 2 files (2 door, 0 maker or investigator)": true of the parts' reports (A6 on the parenthesis);
  - "the records lane comes in 2 pull requests after this one, each part with its own `README-records-<k>.md` in the directory it writes": `carry.records_part` writes one README per group present (carry.py:340-347), so part 2 writes one, in the doors directory;
  - the banner's "the records lane carries ten reports of the unit's other 12 in 2 pull requests after this one";
  - "records lane part 1 of 2" and "part 2 of 2" in the READMEs' headings.

  README-records-2-doors.md, sentence by sentence: its heading names the doors directory and "part 2 of 2", true; its generation line's date is the stamp's; "2 reports on LANDING-FOLLOWUP-1 (…) that the orchestrating hand saved …, byte for byte but for the redaction a header line discloses", true, with no redaction; the records door "is recorded at the merge … none is named here in advance", main's process sentence, true of this text; "Each file is the hand's saved bytes, read from the file of the same name at `exchange/session-2026-10-11-claude/`", true; its two rows equal the carried files (section 2); and its closing rule says a door's verdict "covers what its heading says it read", which for 7033 is the third dry package and for 7038 the fourth. Part 2 has no makers README, no text claims one, and "0 maker or investigator" is true.
- **An addition falsifies its neighbours.** I swept every sentence in the manifest and the texts about the lane, the carried set, "clean", REFUSED or SAFE reports, the doors, the parts, or what the manifest names or never names, against the thirteen saves and the lane as it stands. Each holds:
  - the lane comment and "never here" (section 1, A2), and the signing-door comment (section 4);
  - "Every save opens with the line" (thirteen of thirteen); "the two it holds" and "each with its own reason" (two rows, two reasons);
  - the doors count and list (8 of 10, 2 REFUSED, 6 SAFE, section 2), and the banner's form of it;
  - the records paragraph (10 of the other 12, 7 door and 3 maker or investigator, in 2 parts);
  - "No carried record contains the home path of the account" (0 substitutions and 0 home-path lines over the eleven carried reports, section 8);
  - the log entry's "every refusal in its door's own words": 7003's B1 and 7030's B1 and B2 are quoted, 7033's and 7038's reports hold none, and both held reports end SAFE;
  - the README counts ("5 reports", "3 reports", "2 reports"; "Of the unit's other 12 reports, 10 follow … and 2 … are not carried").

  7033's and 7038's SAFE are counted among the six SAFE, and each signed a package that `run` will not use. The texts do not say what each carried door read beyond its heading, and each heading names its own package; the README's rule ties each verdict to what its heading says it read. No count or sentence becomes false (A12).
- **The date-bound words.** Every date the generated texts write for this landing is 2026-11-03 (3 each in the banner, the wrapped banner, the land message and the log entry; 2 in each README), and every evidence-directory name is `landing-followup-1-2026-11-03/`. No generated text and no manifest line says 2026-11-01 or 2026-10-31. The other dates are the rulings files' names, the session folder's name and the register heading's provisional "2026-10-29" (a `grep -o` of dates per file). No text claims the run's or the gate's date: the code-lane READMEs say "at landing, 2026-11-03", which `run` makes true by refusing any other local date, and `gate` refuses likewise against the run stamp.
- **Catalogue rows (door 6546's B1 class).** `git diff 964299d78 9ab2ec2fb -- tools/landing/CATALOGUE_MAP.md` adds 22 tip lines: the count line (:11); 17 rows that name a witness now (H2, H9, H10, H11, H18, H21, H24, H27, I10, I12, T14, T15, W2, W3, W5, W6 and W7); and four rows that already named witnesses (carry sentences, retold refusals, the carried-refusal row and the README row). For every changed row each named test exists at the tip as a `def` and its body asserts a refusal (through the module's `self.refuses(…)` helper, an `assertRaises` or a refusal string). H24's and H27's witness is `test_the_migration_anchors_each_refuse_a_tamper_just_before_them`, whose subTest labels H24 and H27 appear in its source. That each witness refuses on the check it names rests on maker 7008's recorded runs and doors 7013 and 7014; I ran no test. The count line, re-counted over the rows at the tip: 116 implemented, 31 generated away, 1 dropped, 148 rows; of the 116, 91 name a witness and 25 open their witness cell with "—" (A1, B5, D7, H1, H7, H12, H13, H16, H20, H22, H23, H26, H32, I1, I2, I3, I4, I8, J1, J2, J5, J6, T5, T9, T12), and B5, H20, I1, I2, I3 and I8 are its six E2E-reached rows.
- **The appended entry's form (door 6595's B1 class).** Every sentence about the entry, over the manifest and the nine texts (the `checker_moves` bullet, the resolved-file line, the numbers paragraph, the merge note, the reversal, and 7002's A7 and 7004's A5 rows), is true of the 22 lines as they merge: main's whole register, then the unit's 22 lines, an empty line and then the span's one `## ` heading, "39 (provisional, engine-followup) · 2026-10-29", which lands as 40; nothing dropped.
- **Unstated qualifiers.** Section 7.
- **Carried refusals.** 7003's B1 is carried in records part 1 under REFUSED, its heading quoted exactly and counted; round 3 cured it (maker 7008, `4438415d7`) and door 7013 found it cured (04:49Z). 7030's B1 and B2 are carried the same way, both headings quoted; root's `5054bec4d` cured them, door 7033 found them cured in its own carried report, and door 7038 re-checked both classes on its package (its section 5); both reports are in records part 2. No text calls any of the three set aside, overruled or withdrawn (`grep -c -i -E 'cured|set aside|overruled|withdrawn'` gives 0 in each text and the manifest). No generated sentence says any was cured, because main's engine has no field for a cure (A3).
- **The log heading's class.** "product landing" is main's engine's fixed word for every code landing (texts.py:548), and on main's log for #345, #346 and #347 (`session/HANDOFF_LOG.md` lines 1689, 1695 and 1701). It is the code lane's label, not a claim about ruling 64's class (A4).
- **7021's INCOMPLETE ground.** No text states or implies a local Linux verdict or a complete prep: over the nine texts and the manifest, `grep -c -i -E 'linux|incomplete|\bcomplete\b|V\.6'` gives 0 each. The final maker's carried report keeps its INCOMPLETE line, as written.

## 6. The population, measured (mandate 7)

- **Method.** A regex for `engine-followup`, `engine follow-up`, `LANDING-FOLLOWUP-1` and the seven heads (`b4dd29bd6`, `a3a81404f`, `7390939a7`, `6761b489e`, `834255204`, `0710f36ce`, `9ab2ec2fb`) over every unit folder's BRIEF.md, FINAL.md and REPORT.md in `<W>` (1,849 four-digit unit folders; 66 match). Then I read each match's first line and the context of its matches, and listed every unit registered since 7037 by its REGISTRATION.json.
- **On this unit: 14 reports.** Makers 6593, 6596 and 7008; prep maker 7021; prechecks 7002 and 7012; doors 7003, 7004, 7013 and 7014; banner doors 7030, 7033 and 7038; and this report. The first thirteen are saved in REC, each byte-equal to its FINAL.md under the save header, and each is carried (ten), held and named (two), or the final maker (one). Root's thirteen saves equal mine, and this report makes fourteen once root saves it and names it as the signing door. None of these folders holds a RETIRED file.
- **CI reviews: none.** `gh pr list --repo librationhq/platform --state all --search "head:claude/engine-followup" --json number,headRefName,state` gives `[]`, `exit=0`.
- **Exclusions, each judged.**
  - The units 7030 judged, and those 7033 judged (its A5: 7031, 7032, 7034, 7035, 7036), still hold as those doors judged them; 7038's (7037, 7626, 7627) still hold: 7037 is rulings-record-a42's precheck, matching through engine-followup-2 and a line on this unit's gate marker; 7626 and 7627 are P-stream makers matching only through a line on this unit's gate marker or its entry 40.
  - Registered since 7037 (18:34:16Z on 2026-10-31), other than 7038, up to mine, by REGISTRATION.json: 7627, 6755, 7039, 7040, 6756, 6757, 7041, 7042, 6758, 7628, 7629, 7043, 7044, 7045, 6759, 7630, 6760, 6761, 7046, 7631, 7047, 6762, 6763, 7048, 7049, 6764, 6765, 6766, 7632, 6767, 7050, 7051, 7633, 6768, 7052, 6769, 7053, 7054. Each is another item:
    - 7041 and 7042 (doors) and 7045, 7046 and 7050 (makers) are engine-followup-2, a different item stacked on this unit's head `7390939a7`; they match through that base and, in 7041's and 7042's briefs, a line naming this unit's prep branch at `0710f36ce`;
    - 7039, 7040, 7044 and 7054 are t3-trail-ledger; 7043 and 7053 reseal-ci-314; 7047 and 7052 rulings-record-a42's prechecks; 7048 and 7051 fd1-recut; each matching, if at all, through engine-followup-2's name or a line on this unit's gate, its ceremony folder, its register entry 40 or its place in root's lane;
    - 6755-6769 are the C stream (bare-help-danger, live-model-suite, appeal-escalation-clock, hr2-tell-first, fd1-d04-alternation, pg-2), matching, if at all, only through the gate marker;
    - 7628-7633 are the P stream (w-j3-unavailable-r4, proof-tenant-checkpoint), matching, if at all, through a line on this unit's gate or its place in root's lane; 7628 and 7631 also hold a RETIRED file;
    - 7049 is root's bridge-script door. Its brief and report review `bridge_a44.py`, reading this unit's round-4 run folder only as the bridge's test input; it judges no text, code or package of this unit. Rightly excluded.
  - The units the two current stream workflows register appear in that list (the 18:02-18:09Z registrations on 2026-11-02).
- **The texts' counts equal mine.** Each is over the reports saved and named as of the landing commit, with this signing report included where the code lane counts it:
  - "8 door reports carried, of the 10 door reports on this unit, 2 ending REFUSED and 6 ending SAFE": section 2; this report is one of the 10, the 8 and the 6;
  - "10 reports, 7 door and 3 maker or investigator, of the unit's other 12": the 14 less this report and the final maker's;
  - "Of the unit's other 12 reports, 10 follow in the records lane and 2 named in the landing message are not carried": the same 12;
  - "in 2 pull requests after this one … part 1, 8 files (5 door, 3 maker or investigator: …); part 2, 2 files (2 door, 0 maker or investigator)": section 5;
  - "5 reports" (part 1 doors: 7003, 7004, 7013, 7014, 7030), "3 reports" (part 1 makers: 6593, 6596, 7008) and "2 reports" (part 2: 7033, 7038);
  - "This commit carries 4 files": this report, the final maker's, and the two code-lane READMEs;
  - "32 rows … 10 rows": section 4.
- **Verdict on the population.** No report on this unit is unsaved, and none is unnamed, provided root saves this report under the name the brief gives and names it as the signing door, which `checks.inputs` enforces at `run`.

## 7. My own sweep of counts and universals (mandate 8)

I measured each over its whole population, this report and later saves included.
- **Held as worded, in the texts.**
  - the commit, file, line, trailer and test counts of section 2;
  - "10 branch-side files", "1 file is resolved by one rule each" and "0 clean merges carrying both sides' patches";
  - "22 lines … no line dropped" and "keeps every earlier line as written: the unit only appends";
  - "every one on main at this landing's base" (the cited files, unchanged since the base);
  - "of the 14 files … it touches none"; "23 `def test_` … (23 of the module's 117)", by the engine's parse;
  - "no sealed path, no migration, no stranger-source binding and no capability-ledger row";
  - "no existing test assertion is removed or skipped";
  - "the unit's one entry", "One file changes on both sides" and "only the engine's own test module moves";
  - "it quotes no word of a held report"; "the code message and each records message"; "on every route";
  - the door, record, part, file and row counts of sections 5 and 6;
  - "Each carried file is the hand's saved bytes", "No carried record contains the home path of the account" and "each named in the landing message with the hand's reason";
  - "every ruling it cites with its line and every refusal in its door's own words".
- **Held as worded, in the manifest's typed fields and comments.**
  - "Every save opens with the line …" (thirteen of thirteen); "the two it holds" and "each with its own reason";
  - the lane comment's clauses (section 1), "each of which a turn of the date then stood down" (two packages, A17); "added this one file … and changed nothing else" (five prep commits);
  - "each is a missing witness on code the door found right today, and none blocks"; "each entry of that list admits exactly one call today, as the door measured"; "the door measured each clause true"; "no manifest names a file outside the four prefixes, as the door measured": each as its door wrote;
  - "each now says the id is checked before the decision's route reads its report": the docstring and the comment at the tip, and the register's span once.
- **Held only under a reading the same text gives** (main's forms, already landed three times, the brief's settled advisory forms):
  - "of the 10 door reports on this unit, 2 ending REFUSED and 6 ending SAFE", where the split is of the 8 carried, as its sum and the banner's form say (A6);
  - "part 1, 8 files (…)", whose parenthesis says what the eight are (A6);
  - the counts "on this unit", which are as of the landing commit (A6);
  - "never here" in the lane comment, read by its paragraph's subject (A2);
  - "it changes no landed manifest, no landed record", where "record" is an evidence record; the register is appended to, as the same message says.
- **Failed as worded:** none.

## 8. The carried reports and the guard (mandate 9)

- **The eleven carried reports** (the lane's ten and the final maker's), measured after carry with the engine's `carry.report`, `carry.carried_bytes` and `carry.guard` from `<E>`'s clone. The guard ran over my merged tree in `<S>`; it applies the tree's person-data guard with the trailer address removed, the receipt and digest-claim shapes, and the account-name check.
  - Substitutions: 0 each. Carried bytes and sha256: equal to the README rows (section 2). Guard: `guard pass` for all eleven.
  - A line scan for the account's home path, its dash-encoded spelling, a leading-tilde path, the account name, a home-rooted absolute path, a temporary path, and the names of the reviews folder, the campaign folder, the ceremony folder, the hand's worktree and the scratch folder gives 0 lines in each, but for one pattern: 6593 and 6596 each have 4 lines naming the worktrees folder in relative form (no slash, tilde or home prefix before it; 5 and 6 lines mention worktrees in any form).
  - Eight of the eleven write abbreviations of the reviews folder as a letter, a slash and a unit number (6593 25 lines, 6596 26, 7003 31, 7004 19, 7008 22, 7013 34, 7014 29, 7021 5; none in 7030's, 7033's or 7038's). Rule E2-P (DECISIONS.md, 2026-10-27T12:54Z) makes an absolute path into the home or a private folder a private reference; none of these is absolute or carries a home prefix, tilde or the account name, so none is one (A9).
- **7038's report, new to the lane:** 0 substitutions, 70,669 carried bytes `742867c2b5122894`, `guard pass`, 0 lines on every pattern, no at-sign.
  - **Its placeholder words.** 7038's body names two of the engine's signing placeholders (the name and the round) as words. On main, `run` regenerates the texts from `carry.lanes(c)` with the real signing report (`__main__.py:71`, `:80`) and writes them (:163-164); it never rewrites a carried file: `carry.carried_bytes` returns the report's own body, redacted only of the home path, `carry.put` writes exactly that and re-reads it, refusing any difference (carry.py:253-277). The placeholder strings occur in main's engine only in `carry.PLACEHOLDER` (carry.py:120-122; a count over the eleven modules finds them in no other file). The placeholder refusal (write.py:92-93) searches `banner + ent`, the banner and the log entry only. 7038 ends SAFE with no B heading, so it has no banner block, and its heading, quoted in the land message, holds no placeholder.
  - **Its PACKAGE line.** Its body holds one line that opens with the word PACKAGE and names package 024f14c16ab48aeb. On main, `run` reads a PACKAGE line only from the file `[records].signing_door` names (`signed = (c.hand / sd["path"])…` at `__main__.py:122`, the search at :123-124), and that file will be mine; 7038's line names a different package and sits in a different file.
  - Neither mechanism can alter or refuse its carried bytes, or satisfy a check meant for mine.
- **The two held prechecks.** Guard pass. Tilde lines 8 (7002) and 3 (7012); their bare home-root matches are scan labels (section 2). Their other folder-name matches (the reviews, campaign, worktrees and scratch folders) lie either on those tilde lines or in a list of scan patterns or labels (7002's lines 67-69, 7012's line 70), never after an absolute root; neither holds the account name. NEW 0 each (section 3). Each reason is true as worded.
- **The nine texts, the manifest and the register lines.** The same guard (`guard pass` for all eleven) and the same scan, also for the reviews-folder and ceremony-folder abbreviations: 0 lines on every pattern. The land message holds two at-sign lines (:91, the quoted heading of 7014's A1, which names the at-sign character itself; :106, the trailer's address).

## 9. The prep commits (mandate 10)

- `git diff --name-only 7390939a7 9ab2ec2fb` gives `tools/landing/manifests/landing-followup-1.toml` only (rule R1), so the tree is otherwise the READY head's.
- `archmap --check` at the tip gives `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `tip exit=0`.
- The five prep messages are each in their own words: a subject, then one paragraph on what the commit changes and why. Each carries the two trailers. `6761b489e` (7021) carries `Co-Authored-By: Claude Opus 5.5` and the earlier session `…session_01BemyGKSXVWXtkBLkSTAej5`, which register.py's trailer held when 7021 was briefed; `5054bec4d`, `834255204`, `0710f36ce` and `9ab2ec2fb` (root) carry `Co-Authored-By: Claude Opus 5.5` and `…session_01RY4PqMGdXLPUnMFHHEmPek`. `9ab2ec2fb`'s message records its reason (7038's SAFE on 2026-11-01, the pause and the resume, a re-dry and a fresh signing door), as root's 2026-11-02 23:35 IST entry does.
- No message holds a T1 row (section 3).

## 10. This report and its door (mandates 11 and 12)

This file's frozen bytes have their own screen result line, guard result and private-reference scan, recorded in COMPLETION.json: the instrument and command of section 3 with this file as `--textfile`, and `carry.guard` over its save form (the one-line header, one empty line, then these bytes). Its first line holds no at-sign, double quotation mark, backtick or path, and no `DOOR NNNN` form the engine would read as an agent. It names the PACKAGE line once, at a line's start, and the final maker's file. No line of it opens a bold B heading, so `carry.report` finds none and the code-lane line for it ends at SAFE. It names no home path and no path into the reviews folder, root's ceremony folder or the temporary directory, and it quotes no ruling text and no word of a held report. I am a fresh door: none of the excluded units, and no RETIRED file in my folder.

## 11. The host's date at my start and finish

- At my start, `date` read `Tue Nov  3 00:19:46 IST 2026` (18:49:46Z).
- At my finish, `date` read `Tue Nov  3 00:59:11 IST 2026` (19:29:11Z), before I froze this file.
- The local date read 2026-11-03, the stamp's date, at both readings. `run` on this host can use this package only until 2026-11-03T18:30Z.
- At 19:29:11Z a `find -newer` of my start file over `<E>` (walls pruned; the clone, its `.git` and its ignored bytecode folders included) printed nothing, and STREAMS' GATE-ACTIVE marker was absent.

## Slips, disclosed

- **Commands before my start file.** Before the start file I ran the sha256 check of the brief that my task requires, then one command that listed my folder and ran `date` (18:49:41Z), 5 seconds before the start file was written. Nothing was written. My clock runs from the start file.
- **zsh's colon modifier.** My first read of the cited ruling lines wrote `"$M:exchange/…"`, which zsh read as the `:e` modifier, so each `git show` failed and printed nothing of any file. I re-ran it with the variable braced.
- **zsh's `=` expansion.** One `echo =====` separator failed, so a read of three texts stopped after the log entry; I re-ran it with a quoted separator. Nothing was written.
- **`cd` in a command chain, once.** My first engine import ran as `cd <S>; python3 …`. It changed nothing; every later command used absolute paths, and the one tool the brief requires to run from my scratch folder (the lead screen) changes directory inside its own wrapper script.
- **A first catalogue parse of mine was wrong for one row.** My row parser read `test_migrations` (from a file name in H24's cell) as a second test name and printed H24 as missing a witness; H24 names one test, which exists, with its subTest label. The first print is not used.
- **The held prechecks.** To class their path matches I printed only counts and classes (number of first folders, whether a name character follows a bare home-root prefix, whether the account name occurs), never a matched string. To judge their decisions rows I read their advisory ids on my own terminal; none is quoted here.
- **Pipes.** Several read-only outputs went through `head`, `cut`, `grep`, `sed` or `tr`, which hide an exit status. Where an exit status mattered (the archives, every screen, archmap, ls-remote, gh), I printed it directly.
- **Writes.** I wrote only in `<S>` and in my unit folder (STARTED, `r241_lead.py`, FINAL.md, COMPLETION.json, INDEX.json). At 19:29:11Z, a `find -newer` of my start file over `<E>` and over the hand's REC folder and its worktree git folder printed nothing. The shared git folder behind the hand's worktree (the founder's checkout's `.git`) had four entries newer than my start: the folder itself, its objects folder and two review-list files that other workers' tools keep. Every git command I ran against `<H>` was a read (`show`, `log`, `diff`, `ls-tree`, `rev-list`, `rev-parse`, `cat-file`), so I take those writes to be another process's; I did not establish whose.
- **A foreground `sleep` was refused** by the harness once, while I waited for the screen driver; I waited on its finish marker instead.

## BLOCKING

**None.**

## Advisory

- **A1. 7014's A5 row says "routed by the hand", and root's 04:49Z ruling names only 7013's A7** (7030's, 7033's and 7038's A1, still open).
  - The row states its own basis, "with the ordinary door's A7"; the two are one defect in `write.append_entry`, with one cure.
  - Root may record 7014's A5 by name beside 7013's A7. It hides no falsehood in this package.
- **A2. The lane comment's "never here" (manifest :23) is true of its paragraph's subject, the lane** (7033's and 7038's A2).
  - It stays true with 7033 and 7038 in the lane: neither is this landing's signing door, and the next sentence names the earlier packages' doors as lane rows. Read as "never in this file", it would be false of :104.
  - A later manifest could say "never in the lane".
- **A3. No generated text says that 7003's B1 or 7030's B1 and B2 were cured** (door 7000's A5 form; 7030's A2; 7033's and 7038's A3).
  - The cures are on record in carried reports: door 7013's for 7003's B1 (records part 1) and door 7033's for 7030's B1 and B2 (records part 2), re-checked by door 7038 (records part 2).
  - 7030's B2 heading, about "the land message's last line", sits inside a message whose last line differs; it reads as a carried refusal of an earlier package.
  - A row type for a carried refusal and its cure belongs to an engine follow-up.
- **A4. The log heading's "product landing" is main's engine's code-lane label** (texts.py:548), on all three of main's engine landings. Not a falsehood of this package.
- **A5. "Round" names two counts in these texts, and the texts never say which.**
  - For prechecks and doors it is the maker round of the head they read (7003 and 7004 round 2, 7013 and 7014 round 3); for banner doors it is the package (7030 "its first read", 7033 round 3, 7038 round 4, this report round 5), all from root's file names, which the engine reads (`carry.door_of`).
  - No round is false. Cure, if root wants one, for an engine follow-up or the naming: print a banner door's round as its package ("package 5"), or save banner doors under a package tag the engine reads as such.
- **A6. Main's count forms** (door 7000's A3; 7030's A4 and A5; 7033's and 7038's A6).
  - "8 door reports carried, of the 10 door reports on this unit, 2 ending REFUSED and 6 ending SAFE": the split is of the 8 carried; of the 10, eight end SAFE, the held 7002 and 7012 included. The banner's form ("read it: 2 … and 6 …") and the tip's engine ("of the carried, …") say it plainly.
  - "part 1, 8 files (5 door, 3 maker or investigator: …)" counts the part's reports; that pull request also adds its two `README-records-1.md` files.
  - The counts are as of the landing commit. The CI door's review of the code pull request will be a door report on this unit written after these texts; main's engine does not say so in this package's words, and the tip's `LATER` does.
- **A7. The engine's gloss for rule 36** (main's texts.py) is narrower than the rule. Every ruling this package cites is on main at its base, so no claim here is false.
- **A8. The behavioural claims rest on doors 7013 and 7014, on maker 7008's and prep maker 7021's recorded runs, and on the gate and CI.**
  - I read at diff and AST level and ran no test; no test run is required.
  - Root's 22:03 IST ruling records the Linux leg of 7021's witness 3 as not established locally, with CI's Linux run on the landing PR as that leg. No text claims otherwise.
- **A9. Carried reports write relative working references.** 6593 and 6596 name the worktrees folder in relative form, and eight of the eleven carried reports write the reviews folder's one-letter abbreviation with a unit number (191 lines in all, the same counts 7038 measured).
  - Rule E2-P, as worded, makes only an absolute path a private reference, and none of these is absolute or carries a home prefix, tilde or the account name.
  - A reader on main cannot resolve them. If root reads E2-P as covering relative references into the private folders, that is a new ruling and would move these reports, not a finding against this package.
- **A10. The basis statement is the hand's summary of ruling 64** (7030's, 7033's and 7038's A10). This landing meets the ruling's form: the bypass doors 7004 and 7014 answered 64(b) in writing.
- **A11. The texts were generated by main's engine, the engine before this unit** (7030's, 7033's and 7038's A11).
  - The `what_it_does_not_do` bullet says so. This package therefore still carries main's labels ("What it does not do, as the code names it", the banner's "IN THE UNIT'S OWN WORDS", "AS THE CODE NAMES IT" and bare "THE CHECKER MOVES.") and main's README verdict fallback, the words the unit re-words.
  - After this unit merges, every other unit's package must be dried again on the new engine.
- **A12. Two earlier packages' SAFE signing doors are counted among the six SAFE and quoted as signing doors' readings beside the real signing line** (7038's A12, now for two).
  - land-msg.txt:48-49 quote 7033's and 7038's openings, each calling itself the signing door's reading of its own (third, fourth) dry package; :50 is this landing's signing line. Each quoted heading is true of its own report and names its package; :52 and :104 say which report the basis rests on. No sentence is false.
  - README-records-2-doors.md's rows read "3 | SAFE" and "4 | SAFE" with no heading; a reader must open each file to learn what it covered.
  - Cure, for an engine follow-up: for a carried banner door that is not the signing door, generate a clause naming the package it read and that `run` did not use it.
- **A13. The comment's K1 precedent (manifest :26) is a refused door,** and 7033 and 7038 signed SAFE. The comparison holds for the act of naming an earlier package's banner door in the lane, which is all it claims. K1 has no SAFE precedent.
- **A14. Under A44.1 the commit and the log entry carry no word that the bridge was used.**
  - No text claims a green local gate (section 5). land-msg.txt:100 and :104 and log-entry.txt:6 name where the verdicts live; :20's "The gate's commit" names the commit by its ceremony step, which the bridge performs with land.sh's own command (`bridge_a44.py:207`) if the gate's only red leg is the statespec timeout.
  - The bridge's disclosure, the capture's digest and the oracle's summary go to the pull request's body only (`bridge_a44.py:152-164`, :213-216). A reader of main's history alone learns from the texts where to look, not that CI stood in for a local leg.
  - If root wants main to carry it, the place is a record root writes after the merge (the records lane's texts are generated by `records`, outside this package); judging A44 and the bridge is not mine.
- **A15. For root, on the clock and the run.**
  - The stamp is dated 2026-11-03. `run` refuses once the local date turns, at 2026-11-03T18:30Z, and a new dry writes a new PACKAGE line that this report does not quote (`__main__.py:113-114`, `:123-124`); `gate` refuses likewise against the run stamp.
  - Root must add `[records].signing_door` naming this report's save before `run`; `run` refuses without it (`__main__.py:119-121`).
  - The code PR's diff at `run` carries this report's save in place of the placeholder. Round 4's dry measured 252,205 bytes and its run 323,438 (7038's save of 70,669 bytes); on the same arithmetic this package's run is about 252,487 bytes plus this save's bytes and line count plus a small header, under the 400,000-byte threshold while this save stays under roughly 146,000 bytes. This file's bytes are in COMPLETION.json.
- **A16. The brief's full tip is mistyped.** It gives a 39-character string (one `b` fewer after `9ab2ec2f`) that names no object (`git cat-file -t` refused it); ls-remote, the stamp, the dry console and land-msg.txt:18 carry the real 40-character sha. The brief is not a text that enters main; its short form `9ab2ec2fb` is right.
- **A17. The lane comment's "each of which a turn of the date then stood down" leaves out that 7038's package was run and gated four times first.**
  - True as worded: each gate ended RED on a statespec TIMEOUT, the package stayed usable after them, and it was the date's passing during the pause that made `run` and `gate` refuse it (section 1).
  - No text says or implies the package was never run; the register and the texts say nothing of earlier gates. A later comment could say "run and gated, then stood down by the date" if root wants the history whole.

## Could not verify

- I did not run `check`, `dry`, `run`, `gate` or `records`. I reproduced read-only the package digest, the manifest digest and its signing-door drop, the register number, the carried bytes and README rows, the split's part estimates, the anchors, the numstat, archmap and the screens.
- The code PR's 252,487-byte diff is root's console figure; I did not rebuild the code lane and write to measure it.
- That each catalogue witness refuses on the check it names, and every behavioural claim of the `[substance]` fields: I read them and ran no test.
- That root runs `run` in session `session_01RY4PqMGdXLPUnMFHHEmPek` on Claude Opus 5.5. The record holds both today and cannot hold a future act; if either changes, the manifest changes and `run` refuses a manifest that moved since the dry.
- That root's `run` carries this report's saved bytes unchanged, fills the placeholders with this report's name, agent 7055, round 5 and heading, and that the real texts then pass the engine's guards; `run` fails closed if they do not.
- The gate's result, and whether this landing goes by land.sh's green path or by the bridge: both come after this report, and no text I judge holds them. How the hand's merge of the pull request words main's commit (whether the pull request's body reaches main's history) is outside this package and outside my mandate.
- The records parts' own messages, log entries and generation dates are written at `records`, after the code landing, and are not in this package.

SAFE
