*Saved verbatim by the orchestrating hand from maker 5105's round-6 SubagentHandback message (LOGIN-LOG-1: door 5132's B1 and B2, A1–A5, A7, A8, A10 cured, A6 left; door 5132's round 1 carried as the tenth fixed row; door 5110's round-1 row re-pinned on the hand's corrected header; the by-name banner-door guard and four new controls; the re-freeze list; three pins this round, the third final; the dry runs, a real run with main's check_landing clean over it, and 21 controls on the final pins; one open matter on A9's remaining refusals; two slips disclosed; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 10:25 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's word on A9: controls for the three remaining refusals, round 6b, so the message's 'taken' is true.*

MAKER 5105 — LOGIN-LOG-1 landing package, ROUND 6 (door 5132's round-1 cures). Report as text.

The harness refuses sub-agent report files, so this text is the report. J = `<scratchpad>/5105/land/`. H = the hand's checkout, which I only read. W = `login1-5105`, frozen and clean (0 porcelain lines, HEAD 3fe1f0ee3), which I did not touch.

## 1. Bottom line
- **What was done.** Every round-6 cure in the brief is made. The package is re-pinned to window `04d4d7599f9f19ca` (sha256 `04d4d7599f9f19ca53e53d75d0cc7a2f7aef7ea2431c1b9207770965cdca6e6f`, 380 lines).
- **Runs on the final pins.** Every run below used the final pins:
  - the s6 dry run exits 0 and reaches `check_pins.py`;
  - s5 refuses at 0132;
  - a real run into a fresh throwaway (tw8) reads READY, and main's `check_landing.py --base d56d84227 --head` over its commit is clean on all five checks;
  - 21 control runs (c1, c2a, c2b, c3–c20) each exit 1 at the guard they target.
- **Nothing pushed, nothing in H or W, no module run.** `claude/login1-5105` stays on origin at `3fe1f0ee34251950c2c5ffa2f83541cf2a7b320c` (round 2's push; nothing has been pushed since).
- **Round 5b's files are kept** as `*.r5b.*`: window, template, message, banner, log entry, both READMEs, carry-fixed and SUMS.
- **The window was pinned three times this round; only the third is final.**
  - **First pin, `4c89b675`.** After a full run set on it, I found two defects of my own making and fixed them:
    - the log entry's numbering sentence had lost "was" and "is";
    - the banner put the labels "its B1" and "its B2" beside door 5132's headings, which the brief's "nothing beside them" forbids.
  - **Second pin, `346f7522`.** It carried only the log-entry fix. Before running it I read all five texts whole and found two more:
    - the banner labels above, still in place;
    - a doubled sentence in the doors README (:33).
  - **Third pin, `04d4d759`.** It carries all of these fixes, and everything was re-run on it.
  - **Kept.** The earlier pins' captures are under `controls/r6-4c89b675/`, `controls/r6-346f7522/`, `runs/*r6a*` and `runs/*r6b*`, and their throwaway commits are tw6 `e12a8c5a0` and tw7 `2b0e38e7a`. Both commits read check_landing clean, and both are superseded.

## 2. What I built on
- **Unit:** `claude/login1-5105` at `3fe1f0ee3`, unchanged.
- **Stand-in main:** s6 (`s6-remote.git`) at `d56d84227`.
- **H:** I read it at `82be08299`; it was at `d42b695da` when the round began. All ten carried rows match their pins in H and in the stand-in copy hdry3 (each sha256 compared: 10/10 ok in both).
- **The Card:** `grep CARD_SHA256 3_Engineering.md` printed `CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"`.
- **Not done, deliberately:** the compact hook asked for a `.claude/.oriented` marker in H. I did not write it, because nothing may be written in H.

## 3. The cures, before → after, each with its source line
Source lines are `exchange/session-2026-10-11-claude/DOOR-LOGIN-banner-5132.md:N`. In this section "message" means `land-msg-login1.txt`.

**B1 (:207)** "**B1. The doors README's banner-door row says the banner door read "the landing package, as maker 5105's round 3 left it"; the package it reads is round 5b's.**"
- **Before** (doors README :23): `| \`__BANNER_NAME__\` | the banner door | first read | the landing package, as maker 5105's round 3 left it | … | SAFE | \`__BANNER_SHA16__\` |`
- **After**, two rows:
  - :23 `| \`DOOR-LOGIN-banner-5132.md\` | 5132, the banner door | 1 | the landing package, as maker 5105's round 5b left it | … | REFUSED | \`0d765003276d7886\` |`
  - :24 `| \`__BANNER_NAME__\` | the banner door | as its file's name numbers it | the landing package, as maker 5105's round 6 left it | … | SAFE | \`__BANNER_SHA16__\` |`
- **The descriptor sweep.** I checked every cut, round and count descriptor against this round's SUMS and carry-fixed. Changed:
  - message :43 (7→8 files, door 5132's report added);
  - message :45 ("13 files: 11 reports and two READMEs"; "rounds 3, 3b, 4, 5b and 6"; "Four of the ten fixed reports"; "these 13 records");
  - message :71 ("round 5's landing carried 11 records; round 5b added the round-5 report as a twelfth, and round 6 door 5132's round-1 report as a thirteenth, each of which…; no module has run on the tree that holds them.");
  - doors README :3 (six→seven reports), :5 (round-1 report plus signing report), :11 and :42 (five→six fixed files), :28–:30 (the REFUSED statement);
  - makers README :24 (rounds 3, 3b, 4, 5b and 6);
  - log entry :6 (door 5132's report in the carried list);
  - the banner's carried list;
  - window header :14 ("13 files") and :16.
- **Checked consistent and left unchanged:** "8 files" / "5 files", "the tip's twelve files", "Each of those four reports ends SAFE", and message :68's "staged: 23 paths = 12 branch-side + 11 carried records" (attributed to round 5's dry run, and sitting in the carried round-5 report).

**B2 (:214)**, message :35.
- **Before:** "Every report named here is carried under evidence/doors/login-log-1-2026-10-14/ by its own name. … Each of the four reports ends SAFE:"
- **After:** "Every door report named here is carried under evidence/doors/login-log-1-2026-10-14/ by its own name; the investigation and maker 5105's reports under evidence/makers/login-log-1-2026-10-14/. … Each of those four reports ends SAFE:"

**A1 (:217)**
- **Banner.** Before: "…the hand's numbering in landing order, added to his next batch as item nine (`…STATE-2026-10-11.md:1729`, a line main's copy of that file predates)." After: "…the hand's numbering in landing order: its scheme was added to his next batch as item nine (`…STATE-2026-10-11.md:1729`) and the order that puts it at forty is the same file's `:1836`, lines main's copy of that file predates."
- **Log entry :4.** Before: "…reads as 40, the hand's numbering by landing order, added to his next batch as item 9 (`…:1729`, a line main's copy of that file predates)." After: "…reads as 40, the hand's numbering by landing order: its scheme was added to his next batch as item 9 (`…:1729`) and the order that puts LOGIN-LOG-1 at 40 is the same file's `:1836`, lines main's copy of that file predates."
- **Sources, checked:** STATE :1729 is "Added to his next batch — item 9, the register's numbering"; STATE :1836 is "The queue after J6, re-ordered by the hand … LOGIN-LOG-1 (40; …".
- **Message :21, my own accuracy fix.** In r5b the subject of "was added to his next batch" was the entry; :1729 adds the scheme. Before: "The register's entry 32 with its round-2 note, read as entry 40 at landing (the hand's numbering by landing order: …), was added to his next batch as item 9 at …:1729". After: "…is read as entry 40 at landing, the hand's numbering by landing order (…): the numbering scheme was added to his next batch as item 9 at …:1729, and the order that puts LOGIN-LOG-1 at 40 is the same file's :1836, lines main's copy of that file predates."

**A2 (:221)**, message :44→:45.
- **Before:** "…as item 11 at exchange/session-2026-10-11-claude/STATE-2026-10-11.md:1802."
- **After:** "…STATE-2026-10-11.md:1802, a line main's copy of that file predates."

**A3 (:223)**
- **Message :51→:52.** Before: "door 5109's round-1 A4 and door 5110's round-1 A3: the four door reports…". After: "door 5109's round-1 A4 and door 5110's round-1 A3, for the records this landing carries or main holds: …".
- **Its third bullet is now left in its own words:** message :64 and doors README :37 read `"Item 51 is not in the tip's \`FOUNDER-BATCH-2026-10-11.md\` (0 matches for \`LOGIN-LOG-1\`)." (DOOR-LOGIN-a-5109.md:153)`.

**A4 (:226)**, message :50→:51: "the revert note door 5110's A5 asks for" → "the revert note door 5110's A5 states".

**A5 (:228)**, message :16: "(the ponytail: comment above _password_matches)" → "(the ponytail: comment in _password_matches)".

**A6 (:230)** is left and named by its heading, with nothing beside it: message :65 and doors README :37 read `"**A6. Taken advisories carry cure clauses; left ones carry no "why".**" (DOOR-LOGIN-banner-5132.md:230)`.

**A7 (:233)**
- **Row re-pinned.** Door 5110's round-1 row is re-pinned from `5c64f601dd426c0a…` to `a17918bd1ae9690714d359677c9311db0bdd351c524f71d2764d99864538704b`. The hand's header correction is commit `2a58d3d06` in H, and the row's last line is still SAFE.
- **Doors README :36 (added):** "**Door 5110's round-1 report:** its first line, as the hand corrected it on 2026-10-14, discloses the hand's inserted line at its `:156`."

**A8 (:237)**, window :87, a new guard placed after the length cap, so that c14 still reaches the cap:
`[[ "$BN" =~ ^DOOR-LOGIN-banner(-r[0-9]+)?-[0-9]{4}\.md$ ]] || { echo "REFUSE: $BN is not a LOGIN-LOG-1 banner door report (DOOR-LOGIN-banner[-rN]-NNNN.md)"; exit 1; }`
Its control is c16.

**A9 (:240)**
- **New controls.** Door 5132's line numbers are round 5b's; round 6's window lines are given beside each:
  - c17 drives :169→:172 (the tip's sealed five);
  - c18 drives :193→:196–197 (`## 40`);
  - c19 drives :197→:200 (the evidence directory);
  - c20 drives :264–266→:267 (a README placeholder twice).
- **c1–c15 were re-run on the final pins.**

**A10 (:243)**
- **Window header :16:** "Made by maker 5105 (round 3)" → "Made by maker 5105 (rounds 3, 3b, 4, 5, 5b and 6)". Header :14: "12 files" → "13 files".
- **Correction of the basename length.** `DOOR-LOGIN-banner-5132.md` is **25** characters, not 28. 28 is the round-2 name `DOOR-LOGIN-banner-r2-5132.md`.

**Door 5132's round 1 is carried as history.** It is a fixed row; its last line is REFUSED; the guard over all ten rows reads net `[]` and raw `[]`. The only SSH-shaped string in it is the literal `user@host:path` at its :195, for which pii returns `[]`. It is named by its two headings verbatim, with nothing beside them, in three places:
- **message :39** (file name; :35 states the directory): `The banner door, door 5132, round 1 (DOOR-LOGIN-banner-5132.md): "**B1. …**" and "**B2. …**"`
- **doors README :28** (its own directory);
- **banner**, by full path: `The banner door, door 5132 (\`evidence/doors/login-log-1-2026-10-14/DOOR-LOGIN-banner-5132.md\`), in its round one: \`**B1. …**\` and \`**B2. …**\``

Why the banner names the round after the path: the long path token restarts the line, so only words placed after it move the wrap. "in its round one" after the path keeps every admitted basename length clean; "round one:" alone, and the other forms I tried, put a line opening with "5b's" or a `"`.

The banner names `DOOR-LOGIN-banner-r2-5132.md` **0** times, and `DOOR-LOGIN-banner-5132.md` once.

**Counts.**
- **CARRY_FIXED 9→10:** 4 unit door reports, 5029 r3, 5132 r1, INV-5093, and M r1, r2 and round5.
- **N_CARRIED 12→13:** ED 8 (4 unit doors, 5132 r1, 5029, the signing banner report, README) plus EM 5 (INV, M r1, r2, round5, README).
- **Staged in the merged state:** 25 = 12 branch-side + 13 carried records.
- **Residue:** 27 = 25 + fix_plan + log.

## 4. The re-freeze list (ruling 237): every package file, round 5b → round 6
Changed (sha16 before → after; source in brackets):
- free-tree-window-login1.sh 7464ebd98978ae16 → 04d4d7599f9f19ca [the template, via pin_5105.py]
- free-tree-window-login1.template.sh 7f952aeaa75b31f6 → 2b333a7f5b5f25d4 [maker edit: header, carry comment, row check 10, N_CARRIED 13, by-name guard, the "8 under" check]
- land-msg-login1.txt adb1094213538a99 → cebaf7133bc38c1c [maker edit, §3]
- banner-login1.txt 09771804f8008444 → d67c40d44fe04bb1 [maker edit, §3]
- log-entry-landing-login1.txt 7c446c0f129a2612 → d1ea381c741880e8 [maker edit, §3]
- README-doors-login1.md 5d5c33ab40a2ebb4 → ab14aa0f4d960137 [maker edit, §3]
- README-makers-login1.md 19c5618e8cbb8b04 → 91f990c0117dbd56 [maker edit: :24's rounds]
- carry-fixed.txt fde3bd30ba47fca1 → b7564a2b54f71e92 [H's files: the 5110 r1 re-pin and the 5132 r1 row]
- carry_5105.py 60791a9acb601f62 → 26419d77433d9a02 [the 5132 row and an SSH-shape count added]
- quotes_5105.py 9241c7aabc71c9c0 → dec6cb23fd8089f1 [5132 B1 :207, B2 :214, A6 :230; 5109 r1 :153; 5110 r1 :161]
- sums_5105.py b2f84e305a8dd73f → dcd7133c5a757e8e [four copies added, skip-pins dropped]
- controls/rebuild_5105.py 139dc1b0ca974430 → 85c93d512caaf0e8 [rewritten for round 6; c20 fixed, see §9]
- Re-derived from the window: harness/free-tree-window-login1.realrun.sh → 901d3107f7c9863f; harness/window-s1-mig0132.sh → d23e258607d3c740; controls/window-c5-last-line.sh → ccb118ae5dedf210; window-c12-basis.sh → 81e8fe4ae5f2dbfe; window-c10-marker.sh → 4213f33f6e5aa504; window-c15-carry-count.sh → 59ba6b176760583b

Added:
- controls/window-c8-h-standin.sh 5d2fe34215c5b744
- controls/window-c17-sealed-five.sh cb1102f441048015
- controls/window-c20-readme-twice.sh b8596ad601052183
- controls/README-doors-c20.md 47a59a6369f64efc

Dropped from SUMS: harness/window-s2-skip-pins.sh 16442e212d1993b8. It is round 5b's load-hold copy of the round-5b window, and no round-6 run used it. The file itself is kept.

Unchanged: resolve_5105.py eed1770894286f03, pin_5105.py 157d3c99c87c0d8a, fill_5105.py 6799649d58c6b33b, wrapcheck_5105.py 713667989426a652, harness/standin2_reg1_5105.py 9d750ab3d0fbbf6e, controls/mkstand_5105.sh a615f009124c9177, j6run/free-tree-window-j6.standin.sh 7f8e5702cb6ab56b, j6run/bin/gh 7004a945b7fa88d7, reg1-heading-74ecb4351.txt a32f089b75666442, reg1run/free-tree-window-reg1.standin-5105.sh 8fd220a3cc0dd59d.

The ten carried rows (H path; sha16; round 5b → round 6):
- unchanged: DOOR-LOGIN-a-5109 623598897fba2fa8, DOOR-LOGIN-a-r2-5109 b663651ffe200b28, DOOR-LOGIN-b-r2-5110 dcd16c092e1402db, floors/DOOR-AC16-b-r3-5029 86f2fdde558f3020, INV-LOGIN-LOG-1-5093 c88659658283dc8b, M r1 6814c4ff9611a895, M r2 f800aaf59476da2b, M round5 acf67d49806b2eb8;
- changed: DOOR-LOGIN-b-5110 5c64f601dd426c0a → a17918bd1ae96907 (the hand's header);
- added: DOOR-LOGIN-banner-5132 0d765003276d7886 (REFUSED).

SUMS-login1.txt: **35a3d837b5b6bc09**, 32 rows (round 5b's was 29).

## 5. The window diff, round 5b → round 6 final (`runs/window-r5b-to-r6.diff`, 45 lines, 29 changed lines, d34212b4c1941887)
- :14 "(#327's shape: 12 files)" → "13 files"
- :16 "Made by maker 5105 (round 3)" → "(rounds 3, 3b, 4, 5, 5b and 6)"
- :45–49, the five text pins:
  - PIN_BANNER 09771804… → d67c40d44fe04bb18ea311387609c96b98bdf844c5b1edea5b5e3b915bc0f6bf
  - PIN_LOGENTRY 7c446c0f… → d1ea381c741880e8b5882159948d5e3b0f2c7f4e54ffe1c14f3b1542ca6bed7d
  - PIN_MSG adb10942… → cebaf7133bc38c1ce1a80ab5c612bc6ace338b68fef00a34d95e35c54b66c423
  - PIN_README_DOORS 5d5c33ab… → ab14aa0f4d96013730ea2704eb6e716173854d5bc41a0eca2bcec846e3968a25
  - PIN_README_MAKERS 19c5618e… → 91f990c0117dbd566c40fc12b4b9c51aaf861a92c5065c1b8cdce8c7f618ba8c
  - PIN_RESOLVER, PIN_RULINGS13 and PIN_SEAL (d405f18b…) are unchanged.
- :56→56–57: the carry comment adds "door 5132's round-1 report on this package (the banner door's first read, ending REFUSED)"
- :62→63: door 5110's row 5c64f601… → a17918bd1ae9690714d359677c9311db0bdd351c524f71d2764d99864538704b
- +:67: `0d765003276d7886929eb2e0ef3b6c39ef2c372cce16d826c651c270935311bb exchange/session-2026-10-11-claude/DOOR-LOGIN-banner-5132.md evidence/doors/login-log-1-2026-10-14 REFUSED`
- :71–73→73–75: rows check `= 9` → `= 10`; FIXED_NAMES gains DOOR-LOGIN-banner-5132.md; `N_CARRIED=13   # 10 fixed reports, the signing banner door's report, and the two READMEs (8 under ED, 5 under EM)`
- +:87: the by-name guard (§3, A8)
- :297→300: `!= 7` → `!= 8`, with its message "(8 under {ED}, 5 under {EM})"

## 6. Runs on the final pins (window 04d4d759)
Clock: `uptime` on this host. Load before the heavy steps: 10:17 4.35; 10:17 4.39; 10:19 3.94; 10:21 4.66.

**s6 dry run.** `DRY_RUN=1 H_DRY=controls/hdry3 … EXPECT_BASE=d56d84227 BANNER_DOOR=…/DOOR-LOGIN-banner-r0-0000.md`; exit=0 (`runs/dry-s6-full.r6.txt`, cfa10ef17158fa56):
```
  sealed: main moved none of the 12 since e397136c5; the tip moves exactly the five
  REG-1 on the base: its register entry heading once; none of LOGIN-LOG-1's 2 register lines; no entry 40
  merge: git merge --no-ff --no-commit 3fe1f0ee3 over the merge base e397136c5, conflicted: ARCHITECTURE_MAP.md exchange/CHECKER_CHANGES.md
  §22: check_pins.py prints the seal intact (5 blocks); the derived manifest and CANON_SECTION22_SHA256 are both d405f18b12f75b8d
  sealed: exactly the five staged, each the tip's blob, admitted by the founder's dated basis (ruling 274)
  migrations: 133, 0001-0133 contiguous; LOGIN-LOG-1 adds none
  staged: 25 paths = 12 branch-side + 13 carried records; five sealed, admitted; the working tree equals the index
DRY RUN — nothing written. Would insert 45 banner lines + 1 blank (+46 -0) at fix_plan.md line 19, directly under the Now anchor, …
```

**s5 dry run.** exit=1 (`runs/dry-s1.r6.txt`):
`REFUSE: main's last migration is 0132, not REG-1's 0133, so this is not LOGIN-LOG-1's turn`

**Real run into tw8**, a fresh `--shared` clone of `s6-remote.git`.
- Setup: origin = the GitHub https URL, with insteadOf to the stand-in; pushurl `git@github.com:librationhq/platform.git`; `PYTHONPATH=<S>/5105/site` (bcrypt 5.0.0); the stand-in `gh`; the realrun harness.
- exit=0 (`runs/realrun-tw8.r6.txt`, 19f22730debdd730):
```
  HARNESS (maker 5105): a real run behind the stand-in's insteadOf; the pinned window refuses this
  staged: 25 paths = 12 branch-side + 13 carried records; five sealed, admitted; the working tree equals the index
  fix_plan: +46 -0   log: +6 -0   (removed must be 0)
  residue: 27 lines (the staged branch-side files and carried records + fix_plan + log), as expected
READY — before the gate: bcrypt 5.0.0 installed in the gate's python3 and recorded (checked above). …
```
- Committed with a fictional identity (Stand-in 5105, standin-5105@example.edu) as `e3d3f71883d8cefeffa4895ef1443c27a6883ee1`.
- Main's checker over it, `check_landing.py --base d56d84227 --head HEAD`: exit 0 (`runs/check-landing-tw8.r6.txt`, 99c2faca956984d9):
```
check_landing: base d56d84227  head HEAD  1 commit(s)  27 path(s)
• sealed set: ✓ 5 sealed path(s) touched, every commit in range declares the founder's own dated word
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 2228 added line(s) in 27 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
```
- Read-back of that commit:
  - fix_plan has 45 banner lines, at most 78 characters each, 0 lines opening with a digit, list marker, `#`, `>` or `"`, with line 64 blank; the fill appears once, the 5132 path once, and "its B1" 0 times;
  - the log tail holds the corrected `:1836` sentence once;
  - the doors README holds the merged :33 sentence once and no `__` placeholder.

**Message checks.**
- `check_landing.py --message` on the d56d84227 fill: exit 0, printing "founder 2026-10-13 · rulings 259 (class 6) and 270 (exchange/RULINGS_2026-10-13.…".
- `git interpret-trailers --parse`: `Landing-Basis Claude-Session Co-Authored-By`.
- The message's last blank line is line 75 of 78.

**Person-data guard (main's pii.py).**
- Message: raw `['email']`, net `[]`. The one address is the Co-Authored-By trailer's noreply.
- Banner, log entry, doors README, makers README: raw `[]`, net `[]`.
- Ten rows (`carry_5105.py`): `net-dirty [] raw-dirty [] receipt-runs 0 digest-lines 0`; account name in 4 files, 6 occurrences (5109 r1 2, 5110 r1 1, M r1 2, M r2 1).

**quotes_5105.py:** `failures []`.

**Wrap for the round-2 fill.**
- `DOOR-LOGIN-banner-r2-5132.md` is 28 characters: 45 lines, longest 78, no bad line. The same holds for 25 characters (`…-5133.md`) and 29 (`…-r10-5132.md`).
- wrapcheck over lengths 20–44: only 39–44 break, and the window's 38-character cap refuses those (c14).

## 7. Controls on the final pins (one per call; each exit 1; last line verbatim)
- c1 (s6, EXPECT_BASE 025aa6b5c): `REFUSE: HEAD d56d84227 != 025aa6b5c`
- c2a (c2n, J6 only): `REFUSE: main's last migration is 0132, not REG-1's 0133, so this is not LOGIN-LOG-1's turn`
- c2b (c2n, s1 harness): `REFUSE: main holds REG-1's register entry heading 0 times, not once, so this is not LOGIN-LOG-1's turn`
- c3 (c3n): `REFUSE: main already holds 2 of LOGIN-LOG-1's 2 register lines`
- c4 (hdry4: hdry3 with one byte appended to 5132's report): `REFUSE: exchange/session-2026-10-11-claude/DOOR-LOGIN-banner-5132.md in the hand's checkout is not the pinned bytes`
- c5: `REFUSE: exchange/session-2026-10-11-claude/INV-LOGIN-LOG-1-5093.md does not end with its pinned last line`
- c6 (tw-c6n): `REFUSE: a push URL of origin is not the GitHub remote: https://github.com/someone-else/platform.git`; 0 porcelain lines
- c7 (tw-c7n): `REFUSE: a push URL of origin is not the GitHub remote: <J>/controls/elsewhere.git`; 0 porcelain lines
- c8 (the pinned window with only H→hdry3, a real run on tw-c8n): `REFUSE: git rewrites origin to <J>/s6-remote.git (a url.<base>.insteadOf), which is not the GitHub remote`; 0 porcelain lines
- c9: `REFUSE: the message differs from the pinned bytes beyond its two fills`
- c10: `REFUSE: a conflict marker is left in exchange/CHECKER_CHANGES.md`
- c11 (c11n): `REFUSE: main moved a sealed path since e397136c595aa51ca14dbf7da33827b55ab3850f, so the unit's seal must be re-derived first: .gitignore`
- c12: `REFUSE: the message's basis does not open with the founder's dated word of ruling 274: unattended · rulings 259 (class 6) and 270 (exchange/RULINGS_20…`
- c13 (tw-c13n, no bcrypt on the path): `REFUSE: this python3 does not import bcrypt 5.0.0, so the gate's oracle would fail on import; install bcrypt==5.0.0 in it (ruling 270's pin) and record that before the gate`; 0 porcelain lines
- c14 (43-character name): `REFUSE: the banner door's basename is 43 characters; the banner's wrap admits at most 38`
- c15 (N_CARRIED=14): `REFUSE: the carried records are 13 files, not 14 (8 under evidence/doors/login-log-1-2026-10-14, 5 under evidence/makers/login-log-1-2026-10-14)`
- c16, new, A8 (pinned window, BANNER_DOOR `journeys/DOOR-EM1-banner-r2-5122.md`, H read-only): `REFUSE: DOOR-EM1-banner-r2-5122.md is not a LOGIN-LOG-1 banner door report (DOOR-LOGIN-banner[-rN]-NNNN.md)`
- c17, new (SEALED5 without the Dockerfile): `REFUSE: the tip's sealed paths are not the five`
- c18, new (stand-in `d5a905069`, `## 40 · control` appended to the register): `REFUSE: main already holds a register entry 40`
- c19, new (stand-in `018901bf0`, `evidence/doors/login-log-1-2026-10-14/control.md`): `REFUSE: main already holds an evidence directory for LOGIN-LOG-1`
- c20, new (a doors README with `__BANNER_NAME__` twice, its pin in the copy): `REFUSE: __BANNER_NAME__ is not exactly once in <J>/controls/README-doors-c20.md`

Capture digests (sha16): c1 02d370ecd84a5be0, c2a cead9a3af20b437c, c2b 6114b87dede52110, c3 c37397d1d4f5739d, c4 1aa8e9a0f83953c5, c5 e1970fa47af893d7, c6 91036ada94cf8b77, c7 278af7479e853f84, c8 274ed2813c7653fe, c9 55a60a9215fd6f7d, c10 499d4356e5bf1ffb, c11 68173077eee96d60, c12 aac81091bec20ca2, c13 aac35309d1de0ec1, c14 cab91e3fc6843d17, c15 f6133a8eb53b866f, c16 02d2dc16f30012fd, c17 941d6a255b265e78, c18 97c4923000404cee, c19 4ab2ae187bec14a5, c20 79ebc4e6c3aa70e0.

## 8. Stand-ins and harness, disclosed
- **No SAFE report of the guarded name exists in H yet.** So the dry runs use `H_DRY=controls/hdry3`: the ten rows plus `DOOR-LOGIN-banner-r0-0000.md`, which is EM-1's banner bytes ending SAFE, under an admitted name.
- **The real runs use the realrun harness.** It is two lines off the pinned window: H→hdry3, and the insteadOf refusal turned into an echo. c8 shows that the pinned window refuses that insteadOf.
- **c16 reads H** (read-only) for `journeys/DOOR-EM1-banner-r2-5122.md`.
- **Control messages.** They carry the r0-0000 fill, at their stand-ins' bases: c3 `37b1b153d`, c11 `999b2c031`, c18 `d5a905069`, c19 `018901bf0`, c9 and c12 `d56d84227`.

## 9. What the brief asked that I did not do, what is left, and slips
- **Open for the orchestrator: A9's other refusals.** A9's first bullet also names :199 (now :202, the stranger contract and ledger), :201–223 (now :204–226, rule 36) and :248–251 (now :251–254, the seal). None of them has a control: the brief's A9 named four refusals, and I built those four. Message :56 lists A9 as taken and names exactly the four controls added, and the message does not name the rest as left. A9's bullet cannot be quoted as left in its own words, because it also names the four now controlled. Options:
  - (a) controls for the three: two window copies, plus a stand-in for the ledger;
  - (b) a sentence naming them left, in the hand's words.
  - First recommendation (a), second (b). Either one is a re-pin.
- **A10's second bullet** (brief and report figures) has no text cure; it is answered by §3 of this report.
- **Not carried:** this report, and maker 5105's rounds 3, 3b, 4 and 5b (the message says so).
- **No module run**, by the brief. The figures stand in the carried round-5 report.
- **Slip 1: c20's first run failed for the wrong reason.** On window 4c89b675, c20 printed `line 100: README_MAKERS: unbound variable`: my rebuild put a `# CONTROL` comment mid-line and commented out the README_MAKERS assignment. I fixed it in rebuild_5105.py, and c20 has refused correctly on every run since, the final one included.
- **Slip 2: defects of my own, caught before hand-back.** My first round-6 log-entry edit dropped two verbs, and my first banner put labels beside the headings. Both were caught before hand-back, as §1 records.
- **Rule held.** Every control ran one per call, with no `cd`, no `&` chain, and no shell variable named `path`.

## 10. Files, line counts and sha16 (final; under J)
| file | lines | sha16 |
|---|---|---|
| free-tree-window-login1.sh | 380 | 04d4d7599f9f19ca |
| template | 359 | 2b333a7f5b5f25d4 |
| land-msg-login1.txt | 78 (19,379 bytes unfilled) | cebaf7133bc38c1c |
| banner-login1.txt | 1 paragraph, 3,196 bytes, 45 wrapped lines | d67c40d44fe04bb1 |
| log-entry-landing-login1.txt | 6 (3,031 bytes) | d1ea381c741880e8 |
| README-doors-login1.md | 42 (7,774 bytes) | ab14aa0f4d960137 |
| README-makers-login1.md | 28 | 91f990c0117dbd56 |
| carry-fixed.txt | 10 | b7564a2b54f71e92 |
| filled/land-msg-login1.r6-d56d84227.txt | 78 | ada97112abd3af4c |
| controls/msg-c18.txt | 78 | 2bf1342dba56a0fb |
| controls/msg-c19.txt | 78 | 5cfc14841f36b91d |
| worddiff_5105.py (new helper) | 13 | 4f8eeff7690a787e |
| SUMS-login1.txt | 32 rows | 35a3d837b5b6bc09 |

Kept intermediates:
- free-tree-window-login1.r6a.sh 4c89b675f4889a15
- free-tree-window-login1.r6b.sh 346f7522a3703b5c
- banner-login1.r6a.txt a3111cbb16a3d5d6
- README-doors-login1.r6a.md ce1ae6de6fa36106
- log-entry-landing-login1.r6a.txt e72fac9cb0506c29

## 11. Revert
- **No repository needs a revert:** round 6 committed nothing to any repository. The throwaway commits live only in scratch clones.
- **To return the package to round 5b,** copy each `*.r5b.*` over its live name: `free-tree-window-login1`, `free-tree-window-login1.template`, `land-msg-login1`, `banner-login1`, `log-entry-landing-login1`, `README-doors-login1`, `README-makers-login1`, `carry-fixed`, `SUMS-login1`.
- **Gap:** the four changed helpers (carry_5105.py, quotes_5105.py, sums_5105.py, controls/rebuild_5105.py) have no `.r5b` copy. Only their round-5b digests remain, in SUMS-login1.r5b.txt.

## 12. Branch pushed
None this round. `claude/login1-5105` is on origin at `3fe1f0ee34251950c2c5ffa2f83541cf2a7b320c`.

Cost: tokens unmeasured.
