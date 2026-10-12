*Saved verbatim by the orchestrating hand from door 5063's round-5 SubagentHandback message (DOOR-APPEALS-a round 5: the ordinary door over the appeals' round 6, `3a45ca946..39f4e7ac6` on `claude/appeals-recut-4976`; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:48 IST, 2026-10-13. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5063, round 5: ordinary door over the appeals' round 6 (`3a45ca946..39f4e7ac6`, branch `claude/appeals-recut-4976`)

Worker 5063, report-only. I built none of this. I edited, committed, pushed and fetched nothing, ran no `gh` and no gate, and touched neither H nor another worker's container. All writes went under `<scratchpad>/5063/r5/`. Times are IST from `date`: I started at 02:16:33 and closed at 02:46:05 on Tue Oct 13 2026.

**Verdict: SAFE. No blocking finding.**
- My round-4 A2 is cured in behaviour: on a campus that is not fictional, nothing drafted leaves the system.
- A3 to A6 and door 5064's A1 to A4 are cured. Each new witness turns red under its sabotage.
- I sign journey 1's re-bound bytes. My round-4 signature over journey 5 stands, because journey 5 did not move.
- My advisories are records-and-wording only.

## Measured opening and close

- **W:** HEAD `39f4e7ac6ecae99ede298b459f1b709c9d3cd8f5` on `claude/appeals-recut-4976` at 02:16:33 and at 02:46:05. `status --porcelain --ignored` printed 0 lines at both times.
- **The delta:** `3a45ca946` is an ancestor. `rev-list --count` gives 12. `diff --shortstat` gives `7 files changed, 268 insertions(+), 22 deletions(-)`. Walled paths: 0.
- **Per commit:** each commit's numstat equals the maker's table row for row.
- **Trailers** (a note, not a finding): the first eleven carry `…session_0156dvruAeechNVNWiviCYqm`, and `39f4e7ac6` carries `…session_01Chhd87BjKWtsAk8BrQpneN`.
- **Containers named 5063:** 0 at the start and 0 at the close. I removed my own after the runs.
- **The export and the indexed copy:**
  - `git archive 39f4e7ac6` excluding `sheets`, both lanes, `*DOSSIER*`, `crucible/ANSWERS*` and `.env`: 0 walled names, 1,780 files.
  - The manifest at the close shows 0 non-OK files and 0 `__pycache__` directories.
  - Every sabotage was restored from `git show 39f4e7ac6:<path>`, and `cmp` gave rc=0 each time.
  - The indexed copy (`git init` plus `add -A`, 1,780 entries) served the three ls-files modules.
- **Close:** the export, the indexed copy and the tar are deleted. The logs stay in `s/`.
- **Disclosures:**
  - `npm ci` downloaded the locked packages from the registry.
  - The ls-files modules and `test_readability_floor` ran while `test_governed_handoff` was running. None of them starts a database container.
  - No search printed a walled line, and no credential was printed.

## Mandate, item by item

**1. My A2: the real campus (`071204109`).** Driven through `TestClient(app)` on a fresh 5063 database, on a campus with `synthetic = false` (`drive.py`):

| case | status | keys carrying a value | words / mark / receipt | any drafted text in the reply |
|---|---|---|---|---|
| calm un-anchored | 200 | appeal_id, card_id, disposition | None / None / none | none |
| same identity again (collapse) | 200 | appeal_id, card_id, disposition | None / None / none | none |
| alarm un-anchored | 200 | appeal_id, card_id, disposition, emergency_redirect | None / None / none | none |
| queued un-anchored (cap 1) | 200 | disposition | None / None / none | none |
| control, fictional campus | 200 | + mark, receipt, words | HELD/UNHELD, the mark, a receipt | yes |

- The alarm still holds its card (`engaged`), and its reply keeps `emergency_redirect`.
- The record is kept: 2 appeals and 2 `appeal.opened` seals. There are 0 `appeal.routed` seals, because this campus has no active seat.
- **What a member sees on a real campus:**
  - A report there is admitted with no receipt (MB-1). The page shows the contest form only when it holds a receipt (`ReportPage.tsx:259`), so no form appears.
  - An anchored contest with an insider-computed receipt gets the receipt door's 404.
  - Nothing drafted by the hand reaches her.
- **Is anything she is owed lost?** Nothing she had in Phase 1. Before the cure she would have got an unseated draft sentence, which SR-5 forbids, and that is the only thing removed. The appeal is still recorded and routed. This is a narrowing, which ruling 259(2) makes the hand's to take.
- **What stays unanswered on a real campus:** she has no receipt and no page, so "was I covered, and why not?" cannot be answered there. That is a Phase-2 real-campus question, for the real member door and the sentences ruling 263 has him seat. Phase 1 has no real campus before activation.
- **Witness bite:**
  - words always sent: RED `('appealed', 'You said this was wrong. A named human holds that.', None) != ('appealed', None, None)`;
  - a receipt minted regardless of the flag: RED "a campus that is not fictional was handed a receipt".

**2. My A3 to A6, as cured.**
- **A3** (`beed4aca6`): `disposition_read.py:71` now names "her receipt", with the old words and the date beside it. Its new sentence, "no page offers a late contest (`/r/{receipt}` carries no form…)", is true of the tip, and stays true until round 7.
- **A4** (`ba8bcd52a`): the fixture now has `"via": "receipt"`, `tripwire` (with `TRIPWIRE_VERSION` imported) and a fictional `provenance`. That is data only: 44 → 44 sites by AST, and the module passes 10 of 10.
- **A5** (`e037cbafd`): journey 1 now has exactly four assertions that touch a receipt value, and all four are `assertTrue` or `assertFalse` (`:632`, `:809`, `:1013`, `:1067`).
  - The reply-dict equality no longer includes `"receipt"`.
  - Three `assertFalse(<receipt> in <page>)` checks run before the page equalities.
  - Both loops no longer list the receipt.
  - **The bite, reproduced:** I wrote her receipt into her page as an HTML comment (`report_read`). Journey 1 is RED at `AssertionError: True is not false : her receipt page carries her receipt`.
  - My log of that run holds 0 runs of 43 receipt characters and 0 `<!--`. Its only runs of 40 or more characters are the test name (55, ×3), separator lines (70, ×2) and one path segment (90).
- **A6** (`3fc069e34`): a dated, appended line points the citation at `DOOR-APPEALS-a-over-round3-5063-RESTORED.md`, whose last line reads `REFUSED`.

**3. Door 5064's A1 to A4, from the ordinary vantage.**
- **Whole pages:** the four-answers witness (all four subtests) and the nobody-holds-it witness now compare each page through `_whole`: receipt absent first, then the bytes against `_page_html`, then the full `_page_headers` set.
  - K2 (a dated paragraph on the record-expired page): RED on the `record_expired` subtest.
  - K3 (a hidden appeal id on the unheld page): RED.
- **The appeal receipt's campus gate:** C2 (`appeal_said` ignores the flag) is RED `(200, …) != (404, …)`.
- **The queued anchored alarm's priority:** `range(23)` with the pin `["admitted"] * 20 + ["queued"] * 3`, and the drain's first row at `tripwire_lexicon`. C3 (forced to `"normal"`) is RED `'appeal_id' not found in {'priority': 'normal', …}`.
- **The alarm proved before it queues:** T9, with its flag toggled and restored in `finally`. C1b (the pre-queue `_proved` dropped) is RED `(200, b'{"disposition":"queued"…') != (404, …)`.

**4. Ruling 123, condition 1.**
- **What I read:** journey 1's delta (+19 −5, `e037cbafd` only) whole. Every change is the receipt check moved from printing forms to `assertFalse`/`assertTrue`, with the meaning unchanged.
- **Assertion sites (AST):** 119 → 123. One assertion's text changes (the dict without `"receipt"`, quoted before → after in the note), and four are added.
- **The file:** sha256 `8597d395d58490c6be068457269fbfb91e66746c0e3fb2e64edc6385b5c0ed0f`, 68,737 bytes.
- **The contract:** only journey 1 moves against round 5b's. All 14 bound files hash to their entries.
- **`check_source`** over the indexed tip: PASS. With round 5b's contract over the tip's bytes: `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`. Restored (`cmp` 0): PASS.
- **The module:** journey 1 passes, and the leak sabotage turns it red.

**I sign `packages/spine/tests/test_journey_1_member_reports.py`'s bytes at `8597d395d58490c6be068457269fbfb91e66746c0e3fb2e64edc6385b5c0ed0f` on this base (`db89321a7`, tip `39f4e7ac6`).**

Journey 5 is unchanged since `3a45ca946` (`diff --quiet` rc=0; sha256 `01591afc7dd4af6929c1535fca92eef0781a8c496b18ec9b4c17df0dd4ed9abb`), and it passes. My round-4 signature over it stands. As before, both hold on this base only.

**5. The record.**
- **Append-only:** `CHECKER_CHANGES.md` is +82/−0, and the tip's first 1,268 lines `cmp` equal to `3a45ca946`'s file.
- **Quotes** (`grep -F` gives 1 each in the saved reports):
  - my "**Verdict: SAFE. No blocking finding.**" and both signing sentences;
  - 5064's "**Verdict: SAFE, and RULING 123: NO.**";
  - my evidence line "outcome shown; reason sealed, not shown".
- **My condition:** carried. Under ruling 263 it now stands until round 7 seats the per-outcome sentences.
- **Reds and counts:** every red is listed. test_appeals 143 → 161 with 0 removed (re-derived by AST). Journey 1 119 → 123. test_human_act_actor 44 → 44.
- **The re-binding:** the refusal at 14:08:15, then OK at 14:08:31. I reproduced the mechanism, not the clock.
- **The post-resume correction is true:** the diff adds one `T9 = …` line and no `T8 = …` line.
- **The revert order:** the maker's list of 12 equals `rev-list` newest first. The register's own revert line does not include `39f4e7ac6` (A1).

**6. Modules,** one per call, `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5063 PYTHONPATH=<export> python3 -P -m unittest …`:

| module | result | wall (IST) |
|---|---|---|
| test_governed_handoff | Ran 91, OK (713.4 s) | 02:19:00–02:30:54 |
| test_fictional_register (indexed) | Ran 13, OK | 02:20:26–02:20:42 |
| test_stranger (indexed) | Ran 34, OK | 02:20:50–02:20:57 |
| test_capability_ledger (indexed) | Ran 3, FAILED (failures=1): the one extra element is "J-1.outsider: route `GET /api/reports/{report_id}` is not in the app's served routes" | 02:21:07–02:21:10 |
| test_readability_floor | Ran 4, OK | 02:21:18 |
| test_appeals | Ran 35, OK | 02:35:56–02:36:56 |
| test_member_door | Ran 6, OK | 02:37:01–02:37:27 |
| test_journey_1_member_reports | Ran 1, OK | 02:37:33–02:38:23 |
| test_journey_5_verifier_establishes | Ran 1, OK | 02:38:28–02:39:07 |
| test_human_act_actor | Ran 10, OK | 02:39:13–02:39:37 |
| test_deflection_channel | Ran 12, OK | 02:39:43–02:40:07 |
| test_disposition_preflight | Ran 6, OK | 02:40:12–02:40:39 |
| test_console | Ran 54, OK | 02:40:44–02:41:13 |
| test_api | Ran 23, OK | 02:41:18–02:42:07 |
| test_suite_integrity | Ran 6, OK | 02:42:12–02:42:58 |
| test_pii | Ran 18, OK | 02:43:36–02:44:18 |
| test_damper (whole) | Ran 58, OK | 02:44:27–02:45:36 |

- **Totals:** 17 modules and 375 tests. 16 modules OK, plus the ledger's one by-design refusal.
- **Web, in the export:** `npm ci` rc=0 ("added 167 packages"). `npm test` rc=0: **12 files, 377 passed**. `npm run build` rc=0, "built in 564ms". `node_modules` went with the export.
- **The map:** `archmap --check` printed "byte-equal to regeneration".
- **Person-data:** one `git diff --no-renames --text -U0` per path gives 7 paths and **268 added lines** (82 / 13 / 5 / 139 / 9 / 19 / 1), with 0 line hits and `joined []`.
- **Receipts printed:** 0 receipt-shaped strings across all 29 of my logs, including every sabotage run.

## BLOCKING

**None.**

## Advisory

- **A1. The register's round-6 revert line misses the post-resume correction.**
  - It lists `<this note's commit>` plus ten commits, and the correction section adds no revert line, so `39f4e7ac6` is missing. Reverting the note without it would leave a correction pointing at nothing.
  - The maker's report gives the full twelve, which equal `rev-list`. A dated line fixes it. Records only.
- **A2. test_appeals still has a narrow path to printing a receipt.**
  - Its `_shown`-based equalities (`:688`, `:834`, `:837`, `:1020`) print page text on failure with no absence check before them.
  - A receipt would print only if a page leaked one. `_whole` guards first wherever it is used, and journey 1 is fully guarded.
  - These are fictional test receipts under the test secret.
- **A3. The round-6 note's groupings are off by one in two places; the total is right.**
  - It says `_whole`'s "four checks" and the no-drafts reply's "three". By AST, `_whole` has 3 plus 2 checking calls, and the no-drafts reply has 4.
  - The total of 18 is right. Words only.
- **A4. On a real campus the anchored contest's 404 is MB-1's refused page, which carries the shell's "DRAFT, not locked" mark** (driven).
  - Those are MB-1's doored bytes, outside M4's draft list. Recorded for the hand's SR-5 reading; it is not this round's.
- **A5. D12's widening is not in the code yet.** It still reads "Anyone with this link can see this page, so keep it to yourself." Ruling 261 widens it at the weekly lock, so this is expected, and noted so it is not forgotten.

## Could not verify

- **CI's oracle:** I ran Python 3.14 only, never CI's 3.12, and neither the full oracle nor the shards (the never-line).
- **A real browser:** the web suite ran in jsdom only.
- **The maker's 14:08 clock readings:** not seen. The refusal and pass mechanism I reproduced myself.
- **The ls-files modules:** they saw a reduced tree, with the walled paths excluded and not counted by me.
- **Door 5064's round-5 read:** not observed. No byte of W changed.
- **Phase 2:** whether the founder means "was I covered" on a real campus for Phase 2 is his to say. I have reported it as outside Phase 1 (item 1).

SAFE
