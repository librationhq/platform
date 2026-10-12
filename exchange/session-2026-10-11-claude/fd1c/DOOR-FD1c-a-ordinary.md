*Saved verbatim by the orchestrating hand from worker 4897's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 05:54 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR FD1c-a (ordinary), worker 4897: native no-JavaScript member reporting at `3cc18d0e4c5aec67a3a9468c0d0cc8b5f32b3bcd`

**Not saved to disk.** The harness tells sub-agents not to write report `.md` files, so I did not try to write `exchange/session-2026-10-11-claude/fd1c/DOOR-FD1c-a-ordinary.md`. This text is the whole report.

**Scope and walls.** I wrote nothing in W. At the end `git status --short` printed nothing and HEAD was still `3cc18d0e4…`. My experiments ran on `git archive` exports in `<scratchpad>/4897/` (`tip`, `main`, `sab1`–`sab3`), with `sheets` and both walled lanes excluded; `ls` confirmed they were absent. Container `spine-intake-test-pg-4897` was started and removed by each module; `docker ps -a | grep -c 4897` reads `0`. I fetched nothing, ran no `session.py`, and opened no walled path. Clock: 05:50 IST by `date`. Python is 3.14 locally, while CI uses 3.12, so this is not the same oracle.

## Mandate, item by item

**1 · The delta.**
- `git diff --numstat main...HEAD` matches the brief exactly: 69/6, 5/1, 166/0, 130/0, 444/0, 16/3, 802/0, 635/0, 17/2, 34/2.
- Merge base is `a2eed0dfb`. There are 8 commits.
- **Sealed paths:** none. I parsed `tools/session.py` `SEALED` (12 entries); its intersection with the changed paths is `[]`.
- **Canon:** none.
- **The bound file:** `tools/stranger_sources.json:17` pins `test_journey_1_member_reports.py` at `65c7ab56…`. The tip file hashes to `288dffad88fc25e2…`.
- **The frozen caller:**
  - `stranger.check_source()` on the tip export prints `Refused source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py`.
  - On the main export it prints `ACCEPTED`.
- **`test_stranger`:**
  - On W: `Ran 34 tests in 2.157s` / `FAILED (errors=44)`. All 44 are that one `Refused` (`uniq -c`: `44 …Refused: source differs…`).
  - On the main export: `Ran 34 tests in 5.251s` / `OK`.
- **The journey-1 diff, read whole:**
  - The five routes plus a 10-line comment are appended to `SESSIONLESS` (`:208-222`).
  - One id key is added, `"attempt": receipt["report_id"]` (`:551-552`), which the census loop needs to format `{attempt}`.
  - Nothing else changed: it is the census line the maker describes.
  - The ruling-194 re-binding is owed by the landing hand. No register postimage is prepared on this branch.

**2 · Human journeys.** I drove these on my container through the app's own routes over https with the campus Origin, using the native module's helpers. The driver is `<scratchpad>/4897/drivers/drv_fd1c.py`.

- **(a) A person with no JavaScript**
  - The form has `scripts 0` and exactly one `post` form.
  - Submitting gives `POST 303 /report/attempts/<id>/receipt`.
  - The receipt is a 200 and says only: `['Report receipt', 'The report was initially admitted.', 'A current admitted report is confirmed within the permitted receipt scope.', 'This is a receipt, not confirmation of processing, delivery, or human response.', 'Refresh this receipt', 'DRAFT — not seated']`.
  - One report row exists for the attempt.
  - **The receipt does NOT carry their words** (`words on receipt: False`). This is by design: `outcome_page`, `member_front_door.py:292-306`, and family 12 pins it. So the brief's "a receipt with their words" is not what is built.
- **(b) Network loss after submission**
  - The engine commits nothing first. The producer's report and card and the attempt's `COMMITTED` update are one transaction (`web_attempts.py:564-615`), and the redirect is built only after it exits.
  - **A fault after the producer, before commit:** `503 ['Receipt cannot be confirmed', 'Reporting or receipt access is unavailable. This does not establish whether an earlier submission was received. Do not resend automatically.', 'You may use Back…']`. Reports delta `0`, attempt `('ISSUED', None)`. A retry gave `303`, delta `1`.
  - **A lost acknowledgement** (OperationalError with no sqlstate, after the producer): it goes through `CommitUnconfirmed` to a fresh read and a `503`, delta `0`. A retry gave `303`, delta `1`.
  - **A dropped response after a real commit:** going back to the form gives `303 …/receipt`.
- **(c) Duplicates**
  - Two concurrent POSTs of one attempt gave `[303, 303]`, producer calls `1`, reports delta `1`.
  - Two separate attempts (two tabs) with the same words gave `303 303`, delta `2`. That is a second report by design; the pages say "Start a separate report only if you intend a separate submission".
- **(d) The long composer.** See B2.
  - With nobody else issuing, a submit at +3601 s gave `303`, delta `1`. `eligible` (`web_attempts.py:358-395`) never checks the window.
  - If anyone issues in between, things go differently. Another person's `GET /report` at +3601 s returned `303`, and the composer's row was then `None` (deleted by `web_attempts.py:440-443`).
  - Their submit then gave `403 ['Request unavailable', 'The request could not be accepted.', 'DRAFT — not seated']`, with words echoed `False`.
  - Their form afterwards returned `503`, and the reports delta was `0`.
  - The form is served `Cache-Control: private, no-store`.
- **(e) An unbound deployment**
  - All five routes render the "(demo)" numbers and both DRAFT marks: help `200`; `/report`, form, POST and receipt `503`. No report id was echoed.
  - Main's SPA renders `555-0199 (demo)` too (`web/src/EmergencyHelp.tsx:11`, `ReportPage.tsx:215`, `SafetyLine.tsx:12`), with **no** member-facing DRAFT mark (`git grep DRAFT main -- web/src` finds only console comments).
  - So FD1c matches main's exposure in content, adds the mark, and widens the reach to clients that run no scripts. See A6.
- **(f) Emergency links and the mark, every page the routes serve**
  - `(tel links in header, DRAFT in header, DRAFT in main)` was `(True, True, True)` on all 18 HTML pages:
    - help, and help with `?return=`;
    - `/report` 406, and `/report` unbound 503;
    - the form 200, and the form with a foreign cookie 503;
    - POST 422, 409, wrong-Origin 403, `text/plain` 415, oversize 413, unknown field 400, no-csrf 403;
    - the receipt 200, missing receipt 503, receipt 406;
    - the unbound form and receipt 503.
  - Every page goes through `page()` → `document()` (`member_front_door.py:237-249`).
  - A bound `GET /report` is a body-less `303`. JSON answers carry no help.
  - **No consent-withdrawal surface is served.** `erase_attempt`, `close_source_mapping`, `rotate_key`, `retire_key` and `rollback_and_wait` have no caller outside `web_attempts.py` (`git grep` empty). See A7.

**3 · The cap and the cleanup.**
- The maker's two sabotages each bite, on fresh exports, running `test_reporting_cannot_be_closed_by_abandoned_attempts`:
  - window filter removed (`web_attempts.py:510-511`): `FAILED (failures=1)`, `AssertionError: 503 != 303 : abandoned attempts closed reporting for good`;
  - cleanup call removed (`:491`): `FAILED (failures=1)`, `AssertionError: Tuples differ: (1002, 0) != (2, 0)`.
- **A third sabotage stays green.** I removed `SET LOCAL ROLE spine_member_web_cleanup` (`app.py:1752`). The witness alone gave `Ran 1 test in 52.640s` / `OK`, and the whole module gave `Ran 12 tests in 52.294s` / `OK`. See A3.
- **Registration under ruling 209:** none. `PROVISIONAL_SETTINGS.md` on main has no `issued_seconds`, `member_web`, `fd1c`, `native`, `attempt` or `issued` row (grep). The branch adds nothing under `exchange/`. The landing owes PS rows for:
  - the 3600 s window (`app.py:1737`);
  - the 1000 cap (`:1736`);
  - the two 30-day clocks per start (`:1715`).
- **The crawler.** The next person gets the 503 page ("Reporting or receipt access is unavailable…"), whose title reads "Receipt cannot be confirmed".
  - That is honest that nothing was received, but it gives no reason and no retry time.
  - The operator learns nothing: `report_entry` swallows it with `except Exception: return unavailable()` (`member_front_door.py:343-344`), with no log line. See A4.

**4 · The web authority and legacy intake.**
- The three witnesses are green within the 12 (item 6).
- **Unlinked under the same generation.** I simulated a rollback cut with `_drains_open = False`, test-only, and drained. Linked state was `(None, 0)`, and the receipt read `200 ['Report receipt', 'The report was initially queued.', 'The current resolution cannot be confirmed.', …, 'DRAFT — not seated']`. That is honest: no false admitted, no false lost.
- After a restart the same receipt is a `503` (read owner refuses the old generation, `app.py` `read_owner`).
- **A lineage contradiction.** I tampered one queued web row's `current_report_id` as superuser, then:
  - a native submit by someone else gave `503`, attempt `('ISSUED', None)`, so the report was not saved;
  - SPA `POST /api/reports` gave `500 Internal Server Error`;
  - SMS gave `200`;
  - the worker drain raised `RuntimeError FD1C_LINEAGE_CONFLICT`;
  - reports delta was `1` (the SMS only).
- So one row blocks the campus's whole `member_web` channel, SPA included, because `app.py:117` uses one channel for both. It does so loudly (500/503), not silently, and every arriving person on that channel is refused. This runs against main's own comment "A poisoned queue row must never take down the ARRIVING member's report (door R2-2)" (`damper.py:805`); the cause is `if lineage_phase: raise` (`damper.py:998`).
- I found no lawful path to it. The state CHECK (`0129:66-81`), the trigger (`:132-135`, which refused my first tamper with `FD1C_IMMUTABLE_LINK`) and the `FOR UPDATE` row lock close the four raises. See A2.

**5 · The migration (`0129`, provisional).** Read whole.
- RLS is ENABLEd and FORCEd (`:91-92`). The policy `tenant_isolation` has both USING and WITH CHECK `tenant_id=spine.current_tenant()` (`:93-95`).
- One trigger, `member_web_attempt_immutable`, is BEFORE INSERT OR UPDATE and ENABLE ALWAYS (`:140-143`). DELETE is unguarded by design (physical-delete).
- The CHECK (`:66-81`) admits COMMITTED or CLOSED only with disposition, commitment, commit time and source.
- `spine_app` gets SELECT, INSERT and UPDATE, no DELETE (`:147-148`).
- The cleanup role is NOLOGIN NOSUPERUSER NOBYPASSRLS (`:154-155`). Its grants (`:156-161`):
  - granted to CURRENT_USER;
  - USAGE on schema `spine`;
  - SELECT and DELETE on `member_web_attempts`, so DELETE on that table only;
  - UPDATE(`state`);
  - SELECT on `retention_clocks`;
  - EXECUTE on `current_tenant()`.
- Its DELETE is an application-role write the access matrix forbids (B1).
- `deletion_rule` must be `"physical-delete"` (`web_attempts.py:184`).
- **`db/apply_harness.py` (+5/−1)** adds the cleanup role to step 4b's not-superuser, not-bypass-RLS check (`:596-600`). This is a gate edit under ruling 64 (`CHECKER_CHANGES.md:3`: entered before it merges, with an ordinary door, a bypass door and a revert). The same applies to the `test_migrations.py` allowance and anchors, journey 1's `SESSIONLESS`, and the access-matrix edit B1 forces.
- **Renumbering to 0130 changes these:**
  - the filename;
  - the self-record `'0129'` (`0129:164`; L3 refuses a mismatch, `test_migrations.py:1515`);
  - the key `"0129"` (`test_migrations.py:159`) and its comment (`:143-144`);
  - the prose `0129` at `apply_harness.py:596`, `app.py:1749`, `:1751`, `web_attempts.py:438` and `test_migrations.py:1375-1376`, `:1739-1741`, `:1758`;
  - "129 migrations" (`:1740`);
  - `ARCHITECTURE_MAP.md:1349` (regenerate).
- The anchors 107 (`:1763`) and 65 (`:1769`) are counts, so a rename does not move them. **Composing with STORE does move them.** My rough measure of STORE's `0129` at `bce53f905` (a comment-stripped regex, not the lint's own stripper, and maybe not STORE's current tip) counts ALWAYS 20, ENABLE RLS 3, CREATE TABLE 4, CREATE ROLE 2. Re-measure after STORE lands. The same goes for the access matrix totals.

**6 · Runs on W at the tip** (`PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4897`, exit status printed separately):

| module | result |
|---|---|
| `test_fd1c_native_gate` | rc=0, `Ran 12 tests in 89.215s` / `OK` |
| `test_journey_1_member_reports` | rc=0, `Ran 1 test in 38.870s` / `OK` |
| `test_tenancy_guard` | rc=0, `Ran 11 tests in 23.589s` / `OK` |
| `test_suite_integrity` | rc=0, `Ran 6 tests in 40.770s` / `OK` |
| `test_migrations` | rc=0, `Ran 10 tests in 0.454s` / `OK` |
| `test_archmap` | rc=0, `Ran 13 tests in 5.858s` / `OK` |
| `tools/archmap.py --check` | rc=0, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` |
| `test_damper` | rc=0, `Ran 57 tests in 23.974s` / `OK` |
| `test_api` | rc=0, `Ran 23 tests in 41.897s` / `OK` |
| `test_console_route_guard` | rc=0, `Ran 9 tests in 0.031s` / `OK` (its subject is `/api/console` only, so the five new routes are outside it) |
| **`test_access_matrix`** | **rc=1, `Ran 6 tests in 17.855s` / `FAILED (failures=3)`. Main export: rc=0, `Ran 6 tests in 17.698s` / `OK`.** |

- **QG-1r's census shape.**
  - Unbound, with her report id in the attempt slot on plain http: `/emergency-help` gave `200`; `/report`, `/form` and `/receipt` gave `503`, each `id-echoed=False`.
  - Bound: `/form` and `/receipt` gave `503`, `id-echoed=False`.
  - None of the four GETs carries her words or ids, so `with_words` and `with_ids == set()` would hold.

**7 · Disclosure.**
- Main's `pii.non_fictional_pii` found 0 hits over all 2318 added lines.
- Over the commit messages it found 1 hit of class email. That is the attribution line: 8 addresses at `anthropic.com`, which is exactly the 8 `Co-Authored-By` trailers.
- Added lines contain one `example.edu` email and two URLs: `http://testserver` and the fictional `https://meridian-ridge.example.edu`.
- No account paths, hostnames or credential shapes appeared, in added lines or messages (grep for `/Users/`, `/private/`, `sk-`, `ghp_`, `AKIA` and `BEGIN … PRIVATE`).
- Phones are 911, 555-0199, 555-0100 and +15550142: the fiction class, which the scan admits.
- The fictional binding's key is minted at runtime (`secrets.token_bytes(32)`), and so is the generation (`uuid4`). `key_id` is the fictional literal class `fictional-v2`. I printed none of these values.

**8 · Facts the landing may and may not claim.**

It **may** claim, re-derived above:
- a no-script form POST lands one report and one card, with a receipt that confirms nothing it cannot;
- a resend, including a concurrent double POST, runs the producer once;
- a fault after the producer and before commit saves nothing and the retry lands once;
- the native pages carry 911, campus safety and facilities as `tel:` links with the mark in both regions (all 18 pages driven);
- only a synthetic campus binds;
- legacy SPA and SMS intake land with the web authority stopped;
- the cap's window filter and the cleanup call are each witnessed by sabotage;
- `check_source` refuses the tip and the ruling-194 re-binding is owed.

It **may not** claim:
- that the gate is green (B1; and see could-not-verify on `test_tenant_coherence`);
- that cleanup "runs as" the RLS-bound role under witness (A3);
- that an abandoned attempt's "form answers 503" as the person's outcome (the POST answers 403, B2);
- that the 3600, 1000 and 30-day values are registered;
- any browser or assistive-technology behaviour, or families 2, 3, 5, 8, 9, 10, 11 or 13;
- that the receipt shows the person's words.

## BLOCKING

**B1. The tip turns a gate module red that main keeps green: `test_access_matrix` fails three times.** On W, `Ran 6 tests in 17.855s` / `FAILED (failures=3)`; on the main export, `OK`.
- `test_NO_application_role_may_WRITE_anywhere`: `('spine_member_web_cleanup', 'spine.member_web_attempts', 'DELETE') : application roles hold WRITE privileges … a writable cell is a design change that needs a decision, not a GRANT.`
- `test_every_GRANTED_cell_is_PINNED_with_a_reason`: `NEW GRANTS appeared that nobody wrote a reason for` (three cells).
- `test_the_TOTALS_are_pinned…`: `AssertionError: 86 != 85`.

The module sits in `packages/spine/tests/` and is swept by the statespec shards, so the landing cannot go green as it stands. The maker did not run it; it was not on the maker's list. The first failure is not a number to bump. The test's own law (`test_access_matrix.py:389-414`) says a reader role that writes "needs a decision". The DELETE-holding cleanup principal (`0129:154-158`) is that design change, and it collides with 0116's "never DELETE" posture that the RULE test holds for `spine_app` (`:416-427`). The cure needs one of two things:
- a recorded decision admitting the cleanup role's DELETE, plus a pinned reason per cell and the totals, as a ruling-64 checker change with its doors; or
- a design without an application-role DELETE.

**B2. A person who composes for longer than the 3600 s window loses their report and their words whenever anyone else on the campus opens `/report` in between, and is told only "The request could not be accepted."** Driven on the tip:
- issue B; at +3601 s another client's `GET /report` returns `303`, and its cleanup deletes B (`web_attempts.py:440-443`; B's row afterwards `None`);
- B's submit gets `403 ['Request unavailable', 'The request could not be accepted.', 'DRAFT — not seated']` (`member_front_door.py:422-424`), with words echoed `False`;
- B's form then gives `503` (and it is served `no-store`), so Back re-fetches a dead page;
- reports delta is `0`.

With no intervening issuance, the same +3601 s submit succeeds (`303`, delta `1`). So whether a slow, distressed, interrupted or assistive-technology-using person's report survives depends on unrelated traffic, including crawlers and prefetchers. Three things the record says are not so:
- The code's own docstring says "its form then answers 503" (`app.py:1691`), and the maker's report repeats it. The person's submission answers 403, not the 503 page with its "use Back to keep any text" guidance.
- The deletion is not needed for the cap cure. The cap witness's own leg proves the window filter alone reopens issuance "even when cleanup removes nothing" (`test_fd1c_native_gate.py:508-518`).
- Before `c20a48f25`, attempts lived until the 30-day clock, so this loss mode was introduced by the cure round.

Measured against "account for distress and interrupted sessions", this fails. Cures to weigh, the hand's choice:
1. Stop window-deleting ISSUED attempts (keep the window in the count only) and accept the storage cost, bounded by the clock.
2. At submit on a missing or ineligible attempt, issue a fresh attempt and re-render the person's posted words in a new form, or at least echo them read-only with the 503 guidance. The words are in that same person's request body.

Option 2 also covers a restart, which today loses composers' words the same way: the 503 path, `eligible` generation check `web_attempts.py:379-380`. A witness that bites must be written first.

## Advisory

- **A1. Landing obligations beyond B1 and B2.**
  - The ruling-194 re-binding of `test_journey_1_member_reports.py` (`65c7ab56…` → `288dffad…`); there is no postimage on the branch.
  - Ruling-209 PS rows for 3600 s, the 1000 cap and the 30-day clocks; none exist on main.
  - Ruling-64 `CHECKER_CHANGES.md` entries for `apply_harness.py` step 4b, `test_migrations.py` (allowance plus anchors), the journey-1 `SESSIONLESS` census and the access-matrix edit.
  - The renumbering list in item 5, with the anchors and access-matrix totals re-measured after STORE.
  - Shard fit: the module took 89.215 s here today, against the maker's 51 s.
- **A2. A lineage contradiction on one queued web row takes down member_web intake for the campus**: native 503 with the report unsaved, SPA 500, worker raises.
  - `damper.py:998` re-raises through `submit_report`'s opportunistic drain (`:805-809`), against main's R2-2 law.
  - I found it reachable only by tampering or a future bug. It is loud, not silent: persons are refused, not told "received".
  - It is not alerting, and the stuck queued report's receipt correctly says "currently queued".
  - Recommend this be a named decision rather than an inherited design (for example, leave the row queued and do not raise into the arriving submission). It is the maker's disclosed open concern.
- **A3. "Cleanup runs as `spine_member_web_cleanup`, held by RLS" has no witness that bites.**
  - Removing `app.py:1752` leaves the whole native module green (`Ran 12 tests in 52.294s` / `OK`).
  - Separately, the role works only because tests connect as the migrating superuser (`0129:156`). Under `spine_app`, `SET LOCAL ROLE` refuses and issuance 503s unlogged (the maker's disclosure).
  - Granting the role to `spine_app` would give it DELETE, which `test_the_RUNTIME_role_holds_exactly_its_RULE` refuses. The activation sheet line (state-note item 4) must name that collision.
- **A4. A closed cap is invisible to the operator.**
  - `member_front_door.py:343-344` swallows the refusal without a log line.
  - The person's page is titled "Receipt cannot be confirmed" though they never submitted.
  - A sustained 1000-per-hour crawler keeps issuance closed indefinitely. This is honest to the person in substance, but nobody learns of it.
- **A5. The receipt carries no words, report id or contact** (by design, family 12). The person gets no confirmation of what they sent. This is a product choice to state, not a defect.
- **A6. Demo numbers on an unbound deployment** (state-note item 3).
  - Every native page shows "555-0199 (demo)" and "555-0100 (demo)" as dialable `tel:` links whether or not a campus is bound.
  - Main's SPA shows 555-0199 (demo) without any mark.
  - FD1c matches main's content, adds the DRAFT mark, and widens reach to clients without scripts.
  - Ruling 201's "a real campus's surface refuses" is enforced by neither; it is the ACT-0/WS-1 gate's job.
- **A7. Untested lifecycle functions land with no caller:** `erase_attempt`, `close_source_mapping`, `rotate_key`, `retire_key`, `rollback_and_wait` (`git grep` outside `web_attempts.py` is empty). Families 2, 3, 8, 9 and 10 have no witness, as the maker disclosed.
- **A8. Composition notes.**
  - `app.router.lifespan_context` is replaced outright (`app.py:1770`). Main has none (`git grep on_event|lifespan` finds only `correction_event_id`), but a later lifespan would be silently overwritten.
  - A direct load of `/emergency-help` now serves the native page. For a person without scripts this is an improvement over main's script-only page.

## Could not verify

- **`test_tenant_coherence` (not run: not in the brief's list).** By reading, it pins governed foreign-key edges at 53 (`:284-285`) and internal RI triggers at 456 (`:386-387`). `0129` adds five governed edges (→`reports` ×2, →`retention_clocks` ×3) and six FKs in all, which I expect to move them to 58 and 480. That is a predicted gate red that I have not run. `test_rls_probe`'s "not probed" check (`:319-321`) may also refuse the new table; I did not run it. Recommend the hand run both before landing.
- Real browser behaviour: whether Back restores textarea text under `no-store` after the 403, scripts-off rendering, keyboard and assistive-technology use (families 1, 11, 13).
- A real dropped connection, and a real lost COMMIT acknowledgement where the commit did happen. My lost-ack drive raised before COMMIT.
- Behaviour under a non-superuser application role. Every run connected as `postgres`.
- STORE's current tip and its exact anchor contributions. Measured roughly at `bce53f905` only.
- The full oracle and CI's Python 3.12 (not run, by the brief).

REFUSED
