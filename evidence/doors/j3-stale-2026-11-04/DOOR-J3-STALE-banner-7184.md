*Saved verbatim from the report of door 7184 on J3-STALE; nothing below this line is added or removed.*

#7184 — DOOR (banner, the signing door): J3-STALE's dry package on main 8d58c293a, tip 60b4fba78 — SAFE

PACKAGE e78c879db12ed06b

Worker 7184, a banner-vantage door in stream L under root 6319. I made no part of the module, its preps or its cure, and judged no earlier round of it. I checked the brief's sha256 with `shasum -a 256` before reading it, and it printed the value I was given. STARTED records 2026-11-04T15:31:54Z, so my mandatory stop is 18:01:54Z. Times are UTC from the system clock. I read whole: the module at the tip, the manifest, every generated text, 7163's report (the final maker, `M-J3-cure-7163-report.md`, 23,118 bytes as saved, sha256 16 hex `1f29651ec641101c`, the dry's FINAL MAKER line), 7160's report, and the Advisory section of each of the 13 door saves; and the models the brief names at 7177's report and brief.

**Verdict in one line.** I sign. My dry gives root's ten files byte for byte; the docstring-stripped syntax tree of the module at the tip equals the doored head's, positions included; all 22 of the module's line cites land at the commit its new last line names; the module is green over this main on macOS; and I found no generated figure, cite, gloss, row, save, guard result or screen row that is false. Advisories follow.

Notation. `<S>` is my scratch folder (`<scratchpad>/7184`), holding `<S>/clone` and `<S>/dryclone` (fresh clones of main from origin, objects borrowed by `--reference` from the hand's common store, where I wrote nothing) and `<S>/merged` (a worktree of `<S>/clone`, never pushed). `<E>` is root's folder `landing-j3s-6319`. B is the base `7d9185ace`, T the tip `60b4fba78`, D the doored head `c8b1370e3`, M the module (M:n a line at T; the line count is 294 at D and T, so M:n holds at both), man:n a line of the manifest at T. Scripts and captures are under this report's folder, `scripts/` and `evidence/`, home paths masked.

## 0. The package is root's

| item | command, then result |
|---|---|
| refs on origin | `git ls-remote https://github.com/librationhq/platform.git` at 15:32Z and at finish (section 12): `claude/j3s-cure-7163` at `60b4fba78a81a16e684737ba9d50256043beaa73`, `main` at `8d58c293aef9b1041783ec15ff0bfb449e4902cf` |
| my clones | `git clone -q --reference <hand's common git dir> --branch main --single-branch`: `clone=0` twice; HEAD `8d58c293a…` in each; the three unit branches fetched from origin, `fetch=0` |
| the base | `git merge-base 8d58c293a 60b4fba78` printed `7d9185acef112b0da5b3123350f9de6e9428066c` |
| the manifest copy | `git show 60b4fba78:tools/landing/manifests/j3-stale.toml`, then `cmp` against `<E>/j3-stale.toml`: `cmp manifest=0` |
| my `check`, main's engine | `PYTHONPATH=<S>/dryclone python3 -P -B -m tools.landing check --manifest … --clone <S>/dryclone --hand <the hand> --tip 60b4fba78…`, exit 0: `CHECK: every pre-merge refusal passed for J3-STALE on main at 8d58c293a; register entry 44 is next; nothing written` (the brief's line; `evidence/check.txt`) |
| my `dry`, main's engine | exit 0, the PACKAGE above; 120 banner lines plus 1 blank at fix_plan.md line 19 (longest 78); the entry after the log's line 1783; the code PR 99,361 bytes; `The records lane: 5 reports in 1 part(s).` (`evidence/dry.txt`); `<S>/dryclone` porcelain 0 after |
| against root's | `find -type f` prints 10 on each side; `cmp -s` of each of root's ten files against mine: ten `cmp=0` lines (`evidence/cmp-out.txt`) |

**The base I read the hand's sentences against is main 8d58c293a.** `git rev-list --count 7d9185ace..8d58c293a` prints 16. Since 7160's and 7163's main `07d9a787f`, main gained J1-AMBIGUITY and J2-UNAVAILABLE, whose paths are the map, the two journey modules and manifests, their carried reports and READMEs, fix_plan.md and the log (`git diff --name-only 07d9a787f 8d58c293a`, 15 paths): no product path. Between B and main, the files the module cites that moved are `console_api.py` (numstat `105 11`) and `test_living_loop.py` (`57 2`); `confession.py`, `compose.py`, `session.py`, `db_util.py`, the ledger, `DOOR-4551.md`, journey 3's module and the route-guard suite are unmoved.

## 1. The carry (mandate 1)

- `git diff --name-only c8b1370e3 60b4fba78` prints `ARCHITECTURE_MAP.md`, the module and the manifest; numstat `2 1`, `3 3`, `486 0`.
- `git log c8b1370e3..60b4fba78`: four single-parent commits, by `git diff-tree --name-only`: `25f0f8eee` the map and the manifest (7118); `46749bcdc` the manifest (7131); `720bbc099` the module (7163); `60b4fba78` the manifest (7163). The module's blob is `3e10a1dca…` at D and at `46749bcdc`, and `c04cbdc9a…` at T (`rev-parse`).
- `scripts/ast_7184.py` replaces the first string statement of the module, of each class and of each function by `pass`, then dumps (`evidence/ast.txt`): `c8b1370e3 docstrings 1 noattr 9e2d05b4df3ceea0 attr bcfce7e02a7d6546 lines 294`; `60b4fba78 docstrings 1 noattr 9e2d05b4df3ceea0 attr bcfce7e02a7d6546 lines 294`; `noattr equal True attr equal True`.
- The comparison bites, in memory on D's source: `bite docstring-only edit equal True`; `bite first code 401->403 equal False`.
- **No executable change.** `git diff -U0 c8b1370e3 60b4fba78 --` the module prints three hunks: M:96 (the docstring's last line) and M:110-111 (a `#:` comment). Comments do not reach the AST; the diff is the proof for M:110-111, and it replaces two comment lines with two.
- **Form A holds.** M:96 now reads that each `file:line` above names the lines of commit `7d9185ace`, this unit's base. `scripts/cites_7184.py` prints each of the module's 22 cited spans at a rev (two fixture lines, a DSN and a session secret, by a token test only, never printed). At B every one of the 22 holds the thing its sentence names: I read each span (`evidence/cites.txt` keeps only the comparison). Comparing each span at B and at main: `cites 22 cited span equal at base and main 9 differs 13`, the 13 in `test_living_loop.py` and `console_api.py`, the same 13 7160 lists. `7d9185ace` is on main, so a reader can open it. The old M:96 sentence, the module GREEN at main's bytes, is gone, and no other sentence of M claims a run on main (`grep -n -i -w` for main, today, currently, still, now, green, latest, landed, already, yet: the hits are "latest sign-in" at M:18, :23, :25 and :191, `NOW` at M:59, "found now" and "still" in M:155 and M:159's comments on the snapshot's own query, `datetime.now` and `unittest.main()`).
- **7163's For root item 4, M:52-61's undated neighbour sentences, read against 8d58c293a.** By my reading each holds on this main. Journey 3's module and `test_console_route_guard.py` are unmoved since B (`git diff --stat` empty). In `test_living_loop.py`, the B..main diff adds an import, `CAMPUS_TZ`, `_quiet_window_covering`, the quiet-hours leg's window and one new TestCase; it leaves the ⑩ loop, its two response-field assertions, `NOW`, the `_beat` call that passes it, the `window_at` stub, the fixture secret and `_sign_in`'s jar-clearing as they were. M:12-31's claims about `SEAT`, `OTHER_SEAT` and `_sign_in` hold here too. They are not dated, so a later landing that moves those neighbours could falsify them unread (A2).
- **Neighbours of the cure.** M:94, the table's last row, and M:97, the docstring's close, are unchanged; "above" in M:96 takes in every cite of the docstring, and the docstring holds no cite read anywhere else. M:112-114's set is unchanged. No cure made a neighbour false.
- **man:143** ("with every docstring stripped, the module parses to the tree its last review's doors read"): round 4's three doors 6896, 6903 and 6904 each open on `claude/j3-stale-approvals-6891` at `c8b1370e3`; true by the AST lines above.

## 2. The module on the merged tree (mandate 2)

- **The tree** (`scripts/merged.sh`, 7177's, re-pointed; `evidence/merged.txt`): `merge exit=1 conflicted [ARCHITECTURE_MAP.md ] hunks 1`; the hunk taken from main's side and regenerated by the tree's own tool, as the row says; `merged commit 4e9f90b4847b52d2270d28b15fa992a714352475 … parents 8d58c293a… 60b4fba78…`, never pushed; `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`; `paths differing from main: [ARCHITECTURE_MAP.md packages/spine/tests/test_journey_3_failure_stale_approvals.py tools/landing/manifests/j3-stale.toml ]`, numstat `2 1`, `294 0`, `486 0`. The map's diff is the file count (173 to 174, 164 to 165) and the module's row, the dry's "1 row(s) the unit added kept".
- **The run,** macOS, `SPINE_TEST_WORKER=7184`, Python 3.14.3, GATE-ACTIVE absent and oracle count `0` before it, test-agent count `7` (`evidence/tests-test_journey_3_failure_stale_approvals.txt`): pre-line `15:33:37Z load 116.55 115.41 125.07 … oracle 0 gate-active no head 4e9f90b48… porcelain 0`; `Ran 1 test in 481.020s`, `OK`, `15:41:45Z test_journey_3_failure_stale_approvals exit=0`; `grep -c -i skip` prints `0`. `evidence/tests-end.txt`: `containers before removal []`, `containers after removal []`. **M is green over this main.** 7163 ran the module over `07d9a787f`, before J1 and J2 landed; this run is over a main that holds both.
- **No other test, no product path.** The merged tree differs from main in the three paths above alone. M imports `test_living_loop` as a module (M:104-105), so no TestCase of it enters M's namespace, the new `QuietWindowHoldsAtEveryCampusMinute` class included, and the run counts `Ran 1 test`. M borrows `LivingLoop`'s methods by attribute (M:121-130); main's change to that file reaches the borrowed `setUpClass` only in `prepare_living_campus`'s timezone write, which now names the same zone by the constant `CAMPUS_TZ`; it changes no borrowed method.

## 3. Each generated text's truth (mandate 3)

- **What changes** (land-msg.txt:23, the banner, the log entry). `git rev-list --count 7d9185ace..60b4fba78` 8, `--merges` 0, `Co-Authored-By: Claude Opus 5.5` lines 8, `Landing-Basis` lines 0. `git diff --numstat --no-renames 7d9185ace 60b4fba78`: `2 1` map, `294 0` module, `486 0` manifest, so +782 −1 over 3 files; `--name-status`: `M`, `A`, `A`. "This landing's base is main at 8d58c293a": true.
- **The merge** (land-msg.txt:25-30). Two branch-side paths at the tip's blob, the map resolved by one rule: equal to my merged tree. The hand's paragraph names the engine's rule and says nothing of the other side.
- **The numbers** (land-msg.txt:32). `git ls-tree --name-only 8d58c293a db/migrations/ | tail -1` is `0133_native_refusal_reaches_triage.sql`; the unit touches nothing under `db` (`git diff --name-only … -- db | wc -l` prints 0). `tools/stranger_sources.json`'s `files` holds 14 entries and the diff touches none. One `def test_` in M. The 112 and 64 anchors are the engine's measure; I read that `test_migrations.py`'s comments name 64 as the RLS count and did not re-run the stripper.
- **The law list** (land-msg.txt:34-44). Door 7083's B1 measure (`scripts/b1_7184.py`, 7177's with its temp folder re-pointed; `evidence/b1.txt`): `B1 out: own-words rulings-file cites 28, outside the law list 0`; `law-list rulings [13, 64, 123, 241, 278, 279, 287, 290]; rulings the texts name [13, 64, 123, 241, 278, 279, 287, 290]; named outside the list []`. 19 of the 28 head a ruling; the 9 that do not are each a `STANDING_AUTHORITY.md` rule cite. I read the first fourteen characters of each of the ten cited lines on main: each opens the ruling or rule its row names.
- **The doors** (land-msg.txt:46-49). Door saves the manifest names: 13 plus the signing door, 14. Carried 3: 6813 (REFUSED, no B heading, `carry.report` `b 0`), 6903 (SAFE) and the signing placeholder. The three held doors named as ending REFUSED (6843, 6869, 6887) each end in that word; the eight other held doors (6811, 6812, 6835, 6842, 6861, 6868, 6896, 6904) end SAFE and are given no ending (`evidence/saves.txt`). So "1 ending REFUSED and 2 ending SAFE" holds once this report fills the placeholder. 6813's quoted opening is its whole heading line (142 characters, under the 240 cut), and 6903's quoted opening names D.
- **The records** (land-msg.txt:51, the log entry, the READMEs). Lane 5 (2 door, 3 maker or investigator), held 15, so 20 others: the 21 saves less the final maker. The lane's raw save bytes sum to 154,317 (`saves.txt`'s five byte counts), under the 400,000 threshold. 6 substitutions in 1 record (6903 `subs 6`; the other four lane saves 0). The READMEs' rows agree with `saves.txt` in every byte count, digest and verdict cell I measured: all but 6903's carried bytes and digest, which are the redacted form; its pre-redaction digest `afe6470845a47f9d` equals the hand's file's.
- **The advisories' counts** (land-msg.txt:53). Quoted rows: 6813 3 and 6903 4 (its A2-A4 in one row), so 7. Id-only rows: 47. 54 rows in all, covering 56 ids (`evidence/coverage.txt`).
- **Glosses of who did what.** land-msg.txt:8 and man:16-24: the first prep's one commit added the manifest and regenerated the map (`25f0f8eee`, those two paths); the second prep's one commit changed the manifest alone (`46749bcdc`); the text cure's commits changed the module's last docstring line, one comment, and the manifest (`720bbc099` the module alone; `60b4fba78` the manifest alone). All agree with `git diff-tree`. man:157's "the one that read the doored head said none does": 6904 read D and its heading line 7 answers ruling 64(b) NO, with BLOCKING **None.**
- **Bytes labelled bytes.** Each byte figure in the texts says bytes or sits under a bytes column in the READMEs.

## 4. The manifest's typed fields and rows (mandate 4)

- **The basis: `unattended`, with its gloss.** My reading: it holds. The engine admits a founder basis only from a numbered ruling's heading, and the directives this unit was built under are lettered; no sealed path moves, so the kind unlocks nothing. `rulings = "64 241"`: each `[[basis.cites]]` opens its ruling on main (`## 64 · `, `**Ruling 241 — `; section 3). `checker_moves` says none moves, and the diff moves no checker.
- **Every disposition row** (`scripts/coverage.py`, 7177's, glob re-pointed): each of the 13 doors `missing [] extra []`; `ids in reports 56 ids in rows 56 rows 54`. I read each row against its door's Advisory text:
  - Every "answered by a later cure" row names a change that stands in M at T: the sorted-list `approvers()` (M:275-281), the whole-database snapshot (M:154-176), leg A's equal-count control (M:211-219), the count-only red row (M:94), the does-not-see list naming the system catalogs, a write after the response, sequence values and advisory locks with the lease (M:39-44), the seams sentence naming `NOW`, the prompts, `window_at`, the session secret and no wire (M:57-61), the neighbours clause naming both response fields and the signed call (M:54-56), the upgrade comment (M:157-159), and the D1y row naming `api/session.py` (M:77).
  - Every "left as worded" row is true of its door's text: 6813 A2 and 6843 A1 (a forged cookie, refused by `test_console_route_guard` per 6843's measure); 6842 A4 (M:132-133's comment); 6903 A1 (6904's A2 measured that shape green in M and red in `test_console_approve`); 6903 A2-A4 (the cure's hunks are M:96 and M:110-111, none of M:52-53, M:189 or M:77-78, and 6903's §6 reads every docstring sentence and every comment TRUE); 6903 A5; 6904 A1 and A2 (both limits stand at M:26-31 and man:148).
  - **No "noted" row hides an ask that this unit owed.** Two carry an ask to root that the row does not say was met, and neither is this unit's to do: 6869 A1 (its "FINDING FOR ROOT F1", the advisory lease; M:40 names it) and 6887 A5 (whether byte copies may stand in a precheck's evidence). See A3.
  - Every "left with the hand" row (6811 A4, 6812 A4, 6843 A2, 6904 A5) is true as worded.
- **Lane and not_carried against the population.** `W/STREAMS/L/LEDGER.md` registers 7118, 7131, 7160 (an investigator across five units), 7163 and me for this unit by name. A sweep of every brief under W from 6700 to 7199 for the unit's names, branches and module finds 24 folders besides mine: the 17 earlier reports (6803 to 6904) and 7118, 7131, 7160 and 7163, each with a FINAL.md, and 6866, 6867 and 6884, whose folders hold only a brief, an admission and a registration (`ls`). Those three are the header's "two doors withdrawn … and one precheck … stopped" (man:53-55): 6866 and 6867 are round-2 doors and 6884 a round-3 precheck by their headings. So the 21 reports with a FINAL.md are the 20 the manifest places and the final maker, and my report is the signing door. `evidence/saves.txt`: `glob matches 20 lane 5 held 15 final M-J3-cure-7163-report.md`; `glob - rows [] rows - glob []`; `final in glob False`.
- **Each held reason, against the bytes.** Ruling 241 NEW by save, read at the base (section 6): 6803 2, 6811 1, 6812 1, 6835 3, 6842 0, 6843 0, 6850 3, 6861 4, 6868 0, 6869 18, 6877 7, 6887 2, 6891 2, 6896 2, 6904 2. Leading-tilde lines (a tilde then a slash, not inside a word or path): 6835 line 5, 6842 line 9, 6843 line 5, 6850 line 5, 6861 line 5, 6868 lines 5 and 11, 6869 line 5, 6877 lines 5 and 17, 6904 line 5; line 5 is each report's opening paragraph. Main's guard refuses 6812 (person-data class) and 6877 (account-name class) in raw form. Each reason's count and class equals those: "one stretch" 6811, "one run" and the phone shape 6812, "three of its passages" and a tilde 6835, a tilde and nothing else 6842, 6843 and 6868 ("two of its lines"), "three runs" and a tilde 6850, "four passages" and one tilde line 6861, "many runs" and a tilde opening 6869, the account name, runs and "two lines" of tildes 6877, "two of its passages" 6887, "two phrases" 6891, "a pair" 6896 and 6904, "two runs of its prose" 6803. 6803, 6891 and 6896 also hold the home path, which carry would substitute; their reasons name the screen alone, which is true. 7131's For root item 1 says four of these read NEW 0 against `50c98fca5`; each reason says "read at the unit's base", and at the base they read as above, so the reasons are true as worded.
- **7160 in the lane (7163's For root item 2).** Its sentences about main are dated by its own section 0: "current main" and "today" are `07d9a787f`, read at its start and finish, and its section 10 says a landing past that owes its tables again. Against 8d58c293a: since `07d9a787f` main moved no product path (section 0), so its product readings hold; its J2 rows read J2 at `ee3cc7272`, by its own notation, and say nothing of J2's later cure; its section 9's "J2's :232 and J3's :337 will lag" is now true of :232 (ledger unmoved since B); its BEAT-CLOCK-2 rows hold, since BEAT-CLOCK-2 has not landed and `worker.py` and `send.py` are unmoved since B (`git diff --quiet` exit 0). I found nothing it carries into main that is false of main as it dates it. See A1.
- **Root's re-reading, man:143, :152 and :444.** man:143 is section 1's AST claim; man:152 is a statement of how the module's cites are read, now true by M:96; man:444 says the preps do not touch the module and the cure does not reach 6903's A2-A4 sentences, true by section 1's diff. None asserts main's state since the base. **Every other hand sentence, against 8d58c293a.** man:138 and man:147 are dated to the base ("at this unit's base", "measured there"; 6903 measured its sabotages with main at `7d9185ace`, its line 11); man:38-41 and man:43-45 describe saves; man:53-65 describe folders and the older record. None asserts main's state since the base.

## 5. What the unit says it does not do (mandate 5)

- `exchange/CAPABILITY_LEDGER.md:337` (G-J3-f) is unchanged from B to main (`git diff --quiet` exit 0) and still reads RED with the witness owed. land-msg.txt:12 and the banner say the landing moves no word of it and that moving it is a separate change; neither calls the row wrong. `:233`, J-3.stale-approval, is the ledger's journey row, and no text says it is closed.
- The title says a new end-to-end test refuses journey three's forged approvals; each clause after the colon is a leg's assertion (M:199-222, M:239-250). land-msg.txt:10-18 name the two limits on the session's own handle, what the snapshot does not see, the response-only read of the authorizing seat, the cookieless-only call, no real model or wire, the dated cites, and five things out of scope including the expiry fence and the sealed-expiry question. "No route, organ, table or existing test changes: the product behaves as it did before this landing" is exact. No text says the stale-approvals path is closed, fenced or complete.
- Each sentence of `what_it_is` has an instrument in M: two live sessions M:199-206; the control M:207-219; the cookieless confession and the snapshot M:239-250; the signed call M:252-264; the beat, the export 401 and the verifier M:269-273, M:275-290.

## 6. The saves (mandate 6)

`scripts/saves.py` (7177's; manifest, tag and roles re-pointed), with main's `carry.report`, `carried_bytes` and `guard`, every guard message withheld (`evidence/saves.txt`):
- All 21 saves read `head-form True blank True body==FINAL True` against W's FINAL.md, the header naming the role as door, maker or investigator.
- The 5 lane rows read `pin True`, and each typed `last` equals its save's last line (6813 `REFUSED`, 6903 `SAFE`). The final maker's sha256 `1f29651ec641101cabb4ad9944a502b2dc42482f1a6324f849adfeb1d07c85ec` equals DRY-STAMP.json's.
- The glob and the rows match exactly (section 4).
- Carried forms: `guard passes` for all 5 lane saves and the final maker.

## 7. Ruling 241 (mandate 7)

`r241_6509.py`, sha256 `52c7294d196ffd55…` by `shasum`, copied and run unchanged (its M line is the base `7d9185ace`), over `<S>/dryclone`; `scripts/screens.sh`, `evidence/screens.txt`. Counts and classes only.
- **Range mode,** `--frm 7d9185ace…` to T: `FAILING HITS: 13 | by class: {'PRIOR': 13} | T1 0 T2 13 | messages 8`, corpus 18 rulings blobs. No NEW row.
- **`--textfile`,** each exit 0:

| file | shipped |
|---|---|
| land-msg.txt, dry/land-msg.txt | PRIOR 7 each |
| banner.txt | PRIOR 5 |
| banner-wrapped.txt, the joined wrapped banner | PRIOR 2 each |
| log-entry.txt | PRIOR 1 |
| README-doors.md, README-makers.md, README-records-1-doors.md, README-records-1-makers.md | PRIOR 1 each |
| DRY-STAMP.json | 0 hits |
| j3-stale.toml | PRIOR 11 |

- **The saves,** raw, NEW by save. Lane: 6813 0, 6903 0, 7118 0, 7131 0, 7160 0; the final maker 7163 0 (PRIOR 5). Held: as in section 4.

No NEW row stands in any text, the manifest, the 8 messages, any lane save or the final maker's. I printed no span.

## 8. Person data and private references (mandate 8)

`scripts/priv_7184.py` (7177's, re-pointed), main's `carry.guard` over 40 items: the ten texts, the manifest, the 21 raw saves and the 8 messages (`evidence/priv.txt`). Its refusals are 7 raw saves (6803, 6812, 6877, 6891, 6896, 6903, 6904) and none of the texts, the manifest or the messages; of those, 6903 is in the lane and its carried form passes (section 6). Pattern totals over the 40: `email total 0` beyond the trailer and the example domains, `phone10 total 0`, `placeholder total 0`; home-path, account, users-folder, tilde and temp-folder hits only in raw saves. The one lane save with a temp-folder hit is 6903's line 240, a search pattern that names a system folder and a scratch folder's name beside the home path that carry masks: the sentence man:38-40 describes, holding no path into either folder. M holds no address or number literal; its seats, residents and texts are the living loop's fictional fixtures. No member-facing word is added: M's strings are test inputs to routes.

## 9. KEEP-BRANCH (mandate 9)

- `git ls-remote` (`evidence/ls-remote-j3.txt`) holds `claude/j3s-cure-7163` at T, `claude/j3s-prep-7131` at `46749bcdc…`, `claude/j3s-prep-7118` at `25f0f8eee…`, and `claude/j3-stale-approvals-` 6803 (`7be346692…`), 6850 (`6af036c7f…`), 6877 (`10ac161aa…`) and 6891 (`c8b1370e3…`).
- `scripts/hexids.py` (7177's, re-pointed; `evidence/hexids.txt`) places every hex id that resolves to a commit in my clone, across the ten texts, the manifest, M, the five lane saves and the final maker's: `resolving 37`. The ids in the generated texts are T, `c8b1370e3` (6903's quoted opening), `7be346692` (6813's), `7d9185ace` and `8d58c293a`: the first three on the unit's origin branches, the last two on main. All eight unit commits are ancestors of `claude/j3s-cure-7163`.
- Ids in the lane saves not on those refs, placed against all 516 origin heads (`evidence/hexids-other.txt`): `5bb7ca7cd`, `83a6e114e`, `be77dcd1c`, `e64a43d09`, `ee3cc7272` (other units' heads, in 7160's report) and `e4e718aea` (in 7131's) each sit on at least one origin head; `06ed5c719` and `b0263cdcb`, in 7118's report, sit on none, and its slips 1 and 5 say both were amended away before any push.
- No text says a unit commit is on main. Each text names T as the branch's head and the merge's argument.

## 10. Earlier doors' classes, swept here

- A hand sentence about main, true at the base and false on a moved main (7123's B1, 7156's B1): none in the manifest; none in M (section 1).
- A file:line cite a move has falsified (7156's B2): the 13 moved cites are now dated by M:96 and land at B; the texts' ten ruling cites open on main.
- A cite outside the law list (7083's B1): 0 (section 3).
- A row's clause a later commit falsifies (7134's B1): man:444 was re-worded for the cure; I read every row against T (section 4).
- A universal false of one member (7097's B1, 7162's B1): the module states its limits as named shapes, and its two universals ("every ordinary table of every non-system schema", "every tenant's rows") are what the snapshot's query and its superuser connection do (M:161-175, M:45-47).
- A cure that breaks a neighbour: none found (section 1).

## 11. Slips, disclosed

1. **The engine's module path.** My first `python3 -P -B -m tools.landing --help` failed with `ModuleNotFoundError`, since `-P` drops the working folder; every engine run after it set `PYTHONPATH` to `<S>/dryclone`. Nothing was written.
2. **A bite that did not bite.** My first AST bite replaced the first `401` in the file, which is in the docstring, so it read `equal True`. I re-wrote it to edit the first `401` after the docstring; the line in section 1 is that run's.
3. **A bare `====` under zsh** in one read-out command printed `=== not found`, and that command's last part did not run; I re-ran the README read alone.
4. **A slow placement.** My placement of the lane's remaining ids against all origin heads outran the tool's two-minute window and finished in the background; its output is `evidence/hexids-other.txt`.
5. **My clones and worktree check out whole trees,** walled names included. I opened none; my searches named files or used name filters.
6. **What I printed to my terminal to judge:** the 20 non-fixture cited spans at B, M, the manifest, the 13 doors' Advisory sections, the generated texts, 7160's and 7163's reports, the first fourteen characters of each cited ruling line, and one masked 100-character context of 6903's line 240, which held a scratch-folder component name. Beyond file names, the texts' and the manifest's own words, and code identifiers, none of it is copied here.
7. **One capture masked after the run.** `evidence/tests-test_journey_3_failure_stale_approvals.txt` held one library-warning line with the home path; I replaced the home path with `<HOME>` by `sed` (1 substitution) and changed nothing else.
8. **The errors ledger** I did not re-read in this run; I relied on its rows as the models' reports apply them (braced variables, no `cd` in chains, `test -e` for the marker, captures read before relying on them).

## 12. The clock at finish

Read at the finish (`evidence/finish.txt`): `2026-11-04T16:01:45Z | refs/heads/claude/j3s-cure-7163 at 60b4fba78; refs/heads/main at 8d58c293a; | oracle 0 | marker absent | my containers 0 | dryclone porcelain 0 | merged porcelain 0 | load averages: 166.73 174.66 182.48`. Main did not move in my window, so the base above stands. A landing that moves main past 8d58c293a owes a re-dry and a re-read of these findings against it. GATE-ACTIVE was absent at each check, so I recorded no wait.

## 13. This report, screened

I screened this file in its saved form (the save header line, a blank line, then these bytes) with `scripts/selfscreen.sh`: `r241_6509.py --textfile` (shipped), main's `carry.guard` under this report's save name, and counts of the home path, the account name, the users folder, leading tildes and temp folders (`evidence/self-screen.txt`). My first draft read `NEW` 1, a run in one clause of my own in the section 1 bullet on 7163's item 4, and one leading tilde, in the pattern I had typed in section 4. I located the run by its line alone, re-worded that bullet, and named the pattern in words; no span of it is here. The final form reads `FAILING HITS: 5 | by class: {'PRIOR': 5}`, no NEW; `guard passes`; every count 0.

## BLOCKING

**None.**

## Advisory

- **A1. 7160's report speaks of "current main" and "today" in the present tense.**
  - Its section 0 fixes both to `07d9a787f`, and its section 10 says a landing past that owes its tables again. A reader of main at a later commit has that anchor in the same file. Its J3 rows describe M:96 and M:110 before the cure. Nothing it says is false of this main as it dates it (section 4).
- **A2. M:52-61's neighbour sentences are undated.**
  - They are true at B and at 8d58c293a (section 1), and no check reads them. A landing that moves journey 3's module, the living loop's ⑩ or its seams could make one false unread. M:96 dates cites, not prose (7163's item 4).
- **A3. Two "noted" rows pass an ask to root that is not this unit's to meet.**
  - 6869 A1 is that door's "FINDING FOR ROOT F1": a cookieless call can hold the confession's advisory lease past its 401 under a sabotage. M:40 names the lease among what the snapshot does not see, and 6869 found no product code holding a lock past its request. 6887 A5 asks whether byte copies may stand in a precheck's evidence. Neither row claims the ask was met.
- **A4. "3 carried door reports read it" counts 6813, which read the first head `7be346692` and ran no test.**
  - The texts quote its opening, which says INCOMPLETE, and give its REFUSED ending, so a reader is told. That is the engine's form.
- **A5. Load.** M was green in 481.020 s at a 1-minute load of 116.55 at start and about 185 at its end (7163 305 s over `07d9a787f`; 7118 84 s over `50c98fca5`). One green run says nothing of steadiness under the gate's load.
- **A6. Product and record observations with no owner I could establish** (I searched nothing beyond the saves and 7160's section 9, which found none):
  - **Ledger :337's own anchor** `console_api.py:1761` lands on unrelated code at B and at main (6811 A4, 6812 A4, 6842 A4, 7160 section 9). The rows leave it with the hand. Owner: not established.
  - **Ledger :337 lags after this landing:** G-J3-f stays RED with the witness owed; the texts call moving it a separate change. Owner: not established.
  - **No durable record of the confession's authorizing seat:** the route reports `authorized_by` in its response only (man:150; 6843 A5 and 6869 A5 call it root's finding). Owner: root's, by those doors' words; whether a task holds it I did not establish.
- **A7. The 112 and 64 migration anchors are the engine's measure;** I did not re-run the stripper over the merged corpus. The unit adds no migration.

## Could not verify

- M on Linux Python 3.12 over this main: I ran macOS Python 3.14 only. The gate and CI judge the rest.
- The whole suite, `test_landing_engine`, `test_archmap`, `test_pii`, `test_fictional_register` and `test_suite_integrity` on this merged tree: not run; the brief does not name them. 7163 ran the engine's and the fictional-register suites over `07d9a787f`.
- M's red table over this main: I re-ran no sabotage. Main moved `console_api.py` and `test_living_loop.py` since B; the table is dated to B by M:96.
- M's steadiness under load from one green run.
- Root's `run`, `gate` and `records`, CI's verdict, and the placeholders this report fills.
- Each held report's NEW row being a true quotation: I printed no span.
- Whether any CI review exists on this unit: I made no GitHub query beyond `git ls-remote`.

SAFE
