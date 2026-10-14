*Saved verbatim by the orchestrating hand from maker 5103's round-6b SubagentHandback message (REG-1: the runs round 6b held — the dry run and a real run into tw8 exit 0 on the re-cut headers' pins, six row controls refusing; nothing moved; the package ready for the fresh door; the harness refuses sub-agent report writes); extracted by the hand from the agent's task output at 10:51 IST, 2026-10-14. Disclosure: the text below is the agent's own; nothing added or removed. Not carried.*

MAKER 5103, round 6b complete (resumed at 10:47 IST). The dry run and a real run into a fresh `tw8` both exit 0. All six row controls refuse with the window's own strings, and nothing moved. The pins are as they stood at the stop. I read the load before every heavy step; it never went above 6.08. No module was run. Nothing was pushed or fetched, no `gh` was used, nothing was written in H or W, and no container named 5103 exists. H's porcelain is 0 lines. REG-1's tip stays `74ecb4351`. **Branch sha pushed: none.** `<S>` = the scratchpad, `L` = `<S>/5103/land/`. Clock: 10:47:28 to 10:49:27 IST (`date`).

**Pins at the start, unchanged at close.**
- window `afcd0624155e5487`
- README-doors `498d6dfd29811aaf`
- carry-fixed `7ce8dfbaa684026a`
- message `c806ee7d44dbbc58`
- SUMS `db74ff0052099cbd`: 18 rows, recomputed from L, `bad []`
- real-run harness `dee6ea2a38e09556`
- All 11 rows in H still equal their pinned sha256 (`11 of 11`), checked before the runs.

**The two re-cut rows, before → after.** These are my own measures and match the hand's; the last lines are unchanged:
- `DOOR-REG1-banner-5131.md`: `b878cd299caf581e` → `b5d289d9e2eef7b6`, 149 lines, last line `REFUSED`.
- `DOOR-REG1-banner-r2-5131.md`: `d5402a14f11bec06` → `a0b6b8dbb497ebac`, 105 lines, last line `REFUSED`.
- Both: guard raw/net [], 0 SSH spellings, 0 account names.
- Heading lines are unchanged (B :116/:118 and :83/:85; A :121–:139 and :88–:96), and `quotes_5103.py` gives `72 quotations checked; failures []`.

**Dry run on sr2** (load 5.51; H_DRY = hstand; input `DOOR-REG1-banner-5199.md`; fill `r6-standin-025aa6b5c.txt`), `exit=0`:
- `J6 on the base: its 25 register headings once each; none of REG-1's 2 register headings; no entry 39`
- `migrations: 133, 0001-0133 contiguous; test_migrations asserts the merged corpus's ALWAYS 113 and RLS 65`
- `check_source: PASS, 14 bound files, required_ids 6, reviewed_base ac26388c`
- `carried: evidence/doors/reg-1-2026-10-14/DOOR-REG1-banner-5131.md  b5d289d9e2eef7b6  pii []`
- `carried: evidence/doors/reg-1-2026-10-14/DOOR-REG1-banner-r2-5131.md  a0b6b8dbb497ebac  pii []`
- `carried: evidence/doors/reg-1-2026-10-14/README.md  b4adf3f32b796c1f  pii []` (this is the README with the stand-in name filled in)
- 14 `carried:` lines in all, each `pii []`
- `staged: 24 paths = 10 branch-side + 14 carried records; no sealed path; the working tree equals the index`
- `DRY RUN — nothing written. Would insert 59 banner lines + 1 blank (+60 -0) at fix_plan.md line 19, directly under the Now anchor`
- `longest line 78 chars; no line opens with a number, a list marker, a heading or a quote; no @; person-data [] for the banner and the entry`
- `Would append 6 lines (+6 -0) to session/HANDOFF_LOG.md after its line 1633`
- `DRY RUN — every refusal passed and the merge, the resolution, the carry and their checks held in a temporary clone (deleted); <clone> was not written`

**Real run into a fresh `tw8`** (load 5.96). The harness differs from the window in 4 lines: the insteadOf refusal echoes instead, and H points at hstand. The push URL was GitHub's SSH form for the run only, removed before the commit. `exit=0`:
- `staged: 24 paths = 10 branch-side + 14 carried records; no sealed path; the working tree equals the index`
- `banner inserted directly under the Now anchor (59 lines, longest 78); the entry appended to the log`
- `fix_plan: +60 -0   log: +6 -0   (removed must be 0)`
- `residue: 26 lines (the staged branch-side files and carried records + fix_plan + log), as expected`
- `READY — gate: …`
- Committed as `ead8cc6d5ef7ce9e4ae92891479ed70445fccfac` (parent 025aa6b5c): `26 files changed, 2425 insertions(+), 12 deletions(-)`. Outside evidence: 12 files, +800 −12. Evidence: 14 files, +1625; that is round 6's +1623 plus the README's new paragraph.
- `branch-side files compared: 10; same blob as 4bb4fff91: 10`.
- The carried copies in the commit hash to `b5d289d9e2eef7b6` and `a0b6b8dbb497ebac`.
- tw8 porcelain after the commit: 0 lines.

**Row controls on the 6b pins** (one per call, `L/controls6b/`; load 4.96 to 6.03 before each). Last line of each, verbatim:
- **c4a** (one byte added to `DOOR-REG1-banner-5131.md` in an H_DRY copy): `REFUSE: exchange/session-2026-10-11-claude/DOOR-REG1-banner-5131.md in the hand's checkout is not the pinned bytes`
- **c4b** (one byte added to `DOOR-REG1-banner-r2-5131.md`): `REFUSE: exchange/session-2026-10-11-claude/DOOR-REG1-banner-r2-5131.md in the hand's checkout is not the pinned bytes`
- **c5** (window copy with DOOR-REG1-b-5108's row pinned `REFUSED`, `3eb02d968c832022`): `REFUSE: exchange/session-2026-10-11-claude/DOOR-REG1-b-5108.md does not end with its pinned last line`
- **c5-r2** (window copy with r2-5131's row pinned `SAFE`, `4f88f385406bc4ee`): `REFUSE: exchange/session-2026-10-11-claude/DOOR-REG1-banner-r2-5131.md does not end with its pinned last line`
- **old-sha** (window copy with r1-5131's row at its pre-re-cut sha `b878cd299caf581e…`, `6cd3c74eeabc6580`): `REFUSE: exchange/session-2026-10-11-claude/DOOR-REG1-banner-5131.md in the hand's checkout is not the pinned bytes`
- **c5b** (`BANNER_DOOR` = r2-5131, real H): `REFUSE: the report does not end SAFE: exchange/session-2026-10-11-claude/DOOR-REG1-banner-r2-5131.md`
- Each control window differs from the 6b window only in its stated lines (2 each).
- sr2's porcelain was 0 lines afterwards, and no `dry.*` directories were left.

**What carries over from round 6 (stated in the partial report).**
- The other 15 of the 21 controls ran on round 6's final pins (window `a6832c3eb814921e`). The 6b window differs from that one only in `PIN_README_DOORS` and the two 5131 rows' sha256, which those 15 controls do not exercise.
- check_landing (exit 0), the trailers parse, the guard over the five texts and the re-freeze list were all on the same message `c806ee7d44dbbc58`, unchanged in 6b. The README-doors guard after the 6b edit is `[]`.

**Scratch added this turn:** `tw8`, `controls6b/h-dry-r1`, `controls6b/h-dry-r2`, and the run captures `runs/r6b-*`.

**Revert.** Nothing is in git. To return to round 6's final pins, copy `L/*.r6.*` over the live names, plus `harness/free-tree-window-reg1.realrun.r6.sh`.

The package is ready for the fresh door, door 5134. Its report goes in as `BANNER_DOOR=exchange/session-2026-10-11-claude/DOOR-REG1-banner-5134.md`; the by-name guard admits it, and the banner wraps clean at 78 for that name.
