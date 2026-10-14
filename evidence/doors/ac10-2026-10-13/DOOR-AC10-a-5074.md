*Saved verbatim by the orchestrating hand from worker 5074's SubagentHandback message (DOOR-AC10-a, the fresh ordinary door over AC-10 at 09c46cbf5; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 02:20 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

DOOR 5074: ordinary door over AC-10 (crash replay and ambiguous provider outcomes). Maker 5021, branch `claude/ac10-crash-5021`, tip `09c46cbf5`, delta `a2eed0dfb..09c46cbf5` (four commits). Report-only. Nothing was edited, committed, pushed or fetched, and no `gh` or provider call was made.

**Verdict: REFUSED, on one blocking finding.** When two reconcilers work the same row concurrently, the code can resend it twice, and one of those resends skips the 15-minute window. Everything else I was asked to check passed: all eleven modules, all eight sabotages, the migration, the beat and journey 3. Details follow.

**Opening (measured).**
- Clock (`date`): start 01:41:48 IST, close 02:17:28 IST, 2026-10-12.
- W's HEAD was `09c46cbf5f6f11f475c7acbbd8c7df8e0f5362a3`. `git status --porcelain --ignored` printed 0 lines at the start and at the close.
- The export was `git archive` of `09c46cbf5`, excluding `sheets`, `exchange/founder-lane` and `exchange/sealed-lane`. Walled names in the tar listing (also counting `*DOSSIER*`, `crucible/ANSWERS*`, `.env`): **0**.
- sha256/16 at the tip match the maker's table: `send.py` 6d1fc92a93e08c6f, 0129 3c5c3cfc97135923, `stranger_sources.json` 8e3ac6471d20793a.
- Every test ran with `SPINE_TEST_WORKER=5074 PYTHONDONTWRITEBYTECODE=1 python3 -P` from the export.
- Where I filtered output through `grep`, I read unittest's own `Ran …`/`OK`/`FAILED` lines, never the pipeline's exit status. The module runs captured `$?` without a pipe.

## Items 1–10

**1. The two modules the maker did not run.** Both are green.
- `test_delivery_receipt_matrix`: `Ran 16 tests in 129.619s` / `OK` (exit 0).
- `test_journey_3_recipient_guided`: `Ran 1 test in 45.324s` / `OK` (exit 0).

**2. The kill harness** (`test_ac10_crash_replay.py`).

*Where each kill point sits.* Each point sits where the floor names it, on one delivery row (one person, one channel). The maker cites main's line numbers; at the tip each `send.py` line is 8 lower, because 0129's docstring added 8 lines.
1. **Before the durable claim.** `_move_hook` fires before the real move when `to == "sending"` (`:190–194`). Its inside variant, `_seal_hook`, fires after the UPDATE and before COMMIT (`:203–209`). Tip `send.py:1025–1027`, main `:1017–1018`.
2. **After the claim, before the call.** `Provider.send` dies on entry (`:234–235`). Tip `:1030/:1033`, main `:1022/:1025`.
3. **Call in flight.** The provider accepts or does not, then dies (`:236–241`).
4. **Provider accepted, before the local record.** `expect == "sending"`, before or inside the transaction. Tip `:1051–1053`, main `:1045`.
5. **Local record, before acknowledgement.** Fires after the accept move commits (`:196–197`), so the worker never reaches `_activate`. Tip `:769`, main `:761`.

*How the kill is injected.* Only through seams the product already has: `send._move` and `send._seal` are patched with `mock.patch.object` (`:279–282`), and the provider is a seam object. The product diff adds no flag. `Killed` is a `BaseException` (`:149`), and the killed worker's connection is closed in a `finally`.

*What each trial asserts* (`:505–544`):
- 2 × people rows exist, and the notice reaches `notice_active`.
- Every row ends on its channel's accept rung (no dropped intent).
- Inside the boundary: exactly one provider send per client ref, and the row's receipt is that send's.
- Beyond the boundary (kill point 4, or point 3 when the provider had accepted) with the message list down: exactly two provider sends for the client ref, `attempt_count` 2, exactly one `delivery.resent_on_ambiguity` seal naming the row, and the receipt is the second send's.

*Where "visible and linked" is asserted.* On the staged chain: the seal's `delivery_id`, read from `spine.event_staging` (`:500–504`). Also on the row, and on the fake provider's log keyed by client ref. So it is not only the fake's list. The folded chain (`spine.events`) is checked only in the beat witness (`:798–803`).

*The run.*
- Summary: `AC-10 crash-replay table — SEED 20261011, 100 trials per point per channel, 1000 rows`, then `Ran 9 tests in 321.393s` / `OK`.
- Outcome counts: **400 driven once / 301 resent once / 151 reconciled from the provider's list / 148 resent, duplicate visible and linked**. These equal the maker's four counts.
- By point:
  - before_claim: 200 driven once.
  - record_before_ack: 200 driven once.
  - after_claim_before_call: 200 resent once.
  - call_in_flight: 46 reconciled / 53 resent visible and linked / 101 resent once.
  - accepted_before_record: 105 reconciled / 95 resent visible and linked.
- My wall time for the whole module was 321 s, against the maker's 157.7 s for the same 9 tests. My other modules also ran 1.5–2× the maker's times.

**3. Sabotages.** Each was applied by an exact-match edit in the export, then restored by `cp` and checked equal with `cmp` (`restored, cmp equal` after every one; final digests 6d1fc92a93e08c6f and 3c5c3cfc97135923).

| Sabotage | Witness run | Result |
|---|---|---|
| S1: window removed | `test_with_NO_receipt…` | red at `:699`, `Tuples differ: (0, 2) != (2, 0)` |
| S1, second witness | journey 3 | red at `:400`, `AssertionError: 1 != 0 : Tam was resent inside the window` (pays part of the maker's owed re-sabotage of ⑤) |
| S2: resend bound removed | same test | red at `:737`, `(0, 2) != (2, 0)` |
| S4: seal not written | same test | red at `:707`, `Lists differ: [] != [('25dd1d09-…', [59 chars], 2)]` |
| S4, end to end | K4 at 100 trials | red at `:575`, `Lists differ: ["20261011:accepted_before_record:sms:0: t[14022 chars]rue"] != []` |
| S5: ended-notice guard removed | `test_an_ENDED…` | red at `:753`, `(0, 2) != (2, 0)` |
| S6: `('outcome_ambiguous','queued')` removed from 0129 | K2, smoke 3 | red at `:568`, `Lists differ: ["20261011:after_claim_before_call:sms:0: [1891 chars]ary'] != []` (the maker's message exactly) |
| (a) a lookup that raised treated as found (`ref = f"lookup-failed-{delivery_id}"`) | the `AmbiguityReconciles` class | **GREEN**, `Ran 4 tests in 26.095s` / `OK`. The hole: no unit witness uses a raising lookup. |
| (a), end to end | K2 at 100 trials | **RED**: `103 failures over 200 trials at after_claim_before_call; the first: ["…sms:2: sms row db89d8a3-… has 0 provider sends (receipt 'lookup-failed-db89d8a3-…') inside the idempotent boundary"`. All 103 list-down trials failed; all 97 list-up trials passed. |
| (b) window 1 s short | window test | red at `:699` |
| (c) `RESENDS_ON_AMBIGUITY = 2` | window test | red at `:737` |

**4. Migration 0129.**
- *Fresh database.* Applied with `db_util.start_db()` (worker 5074, through the test class's `setUpClass`). Newest `schema_migrations` rows: `['0129', '0128']`.
- *The three edges, and only those.* The live trigger has 17 edges against 0089's 14. Live minus 0089 is exactly `('outcome_ambiguous','dispatched')`, `('outcome_ambiguous','gateway_accepted')`, `('outcome_ambiguous','queued')`. 0089 minus live is `[]`. The function-text diff 0089 → 0129 is `+11 -1`, as the header says.
- *Moves driven on a live ambiguous row,* each inside a forced rollback:
  - Refused: sms → `carrier_delivered`, `confirmed_read`, `failed`, `sending`, `endpoint_suppressed`; email → `carrier_delivered`, `failed`. The refusal reads `may not move outcome_ambiguous → carrier_delivered: th…`.
  - Admitted: sms and email → `queued`; sms → `gateway_accepted`; email → `dispatched`. Also email → `gateway_accepted` and sms → `dispatched`: the edges do not check the channel (A5).
  - After the probes both rows were still `('outcome_ambiguous', 1)`.
- *Anchors,* by `test_migrations`' own expressions over comment-stripped text (`strip_comments`, then `ENABLE\s+ALWAYS\s+TRIGGER` and `ENABLE\s+ROW\s+LEVEL\s+SECURITY`, case-insensitive) across all 129 migrations: **106 and 64**, the values the test asserts. 0129 contributes 0 and 0.
- *The allowlist.* `_WEAKENING.findall` over 0129 = `['CREATE OR REPLACE FUNCTION']`, which equals `ALLOWED_WEAKENINGS['0129']`. The entry admits exactly one function-replacement shape in file 0129. That is exactly what the migration contains, no wider and no narrower. L6 cannot name which function is replaced (the same limit as 0109's entry). Behaviourally the live probe shows the replacement adds the three edges and removes nothing.
- *Collisions.* Local branch tips (read-only `ls-tree`) carry **13 distinct `0129_*` filenames in 23 (branch, file) pairs**. None of the other twelve mentions `delivery_moves_are_lawful` (`git grep` per tip over `0129_*` and `013*`).

**5. The product.**
- *Beat order.* `worker._dispatch` runs the reconcile in its own try before `release_deferred` (`worker.py:884–898`). The dispatch organ runs only when the SMS seam is configured (`:1794–1797`). Lifecycle expiry runs before dispatch (`:1789`).
- *Bound with one reconciler.* `attempt_count` increments only on the move into `sending` (`send.py:230–231`), and the bound check reads it (`:1881`). With a single reconciler the bound holds.
- *Degraded lookup.* No `lookup`, or one that raises, gives `ref = None` (`:1866–1868`), so only the window can move the row (`:1877`). Sabotage (a) shows the harness refuses the inverse.
- *No accept rung without provider evidence.* A row reaches an accept rung only on a truthy `lookup` answer. No product adapter defines a send `lookup` today (`grep "def lookup"`: only `triage/handoff_fake.py`, which has another signature and never reaches this path).
- *Ended notice.* The guard at `:1879` reads a state captured before the update (A8). No bytes can go out for an ended notice: `release_deferred` drives only `dispatching`/`notice_active` (`:1185`), and `resume_send` drives only `dispatching` (`:1095`).
- **Can any path resend twice? Yes, under concurrency** (B1). The resend's compare-and-swap checks the state only (`:1905–1909`).
- *Beat witness,* driven on the fresh database with a spy on `worker.beat`:
  - `dispatch.reconcile: {'reconciled': 2, 'resent': 2, 'waiting': 2, 'exhausted': 0, 'raced': 0, 'ended': 0}`. The 2 waiting are my item-4 fixture rows, still inside their window.
  - `chain: {'sealed': 34, 'quarantined': 0, 'anchored': 0, 'anchoring': 'unconfigured'}`, so **quarantined 0**.
  - `errors: {}`, and the witness passed its assertions.

**6. Journey 3's ⑤.**
- *Old ⑤* (main `:372–382`): a direct `UPDATE … SET state = 'queued'` on Tam under `assertRaises(psycopg.errors.RaiseException)`, then `assertIn("may not move outcome_ambiguous → queued", …)`.
- *New ⑤* (tip `:384–409`):
  - `assertEqual(self._rows(notice)[TAM], ("outcome_ambiguous", "the transport died after the bytes left"), …)`;
  - a staged `delivery.resent_on_ambiguity` count for the card asserted `0`;
  - `UPDATE … 'carrier_delivered' … channel = 'sms'` refused, with `"may not move outcome_ambiguous → carrier_delivered"`.
- *Comparison.* The new ⑤ asserts more about Tam's row: it stays ambiguous with its detail inside the window, nothing is resent, and no move above an accept rung is open. It drops only the schema refusal of `→ queued`, which 0129 admits by design. It does not pin `attempt_count` (A4). The S1 run above shows ⑤ bites.
- *Stranger check.* `check_source()` with the tip's contract printed `PASS`. With main's `tools/stranger_sources.json` in its place it printed `Refused source differs from reviewed contract: packages/spine/tests/test_journey_3_recipient_guided.py` (restored and `cmp`-equal afterwards). The journey file's sha256 at the tip is `7c60ec2639b57bd38edc1e76f89b40e3d3e62712ceeeb59c5bd1a5eec5ae40b5`, the new contract value.

**7. The race leg.** `test_workorder.py:229–291` asserts one winner, 99 typed `Refused(in_flight)`, one `work_orders` row and one `workorder.drafted` seal. Only the lease winner reaches `port.create` (`workorder/store.py:225`, after the lease insert), so "winners == 1" measures at most one create call. Through `OwnStore` that is one canonical projection. For a real CMMS, a vendor-side search-then-create (for example a crash after the vendor's create and before our link) is **argued by the comment, not measured**: no vendor search seam exists (`WorkOrderPort`: `create` and `poll` only, `contract.py:301–303`). The diff is 19 comment lines and changes no assertion.

**8. The two forks.** Both are the hand's to settle; neither needs to go to the founder.
- **Fork 1 (after the one resend).** Ruling 131 (`exchange/RULINGS_2026-09-30.md:68–73`, "A human reaches them, under a true word") already answers what a person with an unknown outcome is owed: a last-inch task with its own reason word, the maker's option (a). The word's spelling is the hand's to propose and its sentence the founder's to seat (SR-5). The bound of 1 is a provisional number the hand sets under rulings 72/209 (`RULINGS_2026-09-24.md:425`; `RULINGS_2026-09-30.md:490`). It is engineering, with the record debt in A2.
- **Fork 2 (`mark_ambiguous`/`resume_send` not on the beat).** The sweep threshold is the same class of number rulings 72/209 give to the hand: set it provisionally, register it, the founder may strike it. `exchange/PROVISIONAL_SETTINGS.md` row PS-5 already carries "60 s to call a send unknown" from the send-crash plan v5. So the hand can settle it (the maker's option (a) or PS-5's 60 s) without asking him.

**9. Modules, once each from the export, one per call.** Every module passed.

| Module | Result | Exit |
|---|---|---|
| `test_ac10_crash_replay` | `Ran 9 tests in 321.393s` / `OK` | 0 |
| `test_send_worker` | `Ran 20 tests in 32.308s` / `OK` | 0 |
| `test_cascade_wire` | `Ran 11 tests in 42.366s` / `OK` | 0 |
| `test_workorder` | `Ran 76 tests in 57.461s` / `OK` | 0 |
| `test_migrations` | `Ran 10 tests in 0.525s` / `OK` | 0 |
| `test_schema_immutability` | `Ran 5 tests in 35.864s` / `OK` | 0 |
| `test_tenancy_guard` | `Ran 11 tests in 31.965s` / `OK` | 0 |
| `test_suite_integrity` | `Ran 6 tests in 48.998s` / `OK` | 0 |
| `test_delivery_receipt_matrix` | `Ran 16 tests in 129.619s` / `OK` | 0 |
| `test_journey_3_recipient_guided` | `Ran 1 test in 45.324s` / `OK` | 0 |
| `test_journey_4_maintainer_recovers` | `Ran 1 test in 54.077s` / `OK` | 0 |

- Journey 4 passes, but its bound prose at `:62–63` ("`outcome_ambiguous` is terminal by schema, `delivery.resent_on_ambiguity` has no producer") is **now false** at the tip (A3).
- `python3 -P -B tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- *Person-data guard.* The repository's own `check_person_data` (`evals/check_landing.py`, with `packages/spine/pii.py`, loaded from the export and asked of W's git for `a2eed0dfb..09c46cbf5`): `• person-data: ✓ clean over 1226 added line(s) in 12 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)`.

**10. Close.**
- W's HEAD is unchanged (`09c46cbf5f6f…`), and `status --porcelain --ignored` prints 0 lines. I added no ignored file.
- H's porcelain shows only the hand's five entries.
- `docker ps -a --format '{{.Names}}' | grep -c 5074` printed `0`.
- The export, its tar and my backup copies are deleted.
- Kept in `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/5074/`: run logs and `probes/` (`probe_db.py` holds the B1 reproduction; `run_probe_db.txt` is its output).
- **Slips I disclose:**
  - One shell call began with `cd /tmp 2>/dev/null;` and carried a stray `git -C "…/Work/AI Platform" status` on a path that does not exist (output discarded). That is a `cd` in a command chain, which the brief forbids. It wrote nothing, and I re-ran its `git grep` without the `cd`.
  - For item 8 I read `exchange/RULINGS_2026-09-30.md`, `exchange/PROVISIONAL_SETTINGS.md` and H's untracked `exchange/RULINGS_2026-10-11.md`. None is a walled path. `git grep` runs carried the three wall exclusions.

## BLOCKING

**B1. When two reconcilers overlap, a row can be resent twice, the second time with no window, and the chain records a wrong attempt number.**

*The defect.* `_resend_on_ambiguity`'s compare-and-swap is `… AND delivery_id = %s AND state = 'outcome_ambiguous'` (`send.py:1905–1909`). It checks the state alone. The row's `since`, `attempts` and `notice_state` were read by the reconcile's SELECT (`:1851–1858`) before the per-row lookup and checks (`:1864–1881`). So a reconciler that read the row before another worker resent it, drove it, and had it go ambiguous again finds the state is "outcome_ambiguous" once more, and the update matches.

*Reproduction* (fresh database, worker 5074, `probes/probe_db.py` section `[aba]`):
1. One notice with the provider taking both sends and its list lagging; rows aged 16 minutes, both at `('outcome_ambiguous', 1)`.
2. Reconciler B starts. Its SELECT reads both rows; its `lookup` then hangs (a seam the reconcile calls first, per row) and finally raises.
3. Meanwhile worker A runs the beat's order. Its reconcile prints `{'reconciled': 0, 'resent': 2, …}`. Its `release_deferred` prints `{'accepted': 0, …, 'ambiguous': 2, …}`. After A: `{'email': ('outcome_ambiguous', 2), 'sms': ('outcome_ambiguous', 2)}`.
4. B's lookup is released. B prints `{'reconciled': 0, 'resent': 2, …, 'raced': 0, …}`. After B: `{'email': ('queued', 2), 'sms': ('queued', 2)}`.
5. Seals: `[('email', 2), ('email', 2), ('sms', 2), ('sms', 2)]`, i.e. two `resent_on_ambiguity` seals per row, **both saying attempt 2**.
6. Final drive: `sms: state gateway_accepted, attempt_count 3, provider sends logged for this delivery_id: 3`, and the same for email.

*What this breaks.*
- The code's own claims: "resent ONCE" (`RESENDS_ON_AMBIGUITY`, `:1795–1802`) and "a concurrent reconciler's win is COUNTED `raced` and never written over" (`:1835–1836`).
- Canon B-14's "waits one reconciliation window … before … forces a resend": the second ambiguity was resent at once.
- The proof chain carries a false attempt number.
- On the floor's own words the extra copy is still beyond the provider boundary, visible and linked. It is the bound, the window and the record that fail.

*When it can happen.* It needs two workers on one tenant. Nothing in `worker.beat` serialises them, the claimant is per process (`spine.worker:{pid}`), and the maker's own harness runs 1–3 concurrent `_dispatch` recoverers. No product adapter defines `lookup` today, which narrows the gap between the SELECT and the update to the loop's own per-row time. The predicate is wrong either way.

*The cure* (for the orchestrator to dispatch; I commission nothing): add the values read to the update, `AND attempt_count = %s AND updated_at = %s`, count a miss as `raced`, and add a witness of this interleaving that is red first. The same applies to the ended-notice check (A8).

## Advisory

- **A1. AC-10 is not met by the beat alone; the harness's green depends on operator acts.**
  - Kill points 2–4 recover only through `mark_ambiguous`, and kill point 5 only through `resume_send`. Both are operator acts in the harness (`:466–479`) and neither runs on the beat (`worker.py:196–204`). In production a row stranded `sending` stays there.
  - An exhausted row (`:1881`) neither reconciles nor escalates, so the floor's fourth result is unmet for it.
  - A resend fires at window plus up to one beat (`BEAT_SECONDS` 30), i.e. "within" 15 minutes by at most a beat over.
- **A2. Record debt under ruling 72.** `RESENDS_ON_AMBIGUITY = 1` is not marked PROVISIONAL where it lives and has no row in `exchange/PROVISIONAL_SETTINGS.md`. Ruling 72's rule (that file's line 3) requires both.
- **A3. Prose made false by 0129.**
  - `test_journey_4_maintainer_recovers.py:62–63` (a bound file).
  - `notify/restore_reach.py:98` ("terminal by schema (no outbound edge)").
  - `test_send_worker.py`'s docstring (disclosed by the maker).
  - The harness docstring's `send.py:153/:1018/:1022/:1025/:1045/:761` are main's line numbers, 8 higher at the tip. Line numbers rot (§8).
- **A4. Journey 3's ⑤ does not pin `attempt_count`.** Phones loses Tam on every send, so window-removed plus seal-removed together would return Tam to the same (state, detail) with no seal, and ⑤ would stay green. Pinning `attempt_count == 1` closes it.
- **A5. The edges do not check the channel.** The live trigger admits email `outcome_ambiguous → gateway_accepted` and sms `→ dispatched`. The application maps by channel (`_ACCEPT_STATE`), and 0089's `sending →` edges are channel-blind too, so this matches existing behaviour. A channel predicate would be a strengthening.
- **A6. Unbounded lookups ahead of the release.**
  - Every ambiguous row (waiting, and exhausted forever) gets one `lookup` per beat, before `release_deferred`. There is no per-beat cap and no timeout.
  - This is latent today: no product `lookup` exists. Once a real one lands, a degraded message-list API would stall the held rows' release.
- **A7. The `"reconcile"` key shows more than moves.** It appears whenever any ambiguous row exists (`any(values)` counts waiting, exhausted and ended; `worker.py:909`), not "only when something moved" as the maker's report says.
- **A8. The ended-notice check uses a state read before the update.** A notice ended between the SELECT and the update can still take the resend move and its seal. No bytes go out, but the row is stranded `queued` on an ended notice under a `resent_on_ambiguity` seal. The cure is the same shape as B1's.
- **A9. Kill point 5 in the two-worker variant.** The kill fires in whichever worker reaches the target first. The table does not record which worker died, so a reader cannot tell which trials exercised `run_send`'s missing `_activate`.
- **A10. The L6 re-witness is owed.** The L6 message asks for a `named=` probe in `db/apply_harness.py`. None exists for 0129 (the maker disclosed it as owed). That is the 64(b) door's question; the allowlist's behaviour is judged under item 4.
- **A11. Integration.** Renumbering 0129 must move:
  - the `ALLOWED_WEAKENINGS` key;
  - the matrix's `LAW` path;
  - the model comment;
  - journey 3's prose, which names 0129 (re-binding its stranger digest again);
  - the architecture map.

## Could not verify

- No `db/apply_harness.py` (db-apply) probe was run for 0129; the brief did not admit it.
- The twelve sealed durable boundaries were not read (walled). I cannot say whether "acknowledgement" (the maker maps it to `_activate`) or the notice-level boundaries (`claim_for_send`/`proceed_to_wire`) are among them.
- B1 is shown with threads and a stalled fake lookup in one process, not with two worker processes or a real provider.
- A real provider's `lookup` semantics: none exists.
- The full oracle and CI were not run.
- `test_governed_handoff_races` and `test_fictional_register` were not run (outside my list).
- The ruling-123 question on journey 3's re-binding is the second door's.

REFUSED
