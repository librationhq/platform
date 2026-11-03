*Saved verbatim from the report of door 7059 on EM-1-J6; nothing below this line is added or removed.*

#7059 DOOR-EM-1-J6-banner: the signing door's reading of EM-1-J6's second dry package against the record

PACKAGE 3679aefd862be526

Worker 7059, a door of the banner vantage, fresh. I made no part of EM-1, J6 or their cure layers, and judged none of them; I am none of the units the brief excludes (6340 to 6584 and 7023, and every earlier-lineage worker), and my folder holds no RETIRED file. The final maker's report, the claim I read, is `M-EM-1-J6-prep-7023-report.md` (48,544 bytes, sha256 `bea52fae71e3412f44ae357105264d7f8e047c5c5cdbc3c0ba12e0d74b22c3f1`). My start file records 2026-11-02T21:18:07Z, so my mandatory stop is 2026-11-03T00:18:07Z. Every time below is UTC, read from the system clock, unless it says IST.

**The host's date at my start.** `date` at 21:18:04Z read `Tue Nov  3 02:48:04 IST 2026`. The stamp is dated 2026-11-03, so `run` on this host can use this package only until the local date turns, at 2026-11-03T18:30Z. My date at finish is in section 11.

**Verdict in one line.** Every figure, digest, count and screen I re-derived matches root's package, and no text screens a NEW ruling-241 row; but four findings show text that enters main with this package false as worded (B1 to B4, under BLOCKING), each curable in one manifest-only commit under rule R1, then check, dry and a fresh signing door.

Notation. `<H>` is the hand's checkout, `<E>` root's ceremony folder for this unit (its clone of main, its dry output and its round-0 comparison copies), `<W>` the reviews folder and `<S>` my scratch folder; each is named in words only. Everything I did in `<H>` and `<E>` was read-only. I imported the engine from `<E>`'s clone with `python3 -I -B` and `PYTHONDONTWRITEBYTECODE=1`, the clone first on `sys.path`, from scripts in `<S>`, with a working directory outside `<E>`. The ruling-241 instrument is worker 6509's `r241_6509.py`, sha256 `52c7294d196ffd55ebe27cd0103b9a31357568ffa8d0d84bafdd2d1e46233ee2`, the sha the brief gives. I ran it as `python3 -I -u r241_6509.py <H> 86e19764e54b576631bb93563c4521d0449cab94 --textfile <file> --json <S>/...`, and also a copy in `<S>` whose only change is M set to `9a23214bf92080d00cc8b82f12d960c43ad2950f` (sha256 `4f78d078b433405fd2e5163279a8c91fa4680f2e326961f6f11373f12397c888`; `diff` shows one changed line, line 13). In each result line below I cut only the trailing peak-RSS and seconds fields.

## 0. The package is root's (mandate 1)

| item | measured | command, then result |
|---|---|---|
| tips on origin | prep `86e19764e54b576631bb93563c4521d0449cab94`, main `9a23214bf92080d00cc8b82f12d960c43ad2950f`, `claude/em1-j6-r241-6572` `ce5dbacc9c72d94ba818e30720df6f16c718473c`, `claude/em1-recut-5072` `dc0adf8eecd750d7a91ca51b7dcd2d1c791fd8b2` | `git ls-remote origin` of the four refs in `<E>`'s clone printed those four lines, `exit=0` |
| the clone | main, clean | `git rev-parse HEAD` gives `9a23214bf92080d00cc8b82f12d960c43ad2950f`; `git --no-optional-locks status --porcelain \| wc -l` gives `0` |
| the commits | 13 over `7d9185ace`, 0 merges; merge base with main `7d9185acef112b0da5b3123350f9de6e9428066c` | `git rev-list --count 7d9185ace..86e19764e` gives `13`, with `--merges` `0`; every commit has one parent; `git merge-base 9a23214bf 86e19764e` |
| DRY-STAMP | sha256 `8c04d6dda5addf504378f7e65f49d494ef0ad6e4d53712e2e101499b4356c202`; date 2026-11-03, base `9a23214bf`, tip `86e19764e`, final maker `bea52fae…`, manifest `ff2614a9…`, package `3679aefd862be526`, eight texts | `shasum -a 256`; the stamp read as JSON |
| the eight texts | each text's sha256 equals its stamp entry: land-msg.txt `b120b3c9…`, banner.txt `e449fbc6…`, log-entry.txt `5b6451b6…`, README-doors.md `e277e4ae…`, README-makers.md `6c176e21…`, README-records-1-doors.md `ed4ce74c…`, README-records-1-makers.md `46948f60…`, banner-wrapped.txt `a2109e78…` | read-only import: `texts match stamp: True 8` |
| the package | the engine's own `package_digest` (`__main__.py:36-37`) over the eight texts gives the stamp's | `package: 3679aefd862be526 stamp: 3679aefd862be526` |
| the land message's two copies | `out/land-msg.txt` and `out/dry/land-msg.txt` both sha256 `b120b3c9d58cb1780e163e9bc8251bffcda00b466c2aae1b0f90e70e2ecc27c5` | `shasum -a 256` on both |
| the manifest copy | 753 lines, 35,223 bytes, sha256 `dc46c6e445b3aabe9794fdf59ce49ae9110efe908499949719e58b52bcec9dcb`; byte-equal to the tip's blob; its lines 1-86 byte-equal to round 0's copy (sha256 `9b52283d…`, itself byte-equal to the `64e476e8f` blob) | `wc -lc`; `cmp` against `git show 86e19764e:tools/landing/manifests/em-1-j6.toml` gives `cmp=0`; `head -86` of both copies, `cmp=0`; round 0's copy against the `64e476e8f` blob, `cmp=0` |
| the manifest field | `manifest.load` then `manifest.digest` gives the stamp's; with a `[records].signing_door` row added, unchanged | `manifest digest: ff2614a97604dc795ff3337dd4abbea13cd5c96a7fea702d996d444ff3945689 True`; `with signing_door equal: True`. Main's `manifest.digest` is at `manifest.py:161`, its docstring at :162-166 names the drop, the pop itself at :170 |
| final_maker | the REC save's sha256 equals the stamp's | `final maker sha: bea52fae71e3412f44ae357105264d7f8e047c5c5cdbc3c0ba12e0d74b22c3f1 True 48544` |
| the manifest's rows | 8 lane, 18 not_carried, 71 decisions, 20 cites | `manifest.load`: `rows: lane 8 not_carried 18 decisions 71 cites 20` |
| root's consoles (private paths masked when read) | check: final maker, tip and `register entry 41 is next`. dry: the three resolved files with their rules; `120 banner lines + 1 blank at fix_plan.md line 19`, longest 78; the entry after the log's line 1711; the code PR 479,246 bytes against the 650,000-byte threshold (cap 800,000), under it; `The records lane: 8 reports in 1 part(s)` | read, not re-run. Main's log has 1,711 lines (`git show 9a23214bf:session/HANDOFF_LOG.md \| wc -l`). The 479,246 I did not recompute (section 13) |

## 1. What changed since round 0, and nothing else (mandate 2)

**The cure commit.** `git diff --stat 64e476e8f 86e19764e` gives `1 file changed, 3 insertions(+), 3 deletions(-)`; `git diff --name-only ce5dbacc9 86e19764e` gives only `tools/landing/manifests/em-1-j6.toml` (rule R1), so the tree is otherwise the doored head's. I read every hunk of `git diff 64e476e8f 86e19764e`; there are two: the hunk at old and new line 87 (7 lines each) rewrites line 90, `[unit].title`; the hunk at old and new line 129 (8 lines each) rewrites lines 132-133, `[basis].session` and `[basis].co_author`. No other byte changed; lines 1-86 are byte-equal to round 0's (section 0).

**The text diff, word by word** (difflib over whitespace-split words, each text of round 0's folder against `out`). Every changed word is one the cure, the new tip, the thirteenth commit, the two attribution values or the new manifest digest explains:
- land-msg.txt, 11 runs (151 lines both): the title's five runs (line 1); the tip's full sha (:20) and short sha (:22); 12 to 13 twice (:20, the commit count and the trailer count); the session link and the model (:150-151).
- banner.txt, 8 runs: the title's five, upper-cased; the short sha twice; 12 to 13.
- log-entry.txt, 6 runs: the title's five; the short sha with 13.
- README-doors.md and README-makers.md, 6 runs each: the title's five; the manifest digest `c57bd02f…` to `ff2614a9…`.
- README-records-1-doors.md and README-records-1-makers.md, 5 runs each: the title's five.
- banner-wrapped.txt, 72 runs: the banner's changes and the re-wrap after them (121 to 122 split lines, 119 to 120 prefixed). Stripped of its prefixes and joined, the wrapped banner's words equal the banner's but one, in both packages: 18 opens a line and is written as the word eighteen.

**The new title, word by word, against the tip's code.**
- "a texted distress card ends": `record_contact_attempt` (`triage/release.py`) accepts a card whose every report is `member_sms` (`sms_only`), moves `engaged` to `contact_attempted`, and `confirm_handoff`, which still refuses below `contact_attempted`, then closes it. Before the unit no route moved such a card's overlay: the machine half refuses every non-web report (its own docstring, and the comments the stack struck through in the handoff module).
- "only under a named operator's record of the attempt to reach its sender": the act refuses an actor with no visible character and a reason with none, and its one product route, `POST /cards/{card_id}/contact-attempted` (`api/console_api.py`), binds `require_operator` and passes `operator.handle` as the actor; the payload seals `variant: human_recorded`, `by` and `reason`. No other route moves a texted card to `contact_attempted`. True.
- "a web report whose page never showed that it rendered": `web_unrendered` and pass 1c's `_UNRENDERED_ENGAGED` take a card holding a `member_web` report with no `redirect.contact_attempted` or `member_web` `redirect.deflection_sealed` staged. True.
- "keeps an owner until the card ends": past `UNRENDERED_MINUTES` (2, PS-108) pass 1c records the card `manual_required`, pass 5 pages the on-call contact where one is set, a human's attempt on a card no beat found is taken by pass 1 (`contact_attempted`, no episode), a late render moves the overlay and the confirmation still closes the episode, and `escalation.py`'s new clock opens a task when a claimed owner lets the cadence pass. True as a summary (A1 on what "keeps" compresses).
- In all eight texts, the banner's upper-cased line and the wrapped banner joined included, the title screens NEW 0 (section 3).

**archmap.** In a `git archive` export of the tip and of my merged tree (walls excluded by pathspec), `python3 -I -B tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `tip archmap exit=0` and `merged archmap exit=0`.

**The two prep messages.** `64e476e8f` (7023) is a subject and one paragraph on the file it adds; `86e19764e` (root) is a subject and one paragraph giving its reason (the lead's screen, the title re-worded in the hand's words, the session and model copied from another unit's manifest, manifest-only under rule R1). Each is in its writer's own words and ends with `Co-Authored-By: Claude Opus 5.5` and a `Claude-Session` line. Neither message holds a home path, a tilde path, the account name or an e-mail shape other than the trailer address (section 8).

**The 27 saves.** In `<H>`'s REC folder, 27 files match `*-EM-1-J6-*`. Each is a one-line header of the form the manifest's comment gives (103 bytes with its newline for a door, 104 for a maker), naming its role and its unit's number, then one empty line, then its unit's FINAL.md byte for byte, and equal to no other file of that folder; each is byte-equal to the file of the same name in unit 7023's saves folder (`all ok True`). Every lane pin equals its save's sha256, and every typed `last` equals the report's last line (section 2's table).

## 2. Every sentence against its source (mandate 3)

The generated sentences are main's engine's at `9a23214bf`; the hand's (`[substance]`, the title, the basis statement, the cites' `what`) I read against `git diff 7d9185ace 86e19764e`, my merged tree and the cited lines on main.

### The numbers (land-msg.txt:20-31, the banner's THE NUMBERS and A MERGED STATE, the log entry)

| claim | measured | command, then result |
|---|---|---|
| 13 commits over `7d9185ace`, none a merge; 13 carry a Co-Authored-By trailer naming Claude Opus 5.5 | 13 and 0; the engine's own `facts.facts` gives `{'Claude Opus 5.5': 13}`; no commit carries a Landing-Basis trailer | `commits 13 merges 0 coauthors {'Claude Opus 5.5': 13}`; `git log -1 --format=%B` per commit |
| 18 files (1 added, 17 modified), +4,622 −60, and each file's figures | equal, file for file, the manifest added at +753 | `git diff --shortstat --no-renames 7d9185ace 86e19764e` gives `18 files changed, 4622 insertions(+), 60 deletions(-)`; `facts.facts`: `split {'A': 1, 'M': 17, 'D': 0}` and the eighteen rows the message lists |
| 14 files at the tip's blob, 1 clean line-for-line merge (the map), 3 resolved | main moved 47 files since the base in four first-parent landings (#345 to #348); the files on both sides are `ARCHITECTURE_MAP.md`, `exchange/CHECKER_CHANGES.md` and `tools/stranger_sources.json`; `exchange/PROVISIONAL_SETTINGS.md` is unchanged on main; 18 − 3 − 1 = 14 | `git log --oneline --first-parent 7d9185ace..9a23214bf`; `comm -12` of the two name lists; `cmp` of the settings file at base and main, `cmp=0` |
| the register: 862 lines appended, none dropped; the settings file: 16 | the base's register is a byte prefix of the tip's and of main's; 862 lines, 142,985 bytes appended; their four open `## ` headings are 32a, 32b, 32c and 32 (25 more `## ` lines sit inside fenced listings); the settings file's base is a prefix of the tip's, 16 lines appended, adding PS-108 only | `base prefix of tip True base prefix of main True`; `appended lines 862 bytes 142985`; a fence-aware heading list; `settings base prefix of tip True appended lines 16` |
| one conflict hunk in the register; the map and the contract clean | three-way `git merge-file` in `<S>` of base, main and tip: register `conflicts=1 markers=1`, map `conflicts=0`, contract `conflicts=0`, settings `conflicts=0` | `git merge-file -q` per file |
| entry 41, after 32 (HARDENER-1 #327) … 40 (LANDING-FOLLOWUP-1 #348) | the engine's own `facts.register_number` | `register_number: 41 [(32, 'HARDENER-1 #327'), (33, 'AC-10 #332'), (34, 'STAGING-1 #334'), (35, 'MB-1 #336'), (36, '#339'), (37, 'LANDING-ENGINE #345'), (38, 'LIVING-LOOP-CLOCK #346'), (39, 'K1-NATIVE-REFUSAL #347'), (40, 'LANDING-FOLLOWUP-1 #348')]` |
| no migration; 0133 stays main's last | the unit touches no path under `db/migrations` | `migrations touched []`; `main_last_mig ('0133_native_refusal_reaches_triage.sql', 'K1-NATIVE-REFUSAL #347')` |
| ENABLE ALWAYS 112, RLS 64 | over the merged corpus (main's 133 migrations, the unit adding none), each stripped by the tree's `packages/spine/tests/sqltext.strip_comments`, counted with the test's own patterns (`test_migrations.py:1968` and :1974) | `migrations 133 last 0133_native_refusal_reaches_triage.sql`, `ALWAYS 112`, `RLS 64`; `main_always 112` |
| 14 bound files, 1 touched; no sealed path; no ledger row | `bound 14 bound_touched ['packages/spine/tests/test_journey_1_member_reports.py']`; `SEALED count 12 touched []`; `ledger False`; `contract True` | `facts.facts`; `tools/session.py`'s `SEALED` |
| what the other side moved in the contract | main moved only `packages/spine/tests/test_living_loop.py`'s digest, the tip only journey one's; no top-level key moved; my merged contract takes each key from the side that moved it | `main moved: ['packages/spine/tests/test_living_loop.py']`, `tip moved: ['packages/spine/tests/test_journey_1_member_reports.py']`, `merged files == ... True 14` |
| 22 `def test_` (22 of the module's 33); 18 `it(` or `test(` calls (of 43 calls and 2 `.each` tables) | the engine's own `facts.witnesses` | `[('packages/spine/tests/test_overlay_release.py', 22, 33), ('web/src/console/Holds.test.tsx', 18, 43, 0, 2)]` |

The merged tree I built in `<S>` is main's export (walls excluded), the fourteen branch-side files copied from the tip's export, the map and the contract from `git merge-file`, the settings file at the tip's bytes, and the register as main's whole file, then the unit's 862 lines, then the engine's landing note numbering entry 41; it is a scratch git repository so that the engine's `carry.identifiers` can list its code.

**The merge note** (`[substance].merge_note`, land-msg.txt:29), clause by clause: main since the base is the engine (#345), the living loop's clock cure (#346), the native-refusal change (#347) and the follow-up (#348), which is now merged; three files change on both sides; the register's one conflict hunk; the map merges clean and regenerates byte-equal; the contract merges clean key by key, main having moved only the living loop's digest and the unit only journey one's; the settings file changes on this side alone and its manifest row is `register-append`; after the merge the settings file's rows run PS-101 to PS-105 and PS-108, and the landing plan (`<W>`'s train plan, its RP-1 and web-cure rows) keeps PS-106 and PS-107 for two later units. True as worded.

### The law (land-msg.txt:33-58, the Landing-Basis line, the log entry's basis)

I read each cited line on main with `git show 9a23214bf:exchange/<file> | sed -n '<line>p'`: the twenty in `[unit].rulings` (126 at RULINGS_2026-09-30.md:37, 246 at RULINGS_2026-10-11.md:49, 64 and 89 at RULINGS_2026-09-24.md:78 and :989, 123 at RULINGS_2026-09-30.md:15, 235 and 241 at RULINGS_2026-10-11.md:5 and :29, 72 at RULINGS_2026-09-24.md:425, 209, 189, 147 and 144 at RULINGS_2026-09-30.md:490, :428, :174 and :154, 267 and 259 at RULINGS_2026-10-13.md:27 and :7, 236 and 252 at RULINGS_2026-10-11.md:9 and :73, and 279, 286, 287 and 292 at RULINGS_2026-10-14.md:9, :31, :33 and :47), the engine's 13, 278 and 290 (RULINGS_2026-09-12.md:262; RULINGS_2026-10-14.md:7 and :43), and rules 36 and 38 (STANDING_AUTHORITY.md:143 and :158). Each line opens the ruling or rule it is cited for. No rulings file and `STANDING_AUTHORITY.md` changed between `7d9185ace` and `9a23214bf` (`git diff --stat` prints nothing), so "on main at this landing's base" holds. I quote none of them. Each `what` is true of what it glosses but one: ruling 144's (B2).

### The doors (land-msg.txt:60-66, the banner's THE DOORS, the log entry)

- **"6 door reports carried, of the 20 door reports the hand saved and this manifest names as of this commit … of the carried, 1 ending REFUSED and 5 ending SAFE."** The 20 are the 19 door saves and the signing placeholder; the carried 6 are 6442, 6480, 6568, 6583 and 6584 (records lane) and the signing report; REFUSED 6568, SAFE the other five. The count is true of the manifest's typed rows; whether "this manifest names" holds it beside the header comment is B4.
- The five held door reports named as ending REFUSED (6408, 6467, 6487, 6580, 6581) are exactly the held door saves whose last line is REFUSED; the other nine held doors end SAFE.
- Each quoted opening equals its report's first line under the save header, its leading `#` dropped, and 6568's B1 heading is quoted exactly in the message and the banner (`carry.report`: B headings 0, 0, 1, 0, 0 for 6442, 6480, 6568, 6583, 6584).

### The records: every named report's bytes and digest

Measured with main's `carry.report` and `carry.carried_bytes`. "carried" is the bytes and sha256 (16) that land; "—" means held.

| save | bytes | sha256 | subs | carried | last | placed |
|---|---|---|---|---|---|---|
| `M-EM-1-J6-prep-7023-report.md` | 48,544 | `bea52fae71e3412f44ae357105264d7f8e047c5c5cdbc3c0ba12e0d74b22c3f1` | 0 | 48,544 `bea52fae71e3412f` | not a verdict word | code lane, final maker |
| `M-EM-1-J6-em1-6340-report.md` | 27,869 | `caf61b2aa7c9e84c7164ca02dd1f667eb3d0da2f2c2acb21695341cb36d3663e` | 5 | 27,986 `435e42c9d646dcc5` | not a verdict word | records part 1 |
| `DOOR-EM-1-J6-em1-bypass-r2-6442.md` | 32,255 | `ff152be7c97b3cc632e8b1a2e58d4aae63c0542b5a274d515728b7ef6eb68cbd` | 3 | 32,400 `171c2eb798fcb165` | SAFE | records part 1 |
| `DOOR-EM-1-J6-j6-precheck-r2-6480.md` | 55,833 | `7403eaa7030a9f412881ed8c09eb4e5a96fba62afeab462dac4d02feebef4aa0` | 0 | 55,833 `7403eaa7030a9f41` | SAFE | records part 1 |
| `M-EM-1-J6-cure-6527-report.md` | 111,026 | `b57e8ccd6eb01c113d28e9d11c5f193cf313611f5bf3439648ca4f5fffa01d55` | 2 | 111,185 `90a65479997d3e8c` | not a verdict word | records part 1 |
| `DOOR-EM-1-J6-cure-precheck-6568.md` | 74,338 | `0f788bc71d372219917e9aa131ba48914c305c53274eb0bf909e930c0bc74fb7` | 0 | 74,338 `0f788bc71d372219` | REFUSED | records part 1 |
| `M-EM-1-J6-cure-r2-6572-report.md` | 88,420 | `13256e9885a311663f86d1a1da85b15d1ebab939ec193e070a5dc445f3dddb6c` | 3 | 88,565 `e4332a2f84e3830e` | not a verdict word | records part 1 |
| `DOOR-EM-1-J6-cure-ordinary-r2-6583.md` | 42,793 | `f0d360d5d3b69f0581ea56297717276262e986b404ec781d59c522389e0e0c71` | 0 | 42,793 `f0d360d5d3b69f05` | SAFE | records part 1 |
| `DOOR-EM-1-J6-cure-bypass-r2-6584.md` | 74,030 | `7ff6fad6fc10f4695187c73bb55b437a76062f1b1668e262f6aa0547ef1c6c45` | 0 | 74,030 `7ff6fad6fc10f469` | SAFE | records part 1 |
| `DOOR-EM-1-J6-em1-ordinary-6344.md` | 28,233 | `ffc5dd8a1b7167176ec4a226d75124e4da1c6c50921de30e2a5d37c40cd151c7` | — | — | SAFE | held |
| `DOOR-EM-1-J6-em1-bypass-6345.md` | 21,917 | `35aafb8ae17cd383d0617e4c0d09e559ab0bdf817411a09d1c7cafa9e1bff473` | — | — | SAFE | held |
| `M-EM-1-J6-em1-r2-6400-report.md` | 34,327 | `9f1dedf2a52a7c87f617aa730bdd603b947b52da31145fcdfafad1f1c312e755` | — | — | not a verdict word | held |
| `DOOR-EM-1-J6-em1-precheck-r2-6408.md` | 19,708 | `a5156ecd30dc95d283b12dfca79c46b1184c26076dcbd0f5665e2659ba28f1e0` | — | — | REFUSED | held |
| `DOOR-EM-1-J6-em1-precheck-r2-6437.md` | 18,563 | `14690372fd32ddee686f1dce850434a5636c55a93f01f410832751f3d7660af0` | — | — | SAFE | held |
| `DOOR-EM-1-J6-em1-ordinary-r2-6441.md` | 31,839 | `f9cde583c90bb28cde21463588f30129a4f7d94f11d157ca7b05a13c82da1541` | — | — | SAFE | held |
| `M-EM-1-J6-j6-6452-report.md` | 39,486 | `56c45aa88a99c92c96f113b016ea3c76db9b05c1046923017a3f82ca4a096b69` | — | — | not a verdict word | held |
| `DOOR-EM-1-J6-j6-precheck-6467.md` | 41,671 | `bc41405d9898b9f02b6dd1132d3cb1a5e76ad779f284c41dfe52b93dfafef4df` | — | — | REFUSED | held |
| `M-EM-1-J6-j6-r2-6474-report.md` | 62,022 | `41879b22020cd8b1bca77b66bafe0f5b4585aa6da8794a0193e0152e3614b1f8` | — | — | not a verdict word | held |
| `DOOR-EM-1-J6-j6-ordinary-r2-6487.md` | 61,968 | `68989341629b681526a8344ae405bfb36c69231a5e72fe0aa5a9f547264111ca` | — | — | REFUSED | held |
| `DOOR-EM-1-J6-j6-bypass-r2-6488.md` | 55,670 | `00e66b46681f086a6072a9643b9db2ba953e240a3f58009a947410cd0453a6ac` | — | — | SAFE | held |
| `M-EM-1-J6-j6-r3-6491-report.md` | 114,238 | `3f578d1890833ff586f1c27ad02ca7318b7d93f9352fa07e19a9c8d20f54dcce` | — | — | not a verdict word | held |
| `DOOR-EM-1-J6-j6-precheck-r3-6494.md` | 91,960 | `d694a3215e747893f01d119cfbb4fd1c51655536840846235cbb2bb98a376ca2` | — | — | SAFE | held |
| `DOOR-EM-1-J6-j6-ordinary-r3-6498.md` | 57,721 | `91e9dba8d058cbf843f59c57ffbc17d468b101daacc00504c058b0697527ad22` | — | — | SAFE | held |
| `DOOR-EM-1-J6-j6-bypass-r3-6499.md` | 65,198 | `a3fa3d2474f4ee026aba7b732ec54f6634df6150401e4e127edecad65ec9e89f` | — | — | SAFE | held |
| `DOOR-EM-1-J6-cure-precheck-r2-6575.md` | 74,441 | `c0ecccfc1bc8311829d0f72e20612f12e5b940ab9b0ed89111bc96f740050b89` | — | — | SAFE | held |
| `DOOR-EM-1-J6-cure-ordinary-r2-6580.md` | 6,347 | `a472f1a4a5d37a288985d13033b053e03475c6a4625a9d3e24b7d0f51cbe6218` | — | — | REFUSED | held |
| `DOOR-EM-1-J6-cure-bypass-r2-6581.md` | 8,105 | `ed451e34721eec457daff0c85101748d0ecf87bd6e6075d5e710e53977732524` | — | — | REFUSED | held |

- Lane totals: saves 506,564 bytes, carried 507,130; 4 reports with substitutions, 13 in all (6340 5, 6442 3, 6527 2, 6572 3). The final maker carries with 0, at 48,544.
- The README rows equal the carried files in bytes, sha256 (16), original sha256, round and verdict cell; I regenerated all four READMEs with main's `carry.readme` from the lane and each equals the dry's text (`regenerated equal: True` four times).

**Held reports, each with its reason, by class only** (section 8 has the method; no word of any is quoted). The reasons are the land message's, from the manifest's `why`:
- 6344 (NEW 6), 6345 (NEW 1), 6437 (NEW 3), 6441 (NEW 4), 6452 (NEW 3), 6467 (NEW 5), 6474 (NEW 2), 6488 (NEW 1), 6491 (NEW 4), 6498 (NEW 3), 6499 (NEW 2): each held for screen runs in a rulings file; true as worded.
- 6400: NEW 7, and one line writes a path into the session scratchpad under the system's temporary folder; true.
- 6408: NEW 4, and the tree's person-data guard returns the kind `phone` (value-free) once the trailer address is removed; true.
- 6487: NEW 1, true; its second clause, a receipt-shaped string that names nothing in the code, holds against main's code but not against the merged tree, whose guard passes it (A3).
- 6494: NEW 5, two lines with a leading-tilde path, and one line of the digest-claim shape; true.
- 6575: NEW 0 and guard pass; held for one line naming a placeholder path in the system's temporary folder; true as worded that it writes such a path (A4 on "a private location").
- 6580: its clock ran out with only the refs measured (its mandate table marks every item NOT DONE), BLOCKING None; true.
- 6581: its clock ran out with item 1(a) done in part at token level and every other item NOT DONE, BLOCKING None; the row's "with its review unfinished: it judged nothing" is rule CLOCK-OUT's class as root recorded it (DECISIONS, 2026-10-27T23:18Z); true (A5 on the header comment's neighbouring words).

### What it is, what it does not do, what does not change, the checker moves (the `[substance]` fields)

Read against the tip's code at diff level:
- `what_it_is`: every clause holds in the code (section 1's title reading covers the two acts; the route binds the seated operator; the act seals each attempt and only the first moves the overlay; pass 1c's batch is `LIMIT` bounded; the young card's refusal names its opening moment; `console/holds.py` serves `unrendered_minutes`; the census, the panel-sentence witness, journey one's witness and its contract digest, the export format's 7 added lines and the register follow; the overlay release test module adds its witnesses run end to end).
- `what_it_does_not_do`: no migration; the settings file gains PS-108 only; the capability ledger is untouched; `verifier/EXPORT_FORMAT.md` gains 7 lines and changes none (`+7 −0`), so its section title stands; the mixed-card width and the missing tenant-predicate witnesses are 6584's A1 and A2, as the bullet says.
- `what_does_not_change`: the confirm step's code is unchanged but for its refusal text and a comment; the schema is unchanged (no migration).
- `checker_moves`: each bullet names a change in the diff (the census, journey one and the contract, the SMS witness's leg, the holds witness, the panel-sentence exemption's reason, the register's four entries 32a, 32b, 32c and 32 under one provisional number).
The behavioural claims rest on doors 6583 and 6584, precheck 6575 and the makers' recorded runs; I ran no test (A10).

## 3. The ruling-241 screen (mandate 4)

Every run exited 0 (82 outputs, `exit=0` in each) and both variants of the instrument gave the same result line on every input (`variants differ on: []`). Corpus line, both variants: `corpus: rulings blobs 18 founder files 14 normalized chars 1389738 distinct windows 1314544`. Landed-text line: shipped `main landed text (brief): 1911 text blobs of 1931 non-walled names; corpus blobs left out 18; binary or non-UTF-8 left out 2`; the M-set copy `1947 text blobs of 1967 non-walled names`, the same left-outs. The lines below are the shipped instrument's.

| input | result line | NEW |
|---|---|---|
| land-msg.txt | `FAILING HITS: 16 \| by class: {'PRIOR': 16} \| T1 0 T2 16 \| messages 0` | 0 |
| banner.txt | `FAILING HITS: 10 \| by class: {'PRIOR': 10} \| T1 0 T2 10 \| messages 0` | 0 |
| banner-wrapped.txt | `FAILING HITS: 7 \| by class: {'PRIOR': 7} \| T1 0 T2 7 \| messages 0` | 0 |
| banner-wrapped, prefixes stripped, lines joined | `FAILING HITS: 10 \| by class: {'PRIOR': 10} \| T1 0 T2 10 \| messages 0` | 0 |
| log-entry.txt | `FAILING HITS: 7 \| by class: {'PRIOR': 7} \| T1 0 T2 7 \| messages 0` | 0 |
| README-doors.md | `FAILING HITS: 4 \| by class: {'PRIOR': 4} \| T1 0 T2 4 \| messages 0` | 0 |
| README-makers.md | `FAILING HITS: 1 \| by class: {'PRIOR': 1} \| T1 0 T2 1 \| messages 0` | 0 |
| README-records-1-doors.md | `FAILING HITS: 1 \| by class: {'PRIOR': 1} \| T1 0 T2 1 \| messages 0` | 0 |
| README-records-1-makers.md | `FAILING HITS: 1 \| by class: {'PRIOR': 1} \| T1 0 T2 1 \| messages 0` | 0 |
| the manifest copy | `FAILING HITS: 20 \| by class: {'PRIOR': 20} \| T1 0 T2 20 \| messages 0` | 0 |
| the manifest's 13 comment paragraphs, each joined | `FAILING HITS: 5 \| by class: {'PRIOR': 5} \| T1 0 T2 5 \| messages 0` | 0 |
| 6340's carried bytes | `FAILING HITS: 15 \| by class: {'PRIOR': 15} \| T1 0 T2 15 \| messages 0` | 0 |
| 6442's carried bytes | `FAILING HITS: 13 \| by class: {'PRIOR': 13} \| T1 0 T2 13 \| messages 0` | 0 |
| 6480's carried bytes | `FAILING HITS: 20 \| by class: {'PRIOR': 20} \| T1 0 T2 20 \| messages 0` | 0 |
| 6527's carried bytes | `FAILING HITS: 16 \| by class: {'PRIOR': 16} \| T1 0 T2 16 \| messages 0` | 0 |
| 6568's carried bytes | `FAILING HITS: 14 \| by class: {'PRIOR': 14} \| T1 0 T2 14 \| messages 0` | 0 |
| 6572's carried bytes | `FAILING HITS: 15 \| by class: {'PRIOR': 15} \| T1 0 T2 15 \| messages 0` | 0 |
| 6583's carried bytes | `FAILING HITS: 14 \| by class: {'PRIOR': 14} \| T1 0 T2 14 \| messages 0` | 0 |
| 6584's carried bytes | `FAILING HITS: 31 \| by class: {'PRIOR': 31} \| T1 0 T2 31 \| messages 0` | 0 |
| 7023's carried bytes (final maker) | `FAILING HITS: 15 \| by class: {'PRIOR': 15} \| T1 0 T2 15 \| messages 0` | 0 |
| round 0's banner.txt (control) | `FAILING HITS: 11 \| by class: {'NEW': 1, 'PRIOR': 10} \| T1 0 T2 11 \| messages 0` | 1 (control) |

- **Counts per class over the inputs that enter main** (eight texts, the manifest, nine carried reports, and the two wrap-safe joins): PRIOR only, 235 rows (the texts 47, the manifest 20, the carried reports 153, the two joins 15); a count of rows classed NEW over every JSON output except the held reports and the round-0 control gives `0`.
- **The held reports, by class only** (each `exit=0`; NEW, then PRIOR): 6344 6/19, 6345 1/12, 6400 7/23, 6408 4/14, 6437 3/7, 6441 4/13, 6452 3/21, 6467 5/30, 6474 2/18, 6487 1/9, 6488 1/19, 6491 4/9, 6494 5/21, 6498 3/10, 6499 2/31, 6575 0/15, 6580 0/0, 6581 0/2. None enters main.
- **The banner's title, round 0's ground.** The new title screens NEW 0 in banner.txt's one line, in the wrapped banner per line and joined, and in the other six texts. The round-0 control still shows its hit: one RUN at its banner.txt line 1, length 31 (stripped 29), M files containing it 0, one corpus file, `exchange/RULINGS_2026-09-30.md`, class NEW. I read positions only.
- **The range screen over the unit** (`--frm 7d9185ace`, head `86e19764e`), both variants: `FAILING HITS: 196 | by class: {'BRANCH-MESSAGE': 1, 'PRIOR': 195} | T1 1 T2 195 | messages 13`, `T1 lines 338`, `T2 added non-empty lines 4219`. The one T1 row is message 7 (`3a23c67f5`) line 7, length 28, underlying PRIOR, a doored message. Over `7d9185ace..64e476e8f` the same instrument gives `FAILING HITS: 197 | by class: {'BRANCH-MESSAGE': 1, 'PRIOR': 196} | T1 1 T2 196 | messages 12`, row for row equal to root's R241-MARKER control 1 (`only control: []`, `only mine: []`; its corpus held 13 founder files, mine 14). The difference between my two ranges is root's commit alone: the old title's PRIOR row at manifest :90 (length 33) is gone with no row on the new title, the co-author line's PRIOR row at :133 moves from length 16 to 15, and the thirteenth message (8 lines) adds no T1 row.
- **R241-CITE and R241-MARKER.** The four forced cite openings 7023 named (manifest :144, :186, :192, :216) are not rows of the manifest's screen (its rows sit at lines 4, 14, 27, 133, 145, 151, 169, 266, 267, 287, 293, 307 twice, 308, 317, 318, 322, 325 twice and 603): the instrument passes each as a citation under root's R241-MARKER class (DECISIONS, 2026-10-31 22:53 IST).
- **SCREEN LEFT.** I copied the lead instrument into my unit folder as `r241_lead.py` with only its M set to `9a23214bf92080d00cc8b82f12d960c43ad2950f` (sha256 `d01ab49f81232db34d73d098d562a6000c32ee03fc51bbeeac36c409aa77c8d7`; `diff` shows one line, line 9) and ran it over `<H>` and the tip with my scratch folder as its working directory. It read `T1 lines 338 T2 added non-empty lines 4346`, `rulings files 18 founder files 14`, `T1 window>=24 runs 48`. Result: `FAILING HITS: 204`.
  - **T1 rows: two**, message 3 (`a6c75414a`) line 15, length 25, and message 7 (`3a23c67f5`) line 7, length 28; root's `86e19764e` adds none.
  - **Classing.** The lead tool classes nothing PRIOR or NEW. The M-set 6509 copy in range mode over the same population (`--frm 9a23214bf…`, head `86e19764e`) gives `FAILING HITS: 196 | by class: {'BRANCH-MESSAGE': 1, 'PRIOR': 195} | T1 1 T2 195 | messages 13`. Row for row, the lead's 204 are the 196 plus eight the 6509 instrument passes as citations: the message-3 run, which lies inside a `ruling 292 (exchange/RULINGS_2026-10-14.md:47)` citation (R241-CITE), and seven 14-character cite openings at manifest :144, :168, :174, :186, :192, :216 and :222 (R241-MARKER); two further rows differ only by one line in location (`escalation.py:341` and :342, `test_overlay_release.py:1274` and :1275), as 6509's docstring says it locates a run at its stripped start.
  - **NEW 0.**

## 4. The typed manifest fields (mandate 5)

- **`[unit].title`**: true of the tip's code (section 1). **`[unit].rulings`**: each of the twenty is headed on main at the cited line (section 2).
- **`[basis].statement`**: the hand's summary of ruling 126 (A10). **`[basis].session`** `https://claude.ai/code/session_01RY4PqMGdXLPUnMFHHEmPek` and **`[basis].co_author`** `Claude Opus 5.5`: judged in section 5.
- **`[[basis.cites]]` what**: true as worded for nineteen rows; ruling 144's is B2.
- **The 71 `[[decisions]]` rows over 93 advisory ids of 19 door and precheck reports.** I read each door save's advisory ids with the engine's heading form (`^(?:[-*]\s+)?\*\*A\d+\.`) and matched them to the rows: for every one of the 19 reports the ids decided equal the ids in the report, with no duplicate (`rows 71 ids decided 93 ids in reports 93 decision keys 19`); 22 rows quote headings (6442 7, 6480 1, 6568 1, 6583 8, 6584 5) and 49 are id-only, as the message says. The engine itself refuses a row whose id heads no advisory (`texts.advisories`), so nothing is extra.
- **"Answered by" rows.**
  - 6344 A1 and A2, 6345 A1: maker 6400's dated lines in `a6c75414a` name doors 5192 and 5193 as having judged the same journey-one bytes on base `f97e1c88b`, and restate door 5079's corrections as true of this base. True.
  - 6487 A2: 6491's addendum in `01cda318c` says five of the entry's commit ids are on no `origin` branch as last fetched. True in part, as the row says.
  - 6488 A7: the manifest's two `register-append` rows make the engine assert both files append-only at the merge (`merge.register_append`). True.
  - 6568 A1-A5: precheck 6575's A3 re-measures 6568's advisories at the next head (held; read, not quoted). True.
  - 6581 A1: doors 6583 and 6584 read the same head, `ce5dbacc9`, as their headings say. True.
- **"Left with the hand", "left as …" and "noted" rows.** I read every held door's advisory headings on my terminal and each carried door's quoted headings; each row says what its door's report says, as worded. The 26 "left with the hand" rows are dispositions the hand proposes, not root's rulings; each says where the matter sits, and none says root decided it.
- **The eighteen `not_carried` reasons**: section 2 (A3, A4 and A5 on three of them).
- **The eight `[records].lane` pins**: equal to the saves (`pin_eq True` eight times).
- **`split_bytes`**: 650,000, the smallest multiple of 50,000 at or above 603,479 (432,876 + 170,603; 402,876 + 30,000; 56,365 + 114,238), under 761,123 and 800,000; the dry's code PR, 479,246, is under it, and the records part's engine estimate is 527,046 (section 5). Two of its comment's clauses are false at this tip (B3).
- **`[substance]`**: section 2.
- **The comments.**
  - :3-8, the unit, the id and the glob: true; the glob matches exactly the 27 saves and no older `-EM1-` name (`glob matches an older -EM1- name: False`).
  - :13-15, the signing door: true.
  - :17-18, the final maker: false at this tip (B1).
  - :19-20, the save form: true of 27 of 27.
  - :22-24, the save names and rounds: true (section 5, the rounds).
  - :26-30, the lane and the two held doors: true but for one compression (A5).
  - :32-33, the basis: false as worded (B2).
  - :35-38, the settings row: true (PS-101 to PS-105, then PS-108; the plan keeps PS-106 and PS-107).
  - :40-86, the earlier lineage: true as a list (section 6); beside the texts' counts, B4.
  - :97-98, `[deps]`: ruling 282 is headed on main (`exchange/RULINGS_2026-10-14.md:19`), before this landing's base, so rule 36 admits it; the unit adds no migration.
  - :119-121, the map: true (section 1, archmap on the tip and the merged tree).
  - :258-270, `split_bytes`: B3.

## 5. The anticipated refusal classes (mandate 6)

- **The attribution lines (door 7030's B2; the lead's round-0 ground).** land-msg.txt:150-151 name `session_01RY4PqMGdXLPUnMFHHEmPek` and `Claude Opus 5.5`. Records: all 13 commits end `Co-Authored-By: Claude Opus 5.5`, and the six session links are those the brief lists (root's `86e19764e` names this session); register.py's trailer lines 20-21 name the same two values; main's `landing-followup-1.toml` lines 56-57 name them; main's #348 commit (`9a23214bf`) ends with that session and `Co-authored-by: Claude Opus 5.5`, while #347 (`029dfb7f1`) names K1's session and Claude Fable 5.1, which is where 7023 copied them from. **The cure holds at its root**: a search of the eight texts and the manifest for the old session id and for Fable gives 0 lines. Corroboration only, not an admitted record: the attribution the harness gave this door names the same two lines. No future act is in the record (section 13).
- **"The unit's own commits" (land-msg.txt:20).** 13 commits over the base and 13 trailers naming Claude Opus 5.5: both counts true. The engine's phrase counts every commit over the merge base when the manifest names no predecessor, so "the unit's own" here includes 7023's prep and root's cure (A7). True as the engine defines it, and no count is false.
- **The final maker's comment (manifest :17-18).** False at this tip: B1. My sweep of every other sentence about the final maker, the prep or who wrote the manifest: the texts say only that `M-EM-1-J6-prep-7023-report.md` is the final maker's report and "the claim that door read" (true); README-makers.md says "the last maker's report" (true: root's commits have no maker report); the branch name names 7023 (true). Two more manifest clauses depend on the manifest "as it stands" (B3).
- **A decisions row's attribution (door 7030's B1).** Every "answered by" row names a thing that exists and says what the row says (section 4).
- **No claim of a green local gate (A44.1).** I swept the eight texts, the manifest, the unit's added lines (3,574 non-empty added lines outside the manifest over the base, the register's 862 among them) and the nine carried reports for gate, oracle, capture, CI, timeout, statespec and pass or green words, and read each hit. I read ruling 13 at its cited line on main. Each place a text that enters main speaks of the gate:
  - land-msg.txt:145, "The full oracle's verdict is the gate capture's, not this message's.": it says where the verdict lives and that the message holds none; true under A44.1, where the capture may hold a statespec TIMEOUT that CI's shards stand in for.
  - land-msg.txt:149 and log-entry.txt:6, ruling 13's first condition glossed as the oracle's verdict "in the gate's capture and in CI": it names two places joined by "and" and no verdict; true on both routes.
  - land-msg.txt:22, "The gate's commit is one commit on main.": the merge's shape, no capture and no verdict.
  - the four READMEs' closing paragraph ("which the gate and CI judge"): names the judges, no verdict.
  - land-msg.txt:106, :120 and :139 (6488 A3, 6499 A3, 6584 A3): "the hosted test run measures the shard's time before any merge" says what CI measures, not that it passed.
  - The banner, the manifest and the register's added lines: no sentence pairs a gate or oracle word with a pass or green word (`added.txt: 0`).
  - The carried reports: the pairings are in 6568 and 6480 (process notes on the gate-wait marker and the oracle count before their own runs), 6584 and 6583 (the release "gate" in `release.py`, the code's own word), 6442 (one line on its own whole-tree runs) and 6572 (its own gate-wait log); each was written before this landing's gate existed and none reads as a claim about it.
  **Result: no text that enters main states or implies that this landing's local gate capture is green on every leg.** No cure is owed.
- **Unstated qualifiers in the population counts.** B4.
- **A signing door joins the population once its report exists.** The 20 and the carried 6 include the signing placeholder and nothing else. This report ends REFUSED, so it cannot be the signing door (`checks.inputs` refuses a signing report that does not end SAFE, checks.py:105-106); saved, it joins the next manifest's lane or not_carried rows and its counts.
- **The rounds the texts print.** The engine reads a round from the save's name only (`carry.door_of`, carry.py:58-67). Measured against what each read: 6442 "round 2", the em1 layer's second door pass, on `2a20100d9`; 6480 "round 2", the precheck of J6's re-cut round 2, `2b0668997`; 6568 "its first read" and "first", the precheck of the cure's first round, `81b5ad5d2`; 6583 and 6584 "round 2", the cure's second round, `ce5dbacc9`; makers 6340 "first" (EM-1's re-cut), 6527 "first" and 6572 "2" (the cure's rounds), 7023 "first" (the prep). My save name carries no `-rN-`, so the texts would print "its first read": I am the first banner door of this unit, reading its second package; my heading says so. No text states a false round.
- **The records lane.** One part of eight reports (main's `carry.lanes`: `parts 1 [8] limit 650000 cap 800000`). Carried bytes 507,130; the engine's own `carry.part_bytes` estimate 527,046, under 650,000. Every sentence about parts, pull requests, file counts or the threshold, in the land message, the log entry, the banner and the four READMEs, is true of that one part ("in 1 pull request after this one", "part 1, 8 files (5 door, 3 maker or investigator: …)", "part 1 of 1"). Both records READMEs, sentence by sentence: the headings, the generation date (the stamp's), "5 reports" and "3 reports", the process sentence on the records door, the source folder, the rows and the closing rule are each true.
- **An addition falsifies its neighbours.** I swept every sentence in the manifest and the texts about the lane, the carried set, "clean", REFUSED or SAFE reports, the doors, the parts, the earlier lineage or what the manifest names, against the 27 saves, the lane and REC. All hold but those in B1, B3 and B4 and the compression in A5.
- **The date-bound words.** Every date the generated texts write for this landing is 2026-11-03 (3 each in the banner, the wrapped banner, the land message and the log entry; 2 in each README), and every evidence directory is `em-1-j6-2026-11-03/`. The other dates are the rulings files' names, the session folder's name, the basis date and the register heading's provisional 2026-10-12. No text claims the run's or the gate's date.
- **The appended entry's form (door 6595's B1).** Every sentence about the register entry (the `checker_moves` bullet, the resolved-file line, the numbers paragraph, the merge note, the reversal and the dispositions of 6344 A1-A3, 6345 A1 and A5, 6441 A1-A3, 6442 A2-A3 and 6583 A4-A9) is true of the 862 lines as they merge: main's whole register, then the unit's lines with their four open headings, then the landing note numbering entry 41, nothing dropped.
- **Carried refusals.** 6568's B1 is carried in records part 1 under REFUSED, its heading quoted exactly; the decisions row says the next precheck re-measured its advisories. The held REFUSED doors 6408, 6467 and 6487 are named and not quoted; 6580 and 6581 are named as ending REFUSED, and their reasons say each judged nothing (rule CLOCK-OUT). No text calls any refusal set aside, and none calls a clock-out report a judgment. No generated sentence says 6568's B1 was cured, because main's engine has no field for a cure (A8).
- **The final maker's INCOMPLETE.** 7023's report opens with a heading ending INCOMPLETE and a status paragraph giving its one ground; its COMPLETION.json says `INCOMPLETE`; its last line is its revert paragraph. README-makers.md's verdict cell "see its last line" is the engine's rule for a last line that is not exactly SAFE or REFUSED (`carry.verdict`). Over the eight texts and the manifest, a count of lines matching linux, incomplete or a bare "complete" gives 0 each: no text says or implies a complete prep, a `check` or `dry` by 7023, or a local Linux leg (A9).
- **The log heading's class.** "product landing" is main's engine's fixed word for every code landing (`texts.py:614`) and stands on main's log for #345 to #348 (lines 1689, 1695, 1701 and 1707). Not a claim about ruling 64's class.
- **The A3 class.** The four blobs of `feeac099a`'s tree under `evidence/makers/em1-texted-end-2026-10-01/` (`MAKER-4765.md` `4675e18788a1`, `PLAN-INV-4728.md` `8afc64514a2d`, `PLAN-INV-4728-v2.md` `f46998445349`, `PLAN-INV-4728-v2-errata-1.md` `d1d11534821f`) each equal the blob at the same path in `dc0adf8ee`, the ref origin holds for `claude/em1-recut-5072`, and none is at the tip (the two folders: 13 files at `feeac099a`, 0 at the tip); `gh repo view librationhq/platform --json visibility` printed `{"visibility":"PRIVATE"}`. Over each of the 13 commits' added lines and messages, counting lines with the home path, a leading-tilde path, the account name, or an e-mail shape once the trailer address is removed: every commit but `feeac099a` gives `(0, 0, 0, 0)` for both; `feeac099a`'s added lines give home 4, tilde 2, account 4, e-mail 0, all in the 2026-10-01 makers folder; the net added lines over the base give `(0, 0, 0, 0)`. So the push is the class root ruled, but for a fifth blob (A6).

## 6. The population, measured (mandate 7)

- **Method.** A regex for `EM-1`, `EM1`, `J6`, `em1-j6`, `em1-recut`, `j6-recut` and the seven heads over every report form in every four-digit unit folder of `<W>` (BRIEF*, FINAL*.md, REPORT*.md, the round and TEXT forms included): 292 folders match. I read each match's brief title, and for every folder that names this unit, its report forms.
- **On this unit: 28 reports.** The 27 saves (19 door and precheck reports, 8 maker reports, the units the brief lists from 6340 to 7023) and this report. Each of the 27 is saved in REC byte-equal to its unit's FINAL.md under the save header (section 1) and is carried (8), held and named (18) or the final maker (1). Their folders hold no other report form. 6580 and 6581 also hold RETIRED files; their reports are saved and named.
- **Registered with no report.** 6409 and 6410 hold a brief only (no STARTED): never begun. 6484 and 6485 began and returned nothing (6485 left an unfinished draft folder, not a report form); root records both among the units the 2026-10-26 session limit stopped (DECISIONS, 2026-10-26T04:10Z). 6545 began and returned nothing (DECISIONS, the 2026-10-27 API error entries). 6560 and 6565 are RETIRED (no result after a network outage; registered, never started). None holds a report; rightly excluded.
- **CI reviews: none.** `gh pr list --repo librationhq/platform --state all --search <q> --json number,headRefName,state` printed `[]` with `exit=0` for `head:claude/em1`, `head:claude/j6` and `EM-1-J6`.
- **Exclusions.**
  - The units between 7023 and 7037: 7029, 7035, 7045, 7050 and 7058 name J6 only as the engine catalogue's row id; 7030 and 7033 name 7023 in their population lists; 7623 (fd1-establish) names this unit's head among the train's heads it re-read. 7028's brief does not match my regex. None is a report on this unit.
  - Registered since 7037, up to mine, by REGISTRATION.json: 46 files, 7037 (18:34:16Z on 2026-10-31) to this door (21:17:35Z on 2026-11-02), the lead's 43 plus 6770 (20:53:04Z, stream C precheck of hr2-tell-first) and 7058 (20:58:02Z, precheck of engine-followup-2) and me. Each other unit is another item: rulings-record-a42's prechecks (7037, 7047, 7052); LANDING-FOLLOWUP-1's banner doors 7038 and 7055; engine-followup-2 (7041, 7042, 7045, 7046, 7050, 7058); t3-trail-ledger (7039, 7040, 7044, 7054); reseal-ci-314 (7043, 7053); fd1-recut (7048, 7051, 7056); root's bridge doors 7049 and 7057, which review `bridge_a44.py` and not this unit; the C stream (6755 to 6770) and the P stream (7627 to 7633). Only 7038, 7045, 7050, 7055 and 7058 match my regex, each through the catalogue row id J6 or a population list, and no brief but 7058's and mine names J6 or EM-1. Rightly excluded.
  - Root's own acts (the saves, both rounds of `check` and `dry`, the cure commit, the R241-MARKER controls, the A3 verification) and the lead's round-0 stop are records, not worker reports.
- **The earlier lineage, counted whole.**
  - The header's 131 REC names (lines 52-86): each present in REC, 124 in its journeys folder and 7 at its top level (`missing []`), by prefix 75 `DOOR-`, 51 `M-`, 3 `INV-`, 1 `QUAL-`, 1 `ROOT-` (a JSON). No REC file name holding `EM-1`, `EM1` or `J6` falls outside the header and the glob.
  - The 13 files of the two 2026-10-01 folders: 6 and 7 at `feeac099a`, none at the tip; named in the header (lines 47-50) and standing in the branch's history only.
  - The workers the register names with no REC file (4695, 4721, 4976, 4992, 4993): named in the header; none has a folder in `<W>`.
  - The earlier workers with folders in `<W>`: every report form each holds (REPORT.md, REPORT-round2.md, FINAL-TEXT.md, FINAL-round2.md to FINAL-round5.md) is contained, byte for byte, in a REC file the header names: 5190, 5192 (two), 5193 (two), 5196 (two), 5199, 5219, 5220 (five), 5221 (five), 5233 (two forms, one save), 5237, 5239, 5240, 5246, 5250, 5252, 5382, 5384, 5385, 5388, 5392 and 5393. 5167 and 5211 hold no report form in `<W>`; their REC saves are named. The other earlier workers (5067, 5072, 5077, 5078, 5079, 5117, 5122 and J6's 4956, 5040, 5041, 5042, 5129, 5133) have no `<W>` folder; their REC saves are named. No earlier report I found is neither saved nor named.
  - REC files about EM-1 or J6 outside both name forms: `renders-5096/` holds 14 images, a render script and a generated render manifest, no report. `lock-bundle-5116/` holds 80 frames, two tables and investigator 5116's saved report, a cross-unit bundle for the founder's weekly lock that covers J6's sentences at an earlier tip among five units (A11).
- **The texts' counts equal mine**, each over the manifest's typed records rows with the signing placeholder counted where the code lane counts it, and with no earlier-lineage file (whether "this manifest names" says so is B4):
  - "6 door reports carried, of the 20 …; of the carried, 1 ending REFUSED and 5 ending SAFE", and the banner's "6 carried door reports read it, of the 20 …": section 2;
  - "8 reports, 5 door and 3 maker or investigator, of the 26 other reports …, in 1 pull request … part 1, 8 files": the 27 saves plus the placeholder, less the code lane's two;
  - "Of the 26 other reports …, 8 follow in the records lane and 18 named in the landing message are not carried": the same 26;
  - "5 reports" and "3 reports": 6442, 6480, 6568, 6583, 6584; 6340, 6527, 6572;
  - "This commit carries 4 files": the signing report, the final maker's and two READMEs; "4 carried records … (13 substitutions in all)": section 2;
  - "22 rows … 49 rows": section 4;
  - "The commit carries the 18 branch-side paths, these 4 records, fix_plan.md and session/HANDOFF_LOG.md": the 18 files of the numstat.
- **Verdict on the population.** No report on this unit is unsaved or unnamed. This report, once root saves it under the brief's name, must be named in the next manifest's lane or not_carried rows, since it cannot be the signing door; `checks.inputs` refuses a saved, unnamed report under the glob (`with my save named: 28 []`, `saved but unnamed: ['…/DOOR-EM-1-J6-banner-7059.md']`).

## 7. My own sweep of counts and universals (mandate 8)

Measured over each whole population, this report and later saves included.
- **Held as worded, in the texts:** the commit, file, line, trailer, test and anchor counts (section 2); "14 branch-side files", "1 file … merges clean", "3 files are resolved by one rule each"; "862 lines … no line dropped", "16 lines … no line dropped", "keep every earlier line as written: the unit only appends"; "of the 14 files … it touches" one; "it moves no sealed path", "no migration", "does not change the capability ledger"; "three files change on both sides", "one conflict hunk"; "the two numbers before it stay free"; the door, record, part, file and row counts (sections 5 and 6); "Each carried door report, by its opening heading"; "each part under the hand's 650,000-byte threshold"; "each saying so in a header line"; "every ruling its own words cite"; "each carried report's refusal that holds a … heading" (one, 6568's).
- **Held as worded, in the typed fields and comments:** "Every save opens with the line …" (27 of 27); "the glob … picks up only the saves written for this unit", "none of this unit's names matches another manifest's glob"; "each with its own reason" (18 rows, 18 reasons); "Two door reports are held for another reason"; the 26 "left with the hand" rows as dispositions; the `what_it_does_not_do` and `checker_moves` universals (section 2).
- **Held only under a reading the same text gives:** "Of the unit's own commits, 13 …" (the engine's definition, A7); "the act as wide as its doors measured" (6584's A1); "keeps an owner" (A1).
- **False as worded:** "whose commit holds this manifest as it now stands" (B1); "each EM-1 commit's own trailer" and "every EM-1 commit's own trailer" (B2); "both measured with this manifest as it stands" and "the largest banner door report in REC" (B3); the counts "the hand saved and this manifest names" beside the header's list (B4).

## 8. The carried reports and the guard (mandate 9)

- **Method.** For the eight reports of the lane and for the final maker's, main's `carry.report`, `carry.carried_bytes` and `carry.guard`, the guard run against my merged scratch tree (the tree's person-data guard with the trailer address removed, the receipt and digest-claim shapes over the merged tree's identifiers, and the account-name check). A line scan for the home path and its dash-encoded spelling, a leading-tilde path, the account name, an absolute home-rooted path, a temporary path, and the names of the reviews, campaign, worktrees and ceremony folders. I printed counts and classes only.
- **The nine carried reports:** substitutions and carried bytes as section 2's table; `guard pass` for all nine; 0 lines with the home path, a tilde path, the account name, an absolute home-rooted path or a temporary path. The folder names appear only after ruling 287's `<HOME>` token (6340, 6442, 6527, 6568, 6572, 6583, 6584), which rule E2-P carries as the disclosed substitution, or inside a list of scan patterns (6480, 6568). Every carried report writes the reviews folder's one-letter abbreviation with a unit number, relative (from 3 lines in 6527's and 7023's to 23 in 6480's), as door 7055's A9 measured for its unit. No private reference under rule E2-P.
- **The eighteen held reports, by class after carry:** guard pass for 16; 6408 refuses on the person-data kind `phone`, 6494 on one digest-claim line; 6487's receipt-shaped run names an identifier of the merged tree (pass there, refuse against main's code alone). Tilde lines: 6494 2, all others 0. Temporary-path lines: 6400 1 (the session scratchpad), 6575 1 (a placeholder path). Account name after carry: 0 in all eighteen. Reasons judged in section 2.
- **The eight texts and the manifest:** `guard pass` for all nine; 0 lines on every private pattern above, and no reviews-folder or ceremony-folder abbreviation; the land message's one at-sign line is the trailer's address (:151).
- **The merged tree's added lines:** 0 lines with the home path, a tilde path or the account name over the base (section 5, the A3 class); the four A3 blobs are absent at the tip.

## 9. The run rules on main (mandate 10)

I read main's `__main__.py` and `checks.py` at `9a23214bf`; each rule is at the line the brief gives.
- `__main__.py:116-117` (the stamp's date is today's): the stamp says 2026-11-03.
- :118-119 (main has not moved): main is `9a23214bf` on origin.
- :120-121 (the manifest digest, signing door aside): equal, with and without the row (section 0).
- :122-124 (`[records].signing_door` named), :125-127 (a line matching `^\W*PACKAGE 3679aefd862be526\b` in the signing report), :128-131 (the final maker's file name in it): this report holds the PACKAGE line once at a line's start and names `M-EM-1-J6-prep-7023-report.md`; but it ends REFUSED, so it is not to be named as the signing door, and `checks.inputs` would refuse it there (its last line is not SAFE).
- :132-135 (tip and final maker unchanged since the dry): unchanged when I read them.
- `checks.inputs` (checks.py:99-118 and the glob at :119-127): my save's path passes the path rule, its name the `DOOR-EM-1-J6-banner(-r\d+)?-\d{4}\.md` rule (`True`), it is no fixed row (`False`), and no hand-typed field names it (`False`); the glob matches 27 saves now with none untold, and 28 with my save named.
- `carry.report` (carry.py:70-93): my save's heading is this file's first line, so the agent comes from the name's `-7059.md` (the heading holds no `DOOR NNNN` form) and the round from the name only (none).
- `write.py:92-93`: the placeholder refusal reads only the banner and the entry; `run` fills the signing fields by regenerating the texts and never rewrites carried bytes (`carry.put` writes `carried_bytes` and re-reads them, carry.py:262-286).
- **Could a carried report alter or refuse its bytes, or satisfy a check meant for the signing report?** No. `run` reads a PACKAGE line only from the file `[records].signing_door` names (`__main__.py:125-126`). The placeholder strings stand only in `carry.PLACEHOLDER`. Once carried, this report's B headings will be quoted in the next package's land message and banner, so I wrote them with no placeholder form, no at-sign, no backtick and no double quotation mark.

## 10. This report and its door (mandates 11 and 12)

This file's frozen bytes have their own screen result line, guard result and private-reference scan, recorded in COMPLETION.json: the shipped instrument in `--textfile` mode over this file, and `carry.guard` over its save form (a one-line header, one empty line, then these bytes). Its first line holds no at-sign, double quotation mark, backtick or path. It quotes the PACKAGE line once, on a line of its own, and names the final maker's file. It names no home path and no path into the reviews folder, root's ceremony folder or the temporary directory, and it quotes no ruling text and no word of a held report. I am a fresh door.

## 11. The host's date at my start and finish

- At my start, `date` read `Tue Nov  3 02:48:04 IST 2026` (21:18:04Z).
- At my finish, `date` read `Tue Nov  3 03:29:40 IST 2026` (21:59:40Z), before I froze this file. The local date read 2026-11-03, the stamp's date, at both readings.
- STREAMS' GATE-ACTIVE marker was absent at 21:51Z and present from 21:59Z (written 03:29 IST). I ran no test, module or container at any time; after it appeared I ran only the required screen and guard of this file, light read-only scripts.

## Slips, disclosed

- **Commands before my start file.** Before the start file I ran the brief's required sha256 check, then one command that listed my folder and ran `date` (21:18:04Z), 4 seconds before the start file was written. Nothing was written.
- **A `cd` in a command chain, once.** My first engine import ran as a `cd` into the system's temporary folder, then `python3`, joined by `&&`. It changed nothing; every later command used absolute paths, and the lead tool's working directory was set inside its own Python wrapper.
- **A background `&`, once.** I launched the screen driver with `nohup … &`, the form the brief's test rule names for long runs; the harness itself moved the lead screen to the background when it passed two minutes.
- **zsh's `=` expansion.** One `echo =====` separator failed and cut a read short; I re-ran it with a quoted separator.
- **Person data on my terminal.** One `git show -s` printed the author and committer name of two commits. It was copied nowhere and is not in this report.
- **Held reports on my terminal.** To judge the decisions rows and three reasons I printed the advisory headings of 15 held reports, the context of one temporary-path line in 6575, and parts of 6580 and 6581; none is quoted here.
- **Tool errors.** Two `grep -o` calls failed on the regex engine's complexity limit and one `find` split a path with spaces; each printed nothing of any file, and I re-ran each in Python.
- **Pipes.** Several read-only outputs went through `head`, `cut`, `grep`, `sed` or `wc`, which hide an exit status; where one mattered (ls-remote, gh, archmap, every screen, the archives, the commit in my scratch repository) I printed it directly.
- **Writes.** I wrote only in my scratch folder (including two scratch git repositories, one with a commit under a fictional example.edu identity) and in my unit folder (STARTED, `r241_lead.py`, FINAL.md, COMPLETION.json, INDEX.json). At 21:59:40Z a `find -newer` of my start file over `<E>`, over the hand's REC folder and over the hand's worktree git folder printed nothing.

## BLOCKING

**B1. The manifest's final-maker comment says the prep maker's commit holds the manifest as it now stands, and since root's cure it does not.** Manifest lines 17-18, which land on main with the manifest, call the final maker the report of the landing-prep maker whose commit holds this manifest as it now stands. Maker 7023's commit `64e476e8f` holds blob `1b0e5ba47` of the manifest; the manifest as it now stands is root's `86e19764e` blob `f6e613dff`, three lines different (lines 90, 132 and 133; `git diff 64e476e8f 86e19764e`), and no maker report exists for root's commit. So no landing-prep maker's commit holds the manifest as it now stands, and the comment, written true at `64e476e8f`, is a supported falsehood in a text that enters main: the class the brief names from door 7055's charge. Exact cure (manifest-only, rule R1): replace lines 17-18 with words true at the new tip, for example: the final maker is the report of the landing-prep maker whose commit adds this manifest (maker 7023, `64e476e8f`); the hand's later manifest-only commits under rule R1 re-word some of its lines and have no maker report; the report is saved by the hand after that commit, so its sha256 is pinned at the dry run (at-dry, admitted only with a self tip). Then check, dry and a fresh signing door.

**B2. The texts say ruling 144 is named in each EM-1 commit's own trailer, and the commits measured do not bear that out.** land-msg.txt:46, generated from the cite's `what` at manifest :211, reads that ruling 144 is named beside the founder's EM-1 ruling in each EM-1 commit's own trailer; the manifest comment at :32-33 says the basis is the ruling every EM-1 commit's own trailer declared. Measured: none of the unit's 13 commits carries a Landing-Basis trailer (a maker commit never does); of the 28 commits of EM-1's earlier branch `claude/em1-recut-5072` (`a2eed0dfb..dc0adf8ee`, 0 merges), 7 carry a Landing-Basis trailer naming ruling 126 and 5 of those name rulings 144 and 147 (`cd6212c58`, `9f2c936d0`, `7948eeae4`, `8f286dad4`, `e0dd37b80`; `34d02bc51` and `a2e69f464` name 126 alone; `git log -1 --format=%B` per commit). Under neither population is each or every true. The words come from the register's entry 32a basis line (tip line 2218), which says the same (A2). Exact cure (manifest-only, rule R1): set ruling 144's `what` to words true of the record, for example, named beside the founder's EM-1 ruling in the basis line of the register's entry 32a; and re-word lines 32-33 to, for example, the basis is the founder's ruling that EM-1 implements, as the register's entry 32a and the Landing-Basis trailers of seven of EM-1's earlier commits declare it. Then check, dry and a fresh signing door.

**B3. Two clauses of the split_bytes comment hold only of the manifest and REC as they stood at the prep commit.** Manifest :261-262 say D was measured, 402,876 and 402,840 bytes, with this manifest as it stands; :264-265 say 56,365 bytes is the largest banner door report in REC (DOOR-ENGINE-banner-r7-6587.md). Measured: root's cure made the manifest 48 bytes larger (35,175 to 35,223 bytes; the manifest is inside the CI door's diff, whose only excluded prefix is `evidence/captures/`), and on my own reconstruction of the merged tree, with a scratch repository on main's export, the diff measures 402,804 bytes with the `64e476e8f` manifest and 402,852 with the tip's, 48 apart; so a D measured with this manifest as it stands is not the figure given. REC now holds larger banner door reports than 56,365 bytes: `DOOR-LANDING-FOLLOWUP-1-banner-r4-7038.md` (70,669) and `DOOR-LANDING-FOLLOWUP-1-banner-r5-7055.md` (81,314), saved after 7023's commit. The threshold itself still holds: with those figures D + A is about 628,476, still under 650,000. Exact cure (manifest-only, rule R1, in the same commit as B1): date both clauses to what was measured, for example, both measured on 2026-10-31 with the manifest as maker 7023's commit `64e476e8f` wrote it, and 56,365 for the largest banner door report in REC on that date; or re-measure at the final manifest and use REC's largest banner door report then, re-checking the arithmetic. Then check, dry and a fresh signing door.

**B4. The population counts hold only if this manifest names means its records rows, and the texts do not say so beside a header that names 131 more saved reports.** The land message (:60, :68), the banner, the log entry and both code-lane READMEs count the 20 door reports and the 26 other reports the hand saved and this manifest names as of this commit, and the READMEs split the 26 into 8 that follow and 18 named in the landing message. The manifest's header (lines 52-86) names by file 131 further reports the hand saved in REC (75 door reports, 51 maker reports, 3 investigations, 1 qualification note, 1 root record), and each is present in REC (section 6). Read as worded, the manifest names 95 saved door reports, not 20, and the other reports it names are neither all in the records lane nor all named in the landing message. The counts are true only under the qualifier that names means the typed records rows (lane, not_carried, the final maker and the signing door); the header says nothing typed counts the earlier record, but no text that enters main where the counts stand says so, and the brief's rule makes such a count blocking. Exact cure, either: (a) manifest-only, rule R1: replace the by-file list at lines 51-86 with words that name no report by its file, for example, those files stand in REC, 124 in its journeys folder and 7 at its top level, each named with -EM1- or -J6- (75 door, 51 maker, 3 investigation, 1 qualification and 1 root record), and the reports the landing texts count as named by this manifest are those in its records table; whether that still meets root's ruling (3) form for an earlier record is root's to read; or (b) an engine follow-up whose generated wording says records table names, landed first and this package dried again on it. Then check, dry and a fresh signing door.

## Advisory

- **A1. The title's keeps an owner compresses the clock and the claim.**
  - A never-confirmed web card has no episode for its first two minutes (PS-108), then a manual obligation that pages the on-call contact where one is set; a named owner exists once someone claims it. The body says all of this; the title is true as a summary.
- **A2. The register's entry 32a basis line (tip line 2218) says every EM-1 commit's own Landing-Basis trailer declares ruling 126 with rulings 144 and 147.**
  - Measured: 7 of the 28 earlier EM-1 commits carry such a trailer, and 5 name 144 and 147; the line was written in `50385f18f`, after 9 of them.
  - It is a doored line in the unit's appended register, outside this package's typed words, so I hold it advisory; under append-only history, a dated correction after the entry is the hand's to write under ruling 235, at the next maker round that touches the register.
- **A3. Held report 6487's reason says the person-data guard reads one string as a receipt that names nothing in the code.**
  - True against main's code at this base; against the merged tree, which is what the engine guards the records lane with, the string names an identifier the unit adds, and the guard passes. Its first clause (NEW 1) holds, so the hold stands. A later reason could say "in main's code".
- **A4. Held report 6575's reason calls its one temporary-folder path a private location.**
  - The path is a placeholder in the system's temporary folder, not the session scratchpad, and rule E2-P counts a generic mention of a system directory as no private reference. 6575 screens NEW 0 and passes the guard. Holding it is conservative and reversible; it could be carried in a later records part.
- **A5. The header's lane paragraph (lines 27-28) says both clock-out doors' clocks ran out before they read the unit.**
  - True of 6580. 6581 classed this round's 29 changed lines at token level (its item 1(a), in part) before its clock ran out. Its own not_carried row is worded exactly (with its review unfinished), and rule CLOCK-OUT classes both as having judged nothing.
- **A6. A fifth 2026-10-01 blob, `MAKER-4788.md` (`247c964f8feb`), holds one leading-tilde path line, with no home path and no account name.**
  - It is outside the A3 hit classes root recorded (a home path and the account name), it is also the blob at the same path in `dc0adf8ee` on origin, and it is absent at the tip; root's ruling and its purge obligation reach it by the same reasoning. Recording it by name would make the A3 record whole.
- **A7. The phrase the unit's own commits counts the prep and the cure.**
  - Main's engine counts every commit over the merge base when no predecessor is named, so the 13 include 7023's `64e476e8f` and root's `86e19764e`. Both counts are true; an engine follow-up could say "13 commits on the unit's branch".
- **A8. No generated text says that 6568's B1 was cured.**
  - Main's engine has no field for a cure (door 7055's A3 form). The cure's record is 6572's round and precheck 6575, which is held; a reader of main sees the carried refusal and the decisions row only.
- **A9. README-makers.md's verdict cell for 7023 sends a reader to a last line that is a revert note.**
  - 7023's INCOMPLETE status is in its heading and its first paragraph, and that last paragraph still says the branch is local only, true when written. The cell is the engine's rule, and no text claims a complete prep.
- **A10. The behavioural claims and the hand's glosses rest on others' work.**
  - I read at diff level and ran no test; the code's behaviour rests on doors 6583 and 6584, precheck 6575, the makers' recorded runs, and the gate and CI. The basis statement is the hand's summary of ruling 126, and each cite's `what` the hand's gloss.
- **A11. Investigator 5116's lock-bundle report in REC covers J6's draft sentences at an earlier tip, among five units.**
  - It is saved in REC outside both name forms and is neither carried nor named here. I class it as a cross-unit report, like the train's investigators, and so outside this unit's population; the earlier-lineage comment could name it for completeness.
- **A12. The brief places the three resolved files in root's check console.**
  - They are in the dry console; the check console holds the final maker, the tip and the CHECK line. The brief is not a text that enters main.
- **A13. The lead instrument still lacks root's R241-CITE and R241-MARKER classes.**
  - Its 204 rows are the 6509 instrument's 196 plus one citation and seven cite openings (section 3); a lead that reads its total alone would see eight rows that are not hits.
- **A14. Under A44.1 the commit and the log entry would carry no word that the bridge was used** (door 7055's A14). No text claims a green local gate (section 5); the bridge's disclosure goes to the pull request's body only.
- **A15. For root, on the run.**
  - This report ends REFUSED, so it must not be named as `[records].signing_door`; saved under the brief's name it must be named in the next manifest's lane or not_carried rows, and its B headings will then be quoted in the next package's texts.
  - The stamp is dated 2026-11-03; a cured manifest moves the manifest digest, so `run` refuses this package in any case (`__main__.py:120-121`), and the next dry writes a new PACKAGE line.

## Could not verify

- I did not run `check`, `dry`, `run`, `gate` or `records`. I reproduced read-only the package digest, the manifest digest and its signing-door drop, the register number, the facts, the carried bytes and README rows, the lane's split and part estimate, the anchors, archmap and every screen.
- The code PR's 479,246 bytes is root's console figure; I did not rebuild the code lane. My own reconstruction of the pre-text diff differs from 7023's absolute D by 72 bytes, a gap I did not reconcile; the 48-byte delta B3 rests on is measured on one reconstruction, both ways.
- Every behavioural claim of the title and the `[substance]` fields beyond diff level; I ran no test.
- That root runs `run` in session `session_01RY4PqMGdXLPUnMFHHEmPek` on Claude Opus 5.5: the record holds both today and cannot hold a future act; if either changes, the manifest changes and `run` refuses.
- The earlier workers with no folder in `<W>` (5067, 5072, 5077, 5078, 5079, 5117, 5122, 4956, 5040, 5041, 5042, 5129, 5133): their REC saves are named, but I had no source to compare their bytes with.
- The gate's result and the records parts' own texts, which come after this report.

REFUSED
