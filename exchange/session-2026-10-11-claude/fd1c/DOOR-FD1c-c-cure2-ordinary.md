*Saved verbatim by the orchestrating hand from worker 4915's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:02 IST, 2026-10-11. Disclosure: the text below is the door's own; nothing added or removed.*

# DOOR FD1c cure round 2, ordinary (behaviour and the human journeys), worker 4915

**What I reviewed.** Branch `claude/fd1c-python-4908` at tip `138247d9d4e612a50c222105170344838bb5474e`: seven commits over `3cc18d0e4`. I built none of it. I read all three files the brief named: maker 4908's report, door 4897's and door 4898's. Every run used `git archive` exports under `scratchpad/4915/` (`tip`, `sab_b2`, `sab_a2`, `sab_clause`), with the walled paths deleted unopened (`ls` shows they are absent). All runs used `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4915`, one module per shell call. My container is removed (`docker ps -a | grep -c 4915` returns 0). W is untouched: `git status --porcelain --ignored | wc -l` returns 0 and HEAD is unchanged (07:00 IST by `date`). Python here is 3.14 and CI runs 3.12, so this is not the same oracle.

## Mandate

**1 · B2 (slow composer).** I drove it on my own container (driver `drivers/drv4915.py` `test_b2`). Verbatim output:
- `B2 other GET /report at +3601s: 303`
- `B2 slow row after other's issuance: ISSUED`
- `B2 ISSUED rows before/after other's issuance: 1 2`
- `B2 ISSUED rows around a direct cleanup() at +3601s: 2 2`
- `B2 slow POST: 303 True` (the redirect is the composer's receipt)
- `B2 reports delta: 1`
- The receipt is 200: "initially admitted … A current admitted report is confirmed".

Door 4897's original loss no longer happens.

`grep -n "DELETE FROM" web_attempts.py` finds two statements, and I read both:
- `:431` is the clock DELETE. It removes rows whose metadata clock has expired, and ISSUED rows whose issued clock has expired.
- `:777` is `erase_attempt`, which has no caller.

Nothing deletes at the window. The window lives only in the count (`:505-515`).

The clock DELETE still removes expired attempts. I made a clock that expires after 3 s and confirmed it with `B2 test clock expired: True`. On it I put one ISSUED row (with a *running* metadata clock) and one COMMITTED row with the same expired issued clock. After the next issuance the output was `expired-clock ISSUED row: None | COMMITTED row on the same expired issued clock: COMMITTED | slow's committed row: COMMITTED`.

I put the window DELETE back in the `sab_b2` export and ran the witness `test_a_slow_composer_keeps_the_report_when_someone_else_issues`. It went red: rc=1, `Ran 1 test in 16.973s` / `FAILED (failures=1)`, `- (403, None)`. The witness bites.

**2 · A2 (lineage tamper).** I drove it with `test_a2`, tampering a fresh queued row before each surface:
- **Native:** `A2 native POST: 303 True | delta: 1 | q1 quarantined: 1 | q1 linked: 0`.
- **SPA:** `A2 SPA POST /api/reports: 200 admitted | delta: 1 | q2 quarantined: 1`. Door 4898 got a 500 here.
- **SMS:** `A2 SMS: 200 admitted | delta: 1 | q3 still queued: 1`.
- **Worker:** `A2 worker drain raised: FD1C_LINEAGE_CONFLICT`, and the row was still queued and not quarantined.
- **Logs:** the only app log line is `ERROR:packages.spine.intake.damper:queued report quarantined on a receipt-lineage failure: tenant=<uuid> channel=member_web overflow=<uuid> refusal=RuntimeError`. Checked for story, contact, cookie and csrf: `False False False False`.

I also sabotaged the guard back to `if lineage_phase:` on `sab_a2`. The witness went red: rc=1, `Ran 1 test in 16.648s` / `FAILED (failures=1)`, `(503, None) != (303, …)`.

**The seam.** At `damper.py:1002`, only WORLD exceptions still raise on the opportunistic path (`:1015`; WORLD is defined at `:142-143`). Every other exception in the lineage phase is quarantined. That includes failures that come from the owner, not from the row:
- `FD1C_LINEAGE_POLICY` (`web_attempts.py:756-758`);
- `Unavailable`/`Expired` from the association clock check (`:759`), which sits outside the `try` at `:744-750`;
- anything a source owner raises.

So yes: by construction, a report that is not poison can be quarantined. I drove it with an owner that cannot associate on the drain's call only (`test_owner`):
- the queued report's receipt went from "The report is currently queued." to "The current resolution cannot be confirmed.";
- `q4 quarantined: 1`, with reason `undrainable intake_overflow row: RuntimeError`;
- the arriving report landed (303, delta 1).

**What that means for the person.** The receipt stays honest: it shows the initial "queued" and "cannot be confirmed". The report can be recovered by a named operator through `GET /api/console/quarantine` (`console_api.py:702`) and `POST …/readmit` (`:787`), which runs `readmit_quarantined` (`damper.py:1146`). I drove that: `A2 readmit: admitted | delta: 1`. But the attempt is never relinked (`q4 linked after readmit: (None, 0)`), so the receipt says "cannot be confirmed" for good. What the person is told after a restore is the founder's reserved T1 question (`damper.py:1226`).

Under this tree's binding, the only owner is a constant lambda (`app.py`, `source_owner=lambda …: source`). So outside tampering this path cannot be reached today. See A1.

**3 · A4 (log line).** `member_front_door.py` has exactly one `logging` call (`:351`). `web_attempts.py` has none.
- Unbound: `WARNING:…member_front_door:native issuance refused: tenant=None refusal=Unavailable`.
- At the cap, with a query string and a cookie sent: `…tenant=<uuid> refusal=Unavailable`.
- The query string appears only in the test client's own `INFO:httpx` line, which the server does not emit.
- The cap witness asserts the exact `logged.output` (`test_fd1c_native_gate.py:532-535`).

**4 · B3 (help route).**
- `test_health_seam` is green (below), and it includes `/emergency-help` serving the SPA shell (`test_health_seam.py:561`).
- I drove all three states (`test_b3`; the export has no `CONSOLE_DIST`). In each one, `GET /emergency-help` gave 404, so the native route no longer answers it, and `/report/emergency-help` gave 200 with the native title, DRAFT, and header link `['/report/emergency-help']`.
- The page-list witness asserts every page's header link (`:456`) and the form's `?return=` link (`:477`).
- `git grep emergency-help` in `member_front_door.py` finds only `:243`, `:289`, `:322` and the comment `:320`. `app.py:1628` is main's SPA-fallback docstring, and it is true again.
- **Stated, not blocking:** the native help route is still served on every deployment, bound or not. I drove it: 200 unbound, and 200 under the non-synthetic tenant (`non-synthetic bound? False`).

**5 · A8 (test cleanup).**
- `addClassCleanup(cls._restore)` is the first line of `setUpClass` (`:115`), ahead of everything that can raise.
- `_restore` (`:143-150`) runs when `setUpClass` fails.
- I ran the maker's driver once (a copy at `drivers/a8_driver.py`, using a path variable in place of the cwd): `Ran 0 tests in 16.159s` / `FAILED (errors=1)`, then `origin leaked: False | binding leaked: False`.
- **But it leaves the container running:** `container after: spine-intake-test-pg-4915 Up 15 seconds`. It also leaves `cls.conn` open. I removed my own container. See A4.

**6 · Prose.** I checked every sentence the maker lists against the code. Each one is true.
- One sentence is now false in practice: the quarantine log says "quarantined" even when the quarantine rolls back (A2).
- The cap witness's comment at `:538-540`, "even when cleanup removes nothing", is now trivially true. Door 4916's lane.
- Grepping "abandoned", "window", "deletes", "503" and "shadow" found nothing else made false.

**7 · Runs on the export** (rc printed separately):

| module | rc | result |
|---|---|---|
| test_fd1c_native_gate | 0 | `Ran 15 tests in 51.291s` / `OK` |
| test_journey_1_member_reports | 0 | `Ran 1 test in 22.007s` / `OK` |
| test_damper | 0 | `Ran 57 tests in 20.428s` / `OK` |
| test_health_seam | 0 | `Ran 31 tests in 17.018s` / `OK` |
| test_api | 0 | `Ran 23 tests in 36.537s` / `OK` |
| test_suite_integrity | 0 | `Ran 6 tests in 35.345s` / `OK` |
| test_access_matrix | 1 | `Ran 6 tests in 16.237s` / `FAILED (failures=3)` |
| test_stranger | 1 | `Ran 34 tests in 1.445s` / `FAILED (errors=44)`. `uniq -c`: `44 Refused: source differs from reviewed contract: packages/spine/tests/test_journey_1_member_reports.py` |

The three access-matrix failures are exactly the ones expected (founder item 13), nothing more:
1. `test_NO_application_role_may_WRITE_anywhere`, on `('spine_member_web_cleanup','spine.member_web_attempts','DELETE')`.
2. `test_every_GRANTED_cell_is_PINNED_with_a_reason`, on three cells (DELETE and SELECT on attempts, SELECT on `retention_clocks`).
3. `test_the_TOTALS_are_pinned…`, failing `6 != 5 : the role count moved to 6`.

**8 · Disclosure.**
- `non_fictional_pii` over the 239 added lines found `[]`.
- Over the commit messages it found `['email']`. That is exactly 7 `<local>@anthropic.com` addresses, matching the 7 `Co-Authored-By` trailers.
- The added lines contain no emails, phone numbers, account paths, hostnames, URLs or credential shapes (grep for `/Users/`, `/private/`, `/home/`, `sk-`, `ghp_`, `AKIA`, `PRIVATE`, `password`, `localhost`, `127.0.0.1`, `http`).

## BLOCKING

**None.**

## Advisory

- **A1. The opportunistic drain quarantines failures that come from the owner, not from the row.**
  - Driven above: a queued report whose payload is valid goes to quarantine. The recorded reason, `undrainable intake_overflow row: RuntimeError` (`damper.py:1035`), is false about that payload. This is 0100's lesson again.
  - Every ordinary arrival during a real owner outage would empty the member_web queue into quarantine. The cost is one named-human re-admit per report, and receipts that never relink.
  - It cannot be reached under this tree's constant owner; it must be fixed before a real source owner binds.
  - **Cure:** on the opportunistic path, quarantine only failures that belong to the row (`FD1C_LINEAGE_CONFLICT`, `FD1C_LINEAGE_STATE`). For `FD1C_LINEAGE_POLICY`, `Unavailable`/`Expired`, or any exception from `_source_owner`, log ids and the class, leave the row queued, and `break` the opportunistic loop without raising. The arriving report still lands, and the worker still raises.
  - Write the witness first: an owner returning `None` only on the drain's call (report and overflow both set) must leave the overflow row queued, with quarantine count 0 and the arriving POST at 303.
- **A2. The quarantine log can describe a quarantine that never happened.**
  - The ERROR at `damper.py:1017-1022` is emitted inside the arriving submission's transaction.
  - Driven with a broader patch that also failed the arriving attempt's own commit: the log printed "queued report quarantined…", the POST returned 503 with delta 0, quarantine count was 0, and the row was still queued `(None, 1)`.
  - Nothing is lost, but an operator would search for a quarantine row that does not exist.
  - **Cure:** word it as "quarantining … (commits with the arriving submission)", or log after the outer commit.
- **A3. Log reach.**
  - The damper line, emitted during a native POST and the SPA POST, carries an overflow id: an internal queue id belonging to another person's report. It is not person-data, but the brief's "no ids" is not literally met. The hand can accept it, because the operator needs that id to find the row.
  - Separately, `member_front_door.py:351` writes one WARNING per unauthenticated `GET /report` on an unbound or capped deployment, so the volume is unbounded. Rate-limit or sample it at activation.
- **A4. A failed `setUpClass` still leaves the container running and the connection open** (driven above; pre-existing, and the same pattern as other modules). **Cure:** add `cls.addClassCleanup(db_util.stop_db)` right after `start_db()` and `cls.addClassCleanup(cls.conn.close)` right after the connect. Then `tearDownClass` can go.
- **A5. The witness `test_an_abandoned_attempt_leaves_with_its_issued_clock` cannot see the issued-clock clause.**
  - Its row uses one expired clock as both issued and metadata clock (`:625-629`), so the metadata clause alone deletes it.
  - I removed `OR (a.state='ISSUED' AND c.clock_id=a.issued_clock_id)` on `sab_clause`, and the witness stayed green: rc=0, `Ran 1 test in 16.104s` / `OK`.
  - The binding passes `attempt_clock, attempt_clock` (`app.py:1738`), so the clause has no effect today. A real binding with separate clocks would make it matter.
  - **Cure:** insert the row with `metadata_clock_id = AUTHORITY._profile.metadata_clock_id` (running) and the expired clock as `issued_clock_id`, as my drive did. The clause sabotage then turns it red.
- **A6. The tampered attempt's receipt names another person's report.** After quarantine, q1's receipt read "A current admitted report is confirmed…", because the tampered `current_report_id` points at someone else's report. This is the tamper's own effect and is the same before the cure. It sits behind door 4898's A4 boundary: `spine_app` can write a NULL link.

## Could not verify

- CI's Python 3.12, the full oracle, a real browser, and a non-superuser runtime role (every connection was `postgres`).
- A real source owner. A1 and A2 are driven only with a test patch.
- Door 4916's lane (the count pins, the flipped cap leg, journey 1's census row). I did not judge them.
- **Slips, disclosed:**
  1. One `cd "$S/sab_b2" &&` in a command chain (gated by `&&`; it ran in the sabotage export).
  2. One `python3 -I` call ignored `PYTHONDONTWRITEBYTECODE` and wrote 3 `__pycache__` directories into my `tip` export, which `cp -R` copied into the three sabotage exports. All 12 are removed; none were in any worktree.
  3. My driver runs had the primary worktree as cwd. The driver puts the export first on `sys.path`, and the behaviour I observed exists only in FD1c code, which main does not have. The primary worktree's `git status --short` is unchanged from the session snapshot.

SAFE does not mean the gate is green. Until founder item 13 and the ruling-194 re-binding land, the tree stays red on `test_access_matrix` and `test_stranger`.

SAFE
