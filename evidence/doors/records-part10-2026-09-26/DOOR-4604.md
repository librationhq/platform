# RECORDS DOOR 4604: records part 10 of 2026-09-26, pull request #265

Door 4604 is a records door. I made nothing in this landing and spawned no agents. I wrote nothing in any worktree. My only writes are scratch files under `<my session scratchpad>/4604/` and this report. Model: Opus 5.5, as briefed (xhigh). I did not read the effort back.

S below is the brief's scratchpad (`/private/tmp/claude-501/-Users-<user>/546409d0…/scratchpad`). D26:n is line n of `exchange/DOCKET-2026-09-26.md` at the tip.

## The tip and the bytes

- **The pull request.** After `git fetch`, #265 is OPEN on `claude/land-records-10-2026-09-26`. Its tip is `515f988bfe8e32556e5c5406aa94febffa7648f9`: one commit, whose only parent is `df55890c781f5954432f26716b53dc9af962d1c4` = `origin/main`. I re-read both at 06:01 IST with `git ls-remote`, and neither had moved.
- **The worktree.** I worked in a throwaway detached worktree at `~/Work/.libration-platform-worktrees/door-4604` at the tip. `git status --porcelain` printed 0 lines after all my runs, and I removed the worktree at the end.
- **The shape.** `git diff --numstat df55890c 515f988b` gives 7 paths (5 `M`, 2 `A`), with 679 added lines and 1 deleted:
  - `evidence/doors/records-part9-2026-09-26/DOOR-4578.md` +578 (A)
  - `exchange/HANDOFF-2026-09-26-morning.md` +54 (A)
  - `exchange/DOCKET-2026-09-26.md` +28
  - `exchange/digests/cost-ledger-2026-09-26.md` +14
  - `exchange/digests/2026-09-26-0900.md` +2
  - `session/HANDOFF_LOG.md` +2
  - `exchange/CAPABILITY_LEDGER.md` +1/−1
- **The PR.** The title equals the commit subject. The PR body equals the commit body without its three trailer lines, plus the generated footer; a `diff` shows nothing else. `git interpret-trailers --parse` gives 3 trailers: `Landing-Basis: unattended · rulings 89 99 100 110 · the review: a records door · …`, `Co-Authored-By`, `Claude-Session`.

## Append-only

- **Byte-prefix, driven by `cmp`.** `git show df55890c:<f> | cmp - <(head -c <main bytes> <tip file>)`:

```
exchange/DOCKET-2026-09-26.md                main=51884   tip=70022   +18138  cmp_rc=0
exchange/digests/cost-ledger-2026-09-26.md   main=15499   tip=21658   +6159   cmp_rc=0
exchange/digests/2026-09-26-0900.md          main=20254   tip=21489   +1235   cmp_rc=0
session/HANDOFF_LOG.md                       main=118374  tip=118724  +350    cmp_rc=0
```

- **Deletions.** The diff has exactly one `-` line outside the `---` headers: the old `| G-A14-f |` row of `exchange/CAPABILITY_LEDGER.md`. Nothing under `evidence/` or elsewhere in `exchange/` is deleted.
- **The counts block** at the tip is byte-equal to main's (`cmp` of the `## Counts` fence gives 0). It was regenerated and did not change.
- **The digest's paragraph** is appended after main's last byte, as a blank line plus one paragraph (2 added lines).
- **The register's 4575 row.** The row at `cost-ledger-2026-09-26.md:16` (`| 4575 | … — nine restored, the 23 probed — dispatched 02:38 IST | … | in flight |`) sits inside the byte-prefix, so it is byte-equal to main's. It was on main from #261 (`7bd83e50`; `grep -c` of the row there gives 1). The completion is a new row at `:46`, `| 4575 · completed | …`.

## The message, sentence by sentence

| claim | measurement | holds / false |
|---|---|---|
| "the founder's word at 04:3x IST: finish what runs, no new tasks, hand off" | D26:67 (04:33 IST) records it in the same paraphrase, with no quotation marks | holds |
| "the resume at 05:19 IST ("The limits are back. Continue with the GOAL")" | D26:72 (05:19 IST) carries the words. The founder's own message is not in a record I may read | holds against the docket |
| "cut from main df55890c" | the tip's parent is `df55890c` = `origin/main` | holds |
| "Files extended under cmp …: 3", with the three byte figures | the three `cmp` lines above; every figure is equal to the message's | holds |
| "The register's row for maker 4575 landed in #261 while the maker ran; the hand had filled that row in place in its working copy and reverted it before this cut" | the row is on `7bd83e50` (#261). The in-place fill is visible on the evidence branch at `8a290df4:exchange/session-prepared-2026-09-25/cost-ledger-2026-09-26.md:16`. The revert shows in the byte-prefix | holds. The working-copy sequence itself is not observable |
| "New files through copy-report.py: 2 … 1 carry this cut's own account-name disclosure (HANDOFF-2026-09-26-morning.md); 1 carry no disclosure (DOOR-4578.md) — the groups partition the 2" | `head -3` of each: the handoff's line 1 is `*Landed copy: 1 occurrence(s) of the build machine's account name …*`; DOOR-4578.md's line 1 is its title, and its source has 0 occurrences. 1 + 1 = 2, with no copy in two groups | holds |
| "Modified files in the commit beyond the copy step's extensions …: exchange/CAPABILITY_LEDGER.md; session/HANDOFF_LOG.md" | `--name-status` gives 5 `M`: the 3 extended files plus these 2 | holds |
| "The cut's guard scanned the added lines of all 7 staged files for the build machine's account name and found it in none" | 7 paths; `grep -c` of the account name over the 679 added lines (the `+++` headers excluded) gives **0**, and 0 case-insensitively for its given-name part | holds |
| "The 09:00 digest gains one dated paragraph … and is otherwise as sent" | byte-prefix `cmp` 0; +2 lines (a blank and one paragraph) | holds |
| "The ledger step …, its printed line: part 10 ledger step: G-A14-f: the label §5.1a(iii) → (iv) with the reason, and the attribution corrected (records door 4578 A21); no state move" | equals `S/ledger-records-10.txt` line 1. The diff changes that one row only, its state stays RED, and the counts are unchanged | holds as an account of the diff. **The attribution it writes is B1** |
| "The counts after: rows: 212 · … · state SUPERSEDED: 1" | equal item by item to the counts block, and to `python3 -m packages.spine.tests.test_capability_ledger` output (`diff` rc 0) | holds |
| "… their times read from the agents' transcripts after a disclosed slip (six typed times corrected)" | the six dispatch times hold (§ The docket's lines). D26:82 enumerates six register rows **and one docket stamp** | holds; the count is A8 |
| "the doors' verdicts copied" | D26:59 and D26:83; three quotations are not in the report files (A1) | holds for the verdicts |
| "the hand's readings (the twelve unprobed rows probed before their door; the ambiguous hold; the hedge's reconciling clause under SR-7, reversible by the founder)" | D26:74, D26:78, D26:84 (vi) | holds |
| "the disposition of the HEDGED-pin unit (withdrawn, superseded)" | D26:84 (vii). The unit is D25:279's item (1) | holds |
| "The log line is this part's only other change beside the ledger step" | 7 paths = 3 extended + 2 new + ledger + log | holds |
| "no product or test file moves (0 paths under packages/, web/, db/, verifier/ or tools/)" | the 7 paths are under `evidence/`, `exchange/` and `session/` | holds |

## The ledger correction

- **The label.** It holds.
  - `ARCHITECTURE.md:278` (§5.1a) reads "(iii) a `stop_reason: refusal` on a report the tripwire didn't catch routes TOWARD the emergency screen …; (iv) under an open breaker the intake surfaces elevate the 911 line to a prominent interstitial …".
  - The route docstring at `packages/spine/api/app.py:1222` opens `"""§5.1a(iii): for the intake surface to read ON LOAD; none reads it today`, so the docstring's own label is (iii), as the row now says.
  - The row's new words match door 4578's A21 first sub-bullet (`DOOR-4578.md:538`).
- **The re-read.** "re-read by records door 4578's own grep at 12c32372 and at a70a262a" matches DOOR-4578.md:510 ("finds nothing at the tip and at `12c32372`").
- **The attribution.** This is **B1**.
  - Scoped as door 4578 scoped it (D26:30, D26:42, D26:50 and the register's 4580 rows at `cost-ledger-2026-09-26.md:19` and `:30`), the claim holds: none of those lines names a measurement of the web read.
  - The sentence the row now carries is unqualified, and the landed record at this landing's base refutes it.
- **The module.** `SPINE_TEST_WORKER=4604 python3 -m unittest packages.spine.tests.test_capability_ledger` gives `Ran 3 tests in 0.641s` / `OK`, rc 0. The `-m` run gives rc 0.

## The digest's paragraph

I checked it against A22, A23 and A26 in the landed `DOOR-4578.md` (lines 540–543, 544–548 and 557–559).

- **(A22)** It is copied faithfully.
  - I re-derived the figures from `exchange/digests/cost-ledger-2026-09-25.md` on main. It has 123 rows. By token cell they are 26 plain + 60 "per-run (… cumulative)" + 14 "(harness)" + 1 "(this resume)" + 1 "(derived, see task)" = **102** rows, summing to **18,320,337**. The derived one is `4537 (re-check of 6ccd6c75)`, `62,242 (derived, see task)`.
  - That leaves 21 rows out: 2 unmeasured, 7 running, 4 in flight, 1 misaligned (`4534 (§15)`), and **7** bare "… cumulative".
  - The "seven" is the door's figure and it is right for the bare-cumulative rows. The label is loose (A3).
- **(A23)** It is copied faithfully.
  - #256 merged 02:53:32 IST and #257 merged 03:19:42 IST (`gh`). Both are before the digest's "finalized at 04:01 IST … before the send".
  - The digest's §7 says "five gap rows". #261 carried six (G-A14-d, R-S1.sms-help, G-A14-e, R-S1.overflow-delete, G-A14-f, G-J3-f; DOOR-4578.md:503; D26:61).
  - The owed list is as quoted. "by the send" is the hand's addition (A3).
- **(A26)** It is copied faithfully. `grep -n '^REFUSED$'` gives three lines (290, 348, 462), for round 1 on `873705b3` (line 7), the held section on `70d29472` (line 292, "held, not a full round") and round 2 on `d664e3e0` (line 350). The final `SAFE` is at 578.

## The handoff's figures

- **§1.**
  - #256 (merge `12c32372`), #257 (`3978695a`), #261 (`7bd83e50`, 04:16:59), #262 (`2b0e9cea`, 04:30:04) and #263 (`23cf69b7`, 04:42:32) all match `gh pr list --json` and `git`.
  - "four cuts" is #258–#261.
  - "refused twice on eight grounds" is round 1's B1–B6 plus round 2's B9–B10 (`DOOR-4578.md:159-213`, `:402-407`).
  - "six gap rows" holds, as above.
- **§2.** Maker 4585 at 04:37 IST and maker 4575 at 04:57 IST match D26:68 and D26:71.
- **§3.**
  - `0ae7ebfd` and `8c4182e2` exist, as maker 4583's commits; the cut picked them as `abe663fd` and `87f66670`, with the same subjects.
  - `491ae2d9…` sits on `2b0e9cea` and touches two files, +20/−18 and +27/−15 (`--numstat`, exact).
  - `199c7e03…` sits on `2b96f669` and touches 7 files, +315/−0, all under `packages/spine/tests/`.
  - "15 tests", "23 … instead of 38", "12 rows (S11–S18, S20–S23)" and "about 10 minutes" match MAKER-4575's report (§2 heading, lines 101–104 and 186).
- **§4.** "the messages of three closed pull requests (#258, #259, #260) and in #258's paths" holds. Case-insensitive counts of the co-founder's first name, which I never printed, give 13, 1 and 1 in those commits' messages and PR bodies, and 0 for #261 and #265. "**Nothing on main carries it**" is false. That is **B2**.
- **§6, recomputed.**
  - The 16 listed rows with a harness figure sum to **3,623,440** tokens and **1288** tool uses, exactly as printed. The 17th row (4571) has no figure.
  - Every one of the 17 lines matches its register row at the tip (tokens cell, tool uses, wall). 4575's figures are the completion row's (`:46`).
  - What does not match is the scope (A4). At the same evidence commit `8a290df4`, the register had 33 rows, 32 with a harness figure, summing to 9,682,483. The 16 omitted rows are every re-check, round, cure and hand-back row.
- **Times.**
  - The note's "main `23cf69b7` at this note" holds.
  - Its header's "on main since #261 to its 04:1x IST lines" is false (A5): main's D26 ends at line 56, the 04:01 IST line.

## The docket's lines (D26:57–84, 28 lines)

- **Shas and PR numbers.** All of these resolve (`git rev-parse --verify`), and each PR's head, base, merge commit and times match `gh`:
  - 36 shas: `873705b3`, `70d29472`, `d664e3e0`, `a70a262a`, `7bd83e50`, `ad2df7e9`, `cfde9033`, `408d5d75`, `2b0e9cea`, `4eeff9bf`, `7b31345f`, `ead3b4c8`, `491ae2d9`, `23cf69b7`, `199c7e03`, `2b96f669`, `96a6c051`, `8a290df4`, `abe663fd`, `87f66670`, `c8a14e00`, `e04556f5`, `12c32372`, `3978695a`, `df55890c`, `b7bc2e7f`, `2e411352` and the rest named.
  - PRs #260, #261, #262, #263 and #264.
- **The trailer slip (D26:75).** It holds exactly. `session_01Az16…` is on `e04556f5`, `12c32372`, `3978695a`, `2b0e9cea`, `23cf69b7` and `c8a14e00`, and in #264's body. `7bd83e50` carries `session_01MFUV…`.
- **The six corrected dispatch times.** Each is the first line's `timestamp` of `<383a960a>/tasks/<id>.output`, converted in Python (UTC + 5:30). I read only the first line. The first line names the worker, and I matched the ids for 4596 and 4597 that way, because the docket gives none for them.

```
4592 aa2e2143c5ee3aa51  2026-09-25T23:57:42.952Z  05:27:42 IST   docket/register 05:27  holds
4593 a799d661b05925f55  2026-09-25T23:58:01.854Z  05:28:01 IST   05:28                  holds
4594 a8c10629038347a9b  2026-09-26T00:01:31.900Z  05:31:31 IST   05:31                  holds
4595 a399b381b59695177  2026-09-26T00:01:31.904Z  05:31:31 IST   05:31                  holds
4596 a7ed96395c987a615  2026-09-26T00:05:45.998Z  05:35:45 IST   05:35                  holds
4597 a8e48609a09420b21  2026-09-26T00:05:46.003Z  05:35:46 IST   05:35                  holds
```

  The line stamps for 4592/4593 (05:28), 4594/4595 (05:31) and 4596/4597 (05:35) are in order. 4589, 4590 and 4591 are all 05:22:55 IST, which matches "05:22".
- **Quotations attributed to a door or maker.** Each was searched, whitespace and markdown normalised, in its report under `S/doors/` and `S/makers/`.
  - **Found:**
    - door 4578: all of D26:59's except one, and D26:81's two A24 fragments;
    - door 4589: A2, A3, A4 (with nested quotes) and A6;
    - door 4590: every fragment of D26:83;
    - maker 4585: D26:68's three;
    - maker 4575: "10 of the 23 probed", which is `199c7e03`'s subject.
  - **Not found in the report files:**
    - maker 4574's "The branch now removes 22 tests in 14 modules, as you said, … Row 25 was a FOLD row in maker 4557's table" (D26:58);
    - door 4578's "BLOCKING: None." (D26:59; the report has the heading `### BLOCKING at a70a262a` and `**None.**`);
    - six of maker 4575's seven (D26:71, "Copied from its report").
  - Their substance matches the report files: MAKER-4575's lines 101–104 and 186–189, and MAKER-4574's lines 380–391. They may be the agents' hand-back messages, which sit in transcripts I was confined to the first line of (A1, Could not verify).
  - D26:59's "measured by maker 4580" drops the door's ellipsis (A2).

## The copy

- `cmp S/doors/records-9-DOOR-4578.md evidence/doors/records-part9-2026-09-26/DOOR-4578.md` gives rc 0. Both sha256 values are `1915b8c3499b249e…`.
- The source has 0 occurrences of the account name. The copy carries no disclosure line, which matches copy-report.py (a header only when n > 0) and the message's classification.
  - The brief's description of "a first-line redaction disclosure" on this copy does not match the bytes. The message is right.
- The handoff copy: its body after the header equals its source (`claude-continuation-20260923:exchange/HANDOFF-2026-09-26-morning.md`) with its 1 home or scratchpad occurrence redacted. The header's count of 1 is right, and the account name remains 0 times.

## The walls

- `tools/session.py` `SEALED` ∩ the 7 paths = ∅. No path matches `NEVER_OPEN` or `NEVER_OPEN_SUBSTR`.
- `packages.spine.pii.non_fictional_pii` over the 679 added lines gives `[]`. Over the commit message it gives one kind, `email`. The message's only email-shaped string is the `Co-Authored-By` trailer's vendor no-reply address (A11).
- The co-founder's first name appears 0 times in the added lines and 0 times in the message.
- The ledger module is green (above). `git status --porcelain` printed 0 lines after my runs.

## BLOCKING

**B1. G-A14-f's corrected attribution states that "the landed record names no measurement of it by maker 4580". The landing's own base refutes that, and the correction removes a true attribution.** The row now reads "(measured by the co-founder account, INV-JP-1 §6 item 3; re-read by records door 4578's own grep at 12c32372 and at a70a262a — its A21: the landed record names no measurement of it by maker 4580)". Maker 4580's report is on main: `evidence/makers/stale-docstrings-2026-09-26/MAKER-4580.md`, added by #263 in `23cf69b7`. `git merge-base --is-ancestor 23cf69b7 df55890c` gives rc 0, and against `a70a262a` rc 1. At its line 68, under the app.py item, the report records the measurement: "**Measurement:** `git grep -n -e 'safety-posture' -e 'elevate_safety_line' -e 'safety_line_elevated' -- web` printed nothing, `web-grep-exit=1`, over `git ls-files web` = 36 files". Its line 114 dates it: "false at `e04556f5` by the measurement above, and all five are unchanged at `12c32372`". The landed docstring maker 4580 wrote (`fe8d865d`, `app.py:1222-1223`) says the same thing ("none reads it today (nothing under `web/` names this path or `elevate_safety_line`)"). This landing's own new line D26:65 records that #263's records commit carried "door 4587's report (both rounds) and the maker's". Door 4578's A21 was true when it was written: at `a70a262a` the maker's report was not on main, and the door scoped its search to D26:30/42/50 and the register rows. Carried forward to a base where #263 has landed, it is false, and the step deleted "and by maker 4580 at 12c32372" on its strength. The old sha was loose, since the maker measured at `e04556f5` and asserted it unchanged at `12c32372`, but the attribution itself was true. This is the §8.8 E-4 shape: a claim about the record that one search of the record refutes. The cure is the orchestrator's to dispatch. One form is to keep the (iv) label, restore maker 4580's measurement with its landed citation (MAKER-4580.md, the app.py item's Measurement line, at `e04556f5`), and say that A21 was true of the record at `a70a262a`, before #263 carried the report.

**B2. The morning handoff says of the co-founder's first name: "Nothing on main carries it." Main carries it.** The co-founder's first name appears once, case-insensitive (I did not print it), at `evidence/makers/stale-docstrings-2026-09-26/MAKER-4580.md:148`. It sits in the offering's former directory path `evidence/investigations/for-<first name>-2026-09-25/CROSSCHECK-2026-09-26.md`, the path door 4578's B2 wrote as EVJ. It landed with #263 (`23cf69b7`, merged 04:42:32 IST), which is the main the note names as "`23cf69b7` at this note". It is still there at this landing's base `df55890c`, and `git grep -i -c` over main gives 1 file and 1 hit. The note puts this sentence beside the founder's fork 1 (whether a first name alone is in the person-data class) and its account of where the name went (#258–#260's messages and #258's paths). A reader weighing that fork or a redaction would be told main is clean and would not look. That changes what a reader would do, so under the brief's item 5 it blocks. The occurrence itself predates this diff: this landing's added lines and message carry the name 0 times. Surfacing it is the orchestrator's act, and any redaction of landed bytes is the founder's (append-only; fork 1). One cure is a dated correction beside the note, since the copy must stay equal to its source, or a corrected source re-cut. It should name MAKER-4580.md:148, and note that #263's copy step redacted only the account name (copy-report.py) and did not apply #261's name redaction.

## Advisory

- **A1. Three docket quotations are not in their agents' report files.**
  - D26:58: maker 4574's "The branch now removes 22 tests in 14 modules, as you said, …". The report's lines 380–391 carry the substance, not the words.
  - D26:59: "BLOCKING: None.". The report carries a heading and "**None.**".
  - D26:71: six of maker 4575's seven, introduced as "Copied from its report". The substance is at MAKER-4575's lines 101–104 and 186–189.
  - If they are the hand-back messages, the line should say so. "its report" names a file a stranger will open and not find them in.
- **A2. D26:59's "measured by maker 4580" drops door 4578's ellipsis.** The door wrote "measured … by maker 4580 at 12c32372". This is the prefix-without-ellipsis slip door 4578's A24 named for D26:56.
- **A3. The digest paragraph's A22 and A23, against the register and the times.**
  - "the seven "(resumed ×3) … cumulative" rows" is the door's phrase, copied faithfully. Against `cost-ledger-2026-09-25.md`, six of the seven excluded bare-cumulative rows are "(resumed ×3)" and the seventh is `4520 (follow-up)`, 684,716 cumulative. The seventh "(resumed ×3)" row, `4540`, "68,181 (this resume)", is among the 102.
  - The paragraph says the command "belongs beside" the figure but gives none. The classification above (26 + 60 + 14 + 1 + 1 = 102; 18,320,337) is one.
  - A23's "each done or superseded by the send" adds "by the send" to the door's "all done or superseded". For the doctrine append it holds as written, not as landed: §8.9 landed with #261 at 04:16:59 IST, in the same landing as the digest.
- **A4. The handoff's §6 sums are right over its listed rows, but its scope is not "the window's cost".**
  - "Rows with harness figures: 16; tokens summed 3,623,440" takes only the 17 bare-id rows.
  - At the same evidence commit `8a290df4`, the register has 32 rows with a harness figure, summing to 9,682,483. At the tip it has 34, summing to 10,199,514.
  - The window's own omitted rows alone sum to 2,442,468: 4581 (cure) 234,382; 4584 (re-check) 241,434; 4580 (second commit) 251,876; 4587 (re-check) 228,383; 4578 (round 2) 441,671; 4578 (round 3) 500,836; 4574 (second commit) 251,452; 4582 (re-check) 292,434.
  - I judged it advisory because the next hand's acts (§3) do not turn on it. If this figure is relayed to the founder as the window's cost, it understates the cost by at least that amount.
- **A5. The handoff header's "on main since #261 to its 04:1x IST lines" is false of main.** Main's D26 (56 lines, unchanged since #261) ends at the 04:01 IST line. The 04:04–04:11 lines reach main with this landing.
- **A6. The handoff §3 item 4 lists doors 4584 and 4587 and makers 4580 and 4581 as "not yet carried".** All four were on main at the note's own `23cf69b7`, by #262 and #263 (`git ls-tree`). DOOR-4588 and MAKER-4583 landed with #264 before this cut.
- **A7. The handoff §1's "door 4579's record (the hedged witnesses green at CI's OpenSSL 3.0.13)" is the compressed form door 4589's A4 names (§3.17).** The record takes CI's value "from the runner image's published readme …, not from a CI process". The digest on main carries the same phrase.
- **A8. The message's "(six typed times corrected)" does not match D26:82's count.** D26:82 enumerates six register rows and one docket stamp (seven typed literals over six agents). Every corrected value holds.
- **A9. D26:73's "#264 opened at 05:22 IST".** `gh`'s `createdAt` is 2026-09-25T23:51:41Z, which is 05:21:41 IST.
- **A10. The `Landing-Basis` trailer names "the review: a records door", not the door's number.** §4.7 item 8 asks that a landing name which checker signed. #261's trailer named its door.
- **A11. `non_fictional_pii` over the commit message returns one kind, `email`.** It is the `Co-Authored-By` vendor no-reply address. This is recorded so that the next scan does not re-derive it. The added lines give 0.
- **A12. The generator's `.replace("  part 10 ledger step: ", "")` never matches after `.strip()`.** So the message carries the printed prefix and ends "no state move;.". This is cosmetic, and the line still equals the printed one.

## Could not verify

- **The quotations in A1.** I was confined to the first line of the transcripts, and the report files do not hold them.
- **The founder's own words.** This covers the handoff title's quotation at 04:3x IST and D26:72's "The limits are back. Continue with the GOAL." They are in his session, not in a record I may read. The docket carries both.
- **The working-copy history of the 4575 row.** The fill is visible at `8a290df4` and the revert in the byte-prefix. The order of the hand's edits is not observable.
- **Four other docket claims.** These are D26:60's GitHub refusal of the early #261 merge, D26:70's monitor line, D26:72's scratchpad counts at 05:19 (28 scripts, 49 briefs, 35 σ files) and D26:71's "15 equal" by the hand's AST segment. They are states I cannot reproduce now, or checks outside the brief's list.
- **The harness token figures in the register's new rows.** The harness's notifications are not in my reach.
- **CI on #265.** It is not a named check, and I did not read it.
- **Whether a first name alone is inside the person-data class.** That is the founder's fork 1. B2 is a false statement of fact whatever he rules.

## Cost

- **Tokens.** I give no figure; the harness's governs. My context counter read about 15,000,000 at the start and about 14,775,000 at writing.
- **Tool uses.** About 60, by my own tally.
- **Wall time.** It ended 2026-09-26 06:0x IST (`date` read 06:01:34 IST before this report was written). I did not record the start.
- **Runs I made.** git and `gh` reads; `cmp`; the ledger module (`unittest` and `-m`) with `SPINE_TEST_WORKER=4604`; `non_fictional_pii` and `SEALED` via Python imports; first-line reads of 9 transcripts; count-only name searches (value never printed).
- **What I did not do.** No agent spawned, no push, merge, comment or pull-request action, no `check_landing`, oracle or gate.
- **Slips, disclosed.**
  - Three of my read-only command chains began with `cd <my worktree> &&`. They wrote nothing; no record path was involved.
  - One `echo ===` failed under zsh (`== not found`), and I re-ran the commands after it.
  - One `git log --format='%an …'` printed the commit author's name to my own tool output. It is not in this report.
  - One unprotected `import session` may have written bytecode in my throwaway worktree. `git status --porcelain` stayed at 0 lines, and the worktree is removed.

REFUSED

## Re-check at b209147a (#266) — written 2026-09-26 06:17 IST

### R0. What was run

- **The tip.** I fetched at 06:10 IST. #266 is OPEN and MERGEABLE on `claude/land-records-10v2-2026-09-26`, tip `b209147a7482976436004865081fee25824d22bb`. It is one commit, whose only parent is `df55890c` = `origin/main`. **#265 is still OPEN** (A14).
- **The worktree.** I worked in a throwaway detached worktree, `door-4604-r2`, at the tip. `git status --porcelain` printed 0 lines after my runs, and I removed it at the end.
- **The shape.** The diff against main has 7 paths (5 `M`, 2 `A`), with 740 added lines and 1 deleted: the old G-A14-f row.
- **Against #265 (`515f988b..b209147a`).** 6 files changed, with 81 insertions and 20 deletions: the ledger row, the docket, the handoff, the digest paragraph, the register and the log line. Only DOOR-4578.md is unchanged.
- **The PR.** The title equals the subject. The body equals the commit body without its trailers, plus the generated footer. `git interpret-trailers --parse` gives 3 trailers, and `Landing-Basis` now reads "the review: records door 4604 (dispatched on the first cut #265, its report carried by the next records landing)".

### R1. Append-only, again

```
exchange/DOCKET-2026-09-26.md                main=51884   tip=83533   +31649  cmp_rc=0
exchange/digests/cost-ledger-2026-09-26.md   main=15499   tip=27074   +11575  cmp_rc=0
exchange/digests/2026-09-26-0900.md          main=20254   tip=21739   +1485   cmp_rc=0
session/HANDOFF_LOG.md                       main=118374  tip=118727  +353    cmp_rc=0
```

- Every figure equals the message's.
- The only deletion is the G-A14-f row, and the counts block is byte-equal to main's.
- The register's 4575 row at `:16` sits inside the prefix.
- `DOOR-4578.md` is `cmp`-equal to `S/doors/records-9-DOOR-4578.md`.
- The handoff's body equals its evidence-branch source with 1 home or scratchpad occurrence redacted. Its header's count is 1, and the account name remains 0 times.

### R2. Each cure against my finding

| finding | the bytes at b209147a | state |
|---|---|---|
| B1 | G-A14-f now reads "(measured by the co-founder account, INV-JP-1 §6 item 3, and by maker 4580 at 12c32372 — evidence/makers/stale-docstrings-2026-09-26/MAKER-4580.md:68, landed with #263; records door 4578's A21 read the attribution against main at a70a262a, before #263 — records door 4604 B1)". Line 68 of the landed report is the measurement line. `git diff e04556f5 12c32372 -- web` is empty, so the maker's result at `e04556f5` holds at `12c32372` byte for byte. The (iv) label is kept. `unittest` gives OK (3 tests), rc 0 | **CURED**. Wording in A13 |
| B2 | The handoff §4 now says "Main carries it once: inside the offering's former directory path at `evidence/makers/stale-docstrings-2026-09-26/MAKER-4580.md:148`, landed with #263 by the hand's own cut, whose copy step redacts the account name and not a person's name; a landed line is not rewritten — the founder's fork 1 decides." A case-insensitive count, value never printed, gives 1 hit at that path:line at `df55890c` and at `b209147a`, and 0 at `7bd83e50` and `3978695a`. The note's closing italic line discloses the in-place correction at 06:07 IST | **CURED** in the handoff. The docket's line about it is B4 |
| A1 | D26:58 and D26:71 now say "copied from its hand-back message", with MAKER-4574 lines 380–391 and MAKER-4575 lines 101–104 and 186–189, and those lines carry the substance. D26:59 says a "BLOCKING" heading over "None." | cured |
| A2 | D26:59 reads "measured … by maker 4580" | cured |
| A3 | The digest paragraph names the seventh row "4520 (follow-up)" and the classification 26 + 60 + 14 + 1 + 1 = 102 summing to 18,320,337 (both re-derived: they hold). "each … by the send" became "all done or superseded (the doctrine append landed with #261, in the same landing as the digest)" | cured |
| A4 | Handoff §6 is recomputed from the register at the tip. 52 rows, 42 with a harness figure, sum **11,899,280** tokens and **3221** tool uses. The 24 bare-id rows sum 5,242,615. 10 rows have none (4571, 4575, 4591, 4596, 4597, 4604, 4606, 4607, 4608, 4598). Every one of the 52 bullets matches its register row's tokens, tool uses and wall, and no register row is unlisted. Every figure equals the note's | cured. Label in A15 |
| A5 | The header reads "to its 04:01 IST line" | cured |
| A6 | §3 item 4 now names door 4582, records door 4578 and makers 4574 and 4575 as uncarried, and doors 4584, 4587, 4588 and makers 4580, 4581, 4583 as on main by #262, #263 and #264. `git ls-tree df55890c` agrees | cured |
| A7 | §1 reads "green at OpenSSL 3.0.13-0ubuntu3.15 — the runner image readme's package; no CI process prints it — under amd64 emulation on an arm64 host". This matches DOOR-4579.md:24, :133 and :150 | cured |
| A8 | The message reads "(seven typed literals over six agents corrected from the transcripts)" | cured |
| A9 | D26:73 reads "05:21 IST (gh createdAt 2026-09-25T23:51:41Z)" | cured |
| A10 | The trailer names door 4604 | cured |
| A12 | The printed line is carried without the prefix | cured |

### R3. The message, sentence by sentence, at b209147a

Every sentence carried over from #265 holds as it did in my table above, now against these bytes:
- the three `cmp` extensions and their byte figures;
- the 4575 row;
- the 2-copy classification (the handoff's line 1 `*Landed copy: 1 occurrence(s) … build machine's account name …`, DOOR-4578's line 1 its title);
- the two other modified files;
- the guard: 0 of 740 added lines carry the account name, over 7 paths;
- the digest paragraph;
- the ledger step's printed line, which equals `S/ledger-records-10v2.txt`;
- the counts, which equal the block and the `-m` output;
- the readings and the HEDGED-pin disposition;
- 0 product paths.

The new opening parenthesis is **false** in one clause and silent in another. That is B3.

### R4. The docket's new lines (D26:85–99) and the changed ones (D26:58, 59, 71, 73, 84)

- **Shas and parents.** They resolve, and they are as stated:
  - `d6008485` on `c8a14e00` (+86/−8, 2 files). `c8a14e00` and `df55890c` have equal trees.
  - `561332f2` on `23cf69b7` (+66/−10).
  - `b9c6381a` on `23cf69b7` (+113/−13).
  - `01a12ae0` on `23cf69b7` (8 files, +125/−70).
  - `62749fcc` on `df55890c`.
  - `97bd7622` on `62749fcc`: the ledger +20/−18 against main, with the module unchanged by it.
- **Dispatch times.** Each is the first line of each transcript (UTC + 5:30), and each holds:

```
4602 05:44:17 · 4603 05:45:35 · 4604 05:47:30 · 4605 05:47:30 · 4606 05:47:30 · 4607 05:49:55 · 4608 05:52:46 · 4598 05:53:23
```

- **Verdicts.** Doors 4605 and 4603 end `SAFE`. The CI door's report on #265 reads `REQUEST_CHANGES`, with one blocking ground.
- **Quotations.** I checked every quotation attributed to a maker or door, with whitespace, markdown and quote marks normalised and ellipses split, against its report under `S/makers/`, `S/doors/` and `S/ci-door-265.md`. All are found:
  - maker 4592 (3);
  - maker 4594 (4);
  - maker 4595 (4);
  - maker 4593 (3);
  - maker 4602 (5);
  - the CI door (4);
  - door 4605 (4);
  - door 4603 (4);
  - my own B1 and B2 headings (2).
  - Two are joins rather than single spans, both acceptable:
    - D26:88's last one joins the maker's quotation of the row with its next sentence (MAKER-4595 line 101).
    - D26:98's A7 joins two bullets (DOOR-4603 lines 225–226).
- **B4.** D26:99 makes one claim about a landed file that the file refutes.
- **B5.** D26:88 and the register's 4602 row carry per-file figures that numstat refutes.

### R5. The walls

- `SEALED` ∩ the 7 paths = ∅, and no walled path is in the diff.
- `non_fictional_pii` over the 740 added lines gives `[]`. Over the message it gives `['email']`, the `Co-Authored-By` no-reply address, as before.
- The co-founder's first name appears 0 times in the added lines, in the commit message and in #266's title and body. The account name appears 0 times in the added lines.
- The ledger module: `Ran 3 tests in 0.561s` / `OK`, rc 0 (`SPINE_TEST_WORKER=4604`).
- `git status --porcelain` printed 0 lines.

### BLOCKING at b209147a

**B3. The commit message says the second cut changed only the trailer and the docket ("… and the other files are as the first cut's"), and that is false.** Its opening parenthesis reads "(the second cut: the CI door, advisory, refused #265 on B1 — the basis trailer named "a records door" with no id; this cut names records door 4604, dispatched on #265 and re-confirming this tip by message; the docket is extended to this cut's time — the CI door's own refusal and the dispatches since are in it — and the other files are as the first cut's)". `git diff --stat 515f988b b209147a` shows five of the other files changed: `exchange/CAPABILITY_LEDGER.md` (the G-A14-f attribution, my B1), `exchange/HANDOFF-2026-09-26-morning.md` (+37 lines: the B2, A4, A5, A6 and A7 corrections), `exchange/digests/2026-09-26-0900.md` (the A3 precision), `exchange/digests/cost-ledger-2026-09-26.md` (four rows refilled and nine appended) and `session/HANDOFF_LOG.md` ("v2" and the time). The same parenthesis gives only the CI door's B1 as the reason for the re-cut and calls this door "re-confirming this tip by message". It does not say that records door 4604 refused #265 on two grounds, or that this cut carries those cures. D26:99 says both, so the landing's own docket and its commit disagree. "re-confirming" also names a door act that had not happened at the cut (§3.16). The sentence descends from `cut-records-10v2.sh`'s header, "the same bytes, the checker named", written before the cures were applied: the announcing sentence did not change with the population it announces (§3.15). The cure is the orchestrator's. One form is to generate the parenthesis from `git diff --name-only 515f988b HEAD`, and to name door 4604's REFUSED on B1 and B2 with the cures carried, as D26:99 does.

**B4. D26:99 says "the night handoff's same sentence (landed with #261) was true when written and false from #263 on". The night handoff carries no such sentence.** `exchange/HANDOFF-2026-09-26-night.md` has been unchanged since `7bd83e50` (#261) and is 41 lines long. A search for "co-founder" or "first name" finds one line, its line 23, and that line names the co-founder account's offering and its folder written as `for-[the co-founder]-…`. It says nothing about whether main carries the name. The only lines that mention a name on main are line 29 (the build machine's account name, fork 1) and line 1, the copy header. Nothing in the #261-landed night note, the 09:00 digest or the docket's lines on main says "nothing on main carries" the co-founder's name. The sentence I refused (B2) was the morning note's, which had not landed. This is the §8.8 E-4 shape again: a claim about a landed file that one search of that file refutes. The cure is to drop the clause, or to name the file and line that do carry such a sentence, if one exists.

**B5. Per-file line counts from `git diff --stat`'s bar totals survive at two sites that D26:96's correction did not reach.** D26:96 says the hand's register rows "had taken per-file figures from `git diff --stat`'s bar totals", corrects three rows in place, and says "From here per-file figures come from `git diff --numstat`". Two sites still carry the old kind (§3.15, the second site). The first is D26:88, which reads "the published verifier +26/−4, proof/verify.py +25/−4, test_third_party_verifier.py +74/−1". `git diff --numstat b9c6381a^ b9c6381a` gives `verifier/verify_libration_export.py` +20/−6, `packages/spine/proof/verify.py` +19/−6 and `test_third_party_verifier.py` +73/−1. D26:96 itself lists those three corrections, but for the register row only. D26:88's total, +113/−13, holds. The second is the register's 4602 row (`cost-ledger-2026-09-26.md:47`), which reads "(the ledger +/− 38 lines; the module +46/−17)". Numstat of `62749fcc` gives `test_capability_ledger.py` +30/−16, and `--stat` shows that file's bar total as 46. The ledger's "+/− 38" is the bar total of +20/−18. Both lines are unlanded, so they can be corrected in place as D26:96 did.

### Advisory at b209147a

- **A13. "read the attribution against main at a70a262a" (G-A14-f) and "read main at `a70a262a`" (D26:99) name #261's tip as main.**
  - At door 4578's round 3, main was `3978695a`, and `a70a262a` was one records commit on top of it.
  - "at #261's tip `a70a262a`, before #263" says what happened.
- **A14. #265 is still OPEN beside #266.** THE_HANDOFF §3.20 allows one landing open at a time. Both append the log line to the same main, so the survivor conflicts by construction. #265 wants closing, unmerged, before #266 merges.
- **A15. Handoff §6's heading and closing parenthesis.**
  - "Cost of the window (the 2026-09-26 register)" now sums the whole register. That includes the night's rows before this window (4563's re-check, 4562's rounds 4–6, and the four share doors' hand-backs) and rows dispatched after the stop (05:22 IST onward). The parenthesis names the population, and the heading's "the window" does not match it.
  - "The sums are computed … at the note's writing" was true at 04:57. The sums in the note were computed at the 06:07 IST correction, as the note's own last line says.
- **A16. D26:97's quotations of the co-founder account's session and of the founder's word "of the night"** are not in any report under `S/`. They are listed under Could not verify, not as a finding.

### Could not verify at b209147a

- **D26:97's quotations.** These are the co-founder account's message and the founder's "I've instructed the other session to work with you. Please co-ordinate." Both are session messages, not records I may read.
- **The copy tool's new name redaction.** D26:99 says it is "derived at run time from a file outside the repository". I did not read `S/copy-report.py`'s new version. `S/copies-records-10v2.txt` prints "co-founder-name occurrences redacted: 0" for both copies, and my counts agree: 0 in the added lines.
- **The harness figures in the new register rows.** They are outside my reach, as before.

### Cost of the re-check

- **Tokens.** I give no figure; the harness's governs. My counter read about 14,762,000 at the re-check's start and about 14,684,000 at writing.
- **Tool uses.** About 28, by my own tally.
- **Wall time.** 06:10 IST (fetch) to 06:17 IST (the section heading's clock read).
- **Runs I made.** git and `gh` reads; `cmp`; the ledger module; `non_fictional_pii` and `SEALED` via Python, with no `cd` this round; first-line reads of transcripts dated after 05:36 IST; count-only name searches (value never printed).
- **What I did not do.** No agents, no push, merge, comment or pull-request action.

REFUSED

## Re-check at 789c4bd3 (#267) — written 2026-09-26 06:24 IST

### S0. What was run

- **The tip.** I fetched at 06:21 IST. #267 is OPEN and MERGEABLE on `claude/land-records-10v3-2026-09-26`, tip `789c4bd313497ba4107bd1268b651989704d4a1c`. It is one commit, whose only parent is `df55890c` = `origin/main`, committed at 06:21:02 +0530. #265 was CLOSED at 00:50:53Z and #266 at 00:51:52Z, both unmerged, so A14 is cured.
- **The worktree.** I worked in a throwaway detached worktree, `door-4604-r3`. `git status --porcelain` printed 0 lines after my runs, and I removed it at the end.
- **The shape.** The diff against main has 7 paths (5 `M`, 2 `A`), with 759 added lines and 1 deleted: the old G-A14-f row.
- **Against #266 (`b209147a..789c4bd3`).** 5 files changed: the docket, the handoff (2 lines), the digest paragraph (its time label), the register and the log line. `git diff --quiet b209147a HEAD -- exchange/CAPABILITY_LEDGER.md evidence/` gives rc 0, so the ledger and DOOR-4578.md are byte-identical to #266's.
- **The PR.** The title equals the subject. The body equals the commit body without its trailers, plus the footer. `interpret-trailers` gives 3 trailers, and `Landing-Basis` names records door 4604.

### S1. Append-only

```
exchange/DOCKET-2026-09-26.md                main=51884   tip=92638   +40754  cmp_rc=0
exchange/digests/cost-ledger-2026-09-26.md   main=15499   tip=34357   +18858  cmp_rc=0
exchange/digests/2026-09-26-0900.md          main=20254   tip=21739   +1485   cmp_rc=0
session/HANDOFF_LOG.md                       main=118374  tip=118727  +353    cmp_rc=0
```

- Every figure equals the message's.
- The only deletion is the G-A14-f row, and the counts block is byte-equal to main's.
- `DOOR-4578.md` is `cmp`-equal to its source.
- The handoff's body equals its current evidence-branch source with 1 occurrence redacted. Its header's count of 1 is right, and the account name remains 0 times.

### S2. The cures of my second refusal

| finding | the bytes at 789c4bd3 | state |
|---|---|---|
| B3 | The false sentence is gone. The parenthesis says "records door 4604 refused #265 on B1 and B2 and the second cut #266 on B3, B4 and B5 — each cured here". It then lists "the files that differ from the first cut's tip 515f988b, from git diff --name-only at the generator's run": six paths. `git diff --name-only 515f988b HEAD` gives the same six (all but DOOR-4578.md). "re-checking each cut by message" states no act in advance | **CURED** |
| B4 | D26:99 now reads "the sentence was the morning note's alone, unlanded (the hand's line here first claimed the night note carried it too — it does not: records door 4604 B4)". That holds: the night note, unchanged since `7bd83e50`, has no such sentence | **CURED** |
| B5 | D26:88 reads "+20/−6, … +19/−6, … +73/−1 (numstat)", which equals `git diff --numstat b9c6381a^ b9c6381a`. The register's 4602 row reads "(the ledger +20/−18; the module +30/−16, by numstat)", which equals numstat of `62749fcc`. The new rows' per-file figures also equal numstat: 4596 (`437b09c6`, 7 files), 4597 (`8228aaf3`), 4598 (`360d67a9`), 4592 · second commit (`49b1f91d`) and 4595 · second commit (`b66c96e7`) | **CURED** |
| A13 | D26:99 reads "read the tree at #261's tip `a70a262a`". **The G-A14-f row still reads "records door 4578's A21 read the attribution against main at a70a262a, before #263"**, because the ledger is byte-identical to #266's. The coordinator's message says the row carries "#261's tip"; the bytes do not. Nothing in the landed record claims it does | half cured. Advisory, A19 |
| A14 | #265 and #266 are CLOSED, unmerged | cured |
| A15 | The handoff §6 heading reads "Cost by the 2026-09-26 register (every row of the register, the night's rows before this window and the rows dispatched after the stop included)". The parenthesis reads "computed … at the 06:07 IST correction, not at the note's writing." | cured. A snapshot residue is in A18 |
| A16 | D26:97 attributes its two quotations to "its cross-session message, not in any report" and to the founder's word "in the chat and in no report" | cured |

### S3. The message, sentence by sentence, at 789c4bd3

Every carried sentence holds against these bytes:
- the three extensions and their byte figures;
- the 4575 row (`:16`, inside the prefix);
- the classification (the handoff's line 1 `*Landed copy: 1 occurrence(s) …`, DOOR-4578's line 1 its title; 1 + 1 = 2);
- the two other modified files;
- the guard: 0 of 759 added lines carry the account name, over 7 paths;
- the digest paragraph;
- the ledger step's printed line, which is unchanged;
- the counts, equal to the block;
- "seven typed literals over six agents";
- the readings and the HEDGED-pin disposition;
- 0 product paths.

The new parenthesis holds as S2 says.

### S4. The docket's new lines (D26:100–106) and the changed ones (D26:88, 97, 99)

- **Shas and parents.** They resolve, and they are as stated:
  - `8228aaf3` on `df55890c` (5 files);
  - `437b09c6` on `df55890c` (7 files);
  - `360d67a9` on `df55890c` (3 files);
  - `49b1f91d` on `d6008485` (worker.py +2/−0, test_worker_seams.py +29/−3);
  - `b66c96e7` on `b9c6381a` (3 files);
  - `0f9182a5` on `97bd7622` (the ledger only, +1/−1);
  - `b209147a` (#266).
- **Dispatch times.** Each is the first line of each transcript (UTC + 5:30), and each holds: 4609 06:11:00; 4599 and 4600 06:14:18; 4610 06:14:42. D26:105 says door 4611 is "to be briefed", and its transcript begins at 06:21:50, after the cut.
- **Quotations.** I checked them as before against the reports under `S/doors/` and `S/makers/`. All are found, with a join or a case difference at most:
  - doors 4606 (2), 4603 (3), 4589 (1), 4590 (1) and 4608 (4);
  - makers 4597 (3), 4592 (1) and 4598 (4). Maker 4598's first quotation begins "the bundle's", where the report's line 19 has "The bundle's".
  - my own B3, B4, B5, A13, A14, A15 and A16 (7), in D26:106.
  - **Four of D26:100's quotations of door 4607 are not in its report.** That is A17.
- **D26:106** reports my second refusal: three grounds and four advisories, "B1, B2 and A1–A12 cured". Its copied fragments match my report.

### S5. The walls

- `SEALED` ∩ the 7 paths = ∅, and no walled path is in the diff.
- `non_fictional_pii` over the 759 added lines gives `[]`. Over the message it gives `['email']`, the `Co-Authored-By` no-reply address.
- The co-founder's first name appears 0 times in the added lines, the message and #267's title and body. The tree carries it once, at `MAKER-4580.md:148`, as the handoff now says.
- The ledger module: `OK`, rc 0 (`SPINE_TEST_WORKER=4604`).
- `git status --porcelain` printed 0 lines.

### BLOCKING at 789c4bd3

**None.**

### Advisory at 789c4bd3

- **A19. A13 stands for the ledger row.** G-A14-f's attribution still says door 4578's A21 "read the attribution against main at a70a262a". At that round main was `3978695a`, and `a70a262a` was #261's tip. D26:99 has the precise words and the row does not. It is one phrase in `ledger-part10.py`, for the next ledger step.
- **A17. Four of D26:100's quotations of door 4607 are not in its report. They are introduced as "copied:" with no hand-back attribution, which is the A1 class again.**
  - "A2: the words '(a rewritten head)' also appear when only an earlier event was rewritten and the chain re-derived". The report's A2 reads "\"(a rewritten head)\" is also said when only an earlier event was rewritten."
  - "A3: the in-tree verifier now raises `TypeError` where main returned a refusal, when the pin's seq is not an int". The report reads "The in-tree verifier can now raise where main refused, on a pin outside its own contract."
  - "A5: `test_third_party_verifier` leaves its own container when run alone". The report reads "leaves its container when run alone (measured)".
  - "A4 … the canonical, chain and coverage verdicts still print the raw seq … may be an owed unit". The report says "The same raw `e['seq']` interpolation remains in lines this unit did not touch: `RED [canonical]` … `RED [chain]` … `RED [coverage]`" and "it is an owed unit for the orchestrator to weigh".
  - The substance matches in all four. If these words are the door's hand-back message, the line should say so, as D26:58 and D26:71 now do.
- **A18. The handoff's §6 is a 06:07 IST snapshot, and the register landing beside it has moved on.**
  - The snapshot: 52 rows, 42 with a harness figure, 11,899,280 tokens. The parenthesis names that time.
  - At this tip the register has 64 rows, 57 with a harness figure summing 16,139,279, and 7 without. Rows the note lists as "in flight" (4596, 4597, 4604, 4606, 4607, 4608, 4598) are filled in the landed register.
  - The heading's "every row of the register" is true only of 06:07. A reader should take the register, not the note, for the landed total.

### Could not verify at 789c4bd3

- **Door 4607's hand-back message** (A17). My transcript reads were confined to first lines.
- **D26:102's account of the co-founder account's document.** This covers `THE-RECORD-AS-THE-SYSTEM-2026-09-26.md`, sha256 `5a5007b6…`, 88 lines, and door JP-11's verdict "by the offering session's account". The document sits outside the repository and outside this brief. I did not open it.
- **D26:103's "six agents were running"**, and the harness figures in the new register rows, including this door's own row: 238,393, 84, 16 min 14 s.

### Cost of this re-check

- **Tokens.** I give no figure; the harness's governs. My counter read about 14,671,000 at the start and about 14,637,000 at writing.
- **Tool uses.** About 12, by my own tally.
- **Wall time.** 06:21 IST (fetch) to the heading's clock read.
- **What I did not do.** No agents, no push, merge, comment or pull-request action, no `cd`.

SAFE
