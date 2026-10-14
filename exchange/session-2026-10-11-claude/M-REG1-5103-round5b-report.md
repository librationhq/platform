*Saved verbatim by the orchestrating hand from maker 5103's round-5b SubagentHandback message (REG-1: the cures clause restated as the window's behaviour and the saved-door-reports count worded to stay true; only the message and its pin moved; the dry run byte-identical to round 5's and a real run into a fresh throwaway with the same tree as round 5's; 21 controls refusing on the final pins; no module; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:50 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. This report is not carried; the hand verified the nine package shas against it before door 5131's round 2 was briefed.*

MAKER 5103, round 5b (REG-1's landing package). Both decided changes are in the message, it is re-pinned, and only the PIN_MSG line of the window moved. The dry run and a real run into a fresh throwaway on `sr2` both exit 0, and all 21 controls refuse on the final pins. check_landing passes, the guard is clean and the 67 quotations hold. No module was run. Nothing was pushed or fetched, no `gh`, nothing written in H or W, and no container named 5103 exists. `<S>` is the session scratchpad and L is `<S>/5103/land/`. Clock: 09:40 to 09:49 IST, from `date`.

**Tip built on, and branch sha pushed.**
- REG-1 is `claude/reg1-5103` at `74ecb4351` (origin ref, read only), base `e397136c5`.
- The stand-in main is `025aa6b5c` (in `sr2`).
- No branch commit and no push this round; the tip stays `74ecb4351`.
- Round 5's files are kept as `*.r5.*` (17 files), and the round-5 real-run harness as `harness/free-tree-window-reg1.realrun.r5.sh`.

## Changes, before → after (`land-msg-reg1.src.txt`; numstat `2 2`)

**(1) `:54`, the A6 clause.**
- Before: `…; the window refuses a banner door's report not named DOOR-REG1-banner-[rN-]NNNN.md; controls exercise the entry-39 guard and the evidence-directory guard; the doors README rests its carry on rule 38's own text;`
- After: `…; the window refuses a banner door's report not named DOOR-REG1-banner-[rN-]NNNN.md; the window refuses a base that already holds a register entry 39 or an evidence directory for REG-1; the doors README rests its carry on rule 38's own text;`
- The window's refusal strings it rests on (`sed -n '164,165p;168p'`):
  - `if any(l.startswith("## 39") and l[5:6] in " (·" for l in head):`
  - `    sys.exit("REFUSE: main already holds a register entry 39")`
  - `[ -z "$(git ls-tree -d --name-only HEAD evidence/doors/ evidence/makers/ evidence/investigations/ | grep -E '/reg-1-' || true)" ] || { echo "REFUSE: main already holds an evidence directory for REG-1"; exit 1; }`

**Re-read of `:52`–`:54`: no other clause rests only on round 5's report, so I changed nothing else.**
- `:52` is round 4's cures. Its one control clause (own-corpus rule and recount) is in the carried round-4 report.
- `:53` is headings only.
- `:54` otherwise holds:
  - texts-evident clauses: no resolver-size figure; "round 3's stand-in"; no words beside headings; the README resting on rule 38's text;
  - one clause checkable against the migration in the commit (what it writes);
  - the A5 clause, which describes the window's behaviour.
- Names that appear 0 times in the texts: `controls exercise`, `c18`, `c19`, `c20`, `tw4`, `tw5`, `da412f96f`, `21 controls`.
- The saved round-5 report (`M-REG1-5103-round5-report.md`, 196 lines, sha16 `18b7da55265b0516`) was set beside the carried rows. No sha, decimal, "+N −M" or number ≥100 in the five texts is found only in it. Four such tokens are absent from the carried rows and present in it, and each has another source:
  - `137` is a line citation into the carried 5131 report.
  - `5199` is the stand-in fill.
  - `b878cd299caf581e` and `f54850e669f920d4` are the sha16s of the two carried files they name.
- `0530` and `5.1` (the reflog quote and the trailer) are in both the round-3 and round-5 reports. Nothing is in round 3's report alone.

**(2) `:44`.**
- Before: `- evidence/doors/reg-1-2026-10-14/: every door report on this unit that the hand saved there, 7 files, the banner door's first read, which ends REFUSED, among them, then the banner door's report named above, and README.md (9 files);`
- After: `- evidence/doors/reg-1-2026-10-14/: the seven door reports saved there before this cut — the unit's two code doors' three rounds and the banner door's first read, which ends REFUSED — and the banner door's report named above, and README.md (9 files);`
- I kept your words verbatim. ", and README.md (9 files)" follows, so the line has two "and"s.

**(3) `:46` is kept.** The round-5 report is at `exchange/session-2026-10-11-claude/` (`ls` → 1).

**Nothing else changed.**
- `cmp` equal to round 5's: template, banner, log entry, both READMEs, runs-section, carry-fixed, quotes/pin/carry/fill scripts, headings, resolver (`0c603a8b249294de`).
- Window vs round 5 (`diff`): one line, `50c50`. `PIN_MSG=25f88c51…` → `PIN_MSG=a488d05d7d38ebbcd6b322850fb8fa19a512c975c65f66c05fc058d52afe75f5`.
- The five control windows and the real-run harness were re-derived by swapping only that hex. Each one's diff from the new window equals its round-5 diff from the round-5 window (`True` for all six).

## Runs
- **Re-pin** (`pin_5103.py <L> c359a8b0…`): `6101fe4b1acccf42  free-tree-window-reg1.sh`, `a488d05d7d38ebbc  land-msg-reg1.txt`, `80b5010fd87f01c2  land-msg-reg1.src.txt`. The other eight lines are unchanged: resolver `0c603a8b249294de`, headings `83feb88ac2a6e0ad`, runs `bdaa9b65f4396505`, banner `071ba334205c8c2d`, entry `7937fa9fa11453a6`, doors README `e85b020ad51a2da2`, makers README `cf6e596ac0f4d210`, carry-fixed `a4f14964be9da5e1`.
- **`bash -n`**: exit 0.
- **Dry run on sr2** (base 025aa6b5c, filled `r5b-standin-025aa6b5c.txt`, H_DRY = hstand, rehearsal banner `DOOR-REG1-banner-r2-5199.md`): exit 0. Its output is byte-identical to round 5's dry run (0 diff lines). Key lines:
  - `J6 on the base: its 25 register headings once each; none of REG-1's 2 register headings; no entry 39`
  - `migrations: 133, 0001-0133 contiguous; test_migrations asserts the merged corpus's ALWAYS 113 and RLS 65`
  - `check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c`
  - `staged: 23 paths = 10 branch-side + 13 carried records; no sealed path; the working tree equals the index`
  - `Would insert 53 banner lines + 1 blank (+54 -0) at fix_plan.md line 19`
  - `longest line 78 chars; …; no @; person-data [] for the banner and the entry`
  - `Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1633`
  - `DRY RUN — every refusal passed …`
- **Real run** into the fresh throwaway `tw5`, using the real-run harness (`cd3f808ab486be0b`; it differs from the window by the insteadOf echo and H → hstand). The push URL was GitHub's SSH form and was removed before the commit. Exit 0:
  - `staged: 23 paths = 10 branch-side + 13 carried records…`
  - `banner inserted directly under the Now anchor (53 lines, longest 78)…`
  - `fix_plan: +54 -0   log: +6 -0`
  - `residue: 25 lines … as expected`
  - `READY — gate: …`
- **The throwaway commit.** Committed as `ffb682aa6b121c8cacfceec4b24ae882b12e50de` (parent 025aa6b5c): `25 files changed, 2311 insertions(+), 12 deletions(-)`.
  - Outside evidence: 12 files, +794 −12. Evidence: 13 files, +1517.
  - Its tree, `f16ff711614c`, is the same as round 5's throwaway da412f96f (the message is not in the tree).
  - `branch-side files compared: 10; same blob as 4bb4fff91: 10`.

## Controls (21, one per call, outputs in `L/controls5b/`)
- c1: `REFUSE: HEAD 025aa6b5c != 850569f16`
- c2: `REFUSE: main does not hold J6's 25 register headings once each (0 of 25), so this is not REG-1's turn`
- c3 (base 4fd946b6c): `REFUSE: main already holds 1 of REG-1's 2 register headings`
- c4: `REFUSE: exchange/session-2026-10-11-claude/M-REG1-5103-round4-report.md in the hand's checkout is not the pinned bytes`
- c5: `REFUSE: exchange/session-2026-10-11-claude/DOOR-REG1-b-5108.md does not end with its pinned last line`
- c5b: `REFUSE: the report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-REG1-banner-5131.md`
- c6: `REFUSE: a push URL of origin is not the GitHub remote: https://github.com/someone-else/platform.git`
- c7: `REFUSE: a push URL of origin is not the GitHub remote: <S>/5103/land/sr2-remote.git`
- c8: `REFUSE: git rewrites origin to <S>/5103/land/sr2-remote.git (a url.<base>.insteadOf), which is not the GitHub remote`
- c9: `REFUSE: the message differs from the pinned bytes beyond its two fills`
- c10: `REFUSE: a conflict marker is left in exchange/CHECKER_CHANGES.md`
- c11: `REFUSE: the carried records are 13 files, not 14 (9 under evidence/doors/reg-1-2026-10-14, 4 under evidence/makers/reg-1-2026-10-14)`
- c12 (base = tw5's ffb682aa6, via a control remote): `REFUSE: main's last migration is 0133, not the appeals' 0132, so this is not REG-1's turn and 0133 is not its number`
- c13: `REFUSE (resolver): the register hunk's second side with its context is not the tip's register`
- c14: `REFUSE (resolver): packages/spine/tests/test_migrations.py: a hunk side is not a contiguous run of its own file`
- c15 (base 45e61632a): `REFUSE (resolver): packages/spine/tests/test_migrations.py: an asserted anchor is not its own corpus's count: base (106, 64) vs (106, 64), main (112, 64) vs (113, 64), tip (107, 65) vs (107, 65)`
- c16: `REFUSE: test_migrations.py does not assert the merged corpus's anchors (114, 65)`
- c17: the current resolver gives `REFUSE (resolver): db/apply_harness.py: the hunk's second side is not REG-1's whole probe_0129_operator_roles as the tip holds it`; the round-3 resolver exits 0.
- c18: `REFUSE: the banner door's report is not named DOOR-REG1-banner-[rN-]NNNN.md: DOOR-AC10-banner-r2-5120.md`
- c19 (base 7272669cc): `REFUSE: main already holds a register entry 39`
- c20 (base dd5095559): `REFUSE: main already holds an evidence directory for REG-1`

c18 and c19 were launched in the same turn, one per call, on different clones (sr2 and ctl4), each in its own temporary directory.

## Checks
- **`check_landing.py --message`** (sr2's copy, on the filled message): `check_landing_exit=0`, printing `founder 2026-10-13 · ruling 259 (exchange/RULINGS_2026-10-13.md:7 — "Grant all ten (Recommended)": class 5, …`.
- **`git interpret-trailers --parse`**: `Landing-Basis Claude-Session Co-Authored-By`.
- **Guard over the five texts.**
  - Message, whole: `['email']`. Without the Co-Authored-By line: `[]`. '@' lines are [5, 68] (the reflog quote and the trailer).
  - Banner, entry and both READMEs: `[]`, with '@' 0.
  - Barred strings, 0 in all texts: `+32 −11`, `r2-5131`, `whose round-1 A3`, `corrects the hand's brief`, `controls exercise`, the old `:44` phrase, and GitHub's SSH form.
  - Banner wrap for 7 names: 52 or 53 lines, longest 78, bad [].
- **Guard over the ten rows** (carry_5103.py; its output is cmp-equal to carry-fixed.txt): every row has `pii raw [] net []  43-runs 0  digest-claim lines 0  ssh-spelling 0`, and `door files 3 with 8 | maker files 2 with 3`.
- **`quotes_5103.py`**: `67 quotations checked; failures []`. The only unchecked spans are column labels.
- **SUMS-reg1.txt**: 18 lines, sha16 `d517624837db323f`. It differs from round 5's only on the window, message and message-source lines.

## Files (scratch under L; no repository file): lines | sha16
- land-msg-reg1.src.txt 64 | 80b5010fd87f01c2
- land-msg-reg1.txt 68 | a488d05d7d38ebbc
- free-tree-window-reg1.sh 368 | 6101fe4b1acccf42
- SUMS-reg1.txt 18 | d517624837db323f
- harness/free-tree-window-reg1.realrun.sh 368 | cd3f808ab486be0b
- filled/r5b-standin-025aa6b5c.txt 68 | 8dbfd420e3b61151, plus the r5b control fills
- controls5b/window-c8-reports-from-standin.sh 368 | 5400e0b7ad86ad51
- controls5b/window-carry-count.sh 368 | 48095caf1292a332
- controls5b/window-marker.sh 369 | cd3d3993b8b991ff
- controls5b/window-safe-row-pinned-refused.sh 368 | 34317b696aa8ada5
- controls5b/window-resolver-without-own-corpus-rule.sh 368 | 233d5702b5bf4f29

## Not done, and why
Nothing the brief asked is undone.

## Revert
In L, copy each `*.r5.*` file back over its live name: `land-msg-reg1.src`, `land-msg-reg1`, `free-tree-window-reg1` and `SUMS-reg1` are the ones that changed. Also copy `harness/free-tree-window-reg1.realrun.r5.sh` back over the real-run harness. `tw5`, `controls5b/` and `ctl7-remote.git` are scratch. ctl4's main and ctl4-remote's main now point at dd5095559.

Door 5131's round 2 reads next; its report will be named `DOOR-REG1-banner-r2-5131.md`, which the by-name guard admits.
