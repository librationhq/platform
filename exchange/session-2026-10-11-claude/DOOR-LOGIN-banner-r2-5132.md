*Saved verbatim by the orchestrating hand from door 5132's round-2 SubagentHandback message (LOGIN-LOG-1's banner door on the round-6b package: REFUSED; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 11:10 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: LOGIN-LOG-1's second counted refusal under ruling 237; a fresh door reads the next cut; this report is carried as history.*

# DOOR 5132: LOGIN-LOG-1's banner door, round 2 (`DOOR-LOGIN-banner-r2-5132.md`)

**Verdict: REFUSED — the round-6b cut is described as round 6 in two places, so a fresh door reads next under ruling 237.**

My round-1 B2 is cured. My round-1 B1 is cured for the round-1 row, but the cure repeats the same fault in two new places. Round 6b re-cut the package after round 6, and the package's texts never name round 6b:
- the doors README's signing row says this door reads the package "as maker 5105's round 6 left it";
- the message credits five controls that round 6b built to "maker round 6".

Everything else I checked holds:
- every pin, the 10 carried rows from H, SUMS (35 rows) and the fill;
- every quotation, and my round-1 report named by path and by its two headings with nothing beside them;
- every count with its split (13 = 10 + 1 + 2; 8 under doors, 5 under makers; 25 staged = 12 + 13);
- the seal, rule 36, rule 38 and ruling 241;
- the guard, the trailers and `check_landing.py --message`;
- the dry runs, the real run, `check_landing` over `tw9`, and all 26 controls' refusal strings.

## STATE
- **Clock** (`TZ=Asia/Kolkata date`): opened Wed Oct 14 10:55:00 IST 2026; closed Wed Oct 14 11:05:19 IST 2026.
- **H at open:** HEAD `b412f8378`, porcelain 0 lines.
- **H at close:** HEAD `63ec99313`, porcelain 0 lines.
  - `b412f8378` is an ancestor of `63ec99313` (exit 0).
  - The commits in between change five files: the cost ledger (+2 −1), `DOOR-CI-333-libration-door.md` (+236), STATE (+2), `journeys/DOOR-J6-banner-r2-5129.md` (1/1) and `journeys/DOOR-J6-banner-r3-5133.md` (+119). None of them is a carried row.
- **Refs:** `claude/login1-5105` is at `3fe1f0ee3`; origin/main is at `89416c7b7` (no fetch); local main is at `a2eed0dfb`.
- **What I wrote, and where:**
  - Under `<S>/5132/r2/`: three filled message copies, main's `pii.py`, and one `check_landing` output. I deleted the directory at close (`rm -r` exit 0; then `ls | grep -c '^5132$'` returned 0).
  - Nothing in H, W, the package or its clones. No fetch, no `gh`, no module, no container, no window run.
  - I read the clones only with `git --git-dir=… --no-optional-locks log`, `rev-parse` and `diff`.
  - No `cd` in any chain this round.
- **Uncarried reports I read:** the round-6 and round-6b reports, for what the package is. The round-6 one I read with its SSH-spelling lines filtered out. No finding rests on their words alone.

## (1) My round-1 B1 and B2, as cured
- **Round-1 B1, the round-1 row:** doors README `:23` now reads `DOOR-LOGIN-banner-5132.md | 5132, the banner door | 1 | the landing package, as maker 5105's round 5b left it | … | REFUSED | b07033467c171ff4`. That is true of what I read in round 1 (window `7464ebd98978ae16`).
- **Round-1 B1, the signing row:** `:24` reads "the landing package, as maker 5105's round 6 left it". That is not the cut I read; see B1 below.
- **Round-1 B2:** message `:35` now reads "Every door report named here is carried under evidence/doors/login-log-1-2026-10-14/ by its own name; the investigation and maker 5105's reports under evidence/makers/login-log-1-2026-10-14/". This is true:
  - `CARRY_FIXED` sends 6 door rows to `evidence/doors` and 4 rows to `evidence/makers`;
  - the paragraph names the four door reports, door 5029's report, mine (`:39`) and the banner door's (`:40`).
  - Cured.
- **The maker's descriptor sweep holds for every count:**
  - message `:43` ("8 files") and `:44` ("5 files");
  - message `:45` ("13 files: 11 reports and two READMEs"; "Four of the ten fixed reports …, six times"; "these 13 records");
  - message `:71` ("round 5b added … a twelfth, and round 6 door 5132's round-1 report as a thirteenth");
  - doors README `:3` (seven reports), `:11` and `:43` (six fixed files), `:28` and `:30`;
  - the log entry's carried list.
- **The sweep did not reach round 6b.** `grep` of the five texts for round descriptors finds round 6b nowhere. The only "6b" hits are inside the sha16 `acf67d49806b2eb8`. This is the subject of B1 and B2.

## (2) My round-1 advisories, as taken
- **A1:** the banner and the entry now read "its scheme was added to his next batch as item nine/9 (`…:1729`) and the order that puts it/LOGIN-LOG-1 at forty/40 is the same file's `:1836`, lines main's copy of that file predates". STATE `:1729` and `:1836` are unchanged (STATE is +34 −0 since round 1, append-only). No later line renumbers the entry.
- **A2:** message `:45` now reads "…:1802, a line main's copy of that file predates". ✓
- **A3:** message `:52` reads "… door 5110's round-1 A3, for the records this landing carries or main holds". Message `:64` and doors README `:38` leave A4's third bullet in its own words:
  - "Item 51 is not in the tip's `FOUNDER-BATCH-2026-10-11.md` (0 matches for `LOGIN-LOG-1`)." (DOOR-LOGIN-a-5109.md:153);
  - `sed -n 153p` returns that bullet. ✓
- **A4:** message `:51` now reads "states". ✓
- **A5:** message `:16` now reads "in _password_matches". ✓
- **A7:**
  - door 5110's round-1 row is re-pinned to `a17918bd1ae96907` (H commit `2a58d3d06`, 2026-10-14 09:45; one line changed);
  - the word-diff shows the header now says "the hand inserted the line at this file's :156, … on 2026-10-13 before the save was committed …; it is the hand's sentence, not the door's";
  - doors README `:36` says so. ✓
- **A8:** the by-name guard is at window `:87`, after the length cap: `^DOOR-LOGIN-banner(-r[0-9]+)?-[0-9]{4}\.md$`.
  - c16: `REFUSE: DOOR-EM1-banner-r2-5122.md is not a LOGIN-LOG-1 banner door report (DOOR-LOGIN-banner[-rN]-NNNN.md)`;
  - `DOOR-LOGIN-banner-r2-5132.md` matches (True);
  - `FIXED_NAMES` (`:88`) keeps my round-1 name from being overwritten. ✓
- **A9, the controls and their refusal lines:**
  - c17 `:172` `REFUSE: the tip's sealed paths are not the five`;
  - c18 `:197` `REFUSE: main already holds a register entry 40`;
  - c19 `:200` `REFUSE: main already holds an evidence directory for LOGIN-LOG-1`;
  - c20 `:267` `REFUSE: __BANNER_NAME__ is not exactly once in <J>/controls/README-doors-c20.md`;
  - c21 `:202` `REFUSE: the tip changes the stranger-source contract or the capability ledger`;
  - c22 `:204` `REFUSE: exchange/RULINGS_2026-10-13.md is not on main at its pinned bytes (rule 36)`;
  - c22b `:224` `REFUSE: exchange/STANDING_AUTHORITY.md:143 does not open '**36 · '`;
  - c23 `:254` `REFUSE: the merged tree's §22 manifest and seal are not the unit's d405f18b12f75b8d: …`;
  - c23b `:251` `REFUSE: evals/check_pins.py refuses the merged tree:`.
- **A9, the round-1 controls:** c1–c15 were re-run on the final pins.
- **A9, the message's clause:** it names seven subjects (c17–c20, c21, c22/c22b, c23/c23b), and every named subject has a control. The seal refusal at `:252` has none, and the texts do not say so (A2 below).
- **A10:** the window header `:16` now reads "rounds 3, 3b, 4, 5, 5b and 6" (A5 below). The round-6 report corrects the basename figure: `DOOR-LOGIN-banner-5132.md` is 25 characters, and 28 is the round-2 name.
- **A6:** left, and named by heading at message `:65` and doors README `:38`, with nothing beside it. ✓

## (3) My round-1 report, carried
- **The carried row:** `DOOR-LOGIN-banner-5132.md` hashes to sha256/16 `b07033467c171ff4`; 258 lines; last line `REFUSED`; the window row ends `REFUSED`.
- **The re-cut changed only the header:** `git diff --numstat ebafeb223 c9e247ee5` → `1 1`. Cited lines: `:207` B1, `:214` B2, `:230` A6.
- **Named by path and by its two headings, with nothing beside them, in three places:**
  - banner: "The banner door, door 5132 (`evidence/doors/login-log-1-2026-10-14/DOOR-LOGIN-banner-5132.md`), in its round one: `**B1. …**` and `**B2. …**`";
  - message `:39`;
  - doors README `:28`.
  - Each heading appears exactly once in each of the three (my count).
  - The entry lists the report without its headings, which the brief does not ask of it.
- **The re-cut header, judged against the hand's rule (`STATE:1830`).** It holds:
  - it gives the door, the round, the verdict word and the hand's classification ("LOGIN-LOG-1's first counted refusal under ruling 237");
  - it discloses the re-cut and names the first header by commit `ebafeb223`;
  - it summarises none of the refusal's grounds, counts none and scopes none.
  - Two exceptions: its cure clause is B1's second site, and its time label is A4 below.

## (4) Counts, pins, runs
- **Pins:** each PIN_* equals its file: banner `d67c40d4…`, entry `d1ea381c…`, message `fe5df198…`, doors README `e87c9600…`, makers README `91f990c0…`, resolver `eed17708…` (unchanged). `PIN_RULINGS13` and `PIN_SEAL` are unchanged since round 1.
- **Syntax:** `bash -n` → `bash -n exit=0`.
- **Line counts:** window 380, message 78, doors README 43, makers README 28, entry 6, `carry-fixed.txt` 10.
- **SUMS:** recomputed `rows 35 bad 0`, sha `49e72960d6875b9b`, at open and at close.
- **The 10 rows, recomputed from H:** the window's heredoc equals `carry-fixed.txt` (True, 10 rows), and every row's sha256 and last line matches (10 × True, True). Split: 6 under doors, 4 under makers. Hence 13 = 10 + 1 + 2, split 8/5, matching window `:73-75` and `:300`.
- **The fill:** `fill_5105.py d56d84227 DOOR-LOGIN-banner-r0-0000.md` gives a file `cmp`-equal to `filled/land-msg-login1.r6-d56d84227.txt` (exit 0).
  - That copy and my own (`89416c7b7`, `DOOR-LOGIN-banner-r2-5132.md`) each contain each fill once, and both hash to `fe5df198c7e7b6bb` with the fills reverted.
- **Runs:**
  - `dry-s6-full.r6b.txt` reaches the seal ("§22: … both d405f18b12f75b8d"), "staged: 25 paths = 12 branch-side + 13 carried records", and "Would insert 45 banner lines + 1 blank";
  - `dry-s1.r6b.txt` refuses with `REFUSE: main's last migration is 0132, not REG-1's 0133, so this is not LOGIN-LOG-1's turn`;
  - `realrun-tw9.r6b.txt` reaches READY: "fix_plan: +46 -0   log: +6 -0", residue 27.
- **`tw9`:** commit `6adbc8ae6` on parent `d56d84227` carries 27 paths, the 13 records among them.
  - `check-landing-tw9.r6b.txt`: "27 path(s)", all five checks ✓, "check_landing: ✓ all five checks clean".
  - Its 12 sealed paths: the five moved paths sit at the tip's blob, and the seven others equal both the tip and the base.
- **The 26 controls:**
  - every refusal string is the window's own (c1–c15 as in round 1; c16–c23b at the lines above);
  - each control copy differs from the window only in its control line(s), as `diff` shows.
- **`check_landing` and trailers:** `PYTHONDONTWRITEBYTECODE=1 python3 -P H/evals/check_landing.py --message <my r2 fill>` → exit 0, printing "founder 2026-10-13 · rulings 259 (class 6) and 270 (…".
  - H's `check_landing.py` blob equals main's (`4f6e7c30…`).
  - `interpret-trailers --parse` finds Landing-Basis, Claude-Session and Co-Authored-By, contiguous at `:76-78`.
- **The guard,** main's `pii.py`:
  - the message reads raw `['email']` and net `[]` (the trailer address, once);
  - the banner, the entry and both READMEs read `[]` and `[]`;
  - all ten rows read `[]` and `[]`;
  - the account name occurs 6 times in 4 files (5109 r1 2, 5110 r1 1, maker r1 2, maker r2 1); my round-1 report has none.
- **The wrap** with `evidence/doors/login-log-1-2026-10-14/DOOR-LOGIN-banner-r2-5132.md` (28 characters): 45 lines, longest 78, bad `[]`. The banner names `DOOR-LOGIN-banner-r2-5132` 0 times.
- **Every new quoted span,** each found once in its cited source: my two headings (`:207`, `:214`), my A6 (`:230`), and 5109's `:153` bullet.

## (5) What the cure could have disturbed
- **The resolver** is unchanged (`eed1770894286f03`).
- **The seal:**
  - `PIN_SEAL` and window `:251-254` are unchanged in logic;
  - `seal-derived.txt` is unchanged;
  - the tw9 sealed paths are as stated in (4).
- **Rule 36:** the 13 cite rows and the rulings pin are byte-unchanged since round 1, and all 13 lines open as cited on `89416c7b7`.
- **Rule 38:** every record the texts rest on is carried or on main, except as follows:
  - STATE `:1729`, `:1802` and `:1836`, and item 51 of the founder batch, are each said in the texts to be absent from main's copy;
  - the reports of rounds 3, 3b, 4, 5b and 6 are named as not carried;
  - round 6b is not named (A1).
- **Ruling 241:** no new span of his words appears. The new quotations are doors' headings.
- **The hand's rules of today:**
  - no run figure rests on an uncarried report: the figures are the carried round-5 report's;
  - the carry sentence is scoped (round-1 B2 cured);
  - the header rule holds, as judged in (3);
  - "no stale cut descriptor" fails (B1 and B2).

## BLOCKING

**B1. The doors README's signing row says the banner door read "the landing package, as maker 5105's round 6 left it"; the cut it reads is round 6b's. My round-1 report's re-cut header names the cure the same way.**
- **The row:** `README-doors-login1.md:24`.
- **What round 6 left:** window `04d4d7599f9f19ca`, message `cebaf7133bc38c1c`, doors README `ab14aa0f4d960137`.
  - My `diff` of each `*.r6.*` file against its live copy shows round 6b changed the message `:56`, the doors README (`:23`'s sha column and a new `:37`), carry row 6, and window `:47-48` and `:67`.
  - Round 6's carry row pins my round-1 report at `0d765003…`, which no longer matches H. The file has hashed to `b07033467c171ff4` since `c9e247ee5` (10:25:43), so the round-6 package would refuse at window `:93`.
- **What this door reads:** round 6b's cut: window `291feb96d646e2e0`, message `fe5df198c7e7b6bb`, doors README `e87c960047d1701c`, carry `af65875e80fd9319`.
- **The package's own convention keeps a "b" round separate:**
  - message `:45` and makers README `:24` list "rounds 3, 3b, 4, 5b and 6";
  - round 6b has its own report in H;
  - this README's `:23` (the cure of my round-1 B1) says "round 5b", not "round 5".
- **The second site** is the carried header of `DOOR-LOGIN-banner-5132.md`: "the cure is maker 5105's round 6 for this door's round 2". This round 2 reads round 6b's cut, and round 6b built c21–c23b and re-pinned rows.
- This is the class of my round-1 B1 and of door 5129's B3.
- **Cure:**
  - "round 6b" in `:24`;
  - for the header clause, either name rounds 6 and 6b or drop it (the hand's rule allows naming the cure "not at all"); either re-cut re-pins row 6;
  - then re-pin.

**B2. Message `:56` credits to "maker round 6" the controls round 6b built.**
- **The clause:** "door 5132's round-1 A1, A2, A3, A4, A5, A7, A8, A9 and A10, in maker round 6: … controls for the tip's sealed paths, entry 40, the evidence directory, a README placeholder, the stranger-source contract and the capability ledger, rule 36's rulings file and cited lines, and the §22 seal; and the window header names its rounds."
- **The bytes contradict it for five of the nine controls the clause names:**
  - `:56` is one of the lines round 6b changed (`diff land-msg-login1.r6.txt land-msg-login1.txt`);
  - `controls/r6-04d4d759/` holds c1–c20 only (21 captures); c21, c22, c22b, c23 and c23b exist only in the 6b cut;
  - their window copies are SUMS rows 33-35;
  - the hand's own record, STATE `:1916`, reads "round 6b builds controls for the three refusals door 5132's A9 named beyond the four round 6 built".
- **Cure:** attribute the controls to rounds 6 and 6b (and see A5), then re-pin.

## Advisory
- **A1. The not-carried lists omit round 6b's report, and it is the only record in H of five controls.**
  - Message `:45` and makers README `:24` list rounds 3, 3b, 4, 5b and 6.
  - Round 6b's report is the only record in H of c21–c23b and of `:252` being uncontrolled, and the texts name round 6b nowhere.
  - It carries no SSH spelling. Carrying it, or naming it as not carried with the control runs said to sit only in the scratch package, would close the gap.
- **A2. The seal refusal at window `:252` has no control, and the texts do not say so.**
  - `:252` is the refusal for a `check_pins.py` that exits 0 without printing "• §22 seal: ✓ intact (5 blocks)".
  - The message's "controls for … the §22 seal" holds for `:251` (c23b) and `:254` (c23).
  - Only the uncarried round-6b report records the gap.
- **A3. Doors README `:12` says "Nothing in them is changed." while `:36-37` disclose changes.**
  - `:36-37` say the hand inserted a line into door 5110's round-1 report on 2026-10-13, and re-cut two save headers on 2026-10-14.
  - Read as "the carry changes nothing", `:12` holds; as written it reads absolute. Scoping it ("The window changes nothing in them") would match the disclosures.
- **A4. The re-cut header replaced the first header's precise time with an unread label.**
  - At `ebafeb223` my round-1 header read "extracted by scratchpad/handback.py at 09:44 IST"; the re-cut reads "09:4x IST", and the re-cut does not say so.
  - That is an unread label, against the rule that a label is read from `date`.
- **A5. The window header names rounds 3 to 6, but the window was re-pinned in round 6b.**
  - `:16` reads "rounds 3, 3b, 4, 5, 5b and 6"; the round-6b window differs from round 6's at `:47-48` and `:67`.
  - The header is not carried, but message `:56`'s "the window header names its rounds" rests on it.
- **A6. My own round-1 report carries a placeholder an SSH-shape scan counts once — my slip, disclosed.**
  - At its `:195` it holds the placeholder (user, at-sign, host, colon, path) that I wrote in my §6.
  - `carry_5105.py`'s SSH-shape scan counts it once.
  - Main's guard reads raw `[]` and net `[]` for it, and `check_landing` over `tw9`, which carries the file, is clean.
- **A7. Every run read the hand's checkout through a stand-in, so the window's real-H path for the banner report has never run.**
  - The dry runs and the real run read the rows through `controls/hdry3`: the ten rows plus `DOOR-LOGIN-banner-r0-0000.md`, which holds EM-1's banner bytes (sha16 `138f69d05c87bbf9`). No SAFE report under the guarded name existed in H.
  - I recomputed the ten rows from H itself.
  - The window's read of the real banner report in H is first exercised by the real run.

## Could not verify
- **The real main of LOGIN-LOG-1's turn.**
  - AC-10 is recorded on main at `4de20a160` (STATE `:1912`, 10:19:14). That commit is not in H's store (`cat-file`: not a valid object).
  - AC-10's branch tip `dd03c699c` moves none of the twelve sealed paths over its merge base `a2eed0dfb`: my `diff` printed nothing.
  - STAGING-1, MB-1, the appeals, EM-1, J6 and REG-1 have not landed.
  - The window re-checks the base, 0133, REG-1's heading, the sealed set and the seal at run time.
- **The module runs.** Only the round-5 captures exist. As the texts say, no module has run on a tree holding the twelfth and thirteenth records.
- **The gate's python3:** whether it will import bcrypt 5.0.0 at the real run. c13 shows the window refuses if it does not.
- **CI, Python 3.12, and a Docker build.**
- **Line `:156` of door 5110's round-1 report:** who wrote it, beyond its header's own account (which now says the hand did).

REFUSED
