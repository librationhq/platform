*Saved verbatim by the orchestrating hand from maker 5092's round-13 phase-2 SubagentHandback message (RULINGS-1: the rule-38 carry of door 5115's reports under `evidence/doors/rulings-1-2026-10-13/`, door 5115's round-4 A2/A4, the origin refusal; cut by the usage limit at 19:44 and resumed 20:57; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 21:13 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed. The hand's message of 19:43 never reached this agent (lost in the cut); it reconstructed its content from the state note, correctly.*

# Round 13, phase 2: prepared, awaiting door 5115's round-5 fold

**Maker 5092. Read from `date` (IST): resumed 20:57:01, last read 21:10:58.**

Phase 2 is ready for door 5115's round-5 fold:
- the rule-38 carry is in the texts and the window;
- door 5115's round-4 A2 (door 5119's heading quoted whole) and A4 (a new name for the gate's capture file) are applied;
- the window now refuses an `origin` that is not GitHub;
- A3 is left as it stands.

The dry run on clone2 passed and wrote nothing. A rehearsal of the window's real path on a throwaway copy passed and was discarded. All eight controls refused. Nothing is pushed, nothing was fetched, there were no `gh` writes, and nothing was written in H. clone2 is unchanged: HEAD `659efeedd75dd62cc3b7788e26a494ca2550ed14`, porcelain exactly `A  exchange/RULINGS_2026-10-13.md`, staged blob `475970897b525c61`, origin GitHub.

## What I measured first, and one gap
- **My scratch.** Nothing was written after 19:33. The newest files were the round-12 copies; there was no README draft and no window copy. All of round 13 was built fresh from the round-12 copies.
- **Your 19:43 message never reached me.** The transcript holds the 19:42 round-13 brief and the 20:55 resume, nothing between them. I took its content from your STATE entry of 19:43 (commit `f648babf0`, `STATE-2026-10-11.md`) and from door 5115's round-4 report, both read in H:
  - A2: door 5119's heading was quoted as a cut prefix;
  - A4: the capture is renamed `land-capture-rulings1-r2.txt`;
  - the origin refusal;
  - A3 stands.

  If that message asked for anything else, it is not done.

## Decisions you should check (each is reversible in one line)
1. **The banner names the carried path.** The placeholder is filled with `evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r5-5115.md`, which is `FILL_DECLARED`. The hand's input is still the source path in H. The run command is:
   `BANNER_DOOR=exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r5-5115.md bash free-tree-window-rulings1.sh`
   A real run refuses any other input.
2. **`Claude-Session` changed to `session_01YU286HZGotaSPXtW4kmAR3`.** The brief did not ask for this. I took it from your 20:56 STATE note: "commit trailers from here carry session_01YU286HZGotaSPXtW4kmAR3". To undo it, put line 18 back to `session_01Chhd87BjKWtsAk8BrQpneN`.
3. **`Landing-Basis` is unchanged, byte for byte.** One option I did not take: add "its reports carried under evidence/doors/rulings-1-2026-10-13/" to its parenthesis, in HARDENER-1's shape.
4. **Stand-ins.** The round-4 report now exists in H, so the dry run and rehearsal used the real round-4 bytes. The r3b report stood in only for the round-5 fold, not for both files as the brief had it.
5. **Additions beyond the brief, all refusals:**
   - the window requires the round-4 report to end `SAFE` as well as the named report;
   - it runs the person-data rule over the three carried files before any write. The scanner is `hardener1-land/pii_scan.py`, pinned by sha `9fc1c647cd080fcf…`;
   - it refuses if `evidence/doors/rulings-1-2026-10-13` already exists.
6. **One known ceiling, marked with a `ponytail:` comment.** The copies run after the two writes. If a `cp` or `cmp` fails, `fix_plan.md` and the log are already edited; the refusal message says to discard them. The fix, if it is ever needed, is to copy to a scratch directory before the writes.

## Every changed sentence since round 12, before → after
**Door 5119's heading (A2), in the banner, message line 9 and log line 4, once each:**
- Before: `under the heading "The banner and the log entry relay door 5115's non-blocking judgments and advisories but drop both of its refusals of these texts, including the one that caused the 18:22 HOLD" (`
- After: `under the heading “The banner and the log entry relay door 5115's non-blocking judgments and advisories but drop both of its refusals of these texts, including the one that caused the 18:22 HOLD; a door's refusal is not copied from its own text (§4.7(3), §3.5, §8 "a ground dropped from another door's list").” (`
- Check: the quoted text equals line 196 between the bold marks, after "B1. ", in all three texts.

**Banner, WHAT IT CARRIES:**
- Before: `WHAT IT CARRIES. One file, `exchange/RULINGS_2026-10-13.md` (61 lines, sha256 `475970897b525c61…`): the hand's record of`
- After: `WHAT IT CARRIES. One rulings file, `exchange/RULINGS_2026-10-13.md` (61 lines, sha256 `475970897b525c61…`), and, under rule 38, the banner door's two reports with a README (THE DOORS, below). The rulings file is the hand's record of`

**Banner, WHAT DOES NOT CHANGE (still true):**
- Before: `the payload is one file under `exchange/`, and the window adds this banner and one entry to `session/HANDOFF_LOG.md`.`
- After: `the payload is one file under `exchange/`; the window copies the banner door's two reports and a README under `evidence/doors/rulings-1-2026-10-13/` and adds this banner and one entry to `session/HANDOFF_LOG.md`.`

**Banner, THE DOORS:**
- Before: `THE DOORS. A fresh banner door that built none of this landing read its texts before the window; its report is `__BANNER_DOOR__`, a file not on main.`
- After: `THE DOORS. Door 5115, a banner door that built none of this landing, read its texts before the window, and this landing carries its reports under rule 38 (`exchange/STANDING_AUTHORITY.md:158`): its round-4 report, `evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r4-5115.md`, is a full read of the texts re-cut after the first pull request, and its round-5 fold, `__BANNER_DOOR__`, extends that signature to these bytes and is the report that signs them. Both are byte-equal to the hand's saves of the same name under `exchange/session-2026-10-11-claude/`, and a README beside them says what each is; the records door's report and the CI door's review are written after this commit and are not carried.`

**Message line 3:**
- Before: `RULINGS-1 lands one file: exchange/RULINGS_2026-10-13.md (added,`
- After: `RULINGS-1 lands one rulings file: exchange/RULINGS_2026-10-13.md (added,`

**Message line 7, rewritten whole:**
- Before:
  - the banner's figures were "6,739 bytes", sha `7fe2c0d0…`;
  - the fill was `exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r4-5115.md`;
  - the wrap was "95 lines", "6,981 bytes", sha `36f2a9f7…`;
  - the log sha was `70907ee7…`;
  - it ended `The commit carries three paths: the file, fix_plan.md and session/HANDOFF_LOG.md.`
- After: `The texts: the banner, banner-rulings1.txt, is one line of 7,630 bytes (sha256 09d696b90bf3c2bf386136fda5a8f12791e0039edf922f0e03424843877e8c6b, with its one placeholder for the banner door's report path unfilled); the window fills that placeholder with evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r5-5115.md and wraps the banner at 78 columns as a blockquote, 107 lines, inserting 7,897 bytes (the 107 lines and one blank line; sha256 e59ed16750b15cadcae9340deaadfaadb8b4d6ad84384b61490c0763d6875360) directly under the Now anchor in fix_plan.md, above HARDENER-1's banner; and the landing entry, log-entry-landing-rulings1.txt (six lines, sha256 5d13f5d222269c133b466c8a34730f033a87fc06b2ba3d9ec6488cea5af742e8), appended to session/HANDOFF_LOG.md. The commit carries six paths. Four are staged: the file; evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r4-5115.md and evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r5-5115.md, which the window copies byte for byte from the hand's session checkout; and evidence/doors/rulings-1-2026-10-13/README.md, which the window copies from this package at its pinned bytes (sha256 ce82fa3ac98510079eded1afa28e92cdc9c8d53973b5880f3f8cd33f2ae2dc07). The window writes the other two: fix_plan.md (the banner) and session/HANDOFF_LOG.md (the entry).`

**Message line 9, the doors:**
- Before: `The doors: a fresh banner door that built none of this landing read these texts before the window, and the banner names its report.`
- After: `The doors: door 5115, a banner door that built none of this landing, read these texts before the window, and this landing carries its reports under rule 38 (`exchange/STANDING_AUTHORITY.md:158`): its round-4 report, `evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r4-5115.md`, is a full read of the texts re-cut after the first pull request, and its round-5 fold, `evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r5-5115.md`, extends that signature to these bytes and is the report the banner names. Both are byte-equal to the hand's saves of the same name under `exchange/session-2026-10-11-claude/`, and a README beside them says what each is. The records door's report and the CI door's review are written after this commit and are not carried; the CI door's review is retrievable at the pull request through GitHub's API path for its reviews (repos/librationhq/platform/pulls/N/reviews, N being the pull request's number), a named API path, which rule 38 admits.`

**Message line 13:**
- Before: `no "@" in it; evals/check_landing.py --message on this message, exit 0; the window's dry run.`
- After: `no "@" in it; the same rule over the README, kinds [] with and without the exemption, and no "@" in it; evals/check_landing.py --message on this message, exit 0; the window's dry run, and its rehearsal on throwaway copies with stand-in reports. At its run, before it writes, the window refuses unless both reports exist in the hand's checkout and end SAFE and the person-data rule finds no kind in either report or the README under the commit-trailer exemption; after it copies, it refuses unless each copy is byte-equal (cmp) to its source and the staged set is exactly the four paths.`

**Message line 15:**
- Before: `removes the file, the banner and the entry together.`
- After: `removes the file, the two carried reports and their README, the banner and the entry together.`

**Message line 18 (decision 2 above):**
- Before: `Claude-Session: https://claude.ai/code/session_01Chhd87BjKWtsAk8BrQpneN`
- After: `Claude-Session: https://claude.ai/code/session_01YU286HZGotaSPXtW4kmAR3`

**Log line 4:**
- Before: `One file, `exchange/RULINGS_2026-10-13.md` (61 lines,`
- After: `One rulings file, `exchange/RULINGS_2026-10-13.md` (61 lines,`

**Log line 6:**
- Before: `The banner door's report is named in this landing's banner.`
- After: `Door 5115's round-4 report (a full read of the texts re-cut after the first pull request) and its round-5 fold (the signature on these bytes, which the banner names) are carried under `evidence/doors/rulings-1-2026-10-13/`, beside a README, under rule 38 (`exchange/STANDING_AUTHORITY.md:158`); the records door's report and the CI door's review are written after this commit and are not carried.`

**Unchanged:** every other byte, including the A3 sentence ("for this landing the two are door 5115 and door 5119"), F_DOORS, the history of the earlier rounds, and `Landing-Basis`. Each replacement asserted its count in `r13/build.py`.

## The README
The source is `<S>/rulings1-land/README-evidence-rulings1.md`: 36 lines, 4,187 bytes, sha256 `ce82fa3ac98510079eded1afa28e92cdc9c8d53973b5880f3f8cd33f2ae2dc07`. It contains no "@". The person-data rule gives `[]` with and without the exemption. Full text:

````
# `evidence/doors/rulings-1-2026-10-13/`: the banner door on RULINGS-1, carried under rule 38

*Written by maker 5092 on 2026-10-13, in a scratch directory beside a fresh clone of `main` at `659efeedd`, as part of RULINGS-1's landing package. The window copies it here with the two reports. The landing carries the reports its banner names, because a landing may not rest on a report that is not retrievable at its commit (rule 38, `exchange/STANDING_AUTHORITY.md:158`).*

**What these files are.** Two reports by door 5115, the banner door on RULINGS-1. RULINGS-1 is the records landing that puts `exchange/RULINGS_2026-10-13.md`, the hand's record of the founder's rulings 259–277, on `main` first and alone, under rule 36. Each report is a **check**, made by an agent that built none of what it judged.
- Each file is byte-equal to the file of the same name that the orchestrating hand saved at `exchange/session-2026-10-11-claude/` in its session checkout (branch `claude/libration-phase-1-784211`). The window checks this with `cmp` as it copies, and refuses otherwise.
- The hand saves each door's report from the door's hand-back message. The round-4 file's first line records how it was saved.
- Nothing in them is changed.

| file here | door | what it read | last line |
|---|---|---|---|
| `DOOR-RULINGS1-banner-r4-5115.md` | door 5115, round 4: a full read | the texts re-cut after the first pull request, #328, which was closed unmerged: banner `7fe2c0d0…`, message `2f5a1e25…`, log entry `70907ee7…`, window `ae052c40…`, and the payload `47597089…` | SAFE |
| `DOOR-RULINGS1-banner-r5-5115.md` | door 5115, round 5: a fold, dispatched on the bytes that land | the round-13 banner, message, log entry and window, and this README; its own table names the bytes it signs | SAFE |

The window refuses unless both files end `SAFE`.

**What a reader may conclude, and what not.**
- **The round-5 fold is the report that signs this landing's texts, and the banner names it.** Its own table names the bytes it signs; compare them with the landing commit.
- **The round-4 report is the full read those bytes were folded from.** The round-13 texts add three things to what it read:
  - this carry;
  - door 5115's round-4 A2 (door 5119's heading, now quoted whole) and its A4 (a new name for the gate's capture);
  - a refusal in the window when the clone's `origin` is not GitHub.
- **These are checks on the texts, the window and the payload, not on the landing commit.** The gate and CI judge that.
- **Door 5115's round-4 advisories, none blocking:**
  - A1 (the clone's `origin`) was cured by the hand before the gate.
  - A2 and A4 are taken in the round-13 texts and window.
  - A3 stands as a condition. The texts name door 5115 and door 5119 as the two checkers ruling 27 needs, which holds only once door 5119 signs.
- **Each report lists what it could not verify, and that stands as written.**
- **Not carried here: the records door's report (door 5119, round 2) and the CI door's review (`libration-door`).** Both are written after the commit, so neither can be in it.
  - The records door's report is filed in the hand's records by its worker number.
  - The CI door's review is retrievable at the pull request through GitHub's API path for its reviews (`repos/librationhq/platform/pulls/N/reviews`, N being the pull request's number). Rule 38 admits a named API path.
- **No makers directory.** This landing's maker reports are the hand's records and land with the session's records.
- **The earlier reports the texts cite are history, not the landing's basis.** They are door 5113's report, door 5115's rounds 1 to 3 and its round-3 fold, the CI door's review of #328, and door 5119's round 1. The texts cite them at their paths in the hand's session checkout.
- **A door's verdict covers what it read.** It is never a verdict on the landing commit.

**The person-data guard** (`packages.spine.pii.non_fictional_pii`, `main`'s `pii.py`) returned `[]` for this README, with or without the `_COMMIT_TRAILER` exemption. Before it copies anything, the window runs the same guard over both reports and this README under that exemption, and refuses on any kind.
````

The README says nothing about the round-5 fold's content beyond what the window enforces: the file exists, ends `SAFE`, is copied byte-equal, and passes the person-data rule.

## The window diff (round 12 `ae052c40…` → round 13 `e11d47b6…`; 22 lines removed, 51 added; saved at `<S>/rulings1-land/r13/window-r12-to-r13.diff`)
- **Header:** rewritten to describe the carry. The usage line now names the r5 source path. Dry-run output now includes "and copy".
- **New variables:** `README="$S/README-evidence-rulings1.md"`, `PII="${S%/*}/hardener1-land/pii_scan.py"`, `EV=evidence/doors/rulings-1-2026-10-13`, `R4=…/DOOR-RULINGS1-banner-r4-5115.md`, `R5=…/DOOR-RULINGS1-banner-r5-5115.md`.
- **Report checks:**
  - new: `[ -n "$DRY_RUN" ] || [ "$BANNER_DOOR" = "$R5" ] || REFUSE "the named report is not the one the texts declare"`;
  - the single exists/`SAFE` check becomes a loop over `"$R4" "$BANNER_DOOR"`;
  - `FILL="$EV/${BANNER_DOOR##*/}"`.
- **New pre-write refusals:** `[ ! -e "$EV" ]`, and `git remote get-url origin` must equal `https://github.com/librationhq/platform.git`.
- **Pins:**
  - banner → `09d696b9…`, log entry → `5d13f5d2…`, message → `b17412d7…`;
  - new: README `ce82fa3a…` and scanner `9fc1c647…`;
  - the `test -f` loop now includes the README and the scanner.
- **New person-data step:** `python3 -I "$PII" files "$D" "$EV/<r4>=$H/$R4" "$FILL=$H/$BANNER_DOOR" "$EV/README.md=$README"`, refusing on non-zero.
- **Python block:**
  - it receives `$FILL`, not `$BANNER_DOOR`;
  - `FILL_DECLARED = "evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r5-5115.md"`;
  - `WRAP_DECLARED = "e59ed16750b15cadcae9340deaadfaadb8b4d6ad84384b61490c0763d6875360"`;
  - one comment shortened.
- **Dry run:** prints "Would copy, byte for byte, and stage: …".
- **Real run, after the two writes:**
  - the `ponytail:` comment;
  - `mkdir "$EV"`; `cp` of r4, the named report and the README;
  - `cmp` of all three against their sources, refusing otherwise;
  - `git add -- <the three>`.
- **Read-back:**
  - the staged set (`git diff --cached --name-only`) must be exactly the four paths;
  - the residue must be those four as `A ` plus ` M fix_plan.md` and ` M session/HANDOFF_LOG.md` (6 lines);
  - READY's capture is `land-capture-rulings1-r2.txt` (A4).
- **Unchanged:** every refusal from round 12.
- **`bash -n`:** exit 0.

## Dry run on clone2 (21:09:12; real window; real round-4 report; r3b standing in for the named report)
```
evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r4-5115.md: lines=143 check5=[] no-exemption=[]
evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r3b-5115.md: lines=85 check5=[] no-exemption=[]
evidence/doors/rulings-1-2026-10-13/README.md: lines=36 check5=[] no-exemption=[]
TOTAL files=3 lines=264 refused-under-check5=0
DRY RUN — nothing written. Would insert 108 banner lines + 1 blank (+109 -0) at fix_plan.md line 19, directly under the Now anchor, above HARDENER-1's banner; longest line 78 chars; the fill evidence/doors/rulings-1-2026-10-13/DOOR-RULINGS1-banner-r3b-5115.md
  wrapped bytes inserted: 7900, sha256 e3b1431742a3380e… (the message declares e59ed16750b15cad… for DOOR-RULINGS1-banner-r5-5115.md; a real run refuses any other fill)
Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1621: ## 2026-10-13 — records landing: …
Would copy, byte for byte, and stage: …r4-5115.md -> evidence/…/DOOR-RULINGS1-banner-r4-5115.md; …r3b-5115.md -> evidence/…/DOOR-RULINGS1-banner-r3b-5115.md; the README -> evidence/…/README.md
DRY RUN — every refusal passed; the window was not opened
window exit 0
```
clone2's porcelain and `diff --stat` were identical before and after.

## Rehearsal: the window's real path on a throwaway (21:09:27)
**Setup:**
- a `git clone --shared --no-checkout` of clone2, checked out at `659efeedd` with `core.abbrev 9`, origin set to GitHub (no fetch), and the payload copied and staged;
- a stand-in H holding H's rulings file, the real round-4 report, and r3b's bytes saved under the name `DOOR-RULINGS1-banner-r5-5115.md`;
- the window stream-edited on its `H=` and `D=` lines only (4 diff lines); run without `DRY_RUN`, with `BANNER_DOOR=…/DOOR-RULINGS1-banner-r5-5115.md`.

**Output, then exit 0:**
```
banner inserted directly under the Now anchor (107 lines, longest 78); the entry appended to the log
  fix_plan: +108 -0   log: +6 -0   (removed must be 0)
  staged: the four paths; residue: 6 lines (the four staged + fix_plan + log), as expected
```

**Read-back:**
- porcelain is the four `A ` paths plus ` M fix_plan.md` and ` M session/HANDOFF_LOG.md`;
- `cmp` exit 0 for r4, r5 and the README against their sources;
- the inserted lines equal `r13/wrapped-r5.txt`: 108 lines, 7,897 bytes, sha256 `e59ed16750b15cad…`, one hunk at `+19,108`;
- the log append `cmp` exit 0;
- `pii_scan added` over the staged set: all four files `[]`/`[]`, `refused-under-check5=0`.

The throwaway clone and the stand-in H were then deleted.

**What this exercised:** every pre-write refusal; the real-run `FILL` and `WRAP` assertions; the insert and append; mkdir/cp/cmp/stage; the four-path and residue-6 read-backs.

**What it did not exercise:**
- the real round-5 fold's bytes (its `SAFE` line, its person-data result, its first line) and H as its source;
- the copy-mismatch refusal, the `$EV`-exists refusal and the person-data refusal (that one would need non-fictional data, which I will not write);
- the gate, the push, the PR, CI and the real window run.

## Controls (21:09:52, on the final window; each exit 1)
1. Base edited to `SHA=e397136c5` → `REFUSE: HEAD 659efeedd != e397136c5`
2. README pin set to zeros → `REFUSE: the README is not the pinned bytes`
3. `BANNER_DOOR` = door 5115's round-2 report → `REFUSE: the banner door's report does not end SAFE: …DOOR-RULINGS1-banner-r2-5115.md`
4. `R4` renamed to `…-r4x-5115.md` → `REFUSE: no such report in the hand's checkout: …-r4x-5115.md`
5. The origin comparison edited to `platformX` → `REFUSE: origin is not https://github.com/librationhq/platform.git: https://github.com/librationhq/platform.git`. Only the comparison was edited, so the message still prints the expected URL.
6. A real run naming r3b (rehearsal copy) → `REFUSE: the named report is not the one the texts declare (exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r5-5115.md)`
7. The declared round-5 fold in a dry run on clone2, before it is saved → `REFUSE: no such report in the hand's checkout: …DOOR-RULINGS1-banner-r5-5115.md`. This passes once the fold is saved there and ends `SAFE`.
8. The message pin off by one hex digit → `REFUSE: the message is not the pinned bytes`

## Text checks
- **`check_landing.py`:** `PYTHONDONTWRITEBYTECODE=1 python3 -P clone2/evals/check_landing.py --message land-msg-rulings1.txt` → exit 0.
- **`git interpret-trailers --parse`:** `Landing-Basis`, `Claude-Session`, `Co-Authored-By`. The last blank line is 16 of 19, so the three are contiguous.
- **Person-data rule:**
  - banner, log entry, README, payload, and the wrapped banner labelled `fix_plan.md`: all `[]`;
  - the whole message: `['email']`, from the `Co-Authored-By` attribution address, as in round 12;
  - message lines 1–16: `[]`.
- **"@" counts:** banner 0, log 0, README 0. The message body has 1 line containing it: line 13's literal `"@"`, which now appears twice.
- **Wrap, r5 fill:** 107 lines plus a blank, longest 78. No line is over 78 and no line starts a list, heading, quote, fence, table or setext line.
- **Placeholders:** banner exactly one `__BANNER_DOOR__`; log 0; message 0.

## The shas (live, each `cmp`-equal to its `*.round13.*` copy)
| file | size | sha256 |
|---|---|---|
| banner `banner-rulings1.txt` | 1 line, 7,630 bytes | `09d696b90bf3c2bf386136fda5a8f12791e0039edf922f0e03424843877e8c6b` |
| message `land-msg-rulings1.txt` | 19 lines, 11,284 bytes | `b17412d7c3494e1c042131a3019cf47791130de1994732dc9b2afaf7181fa8a7` |
| log entry `log-entry-landing-rulings1.txt` | 6 lines, 6,798 bytes | `5d13f5d222269c133b466c8a34730f033a87fc06b2ba3d9ec6488cea5af742e8` |
| README `README-evidence-rulings1.md` | 36 lines, 4,187 bytes | `ce82fa3ac98510079eded1afa28e92cdc9c8d53973b5880f3f8cd33f2ae2dc07` |
| window `free-tree-window-rulings1.sh` | 117 lines, 12,045 bytes | `e11d47b6715b58baf9b7d04df5ce54205e72da7e3bcc9f46bbfbcf5477d6ea4b` |
| declared wrap (r5 fill) | 107 lines + 1 blank, 7,897 bytes | `e59ed16750b15cadcae9340deaadfaadb8b4d6ad84384b61490c0763d6875360` |
| payload (frozen) | 61 lines | `475970897b525c618699766b0ce2ab7d438915e6241a73af07807c2008228a6b` |
| round-4 report in H (read only) | 143 lines, 13,104 bytes | `96cc952343b11411…` |

The sentence table `SENTENCE-RECORD-TABLE-rulings1.tsv` is now 59 lines and 57 rows, sha16 `169b44963b20e74b`:
- 12 rows re-written: B2, B15, B15a, B16, B17, M11a, M13, M14, M17, M18, L2, L3;
- 8 rows added: M20 for the session trailer, and R1–R7 for the README's claims;
- a round-13 note in its key line.

## Files written (all under `<S>/rulings1-land/`; nothing in H or clone2)
- The five live files above, and `*.round13.*` copies of the banner, message, log entry, window, README and table.
- In `r13/`:
  - `build.py` (sha16 `1a6a5851233ac103`) and `table.py` (`fb18cc5be12bfb3a`);
  - `banner.txt`, `log.txt` and `msg.txt`, the build outputs, equal to the live texts;
  - `wrapped-r5.txt` (`e59ed16750b15cad`) and `declared.txt`;
  - `window-rehearsal.sh` (`dd555a00934becf8`) and `window-r12-to-r13.diff` (`d36a3b1265086391`);
  - `build-output.txt`, `check-landing-output.txt`, `msg-no-trailers.txt`, `T-inserted.txt` and `T-fixplan.diff`.
- `r13/window.sh` is a superseded draft. It lacks the `ponytail:` line and the longer copy-refusal message; ignore it.
- **To revert to round 12:** copy each `*.round12.*` file over its live name, and delete `README-evidence-rulings1*.md` and `r13/`.
- No branch was pushed and no commit was made.

## Disclosures
- **The first rehearsal and control run used a window two lines older** (before the `ponytail:` comment and the longer refusal message). I re-ran the dry run, the rehearsal and all controls on the final bytes. The outputs above are those re-runs.
- **One self-made slip.** My first read-back of the inserted banner added an extra newline and reported `cmp` 1. Recomputed correctly, the bytes are equal. The window's own wrap assertion had already passed.
- **Pipes:**
  - `git fsck … | tail -2` printed `tail`'s exit status, not fsck's. The fsck is not load-bearing; the two dangling commits it listed came with clone2's copied object store, not from me.
  - The first rehearsal's inserted-lines check went through `git diff | grep | cut`. A Python compare of the saved diff superseded it.
- **`gh`:** `gh pr list --repo librationhq/platform --state open` was read by the window in each run that reached it, and found 0 open PRs each time. No other `gh` call was made.

## What waits
- Door 5115's round-5 fold on these bytes. You save its report at `exchange/session-2026-10-11-claude/DOOR-RULINGS1-banner-r5-5115.md`, ending `SAFE`.
- Then the window runs for real with the command in decision 1.
- Your word on decision 2 (the session trailer) and option 3 (the `Landing-Basis` parenthesis).
- Door 5119 must sign (A3) for the "door 5115 and door 5119" sentence to land true.
