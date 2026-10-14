*Saved verbatim by the orchestrating hand from door 5132's round-1 SubagentHandback message (LOGIN-LOG-1's first banner door on the round-5b package: REFUSED; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:44 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. The hand's classification: the door had not signed this cut, so this is LOGIN-LOG-1's first counted refusal under ruling 237; the cure ran as maker 5105's rounds 6 and 6b, and this door's round 2 read round 6b's cut; this report is carried as history. This header was re-cut at 10:25 IST, 2026-10-14, to the bare form the hand set after records door 5130's A1 — the door, the round, the verdict word and the hand's classification, never a summary of the refusal's grounds in the hand's words; the first header's summary is in the session branch's history, commit ebafeb223. This header was re-cut again at 11:12 IST, 2026-10-14, on door 5132's round-2 B1 and A4: the cure clause had named round 6 where the cut its round 2 read is round 6b's, and the 10:25 re-cut had replaced the first header's read time, 09:44 IST, with the unread label 09:4x; both are corrected above, and the 10:25 header is in the session branch's history, commit c9e247ee5.*

# DOOR 5132: LOGIN-LOG-1's banner door, round 1 (`DOOR-LOGIN-banner-5132.md`)

I was a fresh door on this package. I built none of LOGIN-LOG-1 and none of the package, and I read none of it before this round. Report-only.

## STATE
- **Clock** (`TZ=Asia/Kolkata date`): open Wed Oct 14 09:17:57 IST 2026; close Wed Oct 14 09:40:34 IST 2026.
- **H at open:** HEAD `4b60f8bb1`, porcelain 0 lines.
- **H at close:** HEAD `e8e8fb549`, porcelain 0 lines.
  - The six commits in between are the hand's records commits. `4b60f8bb1` is an ancestor of `e8e8fb549` (exit 0).
  - Numstat over those six: the cost ledger +5 −3, STATE +6 −0, and three new reports.
  - None of the nine carried rows changed, and no STATE line I cite changed.
- **Refs:** `claude/login1-5105` = `3fe1f0ee3`; `origin/main` = `89416c7b7`; local `main` = `a2eed0dfb`.
- **The package at close**, re-hashed by sha16: window `7464ebd98978ae16`, resolver `eed1770894286f03`, message `adb1094213538a99`, banner `09771804f8008444`, entry `7c446c0f129a2612`, doors README `5d5c33ab40a2ebb4`, makers README `19c5618e8cbb8b04`, `carry-fixed.txt` `fde3bd30ba47fca1`, SUMS `fdebc82e165b8a87`.
- **My writes:** all under `<S>/5132/`: two filled message copies, an export of main's `pii.py`, one `check_landing` output and one heading extract. I deleted the directory at close (`rm -r` exit 0; `ls | grep -c '^5132$'` → 0).
  - Nothing was written in H, in W, in the package or in its clones.
  - No fetch, no `gh`, no module run, no container, no window run.
  - I read the clones only with `git --git-dir=… --no-optional-locks log/rev-parse`.
- **Slip, disclosed:** one shell call opened with `cd /tmp 2>/dev/null;` before a read-only `grep -c` loop. That is a `cd` in a chain, against the brief. It wrote nothing, and I used its output only as counts.
- **Reads beyond the carried rows:** I read the uncarried round-5b report and INV-L's opening lines to learn what the package is. No finding rests on their words alone.

## (1) Pins, syntax, SUMS, fill
- **Line counts** (`wc -l`): window 377, resolver 91, message 74, banner 1.
- **Syntax:** `bash -n free-tree-window-login1.sh` → `bash -n exit=0`.
- **SUMS,** recomputed by python: `rows 29 bad 0`; the SUMS file's own sha256 is `fdebc82e165b8a87…`.
- **Each PIN_* equals its file:** BANNER `09771804…`, LOGENTRY `7c446c0f…`, MSG `adb10942…`, README_DOORS `5d5c33ab…`, README_MAKERS `19c5618e…`, RESOLVER `eed17708…` (every SUMS row OK).
  - `git show 89416c7b7:exchange/RULINGS_2026-10-13.md | shasum -a 256` → `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b` = PIN_RULINGS13.
  - `git show 3fe1f0ee3:evals/check_pins.py` → `195:CANON_SECTION22_SHA256 = "d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e"` = PIN_SEAL.
- **CARRY_FIXED:** the heredoc equals `carry-fixed.txt` (True, 9 rows).
  - Each row's sha256 and last non-empty line hold against H: 9 × (True, True).
  - The INV file ends `\n\n`, and its pinned last line `- **Cost:** tokens unmeasured.` is its last non-empty line.
  - Fixed split: 5 rows under doors, 4 under makers.
- **Round-5 window → this window** (`diff`): the header comment at `:14`, five PIN_* lines, the carry comment, the ninth row, the row check 8 → 9, `FIXED_NAMES` gaining the round-5 report, `N_CARRIED` 11 → 12, and "4 under" → "5 under" in one refusal string. No logic line changed.
- **Fill:** `python3 -I fill_5105.py d56d84227 DOOR-EM1-banner-r2-5122.md <S>/5132/msg-d56-em1.txt`, then `cmp` with `filled/land-msg-login1.fill-d56d84227.txt` → `cmp exit=0`.
  - With the two fills reverted, that copy and my own (`89416c7b7`, `DOOR-LOGIN-banner-5132.md`) each count (1, 1) and hash to sha16 `adb1094213538a99`, which is PIN_MSG.
- **The r5b dry run used the 9-row window:**
  - its carry list includes `M-LOGIN-LOG-1-5105-round5-report.md  acf67d49806b2eb8`;
  - its doors README hashes to `3b3ac14aaec9d280`, which I reproduce from the pinned template with the name `DOOR-EM1-banner-r2-5122.md` and that report's sha16 `138f69d05c87bbf9`.

## (2) The texts against the bytes
**Counts**
- **Numstat** (`git diff --numstat --no-renames e397136c5 3fe1f0ee3`): 12 files (name-status: 1 A, 11 M), +377 −21. Every per-file figure in message `:5` matches.
- **Commits:** `git log e397136c5..3fe1f0ee3` shows 8 commits, each with one parent. The eight shas and the roles `:5` gives them match the subjects. The round-1 report names the first four (2, 4, 4 and 6 mentions); the round-2 report names the last four.
- **R-2:** `e397136c5` is R-2 (#326): its subject ends "(#326)", and STATE `:642` reads "R-2's gate GREEN … pull request #326". It is an ancestor of `89416c7b7` (exit 0), and `merge-base 89416c7b7 3fe1f0ee3` = `e397136c5`.
- **The reflog line** quoted in `:5` matches `git reflog show --date=iso refs/remotes/origin/claude/login1-5105` byte for byte.
- **Carry 12 = 9 + 1 + 2, split 7/5** (window `:71-73`, `:297`). The r5b dry run lists 7 carried files under doors and 5 under makers.
- **Staged 24 = 12 + 12:** `dry-s6-full.r5b.txt` reads "staged: 24 paths = 12 branch-side + 12 carried records".
  - The texts quote round 5's "23 paths = 12 branch-side + 11 carried records" (`dry-s6-full.final.txt`) and say why at `:67`.
- **The banner's 36 lines:** the dry run says "Would insert 36 banner lines + 1 blank". My own wrap with my basename gives 36 lines, longest 78, rule violations `[]`.
- **Register and map:** the register adds 29 lines (numstat; the dry run's "29 lines, 12816 bytes"). The map removes 1 line and adds 2 (the dry run's "the tests' count, 169 files, 160 test*.py").
- **Account name,** counted and never printed: door 5109 round 1 has 2, door 5110 round 1 has 1, maker round 1 has 2, maker round 2 has 1, the other five have 0. That is 4 files and 6 occurrences, matching message `:44` and both READMEs.
  - On main: `git grep -l -F <account> 89416c7b7 -- evidence/ …` piped to `wc -l` gives 287 files. The texts no longer state a figure.
- **Run figures:** every figure in `:64-66` equals its capture (`runs/m5/*`, `check-landing-tw4.txt`, `dry-s6-full.final.txt`). Each also appears in the carried round-5 report (counts 2/3/2/2/2/2/2/2/2/3/2/2/2).
  - In that report's table, the 1-minute load before each quoted run is 7.42 at most.
  - "maker 5103's 025aa6b5c": the stand-in log reads `025aa6b5c 850569f16 | stand-in 5103 | stand-in (maker 5103, round 4): J6 landed as one commit by its pinned round-13 window …`.
  - "three lines changed": `diff 5103/land/free-tree-window-reg1.r4.sh reg1run/free-tree-window-reg1.standin-5105.sh` shows three hunks, at `:35`, `:121` and `:134`.
  - `tw4` (`f923da1b3`) and `tw5` (`834146a5b`) share tree `a4cfa81fd…`, both on parent `d56d84227`.
- **The founder batch:** H's item 51 is at `:365`. Main's copy is 200 lines; its last heading is `## Answered (14:46 IST, from \`date\`) — items 1–16 are closed by the founder's rulings 235–256`; it has 0 matches for `LOGIN-LOG-1|5093`. So main's copy predates the section.
- **The state file:** main's copy is 427 lines.
  - H `:1729` is item 9, the numbering scheme ("AC-5 39; REG-1 40; LOGIN-LOG-1 41").
  - `:1836` reads "REG-1 (39; …), LOGIN-LOG-1 (40; …), AC-5 (41; …)".
  - `:1802` is item 11.
  - No later line renumbers either unit (`awk 'NR>1836' | grep` printed nothing).

**The unit in its own words, at the tip**
- **The helper:** `session.py:491-497` opens with the quoted docstring (verbatim once the wrap is joined).
  - The `ponytail:` comment is `:498-501`, inside the function.
  - `bcrypt.checkpw(password.encode()[:72], …)` is at `:503`, with `ValueError` → False.
- **The login:** it reads `_SEAT_SELECT.replace("SELECT ", "SELECT o.password_hash, ", 1) + "o.handle = %s"` with `(tenant_id, body.handle)`, so the query carries no password parameter, and refuses 401 on `row is None or not _password_matches(…)`.
  - The docstring names the `$2b$` widening and carries `~~about 6-10ms~~ … (STRUCK 2026-10-13, door 5110's A7: it measured about 4 ms…`. The base read `~6-10ms`.
  - The IdP and required-SSO refusals come before any connection opens. No T1 code moved.
- **The witness:** one class and four tests (`grep '^class \|def test'`). Its defect statement ends with the quoted sentence. NOT WITNESSED names the five items in message `:17`. F3 reads "main: 500, measured by 5093".
- **The sealed files:**
  - `pyproject.toml` +3 (`"bcrypt==5.0.0"` with its reason);
  - the `Dockerfile` +4 −2 (FIVE PINNED DEPS);
  - the workflow's one install line;
  - `3_Engineering.md`'s §22 install line, identical to the workflow's, and its §18 block: the prior row as a blockquote under a dated header, then a new row naming `d405f18b…` that says the install "gains `bcrypt==5.0.0`";
  - `check_pins.py`: the manifest's workflow line `694d3454…` → `34c88f30…`, the SHA `ae2e290f…` → `d405f18b…`, and the rest comment lines (a history entry and its dated correction).
- **Other files:** `test_health_seam` moves 4 → 5 with its set equality unchanged; `test_session_oidc` gains +10 docstring lines and no assertion; `oidc.py` changes only its docstring.
- **The pin's facts:** the image is `FROM python:3.14-slim`. The round-1 report `:113` reads "bcrypt 5.0.0, uploaded to PyPI `2025-09-25T19:49:05Z`. Its cp39-abi3 wheels cover CI's 3.12 and the image's 3.14. No key or credential is involved."

**Quotations**
- The message holds 34 quoted spans, the banner 1, the entry 0, the READMEs 15 and 6 (column names among them).
- I checked every non-column span in its source (20 checks, all OK), including:
  - the six left headings at their cited lines (`DOOR-LOGIN-b-5110.md:161`, `DOOR-LOGIN-a-r2-5109.md:84` and `:87`, `DOOR-LOGIN-b-r2-5110.md:120`, `:123` and `:124`);
  - ruling 270's question at `RULINGS_2026-10-13.md:33`;
  - "never a delegate" at `:43` and in the base `check_pins.py`;
  - "Your rulings are your act for this pin" at `:43`;
  - door 5110's round-2 `:88`.

**Door accounts and advisories**
- **Verdicts:** each verdict line is copied from the door's own line 5 or its BLOCKING section, and each report's last line is `SAFE`.
  - `find … -iname '*LOGIN*'` lists four door reports on the unit, all carried. None ends REFUSED, so the hand's rule at `:1830` has no refusal to bind.
- **Advisories:** door 5109's round-1 A1–A8, door 5110's round-1 A1–A7, door 5109's round-2 A1–A4 and door 5110's round-2 A1–A3 are each labelled taken or left exactly once.
  - The six left ones appear by verbatim heading with nothing beside them.
  - The taken mapping holds against door 5109's round-2 `:5`, the witness header, the register's round-2 note and the docstring, apart from A3–A5 below.

**The READMEs**
- Every row holds against `CARRY_FIXED`: sha16, last line, the saving-line descriptors and the tips.
- The push statements hold: the round-1 report `:5`/`:140` and the round-2 report `:5`/`:93` read "not pushed", and the round-5 report reads "Nothing pushed". The round-2 report cites ruling 274 six times.
- The account-name counts, the guard sentence and "No report here ends REFUSED" hold. The one exception is B1.

**The not-carried sentence**
- Every quoted figure or phrase in the texts has a carried source, a ruling line on main, git, or a capture whose figure the carried round-5 report holds.
- The rounds 3/3b/4/5b reports and INV-L ("# INV-L — the beat and the living loop on a non-owner `spine_app` login (worker 4887, …)") are named as not carried. Among the carried rows, only the round-1 maker report cites INV-L, once.

## (3) The window as code
**The refusals, in order**
1. `:37` H_DRY outside a dry run; `:38` usage; `:71` CARRY_FIXED ≠ 9 rows.
2. `:75-78` EXPECT_BASE and LANDMSG; `:79-82` BANNER_DOOR required, its path pattern, present, last line `SAFE`.
3. `:84` basename longer than 38 (c14); `:85` basename collides with a carried name.
4. `:86-95` each fixed row present, at its pinned bytes (c4), with its pinned last line (c5).
5. `:97-102` the texts and the resolver present and pinned; `:103` a placeholder left; `:104-113` the message's two fills once each, and the message pinned beyond them (c9).
6. `:116-117` on main, HEAD = EXPECT_BASE (c1); `:119-120` the basis read by main's `check_landing.py --message` must open with BASIS_HEAD (c12).
7. `:124-136` one origin URL, GitHub, not rewritten, push URLs GitHub (c8, c6, c7); `:137` the remote's main; `:138-140` clean tree, no merge in progress, no open PR.
8. `:144-149` bcrypt 5.0.0 importable (c13).
9. `:151-157` the tip present, its refs, the base an ancestor of main, the tip not on main, the merge base.
10. `:166-169` SEALED has 12 paths, main moved none of them (c11), the tip moves exactly the five.
11. `:175` last migration 0133 (c2a); `:186-194` REG-1's heading once (c2b), none of LOGIN-LOG-1's two lines (c3), no `## 40`; `:197` no evidence directory for LOGIN-LOG-1; `:199` the stranger contract and ledger unchanged.
12. `:201` the rulings file pinned; `:219-221` the 13 cites; `:224` fix_plan and the log untouched.
13. `:235` the merge exits 1; `:237-240` the conflicted set within the map and the register; then the resolver; `:244` archmap `--check`; `:246` no merge state; `:248-251` the seal.
14. `:264-266` the README fills; `:269-270` `cmp`; `:284-332` the staged-tree checks; `:342-361` the banner and entry asserts; `:373-375` the read-back.

**The sealed-path admission and its controls**
- Main moved no sealed path (`:167-168`). c11: `REFUSE: main moved a sealed path since e397136c595aa51ca14dbf7da33827b55ab3850f, so the unit's seal must be re-derived first: .gitignore`.
- The founder's dated basis (`:119-120`). c12: `REFUSE: the message's basis does not open with the founder's dated word of ruling 274: unattended · …`.
- bcrypt (`:144-149`). c13: `REFUSE: this python3 does not import bcrypt 5.0.0, so the gate's oracle would fail on import; install bcrypt==5.0.0 in it (ruling 270's pin) and record that before the gate`.
- Plus `:169` (the tip's sealed paths are the five), `:248-251` (`grep -qx '• §22 seal: ✓ intact (5 blocks)'`, and the derived manifest and the constant both equal the pin), and `:306` (the staged sealed paths are the five).

**The turn guards**
- `:173-175` 0133.
- REG-1's heading at `:185`: compared with `git show 74ecb4351:exchange/CHECKER_CHANGES.md` line 727 → True.
- `:188-192` LOGIN-LOG-1's two lines; `:193-194` `## 40`; `:197` the evidence directory.

**The carry**
- Each fixed row is checked by sha256 and last non-empty line (`:86-95`), copied (`:255-256`) and compared with `cmp` (`:269-270`).
- The README fill (`:257-268`) requires each placeholder exactly once and leaves no `__`. Its output maps back to its pin: `3b3ac14aaec9d280`, as reproduced above.

**The count checks**
- `:71` (9 rows), `:166` (12 sealed paths), `:285` (12 files), `:297` (12 records, 7 under doors; c15: `REFUSE: the carried records are 12 files, not 13 (7 under …, 5 under …)`), `:300` (the staged set), `:301` (working tree = index), `:314` (migrations contiguous).

**The basename cap**
- c14: `REFUSE: the banner door's basename is 43 characters; the banner's wrap admits at most 38`. My wrap check: 38 characters wrap clean; 39 gives an 80-column line.

**The resolver's bite controls**
- `res-r1`: `REFUSE: exchange/CHECKER_CHANGES.md's hunk is not a faithful two-sided conflict of main's file and the tip's` (resolver `:52`).
- `res-r2`: `REFUSE: the regenerated map moves more than the tests' count line and the unit's row: …` (resolver `:87`).

**Controls c1–c15**
- Each refusal string is the window's own: c1 `:117`, c2a `:175`, c2b `:187`, c3 `:192`, c4 `:93`, c5 `:94`, c6 and c7 `:134`, c8 `:129`, c9 `:112`, c10 `:303`, c11 `:168`, c12 `:120`, c13 `:147`, c14 `:84`, c15 `:297`.
- Each control copy differs from the window in one line: c15 `:73`, c12 `:47` (PIN_MSG for its unattended message), c5 `:66`, c10 adds `:243`, the realrun harness `:129`, the stand-in-1 harness `:173`.

**The runs, read back**
- The r5b dry run on `s6` exits 0 (lines above). The r5b dry run on `s5` refuses with `REFUSE: main's last migration is 0132, not REG-1's 0133, so this is not LOGIN-LOG-1's turn`.
- `realrun-tw5.final.txt` reaches READY with `fix_plan: +37 -0   log: +6 -0`, `residue: 25 lines`.
- `check_landing --base d56d84227 --head f923da1b3` (and the same over `834146a5b`): 25 paths, all five checks ✓, `check_landing: ✓ all five checks clean`.
- archmap finds its root as `Path(__file__).resolve().parents[1]` (`archmap.py:43`), so the window's `--check` (`:244`) reads WORK's tree even from cwd `$D`.

## (4) The seal
- `runs/m5/seal-derived.txt`: five manifest lines (`34c88f3081f4b41d…  .github/workflows/ai-code-gates.yml` first), `derived d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e`, `CANON_SECTION22_SHA256 d405f18b12f75b8d9e60070fca3af6af184cee098e06257c92e5b6301a73208e`. All three equal PIN_SEAL.
- The dry run's line: "§22: check_pins.py prints the seal intact (5 blocks); the derived manifest and CANON_SECTION22_SHA256 are both d405f18b12f75b8d". `check_pins.rerun.txt`: `• §22 seal: ✓ intact (5 blocks)`.
- The twelve sealed paths in `tw5` (`834146a5b`) against the tip and against the stand-in base `d56d84227`:
  - workflow, `check_pins.py`, `Dockerfile`, `pyproject.toml` and `3_Engineering.md` equal the tip and moved;
  - `.gitignore`, `run_evals.py`, `statespec_shards.py`, `loop.sh`, `prompts.py`, `PROMPTS_RATIFICATION.md` and `AGENTS.md` equal both the tip and the base.
- `git diff --name-only e397136c5 89416c7b7 -- <the twelve>` prints nothing. `e397136c5 3fe1f0ee3` prints exactly the five.

## (5) Rule 36, rule 38, ruling 241
- **Rule 36:** on `89416c7b7`, each of the 13 cited lines opens as cited:
  - `RULINGS_2026-10-13.md` `:7` (259), `:33` (270), `:43` (274), `:21` (265), `:51` (276);
  - `RULINGS_2026-09-12.md:262` (`## 13. THE AUTHORITY THAT REPLACES IT …`);
  - `RULINGS_2026-09-24.md` `:78` (64) and `:989` (89);
  - `RULINGS_2026-09-30.md:15` (123);
  - `RULINGS_2026-10-11.md` `:5` (235) and `:29` (241);
  - `STANDING_AUTHORITY.md` `:143` (36) and `:158` (38).
  - The 10-13 file's sha256 is `475970897b525c61…`.
  - The message cites rulings 13, 64, 89, 123, 235, 241, 259, 265, 270, 274 and 276, each with its line at `:28-33`. So the entry's "carries every ruling it cites with its line" holds.
- **Rule 38:** every report the texts rest on is carried.
  - Cited records that are neither carried nor on main:
    - founder-batch item 51's section: the message says main's copy predates it (`:19`);
    - STATE `:1729` and `:1836`: the message, the banner and the entry say main's copy predates them;
    - STATE `:1802`: the READMEs say so, the message does not (A2);
    - the rounds 3/3b/4/5b reports and INV-L: named as not carried.
  - The rulings files and `STANDING_AUTHORITY.md` are on main.
- **Ruling 241:** in the three texts, the only quoted span of his words is "Your rulings are your act for this pin", the option he selected under ruling 274 and the basis's operative clause.
  - Ruling 270's question is quoted and labelled the hand's words.
  - "never a delegate" comes from the hand's question at `:43` and from `check_pins.py`.
  - The trailer paraphrases the rest of option 274 without quotation marks.

## (6) The person-data guard
- Main's `pii.py` (`89416c7b7`), exported to my scratch, run over 14 files:
  - message: raw `['email']`, net `[]`; the trailer address appears once, the one exemption;
  - banner, entry and both READMEs: `[]` / `[]`;
  - each of the nine rows: `[]` / `[]`.
- SSH-remote spellings (`user@host:path`): 0 in all 14.
- The message's two "@" are the trailer and the reflog quote's `@{…}`.

## (7) The trailers and `check_landing`
- `git interpret-trailers --parse` on my filled copy gives the keys `Landing-Basis`, `Claude-Session`, `Co-Authored-By`. Line 71 is blank; lines 72-74 are contiguous.
- `PYTHONDONTWRITEBYTECODE=1 python3 -P H/evals/check_landing.py --message <S>/5132/msg-5132.txt` → `check_landing --message exit=0`. It printed `founder 2026-10-13 · rulings 259 (class 6) and 270 (exchange/RULINGS_2026-10-13.md:7 and :33), …`, which opens with BASIS_HEAD.
  - H's `check_landing.py` blob is `4f6e7c30…`, identical to `89416c7b7`'s.
- **Wrap** with `evidence/doors/login-log-1-2026-10-14/DOOR-LOGIN-banner-5132.md`: 36 lines, longest 78, rule violations `[]`.
  - `grep -c 'DOOR-LOGIN-banner-5132' banner-login1.txt` → 0, so the banner does not name this report.

## BLOCKING

**B1. The doors README's banner-door row says the banner door read "the landing package, as maker 5105's round 3 left it"; the package it reads is round 5b's.** The cell is `README-doors-login1.md:23`, in the column "the unit's round". `:14` defines that column as "the maker's round whose tip or delta the door read". The package this door reads is the one round 5b left:
- the window is `7464ebd98978ae16`, re-pinned in round 5b;
- the carried round-5 report's own pins (window `a31e5a2399adcff2`, message `11bcdedd0ba3ef55`) differ from both round 3's and this cut's;
- `diff README-doors-login1.r5.md README-doors-login1.md` changes only `:36`, so the cell has stood unchanged through the re-cuts.

The window carries this README as `evidence/doors/login-log-1-2026-10-14/README.md`. The stale cut would therefore become a permanent provenance claim about this door's own read. This is the class of door 5129's B3 on J6 (a stale cut descriptor). Cure: name the cut actually read (round 5b, or the window's sha16), then re-pin.

**B2. The message says "Every report named here is carried under evidence/doors/login-log-1-2026-10-14/ by its own name", but the same paragraph names reports the commit carries under evidence/makers/.** The sentence opens the paragraph at `land-msg-login1.txt:35`, which runs to `:39`. `:38` names `INV-LOGIN-LOG-1-5093.md` by file name, and maker 5105's reports of rounds 1, 2 and 5 by description, and says they are "carried under evidence/makers/login-log-1-2026-10-14/". The window's `CARRY_FIXED` rows (`:66-69`) send all four to `evidence/makers/login-log-1-2026-10-14`, and the r5b dry run lists them there. Nothing is missing from the carry. But the landing message states a carry location that the commit's own layout, and the next sentence but one, contradict for four of the reports it names. Cure: scope the sentence (for example "Every door report named here …"), then re-pin.

## Advisory
- **A1. The banner and the entry cite `STATE-2026-10-11.md:1729` alone for the entry's number, and that line numbers LOGIN-LOG-1 41.**
  - `:1729` (item 9) reads "AC-5 39; REG-1 40; LOGIN-LOG-1 41". The order that gives REG-1 39 and LOGIN-LOG-1 40 is `:1836`.
  - The message names both lines (`:21`). The banner and the entry name only `:1729`, as the item-9 cite for "the hand's numbering in landing order", which is true of the scheme.
  - In `:21`, "the register's entry 32 …, read as entry 40" is the subject of "was added to his next batch as item 9". Item 9 is the numbering scheme for every entry, not this entry.
- **A2. Message `:44` cites `STATE-2026-10-11.md:1802` (item 11) without saying that main's copy predates it.**
  - Both READMEs carry that clause. The message's `:21` says it only of `:1729` and `:1836`. Main's copy is 427 lines.
- **A3. Door 5109's round-1 A4 is listed as taken, but its third bullet stays open.**
  - That bullet reads "Item 51 is not in the tip's `FOUNDER-BATCH-2026-10-11.md`". The taken line (`:51`) names only the carried reports and the rulings file.
  - Item 51's section is still neither on main nor carried. The message discloses that at `:19`.
- **A4. "the revert note door 5110's A5 asks for" (`:50`) glosses the door's words.**
  - Door 5110's round-1 A5 states a revert note ("Revert note: `pgcrypto verifies a bcrypt-minted $2b$ hash: False`. …"); it does not ask for one. The register's round-2 note does carry it, attributed.
- **A5. "(the ponytail: comment above _password_matches)" (`:16`) misplaces the comment.**
  - The comment is `session.py:498-501`, inside `_password_matches`, below its `def` and docstring. "in" would be exact. The paraphrase of what the comment says is accurate.
- **A6. Taken advisories carry cure clauses; left ones carry no "why".**
  - The texts name each taken advisory by number with a cure clause. I checked each clause, apart from A3–A5.
  - They name each left advisory by verbatim heading only, so §4.8b's "and why" is absent, by the brief's design (door 5128's A2 on AC-10).
- **A7. A carried door report holds a line labelled as the hand's, under a save line that says nothing was added.**
  - `DOOR-LOGIN-b-5110.md:156` reads "**Recount (hand, 08:34 IST):** my sentence above was wrong. …". Its first line says "the text below is the agent's own; nothing added or removed."
  - The door's own clock reads 07:39:17–08:12:04. The file has one commit, `36d6b11c8` (2026-10-13 12:28:45).
  - No text rests on the line, and the README's "Nothing in them is changed" is about the carry and holds.
- **A8. `BANNER_DOOR` accepts any SAFE door report under the session directory.**
  - `:80-82`; the dry runs used `journeys/DOOR-EM1-banner-r2-5122.md`.
  - A by-name guard (`DOOR-LOGIN-banner-*`) would close a wrong-input slip (door 5131's A5 on REG-1).
- **A9. Some refusals have no control, and most controls ran on round 5's window.**
  - No control drives `:169` (the tip's five), `:193` (`## 40`), `:197` (the evidence directory), `:199` (stranger contract and ledger), `:201-223` (rule 36), `:248-251` (the seal) or `:264-266` (the README placeholders).
  - c1–c3 and c5–c14 last ran on round 5's window. This window differs from it only in pins, counts and comments (my `diff`, above), so their triggers stand, but they were not re-run on these pins.
- **A10. Two stale descriptors sit outside the carried texts.**
  - The window header (`:16`) reads "Made by maker 5105 (round 3)". The window was re-pinned in rounds 4, 5 and 5b. The header is not carried.
  - The brief and the round-5b report give `DOOR-LOGIN-banner-5132.md` as 28 characters; `len` gives 25. The 38-character cap holds either way.

## Could not verify
- **The real main of LOGIN-LOG-1's turn.**
  - AC-10 (its gate running at 09:22 per STATE), STAGING-1, MB-1, the appeals, EM-1, J6 and REG-1 have not landed.
  - The stand-in `s6` carries REG-1's round-4 window run, made before door 5131 refused REG-1 and REG-1 was cured in round 5. The round-5 report gives the tip as still `74ecb4351`.
  - The window re-checks the base, 0133, REG-1's heading, the sealed set and the seal at run time.
- **The module runs and the real runs.** I read the captures and re-ran nothing. I cannot see the load readings or the containers.
- **bcrypt 5.0.0 in the gate's python3 at the real run.** c13 shows the window refuses without it; the gate's environment is the hand's.
- **CI, Python 3.12, and a Docker build of the image with bcrypt.**
- **Who wrote the recount at `DOOR-LOGIN-b-5110.md:156`** (A7).
- **Whether ruling 274's declaration satisfies the founder's own reading** beyond its recorded words.

REFUSED
