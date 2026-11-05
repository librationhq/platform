*Saved verbatim from the report of door 7241 on 2026-11-05; nothing below this line is added or removed.*

#7241 — DOOR (banner, the signing door): FD1-RECUT's dry package on main 5d5786a19, tip f2428e2a6 — SAFE

PACKAGE efd9aefe68d7c954

Worker 7241, a banner-vantage door in stream L under root 6319. I made no part of this unit and judged no earlier round of it. `shasum -a 256` of the brief printed the value I was given before I read it. STARTED records 2026-11-05T06:15:51Z, so my mandatory stop is 10:15:51Z. Times are UTC from the system clock. The final maker's save I read is `M-FD1-RECUT-prep-r3-7235-report.md` (44,719 bytes, sha256 16 hex `c3df9cb33fd161a1`, equal to the DRY-STAMP's `final_maker`), read whole in its source form, its body byte-equal to W/7235/FINAL.md by `scripts/saves.py`.

**Verdict in one line.** I sign. The clause door 7232 refused now says what the code does on every branch the witnesses and door 7214's capture enumerate; the cure's reach is two files; the eleven blobs are equal; the modules I ran read green over this main; no NEW row stands in any text, the manifest or any lane save; I find no sentence in the package that a branch falsifies. Smaller words go under Advisory.

Notation. W is the reviews folder, E root's folder `landing-fd1-6319`, H the hand's checkout, `<S>` my scratch folder. M is main `5d5786a19`, M0 the unit's base `8d58c293a`, T the doored code head `06acc92ca`, X `f00b54b4e`, P `78fd281ee`, TIP `f2428e2a6`. man:n is a line of the manifest at TIP, reg:n a line of `exchange/CHECKER_CHANGES.md` at TIP, msg:n a line of `land-msg.txt`, floor `packages/spine/tests/test_member_surface_floor.py`, RP `web/src/ReportPage.tsx`, SL `web/src/SafetyLine.tsx`. Scripts and captures are under this report's folder, `scripts/` and `evidence/`.

## 0. The package is root's

| item | command, then result |
|---|---|
| refs on origin | `git ls-remote https://github.com/librationhq/platform.git`, named heads, at my start: `claude/fd1-prep-7226` at `f2428e2a672ab275972a5beb681b92b76f0e4bc7`, `claude/fd1-prep-7197` at `f00b54b4e…`, `claude/fd1-recut-7048` at `06acc92ca…`, `claude/fd1-web-4912` at `3c75e9caf…`, `main` at `5d5786a19a56aee17a53020eef65f7562d97033e` (finish: section 11) |
| the base | `git merge-base M TIP` printed `8d58c293a…`. `git rev-list --count M0..M` prints 1, the seating landing. `git diff --name-only M0 M` lists 8 paths and `comm -12` with the unit's 19 prints none (`evidence/reach.txt`) |
| the shape | `git rev-list --parents M0..TIP`: ten rows; `--merges`: 0 |
| the manifest copy | `git show TIP:tools/landing/manifests/fd1-recut.toml`, `cmp` against E's: `cmp-manifest=0` |
| my `check`, main's engine | exit 0: `CHECK: every pre-merge refusal passed for FD1-RECUT on main at 5d5786a19; register entry 44 is next; nothing written` (`evidence/check.txt`) |
| my `dry`, main's engine | exit 0, the PACKAGE above; 129 banner lines plus 1 blank at fix_plan.md line 19 (longest 78); the entry after the log's line 1789; the code PR 246,776 bytes; `The records lane: 10 reports in 2 part(s).`; clone porcelain 0 (`evidence/dry.txt`) |
| against root's | `files mine 12 root's 12 lists-equal yes`, then twelve `cmp=0` lines (`evidence/cmp-out.txt`); both DRY-STAMPs equal |

**How I ran it, in full.** My first `check` refused: `gh pr list` could not resolve `api.github.com` from my shell, `curl` there reading `Could not resolve host`, three tries, while `github.com` answered 200. I overrode nothing. I gave my dry clone a local stand-in origin holding M and TIP by `update-ref`, the form maker 7235 used, and the engine says what that does: `DRY: origin … is rewritten by url.<base>.insteadOf to the stand-in`, `DRY: the open pull requests are read only on a real run`. So my replay read every refusal but the open-PR count; every output byte equals root's. The refs themselves I read from GitHub by `ls-remote`, above and at finish. The open-PR count is root's reading, in E/check-console.txt.

**The base I read the hand's sentences against is main 5d5786a19.** None asserts main's state since the base. A word search over the manifest for main, today, currently, still, now, already, yet, latest, landed, since, next and current, each hit read: each is about this branch's commits, the register's addition, the served page once this lands, or rows this cure wrote; the `main` hits are `web/src/main.tsx`. The merge note disclaims the other side in so many words (man:203). The dated note in the register anchors each cite to M0 or a blob (reg:3248). Dry and bytes bear it out: 18 paths land at the tip's blob and the register by its rule, on M as they would on M0.

## 1. The cure's reach (mandate 1)

`evidence/reach.txt`, my own commands:

- `git diff --name-status P TIP`: `M exchange/CHECKER_CHANGES.md`, `M tools/landing/manifests/fd1-recut.toml`, nothing else. `--numstat`: `3 3` and `70 22`. `git rev-parse TIP^` prints P.
- Register: M0's file has 3,212 lines and is a byte prefix of the file at P and at TIP, the addition is 40 lines, U+00E2 occurs 0 times in it, and the three hunks are `@@ -3216 +3216 @@`, `@@ -3230 +3230 @@`, `@@ -3241 +3241 @@`, each inside the addition.
- **The ten blobs of door 7217's A3 and RP, expected against got at TIP, eleven rows `EQUAL`:** floor `16e03f32ae24`, `web/index.html` `2bfb69ff5303`, `web/src/main.tsx` `77970fb92652`, SL `165b5eaf03eb`, `web/src/router.tsx` `255fa4f7887e`, `web/vite.config.ts` `74fc87293e23`, `web/package.json` `38bc557f3eb0`, `web/package-lock.json` `51c3e4eb46cb`, `web/vitest.config.ts` `cbd3793a678f`, `web/src/tokens.css` `c946619bf4e4`, RP `8da2024ccb5f`. A control with a wrong expected value printed `MISMATCH`. **So door 7217's answer reaches this tip by the condition its A3 states, and the earlier doors' drives read these bytes.**
- `git diff --name-status --diff-filter=A M0 TIP` holds 0 Python test modules. 19 paths; 7 added, 12 modified.
- The replay of the six originals, re-run: `anomalies 0`, `replay register == M + (T - S) True`, `tip register starts with M True`. The next two prep commits: the register and `web/src/a11y.test.tsx`, then the manifest alone (`scripts/pairs.py`, `evidence/pairs.txt`).
- The merged tree is main's engine's own `merge.merge` (`evidence/merged.txt`): `main's file a byte prefix True addition follows it whole True bytes after main's file 18357`, merged `b0a528d64…`, parent M, porcelain 0, `archmap --check exit 0`, tree `88566246d3fe…`, which equals the tree maker 7235 prints.

## 2. The maker's two tables, first (mandate 2)

I read W/7235/FINAL.md whole before my own sweep, then every sentence of `what_it_is`, `what_it_does_not_do`, `what_does_not_change`, `checker_moves`, `merge_note`, `revert`, the gloss, the title, the header comment and the register's 40 lines, whether or not it held a listed word.

**The clause, re-derived branch by branch at TIP (man:183).**

| branch | code | witness I read or ran | the clause | true? |
|---|---|---|---|---|
| parsed, not emergency | RP:133-135, RP:172-176 | `web/src/FrontDoor.test.tsx:51`, `:62`; `web/src/a11y.test.tsx:196-198`; 7214 rows K-O `focusInStatus` True | to the status | yes |
| failed: no network, not ok, not JSON, not an object | RP:122-127, RP:138-140, RP:172-176 | 7214 rows G-J True | to the status | yes, whichever way "completed" is read |
| `emergency_redirect`, admitted or queued | RP:197-209; RP:383-388, RP:441 | `web/src/FrontDoor.test.tsx:181-198`, both dispositions; 7214 rows P-R False | to its heading | yes |
| overtaken or abandoned | RP:124, RP:138 | `web/src/FrontDoor.test.tsx` FD-C departed submission | no completion, not a completed send | yes |
| a contest, and a contest raising an emergency | RP:150-170 (no completion), RP:191-195 | by reading | not a send | yes |

`npx vitest run src/FrontDoor.test.tsx src/a11y.test.tsx` on my merged tree: section 4.

**Root's readings, each my own.** (a) "the app serves": `packages/spine/ride_back.py:120` holds the mark and `:809` prints it in a paragraph, and `git grep -c '<header'` over that file and `packages/spine/api/receipt_door.py` prints no row. So "a member page … in the header", one word alone, would be false on those pages, and "a member page the app serves" is true: in non-test source the mark stands only at `web/index.html:15` and SL:16 outside `web/src/console`, and the frame draws SL:16 only with no standing header. W-MARK's list holds 18 surfaces by my parse. I judge the sentence and it holds. (b) man:183's clause stays bare, and its witnesses are in the carried report's first table, which is in this commit under `evidence/makers/`. A reader of the sentence is told the true thing; nothing false follows from the placement. (c) Each change outside the bound's named list:

| change | read against its branch |
|---|---|
| man:183 the help link's sentence | SL:100-120: a modified click, `target`, `download` or a not-ready app stays native; rejected or settled-elsewhere writes the unconfirmed words at SL:80, SL:97; `web/src/FrontDoor.production-mount.test.tsx` drives both. True; one smaller reading at A2 |
| man:195 the mode rule's two spellings | floor:457 reads exactly those; floor:117, floor:441 name what passes. True |
| reg:3241 "every page `web/` serves" | one HTML file under `web/`; the header is in it; the server's pages are not. True. It is a bullet under maker 7056's note, whose claim is on figures, and the changed words hold no figure |
| man:259 row on 7073 A7 | the entry names 7067, 7073, 7074, 7217, 7214, 7202, 7232, each by worker and head, and says the signer is named elsewhere. True |
| man:211, :343, :409, :415 | each says what moved; I read each move in `git diff P TIP`. True |

**The falsified-words table:** each row I re-read at TIP against `git diff P TIP`. Final maker (man:34, man:162), makers and heads (man:21-27), the name (man:31), save names (man:39-44), the lane order (man:49-50, man:164-173), the Doors line (reg:3230) and the measurer sentence (reg:3216): true. Rows kept as "now": 7067 A4, 7073 A5, 7074 A2, 7214 A8, 7217 A1, A2: each still true, the bullet or sentence it names unmoved or moved as it says. `grep -n -o 'every page'` over the addition prints one line, reg:3241.

**The sweep.** I took no row on trust where a command reaches it, and these are the populations I re-measured for what my verdict rests on:

| universal | population, command | result |
|---|---|---|
| title, man:183 "every/each emergency number" | every 911, 988 and 555-01xx in non-test `web/index.html`, `web/src`, fixture aside; a position test against the enclosing anchor | `hits 34 outside a matching anchor 0`; spelled forms 0; server words on the page, `appeal.HELD`, `UNHELD`, number present False by `ast`. Console: 0 rows |
| man:187 "changes none of them" | `git diff --name-only M0 TIP -- web/src/console design packages/spine/api` | 0; the three paths outside `web/` are the floor, the register, the manifest |
| man:188 "nothing in the gate drives a browser" | `git grep -i` for six browser names over `scripts evals .github tools Dockerfile web/package.json web/vitest.config.ts web/vite.config.ts packages/spine/tests` on the merged tree | two rows, a comment and an unrelated argument; `@vitest-environment` 0; config `environment: 'jsdom'`; floor:124-130 says it |
| man:189 | names of the 19 paths: `.css`, migration, settings 0; `web/src/console` 0; added `style=` 0; non-ASCII on added product lines: only the dash | holds; "no Spanish" rests on reading the added lines |
| man:190 precheck bullet | `W/7202/evidence/tests-r03web.txt`: `Tests  5 failed | 483 passed (488)`, `Test timed out` 4, `AssertionError` 1; redA to redD read 1, 31, 13 and 20 passed; redF, at the base, 20 passed | holds; "consistent with load and does not prove it" carried as the door gave it |
| man:193 | `git diff` as above; the header's words against M0's line by a text comparison: `words equal True` | holds |
| man:195-200 | it( lines by `git diff -U0`: 5 added, 3 removed, `grep -c` 21 and 23; 5 of 5 witness files import the fixture; 6 `FrontDoor.*` files; the contest test's one changed `expect`; three vitest config lines, one gitignore line | holds |
| reg:3218-3219 | floor 306 and 658 lines, digests `6b5fbd62dc8c13b4`, `44b617e5842fc1dd`; pages 1,742 and 647 bytes, digests `945636a10c8c7889`, `8f20baeda094060f`, floor:283, :288 | holds |
| reg:3230 "each ended SAFE", endings | `tail -n 1` of W/7067, 7073, 7074, 7217: SAFE; 7214, 7202, 7232: REFUSED; first lines name the heads the line names | holds |

No sentence the sweep missed falsified by a branch, on my reading.

## 3. Rows, class and location only (mandate 3)

`evidence/range.txt`, positions and lengths only, no span printed. The M-set copy over M..TIP: `FAILING HITS: 13 | by class: {'BRANCH-MESSAGE': 1, 'NEW': 3, 'PRIOR': 9}`. The M0-set copy over M0..TIP: `FAILING HITS: 9 | by class: {'BRANCH-MESSAGE': 1, 'NEW': 3, 'PRIOR': 5}`. The shipped copy over P..TIP, the cure alone: `FAILING HITS: 0 | by class: {}`.

- **The three NEW code rows, unchanged:** `web/src/main.tsx:6` length 24, `:13` length 25, `web/src/FrontDoor.production-error.test.tsx:27` length 24. Each row's only corpus file is `exchange/PRESUMED_RULINGS.md` (raw lines 2769 and 2803, `evidence/newrows.txt`, by character mask). One code identifier, that identifier with one letter, and three ordinary words in a test. Class: the hand's own words in the hand's ledger, outside what ruling 241 is about, as doors 7214, 7217 and 7232 read them. The first two are bound by the pin at floor:288; changing them would be a re-pin. They enter as carried. They are in no text.
- **The four PRIOR rows that main's new record adds:** `web/src/ReportPage.tsx:276` length 26, `web/src/FrontDoor.honest.test.tsx:71` length 26, `web/src/a11y.test.tsx:750` length 33, `:808` length 27, each with `RULINGS_2026-10-29.md` as its one corpus file, and `m_files` 2. By a containment test that prints booleans (`evidence/prior-rows.txt`), each run is on M0's report page and not in the record at M0. So the record landed after these words, quoting the page; the bytes are doored and did not move. Class PRIOR, not a ground.
- **7623 under not_carried:** see section 7. It stays out, and the reason is anchored at the base.

The other five PRIOR rows and the one BRANCH-MESSAGE row are the count door 7232 lists at P; the manifest's row has moved four lines to `:97`, by the header lines this cure adds.

## 4. Run (mandate 4)

GATE-ACTIVE absent and oracle count 0 at each step, no wait line (`evidence/tests-log.txt`). Worker 7241, macOS, on my merged tree, node v26.0.0. Load is the 1-minute average at the start of the step.

| step | start | load | result |
|---|---|---|---|
| `npm ci` | 06:20:10Z | 178.76 | exit 0 |
| floor, Python 3.14.3 | 06:20:24Z | 179.72 | `Ran 5 tests in 4.699s OK` |
| floor, venv Python 3.12.14 | 06:20:30Z | 185.75 | `Ran 5 tests in 2.371s OK` |
| test_fictional_register | 06:20:33Z | 188.89 | `Ran 13 tests in 61.787s OK` |
| test_stranger | 06:21:37Z | 181.44 | `Ran 34 tests in 24.463s OK` |
| test_pii | 06:22:03Z | 184.28 | `Ran 18 tests in 182.382s OK` |
| test_suite_integrity | 06:25:08Z | 205.68 | `Ran 6 tests in 337.575s OK` |
| `npx vitest run src/FrontDoor.test.tsx src/a11y.test.tsx` | 06:30:48Z | 185.62 | `Test Files 2 passed (2); Tests 100 passed (100)`, exit 0 |
| `tools/archmap.py --check` | 06:31:20Z | not read | exit 0, byte-equal to regeneration |
| test_landing_engine | 06:31:20Z | 198.18 | `Ran 125 tests in 1343.237s OK` |

`containers-7241 []`, merged tracked porcelain 0. No red, so no re-run and no run at main were owed. The whole web suite was not owed and I did not run it: no web byte moved, by the digests of section 1. These results say nothing of CI: see Could not verify.

## 5. The protection itself (mandate 5)

I read door 7214's section 5 and `evidence/person.json`, and read each product file at TIP against it. Its drive read the same bytes: the eleven blobs above are equal, and over the unit's 19 paths `paths 19 equal T 16 differ` the register, the manifest and `web/src/a11y.test.tsx`, whose change doors 7214 and 7232 read as comment lines (`evidence/t-blobs.txt`). I drove no browser.

- **Nothing tells a person their help was recorded when it was not.** RP:467 and RP:458-460 render only at `confirmed`; `confirmed` is set only at RP:414, after RP:407-411 require `sealed === true` and a boolean `already_sealed`. In 7214's rows `saysRecordedGuidance` is True on Q alone, the row with the seal confirmed. A failed send's banner says it could not confirm and keeps her words (RP:276-280). "Received." needs a 200, `admitted` and a card id (RP:284-287). Pre-existing words beyond these are carried with 7232's A5, not grounds.
- **No member-facing word enters unseated without its mark.** I read the product diff M0..TIP. `web/index.html:16`'s status and SL:39-40 stand in the header holding the page mark at `:15`; `:24-33` stand above the sentence mark at `:35`; RP:276-280 beside RP:281. The header's line equals M0's line. A program listed the added product lines holding words the base's product files do not (`evidence/t-blobs.txt`, line numbers only): `web/index.html` :21 (a comment), :28, :31, :32; RP :272 (a comment), :276-278. Each stands under the marks just named. On the seating landing: see A3. This report adds no member word.
- **The numbers tap:** section 2's count; 7214's rows read `bareNumbers` 0 in every send row.

## 6. Each generated text's truth (mandate 6)

- **What changes (msg:22):** `git diff --numstat --no-renames M0 TIP` sums `19 2231 175`; each per-file figure stands in the sentence (`per-file figures 19 bad 0`); `--merges` 0; 10 `Co-Authored-By: Claude Opus 5.5`; `Landing-Basis` 0.
- **The merge (msg:24-29):** 18 at the tip's blob: `git diff --stat TIP <merged>` holds, of the unit's 19, only the register's two landing-note lines. msg:29 is the hand's `merge_note`, true (A1).
- **The numbers (msg:31):** entry 44 by `check`; landing notes on M read 37 to 43, the entries before them I did not re-measure; last migration `0133_native_refusal_reaches_triage.sql`, landed by `029dfb7f1`; no `.sql` in the unit; `packages/spine/tests/test_migrations.py:1525` holds 112 and 64; 14 stranger paths, 0 touched; witness calls by `grep -c`: 1, 3, 1, 1, 12, and a11y 23 with 2 `.each`; floor 5 `def test_`; `SEALED` 12 rows, 0 touched.
- **The law list (msg:33-50).** Door 7083's B1 measure (`scripts/b1.py`, `evidence/b1.txt`): `B1 out: own-words rulings-file cites 42, outside the law list 0`; `named outside the list []`; `outside list []`.
- **The doors (msg:52-59).** Saves named: 7073, 7074, 7202, 7214, 7217, 7232 and the signing door carried, 7067 held: 8 and 7. REFUSED 3: 7202, 7214, 7232. SAFE 4 with a SAFE signer. The held 7067 ends SAFE and is given no ending, as the sentence says. Each opening is its first line less the mark.
- **The records (msg:61, log entry, READMEs).** Lane 10: 6 door, 4 maker. Parts 7 and 3, with 4 and 2 door. Others 12: lane 10, held 2. `subs 2` and `subs 4`, 6 in 2 records. Every README row's bytes and digest equal my measure of the carried form, `rows 11 bad 0` (the signer's row is a placeholder).
- **The advisories (msg:63-109).** `scripts/coverage.py`: `ids in reports 55 ids in rows 55 rows 46`, each door `missing [] extra []`. 44 quoted and 2 id-only. I read every new and re-worded row against its door's text and the diff.
- **Who did what (man:13-70).** Each sentence read against `git diff-tree` and section 1. The earlier lineage: `files 34 DOOR 23 M 11`. The limit that stopped 7188: DECISIONS 2026-11-04 22:02 IST names an account's weekly limit. 7048 has `STOPPED-BY-ROOT`, 7188 no FINAL.md, 7620 `RETIRED`.
- **The banners.** The wrapped banner joined and `banner.txt`: 1,475 words each, differing at the opening mark, which is my strip, and `19` to `nineteen`, `1` to `one`, the engine's, 7202's A3.
- **The revert line is in the reviewed-reversal form:** msg:115, reg:3229, man's `revert`. reg:3229's paths total 17, the 19 less the register and the manifest.

## 7. The saves and the screens (mandate 7)

`scripts/saves.py`, main's `carry.report`, `carried_bytes` and `guard`, messages withheld (`evidence/saves.txt`):

- `glob matches 13 lane 10 held 2 final M-FD1-RECUT-prep-r3-7235-report.md`; `glob - rows [] rows - glob [] final in glob True final exists True`.
- All 13: `head-form True blank True body==FINAL True`. The 10 lane rows `pin True`, their typed `last` values equal. The final maker's sha256 `c3df9cb33fd161a149aa5e3c462d043ae7755ec10051b1a0fade89aa0a0f21c2` equals DRY-STAMP.json's.
- `guard passes` on every save's carried form.

**Ruling 241** (`W/6509/scripts/r241_6509.py`, sha256 `52c7294d196ffd55…`, unchanged, "shipped"; maker 7235's copies with only M set, to `5d5786a19`, `31601725861ebcb8`, "M-set", and to `8d58c293a`, `a4123e7aaba66f2f`, "base-set", each `diff` one line), `scripts/screens_par.py`, `evidence/screens.txt`, 114 rows, every row exit 0:

| file | shipped | M-set | base-set |
|---|---|---|---|
| land-msg.txt, dry/land-msg.txt, banner.txt, banner-wrapped.txt, the joined wrapped banner, each README but README-doors.md | PRIOR 1 each | PRIOR 1 each | not run |
| README-doors.md | PRIOR 2 | PRIOR 2 | not run |
| log-entry.txt, DRY-STAMP.json | 0 | 0 | not run |
| fd1-recut.toml | PRIOR 1 | PRIOR 1 | PRIOR 1 |
| lane, carried: 7073, 7074, 7051, 7056 | 0, 12, 23, 0 | 1, 12, 27, 4 | 0, 12, 23, 0 |
| lane, carried: 7197, 7202, 7214, 7217, 7226, 7232 | 6, 2, 6, 6, 8, 8 | 6, 2, 7, 6, 8, 9 | 6, 2, 6, 6, 8, 8 |
| final maker's save, carried | PRIOR 7 | PRIOR 7 | PRIOR 7 |
| 7067, held | PRIOR 1 | PRIOR 2 | PRIOR 1 |
| 7623, held | **NEW 8**, PRIOR 12 | **NEW 15**, PRIOR 37 | **NEW 8**, PRIOR 12 |
| the ten messages, in file mode | 0 on nine, PRIOR 1 on `02ed7bc90` | the same | not run |

The lane cells are PRIOR counts. Each save's raw form reads the same under the shipped and M-set copies as its carried form.

**No NEW row in any text, the manifest, any lane save or the final maker's, under any copy.** 7623's `not_carried` reason says eight runs, read at this unit's base, and the base-set copy reads NEW 8. The landed record adds seven more under the M-set copy; it stays out either way, and the sentence is anchored where it is true.

**Person data and private references** (`scripts/priv.py`, `scripts/privref.py`; `evidence/priv.txt`, `evidence/privref.txt`): main's `carry.guard` over 49 items refuses only the raw saves of 7051 and 7056, the home path, which carry masks; their carried forms pass. The texts and the manifest: 0 private-reference lines, 0 walled names. `email total 0` beyond the trailer and example domains, `phone10 total 0`, `tmp total 0`. A wider seven-digit shape of mine hit tokens by character mask: inside a save's or a path's name, and 1 in the held 7623 before a word; none a telephone number. Wider pattern on carried lines: a folder name behind `<HOME>` or bare, at 7073 line 24, 7051 lines 54 and 388, 7056 lines 46, 57, 306 and 318; no person data; held 7067 keeps its tilde lines as its reason says. Fictional data only: the unit's fixtures are `555-01xx`, `example.edu` and fictional ids.

## 8. KEEP-BRANCH (mandate 8)

`git fetch` of origin's heads into my clone (529 refs), then `scripts/hexids.py` (`evidence/hexids.txt`): `resolving 61`, `NO ORIGIN HEAD in a text, manifest or unit file: []`, `NO ORIGIN HEAD, saves only: []`.

- `f2428e2a6`, `78fd281ee`: `claude/fd1-prep-7226` alone.
- `f00b54b4e`, `d7ae92623`, `9a67df3df`, `1f7c955ff`, `02ed7bc90`, `04df6befc`, `f0678bb3e`, `17760b663`: `claude/fd1-prep-7197` and `claude/fd1-prep-7226`.
- `d5bc39d68`, `59e45786a`, `fb107ec23`, `4284e02f9`, `8cf9df258`, `06acc92ca`: `claude/fd1-recut-7048` alone, as reg:3216 says of the five it names.
- `92198a659`, `8f45b8306`, `cd3921f6d`: `claude/fd1-web-4912`. `9088116b4`: 4 heads.
- The four branches the brief names are on origin by `ls-remote` (section 0). A squash leaves those commits' only homes on those heads.

## 9. Slips, disclosed

1. `$M0:exchange…`, `$M:session…`, `$M:fix_plan…` in zsh: the colon modifier ate or broke refs in read-only lines, as the ledger warns; one read failed with `ambiguous argument`, one with `bad substitution`. Python and braced reads gave the values used.
2. A bare `======` cut one read; I read those files directly after.
3. One `cd` into a temporary folder in a read-only line, for no reason. Paths there were absolute, so nothing moved.
4. `scripts/pairs.py` first got my scratch folder and raised; re-run on the clone. My first count `\b(it|test)\(` read a11y as 25: it also matches two `.test(` calls. 23 by `\bit\(`, the engine's figure.
5. My first screen ran serially and would have taken hours, so I stopped my own two processes by exact pid and ran four at a time. Its partial output is `evidence/screens-first-serial-stopped.txt`; nothing there is used.
6. **Beyond a strict reading of the brief:** `git fetch` of all origin heads; the base-set copy of the instrument; `scripts/pairs.py`. Nothing beyond reading.
7. **Models read in part, against the brief's "BRIEF.md and FINAL.md for each":** 7214's, 7217's, 7232's and 7235's reports whole, and 7232's brief; of 7184, 7207, 7156, 7162 and 7220 the BLOCKING and Advisory sections at most, cut by characters on the longer paragraphs, and 7220's check list. 7051's, 7056's, 7073's, 7074's, 7197's and 7226's reports by search or a named advisory, not whole.
8. My clones hold whole trees, walled names included. I opened none. Tree-wide name lists were filtered through the wall's names before they were written; each diff or search named its paths, was the unit's 19 paths or main's 8, or carried the wall's exclusions. A save's raw and carried forms were read by scripts.
9. No container made. No write in E or in H. My clones stand under `<S>`, never pushed.

## 10. For root

- **A SAFE here reads this package.** If main moves before this unit's slot, the engine's rule owes a re-dry and a re-read; the date in the texts moves at the host's midnight, IST.
- **7235's item 8 and the seating:** A3.
- **Owners:** the console's double mark, 7214's A7 and 7232's A5 still have none I could read. Not grounds, by the substitute's charge.
- **Root's scan on this tip:** `E/scan.txt` and `E/scan-keep.txt` name earlier ranges; I read 7235's W-5 and did not run the scan. Root's.

## 11. The clock at finish

Read at the finish: `git ls-remote` at 07:03:48Z printed `claude/fd1-prep-7226` at `f2428e2a6…`, `claude/fd1-prep-7197` at `f00b54b4e…`, `claude/fd1-recut-7048` at `06acc92ca…`, `claude/fd1-web-4912` at `3c75e9caf…`, `main` at `5d5786a19a56aee17a53020eef65f7562d97033e` (`evidence/lsremote-finish.txt`). Main did not move in my window, so the base above stands. Oracle count 0, GATE-ACTIVE absent at every read, 0 gate waits, `containers-7241 []`, merged tracked porcelain 0. Load at that read: `174.95 269.55 279.98`.

## 12. This report, screened

I screened this file in its saved form (the save header line, a blank line, then these bytes) with `scripts/selfscreen.sh`: the instrument in `--textfile` mode under the shipped and M-set copies, main's `carry.guard` under this report's save name, and counts of the home path, the account name, the users folder, leading tildes and temp folders (`evidence/self-screen.txt`). My first draft read `NEW` 1, a run of my own words. I located it by word position with `scripts/runwords_7241.py` and re-worded it. The final form reads `FAILING HITS: 4 | by class: {'PRIOR': 4}` under each copy, no NEW; `guard passes`; every count 0.

## BLOCKING

**None.**

## Advisory

- **A1. msg:29 "add and change this file" and the title's "the page's first bytes": read item by item, and I read neither as false.**
  - "This file" follows "the manifest's header comment" in the same sentence, so the manifest is its nearest referent. Its claim holds: `git diff --name-only d7ae92623 f00b54b4e` prints the manifest, and P and TIP each change it.
  - The header starts at byte 231 of 1,742 in the source (a byte search over the blob), after only the doctype and `<head>`, and door 7232 measured 385 of 1,840 in a build. msg:3 says at once exactly where it stands. I read "first bytes" as the spec's term and no count. A stricter reader could want "before the body's other content". The title is a line every later reader sees, so I name it.
- **A2. man:183's help-link sentence on a navigation that fulfils with no commit.**
  - `web/src/FrontDoor.production-mount.test.tsx` mocks `router.navigate` resolving with no commit, and the status stays at the opening words at SL:39, which say what to do if it does not open, and do not say it has not. The sentence "says so" fits that only loosely.
  - On the shipped router I read this as unreachable: no blocker (`useBlocker` 0), and no loader or lazy route (`grep` on `web/src/router.tsx`: one comment). Every settled path goes to SL:80 or clears at SL:77. By reading; I did not drive it. So I hold it true of what ships.
- **A3. After the seating landing, three sentences on the deflection stand beside a not-seated mark, and main's record holds those sentences.**
  - RP:467, RP:470-471 and RP:474, the mark at RP:478. 7235's item 8 names them, and I measured it apart (`evidence/seating-marks.txt`, booleans): each stands in the record on M and on M0's page, and M0's page holds the same mark. So the state stands on main today, this unit does not cause it, and no sentence of this unit's words claims otherwise: man:191 speaks of sentences "new here". No text is false, and the marks are doored bytes. I read the record's table by containment alone, and do not say what his seating requires of a mark.
  - Whether a landed seating should move a mark is outside this unit. It needs an owner beside 7214's A7. Member words are the founder's; I propose none.
- **A4. Small words I would leave, none false.**
  - reg:3216 "each such clause says who measured it": the pin and limit clauses name door 7217; "the prep commit that writes this sentence leaves both files' blobs" names a commit and no measurer; the Doors clauses report endings and hold no figure.
  - man:427 "the re-binding ruling", where man:115's words are now "a checker's binding": a name for the ruling, whichever word.
  - The banner's "7 carried door reports read it": the engine's words, as 7184's A4, 7207's A5, 7232's A3. Two read T, three X, one P, and the signer reads this package.
  - The carried final maker's report says nothing is on origin; root has since pushed. True when written, a claim as the text says (7232's A4).

## Could not verify

- CI's verdict, Node 22 and Linux Python 3.12: local node is v26.0.0, and the 3.12 row is a macOS venv on the floor alone.
- The open-PR count at my `check`: my shell cannot reach `api.github.com`, so the engine's stand-in branch skipped it (section 0). Root's real read stands in E/check-console.txt; I did not reproduce it.
- The whole web suite on this tree: not run, not owed, since no web byte moved. How often it reds under load, and the cause of 7202's five reds: not established.
- Door 7217's M1-M6 and P1-P4, door 7214's 22 Chrome rows, door 7074's probes and door 7073's states: read, not re-run; I confirm the bytes they read are unmoved. I drove no browser of my own.
- The console's double mark and a contest's focus: by reading only, not driven.
- Register entries 32 to 36 in the engine's landing-order list: read as the engine prints them. Landing notes on M read 37 to 43 by my `grep`.
- Figures the register attributes to makers 7051 and 7056 that no command of mine reaches: their reds and sabotages, read and not re-run.
- The merge rule's refusals in a run; root's `run`, `gate`, `records`; the placeholders a signing report fills.
- Each NEW row's corpus line being the hand's by authorship rather than by its ledger's form: I read character masks and the corpus lines' shape, not the words.
- 7188's, 7620's and the earlier lineage's bytes, beyond counts of names.

SAFE
