*Saved verbatim by the orchestrating hand from worker 5063's round-2 SubagentHandback message (DOOR-APPEALS-a round 2, the ordinary door over appeals round 4, d099d4a21..127cf5edf on claude/appeals-4976; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:12 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5063, round 2: ordinary door over round 4 of the appeals unit (`d099d4a21..127cf5edf`, branch `claude/appeals-4976`)

Worker 5063, report-only. I built none of this. I wrote nothing in W, H or any repository, fetched nothing, pushed nothing and ran no gate. Times are IST from `date`: I started at 05:42:36 (your message said "past 05:45"; the clock read 05:42) and finished at 06:08:56 on Mon Oct 12 2026.

**Verdict: SAFE. No blocking finding.** Both of my round-3 blocking findings are cured as charged, and every sabotage in my table turns red. I carry four advisories. The one that matters most is A1: an emergency contest that gets queued in a flood still leaves a hold nobody is paged about. Queued emergency reports already do the same.

## Measured opening and close

- **W's HEAD:** `127cf5edfa2507702eb727ee0ca843d04b5ed1bd` on `claude/appeals-4976` at 05:42:36 and at 06:08:56. That equals the maker's long sha.
- **W's porcelain:** `status --porcelain --ignored` printed 0 lines at the start and 0 at the close.
- **Containers:** `grep -c 5063` gave 0 at the start and 0 at the close. Nine other workers' containers were present (…-5056, -5021, -5079, -5029, -5041, -5025, -5040, -1019, -732). I touched none. My own container was gone at the close; I had nothing to remove.
- **Scratch:** `/private/tmp/claude-501/5063` was absent at the start and deleted at the close (`ls`: "No such file or directory").
- **The export:**
  - `git archive 127cf5edf` with the walled pathspecs excluded gave 0 walled names and 1,759 files.
  - `shasum -c` against the opening manifest after every sabotage: 0 non-OK files and 0 `__pycache__` directories.
  - Every restore was `git show 127cf5edf:<path>`, and `cmp` gave rc=0 each time.
  - For one attribution I also exported `packages db` at `fcc922db1` and at its parent `a4e61bb6f` (A2).
- **Disclosures:**
  - `npm ci` downloaded the locked packages from the registry.
  - Drive scripts ran as `python3 -P -E -B` from a separate scratch directory.
  - No search printed a walled line, and no credential was printed.

## Mandate, item by item

**0. The delta.**
- `rev-list --count d099d4a21..127cf5edf` gives 9.
- Each commit's `diff --numstat` equals the report row for row. For example, `642912203` is appeal.py 95/48, damper.py 12/8, test_appeals 124/1, and `94e80454c` is 0129 14/0, damper.py 5/2, test_damper 25/0.
- The unit: `25 files changed, 2522 insertions(+), 92 deletions(-)`. Round 4: 10 files, 471/76. Walled paths: 0.
- `git diff --stat d099d4a21 127cf5edf` over the 14 bound files and `tools/stranger_sources.json` printed nothing, so no bound file moved.
- `check_source(root=export)` under `python3 -I` returned without refusal. test_stranger: 34 OK.

**1. B1.** Driven through `TestClient(app)` on a fresh 5063 database at the real `ADMISSION {20, 60 s}` and `BURST {2, 60 s}`.
- **30 identical alarms from one receipt, with room in the window:**
  - `{(200,'appealed',True): 30}`, 1 distinct appeal id.
  - Deltas (cards, appeals, staging, overflow): `(0, 1, 2, 0)`.
  - One content key under the namespace `appeal:<report id>`, with seen_count 30.
- **200 varied alarms from one receipt on a window filled by 20 admitted reports:**
  - `{(200,'queued',True): 200}`, so every reply keeps the redirect. Delta `(0, 0, 0, 200)`.
  - A wrong-token alarm on that full window gives 404, byte-equal to the read's refusal, and queues nothing (delta unchanged).
  - The 200 queued anchored rows carry the plaintext token 0 times and its sha256 200 times.
  - Drained, they gave 200 appeals, all `tripwire_lexicon`, from 1 identity, and the card was `engaged`. See A3 on the varied half.
- **Sabotages,** each against the named witness:
  - S-a/M1 (`window_counts` skips the appeal count) is RED: 2 failures, APPEALS_ALONE and FORTY_AT_ONCE ("Lists differ").
  - M2 (the per-channel lock key made unique per call) is RED in FORTY_AT_ONCE.
  - M3 (`_validate` skipped when anchored) is RED: `(200, …) != (422, {'detail': 'Invalid report input.'})`.
  - Round 3's form (content leg for un-anchored appeals only) is RED: `30 != 1`.
  - Anchored alarms ungated (`if True:`) is RED in the varied-alarms witness.
  - S3′ in round 4's form (`_same_words(cur, tenant_id, key)` for every contest) is RED: "Tuples differ", the card lands elsewhere. The per-anchor namespace isolates as well: a query-only crossing never reaches a count of 2.

**2. A9, the index in 0129.**
- With the index line removed, the plan test is RED: `'Seq Scan on appeals' unexpectedly found … (cost=0.00..67.00)`. Restored, it is GREEN.
- Printed at flood scale (2,000 old appeals): `Index Only Scan using appeals_by_clock on appeals (cost=0.28..6.05)`. `pg_indexes` on `spine.appeals` lists only `appeals_pkey` and `appeals_by_clock`.
- **Is it right to put it in that 0129? Yes, on balance.**
  - That 0129 is unlanded, outside the immutable 0001–0128, so editing it is lawful.
  - The unit keeps one provisional number. Local refs: 27 carry an `0129_*` and 1 carries an `0130_*`. A separate migration would have added a second number to renumber at landing, and a collision with that ref's 0130.
- **What the renumbering list gains: nothing.** It is still one entry for this unit.
- The cost is that the file name speaks only of the token. The header states the index and its reason.
- Databases built on round 3's 0129 lack the index. Only test databases, rebuilt each run, carry it; no landed one does.

**3. B2.**
- **The page (jsdom):**
  - The new witness passes inside the full suite.
  - The contest branch disabled turns it RED: "Unable to find role="heading" and name "If someone may be in danger, call 911 now"".
  - The `reportId` set to null turns it RED: "expected [ … ] to include '/api/reports/r-1/deflection-rendered'".
- **The server (the D4 shape):**
  - A contest alarm on a live web card gives `appealed`, redirect True, and the card goes `engaged`. A sweep then gives episodes `[]` and pages `[]`.
  - The render returns `200 {"sealed":true,"already_sealed":false}` and the card goes `contact_attempted`. The next sweep gives `[('waiting_proof', None, 'callback_stage')]`.
  - So pass 1 takes it. The queued case is A1.

**4. M7d, M11, A7/A8, A10/A11 and the words.**
- **M7d:** a year-long cookie turns it RED: "expected 'receipt=<redacted>' to be ''".
- **M11:** a queued priority forced to `"normal"` turns it RED: `('normal', False) != ('tripwire_lexicon', True)`.
- **A8:** the drain passing no provenance turns it RED (`KeyError: 'provenance'`). A direct appeal's `appeal.opened` seals `provenance` with keys `chain, source, time` = `member_web`/`direct` (driven); see A4.
- **The corrections** are appended only (19/0 and 34/0):
  - the re-admit ceiling;
  - pass 1d covering the bare card only;
  - the round-3 long sha `d099d4a21b5dea6a82281ebbe9c123c3a1fb31ce`, which is correct;
  - the removed anchored leg, attributed to the wrong commit (A2).
- **The words:**
  - `quarantine_read.py` now says "one of two doors".
  - The test is renamed `test_THIRTY_identical_claims_are_THIRTY_appeals_on_ONE_card` with its body unchanged.
  - setUp's sentence is corrected.
  - The A12 comment sits beside the 422 mapping. It cites door 5064's measurement; I did not re-drive it.

**5. Modules.** Each ran once, in its own shell call, as `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5063 PYTHONPATH=W python3 -P -m unittest …`. Every one gave rc=0 and OK:

| module | Ran | wall (IST) |
|---|---|---|
| test_appeals | 28 | 05:59:12–06:00:35 |
| test_damper | 58 | 06:00:41–06:01:53 |
| test_intake | 17 | 06:01:59–06:02:28 |
| test_api | 23 | 06:02:36–06:03:56 |
| test_overlay_release | 11 | 06:04:09–06:05:00 |
| test_journey_1_member_reports | 1 | 06:05:06–06:05:48 |
| test_suite_integrity | 6 | 06:05:54–06:06:38 |
| test_migrations | 10 | 06:06:44–06:06:45 |
| test_schema_immutability | 5 | 06:06:50–06:07:20 |
| test_stranger | 34 | 06:07:26–06:07:33 |

- **Totals:** 10 modules and 193 tests. The counts equal the maker's for the nine it lists.
- **Web, in the export:** `npm ci` rc=0, then `npm test` rc=0 with **12 files, 373 passed**.
- **The map:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, rc=0.
- **Person-data:** `non_fictional_pii` gives 0 line hits and `joined []`, over 471 added lines in round 4 and 2,522 in the unit.
- **No token printed:** the only 43-character runs in my logs are test names and the test's own `fictional-…` constant.
- **Containers and export:** 0 containers at the close, and the export was deleted.

## BLOCKING

**None.**

## Advisory

- **A1. An emergency contest queued in a flood still leaves a hold that nobody discovers or pages. B2's cure does not reach that path.**
  - Driven on a window filled by 20 reports:
    - The contest alarm is `queued` with redirect True, and the card is still `none`.
    - The render call the page then makes answers `409 "no live deflection on this card — sealing it would be a false event"`.
    - The drain engages the card. Two sweeps then give episodes `[]` and pages `[]`.
  - The same shape for a queued emergency **report**, the report path on main, also ends `engaged` with `[]` and `[]`. So this matches what main already does, not a regression.
  - By reading only, J6's unlanded pass 1c (ruling 246, `claude/j6-held-card-4956`) names "a queued report", and its predicate would take this card.
  - For a queued contest the page renders `Deflection` with `queued={false}`, which tells her it "continues on the normal path".
  - The correction entry's sentence ("the render's seal is what moves the card to `contact_attempted`") is true for an admitted contest only.
- **A2. The record names the wrong commit for B1's regression.**
  - Measured: 30 identical anchored alarms give 1 row at `a4e61bb6f` and 30 rows at `fcc922db1`.
  - The correction entry and `appeal.py:80-82` both name `3c0e5dcb1`, following door 5064's attribution. My round-3 report named `fcc922db1`.
- **A3. Varied alarms from one receipt still each become a permanent row once drained.**
  - Driven: 200 varied alarms drained into 200 appeals from 1 identity.
  - The rate is bounded by the cap. But canon's "a burst from one identity collapses to one reviewable item" yields here to B4's reading ("never held behind a quieter appeal").
  - One receipt can occupy the whole `member_web` cap. Anonymous varied emergency reports can already do the same.
  - Worth naming beside batch item 39.
- **A4. Provenance on the direct path is unwitnessed.**
  - Only the queued path's `appeal.opened` provenance is asserted (`test_appeals.py:339-340`).
  - The behaviour is present, as driven, but removing it on the direct path would turn nothing red.

## Could not verify

- **CI's oracle:** I ran Python 3.14 only, never CI's 3.12, and neither the full oracle nor the shards.
- **A real browser:** the page was driven in jsdom only.
- **J6's pass 1c on A1's card:** by reading only; that work is unlanded.
- **A12's 500 on main:** not re-driven by me.
- **test_governed_handoff:** not re-run this round. It is not on the brief, and `triage/handoff.py` is not in round 4's file list.
- **Other modules:** journeys 4 and 5 and test_fictional_register were not run.
- **The maker's own reds at each pre-cure commit:** not re-run. I sabotaged at the tip instead.
- **Door 5064's parallel reading:** not observed. No tracked or ignored byte of W changed.

SAFE
