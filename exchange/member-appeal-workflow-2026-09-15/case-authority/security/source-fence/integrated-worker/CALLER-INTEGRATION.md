# Owned-entry caller integration inventory

2026-09-19. T0 off-cliff, report-only static preparation for prospective T2 integration. No target import, test, SQL, Docker, dependency installation, Git or product edit. The author made the preceding module-selection and journey preparation; this is not their independent acceptance.

The supported prospective process path already supplies the configured DSN correctly. Canonical regression callers and their setup ownership still need coherent adaptation. Adding keywords alone does not establish integration: a fresh owner cannot see another connection's uncommitted setup, and a session tenant GUC is not the typed transaction owner required by the selected guards.

## Bound prospective sources

All paths below are relative to `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/`.

| Selected file | SHA-256 |
|---|---|
| `integrated-worker/candidate02/worker.py` | `d52f05d248b04b107b4d611a6916e04828b2168c73ed57823554a17912d79377` |
| `expiration-owner/candidate01/lifecycle.py` | `6d809ff7ae55704abdd3246155a247839b51e54780b02137e60b9ddcb7aa4326` |
| `stale-owner/candidate02/escalation.py` | `04f0096949ea10488fd3c6a75ae8002d87aaa90687a3fe35a8389e35df1cc2ba` |
| `dispatch-owner/candidate01/dispatch.py` | `1c4f4d2031d2aa96b697ba338353be24493013053c47699d7ea2ebc2c8b24d5b` |
| `dispatch-owner/candidate01/send.py` | `b57a70f6372d69bec63c0bc1ce753cf084ed553494cfdfad488e8057f05c190e` |

Reuse `integrated-worker/module-selection/PREPARATION.json` (`5b9a544cb76a2f7600fc1525cd415f4550a9578091f409df77087454982969c1`), its exact base and materialized 61-module/137-SQL selection. The count includes its own selected fixture and is not a universal schema recipe. This inventory does not replace that source map or qualify its modules by association.

## Entry and transaction contracts

| Selected entry | Required adaptation and ownership |
|---|---|
| Worker `_understand` (554), `_route_ratified` (1035) | Required `draft_dsn`, no default. Blank configuration refuses before work. Each actual recovery/tail or human-route attempt uses a fresh connection and real tenant owner. The per-card owners require the legacy connection open, autocommit and IDLE. An empty queue is not evidence that a new connection was qualified. Human route takes source X before authoritative claims/graph/card reads; no fallback to older invalid human input. |
| Worker `_expire` (657) | Requires `draft_dsn`; legacy connection open/autocommit/IDLE plus tenant. Short owned enumeration, then separate owner per notice. Counts follow commits; an earlier committed ending survives a later failure. |
| Lifecycle `due_notice_ids` (400), `expire_due_notice` (419), `expire_due_notices` (447) | Caller supplies a genuine tenant transaction, not a DSN. Enumeration is only a candidate list. Single expiry enters source S before notice row lock and rechecks current due/state. Convenience batch is caller-atomic, including its empty-entry owner check. Wrapping the worker's entire batch in one transaction would change its durability contract. |
| `sweep_stale` (133) | Required `write_dsn`, no default. Validates legacy open/autocommit/IDLE and tenant before reads, opens a fresh writer, and `_open` (262) creates each real tenant owner/source-S scope. Counts follow commits; separate earlier tasks survive later failure. Existing legacy candidate reads do not gain an invented freshness guarantee. |
| `run_send` (490) | Required `preparation_dsn`, no default. Entry validation precedes claim. Legacy connection must be open/autocommit/IDLE, tenant-seated, READ COMMITTED. Fresh owned preparation finishes and closes before provider continuation. Never wrap the whole send/provider path in a transaction to satisfy the new owner requirement. |
| `dispatch_preparation` (1114) | Required same configured database DSN; actual context manager yields the fresh owned connection. Source X precedes authoritative preparation locks/reads. Legacy connection remains responsible for independent claim/release. On failure, release only the still-owned attempt after fresh-scope unwind. Consumers expecting an older notice-ID yield must not be retained. |

The actual owner registry is `tenant-context-errors/candidate01/tenancy.py:217`. `candidate01/security_fence.py:36` verifies that owner before SQL. An inherited session tenant is not a clean owner baseline; clearing GUCs or fabricating a registry marker to obtain green tests is not a valid adaptation.

Selected worker wiring is already explicit: `main` reads `SPINE_DATABASE_URL` and calls `run_forever` (1905); `run_forever` (1790) opens its legacy connection from that `dsn` and calls `beat(..., draft_dsn=dsn, **seams)` (1812). Beat forwards it to understanding (1251), expiry, dispatch preparation (1261), human routing (1280) and stale `write_dsn` (1293). Do not also put `draft_dsn` in `seams`, creating duplicate keywords. API `_dsn()` at `packages/spine/api/console_api.py:313` is separate API configuration, not an invitation to derive a worker DSN from a request or ambient connection. Exact configured-string flow establishes intent, not physical database identity or production role qualification.

## Canonical caller debt

These are canonical legacy-source observations, not a claim that candidate02 is installed. Canonical `packages/spine/worker.py` calls the old expiry batch at 637; send at 761; understanding at 1051; human routing at 1077; stale sweep at 1089; and beat at 1488 without the prospective ownership arguments. Candidate02 supplies their coordinated replacements. No canonical direct `dispatch_preparation`, singular `expire_due_notice` or `due_notice_ids` caller was found; these are prospective APIs.

Exactly **49 direct `run_send` call sites in nine canonical test files** lack `preparation_dsn`. None supplies a dynamic `**kwargs` substitute. These are call sites, not 49 test methods. Paths in the next table start at `packages/spine/tests/`.

| File | Call lines | Count |
|---|---|---:|
| `test_cascade_wire.py` | 178, 247, 319, 345, 359, 384, 442, 468, 514, 524, 564, 593 | 12 |
| `test_channel_suppressions.py` | 160, 172, 185 | 3 |
| `test_confession.py` | 1278, 1630, 1744, 1998, 2110, 2236, 2280, 2370, 2461, 2621 | 10 |
| `test_consent_carveout.py` | 147, 159 | 2 |
| `test_full_loop_rehearsal.py` | 670, 747, 929, 941 | 4 |
| `test_notice_page.py` | 236 | 1 |
| `test_policy_floors.py` | 287 | 1 |
| `test_revoked_during_hold.py` | 424 | 1 |
| `test_send_worker.py` | 217, 279, 301, 311, 329, 353, 374, 439, 468, 491, 553, 580, 605, 654, 861 | 15 |

Required argument omission produces `TypeError` before those regressions exercise the intended transport, epoch, consent or no-call boundary. Keep their existing expected outcomes; accepting that new exception would erase coverage.

Other exact caller sites:

- Four `sweep_stale` calls lack `write_dsn`: `test_stale_clock.py:132` (shared helper); `test_paging.py:81,267`; `test_console_dispatch.py:852`.
- `test_triage_exits.py:828` directly calls `_route_ratified` without `draft_dsn`. Its unratified exclusion has a ratified eligible positive control. Preserve both; explicitly adapt the real producer/publisher/coverage fixture rather than making every card ineligible.
- Fifteen beat sites lack `draft_dsn`: `test_confession.py:1710`; `test_living_loop.py:501,1616,1674,1733,1795,1911,1967,2011,2087,2170`; `test_paging.py:358,361`; `test_stale_clock.py:486`; `test_triage_exits.py:846`. Beat retains `None` as its default, so missing configuration need not produce a call-signature exception: organs can fail, or unavailable work can skip. The LivingLoop helper affects more methods than its single call-site count.
- Two `test_q34_q35.py:165,189` expiry-batch calls use the legacy session-seated connection without an actual owner. Supply a clean caller owner and preserve due/future and batch rollback semantics.
- `test_stale_clock.py:425` calls `_open` directly using that same legacy style. It needs the real clean writer contract; do not silently erase inherited context.
- No direct canonical test `_understand` call was found; coverage reaches it through beat. LivingLoop's `main(["--once"])` (1490) and `run_forever(db_util.DSN,...,once=True)` (1491) already enter through the supported configuration path. This does not authorize executing their full heartbeat under a narrower component profile.

### Fixture visibility and real failure migration

`packages/spine/tests/db_util.py` already supplies the explicit fictional `DSN`. These suites commonly open autocommit connections and session-seat `app.tenant_id`, for example `test_living_loop.py:366–378`, `test_stale_clock.py:39–45`, `test_paging.py:44–60`, `test_triage_exits.py:52–63`. Its administrative fixture is not production-role evidence.

DSN injection alone is insufficient. A new connection cannot observe uncommitted setup on another connection, and opening source X with a session-seated connection is not a genuine typed owner. Some affected suites call selected `assess_and_draft` while preparing send inputs: `test_consent_carveout.py:121`, `test_send_worker.py:179,424,535,731`, `test_cascade_wire.py:149`, `test_channel_suppressions.py:131`, `test_policy_floors.py:269`, `test_full_loop_rehearsal.py:600,885`, `test_notice_page.py:219`, `test_confession.py:181,307,384`, `test_revoked_during_hold.py:169`, `test_q34_q35.py:100`. Selected `draft-entry/candidate01/draft.py:58` enters the guarded source path before assessment. These sibling calls demonstrate additional fixture ownership debt; this is not an exhaustive draft caller audit.

For each fixture, distinguish setup intentionally durable before invoking an independently owned organ from setup intentionally kept invisible or rolled back. Preserve the latter as negative/concurrency tests; do not add broad commits or bypass fences for green. Use separate clean owner writers where required, leaving the legacy tenant-seated reader/claim connection intact. Preserve deliberately invalid autocommit/ambient-transaction refusal tests, including `test_confession.py:2033–2064`.

LivingLoop's `test_living_loop.py:1196,1198,1202` reads/replaces/restores `worker.expire_due_notices`. Candidate02 no longer imports that symbol, so the read itself fails. Preserve the original behavioral assertion: dispatch must refuse an expired held notice even when the expiry organ fails. Move the fault to the real SQL/owner path, not a replacement organ. The reusable idiom is `expiration-owner/tests/fixture.sql:9–48`: a narrowly selected fictional deferred constraint trigger verifies actual expiry writes and raises SQLSTATE `PX902`; `test_expiration_owner.py:339` independently checks that fault, rollback, prior durable prefix and retry. Its exact audience/delivery prerequisites are scenario-specific and must be adapted truthfully; this is not permission to copy a trigger that never fires or to weaken its checks. Keep the original fake-wire no-send and epoch-expiry refusal assertions after the real fault.

## Minimum coherent integration order

1. Reuse the existing explicit module/schema selection and review its current successor as one coherent dependency unit. Required signatures, lifecycle ownership, source-fenced draft/approval and actual dispatch helpers cannot be substituted individually into the legacy worker and called integrated.
2. Adapt supported process wiring and direct regressions with the explicit existing configured DSN, then adapt each fixture's clean owner, visibility and transaction lifetime. Preserve signature refusal, source-lock ordering, successful positive controls, per-item durable prefixes, atomic convenience batches and provider-outside-owner boundaries. No new fallback that infers a DSN or silently rolls back callers is justified.
3. Reuse the existing six dispatch, eight expiry and six stale preparations plus the real failure idiom; migrate the removed LivingLoop fault seam. Run the affected canonical regressions only after their exact source/fixture closure is reviewed. Do not count static call adaptation or a `TypeError` as their behavioral pass.
4. Qualify the actual composed heartbeat and caller roles after its real publisher/fold/receipt and delivery dependencies are admitted. Component understanding/human/diagnostic runs do not establish beat completion, production privilege coverage or full caller integration. Known strict commit-to-wire/event failures remain separate; a coherent signature closure does not make outward sending safe or authorized.

The engineering preference is explicit configuration from the existing process entry, fresh bounded owners and faithful regression migration. A new connection factory/pool is unnecessary for this correction; if later measured load justifies pooling, checkout cleanliness, physical database/role identity and provider separation need their own evidence. The cost of extra owners remains a measured operational question. Existing human stale-resolution paths also need their own integration review; adapting sweep does not qualify their writes.

These routine adaptations need no new founder policy decision. Production identity/privileges, full publisher compatibility and measurable operating capacity remain unestablished engineering/qualification work. Existing founder-reserved activation, real data and unresolved retention recovery authority are not settled by this report.

## Instrument and limits

Finite `rg` symbol searches covered public `packages/`, `scripts/` and `web/` Python, shell, TS/TSX and JS/MJS/CJS sources. AST inspection of matching Python files enumerated calls, import aliases and non-call target references; named `getattr`/`setattr`/`hasattr`/`partial` target strings were also checked. No target-name alias or named dynamic string call was found. The three non-call sweeper references above are the observed dynamic replacement. API posture variables named beat and intake worker's unrelated `run_forever` are not dispatch-worker callers.

No direct owned-entry caller in the inspected API/scripts/web sources was found. Arbitrary reflection, generated code, external callers and modules outside that finite public set are not proved absent. Lines and counts describe the inspected snapshot. No test was run, changed, skipped or accepted by this inventory; no landing or platform readiness is declared.
