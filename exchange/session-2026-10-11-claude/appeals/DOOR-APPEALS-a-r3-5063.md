*Saved verbatim by the orchestrating hand from worker 5063's round-3 SubagentHandback message (DOOR-APPEALS-a round 3, the ordinary door over the appeals' round 5a, 127cf5edf..f18b868ee; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:13 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5063, round 3: ordinary door over the appeals' round-5a delta (`127cf5edf..f18b868ee`, branch `claude/appeals-4976`)

Worker 5063, report-only. I built none of this. I wrote nothing in W, H or any repository, fetched nothing, pushed nothing and ran no gate. Times are IST from `date`: I started at 07:03:30 and finished at 07:10:47 on Mon Oct 12 2026.

**Verdict: SAFE. No blocking finding.** Every witness the round adds turns red under its sabotage and passes at the tip. The new sentences match what I drove in round 2. Item 7 below lists what a door must re-read after round 5b moves the contest onto MB-1's receipt route.

## Measured opening and close

- **W's HEAD:** `f18b868ee4e967118ba8455dd352a064e2c164a5` at 07:03:30 and at 07:10:47, as expected.
- **W's porcelain:** `status --porcelain --ignored` printed 0 lines at both times.
- **Containers named 5063:** 0 at the start and 0 at the close.
- **The export:**
  - `git archive f18b868ee` with the walled pathspecs excluded gave 0 walled names and 1,759 files.
  - `shasum -c` at the close against the opening manifest: 0 non-OK files and 0 `__pycache__` directories.
  - Each sabotage was restored with `git show f18b868ee:<path>`, and `cmp` gave rc=0.
  - `/private/tmp/claude-501/5063` was deleted (`ls`: "No such file or directory").
- **Disclosures:**
  - `npm ci` downloaded the locked packages from the registry.
  - No search printed a walled line.
  - No token was printed: there are 0 runs of 43 token characters in my logs.

## Mandate, item by item

**0. The delta.**
- `rev-list --count` gives 6, and the per-commit numstat equals the report:
  - `5d3c89f8b`: register 12/0, appeal.py 8/0, test 3/0;
  - `ce59cbac0`: 22/0;
  - `0e46f7632`: 23/0;
  - `c2f5cff5b`: damper.py 5/2;
  - `1bf83259b`: register 13/0, appeal.py 6/0, ReportPage.tsx 9/0;
  - `f18b868ee`: register 32/0.
- Round 5a totals `5 files changed, 133 insertions(+), 2 deletions(-)`. The unit totals 25 files, +2653/−92. Walled paths: 0.
- `git diff --stat 127cf5edf f18b868ee` over the 14 bound files plus `tools/stranger_sources.json` printed nothing, so no bound file moved.
- The round's only 2 deletions are `_open_queued_appeal`'s docstring. Every old word survives, with "~~un-anchored~~" struck in place.

**1. My A2 (`5d3c89f8b`).** All three corrections are additions only: 8/0 in appeal.py, 3/0 in the test, 12/0 in the register.
- `appeal.py` gains a dated "Corrected 2026-10-12 (door 5063's A2…)" paragraph after the throttle ceiling: `fcc922db1`, not `3c0e5dcb1`; 1 row at `a4e61bb6f`, 30 at `fcc922db1`.
- The witness gains a three-line comment saying the same.
- The register gains "a correction to the round-3 note's corrections", pointing back at the first correction.
- Its quote of my A2 ("1 row at `a4e61bb6f` and 30 rows at `fcc922db1`") is verbatim in `DOOR-APPEALS-a-r2-5063.md` (`grep -c` 1). This matches my own round-2 measurement.

**2. My A4 / 5064's A3 (`ce59cbac0`).** I re-drove both reds.
- `provenance=provenance` dropped from the calm anchored call (`appeal.py:428`): RED, `AssertionError: Tuples differ: (None, None) != ('member_web', 'direct')`.
- Dropped from the gated call (`:461-462`): the same RED.
- At the tip the module is green; see item 6.

**3. 5064's A1 (`0e46f7632`).**
- S3b (the scan's predicate `concerns->>'report_id' IS NOT DISTINCT FROM %s` replaced with `(%s::text IS NULL OR true)`, the per-report namespace kept) is RED: "Tuples differ … : Dana's repeated alarm was answered with another receipt's appeal". Both ids differ from Dana's. My output does not show that they are Ana's; door 5064 drove that.
- At the tip it passes (module run).
- It asserts exactly `(d2["appeal_id"], d2["card_id"]) == (d1["appeal_id"], dana["card_id"])`, which is Dana's own first appeal and her card. Before that it asserts `(d1.card, a.card) == (dana.card, ana.card)`.

**4. The sentences (`1bf83259b`).** Each matches the code as I drove it in round 2:
- **The render seal moves an admitted contest only.** I drove a queued contest's render: 409, "no live deflection…".
- **The drain engages the card and no sweep takes it.** I measured episodes `[]` and pages `[]` on two sweeps.
- **Parity with a queued emergency report** (ruling 246's lane). I drove that at the tip, through report-path code main shares, to the same `[]` and `[]`.
- **J6's pass 1c:** stated as "by reading, not driven". That is right.
- **"A rate, not a total":** my 200 queued alarms drained into 200 rows. "As varied emergency reports already do on main" is reasoning, not a drive by anyone.
- **The page's `queued={false}`:** named as a `ponytail:` ceiling in `ReportPage.tsx`, with the upgrade named. `Deflection` with `queued={false}` does render "continues on the normal path".

**5. The round-5a note (`f18b868ee`).**
- Both verdicts are quoted verbatim with paths:
  - 5063's "**Verdict: SAFE. No blocking finding.**" is in `DOOR-APPEALS-a-r2-5063.md`;
  - 5064's sentence is at `DOOR-APPEALS-b-r2-5064.md:7`.
- Both new tests' six added assertions match the diff verbatim.
- "No pre-existing assertion was removed, loosened or renamed": `test_appeals.py` shows 48/0.
- The revert order matches `git log` newest first.

**6. Modules from the export.** Each ran once, in its own call, as `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5063 PYTHONPATH=<export> …`. Every one gave rc=0 and OK:

| module | Ran | wall (IST) |
|---|---|---|
| test_appeals | 30 | 07:06:33–07:07:15 |
| test_damper | 58 | 07:07:21–07:07:55 |
| test_journey_1_member_reports | 1 | 07:08:01–07:08:28 |
| test_suite_integrity | 6 | 07:08:35–07:09:16 |

- **Totals:** 4 modules and 95 tests.
- **Web:** `npm --prefix <export>/web ci` rc=0. `npm --prefix <export>/web test -- src/ReportPage.test.tsx` rc=0: `Test Files 1 passed`, `Tests 2 passed`.
- **The map:** `python3 -P <export>/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- **Person-data:** `non_fictional_pii` gives 0 line hits and `joined []`, over 133 added lines in round 5a and 2,653 in the unit.

**7. Round 5b: what a door must re-read after the re-home.** In my words, from MB-1 §11 and the maker's list:

- **The contest's `contested`/`answered` rows under `receipt_door`:**
  - The DRAFT mark rides them.
  - No seat handle reaches the member (ruling 215's interim; today's witness is `test_the_ASSIGNEE_holds_it…`).
  - Record-expired cites a policy, never a date.
  - The contest still shows before `reentered_triage`.
  - **The flat refusal must be re-pinned.** Today "a guess learns nothing" rests on the appeal's 404 being byte-identical, all headers included, to `GET /api/reports/<unknown>`. That JSON read is deleted. The appeal's refusal must equal whatever the new door refuses with, or another flat answer, and the witness must say which.
  - **A founder fork may be decided silently.** Moving the contest behind MB-1's receipt gates the read on a capability. That is option (1) of batch item 38 (5050's A7). The hand must record it as his ruling taken, not let it happen by construction.
- **The two capabilities:**
  - Whichever proves an anchor, re-read four things: its guess-resistance (today the length pin), hash-only storage, which reports get one, and that the page keeps it out of URL, storage and cookies.
  - Today only the admitted fast path mints. Queued, drained, re-admitted and texted reports have none. If MB-1's receipt is minted on a different set, `test_a_report_given_NO_RECEIPT…` changes meaning.
  - The queued anchored alarm carries `token_sha256` through the queue. `_proved`, the drain and M10/M11/A8 must be re-read on the new proof.
  - If 0129's column is dropped, `appeals_by_clock` must survive it. The plan test would catch its loss.
- **The page:**
  - `contestIt` posts `report_id`, and B2's render seal posts `/api/reports/{report_id}/deflection-rendered`. If MB-1 changes what the member page holds, or the route the seal is keyed on, both the contest and the seal that moves her card to `contact_attempted` must be re-driven.
  - I have not read MB-1 beyond its head and §11, so this is a question to answer, not a finding.
- **The un-anchored read's capability:**
  - It has none under MB-1. Its replacement must keep ana/ben's interim: each person reads her own appeal and never another's answer (my round-1 D3).
  - It must keep the UNHELD sentence.
  - It meets the queued-row-receipt ceiling: a queued appeal gets no id at all.
- **Journey 1 ⑦:**
  - The rewritten legs re-bind journey 1, so ruling 123's two doors are owed: an ordinary signature over the bound bytes, and the second door's NO with `check_source` refused first.
  - The two stranger probes (no token; another report's token) must be re-pinned against the new door's refusal.
  - The appeal acts in its census carry over.
  - Journey 1 still does not witness the emergency hold (5051's A2).
- **Also:**
  - Re-read whether `disposition_read`'s `report_door` capability and the console's "The reporter can appeal it through the report door." still hold.
  - Re-read the 0129 renumbering against MB-1's and EM-1's numbers, with the index inside it.

**8. Close:** W is unchanged (HEAD and porcelain 0), containers named 5063 are 0, and the export is deleted.

## BLOCKING

**None.**

## Advisory

- **A1. Mixed session trailers across the unit's rounds.**
  - Round 5a's six commits carry `Claude-Session: https://claude.ai/code/session_0156dvruAeechNVNWiviCYqm`. `127cf5edf` and the earlier rounds carry `Claude-Session: libration-phase-1-784211` (`git log --format=%(trailers:key=Claude-Session…)`).
  - The maker disclosed this and says `check_landing.py` reads the trailer by shape. I did not run `check_landing.py`.
  - This is the hand's landing call, not a behaviour matter.
- **A2. The S3b red shows that Dana's ids are not her own. It does not show they are Ana's.**
  - The witness asserts the right property, Dana's own ids.
  - The "lands on Ana's appeal" meaning is door 5064's drive, as the maker says.

## Could not verify

- **CI's oracle:** I ran Python 3.14 only, never CI's 3.12, and neither the full oracle nor the shards.
- **A browser:** no real browser; jsdom only.
- **J6's pass 1c on a queued contest's card:** by reading only; that work is unlanded.
- **The 'varied emergency reports do the same on main' sentence:** reasoning; not driven on main by me.
- **Round 5b's re-home:** MB-1's code beyond its report's head and §11 I did not read, so item 7 names what to re-read, not how MB-1 behaves.
- **Modules beyond the brief's four:** not run, including test_governed_handoff and test_fictional_register.
- **Door 5064's parallel read:** not observed. W's bytes did not change.

SAFE
