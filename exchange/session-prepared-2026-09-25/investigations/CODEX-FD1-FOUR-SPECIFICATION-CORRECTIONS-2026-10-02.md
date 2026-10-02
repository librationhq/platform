# FD1 — proposed correction for FD-F1 through FD-F4

**Status:** T0, off-cliff, read-only maker correction. No file, source, witness or prototype was written. No import, test, database, browser, container, provider, network or Git mutation occurred. No guard refusal occurred.

**Clock:** `2026-10-02 13:18:41 UTC`.

This correction composes with the preserved successor erratum and web addendum. It supersedes only the conflicting clauses identified below. It is returned for B/root’s independent recheck; no finding is self-accepted as closed.

## 1. Composition and controlling records

- Successor: **33,985 bytes**, SHA256 `52e36bcdcec156f63e228df7c7dbb95b34ba707b91619ec6e16b9dbb882cf83a`.
- Independent refusal: **16,637 bytes**, SHA256 `5bcc903438242e245a9979d30d285171d30c5429a95a9798d7fbd43051c62e75`; read whole.
- Cure brief: **4,067 bytes**, SHA256 `c608142e8570caded29596f29d5c2eb2d7d305c59fc6644c9a548485e5b96627`; read whole.
- Web addendum: **15,734 bytes**, SHA256 `3c450a84e5f4d85c864752fccff148623d65d0954e1d2c715cc1367b5d64fa91`; incorporated by identity, separately under review.

R196/R212 remain settled. Advance after the real selected row is recorded remains the proposed boundary. Memory/SQL rollback distinctions and mandatory FD1b remain unchanged.

## 2. FD-F1 — replace simultaneous cohort release

### Literal replacement for §7.3

> Start three distinct fresh interpreter processes, P0, P1 and P2, at the registered offsets. All remain alive through four rounds. Await all readiness receipts before releasing any product call.
>
> Within each round, release **P0, then P1, then P2**. Await each child’s actual product call completion, outer transaction outcome and observation receipt before releasing the next child.
>
> Each child calls actual `drain_tick` once per round, using the cohort’s registered `MAX_ROWS_PER_CHANNEL = 1` courtesy bound. The fixture contains only the tested channel, valid headroom and the specified eligible rows.
>
> Expected claims:
>
> - Round 1: P0→O1, P1→O2, P2→O3.
> - Round 2: P0→E1, P1→E2, P2→E3.
> - Round 3: P0→O4, P1→O5, P2→O6.
> - Round 4: P0→E4, P1→E5, P2→E6.
>
> These are twelve real product claims made by three continuing processes. Parent command scheduling makes attribution deterministic; it does not replace the product’s selector.
>
> Import/startup failure, absent receipt or an expired harness deadline is a setup/harness failure. An observed unsuccessful try-lock is a lawful product result. In this deliberately uncontended cohort it prevents the exact-wave assertion from passing; it is not silently relabeled a setup failure.

The existing row-order, lane, eligibility, headroom, no-duplicate and independent database checks remain.

### Separate F19 contention schedule

F19 supplies the actual concurrent case:

1. P1 makes a real web arrival claim, establishing web **law-next**.
2. P0 calls real `submit_report` for that web scope. The observer pauses it immediately after the actual blocking advisory-lock statement returns successfully, before headroom/claim execution. Its outer transaction remains open.
3. P1 calls real `drain_tick` while P0 holds the lock.
   - Its web try-lock returns false.
   - It selects no web row and consumes no web turn.
   - A separately queued free SMS channel can progress.
4. Release P0. Its real arrival path proceeds and completes.
5. P1 calls real `drain_tick` again. Its web recovery claim uses the retained law-next phase and selects the expected priority row.

Use the actual canonical key inputs specified below. Record the holder’s lock receipt, losing try-lock receipt, absence of a selection, recovery selection and transaction outcomes.

The losing call is a **positive control for lawful contention handling**. Removing the skip behavior, advancing on lock loss or failing recovery reddens its respective assertion.

The free-channel fixture must establish that its advisory key does not collide with the held key. A fixture collision is reported as a fixture qualification problem, not cross-channel product interference.

## 3. FD-F2 — one canonical identity at all three boundaries

### Literal replacement for §3.1

> Use the existing `packages.spine.tenancy._canonical` helper for tenant identity.
>
> The process-turn key is:
>
> `(_canonical(tenant_id), source_channel)`
>
> The arrival advisory input is:
>
> `f"{_canonical(tenant_id)}:{source_channel}"`
>
> The beat advisory input is:
>
> `f"{_canonical(tenant_id)}:{channel}"`
>
> Supported UUID aliases therefore identify the same memory scope and the same advisory-lock input. SQL continues to receive the caller’s tenant value through its existing parameter interface.
>
> Do not reject lawful aliases or impose a canonical-only caller restriction. Do not change `_canonical`, `assert_session_tenant`, context setup, SQL predicates or existing invalid-value behavior.

### Minimal product allotment

In addition to the already allotted FD1 files:

- **`packages/spine/intake/worker.py`**: import the existing `_canonical` helper and canonicalize the tenant portion of the actual advisory-key expression. No other worker behavior changes.
- **`packages/spine/intake/damper.py`**: add `_canonical` to the existing tenancy import; canonicalize the actual arrival advisory input and the new turn scope.

`tenancy.py` requires no proposed edit. This avoids a second UUID parser and preserves the incumbent helper’s invalid-input fallback.

Current source establishes:

- `_canonical:66–75` returns canonical UUID text when parsing succeeds; otherwise it returns `str(value)`.
- `assert_session_tenant:78–123` retains unreadable/unset-context refusal and compares through `_canonical`.
- `test_tenancy_guard:301–336` explicitly protects genuinely different uppercase/lowercase UUID spellings and warns that all-digit fixtures cannot exercise the condition.

### F12 fixture correction

Replace the all-digit tenant fixtures with:

- T canonical: `0000abcd-0000-4000-8000-00000000000f`
- T alias: `0000ABCD-0000-4000-8000-00000000000F`
- U: `0000dcba-0000-4000-8000-00000000000e`

Assert that T’s supplied strings differ, their existing helper results agree, and U’s result differs. These are proposed replacement exercise values requiring ordinary registration; no new register ID is assigned here.

**F12-A — actual alias callers, one continuing process**

Use one T/web fixture with ample older ordinary and later tripwire rows. Establish valid headroom. Set the fixture-only arrival batch courtesy bound `_DRAIN_BATCH = 1`, alongside the existing cohort beat bound of one.

In the same continuing process:

1. Arrival with T canonical selects O1.
2. Beat with T uppercase selects E1.
3. Beat with T canonical selects O2.
4. Arrival with T uppercase selects E2.

The session context denotes T. Record both supplied spellings, both actual advisory inputs, the canonical memory scope, real selected rows and transaction outcomes. The two arrival submissions are separately identified; their own resulting intake records must not be mistaken for the opportunistically drained rows.

The queue remains large enough that those incoming submissions do not perturb the four expected selections. Use 24 older ordinary and 24 later tripwire rows for this fixture, with validated ordering and eligibility.

**F12-B — namespace separation**

Using real arrival calls with the same one-row fixture bound:

1. T/web selects its oldest overdue row.
2. T/SMS selects its own oldest overdue row.
3. U/web selects its own oldest overdue row.
4. Revisit T/web through its uppercase alias: select its priority row.

Use the correct separate session context/connection for each tenant. Record actual lock inputs and selected tenant/channel rows. No claim may consume another tenant’s fixture row.

**F12-C — alias contention**

Use canonical T in F19’s holder and uppercase T in its contender. Their actual advisory inputs must be identical; the real try-lock must lose while the holder owns that key and recover after release.

A different-tenant control preserves distinct canonical identity and row isolation. Distinct tenant strings are not a general promise that 32-bit advisory hashes never collide.

Keep the incumbent uppercase, different-tenant, invalid-value and unreadable/unset-context controls. This correction adds no permissive context behavior.

The fixture-only `_DRAIN_BATCH = 1` is an additional proposed registered exercise setting. It bounds the real arrival path’s work; it does not replace its selection logic.

## 4. FD-F3 — correct mutation attribution

### Literal replacement for F08’s control column

> F08 retains eventual emergency progress within its existing twelve-window construction. It remains historically green at main.
>
> “Always overdue / omit priority arm” can leave F08 green. An omitted tripwire overdue head can also leave it green when the priority arm claims the target. Such green results are legitimate.
>
> These mutations are rejected by their discriminating phase/selection observations below, not by an invented tighter emergency waiting-time floor.

### Required mutation-to-assertion map

| Mutation | Required discriminating assertion |
|---|---|
| Always law / omit overdue arm | F10/F11 round 1 must select O1–O3, not E1–E3 |
| Always overdue / omit priority arm | F10/F11 round 2 must select E1–E3, not O4–O6 |
| Reset to overdue per invocation/loop | F10/F11 round 2 and each child’s second claim |
| Reset to law per invocation/loop | F10/F11 round 1 and each child’s first claim |
| Omit overdue normal lane | F22-N’s oldest overdue normal selection |
| Omit overdue LEP lane | F22-L’s oldest overdue LEP selection |
| Omit overdue tripwire lane, including heads `(3,2,3)` | F22-T’s oldest overdue tripwire selection |
| SQL expression/index drift | F09’s actual no-Sort/index observations, retaining the historical attribution corrections |

### Complete F22 lane atoms

Retain F22’s existing sequence and add explicit independently reset atoms:

- **F22-N:** overdue normal N1 is older than overdue LEP L1 and all tripwire rows. Initial overdue claim must select N1.
- **F22-L:** overdue LEP L1 is older than overdue normal N1 and all tripwire rows. Initial overdue claim must select L1.
- **F22-T:** overdue tripwire T1 is older than overdue normal N1 and LEP L1. Initial overdue claim must select T1.

Each atom has a later tripwire priority control and a continuing second claim. Validate distinct timestamps, actual lanes and eligibility before release. Observe the actual overdue query and selected row, rather than inferring the arm from a final report alone.

The omitted lane’s atom must redden. Other atoms and F08 may remain green. A mutation campaign passes only when its designated assertion actually fails; no expectation is retroactively assigned after seeing the result.

This preserves 23 case identities; F22 contains three explicitly named lane atoms. No emergency waiting-time floor is added.

## 5. FD-F4 — literal witness observation contract

### Mechanism and transparency

The witness uses a **delegating connection/cursor observer** around each actual fixture connection.

It forwards real calls to the underlying psycopg connection, cursor and transaction contexts. It may record observations and pause at explicitly designated synchronization points. It must not:

- Alter SQL or parameters.
- Supply or reorder rows.
- Choose a queue row.
- Implement alternation.
- Replace product functions or successful intake.
- Convert failures into successful results.

Returned fetched tuples are the underlying cursor’s actual objects/results. Capture their observed contents before returning them unchanged to the product.

Keep this as witness instrumentation. No production telemetry surface is proposed.

### Exact interception seams

1. **Public call entry/exit:** around actual `submit_report`, `drain_tick` or `drain_overflow`.
2. **Advisory execute result:**
   - Blocking arrival lock: successful actual `execute` return establishes acquisition.
   - Beat try-lock: actual `fetchone` boolean establishes acquisition or skip.
3. **Claim execute:** recognize the exact current product `_CLAIM_OVERDUE_SQL` and `_CLAIM_SQL` values, including their explicitly substituted values in named negative legs.
4. **Claim fetch:** record the actual `fetchone` result, including `None`, or the actual raised error.
5. **Transaction entry/exit:** delegate actual `conn.transaction()` contexts; retain nesting and exception/exit outcomes.
6. **Explicit commit/rollback, if used:** delegate and record actual return/error and connection transaction status.
7. **Local product return/error:** record aggregate worker return, successful drain receipts or propagated exception without inventing missing row receipts.

### Selection record

Every selection attempt records:

- Run/fixture identity and actual PID.
- Supplied tenant spelling, canonical scope and channel.
- Public call kind and per-process call ordinal.
- Selection-attempt ordinal.
- Claim ordinal, assigned only after a nonempty real tuple supplies the row identity.
- Executed arm: overdue or law.
- Whether law was the fallback after an empty overdue result.
- Exact executed claim SQL identity and actual parameters.
- Actual selected `overflow_id`, priority and enqueue time, or `None`.
- Candidate-snapshot identity.
- Transaction token and nesting depth.
- Actual error type/stage, if any.
- Passive memory-scope observation where available.

Missing implementation state at main is recorded as absent; the observer does not manufacture a turn dictionary to make the control run.

An empty overdue result followed by law is one selection attempt and, if nonempty, one claim. Query count is not claim count.

### Candidate snapshot

Immediately before each actual claim statement, use a **separate underlying cursor on the same connection**, while the actual caller’s channel advisory lock is held.

Read the fixture’s eligible active rows, scoped by tenant/channel, with:

- `overflow_id`, priority, enqueue time and `not_before`.
- Applicable active-row state.
- The database transaction’s `now()`.
- The actual bound and eligibility cutoff.

Do not use the active claim cursor for this auxiliary read or consume its result.

The oracle compares the real selected row with this snapshot under the declared arm. The observation query supplies evidence; it does not supply the tuple to the product.

Record the actual lock-acquisition receipt that permits this snapshot. Direct bypassing calls without that lock cannot be presented as the same serialized candidate oracle.

For F20, the candidate snapshot does not reveal external row locks. The separate holder’s actual locked-row receipt and controlled release schedule supply that fact. Do not infer skipped-row completion from absence of a selection.

### Return and transaction records

Keep these distinct:

| Record | Meaning |
|---|---|
| **Selected-row receipt** | Real claim fetch supplied a row to this process |
| **Local drain receipt** | Product returned a successfully handled row, or worker aggregate |
| **Nested-context completion** | Inner transaction/savepoint context ended with its recorded outcome |
| **Outer-context completion** | Actual outer context returned or raised, with resulting transaction status |
| **Independent DB verification** | Another connection establishes committed report, surviving queue row or quarantine |

A worker count is not a selected-row receipt. A nested normal exit is not an outer commit. A selected row and advanced memory are not proof of a committed report.

For a normal outer completion, bind the context outcome and actual transaction status to subsequent independent database verification before labeling the report committed. If exit/commit raises, preserve uncertainty and verify independently; do not retry or assign success by expectation.

### Failure cases

- **F14/F15:** failed claim execute/fetch before an obtained row; no selected-row receipt, no advance, original error and independent queue survival.
- **F16:** actual selected row precedes the injected WORLD failure. Record rollback/local error, surviving queue row and next actual law claim.
- **F17:** actual selected row precedes poison handling. Verify the resulting quarantine/removal and next actual law claim separately.
- **F23:** actual selected row and memory advance occur inside the fixture’s real outer transaction; deliberate outer rollback returns the row to the queue. Record the rollback and next continuing-process selection.
- **Commit/connection ambiguity:** record the error and exact verification boundary; no claimed delivery or automatic replay.
- **Observer failure:** fail the witness instrumentation and preserve the incomplete evidence. Do not replace missing receipts with an inferred fair trace.

Fault injection remains confined to named negative legs. Positive selections and intake calls remain real.

### Parent verification

After the relevant outer transaction completes or rolls back, a separate qualified connection checks:

- The expected queue row’s survival/removal.
- The corresponding report/card and applicable staged event, where created.
- Quarantine facts, where expected.
- Tenant/channel/fixture lineage.
- No duplicate report for a claimed fixture row.

Verification is scoped to the owned fictional fixture. It does not imply that staging was folded into a sealed event or that an entire unit floor passed.

## 6. Remaining scope and next act

The corrected cohort, canonical identity, mutation map and observation interface are ready to present to the independent plan recheck.

Before a **bounded runtime witness assignment**, qualify only its actual interpreter/imports, owned database/schema, sessions/context, cleanup and registered fixture settings. This does not require final FD1 acceptance first.

The web design addendum, F’s runner-entry qualification, browser/AT evidence, sabotage, map/instrument/binding work, clone/CI/landing and full-unit acceptance remain separately owed. FD1b remains required before the Phase 1 claim. No current source or runtime result is implied by this correction.

## 7. Source identities and read limits

Product basis remains fixed main `f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`.

New source read:

- `packages/spine/tenancy.py`: **8,226 bytes**, 149 LF; SHA256 `8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24`.
  - Read literal import and complete `_canonical:66–75`, `assert_session_tenant:78–123`.
- `packages/spine/tests/test_tenancy_guard.py`: exact incumbent alias witness **301–336**.
  - Containing blob: **40,962 bytes**, SHA256 `005fefe6b04d05d8cea69f28dc20860b6000abbec1e37277fd10f3169cc2b40b`.

Reused admitted source:

- Damper: **78,102 bytes**, SHA256 `27ccc8febd7da386d3a5915c40009f9c81243988927bc394c6cd2f7de51f9a7a`.
- Worker: **13,178 bytes**, SHA256 `d9e504c85decadd2af58825673c0deea66c1a9a0bb5f03bd3fda9571cab9be4c`.
- Intake: **9,666 bytes**, SHA256 `a824b638ede717a63996de2ae8636d4e2e7bf4467bdc7edb4ad92898928b2844`.

No broader API/caller inventory, app, map generator, held source, runtime or private/configuration access occurred.

**STOP:** complete append-only correction returned for preservation and B/root’s independent recheck. I do not make or judge the resulting witness/product. All holds remain.