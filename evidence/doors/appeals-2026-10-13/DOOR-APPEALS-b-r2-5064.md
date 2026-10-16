*Saved verbatim by the orchestrating hand from worker 5064's round-2 SubagentHandback message (DOOR-APPEALS-b round 2, the ruling-64(b) door over appeals round 4, d099d4a21..127cf5edf on claude/appeals-4976; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:08 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5064, round 2: ruling-64(b) bypass check of appeals round 4, `d099d4a21..127cf5edf` (`claude/appeals-4976`)

I am worker 5064. I built none of this and only reported. I wrote nothing in W or in any repository, fetched nothing, pushed nothing and ran no gate. Times are IST, read from `date`: I started at 05:42:42 and finished at 06:06:25 on Mon Oct 12 2026. Your message put the time past 05:45; my clock read 05:42 when I began.

**Verdict: SAFE.** Both of my round-1 blocking findings are cured, and the witnesses for them turn red when sabotaged. I found nothing in round 4 that weakens or bypasses an existing check. Five advisories follow, none blocking.

## Measured state, first
- **W:** HEAD is `127cf5edfa2507702eb727ee0ca843d04b5ed1bd` at the start and at the end. `status --porcelain | wc -l` printed 0 both times.
- **The round:** `git log --oneline d099d4a21..127cf5edf` lists the nine commits you named.
- **Leftovers:** no container named 5064 at the start (0) or the end (0), and no export of mine left over from round 1.
- **Exports:** I made fresh `git archive` exports of `127cf5edf` and `d099d4a21` under `/private/tmp/claude-501/5064/`, excluding `':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!**/.env'`.
  - `ls …/sheets` answered "No such file", and the `ls-tree` grep for DOSSIER, ANSWERS or `.env` matched nothing (rc=1).
  - Both exports were deleted at the end; `ls` answers "No such file or directory".
- **Web dependencies:** the lockfiles are byte-equal (`cmp` rc=0). I made an APFS clone of the main checkout's `web/node_modules` into the export and deleted it with the export. The source still lists 109 entries.
- **Command forms:** the same as round 1. Every test was `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5064 PYTHONPATH=<export> python3 -P -m unittest packages.spine.tests.<module>`, one module per shell call. My drives ran as `python3 -P -E -B <scratch>/5064/<script>` with absolute paths and no `cd`.
- **The maker's report:** I read `M-APPEALS-4976-round4-report.md` whole.

## 1. Assertion multisets, base `d099d4a21` against tip `127cf5edf`
- **Touched test files:** `git diff --name-status d099d4a21..127cf5edf -- packages/spine/tests web/src evals tools scripts .github` lists `M test_appeals.py · M test_damper.py · M ReportPage.test.tsx · M ReportPage.tsx`. No instrument directory moved.
- **The comparison:**

| file | sites before → after | removed | added |
|---|---|---|---|
| test_damper.py (exists on main) | 169 → 171 | none | 2, in `test_appeal_count_is_indexed_at_flood_scale` |
| test_appeals.py (unlanded) | 106 → 121 | 4 "removed" sites are the rename: all four reappear byte for byte under the new name | 15 new sites |
| ReportPage.test.tsx (by statement) | 8 → 12 `expect(` | no `-` line | `expect(document.cookie).toBe('')` and the new deflection test |

- **test_appeals detail.** The rename is `test_THIRTY_identical_appeals_under_thirty_refs_are_ONE` → `test_THIRTY_identical_claims_are_THIRTY_appeals_on_ONE_card`. The 15 new sites are the seven new witnesses plus the provenance assertions.
- **The other lines removed** (`git diff -U0 … | grep '^-'`) are the fixture line `(T2, T3))` (it gains T4–T7), the setUp comment, and the old `def` line.
- **The register.** The note quotes the rename, the new campuses, `test_damper`'s addition and both page additions (`CHECKER_CHANGES.md`, round-4 note). The setUp comment's correction is in the corrections section.
- **Nothing assertion-bearing is unquoted.** No pre-existing assertion was removed or loosened, which confirms the maker's claim.

## 2. My sabotages, re-driven against the new witnesses
- **Method:** each sabotage is one exact single-occurrence replacement in the export, restored from `git show 127cf5edf:<path>`; `cmp` printed 0 after every restore. M3 and S3′ needed new forms, because the code they touch moved.
- **Baselines at the tip:** test_appeals `Ran 28 tests in 73.184s` / `OK`; vitest on the page and LateDisposition `Tests 22 passed (22)`.
- **Results:** 9 sabotage runs (my seven, the new S3b, and the B2 check). 8 turn red; only S3b passes green.

| id | form at the tip | witness | result |
|---|---|---|---|
| M1 | appeals not counted (`source_channel == "never"`) | test_appeals | **RED**: `test_APPEALS_ALONE_fill_the_cap…` and `test_FORTY_appeals_AT_ONCE…`, "Lists differ" |
| M2 | the appeal's per-channel lock replaced by `SELECT 1` | test_appeals | **RED**: `test_FORTY_appeals_AT_ONCE_open_exactly_the_cap` |
| M3 | `_validate` run only when `report_id is None` | test_appeals | **RED**: `test_an_ANCHORED_blank…`, `(200, {…appealed…}) != (422, …)` |
| S3′ | anchored contests use the un-anchored content leg (`_same_words(…, None)`) | test_appeals | **RED**: `test_an_ANCHORED_contest_never_lands_on_ANOTHER_s_card` ("Tuples differ") and `test_one_RECEIPT_s_identical_ALARMS…` (`30 != 1`) |
| S3b (new, weaker) | `_same_words` keeps the per-report namespace but drops its query's anchor predicate | test_appeals | **GREEN** (see A1) |
| M7d | the token kept in a year-long cookie | ReportPage.test.tsx | **RED**: "expected 'libration_receipt=…' to be ''" |
| M11 | a queued appeal's priority forced to `normal` | test_appeals | **RED**: `('normal', False) != ('tripwire_lexicon', True)` |
| M12 | the queued appeal reply sends `emergency_redirect=False` | test_appeals | **RED**: `test_a_QUEUED_alarm…` (`('queued', False) != ('queued', True)`) and `test_one_RECEIPT_s_varied_ALARMS…` |
| B2 check (beyond the list you named) | the contest's deflection branch disabled (`&& false`) | ReportPage.test.tsx | **RED**: "Unable to find role="heading" and name "If someone may be in danger, call 911 now"" |

- **S3b's meaning, driven** (`drive_s3b.py`). Ana and Dana each contest their own report with the same alarm, and Dana sends hers twice.
  - Under S3b, Dana's second alarm is answered with Ana's appeal id (True) and Ana's card id (True).
  - At the tip, Dana's second alarm collapses into her own first appeal (True).
- **The flood promise, driven at the tip** (`drive_r4.py`):

| drive | result |
|---|---|
| 200 different emergency contests from one receipt, window already full (19 admitted, 6 queued) | `{(200, 'queued', True): 200}`; appeals +0, overflow +200 |
| a wrong-token alarm on that full window | 404; the appeals and overflow counts are unchanged, so a guess never queues |
| the queued row | carries keys `['report_id', 'token_sha256', 'when', 'where']`; `token_sha256` is 64 hex characters, the hash and never the token |
| 30 identical alarms from one receipt, open window | `{(200, 'appealed'): 30}`; appeals +1; one distinct appeal id |

- **Answer:** the flood is bounded at the cap, and 30 identical alarms are one row. The bound is a rate, not a total (see A5).

## 3. The index (`94e80454c`)
- **What changed in the schema.** `diff -rq` over `db/` at the two tips finds only `0129_the_receipt_holds_a_token.sql`. Its 14 added lines are one comment paragraph and `CREATE INDEX appeals_by_clock ON spine.appeals (tenant_id, created_at);`. The migration carries nothing else new.
- **The headers.** The "NUMBER PROVISIONAL: other unlanded units also carry an 0129" header is unchanged. The new paragraph beneath it names the index, its measurement, why it shares the provisional number, and the plan test.
- **The plan pin.** `test_appeal_count_is_indexed_at_flood_scale` asserts `NotIn 'Seq Scan on appeals'` and `Regex 'using appeals_by_clock\b'`. `test_damper`: `Ran 58 tests in 70.979s` / `OK` / exit 0.
- **The hot-statement comment** now reads "THE ~~TWO~~ THREE HOT STATEMENTS" and names all three plan tests (`damper.py:478-486`).
- **test_migrations' anchors.**
  - The file is unchanged since main (`git diff --stat a2eed0dfb..127cf5edf` over test_migrations, test_schema_immutability and test_suite_integrity printed nothing).
  - Raw corpus counts are the same at both tips: `ENABLE ALWAYS TRIGGER` 113, `ENABLE ROW LEVEL SECURITY` 64, 129 files. These are raw counts; the test's own anchors are stripped counts.
  - `CREATE INDEX` went from 29 to 30.
  - `test_migrations`: `Ran 10 tests in 0.597s` / `OK`. `test_schema_immutability`: `Ran 5 tests in 34.364s` / `OK`.

## 4. A7 and A8
- **The seal.** `appeal.opened` now seals `provenance` when one is given (`appeal.py`, `_stage` call). `submit_appeal` passes the server's `_server_provenance()` on all three opening paths.
- **The queue.** `_open_queued_appeal` passes the payload's provenance, with its `time` kept, or `queued_at` when it has none (`damper.py`). The witness asserts the sealed `provenance.source == 'member_web'` and a `time` earlier than the appeal's `created_at`.
- **The receipt.** The overflow row is named as not a receipt, both in `submit_appeal` and beside `_appeal`'s queued reply.
- **Drive F.** My poisoned queued appeal, re-admitted as a report, is recorded as a ceiling in entry 33's correction section.

## 5. A10 and A11
- **Append-only.** The diff of `CHECKER_CHANGES.md` over `d099d4a21..127cf5edf` has one hunk at `@@ -848,3 +848,56 @@` and 0 removed lines.
- **The corrections section** ("corrections to the round-3 note — 2026-10-12") leaves the round-3 note standing and points each bullet back at what it corrects:
  - the anchored content leg that `3c0e5dcb1` removed;
  - pass 1d's reach, the bare card only, with the anchored half going to `d04e181d1`;
  - the re-admit ceiling;
  - setUp's cap sentence;
  - the real long sha `d099d4a21b5dea6a82281ebbe9c123c3a1fb31ce`, with the maker's own "I wrote the long form without reading it from the tool".

## 6. Module and tool runs at `127cf5edf`, once each
- **Python modules**, all exit 0 and OK:

| module | result |
|---|---|
| test_appeals | `Ran 28 tests in 73.184s` |
| test_damper | `Ran 58 tests in 70.979s` |
| test_overlay_release | `Ran 11 tests in 62.569s` |
| test_migrations | `Ran 10 tests in 0.597s` |
| test_schema_immutability | `Ran 5 tests in 34.364s` |
| test_suite_integrity | `Ran 6 tests in 44.401s` |

- **vitest** on ReportPage and LateDisposition: `Test Files 2 passed (2)`, `Tests 22 passed (22)`.
- **archmap:** `PYTHONDONTWRITEBYTECODE=1 python3 -P <export>/tools/archmap.py --check` printed "archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration" (exit 0).
- **The person-data guard.** I ran the repository's own `packages/spine/pii.py::non_fictional_pii` over git's added lines, path by path, with `--no-renames --text`, the walled paths excluded and no exemption applied (stricter):
  - `d099d4a21..127cf5edf`: 10 paths, 471 added lines, findings `[]`.
  - `a2eed0dfb..127cf5edf`: 25 paths, 2522 added lines, findings `[]`.
- **At close:** 0 containers, both exports deleted, W at `127cf5edf` and clean.

## BLOCKING
**None.**
- **B1 is cured.** Alarms collapse on their own anchor, every appeal counts against the cap, and an anchored alarm is gated by it: 200 queued, 0 rows; 30 identical, 1 row.
- **B2 is cured** for an admitted contest. Its witness turns red when the cure is disabled.
- **Report paths:** in round 4 they changed only by counting more appeals as load, which is stricter. test_damper's 58 pass.

## Advisory
- **A1. S3b passes green: nothing witnesses the anchor predicate in `_same_words`'s query.**
  - The per-report namespace means the scan is reached only when a receipt repeats its words.
  - Under S3b, Dana's repeated alarm is answered with Ana's appeal id and card id, and Dana's repeat writes nothing.
  - A witness in which one receipt repeats an alarm already used on another report would catch it.
- **A2. A queued anchored alarm sent from the page still reaches no human by machine.**
  - The page renders `Deflection` with `queued={false}`, whose words say "Your report was not discarded — it continues on the normal path too".
  - Its render seal is refused: 409 "no live deflection on this card", because the queued alarm has not yet engaged the card.
  - After the drain the card is `engaged`, and the sweep takes nothing (`drive_r4.py` part 3).
  - A queued emergency report behaves identically: its card is engaged and not taken. Its code path is main's, unchanged by this unit apart from the receipt token and the counting, so this is parity with ruling 246's named lane, not a regression.
  - But the round-3 correction's sentence "that render's seal is what moves the card to `contact_attempted`" holds only for an admitted contest, and the B2 witness mocks only an admitted one.
- **A3. The sealed provenance is witnessed only on the queued path.** Only `test_a_QUEUED_alarm…` asserts it. The direct paths' `provenance=provenance` carry no assertion. This is by reading; I did not sabotage it.
- **A4. `_open_queued_appeal`'s docstring is stale.** It still says "A queued un-anchored appeal", but it now also opens queued anchored alarms by their hash (`damper.py`).
- **A5. The flood bound is a rate, not a total.**
  - The 200 queued alarms each open at the drain, at the cap's rate shared with all `member_web` load, and they take tripwire priority in the drain order.
  - That is the same as un-anchored appeals and as emergency-worded reports on main. I state it so that "bounded" is not read as "collapsed".

## Could not verify
- **Long modules:** I did not run test_governed_handoff (the maker reports 91 OK in 982 s), test_journey_1, test_journey_5 or test_human_act_actor. None was in my list; journey 1 asserts appeal literals and actors, not payload keys (read only).
- **Other oracles:** I never ran CI's Python 3.12 (only 3.14.3 locally) or the full oracle.
- **A browser:** the page was checked under jsdom only.
- **Narrower sabotages:** S3b's meaning was driven, but nothing narrower than the sabotages above was tried for M1, M2 or M3.
- **A2 on main:** the parity claim rests on code identity plus a drive at the tip. I did not drive main.
- **Door 5063:** I have not seen its round-4 report.
- **A disclosure:** the B2 check sits beyond the list you named. I ran it because it re-tests my own round-1 finding.

SAFE
