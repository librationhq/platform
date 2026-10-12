*Saved verbatim by the orchestrating hand from worker 4898's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 06:11 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR FD1c-b — third-vantage bypass door (ruling 64(b)), worker 4898

**Subject.** Branch `claude/fd1c-python-4855`, worktree W = `/Users/deepankerseth/Work/.libration-platform-worktrees/fd1c-python-4855`, tip `3cc18d0e4c5aec67a3a9468c0d0cc8b5f32b3bcd`, eight commits on `a2eed0dfb` (`git log --oneline main..HEAD`). I built none of it. W was left clean (`git status --short | wc -l` → 0; HEAD unchanged, read 06:07:56 IST by `date`). Every run was in a `git archive` export by sha under `scratchpad/4898/{tip,main}` (walled paths excluded and checked absent), on container `spine-intake-test-pg-4898` only. That container is removed (`docker ps -a … | grep -c 4898` → 0). Local Python is 3.14, CI uses 3.12. The maker's reports were read as claims only.

**Short answer.** None of the four instruments the branch changes is weakened, and each still refuses what it refused. I found no HTTP path that reaches another campus's attempts, links a forged attempt, or injects markup. But the branch is **red on four pre-existing checks outside the changed instruments**: three are branch-caused and the maker did not disclose them, and one (`test_stranger`) the maker did disclose. Two of the four are a security law and a behaviour law that the branch breaks, and curing either means changing a checker. Verdict: REFUSED.

## Mandate 1 — before/after of every instrument

**Journey 1's census** (`packages/spine/tests/test_journey_1_member_reports.py`):
- **What changed.** `SESSIONLESS` grows from 23 entries (15 GET, 8 POST) on main to 28 (19 GET, 9 POST) on tip (AST `literal_eval` of the set in both exports). The five added entries are exactly the native routes (lines 219–222). `ids` gains `"attempt": receipt["report_id"]` (line 552). Without it, `re.sub` would raise KeyError on `{attempt}`, so the GETs are now asked with her report id in the slot.
- **What did not change.** The `with_words == {"GET /api/console/queue"}` assertion and the two-member `with_ids` assertion (lines 564–568) are byte-unchanged. Membership is still exact (line 544). No assertion was removed and no tolerance added.
- **What it guarantees.** The census runs **unbound** (no lifespan is entered), so it measures the five routes only in their closed state.
- **Unbound, driven** (probe B; `scratchpad/4898/probe2.log`). With her report id or card id in the slot, form, receipt and receipt-JSON each answer 503, and the POST answers 503. None of them returns her words, her contact or either id. `GET /report` answers 503. `GET /emergency-help` answers 200.
- **Bound to the synthetic campus, driven.** Form, receipt and receipt-JSON answer 503 for both ids; the POST answers 403. None returns her words, contact or ids. A stranger holding a *real* attempt cookie of its own, aimed at her report id, gets form 503, POST 403 and receipt 503, still with nothing of hers. The five routes do not weaken the census.
- **What journey 1 does not cover.** It cannot see a bound-state bypass. I sabotaged `receipt()` to skip the cookie check (`secret=None`): journey 1 stayed green (`Ran 1 test … OK`) and family 12 went red (`FAILED (failures=1)`). The census comment (lines 213–217) names family 12 as the bound-state witness. That disclosure is accurate.

**`test_migrations`** (`packages/spine/tests/test_migrations.py`):
- **The 0129 entry** (lines 143–159) is one per-file exact list: `["GRANT", "CREATE ROLE"] + ["GRANT"] * 6`. The L6 comparison is `assertEqual(found, allowed)` per file (lines 1611–1621). I recomputed `_WEAKENING.findall` on stripped 0129 and got 8 shapes in that order. `_WEAKENING` itself is unchanged: the diff adds comment lines only.
- **Anchors.** 106→107 ALWAYS and 64→65 ENABLE RLS, both still `assertEqual` (lines 1761–1772). Recounted with the module's own `strip_comments`: main has 128 migrations at 106/64, tip has 129 at 107/65. The delta is exactly 0129's one trigger and one RLS table. Nothing was widened.
- **What renumbering to 0130 will change.** I renamed the file without touching anything else and got 3 failures: gapless, L3 self-record and L6. So a renumber must rename the file, change the `'0129'` self-record literal (0129 line 164), move the dict key, re-measure the anchors with STORE's own contributions, and regenerate the map. Every miss fails closed.

**`db/apply_harness.py` +5/−1.** On main the step-4b loop was `("spine_console_reader", "spine_console_owner")`. Tip adds `"spine_member_web_cleanup"` (lines 596–604). The probe text and the `== "false,false"` assert are unchanged. This is purely additive, a strengthening.

**The 12 native-gate tests** (`packages/spine/tests/test_fd1c_native_gate.py`), each with the property it guards:
1. `test_only_a_synthetic_campus_is_served` (207). A non-synthetic tenant is not bound: 503, no cookie, no form, 0 rows. The synthetic campus is bound. Sabotage (drop `row[0] is not True`, `app.py:1706`) → red, "a campus not marked synthetic was bound".
2. `family_1` (234). A scripts-free form POST: cookie flags and path, no `<script>`, labels, one report and one card, channel and tier.
3. `family_7_resend` (270). A replay calls the producer once; a changed body gets 409, read-only.
4. `family_7_fault` (295). A fault after commit still redirects to the receipt.
5. `family_4` (314). Per-attempt cookies with their own paths; a crossed cookie gets 503.
6. `family_6` (338). The 422 refill is escaped; oversized input is not echoed; nothing is stored.
7. `family_12` (377). Missing and foreign attempts get identical 503 bytes; a paused source clock gives "cannot be confirmed"; no private value appears.
8. `every_native_page…` (417). Three `tel:` links and the DRAFT mark in the header and main of six pages; the receipt's exact sentence set.
9. `reporting_cannot_be_closed…` (494). The cap closes issuance; abandoned attempts stop counting and are cleaned up; committed attempts are untouched; the window edge.
10. `stopped_legacy_reports_still_land` (589).
11. `stopped_a_queued_web_report_still_lands` (608).
12. `restarted_an_earlier_queued…` (629). Legacy and queued drains do not depend on the web authority; an uncertifiable link is left UNLINKED.

## Mandate 2 — the adversarial hunt, driven on 4898

All results below are from `scratchpad/4898/probe2.log`, script `scratchpad/4898/scripts/probe.py`. All data is fictional.

**(a) The issuance cap.**
- I seeded 995 ISSUED rows, then fired 20 barrier-released racers at once. They got exactly five 303s and fifteen 503s, leaving 1000 issued against a cap of 1000. The advisory lock at `web_attempts.py:503` serialises the count.
- At the cap, these all answered 503: `Host: ashgrove.example.edu`; `X-Forwarded-Host`/`Forwarded`; a garbage cookie; `?attempt=…&tenant=<T2>`; an `x-tenant-id` header with a foreign Origin. Path variants: `/report/` → 307, `/REPORT` → 404, `//report` → 404.
- Rows by tenant afterwards: only the bound campus, 1000. Nothing in a request selects the tenant: `report_entry` reads only `Accept` (`member_front_door.py:329–344`). There is no path to another campus.

**(b) The cleanup principal under FORCE RLS.**
- `AUTHORITY.cleanup` deleted the bound campus's five 2-day-old ISSUED rows and left all five of campus T2's.
- A request with `Host: ashgrove` (issuance runs cleanup) also left T2's five intact.
- As `spine_member_web_cleanup` with `app.tenant_id` set to T1, to `''`, or reset, T2's rows came back seen=0, deleted=0, updated=0.
- The role was refused INSERT on attempts, UPDATE of `current_report_id`, and DELETE on `spine.reports` (`permission denied`). `pg_roles` reads `false,false,false` (super, bypassrls, login).
- A day later, a cleanup kept the committed attempt (`COMMITTED`) and deleted the abandoned one. The second DELETE is `state='ISSUED'` only (`web_attempts.py:440–443`). Committed rows leave only when their metadata clock expires (first DELETE, 430–436), which is retention by design.

**(c) Forgery and replay.**
- A forged id with a random cookie gets 503.
- Cross-replays all get 403, and only the legitimately posted attempt committed (`states [(False,'ISSUED'),(True,'COMMITTED')]`):
  - B's path, A's cookie and A's CSRF;
  - B's path, B's cookie and A's CSRF;
  - A's path, A's cookie and B's CSRF;
  - a foreign Origin.
- A DB-level forged ISSUED row with a self-chosen secret and a wrong `issuance_signature` gets 503 on its form.
- After a restart, a generation-1 ISSUED POST gets 503 and a generation-1 COMMITTED receipt gets 503.
- **Forged lineage.** A DB-level forged COMMITTED/queued row pointing at a victim's real overflow: the victim's report drained (True), and the forged attempt's `current_report_id` stayed NULL. The signature check (`web_attempts.py:393–395`) makes it AuthorityLost, which is UNLINKED. **No forged attempt was LINKED.**

**(d) Injection.**
- I submitted `</textarea><script>alert('fictional')</script>&amp;"' <img src=x onerror=…> tel:+15550123` through the native form.
- The receipt (200, `text/html; charset=utf-8`) carries no member text and no raw `<script>`. Its JSON keys are `current_resolution`, `initial_outcome` and `report_id`, with no text.
- The 409 page has no raw `</textarea><script>`, has the escaped form, and has no raw `<img`. The 422 page is the same.
- Every page's `tel:` hrefs are exactly `tel:555-0100`, `tel:555-0199` and `tel:911`; the member's `tel:` string is not linkified. These are constants (`member_front_door.py:39–45`).
- The attempt path is UUID-strict (`canonical_uuid`, `web_attempts.py:64–73`). Upper-case, braced and `urn:uuid:` forms get 503 with no echo; `<script>` in the path gets 404. `return=` values like `<script>`, `javascript:` and `'>` are not echoed.

**(e) The synthetic-only binding.**
- Bound to the non-synthetic tenant: not bound. `/report`, form, receipt and POST all answer 503 with no cookie, and 0 rows exist. The 503 page names no campus (I checked for both campus names, the slug and both tenant ids and found none). Its words: "Reporting or receipt access is unavailable. This does not establish whether an earlier submission was received…"
- `/emergency-help` answers 200 on any campus. That is B3 below.

**(f) The closed window.**
- A native report queued and then drained while stopped stayed UNLINKED. After a restart, I re-inserted an overflow row with the same id at DB level: it drained, and the attempt stayed UNLINKED (generation mismatch).
- In the same generation (a drain during a rollback cut, then the cut lifted), the same DB-level re-insert **was LINKED** to the replayed report. This is not reachable over HTTP; see A4.

**(g) Space and plans.** With 2007 rows (2000 ISSUED, half older than the window), as the cleanup role:
- Cleanup DELETE 2 is a **Seq Scan**: 1000 removed, 1.628 ms.
- DELETE 1 never reaches the attempts table: no expired clock, 0.162 ms.
- The issuance count uses `member_web_attempt_issued` plus a filter: 1.587 ms.
- Bound: ISSUED rows ≤ 1000 per bound campus (one campus per process, `app.py:1736`). Older rows are deleted on every issuance. COMMITTED rows ≤ accepted submissions per 30-day clock.

## Mandate 3 — the gate's own holes

- **The clock pin.** I moved the window to the database clock in both SQL statements (V1), and in a second variant also moved the stamp (V2). Both turned the cap witness **red** (`503 != 303 : abandoned attempts closed reporting for good`). If the pin stops working, the witness goes red, not vacuously green.
- **The legacy witnesses.** They key on their own overflow and attempt ids. A leftover row ahead in the queue would make `_drain(1)` drain the wrong id, which is red. Test 9's `finally` removes ISSUED rows. I found no way for a foreign row to satisfy them.
- **Runtime.** Clean runs: `Ran 12 tests in 72.839s` and `Ran 12 tests in 55.061s`. The per-row cap is 1800 s (`evals/run_evals.py:267`). I did not measure shard totals.

## Mandate 4 — nothing weakened, one sabotage each

- **Journey 1.** An ungated `GET /api/console/door-4898-probe` → `FAILED`: "Items in the first set but not the second: 'GET /api/console/door-4898-probe'". A receipt 503 that echoes the slot → `FAILED`, `with_ids` gains `GET /report/attempts/{attempt}/receipt`.
- **`test_migrations`.**
  - An extra GRANT in 0129 → L6 fails, 9 found against 8 allowed.
  - Dropping the 0129 key → L6 fails.
  - `NOSUPERUSER BYPASSRLS` → `test_migrations` **OK**: L6 is shape-only, as its docstring says.
- **The harness.** I reproduced step 4b's exact query on my container under the BYPASSRLS sabotage: `spine_member_web_cleanup 'false,true'`, so the assert fails. Main's two-role loop would never have asked about that role.
- All sabotaged files were restored (`cmp` exit 0 each time).

## BLOCKING

**B1. A standing security law refuses the branch's new role.** `packages/spine/tests/test_access_matrix.py` (unchanged by the branch) is green on main (`Ran 11 tests … OK`, together with `test_rls_probe`) and **red on tip with 3 failures**:
- `test_NO_application_role_may_WRITE_anywhere` (lines 389–414) fails on `('spine_member_web_cleanup', 'spine.member_web_attempts', 'DELETE')`. The check's own message: "Every role here is a reader; a writable cell is a design change that needs a decision, not a GRANT."
- `test_every_GRANTED_cell_is_PINNED_with_a_reason` finds three cells with no pinned reason (DELETE and SELECT on attempts, SELECT on `retention_clocks`).
- The surface total reads `86 != 85` (line 254).

The column grant `UPDATE(state)` is invisible to the matrix, which states that limit itself (its point 3). Neither maker report mentions this module. The check is not weakened. It refuses. The cure is a change to a checker: exempting a role from "every application role is a reader" is a weakening, and in the check's own words a decision. It would need its own bypass door. I commission nothing.

**B2. Pin-count and contract reds on further pre-existing modules.**
- `test_tenant_coherence` is green on main (`Ran 6 tests … OK`) and red on tip with 2 failures: `480 != 456` internal RI triggers (line 387) and `58 != 53` governed FKs (line 285). 0129's six FKs move both.
- `test_stranger` is green on main (`Ran 34 tests … OK`) and red on tip with `FAILED (errors=44)`: "source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py". The maker disclosed this one; the coherence reds were not disclosed.

The cures are re-measures and a re-binding. Each is a checker edit, so each needs a door. As doored, the tree cannot pass the oracle.

**B3. The native `/emergency-help` shadows the member SPA's own route, and escapes the synthetic-only binding.**
- `test_health_seam.test_a_console_DEEP_LINK_serves_the_shell_and_not_a_404` (lines 556–568, the section titled "the SPA mount: serves the shell, shadows nothing") passes on main and **fails on tip** at `path='/emergency-help'`: "'spa-shell-fixture' not found in "<!doctype html>…<title>Emergency help</title>…"".
- `web/src/router.tsx:83` (unchanged) declares `/emergency-help` with the `EmergencyHelp` component, which the SPA safety line links (`web/src/SafetyLine.tsx:14`). A reload or deep link to the member's emergency page now gets FD1c's unseated page in place of the SPA.
- That route never calls `context()` (`member_front_door.py:319–327`). So it serves the "DRAFT — not seated" help on every deployment, bound or not, synthetic or not (driven: 200 unbound, and 200 under the non-synthetic tenant). Line 35–36's premise ("only a synthetic campus can be bound") does not reach it.
- The cure is a route rename or gating, or a checker edit. The checker edit would weaken "shadows nothing".

## Advisory

- **A1. Anyone can keep native issuance closed.** It takes 1000 unauthenticated GETs per hour (measured: exact cap, every variant refused). Nothing bounds a single client. `report_entry` has no Origin check, so a cross-site embed also issues attempts. The witness measures this outcome as designed, and the 503 page and the legacy JSON path remain. Real activation needs a per-client or human-presence bound.
- **A2. The synthetic flag is checked only at startup.** I set the bound campus to `synthetic=false` after binding, and `GET /report` still answered 303.
- **A3. The cleanup principal needs the connecting role to be a member.** The migration grants it to `CURRENT_USER` (0129 line 156). In my container `pg_has_role('spine_app','spine_member_web_cleanup','MEMBER')` is `f`, and tests connect as superuser (`db_util.py:27`). Under a `spine_app` runtime, cleanup would refuse, and so would issuance. It fails closed; I did not drive it as a real runtime role.
- **A4. A same-generation, DB-level relink exists but is not reachable over HTTP.**
  - Overflow ids come from `gen_random_uuid()` (0004 line 130).
  - `spine_app` could do the same thing directly: the trigger guards `current_report_id` only once it is non-NULL (0129 lines 132–135).
  - The trust boundary is the application role.
- **A5. The lineage phase can stall the member-web drain queue.** For a row with a web mapping, a non-WORLD exception after `intake_report` now re-raises (`damper.py:998`) in place of quarantining. The row stays claimable and would abort every drain until the cause clears. I found no reachable trigger; the CHECK makes `FD1C_LINEAGE_STATE` unreachable.
- **A6. Cleanup DELETE 2 runs a sequential scan.** It is fine at the cap. A text-to-timestamptz expression index is not possible; a real `timestamptz` column would be needed. Each startup mints two clock rows that are never retired.
- **A7. `/emergency-help?return=<uuid>` reflects any canonical UUID into a link.** This is the caller's own input, not a disclosure, and journey 1 probes the route without the query.
- **A8. Environment can leak between test modules.** `setUpClass` sets `SPINE_MEMBER_WEB_ORIGIN` at line 113, after `start_db()`. If anything after that line fails (the tenant insert, `_serve`), `tearDownClass` never runs, and the variable and any binding can leak into later modules in the same shard process. Three other modules enter `with TestClient(` and would run the binding lifespan: `test_deflection_channel`, `test_sms_help`, `test_store_hold_api`.
- **A9. Keep family 12.** It is the only witness of the bound-state census (sabotage measured above), so it must not be deleted on opinion.

## Could not verify

- **The apply harness itself.** It hard-codes `spine-scratch-pg` (`db/apply_harness.py:109`) and removes it at line 315, so I reproduced only step 4b's query on my own container.
- **The full oracle and shard totals.** I did not run them. Not run: `test_console`, `test_workorder`, `test_send_worker`, `test_understand`, `test_pipeline` and the web suite. I ran beyond the named modules, as the "every check before and after" charge requires, and those runs found B1–B3. Other reds may exist.
- **`test_capability_ledger`** fails with the same 4 failures on main's export, so I treat it as an export or environment artefact, not as branch evidence.
- **Behaviour on CI's Python 3.12, a real browser, and a production runtime role.**
- **Saving the report file.** I did not attempt it: the harness instruction forbids a sub-agent writing report `.md` files, so this message is the whole report. A verbatim copy sits in my own scratch at `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4898/DOOR-FD1c-b-bypass.md`. Nothing was written to `exchange/session-2026-10-11-claude/fd1c/DOOR-FD1c-b-bypass.md`.
- **A slip, disclosed.** I ran `git init` inside my scratch sabotage copy (not W) and removed it. No checkout was touched.

REFUSED
