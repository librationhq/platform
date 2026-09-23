# SOURCE-REVIEW — candidate02 ("shared-finalization" cure), independent door

**Door:** an independent review session (Claude Code, model claude-fable-5-1), spawned
as a delegated agent and therefore **report-only under THE LAWS**. This door authored
**none** of candidate02, none of the original candidate, and none of the prior
SOURCE-REVIEW it re-tests. It built nothing in this repository. It writes exactly one
file: this one. Nothing was imported, executed, or run — static reading, stdlib
hashing, `ast` parsing and `difflib`/`diff -u`/`patch` only. No database, no docker, no
network.

**Repository tip at start:** `git rev-parse --short HEAD` → `c484288` (matches the
brief's required tip; working tree carried one untracked, unrelated directory
`exchange/living-loop-runtime-restoration-2026-09-24/`, not opened). All nine
candidate02 files are tracked at `c484288` with no working-tree difference
(`git ls-tree -r c484288 -- …/candidate02/`; `git diff c484288 -- …/budget-integration-preparation/` empty).

**Subject:** `exchange/inference-attention-2026-09-23/budget-integration-preparation/candidate02/`
— `captured_finalization.py`, `pipeline.py`, `worker.py`, their `.patch` files,
`BINDINGS.json`, `STATIC.json`, `CHANGES.md`.

**What it must cure:** the two P1 refusal findings of the prior independent review at
`../SOURCE-REVIEW.md` (sha256 `6d204d1fdd27c5c5335f5252c871d31e2881f6941725a1b84a8a578606484d35`,
re-hashed by this door — prefix `6d204d1f` as the brief states): (1) unresolved
finalization custody could suppress raw-card visibility indefinitely; (2) a rollback or
closed-status failure during owner exit / final close-state observation could replace
the original process-control exception.

**Severity scale used:** P0 = person-risk, false success, or a path that silently
loses an owned outcome; P1 = would change the verdict; P2 = weakens evidence/quality;
P3 = polish. Below the bar: noise (recorded as such).

Findings are appended below **in the order found**, each with severity, file + symbol
(by name, never line number), claim, evidence, consequence, smallest cure. The
accounting section and the verdict close the file.

---

## Findings (in order found)

### F1 — P3 — `candidate02/worker.py.patch` (empty) names no base
- **Claim tested:** CHANGES.md: "worker.py is byte-identical."
- **Evidence:** `worker.py.patch` is 0 bytes (sha256 of the empty string,
  `e3b0c442…`). `candidate02/worker.py` sha256 `5ea625bb…` **equals** the predecessor's
  `../worker.py` (`5ea625bb…`). The predecessor's own `../worker.py.patch` (5,204 bytes,
  header `--- exchange/inference-whole-pass-2026-09-23/candidate04/worker.py`) shows the
  predecessor worker is **not** source11's `candidate04/worker.py` (`7c8d9185…`, per
  `BINDINGS-v11.json` `selected_product_modules`). So "byte-identical" is true **only
  against the predecessor**; the empty patch carries no `---`/`+++` header to say so.
  The lineage is recoverable from `BINDINGS.json`
  `historical_predecessor_metadata.artifacts."worker.py.patch"` (5,204 bytes,
  `3064026f…`), which I re-hashed.
- **Consequence:** a reader of the patch alone cannot tell which base "unchanged" means;
  a reviewer who assumed source11 would be misled.
- **Cure:** one sentence in CHANGES.md ("byte-identical to the predecessor's worker.py,
  which carries the predecessor's 5,204-byte patch over source11 candidate04"), or a
  two-line header in the patch.

### F2 — P2 — `pipeline.py::reconcile_fictional_runtime`, claimant-exit `finally` restructured; the first selected control is no longer guaranteed to propagate
- **Claim tested:** the retained source comment in that block — "First selected control
  propagates only after the bounded cleanup opportunity. Retained slots cannot replay it
  next beat." — and the brief's item 4 ("on every path").
- **Evidence (both quoted from the files):** predecessor —
  `finally: try: with owner.lock:owner.active=False / finally: if control is not None: … raise control`.
  candidate02 —
  `finally: try: <final checkpoint loop> / finally: with owner.lock:owner.active=False / if control is not None: … raise control`.
  The predecessor's inner `try/finally` placed `raise control` in a `finally` that ran
  even if `owner.active=False` raised. In candidate02 `owner.active=False`, the
  `observed_controls` marking and `raise control` sit in one block: a control raised at
  `with owner.lock:` (contended `Lock.acquire` is interruptible on POSIX) or during the
  `for slot in observed_controls` loop propagates **instead of** the already-selected
  first control, and `slot.control_observed` is not set, so that slot's control is
  re-selected on the next beat — the exact replay the comment says cannot happen.
- **Reachability:** only an **asynchronous** control between adjacent statements. The
  worker installs flag-setting SIGINT/SIGTERM handlers (`worker.py::_install_signal_handlers`
  sets `_STOPPING`; no `KeyboardInterrupt` is raised), so in the product process this is
  undeliverable; it is reachable in a bare harness or by a trace-based injector at that
  line (the mechanism TEST-DRAFT-PLAN item 8 and the prior review's discriminator name).
- **Consequence:** a lost or reordered control signal at shutdown/beat exit and a
  possible second delivery of a slot control next beat; no durable state, custody or
  card outcome is touched.
- **Severity reasoning:** I considered P1 ("a claimed guarantee not delivered"). I hold
  P2 because the window admits only an asynchronous control the worker cannot deliver,
  nothing owned is lost, and the cure is the predecessor's own structure. A stricter
  door may hold P1; the successor should carry the cure regardless.
- **Cure (two lines):** inside the inner `finally`, restore
  `try: with owner.lock:owner.active=False` / `finally: if control is not None: … raise control`.

### F3 — P2 — `worker.py::_understand` (unchanged) + `pipeline.py::reconcile_fictional_runtime`: the visibility cure reaches only cards owned by a **retained finalization**; other cards stay behind `captured_backpressure` for as long as any debt persists
- **Claim tested:** brief item 3 — "by any path".
- **Evidence:** `_understand` calls `reconcile_fictional_runtime` first and, when the
  returned `pending` tuple is non-empty, returns `captured_backpressure` **before**
  `_pending_cards` and `_open_retained_cards`. The new checkpoints iterate
  `owner.finalizations` only. A card with an open head and **no** retained owner (e.g.
  `_land_for_a_human`'s `contextlib.suppress(Exception)` swallowed an ordinary failure
  before `begin` registered one; or the head predates a restart) gets its landing from
  `_recover_durable_head_owned` — which this early return never reaches while another
  card's finalization debt is retained. Cards still in `received` never start.
- **How long debt persists in candidate02 (bounded paths):** `writer_not_drained` is
  bounded by the server-side `statement_timeout`/`lock_timeout`/`transaction_timeout`
  that `_DeadlineConnection.open` sets (≤ the ≤5 s deadline) once the client socket is
  closed; unresolved visibility retries every beat; a permanently failing close still
  leaves the checkpoint attempted (`reconcile` runs the final checkpoint in `finally`).
  **Unbounded, disclosed:** "Slow old cleanup can exhaust this new window and defer
  conclusion recovery" (rounds' own `cleanup_deadline` and receipts' own 5 s connection
  deadline precede the finalization reconcile each beat), and an exact-read mismatch
  (a competing conclusion under the same identity) is refused forever by design.
- **Why not P1:** the accepted direction (`RAW-VISIBILITY-DESIGN.md`) scopes the cure
  to "the actual retained collection; do not add an unbounded scan of all tenant
  cards" and keeps `_understand` refusing new inference during debt; the prior refusal's
  required correction names "the existing current-head … raw-card visibility path",
  which exists only for cards with a head. For the finalization's **own** card the
  suppression is cured (see Drive 3). This is a residual to be named, not a refusal
  finding left uncured.
- **Consequence:** during persistent debt on card A, an open-head card B without an
  owner is not landed by the worker, and new `received` cards are not started, until A's
  debt resolves.
- **Cure:** none required in this candidate; name the residual in CHANGES.md's limits
  and add "open head without retained owner while another card's debt is retained" to
  the qualification discriminators.

### F4 — P3 — `captured_finalization.py::_write`, `checkpoint_visibility`, `_reconcile_outcome`: `error_kind`/`visibility_error` record the **last** exception's class while the **first** propagates
- **Evidence:** each outer `except BaseException as exc:` does
  `primary = _preferred(primary, exc)` (first control retained) and then
  `owner.error_kind = type(exc).__name__` (last wins). For body `SystemExit` A followed
  by rollback `KeyboardInterrupt` B, A is raised and `status()['error']` says
  `KeyboardInterrupt`.
- **Consequence:** diagnostic only; `fictional_recovery_status` can name a secondary
  control/error.
- **Cure:** set the field only when the selection changes
  (`if _preferred(primary, exc) is exc: owner.error_kind = …`), in the three sites.

### F5 — P3 — redundant visibility observations per beat
- **Evidence:** per retained finalization per beat, `checkpoint_visibility` runs up to
  **four** times (top loop of `reconcile_fictional_runtime`; start of `reconcile`;
  `finally` of `reconcile`; `finally` of the claimant), and **two** times per live
  `execute`. When due and inside the window, each run opens a fresh libpq connection
  (`_DeadlineConnection.open`), enters `tenant_transaction`, takes the card/head locks
  (`_admit` `FOR UPDATE`, `_head` `FOR UPDATE`, `_pass` `FOR SHARE`) and re-lands
  idempotently — also when `visibility_status` is already `visible`.
- **Consequence:** bounded by the shared window; extra lock traffic against humans;
  not a correctness defect (the maker frames it as re-observation).
- **Cure:** a per-visit flag so one observation per beat suffices once
  `visible`/`excluded` is confirmed.

### F6 — P3 — `pipeline.py::_land_the_card` behaviour change for legacy callers is stated as new behaviour, not as a change
- **Evidence:** predecessor `_land_the_card` inserted the `understand.card_landed`
  event **before** the `UPDATE`, and when `rowcount == 0` and the card was not
  `triage_review` it **raised** `ValueError('the landing found the card in … the
  deadline promise did NOT reach the operator')` (and when already `triage_review` it
  returned True having inserted a **duplicate** event). candidate02's
  `_land_the_card_owned` returns False for any state outside
  `understanding`/`triage_review` and emits no event when already in review.
  `STATIC.json` `legacy_run_pass_AST_unchanged: true` is correct (verified), but
  `_run_pass`'s observable behaviour on that path changed through its callee.
- **Consequence:** the new behaviour is the design's ("Human/terminal/superseded states
  receive no effect") and is better; the raise→False change is undisclosed as a change.
- **Cure:** one sentence in CHANGES.md.

### F7 — P3 — `captured_finalization.py::execute` drops exception chaining when the typed accounting observation replaces an ordinary primary
- **Evidence:** predecessor: `raise owner.accounting_error from exc`; candidate02:
  `if owner.accounting_error is not None and (primary is None or isinstance(primary, Exception)): primary = owner.accounting_error` — the ordinary failure of the
  error landing (e.g. the deadline timeout, an unknown COMMIT) survives only as
  `error_kind`.
- **Cure:** set `__cause__` (or keep `from`) before `raise primary`.

### F8 — P3 — `execute`'s writer clamp near the landing deadline: consequence undisclosed
- **Evidence:** `first = min(deadline, owner.landing_deadline) if time.monotonic() < owner.landing_deadline else deadline`. An ordinary end-of-pass finalization that
  begins within roughly its own execution time of `started_at + 4.5 s` receives that
  remainder as `statement_timeout`/`lock_timeout`/`transaction_timeout`, is cut with an
  unknown outcome, and is concluded by the recovery claimant a beat later
  (`_reconcile_outcome` → probe → exact read → `_write(recovering=True)` on the same
  request); the worker records that pass as a failure and the walk's routing step for
  that beat is skipped. The `finally` checkpoint lands the card in the remaining window.
- **Consequence:** no durable outcome is lost; the design (no thread/timer) chose this
  trade; CHANGES.md states the clamp but not this effect.
- **Cure:** state it; add "live conclusion beginning ~100 ms before the deadline" to the
  discriminators.

### F9 — P3 — `pipeline.py::_finalize_captured` → `retire` raises after a successful `execute`
- **Evidence:** `retire` requires `_retirable`; when past the landing deadline with
  `visibility_status == 'deferred'` (window exhausted), or when the deadline crosses
  between the `finally` checkpoint and `retire`, a **committed** conclusion raises
  `FinalizationUnavailable` out of the pass; `run_pipeline` → `_land_for_a_human`
  returns early (finalization retained) and the worker logs
  `understand: FinalizationUnavailable`. Next beat `reconcile` → checkpoint →
  `_reconcile_outcome` (acknowledged + committed short-circuit) → retire.
- **Consequence:** a false **failure** for one beat, never a false success; custody
  intact.
- **Cure:** in `_finalize_captured`, treat a non-retirable committed owner as retained
  and return, or document.

### F10 — P3 — `STATIC.json` import-graph numbers carry no definition
- **Evidence:** my `ast.walk` over the 79 bound files counts **422** absolute
  `from … import` statements, **1** relative, **125** `import` statements; STATIC.json
  says 424 / 2. `unresolved_imports: []` — under my definition (bound alias or prefix,
  stdlib, or psycopg) `pydantic` is unresolved: imported by two **source11-bound**
  modules (`packages.spine.understand.contracts`, `packages.spine.understand.runs`), not
  declared in the sealed `packages/spine/pyproject.toml` (psycopg, fastapi, uvicorn,
  procrastinate), pinned in the qualification runtimes'
  `requirements.proposed.txt` (`pydantic==2.13.5`), and a transitive dependency of
  fastapi. Pre-existing, not introduced by candidate02.
- **Cure:** state the counting method and what "resolved" means (venv vs declared).

### Noise (recorded, not counted)
- Async windows between `owner.active_thread = threading.get_ident()` /
  `owner.visibility_active_thread = …` and the following `try:` in `_write`,
  `checkpoint_visibility`, `_reconcile_outcome`: a control there leaves the marker set,
  and every later checkpoint/reconcile refuses that owner forever. Undeliverable in the
  worker (flag handlers); same shape as the predecessor.
- `_reconcile_outcome` PID probe: a reused PID owned by a background process with a
  NULL `usesysid` fails `_require(all(v is not None …))` every beat — the design's
  accepted "unknown metadata is unresolved"; visibility still checkpoints.
- In `execute`, an ordinary failure of the **first** checkpoint skips `_write` for that
  call (the conclusion is written by recovery next beat). Both need the same card/head
  locks and connection, so the failure sets nearly coincide.
- `_preferred` re-states the first-control rule already inlined in `_DurableRound.cancel`
  and the worker's shutdown selection; a module-local helper is acceptable.

---

## Drive 1 — CHANGES.md disclosures and limits, re-derived

| # | Maker's claim (CHANGES.md) | Verdict | Evidence |
|---|---|---|---|
| 1 | "The predecessor remains byte-for-byte preserved." | **true** | predecessor `BINDINGS.json` `4e7927c1…`, `SOURCE-REVIEW.md` `6d204d1f…`, helper `406aa7e5…`, pipeline `4ceb234f…`, worker `5ea625bb…` — all equal to the hashes the prior review recorded. |
| 2 | Writer and exact-read bodies retain their first exception before actual rollback | **true** | `_write` and `_reconcile_outcome` wrap the body inside `with tenant_transaction(...)` in `try/except BaseException: primary = _preferred(primary, exc); raise`. |
| 3 | Exit and cleanup failures select the first process control; a later control outranks an ordinary primary but cannot replace an existing control | **true as scoped (helper)**; see F2 for the pipeline claimant exit | `_preferred(primary, secondary)`: `secondary if primary is None or (isinstance(primary, Exception) and not isinstance(secondary, Exception)) else primary`. |
| 4 | Close and closed-status observation separately guarded, including the final observation; a failed observation retains custody | **true** | `_close_slot`: `conn.close()` in its own `try`; `closed = conn.closed; _require(closed)` in a second `try`; the slot is cleared only `if closed:`. |
| 5 | The visibility owner follows the same rule; early returns cannot bypass propagation of a selected cleanup control | **true** | `checkpoint_visibility` early `return`s are inside `try`; its `finally` runs `_close_slot(...)` then `if primary is not None: raise primary`; same in `_reconcile_outcome` (`return False` on `writer_not_drained`). |
| 6 | `FinalizationOwner` retains the original absolute landing deadline and a separate visibility connection/status | **true** | fields `landing_deadline`, `landing_seconds`, `visibility_connection`, `visibility_active_thread`, `visibility_status`, `visibility_error`; `begin` requires finite values, `landing_seconds > 0`. |
| 7 | Visibility uses the exact original handle and a separate real short owner, never the writer's connection | **true** | `checkpoint_visibility` opens `_DeadlineConnection.open(dsn, deadline)` into `visibility_connection`; `_require(owner.active_thread is None …)`. |
| 8 | Factored raw-card operation retains current-handle checks and actual card/head/pass locks; checks base in the same owner; one `card_landed` event only on an actual `understanding→triage_review` transition; True without an event when already in review | **true** | `_land_the_card_owned`: `_effect_is_current` → `pass_basis.assert_current_effect` → `_admit` (`spine.cards … FOR UPDATE`), `_head` (`… FOR UPDATE`), `_pass` (`… FOR SHARE`); then `SELECT base … FOR UPDATE`; `return True` on `triage_review`; `UPDATE … RETURNING card_id` then the `INSERT`. |
| 9 | Human/terminal/superseded states receive no effect | **true** (change from the old raise undisclosed — F6) | `row is None or row[0] not in ('understanding','triage_review') → return False`; `_effect_is_current` False → False. |
| 10 | Legacy callers retain head exclusion and recheck it after the card lock; legacy pass algorithm otherwise AST-identical | **true** | `_effect_is_current` (state None) → `_assert_legacy_unclaimed`; rechecked after `FOR UPDATE`; `_run_pass` `ast.dump` identical to the predecessor; `enter_security_admission` is documented reentrant. |
| 11 | Live `execute` uses one shared five-second opportunity; writer clamped to the earlier 4.5 s landing deadline when ahead; due visibility first, checked again with remaining time on return/unwind | **true** | `deadline = time.monotonic()+5.0`; `first = min(deadline, owner.landing_deadline) if … else deadline`; checkpoint before `_write` and in `finally`. |
| 12 | Recovery claimant fixes one five-second window for all new finalization/visibility work, gives due visibility first opportunity, keeps round→receipt→finalization order | **true** | `finalization_deadline = time.monotonic()+5.0` at entry; order in `reconcile_fictional_runtime`: checkpoint loop → lease-close observation → rounds (`cleanup_deadline`) → receipts → finalizations (`reconcile(..., deadline=finalization_deadline)`) → final checkpoint loop. |
| 13 | The final checkpoint uses remaining time only | **true** | same `finalization_deadline`; `checkpoint_visibility` returns `deferred` when `time.monotonic() >= deadline`. |
| 14 | No new worker invocation or second backpressure loop; worker.py byte-identical | **true against the predecessor** (F1) | AST 0 changed/0 added/0 removed; sha equal. |
| 15 | Receipt/round scheduler and its own windows not redesigned | **true** | `cleanup_deadline=time.monotonic()+5.0` (rounds) and the receipt `_DeadlineConnection.open(persistence_dsn, time.monotonic()+5.0)` unchanged. |
| 16 | Slow old cleanup can exhaust this new window and defer conclusion recovery; raw visibility has its independent initial opportunity | **true** (disclosed; F3) | rounds/receipts run between the first checkpoint loop and the finalization reconcile. |
| 17 | Cleanup of an inactive original writer still gets an opportunity after a visibility failure even if that wait consumed the window | **true** | `reconcile`: `_close(owner, primary)` runs unconditionally before the `time.monotonic() < deadline` gate. |
| 18 | Closes only the known inactive owned resource, never another active owner; close is no proof of COMMIT/noncommit | **true** | `_close_slot(owner, 'connection', …)` only; `reconcile` requires `owner.active_thread is None`; outcome resolves only via `_reconcile_outcome`'s probe + exact read. |
| 19 | Visibility cleanup uses its own slot; retirement requires both slots drained and a confirmed visible/excluded observation when due | **true** | `_retirable`: both connections None, both thread markers None, status in (`committed`,`not_stopped`), and `time.monotonic() < landing_deadline or visibility_status in ('visible','excluded')`. |
| 20 | Unknown writes retain the original identity/basis; successful raw visibility never clears outcome debt; confirmed visibility is a last observation, not continuous knowledge | **true** | `checkpoint_visibility` touches only `visibility_*`; `_read_exact` compares identity/payload/basis/run map. |
| 21 | After drained-old-backend and locked absence, the fresh budget decision retains exact replay before current policy | **true** | SQL `record_fictional_budget_stop`: `IF prior IS NOT NULL THEN RETURN prior; END IF;` precedes the policy branches. |
| 22 | Typed `BudgetNotStopped` in recovery: unused budget ID abandoned; fresh ordinary protected-review conclusion `build_failed=PassReconciliationRequired` with actual queue basis, retention, same-owner head/human effect | **true** | `_body(recovering=True)`: `previous_conclusion_id`, `conclusion_id = uuid4()`, `budget_result = None`, `Request('ordinary', build_failed='PassReconciliationRequired')`, `read_fictional_pass_queue_basis`, `finish_pass`, `retain_fictional_pass_queue_basis`, `_effect`. |
| 23 | No inference restart, fake run, budget cause, provider call, usage or health sample invented | **true** | SQL not-stopped / accounting-unavailable branches `RETURN` before any `INSERT`; `_body` reads evidence only; `literal` degraded only via `r.build_failed`. |
| 24 | A known never-entered first body has the existing separate safe path | **true** | `_reconcile_outcome`: `writer_birth is None and phase == 'registered' and intent is None` → `_close`; `_write(..., recovering=True)` without the PID probe. |
| 25 | A previously acknowledged no-stop owner cannot be retired by recovery as if inference resumed; committed acknowledged owners never repriced | **true** | `reconcile` returns `status == 'committed' and _retirable`; the short-circuit is `owner_exit_acknowledged and status == 'committed'` only; a `not_stopped` owner goes through probe → absent → fresh ordinary conclusion. |
| 26 | Dependencies remain source11's composition/registry/attempt and the qualified budget/Q5 schemas; source12 not silently adopted; no schema or grant change | **true** | see Drive 7. |
| 27 | The existing valid-terminal disposition producer already supports `identity_unavailable` and `current_binding_unavailable` | **true (in the SQL recipe, not the Python helper)** | absent from `inference_terminal_store` (`candidate01/helper.py`); present in `spine.fictional_terminal_disposition` and the `nonpositive_reason` CHECK of `exchange/inference-whole-pass-2026-09-23/candidate06/schema.sql`, which the bound recipe (`rehearsal-v2/PREPARATION.json`) lists. |
| 28 | "The narrower remaining gap is a transient acceptance/current-use refusal not durably represented before rollback …" | **unverifiable statically** | design statement about a producer that does not exist. |
| 29 | Remaining limits (restart proof, drain/ACK races, `_owned`/`DeadlineConnection` multi-control, timing, AC-5, held lawful lock) | **true as limits** | consistent with what this door found; nothing in the source contradicts them. |
| 30 | "No target import, SQL, tests, instrument, runtime, Git/canon or parked work." | **true** | no `.sql`, no launcher, no tests in candidate02; `execution_enabled: false`; nothing outside `exchange/` touched. |

**STATIC.json**, item by item: `source_changes` lists reproduce **exactly** by
`ast.dump` comparison (captured_finalization: changed 9 / added 5 / removed 0 /
unchanged 9; pipeline: 3 / 1 / 0 / 56 top-level `def`/`class`; worker: 0 / 0 / 0 / 33);
`worker_bytes_unchanged` true; `legacy_run_pass_AST_unchanged` true;
`budgets_AST_unchanged` true (the `BUDGETS` assignment node is identical);
`schema_delta` false; `source12_adopted` false; `execution_enabled` false;
`predecessor_ref_occurrences` 100 / `predecessor_distinct_paths` 96 reproduced against
the predecessor `BINDINGS.json` (98 re-hash OK, 2 absent driver files);
`proposed_module_count` 79 reproduced; import counts — see F10.

## Drive 2 — BINDINGS.json and patches

- **Pairs** (any dict carrying both `path` and `sha256`): **111 occurrences, 107
  distinct paths**. Re-hashed with `hashlib.sha256` and compared with the declared
  `bytes`: **109 verified, 0 mismatched, 2 absent** — the two `driver_sources_read`
  paths under `/private/tmp/libration-living-loop-runtime-a616srbn/venv/…/psycopg/`
  (the directory exists, the venv does not). No listed path fell inside a wall (sheets,
  founder-lane, sealed-lane, DOSSIER, crucible/ANSWERS, .env, libration-campaign/build,
  Libration Docs — filtered before opening).
- **Driver semantics nevertheless verified:** the locally installed
  `psycopg/transaction.py` (10,060 bytes) and `connection.py` (19,666 bytes) hash to
  **exactly** the pinned digests `f89cce45…` and `5dfacd2e…`; read, not imported.
  `_exit_gen` catches only `Exception` in rollback (a `BaseException` during rollback
  propagates and replaces the body exception at the `with`), `_commit_gen` assigns
  `COMMITTED` before sending COMMIT, `__exit__` returns `FAILED`/False when the native
  connection is bad — the facts the record relies on.
- **Patches:** `pipeline.py.patch` (6,978 bytes) and `captured_finalization.py.patch`
  (17,440 bytes) both declare base `../<file>` (the predecessor) and target
  `candidate02/<file>`. `difflib.unified_diff(n=3)` reproduces each **byte-exactly**;
  applying each with `patch` to a copy of its base reproduces the target's sha256
  (`d53165b4…`, `00ef6a30…`). The system `diff -u` output differs from the patch bodies
  only in hunk layout. `worker.py.patch`: see F1 — the claim "unchanged from base" is
  true for base = predecessor `worker.py` and false for base = source11
  `candidate04/worker.py`.
- **Predecessor binding** (`predecessor_binding`, `4e7927c1…`, 24,177 bytes) and
  **predecessor refusal** (`6d204d1f…`, 8,259 bytes) hash as declared.

## Drive 3 — Refusal finding 1 (indefinite suppression of raw visibility)

**Cured for the finalization's own card.** Raw visibility is its own custody
(`visibility_connection`/`visibility_status`/`visibility_error`, separate thread
marker, separate `_DeadlineConnection`), never the writer's connection, and it is
attempted at every opportunity the design named:

- **Live call:** `execute` checkpoints before the writer (no-op `not_due` before the
  landing deadline) and in `finally` with the remaining window, on return **and** on
  unwind, including after a control (the design's "bounded opportunity before
  propagation").
- **Every beat:** `reconcile_fictional_runtime` checkpoints each tenant finalization
  **first**, inside the 5 s window, before rounds/receipts can consume it; `reconcile`
  checkpoints again at its start and in `finally`; the claimant checkpoints again in
  its `finally`. The transition is idempotent under the head/card locks
  (`assert_current_effect` then `SELECT … FOR UPDATE`), emits one event only on the
  actual transition, and a superseded head or human/terminal state yields
  `excluded`, which is retirable.
- **The refused counterexample** (interrupted pre-pass owner → drained old owner →
  locked absence → below/no-cap): `_body(recovering=True)` no longer parks the owner in
  `not_stopped_after_recovery`; it abandons the budget UUID and commits an ordinary
  `understand.pipeline_degraded` / `triage_review` conclusion with
  `build_failed='PassReconciliationRequired'`, whose same-owner `_effect` moves the card
  to `triage_review`; `_retirable` then requires the visibility observation, and the
  owner retires. No inference resumes; nothing is invented.
- **Stuck owner:** while a writer thread is live the runtime is `active` and the
  claimant reports `runtime_busy`; the writer is bounded by `_DeadlineConnection` (client
  `wait` deadline **and** server `statement_timeout`/`lock_timeout`/`transaction_timeout`
  = remaining ms), after which `execute`'s `finally` checkpoint runs. A writer whose
  close failed keeps its slot; `reconcile` retries `_close` **after** the failed
  checkpoint so its own lock cannot block the next beat's visibility (CHANGES.md
  paragraph 4 — verified).
- **Unknown-COMMIT outcome:** custody stays `unconfirmed`; the checkpoint never reads
  or changes it; visibility proceeds once the old backend's locks lapse (bounded as
  above).
- **Restart:** RAM custody is lost by design (disclosed incomplete); the unchanged
  worker `_recover_durable_head_owned` lands an aged `understanding` card through the
  same `_land_the_card` on the first beat after restart, when no new debt yet exists.
- **Residual:** F3 — cards **not** owned by a retained finalization remain behind
  `captured_backpressure` while any debt persists; within the accepted design's scope.

## Drive 4 — Refusal finding 2 (first process control preserved)

**Cured in `captured_finalization.py` on every path I traced:**

- Body control A → rollback control B (`tenant_transaction` → psycopg `_exit_gen` lets
  B propagate): `_write`'s inner handler stores A **before** the `with` exits; the outer
  handler computes `_preferred(A, B)` → A; `_close(owner, A)` cannot replace a control
  (`_close_slot` raises only `selected is not primary`, and `_preferred(control, x)` is
  always the control); `raise primary` → A. Custody: status `unconfirmed`, phase
  `body_entered`, `writer_birth` kept — the next beat probes and reads exactly.
- Ordinary body error → rollback control: `_preferred(E, C)` → C (a new control
  outranks an ordinary error — the agreed rule).
- Close raises control C1 then `conn.closed` observation raises C2: `_close_slot` keeps
  C1, leaves the slot set (custody retained), raises C1 when no primary; with a control
  primary it raises nothing. The final `conn.closed` read is inside its own handler and
  the clearing decision uses the captured local, not a re-read (the prior review's
  second escape).
- Same structure, verified, in `checkpoint_visibility` (visibility slot),
  `_reconcile_outcome` (probe outside the inner handler is still inside the outer
  handler; early `return False` cannot bypass a cleanup control), `reconcile`
  (`_preferred` at every boundary; `_close` and the final checkpoint run even after a
  control; a control skips `_reconcile_outcome`), `execute` (the typed accounting
  observation may replace only an ordinary primary).
- **Not cured — regressed — in `pipeline.py::reconcile_fictional_runtime`'s claimant
  exit:** F2 (P2), a microsecond window for an asynchronous control only.

## Drive 5 — Unknown-COMMIT honesty

No path infers success or non-commit from driver status, a closed connection, or an
absent row alone:

- `_acknowledged` requires a normal `with` return **and** `pgconn.status == OK` **and**
  `info.transaction_status == IDLE` (the last ReadyForQuery after COMMIT); it is the only
  route to `owner_exit_acknowledged`. `Transaction.status` is not consulted.
- `_DeadlineConnection.wait` closes the socket on timeout ("leaves commit unknown, not a
  fabricated rollback"); `_write` leaves `status = 'unconfirmed'`.
- `_reconcile_outcome` establishes the old backend's disappearance or rebirth
  (`pg_stat_activity` by exact `(pid, datid, usesysid, backend_start)`, same database
  and role required; NULL metadata refused) **before** the exact read, and the exact read
  runs after `spine.lock_fictional_queue_pass` (`cards FOR UPDATE`, `heads FOR UPDATE`,
  `passes FOR SHARE`) via `_pass_arguments`; only "gone/reborn **and** locked absence"
  permits a fresh identity. A present row must match identity, literal, run map, route,
  retained basis, recorded gate and existing payload (`_same_existing_payload`), or the
  owner is refused (kept), never overwritten.
- `visibility_status` becomes `visible`/`excluded` only after `_acknowledged` on the
  visibility connection.
- Recovery writes keep the same request (ordinary) or, for budget, re-decide under a
  fresh identity only after proven noncommit — a fresh decision by design.

## Drive 6 — Windows and clocks

- The **5.0 s** the new code uses is the product's existing short-owner budget: it
  already appears at the receipt reconcile `_DeadlineConnection.open(persistence_dsn, time.monotonic()+5.0)` and the rounds' `cleanup_deadline`. The **4.5 s** is
  `BUDGETS['card_landing_seconds']` (AST-identical). `BEAT_SECONDS = 30`,
  `CARDS_PER_BEAT = 10` unchanged. No clock is invented.
- `landing_deadline = state.started_at + BUDGETS['card_landing_seconds']` is fixed once
  in `begin` from `_PassState.started_at` (the pass's recorded monotonic start) and is
  never reset on a later beat.
- **Bounded and shared:** the live `execute` window and the claimant's
  `finalization_deadline` are single absolute deadlines that every checkpoint, the
  clamped writer and `reconcile` consult; `_retirable` and `reconcile` honour them.
  **Not shared:** rounds' and receipts' own windows run inside the same beat before the
  finalization reconcile (disclosed; F3, F5).
- **Idempotent transition:** real — one `SELECT … FOR UPDATE` on the card after the
  head lock, `True` without an event when already `triage_review`, one event per
  actual transition, both in one transaction; a lost acknowledgment retries into
  `triage_review` → True, no second event.

## Drive 7 — Anything else

- **New SQL:** three statements in `_land_the_card_owned` — `SELECT base … FOR UPDATE`
  (a row already locked by `_admit` for captured callers; new explicit lock for legacy
  callers where the old `UPDATE` took the same lock), `UPDATE … RETURNING card_id`, the
  unchanged `INSERT INTO spine.event_staging` now **after** the update. No DDL, no
  `GRANT`/`REVOKE`, no `SET ROLE`, no `pg_terminate`/`pg_cancel` in the candidate
  sources.
- **Sealed set:** untouched (`git status` shows nothing outside `exchange/`; candidate02
  files live under `exchange/` only).
- **Source generation:** the 79-alias map differs from `BINDINGS-v11.json`
  `selected_product_modules` (76) in exactly **5** aliases — three new
  (`inference_attention_evidence`, `inference_budget_disposition`,
  `inference_captured_finalization`) and the two lineage files
  (`packages.spine.understand.pipeline`, `packages.spine.worker`); **74 identical**,
  including `inference_dispatch_composition` = `candidate10/composition.py` (`360d0d2d…`),
  `inference_attempt_store` = `candidate11/attempts.py`, `qualification_store` =
  `candidate11/qualification_store.py`. Source12 (`candidate12/BINDINGS.json`) selects
  `candidate12/composition.py` (`4745a9ec…`) — **not** bound here. Against the
  predecessor's map only the two candidate02 files differ.
- **Dead code:** none new; every added symbol (`_preferred`, `_close_slot`,
  `checkpoint_visibility`, `_retirable`, `_reconcile_outcome`, `_land_the_card_owned`) has
  a caller; `_land_the_card` keeps its six callers.
- **Duplicated mechanisms:** `_preferred` (noise); repeated re-observation (F5).

---

## Accounting

**Could not verify (static door):** any runtime behaviour — actual lock waits, the
server's disconnect handling during a lock wait (reasoned from PostgreSQL semantics and
the timeouts `_DeadlineConnection.open` sets, not measured), the Q5 deferred trigger
`require_queue_basis` accepting the `PassReconciliationRequired` conclusion (satisfied
by structure: basis retained in the same owner), the pinned venv's driver files (absent;
verified against byte-identical local copies), STATIC.json's import-count method (F10),
and the design statement in claim 28.

**Corrected during the review:** (1) my first module-map comparison read a key the
whole-pass bindings do not use and reported 79 differing aliases; corrected with
`selected_product_modules` to 5. (2) I first took the system `diff -u` mismatch as a
possible non-reproduction; `difflib` and `patch` both reproduce the patches/targets
byte-exactly, so the difference is tool formatting. (3) I first read the empty worker
patch as a possible claim against source11's worker; the predecessor metadata pins the
predecessor's 5,204-byte worker patch, fixing the lineage.

**Numbers, with definitions:** 22 files hashed by `shasum -a 256` (9 candidate02 + 13
predecessor-directory files); BINDINGS pairs 111 / distinct 107 / verified 109 /
mismatched 0 / absent 2 (definition above); predecessor BINDINGS 100 / 96 / 98 / 0 / 2;
AST comparison = equality of `ast.dump(node, include_attributes=False)` per top-level
`def`/`class` name (assignments counted separately: pipeline 61 unchanged incl. 5
module-level assignments; worker 47 incl. 14); module aliases 79; source11 modules 76;
aliases identical to source11 74; differing 5; source12 modules 76, differing 6;
imports (ast.walk over 79 files) absolute-from 422 / relative-from 1 / import 125;
visibility observations per retained finalization per beat ≤ 4, per live `execute` 2;
findings P0 0 / P1 0 / P2 2 (F2, F3) / P3 8 (F1, F4–F10) / noise 4.

**No CHANGES.md claim was refuted.** Two claims are true only as scoped and are so
marked beside their evidence: claim 3 (first-control rule — true in the helper; the
pipeline claimant exit regressed, F2) and claim 14 ("worker.py is byte-identical" — true
against the predecessor only, F1).

**Tip movement during the review (disclosed, not concealed).** The tip was `c484288`
at start, as required. At the end of the review `git rev-parse --short HEAD` printed
`1779ec0e` — another session sharing this worktree landed
"exchange: the living-loop runtime restored byte-identical to RUNTIME-v2, with its door
and its record" (17 files, 3,228 insertions, all under
`exchange/living-loop-runtime-restoration-2026-09-24/`, the directory that was untracked
at start). `git diff --stat c484288 1779ec0e -- exchange/inference-attention-2026-09-23/budget-integration-preparation/`
is **empty** and `git ls-tree -r` of that directory gives **identical blob ids** at both
commits; all eleven subject digests re-hashed at the end equal those recorded above. The
review therefore binds to the same bytes at both tips. The working tree also gained four
untracked paths from other sessions (`evidence/maps/`, two
`candidate12/phase-rehearsal-*` reviews, `monitoring-wait-source12-v1/INSTRUMENT-REVIEW.md`),
none opened and none written by this door; this door wrote exactly one file — this one.

## Verdict

Both refusal findings are cured in the helper on every traced path; unknown-COMMIT
identity is preserved with actual post-owner proof; the windows are real, bounded and
built from the source's existing clocks; source11 is kept and source12 is not adopted;
no SQL, grant, sealed or canon change exists. Open findings are two P2 (F2: claimant-exit
first-control window, asynchronous-only, cure = predecessor's two-line structure; F3:
visibility residual for cards outside the retained collection, inside the accepted
design's scope) and eight P3. No P0 or P1 is open.

This approval is of **disabled source for separately instrumented fictional
qualification only** — never runtime, integration or landing. The successor should carry
the F2 cure and name F3/F8 in its limits before qualification.

APPROVED
