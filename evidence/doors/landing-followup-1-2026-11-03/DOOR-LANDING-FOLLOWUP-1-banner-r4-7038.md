*Saved verbatim from the report of door 7038 on LANDING-FOLLOWUP-1; nothing below this line is added or removed.*

#7038 DOOR-LANDING-FOLLOWUP-1-banner-r4: the signing door's reading of LANDING-FOLLOWUP-1's fourth dry package against the record

PACKAGE 024f14c16ab48aeb

Worker 7038, a door of the banner vantage, fresh. I made no part of LANDING-FOLLOWUP-1 and judged no earlier package or round of it. I am none of the units the brief excludes (6593, 6596, 7002, 7003, 7004, 7008, 7012, 7013, 7014, 7021, 7030, 7033), and my folder holds no RETIRED file. The final maker's report, the claim I read, is `M-LANDING-FOLLOWUP-1-prep-7021-report.md` (35,345 bytes, sha256 `a2b3502486fb0dcbd6d3a275bedd584921c1f8a435ef399ddecc69449a75f5d4`). My start file records 2026-10-31T18:56:33Z, so my mandatory stop is 21:56:33Z. Every time below is UTC, read from the system clock, unless it says IST.

**The host's date at my start.** `date` at 18:56:33Z read `Sun Nov  1 00:26:33 IST 2026`. The stamp is dated 2026-11-01, so on this host `run` can use this package until the local date turns, at 2026-11-01T18:30Z (00:00 IST on 2026-11-02). My date at finish is in section 11.

Notation. `<H>` is the hand's checkout, `<E>` root's ceremony folder for this unit (its clone of main, its dry output and its comparison folders), `<W>` the reviews folder and `<S>` my own scratch folder. Each is named in words only. Everything I did in `<H>` and `<E>` was read-only, and I ran git status there only with `--no-optional-locks`. I imported the engine from `<E>`'s clone with `python3 -I -B` and `PYTHONDONTWRITEBYTECODE=1`, putting the clone first on `sys.path` from scripts in `<S>`, with a working directory outside `<E>`. The ruling-241 instrument is worker 6509's `r241_6509.py`, sha256 `52c7294d196ffd55ebe27cd0103b9a31357568ffa8d0d84bafdd2d1e46233ee2`, the sha the brief gives and the one root's 00:19 IST entry names as the instrument after the R241-MARKER edit. I ran it as `python3 -I -u r241_6509.py <H> 029dfb7f175f6b45dd6539b794fff385b06fb052 --textfile <file> --json <S>/…`. Because it keeps its own constant M (`7d9185ace`), I also ran a copy in `<S>` whose only change is M set to `029dfb7f1` (sha256 `f9d8f5bc8860b8fb513a43b4cbf03a96cdc9c29127f9364ebff0bd4b0f8d02be`, the same bytes doors 7030 and 7033 used; `diff` shows one changed line, line 13). In each result line below I cut only the trailing peak-RSS and seconds fields.

## 0. The package is root's (mandate 1)

| item | measured | command, then result |
|---|---|---|
| tip and main on origin | `0710f36ceb68fc130fd105031163b795f97fec49` and `029dfb7f175f6b45dd6539b794fff385b06fb052` | `git ls-remote origin refs/heads/claude/engine-followup-prep-7021 refs/heads/main` in `<E>`'s clone gives those two lines, `exit=0` |
| the clone | main, clean | `git rev-parse HEAD` gives `029dfb7f175f6b45dd6539b794fff385b06fb052`; `git --no-optional-locks status --porcelain \| wc -l` gives `0`. The one ignored entry, `tools/landing/__pycache__/`, is dated 2026-10-31 22:04 local time, before my start, and a `find -newer` of my start file over it printed nothing |
| the tip's commits over the READY head | four, each a child of the one before: `6761b489e` (parent `7390939a7`), `5054bec4d`, `834255204`, `0710f36ce`. Merge base with main `964299d78c11338a511fc40f236834f342b7ef0b` | `git log --format='%H %P' 7390939a7..0710f36ce`; `git merge-base 029dfb7f1 0710f36ce` |
| DRY-STAMP | sha256 `abb89c75be4e662766cb294e300f301401969eb175ef11d4e077a935f65980e2`, as the brief gives. Fields: date 2026-11-01, base `029dfb7f1`, tip `0710f36ce`, final maker `a2b35024…`, manifest `111025b0…`, package `024f14c16ab48aeb`, nine texts | `shasum -a 256` on the stamp; the stamp read as JSON |
| the nine texts and the package | each text's sha256 equals its stamp entry; the engine's own `package_digest` (`__main__.py:36-37`) over the nine texts the stamp lists gives the stamp's package | read-only import, then `texts match stamp: True 9` and `package: 024f14c16ab48aeb stamp: 024f14c16ab48aeb` |
| the manifest copy | 394 lines, 19,170 bytes, file sha256 `9de45bab7bd482d347735b364c9e04d1257c2e7b7265b1c39c68d0e668ef360d`; byte-equal to the tip's blob (section 1); `manifest.load` then `manifest.digest` gives the stamp's field | `wc -lc`, `shasum -a 256`; then `manifest digest: 111025b0c42b9b30514b61eda782f0a37fd8e621790a8887c3023045c3e51bbf stamp: 111025b0c42b9b30514b61eda782f0a37fd8e621790a8887c3023045c3e51bbf` |
| the signing door's field dropped from the digest | main's `manifest.digest` (def at `manifest.py:161`, its docstring at :162-166 says so, the drop itself at :170, `keep.get("records", {}).pop("signing_door", None)`). Adding a `[records].signing_door` row naming my save to the loaded manifest leaves the digest unchanged | `digest with signing_door added equal: True` |
| the second copy of the land message | `out/dry/land-msg.txt` and `out/land-msg.txt` are both sha256 `c81e08db44e2ce3858b685607986a903361024f0b687c4f0b2ce0c0cec305800` | `shasum -a 256` on both |
| the wrapped banner | 94 split lines: 92 prefixed `> ` (longest 78), one blank, the empty string after the final newline. Its words equal the banner's but one: "23" becomes "twenty-three" at a line start | a word diff after stripping the prefixes gives `[('replace', ['23'], ['twenty-three'])]` |
| root's consoles (private path masked when read) | check: every pre-merge refusal passed, register entry 40 next. dry: 92 banner lines + 1 blank at fix_plan.md line 19; code PR diff 252,205 bytes, under the 400,000-byte threshold; "The records lane: 9 reports in 2 part(s)" | read, not re-run. The 252,205 I did not recompute (could-not-verify) |

## 1. What changed since package a576a04c330d2174, and nothing else (mandate 2)

**Only the manifest moved.** `git diff --stat 834255204 0710f36ce` gives `tools/landing/manifests/landing-followup-1.toml | 6 ++++--` and `1 file changed, 4 insertions(+), 2 deletions(-)`. `git diff --name-only 7390939a7 0710f36ce` gives that one path (rule R1). I read every hunk of `git diff 834255204 0710f36ce`. There are two:
- the hunk at old line 21 (8 lines), new line 21 (9 lines): the lane comment, old lines 24-25 becoming new lines 24-26;
- the hunk at old line 110 (6 lines), new line 111 (7 lines): one new `[records].lane` row, new line 114, naming `DOOR-LANDING-FOLLOWUP-1-banner-r3-7033.md` at sha256 `fefcb7c257eb41cceb5946973f023737ff56614dae0cc2e2d57041079c027e56` with `last = "SAFE"`.

No other byte changed. The comparison folder `out-r3-a576a04c` holds the stamp door 7033 judged (sha256 `c1cc25c9a644d5e7816648bec78deb2ee02561ef682c02e2dad5e70db2b4bb67`, the figure 7033's report gives). Against it, this stamp moves the date (2026-10-31 to 2026-11-01), the tip (`834255204` to `0710f36ce`), the manifest digest (`aaa07476…` to `111025b0…`) and the package, keeps base and final maker, changes all eight earlier texts and adds `README-records-2-doors.md`.

**7033's save, carried.**
- **The save.** `DOOR-LANDING-FOLLOWUP-1-banner-r3-7033.md` in the hand's REC folder is 58,503 bytes, sha256 `fefcb7c257eb41cceb5946973f023737ff56614dae0cc2e2d57041079c027e56`. It is the one-line save header naming door 7033, one empty line, then 7033's FINAL.md byte for byte (`hdr True blank True body== ['FINAL.md']`). The body is 58,388 bytes, sha256 `adf1cbcb0473216379d329d57f62d6d68a50538c3d4dd43a89ec712eb2e9a8cd`, the digest 7033's COMPLETION.json records. Its last line is `SAFE`.
- **The lane pin.** Manifest :114 pins it at that sha256 with `last = "SAFE"`. `carry.report` reads it as kind door, agent 7033, round 3 (from the name's `-r3-`), last SAFE, no B heading, 0 substitutions.
- **The glob.** Main's `checks.inputs` (checks.py:118-127) globs `*-LANDING-FOLLOWUP-1-*` over REC. I re-ran its logic read-only. Now: the glob matches 12 saves and none is untold (`(12, [])`). With my report saved as `DOOR-LANDING-FOLLOWUP-1-banner-r4-7038.md` and named as the signing door: 13 matches, none untold (`(13, [])`). Saved but not named, it would be untold, which is why root names it before `run`. The name passes the signing-door rule (checks.py:107, `name rule: True`), the path rule (:102), is no fixed row (:109, `in rows: False`), and no typed field names it (`hand words name it: False`).
- **The counts.** They include 7033's report (section 6).

**The re-worded comment (manifest :21-26), clause by clause.**
- "judged an earlier package of this unit": true of both. 7030 read package 39681fdf9188e867 (the first) and 7033 read package a576a04c330d2174 (the third); this package is the fourth.
- "door 7030 refused package 39681fdf9188e867": true. 7030's save ends `REFUSED` and its carried report quotes that package on its third line.
- "door 7033 signed package a576a04c330d2174, which the date's turn then stood down": true. 7033's FINAL.md quotes that package on its third line and ends SAFE with no blocking ground. Its A12 measured the host's date turning to 2026-11-01 at 18:30Z during its run. Main's `__main__.py:113-114` refuses `run` when the stamp's date is not today's, and root's 00:18 IST entry records the re-dry and a fresh signing door for that reason. "which" takes the package as its antecedent, and it is the package that cannot run; 7033's verdict stands as written.
- "is a report on the unit like any other": "like any other" qualifies "a report on the unit"; it makes no claim that the lane holds them all.
- "is named in the lane": true of both (:113 and :114).
- "as K1's manifest names its refused banner door 6595": main's `k1-native-refusal.toml:82` is the lane row of `DOOR-K1-NATIVE-REFUSAL-banner-6595.md` with `last = "REFUSED"` (`git show 029dfb7f1:… | sed -n 82p`). The comparison is in the act of naming an earlier package's banner door in the lane. K1 holds no precedent of a SAFE earlier door, and the clause does not say it does (A13).
- "named where the engine names them, never here" (:23): still true of its paragraph's subject, the lane. The final maker is named in `final_maker` (:104) and this landing's signing door will be named in `signing_door`, never in the lane, and `checks.inputs` refuses either as a lane row. 7033 is not this landing's signing door: the comment's next sentence names the doors that signed or refused an earlier package as lane rows. Read as "never in this file", the clause would be false of :104, as 7033's A2 said; the same block's :14 supports the lane reading (A2).
- :14, "`signing_door` is absent at dry and named before `run`": true. The manifest has no such field, and root's 00:18 IST entry says root adds it after a SAFE verdict and before `run`.
- :28, "The prep that wrote this file added this one file to the unit's branch and changed nothing else in the tree": true over four prep commits. Each changes only this file (`git show --stat` of each), together they add it, and `git diff --name-only 7390939a7 0710f36ce` gives the one path. It does not say who wrote the file as it now stands; :16 says the final maker is the report of the maker "whose commit adds this manifest", which is 7021 and `6761b489e`. No text says 7021 wrote the manifest as it now stands.

**The text diff, word by word** (difflib over whitespace-split words, each text of `out-r3-a576a04c` against `out`). Every changed word is one the lead listed:
- land-msg.txt, 19 runs: the tip's full sha (:18) and the merge command's short sha (:20); 31 to 32 commits and 31 to 32 trailers; +1,416 to +1,418 and the manifest's +392 to +394; the doors count 6/8/4 to 7/9/5 (REFUSED stays 2); 7033's doors line inserted (:48); three evidence-directory names (`…-2026-10-31/` to `…-2026-11-01/`, in the signing line and the records paragraph); 8 to 9 reports, 5 to 6 door, 10 to 11 others; 1 to 2 and "request" to "requests"; the clause "; part 2, 1 file (1 door, 0 maker or investigator)" added after part 1's parenthesis.
- banner.txt, 14 runs: the date; the tip twice; 32; +1,418; 7/9/5; two evidence-directory names; 9 and 11; 2 and "requests". No banner block for 7033: it ends SAFE with no B heading.
- banner-wrapped.txt: the same 14 runs, and no `>` moved.
- log-entry.txt, 11 runs: the date; the tip with 32; +1,418; two evidence-directory names; 9, 6, 11, 2, "requests"; and the part-2 clause.
- README-doors.md and README-makers.md, 7 runs each: the evidence-directory name, the generation date, 10 to 11, 8 to 9, 1 to 2, "requests", and the manifest digest `aaa07476…` to `111025b0…`.
- README-records-1-doors.md and README-records-1-makers.md, 3 runs each: the evidence-directory name, "part 1 of 1" to "part 1 of 2", and the generation date. The doors README's count stays "5 reports" and its rows are unchanged.
- README-records-2-doors.md is new (read in section 5).

The land message carries no date of its own apart from the evidence-directory names. Nothing changed that the date, 7033's row, the comment and their mechanical consequences do not explain.

## 2. Every sentence against its source (mandate 3)

The texts were generated by main's engine at `029dfb7f1`. I judged the generated sentences against main's code and the record, and the hand's `[substance]` sentences against `git diff 964299d78 0710f36ce`.

### What changes, the merge and the numbers (land-msg.txt:18-27, the banner, the log entry)

| claim | measured | command, then result |
|---|---|---|
| 32 commits over `964299d78`, none a merge | 32 and 0: the 28 to the READY head, plus the four prep commits | `git rev-list --count 964299d78..0710f36ce` gives `32`; with `--merges`, `0`; `..7390939a7` gives `28` |
| 32 carry a Co-Authored-By trailer naming Claude Opus 5.5 | every one of the 32 names Claude Opus 5.5 and no other name appears; none has a Landing-Basis trailer | a per-commit scan of each message gives `commits 32 with co-author 32 names {'Claude Opus 5.5': 32} Landing-Basis 0` |
| 11 files (1 added, 10 modified), +1,418 −178, each file's figures | equal, file for file: the test module +780 −46; the manifest added, +394; texts.py +144 −76; carry.py +31 −19; the map +22 −22; the register +22; `__init__.py` +9 −6; gate.py +9 −6; `__main__.py` +4; checks.py +2 −2; manifest.py +1 −1 | `git diff --shortstat --no-renames 964299d78 0710f36ce` gives `11 files changed, 1418 insertions(+), 178 deletions(-)`; `--numstat`; `--name-status` (one `A`, ten `M`) |
| 10 files land at the tip's blob, 1 resolved | main's side since the base is one first-parent commit, K1's `029dfb7f1`, over 16 files; the one file on both sides is `exchange/CHECKER_CHANGES.md` | `git log --oneline --first-parent 964299d78..029dfb7f1`; `comm -12` of the two name lists gives that one path |
| the register: 22 lines appended, none dropped, every earlier line kept | the base register is a byte prefix of the tip's and of main's; 22 lines, 9,118 bytes appended, one `## ` heading among them. The span opens with an empty line (tip line 2239); the heading is its second line (2240) | `base prefix of tip: True appended bytes: 9118 appended lines: 22 \| base prefix of main: True \| headings in appended: 1`; `git diff --numstat … -- exchange/CHECKER_CHANGES.md` gives `22 0` |
| entry 40, after 32 (HARDENER-1 #327) … 39 (K1-NATIVE-REFUSAL #347) | the engine's own `facts.register_number` | `register_number: 40 [(32, 'HARDENER-1 #327'), (33, 'AC-10 #332'), (34, 'STAGING-1 #334'), (35, 'MB-1 #336'), (36, '#339'), (37, 'LANDING-ENGINE #345'), (38, 'LIVING-LOOP-CLOCK #346'), (39, 'K1-NATIVE-REFUSAL #347')]` |
| no migration; 0133 stays main's last | the unit touches no migration | `git diff --name-only 964299d78 0710f36ce -- db/migrations \| wc -l` gives `0`; main's last is `db/migrations/0133_native_refusal_reaches_triage.sql` |
| ENABLE ALWAYS anchor 112, RLS anchor 64 | over the merged corpus (main's 133 migrations, the unit adding none), each stripped by the tree's `packages/spine/tests/sqltext.strip_comments`, counted with the test's own patterns (`test_migrations.py:1968-1976`) | `migrations 133 last 0133_native_refusal_reaches_triage.sql`, `ALWAYS TRIGGER 112 RLS 64` |
| 14 bound files, none touched; no sealed path; no ledger row | 14 bound, 0 touched; 12 sealed paths in `tools/session.py`'s `SEALED`, 0 touched; no capability-ledger or stranger-source file among the eleven | `bound 14 touched [] \| sealed 12 touched []`; `ledger/contract touched: []` |
| 23 `def test_` added (23 of the module's 117) | the engine's `facts.py_tests` parse: base 94, tip 117, 23 added, 0 removed. A line regex counts 118 at the tip, because the parse leaves out a `def test_` inside a fixture string | `tests base 94 tip 117 added 23 removed 0`; `line regex at tip: 118` |
| the map merges clean and regenerates | at the tip and on the merged tree the map is byte-equal to its regeneration | `python3 -I -B tools/archmap.py --check` in a `git archive` export of the tip (walls excluded by pathspec) gives `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `tip exit=0`; on the merged tree, the same line and `merged exit=0` |

The merged tree I built in `<S>` is main's export (walls excluded), with the ten branch-side files copied from the tip's export and the register's 22 appended lines added after main's whole register (`main prefix of merged: True appended 9118`), with a git index so that the engine's `carry.identifiers` can read it. That is what the resolved-file line says the landing does.

The merge note (`[substance].merge_note`, land-msg.txt:25) is true as worded: the other side since the base is K1 alone; the one file on both sides is the register; the map changes on main's side only and regenerates byte-equal.

### The law (land-msg.txt:29-40, the Landing-Basis line, the log entry's Basis)

I read each cited line on main with `git show 029dfb7f1:exchange/<file> | sed -n '<line>p'`. Each opens the ruling or rule it is cited for: ruling 64 (exchange/RULINGS_2026-09-24.md:78); rulings 278, 279, 286, 287 and 290 (exchange/RULINGS_2026-10-14.md, lines 7, 9, 31, 33 and 43); ruling 241 (exchange/RULINGS_2026-10-11.md:29); ruling 13 (exchange/RULINGS_2026-09-12.md:262); ruling 123 (exchange/RULINGS_2026-09-30.md:15); rules 36 and 38 (exchange/STANDING_AUTHORITY.md, lines 143 and 158). I quote none of them. No rulings file changed between `964299d78` and `029dfb7f1` (`git diff --name-status … -- exchange/ | grep -i -c rulings` gives `0`).

The glosses are the hand's words, and each is true of what it glosses: 64's names the question the bypass doors 7004 and 7014 answered in writing, as their headings say; 278's, 279's, 286's, 287's and 290's each name what the cited line rules and what the unit does with it; 241's names the re-wording and the comments' citation form (`git grep -c -i "root's rule"` over `tools/landing/*.py`: 4 at the base, 0 at the tip); 13's "three conditions" are the suite green, a checker that built none of it signed, and a declared basis. Rule 36's engine gloss is narrower than the rule (A7). `[basis].statement` is the hand's summary of ruling 64's selected option (A10).

### The doors (land-msg.txt:42-49, the banner, the log entry)

- **"7 door reports carried, of the 9 door reports on this unit, 2 ending REFUSED and 5 ending SAFE."**
  - The 9: 7002, 7003, 7004, 7012, 7013, 7014, 7030, 7033 and the signing report (this one, a placeholder at dry). The 7 carried: 7003, 7004, 7013, 7014, 7030 and 7033 (records lane) and the signing report (code lane).
  - REFUSED: 7003 and 7030. SAFE among the carried: 7004, 7013, 7014, 7033 and the signing report. The held 7002 and 7012 also end SAFE, so of the 9, seven end SAFE; the split "2 … and 5" is of the 7 carried, as its sum says and the banner's form makes plain ("7 carried door reports, of the 9 …, read it: 2 ending REFUSED and 5 ending SAFE"). Main's form, kept advisory three times (A6).
  - Main's `carry.code_lane` and `checks.inputs` refuse a signing report that does not end SAFE, so the fifth SAFE can only land true.
- **The opening lines and B headings.** Each opening line quoted for 7003, 7004, 7013, 7014, 7030 and 7033 is that report's first line under its save header, its leading `#` dropped, as `carry.report` reads it. 7003's one B heading and 7030's two are quoted exactly in the message and the banner, and the engine's `carry.report` finds no B heading in 7033's report.

### The records: every named report's bytes and digest (land-msg.txt:51, the log entry, the five READMEs)

I measured the hand's REC saves with `wc -c` and `shasum -a 256`. "Carried" means the engine's `carry.report`, then `carry.carried_bytes`, at main. Every save is a one-line save header naming its role and number, one empty line, then its unit's FINAL.md bytes (`hdr True blank True body== ['FINAL.md']` for all twelve).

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
| `DOOR-LANDING-FOLLOWUP-1-precheck-r2-7002.md` | 63,265 | `41942c8d0f1f75fa875e9f5bee8434cfd1682629744838b36b36f213c89b5cba` | 0 | — | SAFE | held |
| `DOOR-LANDING-FOLLOWUP-1-precheck-r3-7012.md` | 60,869 | `d1e7fb3dae039ccc4e159a31cdbf96eb2d68202a3b76f55670728e803bae2a7e` | 0 | — | SAFE | held |

- The nine `[records].lane` pins equal the table's sha256 values, and `checks.inputs`' pin and last-line reads would pass on each. The stamp's `final_maker` is the 7021 save's digest.
- The carried bytes equal every README row in bytes, sha256 (16), round and verdict cell: README-records-1-doors.md (five rows), README-records-1-makers.md (three), README-records-2-doors.md (one) and README-makers.md (one). No substitution was made, so no "original sha256" cell is filled, and the redaction sentence's conditions hold vacuously.
- **Held reports, each with its reason.** No word of either is quoted. 7002 and 7012 are each held because they write working folders as leading-tilde paths, every one under the same first folder: 8 lines (10 paths) and 3 lines (4 paths). `carry.redact` replaces only the home path and its dash-encoded spelling (carry.py:34-42), never that form. Their only home-rooted-shaped matches, 2 lines each, end at the folder separator with no name after it: scan labels, not paths. Neither holds the account name. Each screens NEW 0 (section 3) and passes the engine's guard (section 8). Both reasons are true as worded.

### What it is, what it does not do, what does not change (the `[substance]` fields; land-msg.txt:3-16 and :97; the banner; the log entry)

These describe the tip's code. `0710f36ce` changes only the manifest over `834255204`, so the code diff is the one door 7033 read; I re-measured it:
- **The re-worded fixed words, and the records statement kept.** `RECORDS_STATEMENT` at the tip equals the base's (`RECORDS_STATEMENT tip==base: True`). The corpus witness `test_every_generated_text_copies_no_ruling_in_its_own_words` exists at the tip.
- **The counts sentence.** `SAVED` and `LATER` (texts.py:177-178 at the tip) say what is counted, and `LATER` names the CI door's review of this pull request (`1a1f7318c`). The tip's law-list sentence says a ruling named only inside a quoted heading is not listed (texts.py:206).
- **The carried-refusal sentence.** Commit `4438415d7` and its witness `test_every_carried_refusal_the_texts_name_is_retold_or_quoted_where_they_say_so`; door 7013 found 7003's B1 cured (04:49Z entry).
- **The id sentence.** `1a1f7318c` re-words the docstring and the comment to "before the decision's route reads its report", and the refusal to "from 1 to 99 with no leading zero"; its test lines assert the refusal's new words.
- **The guard sentence.** `da81f42bf` adds `carry.guard` over the code message in `one_pass` and over each records message in `records` (`__main__.py`).
- **The gate sentence.** At the tip `gate.py` sees an interpreter whose basename contains `python` or begins `pypy`.
- **The size-line sentence.** Under the cap, `size_line` returns "…, and within that cap" with no remainder clause; over the cap it is ruling 290's remainder. The witness asserts both (`within that cap: True`, `ruling 290's remainder: True` in its added lines).
- **The label sentence.** At the tip, the message's label for what a unit does not do (texts.py:490), the checker moves (:492), the merge (:496), the banner's labels (:576-606) and the log entry's checker-moves label (:619) each say the hand's words follow.
- **The catalogue sentence:** section 5.
- **`what_it_does_not_do`.** The unit's only manifest is new, so it changes no landed manifest. It touches no evidence file; the register is only appended to, as the same message says. It changes no checker outside the engine and its test module. The records log entry is still written under the at-sign and account-name checks only (main's `write.append_entry`, unchanged). No text quotes a held report's words. This package was dried on the earlier engine, as the bullet says (A11).
- **`what_does_not_change`.** Over the 94 tests common to base and tip, no test's count of assert, fail, refuses or passes calls fell, none was removed and no skip was added (`common tests 94 decreased: {} skips base 0 tip 0 removed []`). The engine's comments that cited "root's rule" now cite ruling 241 by file and line.
- **`checker_moves` and `revert`.** Only the engine's test module moves among the checkers. The register gains one entry, its heading in the provisional form "39 (provisional, engine-followup) · 2026-10-29". The revert names the engine's files, the map and the test module together and keeps the entry, which covers the eleven files.

At this depth every `[substance]` sentence is true of the tip's code. Its behaviour under test rests on the doors and the gate (A8).

## 3. The ruling-241 screen (mandate 4)

Every run exited 0 (`exit=0` in all 46 text-mode outputs). Both variants of the instrument gave the same class counts on every file (`variants differ on: []`).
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
| README-records-2-doors.md (new) | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` | 0 |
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
| 7033's carried bytes (new to the lane) | `FAILING HITS: 11 \| by class: {'PRIOR': 11} \| T1 0 T2 11 \| messages 0` | 0 |
| 7021's carried bytes (final maker) | `FAILING HITS: 12 \| by class: {'PRIOR': 12} \| T1 0 T2 12 \| messages 0` | 0 |
| held 7002 (class only) | `FAILING HITS: 11 \| by class: {'PRIOR': 11} \| T1 0 T2 11 \| messages 0` | 0 |
| held 7012 (class only) | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` | 0 |

- **Counts per class over the 21 files that enter main.** PRIOR only, 182 rows: the nine texts 72, the manifest and the register lines 15, the ten carried reports 95. There is no NEW, SEALED, BASE, ATTRIBUTION or BRANCH-MESSAGE row. A count of rows classed NEW over all 46 JSON outputs gives `0`. 7033's save measures PRIOR 11, as root's 00:18 IST entry records. The eight earlier texts, the manifest, the register lines and the nine earlier carried reports (the final maker's included) measure exactly as 7033 recorded them.
- **R241-CITE and R241-MARKER.** The instrument passes a whole `ruling N (path:line)` citation, and a span that is exactly a rulings file's heading marker, as citations, and does not list passed rows by class. No row is NEW, so no citation question arises.
- **SCREEN LEFT.** I copied the lead instrument into my unit folder as `r241_lead.py`, with only its M changed to `029dfb7f175f6b45dd6539b794fff385b06fb052` (sha256 `b2e45067465c157f10bcdc259274acd296d01c3e182da5e07f6bc78a035a5b81`, the same bytes doors 7030 and 7033 used; the shipped copy is `48d8afe6…`, and `diff` shows the one line). I ran it over `<H>` and the tip `0710f36ce`, with my scratch folder as the working directory. It read `T1 lines 464 T2 added non-empty lines 1434`, `rulings files 18 founder files 13`, `T1 window>=24 runs 32` and `T2 window>=24 runs 70`. Result: `FAILING HITS: 33`, `exit=0`.
  - **T1 (messages): none.** All 32 messages' window runs pass as session URLs, root's three prep messages (`5054bec4d`, `834255204`, `0710f36ce`) among them, and their 3 quoted spans are in no corpus file.
  - **T2: 33 rows** (23 runs, 10 quoted): the manifest 16, texts.py 7, the test module 7, carry.py 1, CATALOGUE_MAP.md 1, the register 1, the same distribution 7033 measured.
  - **Classing.** The lead tool does not class a row PRIOR or NEW. I classed the same population with the M-set copy of the 6509 instrument in range mode (`--frm 029dfb7f175f6b45dd6539b794fff385b06fb052`, head `0710f36ce`): `FAILING HITS: 32 | by class: {'PRIOR': 32} | T1 0 T2 32 | messages 32`, `exit=0`. Every location and length matches the lead's but one: manifest :98 (14 characters), the forced cite opening of ruling 241's row, which the 6509 instrument passes as a citation under root's R241-MARKER class (22:53 IST entry) and the older lead tool has no class for. It was :97 in the package 7033 read; the comment's new line moved it down one.
  - **NEW 0, and no T1 row.**

## 4. The typed manifest fields (mandate 5)

- **`[unit].title`** is true of the tip's code (section 2). Its "every commit message it writes" covers the code message and each records message, the two kinds of message the engine writes. **`[unit].rulings`** (`64 278 279 286 287 290 241`): each is in the law list at a line that opens it.
- **`[basis].statement`** is the hand's summary (A10). **`[basis].session`** (`https://claude.ai/code/session_01RY4PqMGdXLPUnMFHHEmPek`) and **`[basis].co_author`** (`Claude Opus 5.5`), judged against the record as it stands now:
  - register.py's trailer (lines 20-21) names `Co-Authored-By: Claude Opus 5.5` and that session. Against its backup of 17:45:20Z, `diff` shows one changed line, the session (from `…session_01BemyGKSXVWXtkBLkSTAej5` to `…session_01RY4PqMGdXLPUnMFHHEmPek`);
  - root's three prep commits `5054bec4d`, `834255204` and `0710f36ce` each end with those two lines (`git log -1 --format=%B`), and root's 23:19 IST entry records the correction of both fields;
  - the A43 founder-rulings file's header records its recorder, root 6319, as Opus 5.5 in Claude Code;
  - the land message's last two lines (:104-105) are exactly those two lines. Door 7033 found 7030's B2 cured on this record, and the record has not moved since. Corroboration only, not an admitted record: the attribution the harness gave this door names the same two lines.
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

  `rows 42 ids 59`. 32 rows quote their door's heading and 10 are id-only (the held prechecks' 8 + 2), as the message says. 7030's eleven advisories and 7033's twelve have no row; the message says only that the rest of a door's advisories stand in its carried report, which is true of both.
- **"Answered by commit X" rows.** Every named commit resolves to one object in `964299d78..7390939a7` (`1a1f7318c`, `dc4bee571`, `4438415d7`, `2d981a843`, `da81f42bf`, `50599b10a`, `e6623b7c9`, each `in range True`). Every named test exists at the tip as a `def` (nine names, each `True`). Each row's claim is true of its commit's diff; for each named test I checked that the commit's added lines fall inside that test's span and carry the row's words:
  - 7003's A1, A4, A5 and A6 (`1a1f7318c`): `LATER` gains "of this pull request"; the doors label gains "(cut at 240 characters)" and the `<HOME>` form; the size line's under-cap branch says "within that cap" and its test asserts both sides; the id refusal says "from 1 to 99 with no leading zero". Each string is in the named test's added lines.
  - 7003's A3, A8 and A12, and 7004's A4 and A6 (`dc4bee571`, the test module only, `1 file changed, 66 insertions(+), 12 deletions(-)`): the law-list witness (20 added lines in its span), the id test's fourth route, the corpus witness's docstring naming the instrument as the screen of record, and the network witness's `allow` rule.
  - 7003's A7 (`1a1f7318c` and `4438415d7`): both change the catalogue map, a document no test reads for its contents.
  - 7004's A1 (`2d981a843`): `RECORDS_STATEMENT` returns to the base's words, and its test gains 13 lines in its span.
  - 7004's A2 (`da81f42bf`): `carry.guard` over the code message in `one_pass` and over each records message in `records`.
  - 7004's A3 (`50599b10a`): carry.py's B-heading pattern admits one line break inside the CI form's words.
  - 7004's A5 (`1a1f7318c` for the docstring and the comment, `e6623b7c9` for the register entry): `e6623b7c9` changes only `exchange/CHECKER_CHANGES.md`, and over the appended span the new words stand once and the old none (`register new words: 1 old words: 0`). Each change the row names is in a commit the row names.
- **"Routed by the hand" rows.** 7013's A1, A2 and A9, and its A7 first: root's 04:49Z ruling (DECISIONS.md, the paragraph under that entry) routes them to the next engine follow-up, A7 first, none blocking. 7014's A5 is not named there; its row states its own basis, "with the ordinary door's A7" (A1).
- **"Left as …" and "noted" rows.** Each says what its door's report says. 7003's A2 the door accepted in its own words; its A9, A10 and A11 are as maker 7008's report records (7008's FINAL.md, its routed and not-attempted lines); 7004's A7 likewise. 7013's A3-A6 and A8 and 7014's A1-A4 and A6 each say what their door wrote. 7002's rows: A1, A2, A4, A6 and A12 are that precheck's questions put to the doors; A3 is answered by `pii.non_fictional_pii`'s own docstring (value-free kinds); A5 by maker 7008's whole-module sabotages; A7 by ruling 286's generated number; A8-A11, A13 and A14 are its own measurements. 7012's rows: A1-A3 were put to the doors, and neither round-3 door wrote a blocking finding (each one's `## BLOCKING` reads `**None.**`); A4-A11 are its measurements. No word of either held report is quoted here.
- **The two `not_carried` reasons:** true as worded (section 2). **The nine `[records].lane` pins:** equal the saves. **`[substance]`:** true of the tip's code (section 2).
- **The comments.**
  - :6-10, the name: the id, door tag and glob hold no capitalised form of the engine's name. The landed engine manifest's glob is `*ENGINE*` (`landing-engine.toml:135`); over REC's 1,342 names it matches 67 and none of this unit's. This unit's glob matches exactly the twelve saves.
  - :12-14, the signing door: the name pattern and "absent at dry" are true; 7030's and 7033's saves also fit that pattern, and `checks.inputs` refuses a lane row as the signing door (:109).
  - :16-19: "the report of the landing-prep maker whose commit adds this manifest" is 7021 and `6761b489e`. "Every save opens with the line" holds for twelve of twelve.
  - :21-26, the lane: section 1. Its opening, that the lane names the reports the screen finds clean in file mode with no private reference and a passing guard, holds for all nine lane reports, 7033's included (sections 3 and 8).
  - :28: section 1.
  - `[deps]`' "no migration, no settings row and moves no sealed path" holds over the eleven files.

## 5. The anticipated refusal classes (mandate 6)

- **A decisions row's attribution (7030's B1).** Section 4: every change an "answered by commit" row names is in a commit it names.
- **The attribution lines (7030's B2).** Section 4: supported by the record as it stands.
- **A signing door joins the population once its report exists (7030's A9, now for a SAFE door).** 7033's report is saved, pinned in the lane with `last = "SAFE"`, counted (7 of 9, 5 SAFE), and the glob leaves nothing untold now or with my report as the signing door (section 1, section 6).
- **The rounds the texts print.** Measured: the land message gives 7003 and 7004 "round 2", 7013 and 7014 "round 3", 7030 "its first read", 7033 "round 3" and the signing report `__SIGNING_ROUND__`; the banner gives 7003 "round 2" and 7030 "its first read"; the records READMEs give 2, 2, 3, 3, "first" (part 1 doors), "first", 2, 3 (part 1 makers) and 3 (part 2); README-makers.md gives 7021 "first". Main's engine reads a round from the file name only (`carry.door_of`, carry.py:55-65, whose docstring says a heading's round is as often the maker's round it read). Measured against what each read: 7002, 7003 and 7004 read maker round 2's head `a3a81404f`; 7012, 7013 and 7014 read round 3's `7390939a7`; 7030 read the first package, 7033 the third and I the fourth, each over round 3's code plus the prep commits. So "round 3" is true of 7033 on either reading (the third package, and round 3's code), and its own "round-2 reading" in the quoted heading is its own count of banner doors, a carried claim kept as written, explained in the same heading by "third dry package". My "round 4" is true as the fourth package, and my heading, quoted beside it, says "fourth dry package". No text that enters main states a false round. The README rows carry the round without the heading, and the texts never say which count "round" is (A5).
- **The records split.** The engine's `carry.lanes` (greedy, in the manifest's order) puts the first eight lane reports in part 1 and 7033's alone in part 2. Carried bytes: part 1, 359,507; part 2, 58,503; the lane, 418,010. The engine's own `carry.part_bytes` estimates (files, READMEs and its fixed 8,000-byte reserve): part 1, 378,012, and part 2, 69,591, each under the 400,000-byte threshold; part 1 with 7033 added would be 437,459, over it, which is why the lane splits. Every sentence about parts, pull requests, file counts or the threshold, swept over the land message, the log entry, the banner, the two code-lane READMEs and the three records READMEs, is true of that split:
  - "in 2 pull requests after this one, each split under the hand's 400,000-byte threshold under ruling 290 (the CI door's cap is 800,000)": each part is under it by the engine's estimate, and `records` refuses a part over it with more than one file (`carry.size_line`);
  - "part 1, 8 files (5 door, 3 maker or investigator: …); part 2, 1 file (1 door, 0 maker or investigator)": true of the parts' reports (A6 on the parenthesis);
  - "the records lane comes in 2 pull requests after this one, each part with its own `README-records-<k>.md` in the directory it writes": `carry.records_part` writes one README per group present, so part 2 writes one, in the doors directory;
  - "records lane part 1 of 2" and "part 2 of 2" in the READMEs' headings.
  
  README-records-2-doors.md, sentence by sentence: its heading names the doors directory and "part 2 of 2", true; its generation line's date is the stamp's; "1 report on LANDING-FOLLOWUP-1 (…) that the orchestrating hand saved …, byte for byte but for the redaction a header line discloses", true, with no redaction; the records door "is recorded at the merge … none is named here in advance", main's process sentence, true of this text; "Each file is the hand's saved bytes, read from the file of the same name at `exchange/session-2026-10-11-claude/`", true; its one row equals the carried file (section 2); and its closing rule says a door's verdict "covers what its heading says it read", which for 7033 is "the third dry package". Part 2 has no makers README, no text claims one, and "0 maker or investigator" is true.
- **An addition falsifies its neighbours.** I swept every sentence in the manifest and the texts about the lane, the carried set, "clean", REFUSED or SAFE reports, the doors, the parts, or what the manifest names or never names, against the twelve saves and the lane as it stands. Each holds:
  - the lane comment and "never here" (section 1, A2), and the signing-door comment (section 4);
  - "Every save opens with the line" (twelve of twelve); "the two it holds" and "each with its own reason" (two rows, two reasons);
  - the doors count and list (7 of 9, 2 REFUSED, 5 SAFE, section 2), and the banner's form of it;
  - the records paragraph (9 of the other 11, 6 door and 3 maker or investigator, in 2 parts);
  - "No carried record contains the home path of the account" (0 substitutions and 0 home-path lines over the ten carried reports, section 8);
  - the log entry's "every refusal in its door's own words": 7003's B1 and 7030's B1 and B2 are quoted, 7033's report holds none, and both held reports end SAFE;
  - the README counts ("5 reports", "3 reports", "1 report"; "Of the unit's other 11 reports, 9 follow … and 2 … are not carried").
  
  7033's SAFE is counted among the five SAFE, and 7033 signed a package that `run` will not use. The texts do not say what each carried door read beyond its heading, and its heading says the third dry package; the README's rule ties each verdict to what its heading says it read. No count or sentence becomes false (A12).
- **The date-bound words.** Every date the generated texts write is 2026-11-01 (3 each in the banner, the wrapped banner, the land message and the log entry; 2 in each README), and every evidence-directory name is `landing-followup-1-2026-11-01/`. No generated text and no manifest line says 2026-10-31. The other dates are the rulings files' names, the session folder's name and the register heading's provisional "2026-10-29". No text claims the run's or the gate's date: the code-lane READMEs say "at landing, 2026-11-01", which `run` makes true by refusing any other local date.
- **Catalogue rows (door 6546's B1 class).** `git diff 964299d78 0710f36ce -- tools/landing/CATALOGUE_MAP.md` changes 22 tip lines: the count line (:11); 17 rows that named no witness at the base and name one now (H2, H9, H10, H11, H18, H21, H24, H27, I10, I12, T14, T15, W2, W3, W5, W6 and W7); and four rows that already named witnesses (carry sentences, retold refusals, the carried-refusal row and the README row). For every changed row each named test exists at the tip as a `def` and its body asserts a refusal (through the module's `self.refuses(…)` helper or a direct assertion), and each subTest label a row names (H10, H11, H18, I12; H24, H27; T14, T15; W2, W3, W5, W6, W7) appears in its test's source. That each witness refuses on the check it names rests on maker 7008's recorded runs and doors 7013 and 7014; I ran no test. The count line, re-counted over the rows at the tip: 116 implemented, 31 generated away, 1 dropped, 148 rows; of the 116, 91 name a witness and 25 open their witness cell with "—" (A1, B5, D7, H1, H7, H12, H13, H16, H20, H22, H23, H26, H32, I1, I2, I3, I4, I8, J1, J2, J5, J6, T5, T9, T12), and B5, H20, I1, I2, I3 and I8 are its six E2E-reached rows. Its "fourteen rows" are the fourteen after H2, H9 and I10. The README row's tip cell says "see its last line" where main's engine, which wrote this package, says "in the report": the map describes the tip's engine (A11).
- **The appended entry's form (door 6595's B1 class).** Every sentence about the entry, over the manifest and the nine texts (the `checker_moves` bullet, the resolved-file line, the numbers paragraph, the merge note, the reversal, and 7002's A7 and 7004's A5 rows), is true of the 22 lines as they merge: main's whole register, then the unit's 22 lines, an empty line and then the span's one `## ` heading, "39 (provisional, engine-followup) · 2026-10-29", which lands as 40; nothing dropped.
- **Unstated qualifiers.** Section 7.
- **Carried refusals.** 7003's B1 is carried in records part 1 under REFUSED, its heading quoted exactly and counted; round 3 cured it (maker 7008, `4438415d7`) and door 7013 found it cured (04:49Z). 7030's B1 and B2 are carried the same way, both headings quoted; root's `5054bec4d` cured them and door 7033 found them cured, in its own carried report, records part 2. No text calls any of the three set aside, overruled or withdrawn (`grep -c -i -E 'cured|set aside|overruled|withdrawn'` gives 0 in each text). No generated sentence says any was cured, because main's engine has no field for a cure (A3). 7030's B2 heading, about "the land message's last line", sits in a message whose last line now names Claude Opus 5.5; it is quoted under "The doors, in their reports' own words" beside 7030's opening, which says it read "LANDING-FOLLOWUP-1's dry package", and the message's own claim is only that 7030's report ends REFUSED with these headings, which is true.
- **The log heading's class.** "product landing" is main's engine's fixed word for every code landing (texts.py:548), kept at the tip (:614), and on main's log for #345, #346 and #347 (`session/HANDOFF_LOG.md` lines 1689, 1695 and 1701). It is the code lane's label, not a claim about ruling 64's class (A4).
- **7021's INCOMPLETE ground.** No text states or implies a local Linux verdict or a complete prep. Over the nine texts and the manifest, `grep -c -i linux` gives 0 each, "complete" or "incomplete" 0 each, `V.6` 0 each. The final maker's carried report keeps its INCOMPLETE line, as written.

## 6. The population, measured (mandate 7)

- **Method.** `grep -l -i -E "engine-followup|engine follow-up|LANDING-FOLLOWUP-1|b4dd29bd6|a3a81404f|7390939a7|6761b489e|834255204|0710f36ce"` over every unit folder's BRIEF.md, FINAL.md and REPORT.md in `<W>` (1,812 four-digit unit folders; the shell glob also listed a few file names beginning with a digit, which hold no such report). Then I read each match's first line and context, and listed every unit registered since 7033 by its REGISTRATION.json.
- **On this unit: 13 reports.** Makers 6593, 6596 and 7008; prep maker 7021; prechecks 7002 and 7012; doors 7003, 7004, 7013 and 7014; banner doors 7030 and 7033; and this report. The first twelve are saved in REC, each byte-equal to its FINAL.md under the save header, and each is carried (nine), held and named (two), or the final maker (one). Root's twelve saves equal mine, and this report makes thirteen once root saves it and names it as the signing door. None of these folders holds a RETIRED file.
- **CI reviews: none.** `gh pr list --repo librationhq/platform --state all --search "head:claude/engine-followup" --json number,headRefName,state` gives `[]`, `exit=0`.
- **Exclusions, each judged.**
  - The units 7030 judged still hold: engine-followup-2's 7015, 7016, 7018, 7019, 7022 and 7029; rulings-record-a42's 7017, 7020, 7024, 7025 and 7028; LANDING-ENGINE's 6516, 6519, 6523, 6524, 6531, 6532 and 6557; K1's 6591, 6595, 6599 and 7000; NA-1's 7001; EM-1+J6's 7023 (each brief's first line read).
  - The units 7033 judged (its A5) still hold: 7031 does not match; 7032 matches only through engine-followup-2's cite; 7034 and 7036 match only through a line on this unit's provisional entry 40; 7035 is the precheck of LANDING-FOLLOWUP-2's cure round, stacked on this unit's head `7390939a7`.
  - Registered since 7033 (18:02:58Z), in both number blocks: 7034, 7035, 7036 (above); 7037 (18:34:16Z), the precheck of rulings-record-a42, matching only through a line on engine-followup-2's cite; 7626 (18:13:59Z), a w-j3-unavailable-r4 maker, not matching; 7627 (18:59:53Z), a proof-tenant-checkpoint maker, matching only through a line on this unit's entry 40; and this report. Each other is another item, rightly excluded.
- **The texts' counts equal mine.** Each is over the reports saved and named as of the landing commit, with this signing report included where the code lane counts it:
  - "7 door reports carried, of the 9 door reports on this unit, 2 ending REFUSED and 5 ending SAFE": section 2; this report is one of the 9, the 7 and the 5;
  - "9 reports, 6 door and 3 maker or investigator, of the unit's other 11": the 13 less this report and the final maker's;
  - "Of the unit's other 11 reports, 9 follow in the records lane and 2 named in the landing message are not carried": the same 11;
  - "in 2 pull requests after this one … part 1, 8 files (5 door, 3 maker or investigator: …); part 2, 1 file (1 door, 0 maker or investigator)": section 5;
  - "5 reports" (part 1 doors: 7003, 7004, 7013, 7014, 7030), "3 reports" (part 1 makers: 6593, 6596, 7008) and "1 report" (part 2: 7033);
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
  - "it quotes no word of a held report"; "the code message and each records message" and "on every route" (four routes witnessed);
  - the door, record, part, file and row counts of sections 5 and 6;
  - "Each carried file is the hand's saved bytes", "No carried record contains the home path of the account" and "each named in the landing message with the hand's reason";
  - "every ruling it cites with its line and every refusal in its door's own words".
- **Held as worded, in the manifest's typed fields and comments.**
  - "Every save opens with the line …" (twelve of twelve); "the two it holds" and "each with its own reason";
  - the lane comment's clauses (section 1); "added this one file … and changed nothing else" (four prep commits);
  - "each is a missing witness on code the door found right today, and none blocks"; "each entry of that list admits exactly one call today, as the door measured"; "the door measured each clause true"; "no manifest names a file outside the four prefixes, as the door measured": each as its door wrote;
  - "each now says the id is checked before the decision's route reads its report": the docstring and the comment at the tip, and the register's span once.
- **Held only under a reading the same text gives** (main's forms, already landed three times):
  - "of the 9 door reports on this unit, 2 ending REFUSED and 5 ending SAFE", where the split is of the 7 carried, as its sum and the banner's form say (A6);
  - "part 1, 8 files (…)", whose parenthesis says what the eight are (A6);
  - the counts "on this unit", which are as of the landing commit (A6);
  - "never here" in the lane comment, read by its paragraph's subject (A2);
  - "it changes no landed manifest, no landed record", where "record" is an evidence record; the register is appended to, as the same message says.
- **Failed as worded:** none.

## 8. The carried reports and the guard (mandate 9)

- **The ten carried reports** (the lane's nine and the final maker's), measured after carry with the engine's `carry.report`, `carry.carried_bytes` and `carry.guard` from `<E>`'s clone. The guard ran over my merged tree in `<S>`; it applies the tree's person-data guard with the trailer address removed, the receipt and digest-claim shapes, and the account-name check.
  - Substitutions: 0 each. Carried bytes and sha256: equal to the README rows (section 2). Guard: `guard pass` for all ten.
  - A line scan for the account's home path, its dash-encoded spelling, a leading-tilde path, the account name, a home-rooted absolute path, a temporary path, and the names of the reviews folder, the campaign folder, the ceremony folder, the hand's worktree and the scratch folder gives 0 lines in each.
  - Two maker reports, 6593 and 6596, name the worktrees folder in relative form (5 and 6 lines), and eight of the ten write `W/<unit>` abbreviations (from 5 lines in 7021's to 34 in 7013's; none in 7030's or 7033's). Rule E2-P (DECISIONS.md, 2026-10-27T12:54Z) makes an absolute path into the home or a private folder a private reference; none of these is absolute or carries a home prefix, tilde or the account name, so none is one (A9).
- **7033's report, new to the lane:** 0 substitutions, 58,503 carried bytes `fefcb7c257eb41cc`, `guard pass`, 0 lines on every pattern, no at-sign. Its one match on my ceremony-folder pattern is a mention of that pattern in a sentence about a scan, not a path.
  - **Its placeholder words.** 7033's body names the engine's placeholders (`__SIGNING_NAME__` and the rest) as words. On main, `run` regenerates the texts from `carry.lanes(c)` with the real signing report (`__main__.py:71`, `:80`) and never rewrites a carried file: `carry.carried_bytes` returns the report's own body, redacted only of the home path, `carry.put` writes exactly that and re-reads it (carry.py:253-277), and no engine code substitutes a placeholder string in a carried file (`grep -n "__SIGNING"` over `tools/landing/*.py` finds them only in `carry.PLACEHOLDER`). The placeholder refusal (write.py:92-93) searches `banner + ent`, the banner and the log entry only. 7033 ends SAFE with no B heading, so it has no banner block, and its heading, quoted in the land message, holds no placeholder. Neither mechanism can alter or refuse its carried bytes.
- **The two held prechecks.** Guard pass. Tilde lines 8 (7002) and 3 (7012); their home-rooted-shaped matches are scan labels (section 2). NEW 0 each (section 3). Each reason is true as worded.
- **The nine texts, the manifest and the register lines.** The same guard (`guard pass` for all twelve) and the same scan, also for the reviews-folder and ceremony-folder abbreviations: 0 lines on every pattern. The land message holds two at-sign lines: the trailer's address, and the quoted heading of 7014's A1, which names the at-sign character itself. `<HOME>` appears in the READMEs and the register lines only as the literal token in sentences about it.

## 9. The prep commits (mandate 10)

- `git diff --name-only 7390939a7 0710f36ce` gives `tools/landing/manifests/landing-followup-1.toml` only (rule R1), so the tree is otherwise the READY head's.
- `archmap --check` at the tip gives `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `tip exit=0`.
- The four prep messages are each in their own words: a subject, then one paragraph on what the commit changes and why. Each carries the two trailers. `6761b489e` (7021) carries `Co-Authored-By: Claude Opus 5.5` and the earlier session `…session_01BemyGKSXVWXtkBLkSTAej5`, which register.py's trailer held when 7021 was briefed; `5054bec4d`, `834255204` and `0710f36ce` (root) carry `Co-Authored-By: Claude Opus 5.5` and `…session_01RY4PqMGdXLPUnMFHHEmPek`. `0710f36ce`'s message records its reason, 7033's A12 and the re-dry, as root's 00:18 IST entry does.
- No message holds a T1 row (section 3).

## 10. This report and its door (mandates 11 and 12)

This file's frozen bytes have their own screen result line, guard result and private-reference scan, recorded in COMPLETION.json: the instrument and command of section 3 with this file as `--textfile`, and `carry.guard` over its save form (the one-line header, one empty line, then these bytes). Its first line holds no at-sign, double quotation mark, backtick or path, and no `DOOR NNNN` form the engine would read as an agent. It names the PACKAGE line once, at a line's start, and the final maker's file. No line of it opens a bold B heading, so `carry.report` finds none and the code-lane line for it ends at SAFE. It names no home path and no path into the reviews folder, root's ceremony folder or the temporary directory, and it quotes no ruling text and no word of a held report. I am a fresh door: none of the excluded units, and no RETIRED file in my folder.

## 11. The host's date at my start and finish

- At my start, `date` read `Sun Nov  1 00:26:33 IST 2026` (18:56:33Z).
- At my finish, `date` read `Sun Nov  1 01:01:28 IST 2026` (19:31:28Z), before I froze this file.
- The local date read 2026-11-01, the stamp's date, at both readings. `run` on this host can use this package only until 2026-11-01T18:30Z.

## Slips, disclosed

- **Commands before my start file.** Before the start file I ran the sha256 check of the brief that my task requires, then one command that listed my folder and ran `date`, 5 seconds before the start file was written. Nothing was written. My clock runs from the start file.
- **`cd` in a command chain, once.** My first engine import ran as `cd <S> && python3 …`. It changed nothing; every later command used absolute paths and no `cd`.
- **zsh's `=` expansion.** One `echo ====` separator failed, so a read of ruling 64's lines stopped there; I re-ran it with a quoted separator. Nothing was written.
- **A complexity-limited `grep -o`.** One context grep over the later units printed nothing; I re-did it in Python.
- **A first catalogue count of mine was wrong.** My first script read a witness cell as naming a test only in backticks and printed 45 unwitnessed rows; the map's own rule counts a subTest row (`inputs A8`) and a test named in words. Re-counted by the cells that open with "—", it gives the map's 25. The first count is not used.
- **A foreground `sleep` was refused** by the harness; I polled the background screen instead.
- **The held prechecks.** To class their path matches I printed only counts and classes (first folder, token length, whether the account name occurs), never a matched string. To judge their decisions rows I read their advisory headings on my own terminal; none is quoted here.
- **A commit author's name on my terminal.** One read-only `git log` of the four prep commits used a format that prints each commit's author name, so a person's name reached my terminal. It is written nowhere, and no later command printed it.
- **Pipes.** Several read-only outputs went through `head`, `cut`, `grep`, `sed` or `tr`, which hide an exit status. Where an exit status mattered (the archives, every screen, archmap, ls-remote, gh), I printed it directly.
- **Writes.** I wrote only in `<S>` and in my unit folder (STARTED, `r241_lead.py`, FINAL.md, COMPLETION.json, INDEX.json). At 19:30:19Z, a `find -newer` of my start file over `<E>` (the clone's `.git` and the walls pruned) and over the hand's REC folder printed nothing.

## BLOCKING

**None.**

## Advisory

- **A1. 7014's A5 row says "routed by the hand", and root's 04:49Z ruling names only 7013's A7** (7030's A1 and 7033's A1, still open).
  - The row states its own basis, "with the ordinary door's A7"; the two are one defect in `write.append_entry`, with one cure.
  - Root may record 7014's A5 by name beside 7013's A7. It hides no falsehood in this package.
- **A2. The lane comment's "never here" (manifest :23) is true of its paragraph's subject, the lane** (7033's A2).
  - It stays true with 7033 in the lane: 7033 is not this landing's signing door, and the next sentence names the earlier packages' doors as lane rows. Read as "never in this file", it would be false of :104.
  - A later manifest could say "never in the lane".
- **A3. No generated text says that 7003's B1 or 7030's B1 and B2 were cured** (door 7000's A5 form; 7030's A2; 7033's A3).
  - The cures are on record in carried reports: door 7013's for 7003's B1 (records part 1) and door 7033's for 7030's B1 and B2 (records part 2, its section 1).
  - 7030's B2 heading, about "the land message's last line", sits inside a message whose last line differs; it reads as a carried refusal of an earlier package.
  - A row type for a carried refusal and its cure belongs to an engine follow-up.
- **A4. The log heading's "product landing" is main's engine's code-lane label** (texts.py:548; tip :614), on all three of main's engine landings. Not a falsehood of this package.
- **A5. "Round" names two counts in these texts, and the texts never say which.**
  - For prechecks and doors it is the maker round of the head they read (7003 and 7004 round 2, 7013 and 7014 round 3); for banner doors it is the package (7030 "its first read", 7033 round 3, this report round 4), all from root's file names, which the engine reads (`carry.door_of`).
  - No round is false: 7033's "round 3" is true of the third package and of round 3's code, and its heading's "round-2 reading" is its own count, beside "third dry package"; my "round 4" sits beside my heading's "fourth dry package". The README rows carry the round without the heading.
  - Cure, if root wants one, for an engine follow-up or the naming: print a banner door's round as its package ("package 4"), or save banner doors under a package tag the engine reads as such.
- **A6. Main's count forms** (door 7000's A3; 7030's A4 and A5; 7033's A6).
  - "7 door reports carried, of the 9 door reports on this unit, 2 ending REFUSED and 5 ending SAFE": the split is of the 7 carried; of the 9, seven end SAFE, the held 7002 and 7012 included. The banner's form ("read it: 2 … and 5 …") and the tip's engine ("of the carried, …") say it plainly.
  - "part 1, 8 files (5 door, 3 maker or investigator: …)" counts the part's reports; that pull request also adds its two `README-records-1.md` files.
  - The counts are as of the landing commit. The CI door's review of the code pull request will be a door report on this unit written after these texts; main's engine does not say so in this package's words, and the tip's `LATER` does.
- **A7. The engine's gloss for rule 36** (main's texts.py) is narrower than the rule. Every ruling this package cites is on main at its base, so no claim here is false.
- **A8. The behavioural claims rest on doors 7013 and 7014, on maker 7008's and prep maker 7021's recorded runs, and on the gate and CI.**
  - I read at diff and AST level and ran no test; no test run is required.
  - Root's 22:03 IST ruling records the Linux leg of 7021's witness 3 as not established locally, with CI's Linux run on the landing PR as that leg. No text claims otherwise.
- **A9. Carried reports write relative working references.** 6593 and 6596 name the worktrees folder in relative form (11 lines in all, as 7030 and 7033 measured), and eight of the ten carried reports write `W/<unit>` abbreviations of the reviews folder (191 lines in all: 6593 25, 6596 26, 7003 31, 7004 19, 7008 22, 7013 34, 7014 29, 7021 5).
  - Rule E2-P, as worded, makes only an absolute path a private reference, and none of these is absolute or carries a home prefix, tilde or the account name.
  - A reader on main cannot resolve them. If root reads E2-P as covering relative references into the private folders, that is a new ruling and would move these reports, not a finding against this package.
- **A10. The basis statement is the hand's summary of ruling 64** (7030's and 7033's A10). This landing meets the ruling's form: the bypass doors 7004 and 7014 answered 64(b) in writing.
- **A11. The texts were generated by main's engine, the engine before this unit** (7030's and 7033's A11).
  - The `what_it_does_not_do` bullet says so. This package therefore still carries main's labels ("What it does not do, as the code names it", the banner's "IN THE UNIT'S OWN WORDS", "AS THE CODE NAMES IT" and bare "THE CHECKER MOVES.") and main's README verdict fallback, the words the unit re-words.
  - After this unit merges, every other unit's package must be dried again on the new engine.
- **A12. 7033's SAFE is counted among the five SAFE, and its package will not run.**
  - Its heading, quoted at land-msg.txt:48, says it read the third dry package; the README's rule ties each verdict to what its heading says it read; only the manifest comment (:24-25) says the date's turn stood that package down.
  - No sentence is false. A reader of README-records-2-doors.md's row alone sees "3 | SAFE" and must open the file to learn what it covered.
- **A13. The comment's K1 precedent (manifest :26) is a refused door,** and 7033 signed SAFE.
  - The comparison holds for the act of naming an earlier package's banner door in the lane, which is all it claims. K1 has no SAFE precedent.
- **A14. For root, on the clock.** The stamp is dated 2026-11-01 and the host's local date stayed 2026-11-01 through my run. `run` refuses once the local date turns, at 2026-11-01T18:30Z, and a new dry writes a new PACKAGE line that this report does not quote (`__main__.py:113-114`, `:123-124`). Root must also add `[records].signing_door` naming this report's save before `run`; `run` refuses without it (`__main__.py:119-121`).
- **A15. A carried claim in 7033's report is imprecise.** Its section 5 says the first appended register line is the span's one `## ` heading; the first of the 22 appended lines is empty and the heading is the second. No text of this package says otherwise, and the texts' "22 lines" counts the empty line.

## Could not verify

- I did not run `check`, `dry` or `run`. I reproduced read-only the package digest, the manifest digest and its signing-door drop, the register number, the carried bytes and README rows, the split's part estimates, the anchors, the numstat, archmap and the screens.
- The code PR's 252,205-byte diff is root's console figure; I did not rebuild the code lane and write to measure it.
- That each catalogue witness refuses on the check it names, and every behavioural claim of the `[substance]` fields: I read them and ran no test.
- That root runs `run` in session `session_01RY4PqMGdXLPUnMFHHEmPek` on Claude Opus 5.5. The record holds both today and cannot hold a future act; if either changes, the manifest changes and `run` refuses a manifest that moved since the dry.
- That root's `run` carries this report's saved bytes unchanged, fills the placeholders with this report's name, agent 7038, round 4 and heading, and that the real texts then pass the engine's guards; `run` fails closed if they do not.
- The records parts' own messages, log entries and generation dates are written at `records`, after the code landing, and are not in this package.

SAFE
