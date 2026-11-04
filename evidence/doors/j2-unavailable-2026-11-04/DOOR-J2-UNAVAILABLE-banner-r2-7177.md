*Saved verbatim from the report of door 7177 on J2-UNAVAILABLE; nothing below this line is added or removed.*

#7177 — DOOR (banner, the signing door): J2-UNAVAILABLE's second dry package on main 077d44bcb, tip 33c14eecc — SAFE

PACKAGE 953922fcc50cccff

Worker 7177, a banner-vantage door in stream L under root 6319. I made no part of the module, its preps or its cure, and judged no earlier round of it. I checked the brief's sha256 with `shasum -a 256` before reading it, and it printed the value I was given. STARTED records 2026-11-04T12:32:14Z, so my mandatory stop is 15:02:14Z. Times are UTC from the system clock. The final maker's report, which I read whole, is `M-J2-cure-7169-report.md` (25,529 bytes as saved, sha256 16 hex `72b30c665b3b2d38`, the dry's FINAL MAKER line). I also read whole door 7162's report (the refused first package), the module at the tip, the manifest and every generated text, and read 7160's J2 table, the J2 rows of 7130's report, 7171's handling of a quoted refusal, and the handoff's errors-ledger index (§8.8) before writing any record.

**Verdict in one line.** I sign. My dry gives root's ten files byte for byte; the docstring-stripped syntax tree of the module at the tip equals the doored head's, positions included, and `needles` and `scan` are byte-identical; the module is green over this main on macOS at a load of about 200; door 7162's B1 is cured at its class, as I measured over every notation the register's two telephone patterns admit; and I found no generated figure, cite, gloss, save, guard result or screen row that is false. Nine advisories stand.

Notation. `<S>` is my scratch folder (`<scratchpad>/7177`), holding `<S>/clone` and `<S>/dryclone` (fresh clones of main from origin, objects borrowed by `--reference` from the hand's common store, where I wrote nothing) and `<S>/merged` (a worktree of `<S>/clone`, never pushed). `<E>` is root's folder `landing-j2-6319`. B is the base `7d9185ace`, T the tip `33c14eecc`, D the doored head `6f14b4875`, M the module (M:n a line at T, the same line on the merged tree), man:n a line of the manifest at T. Scripts and captures are under this report's folder, `scripts/` and `evidence/`, home paths masked.

## 0. The package is root's

| item | command, then result |
|---|---|
| refs on origin | `git ls-remote https://github.com/librationhq/platform.git` at 12:33Z and at finish (section 13): `claude/j2-cure-7169` at `33c14eecc33f07431fbbf8b409aa69e1a3fa5980`, `main` at `077d44bcb44457a7aa17581eb8a02b2d8804c4a8` |
| my clones | `git clone -q --reference <hand's common git dir> --branch main --single-branch`: `clone=0`, HEAD `077d44bcb…`, twice; `<S>/dryclone` porcelain `0` after the engine runs |
| the base | `git merge-base 077d44bcb 33c14eecc` printed `7d9185acef112b0da5b3123350f9de6e9428066c` |
| the manifest copy | `git show 33c14eecc:tools/landing/manifests/j2-unavailable.toml`, then `cmp` against `<E>/j2-unavailable.toml`: `cmp manifest=0` |
| my `check`, main's engine | `python3 -P -B -m tools.landing --manifest … --clone <S>/dryclone --hand <the hand> --tip 33c14eecc… check`, exit 0: `CHECK: every pre-merge refusal passed for J2-UNAVAILABLE on main at 077d44bcb; register entry 44 is next; nothing written` (the brief's line) |
| my `dry`, main's engine | exit 0, the PACKAGE above; 116 banner lines plus 1 blank at fix_plan.md line 19 (longest 78); the entry after the log's line 1777; the code PR 136,136 bytes; `The records lane: 7 reports in 1 part(s).` (`evidence/dry.txt`) |
| against root's | `find -type f` prints 10 on each side; `cmp -s` of each of root's ten files against mine: ten `cmp=0` lines (`evidence/cmp-out.txt`) |

**The base I read the hand's sentences against is main 077d44bcb.** `git rev-list --count 7d9185ace..077d44bcb` prints 15. Since 7162's base `07d9a787f`, main gained one commit, J1-AMBIGUITY (#361), whose paths are the map, J1's module and manifest, its two carried reports and READMEs, fix_plan.md and the log (`git diff --stat 07d9a787f 077d44bcb`, 9 files): no product path. Main did not move in my window (section 13).

## 1. The carry (mandate 1)

- `git diff --name-only 6f14b4875 ee3cc7272` prints the module and the manifest; `git diff --name-only ee3cc7272 33c14eecc` prints the module and the manifest, numstat `44 44` and `111 25`. The map does not differ in either span.
- `git log 6f14b4875..33c14eecc`: six commits, `49ccc9c16` (manifest), `be77dcd1c` (module), `ee3cc7272` (manifest), `7e629cde4` (module), `705a30c3b` (manifest), `33c14eecc` (manifest), by `git diff-tree --name-only`; each one parent.
- `scripts/ast_7177.py` (`evidence/ast.txt`) replaces the first string statement of the module, of each class and of each function by `pass`, then dumps: `6f14b4875 docstrings 8 noattr ed4413cd177d541e attr f98d85550d78321d lines 814`, `33c14eecc docstrings 8 noattr ed4413cd177d541e attr f98d85550d78321d lines 814`; `noattr equal True attr equal True`; `needles bytes equal True scan bytes equal True` (each function's source segment, docstring included). My figures equal 7169's.
- The comparison bites (`scripts/ast_bite_7177.py`, `evidence/ast-bite.txt`), in memory on D's source: `MARGIN 10->11 equal to doored head False`; `needles digits[-7:]->[-6:] equal to doored head False`; a docstring-only edit `True`.
- **No executable change.** The cure's hunks (`git diff -U0`) all lie at or above M:342, in the docstring and in comment lines; M keeps 814 lines.
- **7162's findings, at their class:**
  - **B1 cured.** The universal is gone from both places. M:139-148 now says each number is matched with the separators the two telephone patterns admit removed, so it is found in each notation those patterns admit, bare or after a URI's scheme; that the scan decodes nothing, so not every form the register recognises is read; and names two such forms. M:338-341 says the same. Section 5 holds my measure: every probed notation the register recognises within those patterns is found, and each named unread form is unread.
  - **A2 cured.** M:58-60 states no wall time; M:317-319 states the recorded TIMING FAULT as a label, no cause. M:76-78 already says the wall is measured per run and never asserted; the two agree.
  - **A3 cured** item by item: M:141 "the campus's fixtures name"; M:152 "among them"; M:286 "`SEPARATORS` is matched by hand"; M:159 "this module's code at its doored head"; M:90, M:98-99, M:303 "at this unit's base" / "the base"; plus the dating sentence M:24-25.
  - **A4 cured.** man:17-23 and man:136 now say the cure re-worded the docstring and comments and that the docstring-stripped tree equals the doors'; `grep -n -i 'one change'` over the manifest prints one line, man:475, the A4 row saying those rows were re-worded. A diff of the rows by door and id (`git show ee3cc7272:` against T, by `tomllib`) gives the changed rows: 6942 A4, 6980 A1, 6981 A1-A5.
  - **A5 cured.** `grep -n -i 'pager wire'` over M, the manifest and the texts prints only the quoted heading of 7162's A5 (land-msg.txt:105). M:61-64 and man:141 say "never delivered".
  - **A9 is unchanged and left with the hand,** by its row (land-msg.txt:109); 7160 still has no save. See A8.
  - **Neighbours.** I read every sentence around each cure hunk. None is made false; the one loose word I found is A3.

## 2. The module on the merged tree (mandate 2)

- **The tree** (`scripts/merged.sh`, 7162's, re-pointed; `evidence/merged.txt`): `merge exit=1 conflicted [ARCHITECTURE_MAP.md ] hunks 1`; the hunk taken from main's side and regenerated by the tree's own tool, as the row says; `merged commit d686f58e0a71781526aaf3ee7d4b06f1115ad0d8 … parents 077d44bcb… 33c14eecc…`, never pushed; `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`; `paths differing from main: [ARCHITECTURE_MAP.md packages/spine/tests/test_journey_2_failure_unavailable_staff.py tools/landing/manifests/j2-unavailable.toml ]`, numstat `2 1`, `814 0`, `523 0`. The map's diff is the file count and the module's row, the dry's "1 row(s) the unit added kept".
- **The load at start,** `uptime` at 12:35Z: `load averages: 202.77 172.48 168.79` (`evidence/load-start.txt`); the driver's pre-line at 12:35:26Z reads `load 199.59 172.80 168.95 … oracle 0 gate-active no`. At 12:51Z `uptime` read `250.78 248.26 218.85`.
- **The run,** macOS, `SPINE_TEST_WORKER=7177`, Python 3.14.3, GATE-ACTIVE absent, oracle count `0`, test-agent count `7` (`evidence/tests-test_journey_2_failure_unavailable_staff.txt`): `Ran 1 test in 549.470s`, `OK`, `12:44:47Z test_journey_2_failure_unavailable_staff exit=0`. `grep -c 'TIMING FAULT'` prints `0`, `grep -c -i skip` prints `0`. **M is green over this main.** No red, so no re-run was owed and I ran none. `evidence/tests-end.txt`: `containers before removal []`, `containers after removal []`.
- **No other test, no product path.** The merged tree differs from main in the three paths above alone. M binds `j2` and `loop` as modules (M:288-290), so no other TestCase enters its namespace, and the run counts `Ran 1 test`. Main's one new commit since 7162's base adds J1's module, which M does not import.

## 3. The red-first claim (mandate 3)

The sentence is now man:137 (the brief's lines 128-129 are the prep's numbering), rendered at land-msg.txt:6.
- 7130's red-first tree is `0fa853d90e15de67e1f625afe973407d8f418823`, parents `50c98fca5…` and `be77dcd1c…` (`git log -1`, read by an alternate-objects variable pointing at 7130's clone's object store; nothing written there). `50c98fca5` is an ancestor of main (`merge-base --is-ancestor`, rc 0).
- 7130's item 6 names `escalation.py`, `paging.py`, `console_api.py`, `session.py`, `assign/store.py`, `store/fold.py`. `git diff --name-only 0fa853d90 077d44bcb --` those six prints nothing; over `packages` and `db` it prints four test modules only (AC-1's, J1's, the engine's and M). The pathspec bites: the same six over `7d9185ace..077d44bcb` print `console_api.py`, `escalation.py`, `store/fold.py`. So this main's product bytes equal that tree's.
- **Each clause, as worded:** "measured over the base's product bytes and stays true as that" (M:159-162, dated); "all thirty-six went red, each at the same line" (7162 read 36 of 36 frames from the raw logs; the cure moved no executable line, section 1); "That measure holds of that tree, and it says nothing of a later one" (true, and silent on main); "The cure changed no executable line and ran no sabotage again" (section 1; 7169 says it ran none). **True as worded.**

## 4. Each generated text's truth (mandate 4)

- **What changes** (land-msg.txt:18, banner, log entry). `git rev-list --count 7d9185ace..33c14eecc` 10, `--merges` 0, `Co-Authored-By: Claude Opus 5.5` lines 10, `Landing-Basis` lines 0. `git diff --numstat --no-renames 7d9185ace 33c14eecc`: `2 1` map, `814 0` module, `523 0` manifest, so +1,339 −1 over 3 files, 2 added (`--name-status` `A`, `A`, `M`). "This landing's base is main at 077d44bcb": true.
- **The merge** (land-msg.txt:20-25). Two branch-side paths at the tip's blob, the map resolved by one rule: equal to my merged tree. The hand's paragraph names the engine's rule and says nothing of the other side.
- **The numbers** (land-msg.txt:27). `git ls-files db/migrations | tail -1` is `0133_native_refusal_reaches_triage.sql`; the unit touches nothing under `db` (`git diff --name-only … -- db | wc -l` prints 0). `test_migrations.py:1969` holds 112 and `:1975` holds 64. `tools/stranger_sources.json`'s `files` holds 14 entries and the diff touches none. One `def test_` in M (`grep -c`).
- **The law list** (land-msg.txt:29-39). Door 7083's B1 measure (`scripts/b1_7177.py`, 7162's with its temp folder re-pointed; `evidence/b1.txt`): `B1 out: own-words rulings-file cites 28, outside the law list 0`; `law-list rulings [13, 64, 123, 241, 278, 279, 287, 290]; rulings the texts name [13, 64, 123, 241, 278, 279, 287, 290]; named outside the list []`. I read the first characters of each of the ten cited lines on main: each opens the ruling or rule its row names (rule 36 at `STANDING_AUTHORITY.md:143`, rule 38 at `:158`).
- **The doors** (land-msg.txt:41-46). Door saves named: 18 plus the signing door, 19. Carried 5: 6857, 6971, 6981 (SAFE), 7162 (REFUSED, its B1 heading quoted, `carry.report` `b 1`) and the signing placeholder. The nine held doors named as ending REFUSED each end in that word, and the five other held doors (6848, 6874, 6910, 6930, 6980) end SAFE and are given no ending (`evidence/saves.txt`). So "1 ending REFUSED and 4 ending SAFE" holds once this report fills the placeholder.
- **The records** (land-msg.txt:48, the log entry, the READMEs). Lane 7 (4 door, 3 maker), held 19, so 26 others. The lane's raw save bytes sum to 305,515 (`os.path.getsize` over the 7 rows), under the 400,000 threshold. 7 substitutions over 3 records (6857 3, 6888 3, 6981 1, `subs` in `evidence/saves.txt`). The final maker's save is 25,529 bytes at the dry's digest.
- **The advisories' counts** (land-msg.txt:50). Quoted rows: 6857 13, 6971 13, 6981 6, 7162 12, so 44. Id-only rows: twelve doors with one row each, 6942 two, 6980 four, so 18. 62 rows in all, by `tomllib` (`evidence/coverage.txt`).
- **Glosses of who did what.** land-msg.txt:5 and man:17-23: the first prep's one commit added the manifest (`49ccc9c16`, the manifest alone); the second prep's two commits changed the fold's comment and the manifest (`be77dcd1c`, `ee3cc7272`); the cure's three commits re-worded the module and the manifest (`7e629cde4` the module alone; `705a30c3b`, `33c14eecc` the manifest alone). All agree with `git diff-tree`.
- **Bytes labelled bytes.** Each byte figure in the texts says bytes or sits under a bytes heading in the READMEs.

## 5. The module's own sentences (mandate 5)

I read the docstring and every comment from start to end at T against main's bytes, by 7156's B1 and B2.
- **No line cite stands in M:** `grep -c -E '\.(py|sql|md):[0-9]'` prints `0`. 7156's B2 class cannot hold.
- **No sentence asserts main's state.** `grep -n -w` for main, today, currently, still, now, latest, landed, already, yet: the hits are "main `7d9185ac`" in the red-first heading (dated), the walk's own words, and code. M:24-25 states that what the docstring and comments say of the product, the register or another file is said of the base. 7156's B1 class cannot hold.
- **The product sentences, at the base and at this main.** Since 7160 read them TRUE on `07d9a787f`, main gained no product byte (section 0). Between B and main, three product files moved. Each function M names exists at both (`git grep -c` at each rev: `fold_staging`, `read_stale_tasks`, `open_task`, `sweep_stale`, `resolve_stale_task`, `reassign`, `login` 1 each; `UPDATE spine.escalation_tasks` 1; `page_one_per_subject` 4; `escalation_one_open_per_kind` 2). The `Field(gt=0, …)` on `ack_minutes` and the route's `now + timedelta(minutes=body.ack_minutes)` stand at both (B `console_api.py:3005`, `:3072`, `:3184`, `:3267`; main `:3099`, `:3166`, `:3278`, `:3361`). So does the sweep's `a.ack_deadline < now()` (B `escalation.py:244`, main `:255`). No migration assigns `NEW.ack_deadline`: 0127's two hits are compares.
- **M:78-82 and M:103-104, the two clocks** (7160's seam). True as read. The route stamps on the host's clock and the sweep judges on the database's. If the database runs ahead by the minute, ②'s first clock reading fails; if it runs behind by more than about 30 s, `BOUND` (90 s from the assign) less the minute, ③ fails. "Only a database-clock seam … closes it" refers to the residual of an arm early by under about `MARGIN` on the walked clock. A fixed earliness passes on any clock length, so a second hand-off does not close it, and the sentence holds. The product observation is in A7.
- **The cured privacy sentences, measured** (`scripts/scan_forms_7177.py` and `scripts/scan_forms8_7177.py`, 7162's `scan_forms.py` extended; M's own `needles` and `scan` lifted by `ast` from the merged tree's bytes, run in memory, no value printed; `evidence/scan-forms.txt`, `evidence/scan-forms8.txt`). The seeds are 4 numbers, each 8 digits beginning `1`, and 5 addresses, so 21 needles. For every probe the register recognises:
  - found 4 of 4 (or 5 of 5): the number as written; E.164; `+1` then the two groups with space, `.`, `-` or nothing between; the local `555` and `01xx` groups the same four ways, bare, in prose and after `tel:`; `tel:`, `sms:`, `callto:`, `TEL:` and `mailto:` before E.164 or a dashed form; each address as written, upper-cased, after `mailto:` and `MAILTO:`;
  - the forms M:146-148 names as not read: `tel:` grouped by `/` 0 of 4, by `%2D` 0 of 4; an address with one percent-encoded character 1 of 5, bare and after `mailto:` (the one hit comes through another needle, as 6981 and 7162 noted).
  So "a number is found in each notation those patterns admit, bare or after a URI's scheme" holds over every notation I could build from the patterns, and the named exceptions are unread. Two forms the words do not name are also unread, `tel:` grouped by `_` or `,` (0 of 4 each): see A2.
- **Arithmetic.** M:372-376: 6 × 26 × 16⁻⁷ = 5.8e-7, 5 × 4 × 1e-7 = 2e-6, sum 2.6e-6, four numbers about 1e-5; M:102's 88 % of 60 s is 7.2 s and of 30 minutes 3.6 minutes.
- **M:58-60** "its one wait is the assignment's minute, bounded by `BOUND`": `grep -n sleep` finds one `time.sleep(1)`, inside the poll loop at M:624, which fails at `BOUND`.

## 6. The manifest's typed fields and rows (mandate 6)

- **The basis: `unattended`, with its gloss.** My own reading: it holds. The engine's founder branch needs a numbered ruling's heading, and the unit's directives (A20, A22) are lettered; no sealed path moves, so the kind unlocks nothing. `rulings = "64 241"`: each cite opens its ruling on main (section 4). `checker_moves` says none, and the diff moves no checker.
- **Every disposition row** (`scripts/coverage.py`, 7162's; `evidence/coverage.txt`): `ids in reports 140 ids in rows 140 rows 62`, each of 18 doors `missing [] extra []`. The rows new since 7162 are mine to read:
  - **7162 A1, A6, A7, A8, A12, "noted".** I wrote none of them, and I read each against its text: A1 was about a field of 7162's brief; A6 asked for nothing; A7 said none was owed; A8 claims no more than the report names; A12 holds no finding. **No "noted" row hides an ask.**
  - **7162 A2, A3, A4, A5, "answered by the cure".** Each named change stands at T (section 1).
  - **7162 A9, A10, A11, "left with the hand".** A9 and A11 are root's by their own words. A10's reasons are true as worded under the shipped screen (section 9). A11 asks root for owners; the row passes that on without claiming it is done. I name the owners again in A7.
  - **6981 A2, "answered by the cure".** True by section 5. The row keeps that door's own point, that no field of the eight records holds those forms past the pins. 6981 A1, A4, A5 and 6980 A1, A2 and 6942 A4 now say "the later changes to the module are to its comments and docstring alone, and none of them reaches this". True by section 1. 6980 A3, A6, A7 "answered by the cure": M:141, :152, :286, :341.
  - Of the 49 rows 7162 read, 41 are byte-unchanged; 7 changed (6942 A4, 6980 A1, 6981 A1-A5); 6980's `A2, A3, A6 and A7` row was split into `A2` and `A3, A6 and A7`; and the 12 rows for 7162 are new (row diff by door and id, `tomllib`, ee3cc7272 against T). 6981 A3's new words hold: M:286 and M:338-341 say the list is matched by hand, and `needles` still calls `PHONE` and `FICTIONAL_LOCAL_PHONE`.
- **Lane and not_carried against the population.** `W/STREAMS/L/LEDGER.md` rows for this unit: 7117, 7130, 7160, 7162, 7169 and me. Two sweeps of the briefs for the unit's names, branches and heads (`grep -c`), W/7118-W/7159 and W/7160-W/7179, find 7130, 7160, 7162, 7169 and me beyond 7117. 7162 measured the 25 saves before it (`evidence/population.txt` there). Now there are 27 saves, all placed (`evidence/saves.txt`: `glob matches 25 lane 7 held 19 final M-J2-cure-7169-report.md`; `glob - rows []`). The one in rows and outside the glob is `M-J2-prep-r2-7130-report.md`, by design. 7160 is an investigator across five units, with no save (A8). man:44-46's five workers with no report gain none: every unit since has a FINAL.md, or is me.
- **Each held reason.** Counts under the shipped screen are in section 9. Leading-tilde hits, by 7162's pattern over the raw saves (`evidence/priv.txt`): 6874 1, 6878 2, 6879 1, 6895 6, 6910 23, 6917 3, 6930 7, 6931 3, 6941 3, 6942 2, 6980 3, 6922 1. The temp-folder hit: 6922 1. Main's guard refuses 6910, 6930 and 6947 by the digest-claim class (`evidence/saves.txt`). Each reason's stated ground holds; see A4 on 6879.
- **7130's item 1.** 6807 and 6848 read 2 and 1 under the shipped screen, the reasons' numbers ("read against this unit's base"); 7162 read them NEW 0 against a later main. The reasons are true as worded.
- **The save names.** `M-J2-prep-r2-7130-report.md` and `M-J2-cure-7169-report.md` hold `J2`, lie outside the glob, and are named by the lane row and by `final_maker`. `carry.report` reads them as maker 7130 round 2 and maker 7169. Against the globs of main's eleven other manifests, J1's included, neither name matches, nor do `DOOR-J2-UNAVAILABLE-banner-7162.md` and this report's save name (`fnmatch`, each `[]`). REC's top level holds 27 names with `J2`: the 25 the glob matches and those two. man:28-34 say what the names are.
- **Every other hand sentence, against 077d44bcb.** I read every comment, field and row; none asserts main's state since the base. man:5-8 and man:51-54 are dated to a measure. man:141's "never delivered" is the walk. man:143 is the docstring's limit (A5).

## 7. What the unit says it does not do (mandate 7)

- `exchange/CAPABILITY_LEDGER.md:232` is unchanged from B to main (`git diff --stat` empty). It still says the assignment-ack arm needs a real minute and is not walked, so it lags at this landing. land-msg.txt:114 and the banner say the unit moves no ledger row and that moving it is its own act; neither calls the row wrong.
- The title names a rehearsal. land-msg.txt:9-13 say no product change, no delivered or answered page, no seat binding, no backup, no export, the early-arm limits and the concurrent-answer limit. No text says the path is closed, delivered or complete. "It adds a witness of what the product already does" is exact.
- Each sentence of `what_it_is` has an instrument in M, by 7162's map, and the cure added no claim to it beyond the re-wording: route and clock M:514-516, M:553-573; poll M:598-625; breach M:632-637; redirect, acknowledgement and answers M:726-802; eight records M:129-138. The scan clause, man:135, is worded to the fixtures and the member-contacts table, which `MEMBERS` and `_screen` read.

## 8. The saves (mandate 8)

`scripts/saves.py` (7162's; clone and manifest folder re-pointed) and `scripts/save7130.py`, with main's `carry.report`, `carried_bytes` and `guard`, every guard message withheld (`evidence/saves.txt`):
- All 27 saves read `head-form True blank True body==FINAL True` against W's FINAL.md, 7130's and 7169's included.
- The 7 lane rows read `pin True`, and each typed `last` equals its save's last line (6857, 6971, 6981 `SAFE`; 7162 `REFUSED`). The final maker's digest `72b30c665b3b2d38` equals the dry's pin.
- The glob and the rows match exactly, as section 6 says.
- Carried forms: `guard passes` for all 7 lane saves and the final maker.

## 9. Ruling 241 (mandate 9)

`r241_6509.py`, sha256 `52c7294d196ffd55…` by `shasum`, copied and run unchanged (its M line is the base `7d9185ace`), over `<S>/dryclone`; `scripts/screens.sh`, `evidence/screens.txt`. Counts and classes only.
- **Range mode,** `--frm 7d9185ace…` to T: `FAILING HITS: 13 | by class: {'PRIOR': 13} | T1 0 T2 13 | messages 10`, corpus 18 rulings blobs. No NEW and no BRANCH-MESSAGE row.
- **`--textfile`,** each exit 0:

| file | shipped |
|---|---|
| land-msg.txt, dry/land-msg.txt | PRIOR 3 each |
| banner.txt, banner-wrapped.txt, the joined wrapped banner | PRIOR 2 each |
| log-entry.txt, DRY-STAMP.json | 0 hits each |
| README-doors.md, README-makers.md, README-records-1-doors.md, README-records-1-makers.md | PRIOR 1 each |
| j2-unavailable.toml | PRIOR 6 |

- **The saves,** in saved form, NEW by save. Lane: 6857 0, 6888 0, 6971 0, 6981 0, 7117 0, 7130 0, 7162 0; the final maker 7169 0. Held: 6807 2, 6836 3, 6848 1, 6858 1, 6859 2, 6874 5, 6879 4, 6895 3, 6910 1, 6917 2, 6918 1, 6930 1, 6931 3; 6878, 6922, 6941, 6942, 6947 and 6980 0, and their reasons type no count. Each held count equals the number its typed reason gives, and for the 25 saves 7162 screened, the figures equal its shipped column.

No NEW row stands in any text, the manifest, the 10 messages, any lane save or the final maker's. I printed no span.

## 10. Person data and private references (mandate 10)

`scripts/priv_7177.py` (7162's priv script, re-pointed), main's `carry.guard` over 48 items: the ten texts, the manifest, the 27 raw saves and the 10 messages (`evidence/priv.txt`). Its refusals are 14 raw saves and none of the texts, the manifest or the messages. 12 of them hold the home path that carry redacts, and 6910 and 6930 hold the digest-claim shape alone. Every carried form passes (section 8). Pattern totals over the 48: `email total 0` other than the trailer and the example domains, `phone10 total 0`, `placeholder total 0`; home-path and account hits only in raw saves, all held or substituted at carry. M holds no address or number literal; its identifiers come from the lenders' fixtures. No member-facing word is added: M's strings are test inputs to routes.

## 11. KEEP-BRANCH (mandate 11)

- `git ls-remote` (`evidence/ls-remote-j2.txt`) holds `claude/j2-cure-7169` at T, `claude/j2-prep-7130` at `ee3cc7272…`, `claude/j2-prep-7117` at `49ccc9c16…`, and `claude/p-j2-unavailable-` 6807, 6836, 6859, 6888, 6921, 6922 and 6947.
- `scripts/hexids.py` (`evidence/hexids.txt`) places every hex id that resolves to a commit in my clone, across the ten texts, the manifest, M, the seven lane saves and the final maker's: `resolving 55`. Each id in a text is on an origin ref by `merge-base --is-ancestor` against those tips: T and `33c14eecc33f` on `claude/j2-cure-7169`; `ee3cc7272` and `6f14b4875` on the unit's branches; `d6a048aa` on 6807/6836/6859; `7d9185ace`, `07d9a787f`, `077d44bcb` on main. The cure's `7e629cde4` and `705a30c3b`, named in the final maker's report, are on `claude/j2-cure-7169`. Three ids read `NO ORIGIN REF`: `b00c66c5f`, `d1e12a92e`, `e8b8fca36`, in 7117's report (and quoted in 7162's), whose own Slips say none reached origin.
- No text says a unit commit is on main. Each text names T as the branch's head and the merge's argument. M's one id is `7d9185ac`, on main.

## 12. Earlier doors' classes, swept here

- A hand sentence about main, true at the base and false on a moved main (7123's B1, 7156's B1): none in the manifest; none in M (section 5).
- A file:line cite a move has falsified (7156's B2): none in M; the texts' ten ruling cites open on main.
- A cite outside the law list (7083's B1): 0 (section 4).
- A row's clause a later commit falsifies (7134's B1): the cure re-worded the eight "one change" rows, and `grep` finds none left.
- A universal false of one member (7097's B1, 7162's B1): the scan sentence is now a measured claim over the patterns' notations, with a named non-universal (section 5).
- A cure that breaks a neighbour: none found (section 1).

## 13. The clock at finish

Read at the finish (`evidence/finish.txt`): `2026-11-04T13:05:49Z | claude/j2-cure-7169 at 33c14eecc; main at 077d44bcb; | oracle 0 | marker absent | my containers 0 | dryclone porcelain 0 | merged porcelain 0 | load averages: 217.24 199.20 200.94`. Main did not move in my window, so the base above stands. A landing that moves main past 077d44bcb owes a re-dry and a re-read of these findings against it. GATE-ACTIVE was absent at each check, so I recorded no wait.

## 14. Slips, disclosed

1. **A zsh word-split.** My first diff of the six product files passed them as one unsplit variable, so it matched nothing and `test -e` read them as one missing path. The output gave it away. I re-ran with an array and showed that the pathspec bites (section 3). That first run claimed nothing.
2. **An argument-order error and the same zsh word-split** made my first engine `check` refuse (`the tip 33c14eecc is not in this clone`, before I fetched it) and my first two `dry` calls exit 2 at argparse. Nothing was written; the captures in `evidence/` are the runs after the fix.
3. **Person data in my terminal.** One `git log --format=%an` over the unit's commits printed the commit author's name, a real person's. I copy it nowhere; here it is named by class only.
4. **I read 7130's clone's objects,** in its folder under the worktrees directory, through `GIT_ALTERNATE_OBJECT_DIRECTORIES` and `rev-parse`, to read `0fa853d90`, as 7162 did. Nothing was written there.
5. **`scan_forms_7177.py`'s NANP probes** assumed ten-digit numbers, but the seeds are eight digits, so those probes built strings that are not the seeds' notations. They are harmless: every one the register recognised was found. `scan_forms8_7177.py` probes the seeds' real shapes; section 5 rests on both.
6. **My clones and worktree check out whole trees,** walled names included. I opened none; my searches named files or used name filters.
7. **The errors ledger** I read at its curated index (§8.8) after my first commands and before any record, not at its whole length.
8. **What I printed to my terminal to judge:** the dry's texts, M, the manifest, 7162's and 7169's reports, 7160's J2 table, and the first fourteen characters of each cited ruling line. Beyond file names, the texts' and the manifest's own words, and code identifiers, none of it is copied here.

## 15. This report, screened

I screened this file in its saved form (the save header line, a blank line, then these bytes) with `scripts/selfscreen.sh`: `r241_6509.py --textfile` (shipped), main's `carry.guard` under this report's save name, and counts of the home path, the account name, the users folder, leading tildes and temp folders. Its result lines over the final form are in `evidence/self-screen.txt`: ruling 241 `FAILING HITS: 4 | by class: {'PRIOR': 4}`, no NEW; `guard passes`; every count 0. The first run stopped at the guard, because I passed it bytes where it takes text; I fixed the call and re-ran it. The ruling-241 line was the same both times.

## BLOCKING

**None.**

## Advisory

- **A1. The texts quote 7162's B1 heading in the present tense, of a sentence the cure removed.**
  - banner.txt and land-msg.txt:45 quote "M says its scan covers every form the register recognises; …" as door 7162's, "its first read", REFUSED. It is that door's words about `ee3cc7272`, attributed and labelled, and the WHAT IT IS paragraph and the 6981 A2 row say the cure re-worded that paragraph. That is the engine's form, and 7171 read the same of J1. No finding.
- **A2. The named unread forms are examples of a wider class.**
  - M:146-148 names `/` and `%2D` groupings and a percent-encoded address. `tel:` grouped by `_` or `,` is recognised by the register and also unread (0 of 4 each). The frame "not every form … is read" is a non-universal and stays true, and "Outside the claim … those forms" reads as the unread class. A later touch could say "for example".
  - "an address with a percent-encoded character, is not" read: 1 of 5 such forms is still found, through another needle. That is the conservative direction, and 7169 names it.
- **A3. M:338-339 says the two patterns admit "whitespace".** `pii.PHONE` and `FICTIONAL_LOCAL_PHONE` admit the space character only (`[ .-]`). A tab-separated local form is recognised by neither (0 of 4), and `\s` in `SEPARATORS` removes more than the patterns admit. The comment is loose, and no claim turns on it.
- **A4. 6879's held reason names the screen alone; its raw bytes also hold one leading-tilde hit by 7162's pattern.** The reason's stated ground is true, so it is not false. 7162 counted tilde lines by a different measure and did not list 6879. I did not read the hit's context.
- **A5. man:143's "only a database-clock seam …, or a second hand-off on a longer clock, would close them" is distributive.** The seam closes the under-`MARGIN` residual, and a second hand-off closes the borrowed-constant arm, as M:103-108 says. Read jointly, it would say a second hand-off closes a fixed early arm, which it does not. I read it distributively, as the bullet's two subjects invite.
- **A6. Load.** M was green at a 1-minute load of 199.59 rising to about 250, in 549.470 s, the longest run on record (7162 260 s, 7169 439 s, 7130 323 s and a red at 490 s). One green run says nothing of steadiness under the gate's load. Root's gate should re-read a red here, not assume it.
- **A7. Product observations with no owner I could establish** (`grep` of PENDING and DECISIONS for the seam's words found none; 7162's A11 read the same):
  - **The two clocks on one deadline:** the assign and redirect routes stamp `ack_deadline` on the host's clock (`console_api.py:3166`, `:3361` on main) and the sweep judges it on the database's (`escalation.py:255`). Skew moves a real ack clock early or late. M:103-104 names the database-clock seam as the only close. Owner: not established.
  - **The one-minute ack fixtures:** an arm keyed on a borrowed minute passes here and in `test_stale_clock` (6942's A1); a second hand-off on a longer clock would refuse it. Owner: not established.
  - **Ledger :232 lags at this landing** (section 7). 7162 recorded that root's PENDING names WP0 and the door session for that class; I did not re-read it.
- **A8. 7160's report is not in this unit's records.** It reads this module's sentences at `ee3cc7272`, before the cure, and names no held text. The population clause "the hand saved and this manifest names" stays true. Whether an investigator across five units belongs in a lane is root's (row 7162 A9).
- **A9. The dating sentence M:24-25 is one blanket for every product sentence.** It makes each true in any landing order if true at the base. I checked the named symbols and clauses at B and main (section 5), and earlier doors read the module over B. I did not re-read each product sentence against B's bytes line by line. 7169 offered the next door this choice (its "For root" item 3), and I accept the blanket form.

## Could not verify

- M on Linux Python 3.12 over this main: I ran macOS Python 3.14 only, as the brief names. The gate and CI judge the rest.
- The whole suite, `test_landing_engine`, `test_archmap`, `test_pii`, `test_fictional_register` and `test_suite_integrity` on this merged tree: not run; the brief does not name them. 7169 ran the engine's and the fictional-register suites over `07d9a787f`.
- M's steadiness under load from one green run; the cause of 7130's recorded TIMING FAULT beyond its label.
- Any sabotage on this main: I re-ran none. The product-byte equality in section 3 is why I expect 7130's reds to carry, and that is not a measurement.
- Each product sentence of M against B's bytes line by line (A9).
- Root's `run`, `gate` and `records`, CI's verdict, and the placeholders this report fills.
- Each held report's NEW row being a true quotation: I printed no span.
- Which later unit moves ledger :232, and who owns the two-clock seam.
- Whether any CI review exists on this unit: I made no GitHub query beyond `git ls-remote`.

SAFE
