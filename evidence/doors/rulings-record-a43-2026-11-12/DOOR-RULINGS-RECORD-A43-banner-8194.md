*Saved verbatim from the report of door 8194 on RULINGS-RECORD-A43; nothing below this line is added or removed.*

#8194 — DOOR (signing reading): RULINGS-RECORD-A43's dry package, renumbered, at TIP 62e3edd80 on main ee6dc5920

PACKAGE 186b9f00045a60bd

**Began** 2026-11-12T02:14:47Z (07:44:47 IST), W/8194/STARTED; main at that moment `ee6dc5920ca41ce9c4236c26bcf76e5783ea3b33` (`git ls-remote https://github.com/librationhq/platform.git`, the same call read OLD `66f9fcccd99974369091b591014ede705f83f2c0` on `claude/rulings-record-a43-record-7143` and TIP `62e3edd8082fb8577899ecfd1923ac72458f5fe1` on `claude/rulings-record-a43-recut-8178`). **Closed** 2026-11-12T03:47:15Z (09:17:15 IST, 2026-11-12), after one interruption (see Clock, waits, slips); main at close `ee6dc5920ca41ce9c4236c26bcf76e5783ea3b33` and TIP `62e3edd8082fb8577899ecfd1923ac72458f5fe1` (ls-remote at 03:46:59Z, after the resume; unchanged). Merge base of TIP and main: `645ff234817c9727cf4f17340fcbe53f467df12e`. Main moved twice past the base (a7da1b34d #381, ee6dc5920 #383); 28 paths, none of them the unit's.

What I read: my own clone of main (W/8194/clone, single branch, OLD and TIP fetched by explicit refspec; no other branch fetched), a merge commit of TIP into main there (`merged-8194`, tree `4f584786a1af`), a second fresh clone of main for the engine (W/8194/engclone), E's texts, consoles and manifest copy (read only), REC in H (read only), and the reports W/7112 (by program only, line 667 never read), W/8175, W/8178, W/8180, W/8184. The final maker's report is **`M-RULINGS-RECORD-A43-recut-r3-8180-report.md`** in `exchange/session-2026-10-11-claude/` (the manifest's `final_maker`); what I checked of it is in item 8.

## 1. The change

- Three paths over the merge base, `git diff --name-status 645ff2348 62e3edd80`: `A exchange/RULINGS_2026-10-31.md`, `M exchange/T3_TRAIL.md`, `A tools/landing/manifests/rulings-record-a43.toml`. No executable byte.
- **Both-sides set, by two name lists** (`git diff --name-only 645ff2348 ee6dc5920` and `… 645ff2348 62e3edd80`, `comm -12` of the sorted lists): `0`. Root's expectation holds.
- **Check files:** `git diff --name-only ee6dc5920 merged-8194 -- evals tools/landing tools/door.py .github scripts packages/spine/tests`, filtered of `tools/landing/manifests/`: no output (grep rc 1). The merged tree differs from main in the three paths only; none holds a check.
- **Trail** (my program over `git show`): `prefix True 13003 13291` (main's trail is a byte prefix of TIP's), `new lines 1`, `prev matches True` (the new row's prev is the SHA-256 of main's last row without its LF). `python3 evals/t3_trail.py` on the merged tree: `verifies: 34 row(s), last row sha256 d12a5537…`, rc 0 on 3.14 and on python3.12.
- **check_landing at main's bytes** (evals/check_landing.py, evals/t3_trail.py and tools/session.py are byte-equal on main and the merged tree: `git diff --quiet` → `checker-equal-main`). Two landing-shaped commits, each one commit on ee6dc5920 with E's land message as its message: WITH the row (`e646e981e`, the merged tree): `T3 trail: ✓ chain verifies over 34 row(s) at head (33 at base, its bytes kept as a prefix); 1 governed path(s) touched`, `check_landing: ✓ all six checks clean`, rc 0. WITHOUT it (`031485196`, the same tree with main's trail blob): `T3 trail: ✗ REFUSED — 1 governed path(s) touched, and the trail holds 33 row(s) at base and 33 at head`, `check_landing: ✗ REFUSED — check(s) 6`, rc 1. Neither commit is under any ref outside my clone; neither was pushed.
- Over the maker range itself (`--base 645ff2348 --head 62e3edd80`, main's checker in W/8194/engclone): check 6 `✓ chain verifies over 34 row(s)`; check 3 `✗ REFUSED 2 commit(s)` for the missing Landing-Basis trailer, rc 1 — KNOWN-ROOT (the landing writes that trailer; the landing-shaped commit above carries it and passes check 3).

## 2. The renumbering, against OLD, by my own program

Program: W/8194's scratch `renum.py` (tokenises each line pair into digit and non-digit runs; a line counts as numbers-only when every non-digit run is equal). Results, OLD's and TIP's `exchange/RULINGS_2026-10-31.md`:
- `lines old/new (newline-terminated): 189 189`.
- `differing lines: 39` — lines 3, 5, 11, 15, 17, 21, 23, 25, 33, 37, 41, 47, 51, 57, 63, 71, 77, 81, 83, 89, 91, 97, 105, 111, 115, 117, 123, 129, 135, 141, 149, 153, 155, 157, 161, 163, 171, 181, 185.
- `lines with a non-number difference: [3]` — line 3 is the sentence that says where the numbers came from. Its token diff (difflib over words): its six ruling references moved by +12 (328→340, 339→351, 349→361, 347→359, 326→338, 350→362) and the provenance clause rewritten (the old clause named an older top number and two older commits; the new one names 337 as the top number on main at 645ff2348 and the old range it was renumbered from). The 325→337 change sits inside that rewritten clause: it names main's top number, it is not a ruling reference moved.
- `moved tokens: 62`; every one except two satisfies new = old + 12 with old in 326..350: 25 headings and 35 references after "ruling", "rulings", ", " or " and ". The two others are line 37's cite, `evals/check_landing.py:38-57` → `:43-63`.
- `moved tokens with old<326`: only the two cite numbers 38 and 57. **No number up to 325 that names a ruling of main's moved**, and no number in TIP names a ruling 326 to 337 (`TIP ref to main's 326..337`: none printed).
- Numbers in 326..362 that did not move, outside line 3: `3_Engineering.md:344` (lines 47 and 161, a line cite) and a `…30.md:340` line cite (line 61). Both are line numbers, correctly left.
- **No double move:** every moved token is exactly old + 12, and the 25 headings run `338 .. 362 count 25 contiguous True`; OLD's ran `326..350 contiguous True`. A sequential replace would have produced 350+ from 338..350 or left a gap; neither appears.
- **338 is main's last plus one:** my header scan of every `exchange/RULINGS_YYYY-MM-DD.md` (headings `## N ·`, `## N.`, `**N —`, `**N.`) reads max `337` at 645ff2348 and at ee6dc5920 (only RULINGS_2026-11-10.md heads 326 to 337), and `max 362`, `count 270` (245 + 25) on the merged tree. The duplicated set is `[15 … 26]` at all three, so the unit adds no duplicate.
- **The re-pointed cite:** at ee6dc5920, evals/check_landing.py:43-63 is the docstring block on ruling 28 (43-50: each stop is classed by who could have caused it), the case only the environment causes (52-56) and the case the change itself causes, which exits 1 (57-63). The orchestrator's note at the record's line 37 states that classing and nothing beyond it: true of the whole range. Containment (difflib, OLD's check_landing.py 38-57 against main's 43-63): `equal old 38-49 / main 43-54`, `replace old 50 / main 55-56`, `equal old 51-57 / main 57-63` — 19 of 20 old lines byte-equal, in order; one line extended and one added. evals/check_landing.py is unchanged between 645ff2348 and ee6dc5920.
- **Every other cite of the file**, by program, the cited lines at OLD's merge base with main (029dfb7f1) against ee6dc5920: 37 cites; differs only the re-pointed one; the four cites into RULINGS_2026-10-29.md (absent at that base) compared OLD against ee6dc5920 at lines 41, 88, 97, 105-107: equal.
- **Carried:** every byte that did not move was read at OLD (part R `66f9fcccd`) by doors 7182 (ordinary, round 3, `DOOR-RULINGS-RECORD-A43-ordinary-r3-7182.md`, SAFE) and 7183 (bypass, round 3, `DOOR-RULINGS-RECORD-A43-bypass-r3-7183.md`, SAFE), after rounds 1 and 2 (7135, 7136, 7154, 7155, all REFUSED) were cured; check 8184 read HEAD2 = TIP (W/8184/FINAL.md, SAFE). What moved (the 39 lines) I judged above; I read the whole file as a reader as well (item 3).

## 3. A real person's matters (A59)

- Tool digest: `2187bec73edf…` (W/6319/tools/person_terms.py).
- Range: `python3 -I person_terms.py <clone> 645ff2348… 62e3edd80…` → `person terms: NEW 0, INHERITED 0, over 15 new object(s) of 645ff2348..62e3edd80`, rc 0.
- `--file` over the ten texts of E/out, E/out/dry/land-msg.txt (byte-equal to E/out/land-msg.txt, `cmp` 0) and E's manifest copy: `person terms: NEW 0 in 12 file(s)`, rc 0. Over the eight lane saves and the final maker's save: `NEW 0 in 9 file(s)`, rc 0. Over all 17 saves the glob matches, the withheld form included: `NEW 0 in 17 file(s)`, rc 0.
- **The withheld form** (REC's `M-RULINGS-RECORD-A43-7112-report.md`, 68,020 bytes, sha256 `c4631689cde4…`, root's figure): by program, line 667 of W/7112/FINAL.md skipped and never printed: `line 2 empty: True`; `body len == report len: True` (696 save lines = header + blank + 694); `report lines other than 667 that differ: [] ; compared 693`; save line 669 differs from report line 667 (boolean only). Line 1 is the header disclosing one line withheld under A59. (Root's DECISIONS entry counts the report as 695 lines; by LF it has 694, as 8180 also says: §2 of its report. Not in the package.)
- Its manifest row is `not_carried` (toml:44). Its reason (the guard refuses a line of its own as a digest claim) is true of the form: main's `carry.guard` over its redacted text → `holds a line check_landing would read as a digest claim`; the digest-claim-shaped lines are save lines 53, 59, 65 and 68 (by regex; neither line 1 nor 669). The reason says nothing of the matter. No part of the records lane carries it: it is in no `lane` row, no README row, and the texts name it only in the not-carried lists (land-msg.txt:35, banner-wrapped.txt:58, log-entry.txt:6).
- **Read as a reader:** every added line of the three paths (the rulings file whole, 189 lines; the trail row; the manifest) and every text in E/out. Nothing names or describes a real person's private matter. The founder appears only as such a record requires: his choices, the acts kept for him, the laptop and the account handover as operating acts (rulings 352, 354), and the translation authority of ruling 348. None goes beyond that. No finding.

## 4. The gate this landing meets

- The unit moves none of `.github/`, `evals/run_evals.py`, `evals/statespec_shards.py`, `tools/landing/delegate.py` (grep of the unit's name list: rc 1), so the statespec leg is CI's six shards'. It changes no workflow, so it adds no CI job.
- `bridge`: 0 lines in the texts and the manifest copy (`grep -c -i`), 0 in the unit's added lines, 0 in its two commit messages.

## 5. The texts

Read whole: land-msg.txt (45 lines), banner.txt / banner-wrapped.txt (same words; the wrapped form 68 lines), log-entry.txt, the six READMEs, the manifest. No register entry (the land message says so; the dry: `register entry 56 is next`, used by nothing in this unit). No docstrings or comments are added.
- Re-derived, true: 3 files, +246 −0 (189 + 56 + 1); 2 commits, both with the Co-Authored-By trailer; 3 files at the tip's blob and 0 merges/resolutions (both-sides 0); no migration, `0134` main's last (`db/migrations/0134_a_page_reaches_the_named_seat.sql`); 14 files bound by `tools/stranger_sources.json` (`len(files)` = 14), none touched; the two anchors are main's test pins (tools/landing/merge.py:20-21 read packages/spine/tests/test_migrations.py), unmoved because no SQL or that test moves; no sealed path; 7 door reports carried of 10 named (6 lane + the 3 prechecks + the signing door), 4 REFUSED and 3 SAFE; 8 lane reports of 16 others (8 lane + 8 not carried), 6 door and 2 maker; parts 1 and 2 as listed, part 1 under 400,000 bytes (324,684 bytes of reports) and part 2 (188,962); one carried record (7103) with 5 home substitutions (main's `carry.report`: `subs 5`; every other lane save `subs 0`); no carried save with withheld spans (every lane save opens "Saved verbatim"); the manifest digest "its signing door aside" `05cf9a41…` recomputed by main's `manifest.digest(manifest.load(...))`; the PACKAGE digest recomputed from the ten texts as `package_digest` defines it: `186b9f00045a60bd`, and every text's sha256 equals DRY-STAMP.json's.
- **The words about the renumbering** (land-msg.txt:3, banner, log-entry.txt:4, toml:55, ea6ccbb's subject): the file is the record as reviewed but for its ruling numbers, one moved cite and the provenance sentence. Item 2 shows exactly that. True.
- **The generated line on how many carried door reports read the package** (banner-wrapped.txt:21): see A1 (LEDGER).
- Reversal (land-msg.txt:41): the reviewed-reversal form.

## 6. Ruling 241

- Screen digest: `e712834801a0dfbeceac118e34eb975ea31b6545a53805ad6819592e19f60bcf` (equal to the brief's); pin file digest `ec1fe8ed48cab75f…` (equal).
- `--textfile` over each of the ten texts of E/out and the manifest copy, `<clone> ee6dc5920…` with both pin flags: 11 runs, every one rc 0 and every output holds the line `pin: manifest sha256 ec1fe8ed48cab75faf32fc4fcfa3530b1446abc857d5739166630608251be7bf founder files 25`. Rows: all PRIOR (land-msg 10, banner 1, banner-wrapped 1, log-entry 1, each README 1, manifest 8 — the manifest's eight equal root's pin console). NEW 0 in every text.
- Range (`<clone> 62e3edd80… --frm 645ff2348…`, both pin flags): rc 0, pin line present; `FAILING HITS: 74 | by class: {'NEW': 66, 'PRIOR': 8} | T1 0 T2 74 | messages 2`. The 8 PRIOR are the manifest's (above). The 66 NEW are all in `exchange/RULINGS_2026-10-31.md`: see A5 (LEDGER under A58.1).
- Counts from `git -c core.quotePath=false diff -U0 645ff2348 62e3edd80`, read by hunk position (my program counts added lines inside each hunk's declared new length): `added lines 246 beginning with plus 0 quoted path headers 0`. Root's 0 of 246 and 0 confirmed.

## 7. Run

On the merged tree (my clone at `merged-8194`, tree `4f584786a1af`), one module per process, `python -m unittest packages.spine.tests.<module>`, `SPINE_TEST_WORKER=8194`, cwd the tree; driver W/8194's scratch `tests.sh`, logs and summary in W/8194/tests/. Before each module the driver checked the gate marker (absent at every check: `GATE-ACTIVE wait` lines `0`) and the oracle count by the brief's own `ps … awk` line (`oracles=0` before every module). Load is `sysctl -n vm.loadavg` at start and end. 3.14 = /opt/homebrew python3 3.14.3; 3.12 = my own venv (python3.12 3.12.14, CI's pip line, psycopg 3.3.4).

| interpreter | module | start (UTC) | load at start (1/5/15) | Ran | verdict | end (UTC), exit |
|---|---|---|---|---|---|---|
| 3.14.3 | test_t3_trail | 02:23:20 | 123.00 96.13 93.69 | 17 tests in 0.089s | OK | 02:23:20, 0 |
| 3.14.3 | test_check_landing | 02:23:21 | 123.00 96.13 93.69 | 103 tests in 697.969s | OK | 02:35:00, 0 |
| 3.14.3 | test_pii | 02:35:01 | 163.79 123.65 108.30 | 18 tests in 102.081s | OK | 02:36:45, 0 |
| 3.14.3 | test_fictional_register | 02:36:46 | 169.01 139.50 116.42 | 13 tests in 64.388s | OK | 02:37:51, 0 |
| 3.14.3 | test_landing_engine | 02:37:51 | 141.81 137.10 117.20 | 149 tests in 1651.053s | OK | 03:05:23, 0 |
| 3.12.14 | test_t3_trail | 03:05:23 | 119.68 111.07 112.09 | 17 tests in 0.040s | OK | 03:05:23, 0 |
| 3.12.14 | test_check_landing | 03:05:23 | 119.68 111.07 112.09 | 103 tests in 582.843s | OK | 03:15:07, 0 |
| 3.12.14 | test_pii | 03:15:07 | 104.29 104.93 107.70 | 18 tests in 80.736s | OK | 03:16:33, 0 |
| 3.12.14 | test_fictional_register | 03:16:33 | 98.95 103.12 106.75 | 13 tests in 62.096s | OK | 03:17:36, 0 |
| 3.12.14 | test_landing_engine | 03:17:36 | 99.43 102.68 106.33 | 149 tests in 1344.314s | OK | 03:40:02, 0 |

test_landing_engine holds the engine's wording test, whose corpus is the rulings files; on the merged tree that corpus includes this unit's file, and it is green on both interpreters. No red, so no re-run or run at main was owed. My one container (`spine-intake-test-pg-8194`, made by test_pii's database helper) was removed after the last run: `docker ps -a --filter name=8194` → 0 lines.

## 8. The saves

- Every save the glob matches, by program: `glob 17 rows 17 dup rows 0 glob==rows True` (8 lane + 8 not_carried + the final maker).
- Each save equals its header line, one empty line and its source W/<n>/FINAL.md bytes: OK for all 16 verbatim saves (7103, 7135, 7136, 7154, 7155, 7182, 7183, 7124, 7150, 7175, 8169, 7143, 7161, 8175, 8178, 8180); the withheld form by item 3's program.
- Each lane row's sha256 equals the save's (`shasum -a 256`, all eight equal); the final maker's sha256 `d4f839509bb28d2b…` equals the dry's pin (check-console and README-makers.md).
- **carry.guard at main's engine** (my clone checked out at ee6dc5920; `carry.report` then `carry.guard` over `carry.carried_bytes`): PASS for the eight lane saves and the final maker; the not_carried saves refuse as their rows say (7124, 7150, 7175, 7143: a digest claim; 7161: `['phone']`, the kind only; 7112: the save-header form, and the guard's digest claim beneath it, item 3); 8169 and 8175 pass the guard and are held for the screen, as their rows say.
- **The record checks:** the manifest has no `[[decisions]]` table (`decisions rows: None`), so the DOOR- check has no row to fail; the manifest states no opening line for any save (no `first` key in `[records]`), so the opening-line check has nothing to compare. Each save's header names its writer as its file name does (all 17 read).
- Fictional data only: the person-data guard over all texts and saves as above.
- **The engine, mine:** `python3 -m tools.landing check` and `dry` from W/8194/engclone (a fresh clone of main at ee6dc5920, TIP fetched by refspec), the manifest copy, `--hand` H: `CHECK: every pre-merge refusal passed for RULINGS-RECORD-A43 on main at ee6dc5920; register entry 56 is next; nothing written` (rc 0); dry rc 0, `PACKAGE 186b9f00045a60bd` — root's package reproduced; engclone porcelain `0` after.
- **What I checked of 8180's report** (`M-RULINGS-RECORD-A43-recut-r3-8180-report.md`): its withheld-form counts (§2: 693 of 693, header, blank line, 696/694) — reproduced; its `not_carried` reason and the four digest-claim lines 53, 59, 65, 68 (§3) — reproduced; its 8178 lane row and sha256 `1bd432aa…` (§4) — reproduced; its records counts (glob 17 named 17, decisions 0) — reproduced; its HEAD2 = TIP with `[records]` the only change — consistent with my three-path diff and item 2 (the rulings file is untouched since NEW per its §6; I did not re-derive NEW-vs-HEAD2 separately beyond `git log`). Its tests and dries were on a7da1b34d; mine are on ee6dc5920.

## 9. KEEP-BRANCH

- OLD `66f9fcccd` on `claude/rulings-record-a43-record-7143`; NEW `ea6ccbb1b` (TIP's parent) and TIP `62e3edd80` on `claude/rulings-record-a43-recut-8178`: by ls-remote, today.
- Commit ids in the texts: land-msg.txt:8 (TIP whole, 645ff2348, ee6dc5920); land-msg.txt:27-32, within quoted door headings (260417355, 6fba9fe85, 66f9fcccd, ac6fcfb60, 2fb39bfac); land-msg.txt:10, banner-wrapped.txt:10,19, log-entry.txt:4 (62e3edd80); banner-wrapped.txt:11, log-entry.txt:4 (645ff2348); toml:6 and line 3 of the rulings file (645ff2348, an ancestor of main). 260417355: origin `claude/rulings-record-a43-7103`. 6fba9fe85: ancestor of OLD. ac6fcfb60, 2fb39bfac: absent from both my clones (fetched from origin), present in H (`git cat-file -t` → commit): A4.

## 10. The basis

- `[basis]`: founder, 2026-10-13, ruling 275, cite `exchange/RULINGS_2026-10-13.md:49`, opening `**275 — ` — on main ee6dc5920 line 49 opens with exactly that; the option selected there is option (1) (the 2026-10-13 file goes to main alone, ahead of every citing unit). The statement's second half rests on ruling 298 (`exchange/RULINGS_2026-10-16.md:21`, which extends that road to later files of rulings): true of it, but 298 is not among the `[[basis.cites]]`: A3. The statement is true of the two cites read together.
- The law list (land-msg.txt:16-24) on main: 2026-09-12:262 heads ruling 13; 2026-09-30:15 heads 123; 2026-10-14:7, :9, :33, :43 open 278, 279, 287, 290; STANDING_AUTHORITY.md:143 and :158 open rules 36 and 38. Each true.
- **Rulings 15 to 26 headed twice on main:** nothing in the package leans on it. The rulings file names rulings 16, 20 and 26, each with a file and line (RULINGS_2026-09-12.md:300, STANDING_AUTHORITY.md:89, RULINGS_2026-09-13.md:96 — the ruled-on-2026-09-12/13 heads, not the 2026-09-03 ones); its other mentions of ruling 20 (lines 19, 23, 185) sit in ruling 340's text beside line 21's cite. The texts and the manifest cite none of 15 to 26. No file on main cites a ruling 338 to 369 today (git grep, walled paths excluded), so the new numbers collide with no existing citation.

## 11. The date

Dried on 2026-11-12 (DRY-STAMP.json `date`); my engine dry ran on 2026-11-12 too. Began and closed: the head of this report.

## Self-check of method

- Walls: every repository search ran with the walled paths excluded (`':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!crucible'`, DOSSIER and .env filtered); no walled line printed. W/8178/held/ never opened; line 667 of W/7112/FINAL.md never read into output (the program skips it and prints booleans and counts). person_terms.py's pattern not read or copied.
- No push, no ref on origin touched, no land.sh, no engine `run`, `gate` or `records`. Nothing written in E or H; see A6 for one read command in H.
- SPINE_TEST_WORKER=8194 for every test; containers: item 7.

## Clock, waits, slips

- Clock: began 02:14:47Z; closed 2026-11-12T03:47:15Z; the mandatory stop (240 minutes) was not reached.
- Waits: no gate marker at any check, no oracle running before any module; no load wait (the brief sets none).
- Interrupted: an account limit stopped me at about 09:12 IST (03:42Z), just after this report's first copy into FINAL.md (written 09:12 IST, byte-equal to the draft); I resumed at 03:46:59Z (09:16:59 IST). Nothing was in flight then: the test driver had ended (`DONE`, last module 03:40:02Z, exit 0), every screen had ended with its result captured, and my container was already removed; so nothing was re-run. At the resume I re-read main and TIP by ls-remote (unchanged), found no gate marker and 0 containers of mine, and added this section and the close stamp. Main did not move between my start and my close.
- Slips: listed under A6.

## BLOCKING

**None.**

## Advisory

- **A1. LEDGER — banner-wrapped.txt:21 (banner.txt:1, the same sentence): "7 carried door reports read it" is too wide (history).**
  - Six of the seven carried door reports read earlier heads — 7135 and 7136 head `260417355`, 7154, 7155, 7182 and 7183 part R `66f9fcccd` with part E — under the record's earlier numbers 326 to 350; only the signing door reads this package. The land message's form (land-msg.txt:26, "7 door reports carried") is accurate. A generated line; it says nothing about what code does, what data it handles or a safety property.
- **A2. LEDGER — the quoted B headings carry the record's old numbers, unmarked** (land-msg.txt:27-30; banner-wrapped.txt:26-52).
  - Door 7135's and 7136's headings cite rulings by the old numbering (332, 346, 343, 336, 327, 339 and 349, 330). After this landing 327, 330, 332 and 336 name rulings of 2026-11-10 on main and 339, 343, 346 and 349 name other rulings of this very file. They are verbatim quotations of history, so not false; nothing tells the reader the numbers moved by twelve. Class: unclear.
- **A3. LEDGER — the basis statement leans on ruling 298, which the basis does not cite** (toml:19 with toml:23-27; land-msg.txt:43; log-entry.txt:6).
  - The statement is true of 275 and 298 read together on main; the rulings file's own line 3 cites 298 with its line. Class: under-cited.
- **A4. ADVISORY — two heads the land message names are not on origin.**
  - `ac6fcfb60` and `2fb39bfac` (part E of rounds 2 and 3) appear only inside the quoted headings of doors 7154, 7155, 7182 and 7183 (land-msg.txt:29-32). They are in the hand's checkout only. Root's ruling of 2026-11-11 21:46 IST closed that branch as laptop-only, archived in the iCloud bundle. No commit of this landing rests on them. Root may wish to keep a pointer in the dispositions record.
- **A5. LEDGER under A58.1 — 66 NEW rows of the installed screen over the range, all in `exchange/RULINGS_2026-10-31.md`** (file, line:length:class; each location reads both QUOTED and RUN):
  - 7:39, 13:28, 19:34, 19:162, 27:32, 29:236, 35:31, 37:80, 43:41, 45:91, 53:41, 59:24, 65:38, 73:25, 79:35, 85:27, 93:38, 101:90, 113:37, 119:44, 125:35, 127:77, 127:132, 131:35, 137:39, 139:42, 143:39, 147:139, 151:37, 153:262, 159:37, 167:106, 173:37 — 33 locations × {QUOTED, RUN} = 66. They are the lines that carry his selected labels, his two written answers and the clauses the record's line 3 says it carries word for word. The same count as check 8184's A4. Not a ground.
- **A6. ADVISORY — slips, disclosed.**
  - I ran `git -C <H> status --porcelain | wc -l` once (it read 606); `git status` may refresh the index's stat cache in H, which is a write to the hand's checkout's .git, not to any tracked file or ref. No other command wrote in H or E.
  - My STARTED file was written by `date -u` with `set -o noclobber` (exclusive), not by the brief's Python line; its form is `2026-11-12T02:14:47Z`.
  - While rewording four lines of this report that the installed screen read as NEW, I located them by screening my own clauses one per line; the console then showed those clauses of mine, never a corpus span, and nothing of it is in this file.
  - My first git-grep for citations of rulings 338 to 369 used `\b`, which git's ERE ignores here, and returned nothing for the wrong reason; re-run with an explicit non-digit boundary (item 10).
- **A7. ADVISORY — the `not_carried` reason of 7112 is true and is not the first refusal.**
  - Main's `carry.report` refuses the withheld form before the guard runs: its one-line header opens with ruling 320's save words and is not ruling 320's two-line form. The reason given (a digest claim) is also true. Both keep it out; nothing carries it.

## Could not verify

- CI's Linux 3.12: my 3.12 runs are macOS python 3.12.14 in my own venv with CI's pip line (W/6322/RECIPE.md §6), not Linux.
- That each ruling's words match what the founder chose in session: the dialog and his answers are outside what I read; carried from doors 7182 and 7183, whose bytes did not move except as item 2 shows.
- The gate, CI and the records lane on this landing: root's, after me.
- The two migration anchors were not re-derived by the tree's stripper; I read where the engine takes them (main's test pins) and that the unit moves neither.

SAFE
