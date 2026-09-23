# Confession outer-owner investigation

T0/off-cliff; source investigation only. No implementation, imports, services or tests executed. Frozen predecessors remain unchanged.

The inspected normal approval path does **not** acquire the correction session lease or process mutex. The proposed order is therefore coherent within this finite closure: dedicated clean connection → process mutex → correction session lease → separately owned database phase → source X → current caller identity → lineage/source/notice locks. This is not a repository-wide deadlock or runtime verdict.

## Actual orders and boundaries

| Entry and source range | Observed order |
| --- | --- |
| `confession.authorize_confession_send`, 945–1058 | Process mutex; inside it, autocommit/IDLE refusal; session lease `confession:{tenant}:{correction}`; phase work; checked unlock; mutex release. |
| Captured `approval_lock.locked_notice`, 13–64; `compose.record_approval`, 574 onward | Source X → `approval-lineage:v1:{canonical tenant}:{canonical card}:{harm}` transaction advisory lock → notice UPDATE lock → render/approval writes. |
| `people.seal_assessment`, 1191–1265 | Lineage transaction lock → active-card read → snapshot/card FK and staging writes. No source-fence acquisition. Its transaction commits before C1b on the required idle/autocommit confession path. |
| Captured `reassess_notice`, 75–end; `draft._assess`, 138–226 | Source X → assessment reads → seal's lineage lock → reassessment CAS. Confession notices refuse before assessment. |
| Captured `compose_notice`, 394–571 | Source X precedes its own mutable reads/writes. |
| Captured lifecycle `_end_notice`, 160 onward; `runs.record_step`, 355 onward | Source S before their own mutations; neither entry calls the correction-lease orchestrator. |
| Current C1b, `confession.py`, 409–503 | Audience reads/INSERT (including parent FK) precede the captured compose source hook: the hook alone is too late. |

The additionally followed `approval_review.review_for_artifact` (51–70) and `token.snapshot_commitment` (386–456) read/hash retained approval inputs; they do not acquire the correction lease. `read_approval_review` uses the same captured `locked_notice` order. Distinct key strings alone were not treated as proof: these actual function paths were inspected. Both advisory families still use PostgreSQL's common 64-bit hash namespace; no collision-free claim is made.

`draft.assess_and_draft` (56–135) is a separate unmigrated caller: assessment/seal → audience INSERT → compose. If merely wrapped in an ambient owner, its lineage/FK locks can survive until the later source-X acquisition. It needs an entry prefix before use in such a composition. No `assess_and_draft` call was found in the named prepared console module; this is a finite compatibility obligation, not an assertion about other callers.

## Proposed smallest interface and phases

Reuse `api.db._connection()` for a **dedicated** clean autocommit checkout. Reuse actual `tenant_transaction` separately for each phase. The old console `_conn` (332–357) seats a session GUC and is incompatible; do not reset/launder that context into an owner, add a registry, or hold `tenant_connection` around the orchestrator.

Proposed captured API: retain the existing arguments to `authorize_confession_send`, add required `recheck_caller: Callable[[connection], None]`, and return immutable `ConfessionAuthorization(notice_id, approved_by)`. This is one explicit trusted HTTP adapter seam: the endpoint closure holds the raw cookie, calls actual `operator_for_action` on the supplied connection, and retains the latest witnessed caller for `authorized_by`. It returns no clearance boolean and cannot substitute caller input for the correction's signer. Notify imports no API authentication module. The existing owner helpers supply transaction authority, not cookie admission, so they do not replace this callback. Missing/noncallable guard must refuse rather than default to a no-op. Internal/direct caller compatibility needs explicit adaptation before activation.

Keep the process mutex, its existing inside-mutex idle check, session lease and checked `finally` unlock. Under that lease, use four separately committed owners:

1. **Preflight:** X first, actual caller check, exact correction/card/tenant existence for the existing flat 404, existing structural/freeze/double-arm checks, final caller and expiry check.
2. **C1a:** X first, caller check, refresh applicable source/freeze facts and mint/seal the correction audience; final caller and expiry checks before this phase commits.
3. **C1b:** X first, caller check, existing compose/approve/bound-snapshot logic, including audience allocation; final caller and expiry checks before commit. Nested writer transactions remain savepoints.
4. **C1c:** X first, caller check, refresh existing arming predicates, seat expiry and append outbox item atomically; read `approved_by` within this phase, then actual caller and future-expiry checks after all waits before commit. Return the captured structural result without another post-arming database lookup.

Expiry retains its existing timezone-aware, strictly-future predicate; it must be rerun after queue/SQL waits. The endpoint's cheap expiry check and preliminary dependency remain insufficient for phase admission. HTTP/ownership/fence failures must not be flattened into ordinary domain 409; named existing domain refusal mapping remains deliberate. A final current caller failure rolls back only the current owner. Earlier committed snapshots/approved unarmed notices remain, preserving the existing orphan/retry semantics. A connection/unlock/commit error can still occur after arming; never claim the send was rolled back or imply delivery. Successful owner cleanup/deferred commit can wait after final checks: admission-time validity only, no commit-time expiry or whole-unit deadline guarantee.

Canonicalize tenant and correction UUIDs before deriving the correction lease key (or explicitly require canonical values). The current key uses raw strings; alternate accepted UUID spellings must not create distinct leases for one database correction. Canonical existing keys stay the same; mixed predecessor/successor deployment is unqualified.

## Limits and next evidence

The inside-mutex IDLE check cannot protect an arbitrary caller that already holds source X on another connection and waits at the mutex. The proposed endpoint creates its own clean checkout and enters no source/identity owner before calling the orchestrator; composing callers must follow that entry contract. No mutex/lease fairness or bounded wait is established. No provider/model/send loop belongs inside these owners. Preserve the sealed correction author as approver; current caller witnesses the expiry-seat request, without resolving the existing §11-A39 authority question. Freeze/publication participation, full source confidentiality, complete caller closure and real paired schedules remain unqualified.

Next review should cover normal approval versus each confession phase, same-correction callers, rollback before every phase commit, expiry/cookie lapse at mutex/lease/source/lineage waits, preservation of earlier phases, and post-arm error truth. This document authorizes no execution.

## Exact finite source bindings

Hashes bind complete files; the function/range scopes above and previously read selected dependencies define the investigation, not a claim that every unrelated function was reviewed.

- `packages/spine/notify/confession.py` — `221af1ef6b5bfe96dae1c57e091011e6d7b57e27702a9ed28706f9d74ad99359`
- `exchange/member-appeal-workflow-2026-09-15/case-authority/security/case-access/candidate01/files/packages/spine/approval_lock.py` — `569ecba0f04fa5327f4c507187d0571a98a37742be21a6e3cc9aca88f885f781`
- `exchange/member-appeal-workflow-2026-09-15/case-authority/security/case-access/candidate01/files/packages/spine/notify/compose.py` — `d04e4b0d17c20ebdb2db4bf19b9d0274ba2c39fe5615183711d322dc75cf4fc6`
- `exchange/member-appeal-workflow-2026-09-15/case-authority/security/case-access/candidate01/files/packages/spine/notify/reassess.py` — `8800a82ac67efdf48f39a811cb074023aa0b8e312d570186638e2121dd422df3`
- `exchange/member-appeal-workflow-2026-09-15/case-authority/security/case-access/candidate01/files/packages/spine/notify/lifecycle.py` — `971f5c44bb682308bc7b4c962f679305cf139aa74db0f723f4ed907947e6c413`
- `exchange/member-appeal-workflow-2026-09-15/case-authority/security/case-access/candidate01/files/packages/spine/understand/runs.py` — `0832f30970b3b63b835f75863cbdaddc4e3e2b4e65452674a4bc986ad9c3c40a`
- `packages/spine/criteria/people.py` — `ce674b7796495387a4756db34e34d337680cd8b171673966f5076879a4f4a74d`
- `packages/spine/notify/approval_review.py` — `7b025c2be983e16d3e7f78fa7c726086ae6e05942074c121c6b7541209a25412`
- `packages/spine/notify/token.py` — `cdeefa6c2cd7cdaca35c34760d4a1cd2caebe65a7e74ac4d7115c8b0c19665ac`
- `packages/spine/notify/draft.py` — `1fefece0fe16584b9ed61590fda5389e061f5cbe78e8483b4f04610a85d8f49d`
- `exchange/tenant-session-integration-2026-09-15/files/packages/spine/api/console_api.py` — `6cca342a713cf81c55b162f3ead897e03229089c1e39bdca217c49160d58cfb2`
- `exchange/tenant-session-integration-2026-09-15/files/packages/spine/api/db.py` — `1ee11469bce223a5a4a710ed7ff6b87567674f0011c1ecc8ae2f36f40b67f63f`
- `exchange/tenant-transaction-foundation-2026-09-15/files/packages/spine/tenancy.py` — `bca1aee2214b29b47b7657806dee6b43cf78b9e8e0a93732885fab32642dd784`
- `exchange/member-appeal-workflow-2026-09-15/operator-action/candidate02/session.py` — `c28cf87748ad0b3a33791a39c46d4b9fa3dfc430d1260d668990f3c6d995c0e3`
- `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/candidate01/security_fence.py` — `b5da4162d3b919b36179aa8c47f6d72a5fba875977faaf79425e6b14f62a96a9`

Parent refinement: the immutable result and required HTTP adapter callback are the preferred preparation direction. Before claiming caller compatibility, a separately bounded filename-only inventory of actual `authorize_confession_send` callers is still required; do not impose a new live-human requirement on an uninspected system caller. No further paths were followed for this report.
