# PR87 frozen witness coverage and remaining schedules

This is a source inventory, not an execution result or a completed acceptance matrix. All tests and probes delivered in this phase are UNRUN. Product interfaces named by these tests require root adoption and implementation before meaningful execution. Missing imports/functions, setup errors, TypeError and unrelated constraint failures earn no RED. No corrected migration/product is included.

## Finite inventory and selectors

The final candidate contains 54 unittest method definitions: the original Cut-A method, 20 producer methods and one walking method already preserved in bbca, plus 32 new methods. `selectors.json` gives exact independently selectable names; `class-inventory.json` maps every method. A definition count is neither subcase coverage nor a passing count. The two instrument patches are additional source probes/declarations and are not included in 54.

| Class | Methods | Evidence intended once implemented and run |
|---|---:|---|
| GovernedHandoffProducer | 1 | Existing authenticated Cut-A producer witness, byte-exact original prefix. Parent's earlier 405-versus-201 RED remains separate historical evidence. |
| GovernedHandoffCutBProducer | 20 | Actual sessions/routes, strict body/canonical IDs, directory actor controls, replay/revoke/stale head, transaction mode/acquisition boundary, pending/sealed/refused authority, canonical chain binding, settings and app role. |
| GovernedHandoffCutBWalking | 1 | Real web predecessor and approval actually folded; independent ready proof; owned concrete fake; incumbent beat must produce first governed accepted receipt. Intended later Cut-B RED with old worker only after B prerequisites succeed. |
| GovernedHandoffCutBStore | 13 | Source-derived episode/slots/preparation/claim/permits, native xid8, uncertainty/no invented lookup, settlement/reclaim, cancellation, read projection, RLS/no-row behavior, proof rollback and owner/cursor. |
| GovernedHandoffCutBProofShapes | 8 | Settled pending backend loss/restoration, declared conflict, owner replica guards, strict settings, named artifact shapes, actual page/ack source mirrors, incumbent manual confirmation, seven-table RLS. |
| GovernedHandoffCutBFence | 5 | Proposed domain-specific invoker SQL validation: top-level intent/permit boundaries, old/current claim identity, real freeze/revoke, actual app lock permissions including initially absent freeze row. No callback. |
| GovernedHandoffCutBHistory | 3 | Declared model receipts: ordered outcome then recovery facts, deferred outer refusal/rollback, original known history after real revoke. No claim of actual SQLite acceptance. |
| GovernedHandoffCutBOrigin | 3 | Older real transaction timestamp becoming visible later, false-SMS predecessor exclusion, exact new literal/legacy shape separation. |

The five later groups cover concrete samples of B1–B8 and C1/C2/R1 store requirements. They do not exhaust every malformed payload, foreign-key edge, transition or timing schedule in the governing design. R1 naming is explicit: settlement emits recovery_completed only; a genuinely settled retained generation g>=1 later emits lease_reclaimed at g+1. Initial generation0 emits lease_claimed. Cancellation remains absorbing.

## B source evidence versus C performer evidence

B producer evidence must use actual HTTP/session authority. B store fixtures intentionally use the proposed typed INSERT/UPDATE transitions and independently read actual derived rows/proofs; they do not count as a second authenticated HTTP ratification. Source declarations of not_seen/conflict/unavailable/receipt truth establish local structural consistency only. They cannot authenticate an observation in the separate SQLite store against coherent fabrication by a holder of app credentials or the owner.

The walking method is the sole new cross-boundary Cut-B instrument here. Its positive setup must actually create/render/fold a web report, ratify through the route, fold the artifact fact and independently verify the tenant/sequence/hash/canonical payload/human actor before authority is ready. Only then may old beat's zero governed attempts supply behavioral RED. Ordinary adapter traffic is not a governed attempt. It uses the incumbent beat signature, not a future sweep API. Missing setup, wrong signatures, unconfigured-organ assumptions or SQL errors invalidate the intended RED. The concrete fake is used in the future witness; no fake was instantiated in this phase.

Staged artifact facts are durable proposals. The loader's sealed authority is exact local chain evidence, not external anchoring. The fixture checks real starting work/error state and the incumbent understanding/page/chain behavior. It does not infer first-deadline compliance from a fast test run.

## Remaining B acceptance and review obligations

These are not relabeled as C merely to make B look complete:

- The private source spellings, SQL fence signature and exact named errors in SOURCE-INTERFACES.md require explicit adoption/reconciliation. Until then this is a coherent witness proposal, not runnable completed B.
- Full corrected eight-table DDL must enforce every required immutable/transition/tenancy/proof guard. This package does not supply it or justify integrating the old weak draft. All generated proofs need exact source OLD/NEW binding, revision order and deferred final consistency; no arbitrary operation/GUC/progress flag is authority.
- The seven-table test measures intended real-row tenant reads and catalog key structure. It is not a behavioral negative for every cross-tenant write edge. Remaining paired write-edge controls and independently discovered malformed source/proof cases remain B acceptance obligations.
- Public attempted read currently compares claimed/reconcile/pending against preparation status with destination reference. Public cancelled and reclaimed projections need further ordinary review/execution coverage; the underlying transitions are separately witnessed. No total wire-state coverage claim is made.
- Exact export/version preservation and the full predecessor fault matrix (including all quarantine, missing/duplicate proof, actor and forbidden re-engagement combinations) require review against completed product; present specimens do not establish every branch.
- The instrument probes need actual named positive/negative results after corrected0127 exists. Global settings must remain global. The measured migration/ALWAYS-trigger census, source-count/doc updates, tenant-coherence total, derived map and formal instrument register/revert records remain owed. No guessed old85/new total appears here.
- Same-transaction/savepoint structural xid8 tests are unrun. The configured immutable fixture image is pgvector/pgvector:pg18. PostgreSQL16 documentation supported the earlier design semantics only; no PG16 runtime is claimed. Future tests read server_version and exercise native function behavior under the actual app role.
- Static AST conservation is not SuiteIntegrity, the all-five gates, full oracle, ordinary checker approval or distinct instrument bypass. Those remain separately required.

## Prospective C runtime schedules — not executed and not implemented here

| Schedule | Required observation; boundary this B package does not establish |
|---|---|
| Discovery and organ ordering | Missing adapter/config/window/on-call/backlog discovery; actual two-beat folding and original first_due aging; late proof eligibility cannot reset time. Preserve unassigned/manual visibility. |
| Clock and budgets | Before/at/after deadline, regression/forward jumps, 9/10/11 permit bounds and 70-second reservations/cap concurrency; failed/wasted reservations never refunded. No clock override or weakened guard. |
| Competing actors | First freeze insertion, common lock order, claim exclusion, timeout/deadlock, late old claimant and concurrent current actor. SQL preflight alone is not held-through-callback proof. |
| Old permit still live | Isolate stale-generation refusal while old permit remains unexpired. Current test waits true10-second lease expiry and may also expire old10-second permit, so it cannot isolate this predicate. |
| Process and ACK uncertainty | Real fake durable accept followed by worker death or PostgreSQL acknowledgment loss; same stable ID and payload on restart; reserved slot recovery even when preparation acknowledgment is uncertain. No accept after uncertain required ACK. |
| Actual backend history | Actual pinned-store accepted/refused/not_seen/unavailable/conflict observations, original receipt after revoke/freeze/expiry/manual confirmation, exclusion and restoration; declared B receipt models are not this evidence. |
| Contacts and progression | Unknown outcome blocks next contact, two-contact cadence/exhaustion, restoration versus terminal cancellation, cap/deadline visibility and no invented success. |
| Three independent locks | Real performer must independently enforce authority, current fence and bounded durable backend protocol. Test wrong destination/template/action permission and each bypass while other prerequisites are valid. |
| Manual/page interactions | Actual episode confirmation race/cancellation and nested rollback, retry/exhaustion, on-call/window discovery; provider/fake receipt and page acknowledgment never become human confirmation. |

This list is finite planned evidence, not a guarantee that independent review will find no additional cases. No full AC4/AC2/SEC5 or integration readiness is asserted.

## Owned fixture and closure design

Each new DB-touching class directly calls db_util.start_db and registers its stop cleanup before subsequent initialization. Each later store method creates a fresh fictional tenant so immutable permit/head/damper history from another method cannot spend this case's budget. It copies the ordinary seeded graph in release/node/edge dependency order with generated columns regenerated; actual0031 composite keys support this fixture. A real fictional operator uses the seeded password hash. This is owner fixture preparation, not a new institutional admission.

Connections and temporary patches have cleanup scopes; the serial per-method TENANT patch is restored. The walking class has its own DB and temporary fake directory; sqlite3.Connection readers are explicitly closed. On a later authorized run, the executor must preflight its assigned exact worker/port, capture acquired container/volume identities, preserve complete stdout/stderr/argv/time/exit and positively reconcile only its own cleanup. This phase acquired nothing and makes no live absence claim. No runtime lease is requested or implied by this handback.
