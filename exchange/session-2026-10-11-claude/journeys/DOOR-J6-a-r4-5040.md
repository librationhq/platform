*Saved verbatim by the orchestrating hand from door 5040's round-4 SubagentHandback message (DOOR-J6-a round 4: the ordinary door over J6's re-cut `claude/j6-recut-4956`, `a947eb415..7cd8223d3`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 13:05 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5040, round 4: the ordinary door over J6's re-cut (`claude/j6-recut-4956`, delta `a947eb415..7cd8223d3`)

Worker 5040, report-only. I built none of J6 or EM-1. I made no edit, commit, push or fetch in W or any other repository, and ran no `gh`. Clock (`date`, IST): started Mon Oct 12 12:34:21, finished 13:03:49.

**Verdict: SAFE, no blocking finding.**
- **The re-cut is faithful.** 22 of the 24 picks change exactly the lines their originals changed. The other two differ only as the maker states: a docstring, and the two registers.
- **Round 4 changes words, not behaviour.** `release.py` changes only in strings, and the panel still shows one DRAFT mark per row.
- **Every named module is green, with 0 failures.** `test_overlay_release` passes all 31 now that PII-1 is beneath. vitest is 381 of 381.
- **Three small advisories:** the note's reason for one commit's "third pin" is wrong; the Ledger's "Case opened" time is the fold time; no witness renders an overlay row and a handoff task together.

## Opening (measured)

**W, at 12:34:21 and 13:03:38.**
- HEAD: `7cd8223d31d79b4d75ba474e6c866327b8369ed1` both times.
- `git status --porcelain | wc -l`: `0` both times.
- `--ignored`: `!! web/node_modules/` only (the maker's install).

**Ancestry.**
- `a947eb415` is an ancestor of the tip (exit 0), and PII-1's `f05c1bc6b` is an ancestor of `a947eb415` (exit 0).
- `rev-list --count`: 36 commits from `a947eb415` to the tip, 24 to `dee1fc7f0`, then 12 more to the tip.

**Containers.**
- `docker ps -a --format '{{.Names}}' | grep -c 5040`: `0` at the start and at the close.
- `test_stale_clock` leaked my own `spine-intake-test-pg-5040`. I removed it by name with `docker rm -f -v` (exit 0) and recounted `0`.

**Exports, under `<scratchpad>/5040/r4/`.**
- `git archive 7cd8223d3` with `:!sheets :!exchange/founder-lane :!exchange/sealed-lane :!*DOSSIER* :!crucible/ANSWERS* :!*.env :!.env`. The tar listing holds 0 walled names.
- I extracted it three times: a pristine copy for module runs, a working copy for sabotages, and an indexed copy.
- **The indexed copy:** `git init` and `git add -A` in my scratch only, never committed. It has 1768 files in its index, the same as the archive, and 0 walled paths.
- The final `diff -r -q -x node_modules` between the working and pristine copies exited 0.
- All of `r4/` (exports, `node_modules`, scripts, logs) is deleted (`ls` → "No such file or directory").

**Walls.** I opened no walled path. I name `sheets/HOLDS_LANE_SENTENCES_FOR_RATIFICATION.md` only because `Holds.tsx:89-92` names it, and I did not open it.

**Disclosures.**
1. **Rounds 2 and 3.** In round 2 I ran `test_fictional_register` on W itself. That test reads the bytes of every tracked file, so its process read the walled trees. Nothing from them was printed (the output was `Ran 13 tests` / `OK`), but it was not an "indexed copy". This round ran it from the indexed copy, which has no walled path.
2. **vitest ran in my export,** not in W.
3. **Two TSX sabotages the brief did not name** (item 3). Both are cheap, both were restored, and each restore was checked with `cmp` (exit 0).

## 1. The re-cut, mechanically

**The `-x` originals.** Each of the 24 new commits carries "(cherry picked from commit …)". All 24 map to the originals in the maker's table.

**Comparing each pick with its original.**
- I first compared whole diffs, with hunk line numbers and `index` lines dropped. Nine picks differed. Seven of them differ only in context lines and hunk placement, because EM-1's re-cut moved neighbouring lines.
- I then compared, file by file, the ordered lists of added lines and of removed lines: **22 picks are identical** to their originals.
- The two that differ are exactly the maker's two resolutions.

**(i) `96955d38b` ← `955afe89b`, `console_api.py`.**
- Exactly one added line and one removed line differ. That line is the docstring's old closing line: in the re-cut it is the end of EM-1's 5078-A6 paragraph ("…so none is added).") where it used to end with "…shapes it does not check." The other 7 added lines are identical: J6's dated ruling-246 paragraph, now after EM-1's paragraph.
- **No code byte differs.** I parsed the file at `a947eb415` and at `7cd8223d3` with every docstring stripped; the two syntax trees are identical (`True`). The whole branch's numstat for the file is 8/1.

**(ii) `5c3c09ba6` ← `4d211a9fa`, the registers.**
- `PROVISIONAL_SETTINGS.md`:
  - added lines go from 201 to 8;
  - the base file at `a947eb415` has 193 lines with sha256 prefix `04714312aae1a99a`, the same as main's `a2eed0dfb` and as the first 193 lines of J6's old `4d211a9fa` file;
  - the re-cut's first 193 lines `cmp`-equal the base (exit 0), and its lines from 194 onward `cmp`-equal the original's PS-104 section (exit 0).
- `CHECKER_CHANGES.md`:
  - the added lines are identical to the original's;
  - the file at `5c3c09ba6` begins with all 863 lines of the base byte for byte (`cmp` exit 0). Those lines include `## 32a`, `## 32b` and `## 32c` and EM-1's round-2 note, and J6's "## 32 (provisional)" follows them (14/0).

**Numstat.** `git diff --numstat a947eb415..dee1fc7f0` equals J6's `df4ffa791..ba6d5cdf7` on all 11 files, except `PROVISIONAL_SETTINGS.md` (12/0 here against 205/0 there).

## 2. My round-3 advisories at the tip

**A1 is cured (`7eb8e2191`).** The round-4 note and a new dated correction under PS-104 both read "**no handoff page**". Both name the waiting-card clock and the after-hours page lane as still reaching such a card, as on main. The round-3 lines are unedited.

**A2 is cured (`5c7dc650e`).** The note re-quotes both cut quotations with ellipses and names each cut tail.

**A4: the order the note gives is right, but its reason for one commit's wording is not.**
- The history, from the diffs:
  - base case 1 ("…says why there is no act"): the base text, then round 1, then round 4 (`61730e79e`);
  - base case 2 ("…OFFER ITS ACT"): the base text, then round 1, round 3 (`d7be4187`) and round 4 (`2ff3cdd56`).
- The note says both commit messages say "its third pin" because they count strings. That is true only of `61730e79e`, where the new text is base case 1's third string.
- For `2ff3cdd56`, "third pin" counts **re-pins**. The new text is base case 2's fourth string and its third re-pin, so the message already agrees with the note's list. See A1 below.

**A3 is answered (`2ff3cdd56`): both sentences now say "after this case opened", and that names the clock that runs.**
- **Both sentences.** S1 reads `From ${minutes} minutes after this case opened, …`, and the young-card 409 ends "`{UNRENDERED_MINUTES} minutes after this case opened.`".
- **The clock that runs** is `cards.created_at + N` (`web_unrendered`).
- **"Case opened"** is his Ledger word for `report.received` (`lexicon.ts:292`). Intake inserts the card and the report, and stages `report.received`, inside one transaction (`intake.py:145-175`). So all three carry the same `now()`, and on the queued path all three happen at the drain.
- **One gap in precision** is advisory A2 below: the Ledger shows the fold's time for that row.

## 3. Round 4's product delta, read whole

**`release.py` (+23 −11): only the strings change.**
- With every string literal and f-string blanked, the file's syntax tree at `dee1fc7f0` and at the tip is identical (`True`). The interpolated expressions are identical too.
- So the conditions, their order and the reasons are unchanged.
- `console_api.py` turns every `ValueError` into `409` with `str(exc)`, so the status is unchanged.
- The four new sentences of the other-channel 409 measure 16, 17, 20 and 18 words. The young-card 409's two sentences measure 20 and 19.
- Every test substring that reads these refusals still matches: "rendered deflection", "holds no report", "another channel", "may still do so" and the `' UTC'` moment.

**`Holds.tsx` (+35 −6).**
- `WEB_REACH`'s third sentence, S1 and S3 change words only; the branch structure is unchanged.
- `TaskRow`'s kicker becomes "escalation · the handoff is unconfirmed past its clock" only when `t.kind === 'handoff_unconfirmed'`, and only that kind adds `<p className="exportnote">DRAFT, not locked</p>`. Every other kind keeps "escalation · the clock noticed silence".
- Context: that kicker is one of the build-authored sentences the file's header lists for his hand. The incumbent text is kept for every other kind, and the new one carries the DRAFT mark.
- No line carrying ⚑ or ⌁ is added or removed anywhere in the unit (`grep -c` → 0).

**One mark per row.**
- The panel renders the mark at exactly two sites: `OverlayRow` (`Holds.tsx:514`, under `attemptable || renderedLate || !releasable`) and `TaskRow` (`:706`, `handoff_unconfirmed` only). So every row carries at most one mark, including EM-1's texted rows, whose `smsOnly` makes them `attemptable`.
- My two sabotages, in the export:
  - **Mark on every task row** → J6-H8 `AssertionError: expected [ <p class="exportnote"></p>, …(1) ] to have a length of 1 but got 2` (`1 failed | 40 passed (41)`).
  - **`attemptable` dropped from the overlay mark** → EM-1's H-2 and J6-H2 both fail with `expected [] to have a length of 1 but got +0` (`2 failed | 39 passed (41)`).

**The witnesses (`test_overlay_release.py` +104, `Holds.test.tsx` +53 −7).**
- My AST count (same definitions as rounds 2 and 3): test methods and helpers 29/23 → **31/24**; assertion calls in test methods 269 → **283**; TSX statements 105 → **110**; `it(` lines 34 → **35**.
- No def removed; no Python call lost.
- The TSX side loses 6 statements and gains 11. The 6 are the re-pins: base case 1, base case 2, J6-H1, H3, H5 and H7.
- My lists are line-for-line equal to the round-4 note's Python and TSX blocks.
- W-J6-15 logs in the second seat with the fixture operator's sandbox password literal. It is an established fictional fixture value, used by ten other test modules.

## 4. The register and the note (`7cd8223d3`)

**Append-only.** `git diff --numstat a947eb415..7cd8223d3`: `CHECKER_CHANGES.md` 328/0, `PROVISIONAL_SETTINGS.md` 14/0.

**Quotations.** Each of these finds exactly one match (`grep -c -F` → 1) in the saved report it cites:
- mine: "**Verdict: SAFE.** There are no blocking findings." (last line `SAFE`);
- 5041's: "**None.** Round 3 removes no def and no assertion call.";
- 5042's: "No blocking finding; the verdict is SAFE, with eight advisories.";
- 5078's A2: "When J6 re-cuts onto EM-1, align it" (`DOOR-EM1-design-r2-5078.md:146`).

**Reds.** Each red the note quotes appears in its commit's message: `84ba657bf` (σK, σA2, σS), `c07c7cf09`, `299e680b7`, `61730e79e`, `2cb2a5e7c` (`62 not less than or equal to 20 : report-less`), `2ff3cdd56` and `86ad98b71`.

**Revert order.** The note's 12 round-4 shas, followed by its 24 picks, equal `git log --format=%h dee1fc7f0..7cd8223d3` and then `a947eb415..dee1fc7f0`, newest first, character for character.

## 5. Modules and checks

Every module ran once, one per shell call, with `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5040`, from the pristine export unless marked "indexed copy".

| Check | Result |
|---|---|
| `test_overlay_release` | `Ran 31 tests in 804.802s` / `OK` (I4b now passes on a PII-1 base) |
| `test_governed_handoff` | `Ran 91 tests in 631.817s` / `OK` |
| `test_deflection_channel` | `Ran 12 tests in 17.420s` / `OK` |
| `test_stale_clock` | `Ran 21 tests in 17.465s` / `OK`; leaked container removed by name |
| `test_human_act_actor` | `Ran 10 tests in 17.265s` / `OK` |
| `test_journey_1_member_reports` | `Ran 1 test in 21.265s` / `OK` |
| `test_console` | `Ran 54 tests in 17.125s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 36.195s` / `OK` |
| `test_fictional_register` (indexed copy) | `Ran 13 tests in 12.570s` / `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 17.781s` / `OK` |
| `test_stranger` (indexed copy) | `Ran 34 tests in 5.153s` / `OK` |
| `npm ci`, then `npm test`, in the export's `web/` | exit 0; `Test Files  11 passed (11)`, `Tests  381 passed (381)`; H-1, H-2 and J6-H1 to J6-H8 each ✓ |
| `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` | `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0 |
| main's `non_fictional_pii` (byte-equal to the tip's `pii.py`), one `git diff --no-renames --text -U0 a947eb415..7cd8223d3 -- <path>` per path | 11 paths, 1861 added lines (equal to the numstat total); per line `[]` and per file `[]` on every path |

## BLOCKING

**None.**

## Advisory

- **A1. The note's reason for one commit's "third pin" is wrong (records, P3).**
  - The note says both the A3 and A5 commit messages call their re-pin "its third pin" because they count strings.
  - `2ff3cdd56`'s "its third pin", for base case 2, counts re-pins: the new text is that case's third re-pin and fourth string, matching the note's own list.
  - Only `61730e79e`'s "third pin" (base case 1, third string) counts strings.
  - The order the note lists is correct.
- **A2. The Ledger shows "Case opened" at the fold's time, not the case's (P3).**
  - The act's zero, the report's `received_at` and the staged `report.received` share one intake transaction's `now()`.
  - But the Ledger's row for that event shows `recorded_at`, "the fold transaction's timestamp" (`ledger.py`'s own note), which trails by however long the fold takes.
  - An operator who adds N minutes to the Ledger's "Case opened" time can find the act open slightly earlier than that sum.
  - The error favours the person, and the 409 states the exact UTC moment. I did not measure the fold delay.
- **A3. No witness renders an overlay row and a `handoff_unconfirmed` task together (P3).**
  - J6-H8's fixture has no live overlay, so its "one mark" is per panel.
  - By reading, a card with both shows two marks, one per row, which is the intended reading. No case pins that composition.

## Could not verify

- **CI's interpreter.** CI pins Python 3.12; I ran 3.14.3 locally.
- **vitest in W.** I ran it in my export of the tip, not in W.
- **The round-4 witness sabotages** (σK, σA2 and σS, and the two TSX pin reds) were not re-driven by me. I read the reds in the commit messages and the note. The bypass reading is door 5041's lane.
- **The Ledger's fold delay** (A2) was not measured.
- **Rendering.** Nothing was rendered in a browser.
- **Pre-M5a cards.** Whether any non-test database holds one.
- **The wording judgment** under ruling 147 is door 5042's.

SAFE
