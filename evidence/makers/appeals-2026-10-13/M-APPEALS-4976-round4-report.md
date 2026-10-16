*Saved verbatim by the orchestrating hand from worker 4976's round-4 SubagentHandback message (M-APPEALS round 4 on doors 5063 and 5064; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:41 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed. The account's home path and its dash-encoded spelling are replaced by `<HOME>` in this carried copy, 1 time, before carry — ruling 287's one substitution, applied by the hand on 2026-10-15; the pre-substitution bytes are kept in the hand's scratchpad.*

MAKER 4976, round 4 of the appeal (`claude/appeals-4976`, local only, nothing pushed or fetched). All nine items were already committed when the session limit hit, every cure went red then green, and the full module run at the tip had already finished green. Nothing was lost; the only cleanup was my own symlink.

**State on resume** (`date`: Mon Oct 12 05:40:03 IST 2026)
- HEAD is `127cf5edfa2507702eb727ee0ca843d04b5ed1bd`, committed 02:06:05 +0530. No container named 4976 existed.
- The one dirty path was my untracked `web/node_modules` symlink to the main checkout's existing copy, used so vitest could run without downloading anything. I removed it; `status --porcelain --ignored` now prints 0.
- The full module run started at 02:07, after the tip commit. Its logs are in my scratch directory, the last at 02:32:45, and its final line is `containers=0`. It ran at this tip.
- Your account ("at the index in 0129") predates the limit. Everything after that point was committed first.

**Commits** (`git log --oneline d099d4a21..HEAD`), with numstat, red then green:
1. **B1** `642912203` (appeal.py +95 −48, damper.py +12 −8, test_appeals +124 −1).
   - (a) The content leg now also runs on the same anchor, keyed by `appeal:<report id>` on 0011's clock, and never crosses anchors.
   - (b) Every appeal counts against `member_web`'s cap. An anchored alarm is gated by that cap: its receipt is proved at the door first, and it queues with the token's hash, never the token.
   - The two sentences claiming a false bound are struck beside the old words.
   - Reds: `30 != 1` for 30 identical alarms from one receipt; `(200,'appealed',True)` instead of queued for 200 varied alarms on a full window.
   - The witnesses the 64(b) door found missing, each red under its sabotage: M1 "Lists differ", M2 "Lists differ", M3 `(200,…) != (422,…)`, S3′ "Tuples differ".
2. **A9** `94e80454c` (0129 +14, damper.py +5 −2, test_damper +25).
   - Index `appeals_by_clock ON spine.appeals (tenant_id, created_at)`. I put it in 0129 because this unlanded unit already owns that provisional number; a second number would double the renumbering at landing. The header says so.
   - The damper comment now names three hot statements, and `test_appeal_count_is_indexed_at_flood_scale` pins the index.
   - Red: `'Seq Scan on appeals' unexpectedly found` (seq scan cost 0.00..67.00). Green: `Index Only Scan using appeals_by_clock`, cost 0.28..6.05.
3. **B2** `d04e181d1` (ReportPage.tsx +18 −3, its test +37).
   - A contest answered `emergency_redirect: true` now renders `Deflection` with `reportId = result.report_id`.
   - Red: the heading "If someone may be in danger, call 911 now" was not found. Green: the heading appears and `/api/reports/r-1/deflection-rendered` is called.
4. **M7d** `bd31d3190` (+2): the witness now requires `document.cookie` to be empty. Red with a year-long cookie sabotage: `expected 'receipt=…' to be ''`.
5. **M11** `e04f3c546` (+32 −1): a queued alarm drains before three quieter reports. Red with its priority forced to normal: `('normal', False) != ('tripwire_lexicon', True)`.
6. **A7/A8** `1a981d89d` (app.py +3 −1, appeal.py +15 −4, damper.py +10 −3, test +11).
   - `appeal.opened` now seals the server's provenance. A queued appeal keeps the moment it was received through the queue.
   - The overflow row is not a receipt (door 5063's A4); this is named in code as a ceiling beside the reports'.
   - Red: `KeyError: 'provenance'`, and red again with the drain's provenance dropped.
   - The re-admit ceiling (a poisoned queued appeal comes back as a report) is recorded in `d5b947882`.
7. **A10/A11** `d5b947882` (CHECKER_CHANGES +19). Dated corrections appended, each pointing back at what it corrects:
   - `3c0e5dcb1` removed the anchored content leg.
   - 5049's A3 via pass 1d covers the bare card only.
   - The re-admit ceiling.
   - The round-3 tip's real long sha is `d099d4a21b5dea6a82281ebbe9c123c3a1fb31ce`; my report had typed it without reading it from the tool.
8. **Words** `2bbbf6787` (app.py +4 −1, quarantine_read.py +6 −3, test_appeals +10 −6).
   - quarantine_read.py no longer says "the only door".
   - The thirty-identical test is renamed `test_THIRTY_identical_claims_are_THIRTY_appeals_on_ONE_card`.
   - setUp's cap sentence is corrected.
   - Beside the 422 mapping: invisible reports answer 500 on main and here alike (A12).
9. **The round-4 note** `127cf5edf` (CHECKER_CHANGES +34).
   - It quotes both round-3 verdicts with their paths, every red, the index's plan, and every changed assertion.
   - No pre-existing checker assertion was removed or loosened. The only change is the renamed test; everything else is additions.
   - It names the doors owed and the revert order.

No bound file moved since `d099d4a21`, so no re-binding is owed.

**Runs at `127cf5edf`**, once each with `SPINE_TEST_WORKER=4976`, all exit 0 / OK:

| module | tests |
|---|---|
| test_appeals | 28 |
| test_damper | 58 |
| test_intake | 17 |
| test_api | 23 |
| test_overlay_release | 11 |
| test_governed_handoff | 91 (982 s) |
| test_journey_1 | 1 |
| test_journey_5 | 1 |
| test_console_panel_sentences | 16 |
| test_disposition_preflight | 6 |
| test_suite_integrity | 6 |
| test_tenancy_guard | 11 |
| test_migrations | 10 |
| test_schema_immutability | 5 |
| test_fictional_register | 13 |

- vitest (the whole web suite): 12 files, 373 tests passed.
- `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- Person-data scan over 2,522 added lines: 0 hits, `[]`.
- Containers 0; tree clean.
- Since main: 25 files, +2522 −92.

**Not done**
- The release of a bare engaged card by a named human.
- Gating the read on the token (the founder's fork, 5050 A7).
- The `concerns` person-data choice (batch item 32).
- An appeal-aware re-admit.
- The structural ceiling of the self-asserted identity.
- The trailer is the brief's `Claude-Session: libration-phase-1-784211`.

**Doors owed:** a fresh ordinary door and a fresh ruling-64(b) door.

**Revert, newest first:**
`git -C <HOME>/Work/.libration-platform-worktrees/appeals-4976 revert --no-edit 127cf5edf d5b947882 2bbbf6787 1a981d89d e04f3c546 bd31d3190 d04e181d1 94e80454c 642912203`
then round 3's `d099d4a21 9c0cf699f ec034bf99 90e82925e 3c0e5dcb1 de8adeb00 e1a5db29d fcc922db1 a4e61bb6f 35803ca96 5fb080e8f 57b80fc3d 59a97554a 8f3a90bf8`, round 2's `8a8d15817 f28cbea00 091192cd9 45379e52d c87351785 856e29043`, and round 1's `758fafd42 d79169e68`.

127cf5edfa2507702eb727ee0ca843d04b5ed1bd
