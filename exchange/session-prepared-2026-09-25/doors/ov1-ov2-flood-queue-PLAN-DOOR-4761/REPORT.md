*Saved by the orchestrator from door 4761 (OV-1 and OV-2 flood-queue plan)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4761 — PLAN door on OV-1 and OV-2 (investigator 4754's plan; ruling 160)

## Basis

- **Who I am.** I am door 4761, running as Claude Opus 5.5 at extra-high effort. That is what my definition pins; the founder asked for high, and I am noting the difference. I made nothing I judge here: not the plan, not its probes, not any witness or build, and not EM-2. I spawned no agents and pushed nothing.
- **Tips.**
  - `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e`.
  - `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`. Its local ref is still at that commit.
  - C (the records checkout) is at `7fb00e4b8`. The plan's file there is 519 lines: the brief says 517, and the difference is the orchestrator's two-line "saved by" header.
  - EM-2's branches are in W2's object store:
    - witness tip `8bcfe9b7` on `claude/em2-reserved-word-witness-4747`, built on `aec4670b`;
    - builder commit `ef3c77bd` on `claude/em2-reserved-word-build-4759`.
- **Read whole, in the order the brief sets.**
  - Both briefs.
  - `THE_HANDOFF.md` §2, §3, §4.7, §8 and §8.8, and `TESTING_DOCTRINE.md` whole.
  - `STANDING_AUTHORITY.md` rules 28 and 36–38.
  - `CHECKER_CHANGES.md` preamble, entries 13–24 and their notes.
  - C's `RULINGS_2026-09-30.md`: 122–125, 132, 147, and BATCH 10 (157–160) with the hand's readings.
  - Investigator 4650's report (text and appendix head).
  - The plan, whole, and investigator 4754's own brief.
  - EM-2's builder brief, and EM-2's product diff `8bcfe9b7..ef3c77bd`.
  - Probes `<S>/4754/probe-v1…v3`. The sha256 prefixes `6c6e609c34f3e15a` (diff) and `1e2e35f4bf918ec1` (migration) match the plan.
  - Every product and test file named below, at both tips.
  - Not read: door 4651's lines 21–23. I did not find that file; see Could not verify.
- **Ran (worker 4761, container `spine-intake-test-pg-4761`, one at a time).**
  1. `<S>/4761/runs/door4761_redrive_main.py` over a detached worktree at `aec4670b`; output `redrive_main.out`. My own script.
  2. `<S>/4761/runs/door4761_probe_design.py` over a detached worktree at `d3c31be4`, plus 4754's code diff (it applies to r17's blobs `e0f931d0`/`f4b48470`) and my own migration written from §1.1's text; output `probe_design.out`. The migration copy is `<S>/4761/runs/0129_door_4761_probe_never_deleted.sql`, sha256 `dde2786f…`.
  3. `evals/statespec_shards.py`: `discover()` and `partition()` imported, never `main()`.
- **Clock.** Start 22:45:42 IST (`date`); re-drive finished before 23:02:52; design probe finished before 23:05:55; closure 23:11:53 IST.

## Findings, by charge

**1. The failure, re-driven by me at `main` as the restricted role (verbatim).**
- **Role.** `current_user=spine_app`, `session_user=postgres`, `rolsuper=false`, `rolbypassrls=false`. `has_table_privilege(...,'DELETE')=false`, `UPDATE=true`.
- **The flood.** 20 `POST /api/reports` all answered `[200,"admitted"]`. Then:
  - ordinary: `{"disposition":"queued","card_id":null,"report_id":null,"emergency_redirect":false,"safety_line_elevated":false}`;
  - emergency-worded: the same body with `"emergency_redirect":true`.
- **The drain.** After a real `waited_s 61.0`, `headroom 20`. `worker._connect(restricted)` then `drain_tick` raised:
  - `InsufficientPrivilege` sqlstate `42501`, `world:false`, "permission denied for table intake_overflow";
  - with `__context__` the same class and message (the poison arm's DELETE over the transfer's DELETE).
  - Counts unchanged: `queue 2, reports 20, quarantine 0`.
- **Next submissions.** Ordinary and emergency-worded both answered `500 "Internal Server Error"`. Neither was stored: `[0,0]` in reports and in the queue.
- **Real worker.** `python -m packages.spine.intake.worker` exited `1`; stderr ends `psycopg.errors.InsufficientPrivilege: permission denied for table intake_overflow`.
- **Owner control.** `drain_tick` → `{"drained": 2, "swept": 0, "expired_keys": 0, "age_seconds": null}`, then `queue 0, reports 22`. The next app-role POST answered `admitted` and was stored once.
- **Verdict.** Every leg of the plan's §0.1 holds.

**2. The scrub.**
- **Measured at the tip plus the design, as `spine_app`.** A transfer leaves the row with `drained_at` set, `payload {}` and `source_channel NULL`. `report_id` equals the drain's answer. `row_to_json` holds neither the words nor the contact. The report is stored once.
- **The store's refusals.**
  - Un-mark and payload rewrite: `RaiseException P0001` with the guard's sentence.
  - DELETE: `InsufficientPrivilege 42501`.
  - Marking without scrubbing: `CheckViolation` on `intake_overflow_a_finished_row_holds_no_words`.
  - Finishing to a random report: `ForeignKeyViolation` on `intake_overflow_finished_names_its_report`.
- **Every copy, answered.**
  - The payload is removed in the transfer's own transaction.
  - The generated channel becomes NULL.
  - The lane (`priority`) stays. It is derived from the words and is also on the report; F1 asks about it.
  - Content keys are an unsalted digest in `intake_meta`, not bound to the queue row. They are written only for arrivals below the cap and not tripwire-held (a burst-deferred row has one, a cap-queued row does not). They expire 60 s after the last hit and are swept by every worker tick under the lawful `intake_meta` DELETE. The plan never mentions them (A6).
  - **The quarantine's copy is the one that outlives a report.** For a dead-lettered row that a human later re-admits, `readmit_quarantined` (`damper.py:1264-1338`) sets only `reconciled_*`. `staging_row.payload` keeps the words and contact beside the new report, outside crypto-shred, indefinitely. This is pre-existing and outside ruling 160's queue scope. But the plan's §2 line "For a dead letter, the quarantine is the one home" is not true after a re-admission (A5).
  - Physical residue (dead tuples and TOAST until vacuum, WAL and backups) is identical to the DELETE design and is not addressed by it.
- **My own attack.** As `spine_app`, `UPDATE … SET drained_at = now(), payload = '{}'` on an **active** row returned `rowcount 1`. The row is now terminal with no report and no dead letter (`[true, {}, null, 0]`). The capability to destroy an active row's words by UPDATE predates OV-1, but OV-1 makes the result terminal and invisible to every reader (A1).

**3. "Active" read the same everywhere.**
- **Census.** My own `git grep` of product code at r17 finds exactly the plan's readers and writers:
  - `damper.py`: claim, backlog, INSERT, three DELETEs, sweep, age;
  - `worker.py`: two reads;
  - `console.intake_backlog` via `console/queue.py:187` (already filters `drained_at IS NULL`);
  - `db/apply_harness.py:1988-2031`.
  - Nothing else in product code reads the table. The test census also has `packages/spine/tests/corpus/channel_shapes.json` (2 lines, notes only), which the plan omits; it is harmless.
- **Measured at the tip over 2,000 old finished rows plus two active rows (after `ANALYZE`).** All six reads ride their indexes, with no `Seq Scan on intake_overflow` and no `Rows Removed by Filter`:
  - `claim` and `queued_channels` and `still_queued`: `intake_overflow_claim_by_channel`;
  - `backlog` and `age`: `intake_overflow_age`;
  - `unchanneled_claim`: `intake_overflow_unchanneled`.
  - Also: `overflow_age_seconds = 0.87` and the sweep took `1` row.
- **At base, over the same kind of rows.** Age `10800.0` s; an app-role `campus_email` arrival answered `overflowed`; the owner's sweep dead-lettered `20` finished rows.
- **Verdict.** The generated channel is NULL once the words are gone, which is why the sweep's `AND drained_at IS NULL` is required. The plan says so.

**4. Crash points, races, lock order, and the configuration class.**
- **Two drainers.** Three rounds of four concurrent app-role drainers over 30 poison rows and 10 valid rows each: `errors []`, `dead_letters 30`, `max_per_row 1`, `finished 40/40`, each valid report exactly once. This is probabilistic.
- **The route and the drain, at SQL level.**
  - The route's UPDATE was seen waiting on the drain's row lock at 0.1 s. After the drain committed, it updated 0 rows, the guard did not fire, and it read the row as finished with the report id.
  - Reversed: while the route held the row, the drain skipped it (`0`). Afterwards it drained the row (`1`), and `rendered_at` survived the finish.
- **Lock order.** In product, one channel's drainers are already serialized by the advisory lock. The route never takes that lock, and the drain only locks its own new card, so no cycle exists.
- **Mixed versions.** At base (the old code):
  - the owner's sweep turns finished rows into empty dead letters (the plan names this);
  - **not named by the plan:** an old arrival path counts finished rows as backlog. With 20 of them present, every unverified arrival of the tenant is queued instead of admitted (A2).
- **D6, the configuration class.**
  - An RLS `WITH CHECK` refusal measured as `InsufficientPrivilege 42501` ("new row violates row-level security policy").
  - In the drain every write's tenant comes from the claim's parameter, never the payload. So any 42501 there is configuration.
  - No migration or package raises 42501 by hand: `git grep -i "42501\|insufficient_privilege"` finds only a comment in 0048.
  - So `InsufficientPrivilege` alone is right for the ruling's words.
  - Residual: schema-skew classes (42703, 42P01) still file as poison. This is pre-existing and is D6's second option; it should be named in the `WORLD` comment.
- **W2(c) at the tip.** With INSERT on reports revoked: `InsufficientPrivilege` "…table reports", the row active with its payload, quarantine `0`.

**5. Nothing is deleted.**
- No grant moves. `DELETE` as `spine_app` → 42501.
- The owner's `DELETE` of a finished row succeeds, which is the residual in D1. The ruling's text binds the runtime, and D1 routes the owner's power to F1. I agree.
- **Growth.** 2,126 rows at the tip after OV-2's columns: heap 253,952 B, primary key 90,112 B, `intake_overflow_render_token_key` 90,112 B. The plan's F1 figure (≈105 + 40 B per row) is from before OV-2 and leaves out the token and its unique index (A7).

**6. OV-2's render receipt.**
- **Authenticity.** A 122-bit token, returned only in the submitter's POST answer. It is not in `submit_report`'s return (so the console's re-admit cannot leak it), not granted to `spine_console_owner`, and not copied into `staging_row`.
- **Rate.** None, and the plan says so honestly: §5.0 forbids person-keyed limits. Each call costs one indexed UPDATE and at most one SELECT and one seal.
- **What an attacker can do.** With a token, seal an unshown render. That is the same exposure as the admitted route, whose key the open queue serves. Without a token, nothing: one flat body for every refusal.
- **The receipt.** It is bound to the queue row and carried in the transfer's transaction; I measured the lock behaviour above.
- **Adding the columns over finished rows.** `ALTER … ADD COLUMN render_token … DEFAULT gen_random_uuid(), UNIQUE, ADD COLUMN rendered_at` over existing finished rows: no error, the guard was not fired by the rewrite, and 122 of 122 tokens were distinct.
- **"Not recorded."** The honest state is the card staying `engaged`, not `rendered_at NULL`. After the drain, a post-back seals through the finished path and leaves the row's `rendered_at` NULL. So F4, as the plan states it, is true only for post-backs that arrive before the drain (A3).
- **The session-less pin.** Journey 1's `SESSIONLESS` (r17 `:182-208`) and its docstring's "five" (`:74-75`) move, under ruling 123. EM-2's builder re-binds the same file and `tools/stranger_sources.json` first (A8).

**7. Instruments.**
- **Migration corpus.** The ALWAYS anchor 106 (r17 `test_migrations.py:1731`) moves to 107; the RLS anchor stays at 64. `_WEAKENING` matches `DROP\s+INDEX`, so three allowances are needed, in file order, on 0010's precedent (`:1224`).
- **Tenant pins.** 53 → 54 (`test_tenant_coherence.py:285`) and 456 → 460 (`:387`). 4754's probe outputs show exactly `54 != 53` and `460 != 456`.
- **The seven incumbent moves** (four in `test_damper`, three in `test_drain_worker`; the probe shows those reds) each keep their property with "active" in place of "absent". EXPLAINing `_AGE_SQL` in place of a copy is a strengthening.
- **`test_tenancy_guard`.** Every new statement carries `tenant_id = %s` after `WHERE`, which `_SCOPING` requires.
- **`test_schema_immutability`.** It derives the ENABLE ALWAYS census from `ALTER TABLE … ENABLE ALWAYS TRIGGER`, and §1.1's spelling matches. The new function is not in `_INSERT_ONLY_FNS`, so the table stays out of the INSERT-only class. That is green by reading only; neither 4754 nor I ran it (A9).
- **File owners.** EM-2's product commit touches:
  - `damper.py`: imports, `priority_of`, `submit_report`;
  - `intake.py`: `engages`, the hold in `intake_report`;
  - `app.py`, `quarantine_read.py`, `tripwire.py`.
  - It is built on `main`, not r17. Its owner order for journey 1 and `stranger_sources.json` is missing from the plan (A8).

**8. Witnesses.**
- **First reds I drove at base.**
  - W1: the `drain_tick` ERROR above.
  - W2(c): the chain names `intake_overflow`, then `reports`, and quarantine is 0.
  - W2(e): `overflowed`.
  - W3: age 10,800 s.
  - W2(a) rests on reading plus 4754's measurement.
  - W2(b) rests on reading: the sweep's DELETE is unconditional and `spine_app` has none.
- **W5 and W6.** Their stated first reds are unlikely to be the first. At r17 no token exists (no field, no column), so construction errors or W6's 10 s lock-wait bound come first (A10).
- **Signal (S2).**
  - W1 refuses the age sabotage, as the plan says.
  - W1 does not refuse the backlog sabotage (landed 2 + queued 2 < 20), so W2(e) keeps its signal.
  - W1's finish sabotage bites through re-claimed duplicate reports.
  - Finish-first in the poison arm has no deterministic witness (A11).
- **Partition, imported at r17.** `test_drain_worker` → shard 6, `test_damper` → 5, `test_deflection_channel` and journey 1 → 1 (with `test_confession`). The HEAVY margin is 122,065 vs 130,807 bytes, as stated. A new module moves 0 modules (`test_zz_new`) to 148 of 153 (`test_aa_new`); the plan's "52 to 100" is not that range (A10).
- **Seconds.** About 109 s on shard 6, 2 s on shard 5 and about 110 s on shard 1. The cap is `run_evals.py:267`'s `timeout=1800` over the whole statespec command. The r17 oracle ran 12:27:18Z–12:49:17Z (1,319 s) for every gate. The cost is acceptable, and the real waits keep the end-to-end tests honest (D5). Per-shard headroom is under Could not verify.

**9. Forks and buildability.**
- F1–F5 are rightly the founder's, and the plan resolves none of them.
- F4 and F5 need a sentence each (A2, A3), and a possible sixth fork on the quarantine's copy (A5).
- The plan's line numbers for `app.py`, `Holds.tsx`, `test_access_matrix` and ARCHITECTURE cite `main`. The build is on r17 (for example `deflection_rendered` 412 vs 411, the Holds sentence 380 vs 365).
- With the advisories applied, a maker can build from the plan without asking anything.

## What a person sees

- **Reporter on the web during a flood.** The incumbent queued banner, or the deflection's queued paragraph. At `main` under the restricted role, "it will be picked up" is false (measured). OV-1 makes it true: the design drains as `spine_app` (measured).
- **Reporter after the flood.** At `main`: "Not received. The send failed…" (500), even for an emergency-worded report, with no deflection screen (measured). After OV-1: "Received." or the deflection screen.
- **Operator.** Backlog counts already read only active rows; after OV-1 they fall as the beat drains. After OV-2:
  - a queued emergency card whose page posted reads `contact_attempted`;
  - one whose page did not stays `engaged` under the incumbent sentence F2 names.
  - The Quarantine card still says "destroyed" (F3).
- **Maintainer.** The beat line is unchanged. A missing permission ends the worker with a traceback naming the table (measured: "permission denied for table reports").
- **No new word** reaches a member or an operator.

## BLOCKING

**None.**

## Advisory

- **A1. The store does not tie a report-less finish to its dead letter.**
  - Measured: `spine_app` finishes an active row with no report and no quarantine (`rowcount 1`), so the words vanish terminally and silently.
  - Cure: a deferred constraint trigger requiring a dead letter for a finish with `report_id` NULL (0110's index serves the lookup), or name the residual in §2 and in the register entry.
- **A2. §1.3 and F5 miss the old arrival path.**
  - Measured at base: with 20 finished rows present, an old process queues every unverified arrival of the tenant.
  - F5's runbook line should require that no old API process serve alongside new code once a row is finished, not only that the worker stop.
- **A3. State F4 truly.**
  - A post-back after the drain seals at the post-back's time and leaves `rendered_at` NULL.
  - The "not recorded" state is the card's `engaged`, not the row's `rendered_at`.
- **A4. The plan's list of words to correct is incomplete.** These become false with the build:
  - `damper.py:914-918` ("REMOVED");
  - `:955-960` ("deleted moments later … last chance");
  - `:994` ("DELETES");
  - `:1170-1181` ("WHEN THE PERSON REPORTED IS NOT IN THE RECORD": `enqueued_at` now stays on the finished row);
  - `test_console.py:1005-1011` ("Drainage is a DELETE"; "no production writer").
  - Each needs a dated line.
- **A5. The quarantine keeps a copy after a re-admission.** A re-admitted dead letter keeps the words and contact in `staging_row` beside the report. Correct §2's "one home", and bring it to the founder as a fork: should re-admission scrub the quarantine's payload in its own transaction?
- **A6. Name the content keys in the scrub census.** Say why they are not the queue's to scrub: an `intake_meta` digest on a 60 s clock, swept by the tick.
- **A7. Re-measure F1's cost with OV-2's columns.** At my scale the token's unique index costs about as much as the primary key (90,112 B each at 2,126 rows).
- **A8. File owners and EM-2.**
  - EM-2 is built on `main` and must reach r17 before OV-1's builder starts.
  - EM-2 re-binds journey 1 and `tools/stranger_sources.json`, so the owner order for those two is EM-2 → OV-2.
  - OV-2's refusal-first digest is taken over EM-2's bytes.
  - §Basis item 3's "not established" is now answered: witness tip `8bcfe9b7`, builder commit `ef3c77bd`.
- **A9. Add modules to the builder's done list.** Add `test_schema_immutability`, and `test_tenant_coherence`'s full run, to OV-1's list.
- **A10. Correct two predictions.**
  - W5 and W6's first reds will be construction errors at r17: order each witness so its first red is an assertion, or record the actual first red.
  - The new-module move count depends on the name (measured 0 to 148 of 153), not "52 to 100".
- **A11. Seal failures and the finish-first order.**
  - A failure inside the drain's seal files a valid, rendered report as poison, and the receipt does not survive into the quarantine or re-admission. Say so, or carry `rendered_at` in `staging_row`.
  - Finish-first in the poison arm has no deterministic witness; only 0110's `UniqueViolation` belt refuses a reversion. Accept that in writing or add a two-connection schedule.

## Could not verify

- `db/apply_harness.py` under the change: it hard-codes the shared `spine-scratch-pg`, which is not mine to touch.
- Per-shard statespec timings at `d3c31be4`: a green capture does not print them.
- The governed handoff (0127) accepting a queued web report through the fold: not driven by me or by 4754.
- OV-2's route, page and seal as code: I measured only the SQL-level mechanics. W4–W7 are designed, not run.
- `test_schema_immutability`: green by reading only.
- Door 4651's lines 21–23: no 4651 report on the overflow unit turned up in C's `doors/` by filename or grep. The investigator's brief cites only `remaining-public-code-frontier-4651.md`, which I did not open.
- A Gate A login (a real `spine_app` session, not `SET ROLE`) reading the console queue.

## Closure

- Container `spine-intake-test-pg-4761`: absent after both runs (`docker container inspect` exit 1). The second run's volume `2d2a3d45be01…` is gone (`volume inspect` exit 1). The first run's removal used `db_util`'s `docker rm -f -v`; the machine's volume count moved with other agents' work, so I cannot attribute it.
- No process of mine is running.
- Both scratch worktrees are removed (`git worktree list | grep -c /4761/` → 0).
- I wrote only under `<S>/4761/runs/`.
- **My slip, disclosed:** one shell call chained `cd /private/tmp && python3 -c "import psycopg, fastapi…"`. It touched no tree, and I did not repeat it.
- The harness refused nothing.
- Cost: about 417,617 tokens by the harness counter (14,976,486 after reading the briefs → 14,558,869 at closure).

SAFE
