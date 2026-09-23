# CMMS reference qualification — decision input, 14 September 2026

**Keep the locked reference pair: AssetWorks AiM and Brightly Asset Essentials.** The unanswered consolidated question 10 concerns qualifying a reference before pilot selection; it does not reopen this pair or choose a vendor outside it. GROUNDWORK lines 64–67 and 352–354, DECISIONS D-010, and ARCHITECTURE §9.2 agree. The six communications-provider criteria govern messaging selection; CMMS needs its own workflow and recovery evidence.

This is **T0/off-cliff, report-only preparation**. No account, contract, vendor contact, authenticated API request, work-order operation, implementation, gate or parked-package action occurred. The prior goal turn made progress by consolidating the decision session; this investigation adds source and access evidence to its reference-integration question. No answer or session closure is inferred.

## Recommendation and alternative

First-best: if the reference-before-pilot exception is adopted, obtain an entitled fictional environment and the actual supported integration contract for the locked pair, then choose the first qualification target from demonstrated access, required workflow coverage and any existing campus commitment. Prepare the common adapter requirements meanwhile. Public documentation being easier to obtain is useful for preparation, but cannot by itself establish the best campus fit, reliable recovery or a usable sandbox. No available Libration sandbox or entitlement has been established here.

Second-best: retain pilot-first vendor qualification. Common product and contract work can continue, but the corresponding integration remains unqualified and prevents the promised full pre-pass completion claim. Do not silently reduce acceptance to a simulator. Adapters can be replaced; contracts, privileged access, exported data and campus workflow commitments carry greater reversal costs.

## Current public evidence

| Reference | What official sources establish | What remains to establish |
| --- | --- | --- |
| AiM | The AiM-specific SDC catalog V20241101 lists inbound work-order imports and outbound work-order/phase exports. Its general connector model is scheduled batches with validation and operational records. This is a document version, not an AiM release number. [SDC catalog](https://fac.goassetworks.com/hubfs/Datasheets/AiM%20Datasheets/AiM%20BA%20-%20Standard%20Data%20Connectors%20Catalog.pdf) | Exact write transport, field/status schema, acceptance-versus-commit evidence, external correlation, uncertain-create reconciliation and incremental tracking guarantees. A potentially asynchronous connector cannot be assumed to return a committed work-order ID synchronously. |
| AiM access | Facilities customer resources require authorized customer access; material for another AssetWorks business/product does not establish AiM behavior. [Customer Resource Center](https://www.goassetworks.com/customer-resource-center). AiM IQ reporting REST APIs appear in official training. [2025 training](https://fac.goassetworks.com/hubfs/AssetWorlds/AssetWorld%202025/Training%20-%20Automation.pdf) | Actual installed version, licensed modules, supported technical documentation, scoped service identity and writable fictional test environment. Reporting REST documentation does not prove a work-order mutation API. |
| Asset Essentials contract | The captured OpenAPI 3.0.0 document identifies Asset Essentials API v2 and declares work-order create, ID-based read/update and status operations. It contains `/api/workorders/searches` and `/api/v2/workorders/quicksearches`; the help page additionally lists `/api/v2/workorders/searches`, absent from this captured schema. [Published schema](https://assetessentials.dudesolutions.com/Documents/APIDocuments.html), [guide](https://help.assetmanagement.siemens.com/help/Content/API/AssetEssentials/Getting-Started.htm) | Provisioned-tenant route/version fidelity and response semantics. Public declarations are not successful integration evidence. |
| Asset Essentials writes | The guide distinguishes stable backend work-order IDs from editable display numbers. Omitting or nulling `FieldsToUpdate` can clear unspecified fields. It documents token authorization under the `Basic` scheme and recommends UTC configuration. [Guide](https://help.assetmanagement.siemens.com/help/Content/API/AssetEssentials/Getting-Started.htm) | Explicit field selection, allowed write scope, expiry/rotation and stale-update behavior against the actual tenant. Do not let an adapter overwrite campus-owned work-order fields inadvertently. |
| Asset Essentials correlation/tracking | The create walkthrough stores an external ID in a custom field and retains returned `WorkOrderId`. Modified-date search examples use both time bounds; pagination and API-account time handling matter. [Usage examples](https://help.assetmanagement.siemens.com/help/Content/API/AssetEssentials/API-Uses.htm) | Unique enforcement and lost-response recovery; complete pagination while records change; boundary overlap/deduplication; status and assignment mappings. CorrelationId/RowVersion field names in the schema do not establish their guarantees. |

Neither investigation establishes a self-service sandbox available to Libration, current entitlement/pricing, guaranteed throughput, atomic deduplication or a qualified webhook/change-feed contract. These are unknowns, not proof of vendor-wide absence. Existing RESEARCH §S4 is dated evidence: its broad AiM REST/authentication claims must not be promoted to current qualification through repetition. Poll-to-track remains the adopted baseline.

## Fit with the actual implementation

The named-source inspection and AST extraction establish preparation gaps:

- `workorder/contract.py` defines `create → Created | Refused` and `poll(one reference)`. The contract has no explicit uncertain-create outcome or change-enumeration/reconciliation method. The local idempotency key does not prove external uniqueness.
- `store.py::draft_work_order` calls the port after committing its local draft. The call is outside a handler for wire uncertainty. A returned `Created` with an invalid reference becomes `Refused`, although the external creation may already have happened. This is a source-derived risk to qualify and repair, not a newly observed vendor incident.
- `record_poll` accepts a caller-supplied result and records the tracker as absent. A textual search of non-test `packages/spine` found no callers of `draft_work_order` or `record_poll`, only their definitions and commentary references. That search alone does not prove absence of every possible dynamic caller.
- `UNCOMPOSABLE_V1` still names `issue_description`, `recommended_first_action`, `missing_information` and `affected_people` as absent. `StubbedVendor.create` always refuses with `wire_stubbed`. Neither supplies a complete live work-order flow.

ARCHITECTURE §5.3 already requires the protections that govern the repair: typed redacted projection; elevated content and timing minimization; per-card create exclusion; reverse scanning for unlinked external work orders; bulk-change review; visible degraded synchronization and the manual fallback. Their work-order status does not authorize declaring Libration's independent repair verification complete. These obligations remain in scope; no new policy vote is needed to recognize them. Any change to their sealed contract or safeguards retains its reserved review/merge requirements.

## The concrete access and qualification request

An authorized sandbox owner should supply, without sending secrets to the maker:

1. The product/version, entitlement, supported technical contract, isolated fictional environment, expiry/cost and permitted test traffic; suppress unintended notifications or dispatches.
2. A narrowly scoped integration identity and configured location/asset references, assignment/status maps, allowed packet fields and external-correlation field.
3. The actual create acceptance/commit distinction, lookup after a lost response, uniqueness behavior, and an approved way to exercise controlled ambiguity and competing creates.
4. Change enumeration and individual reads: pagination, timestamp boundaries/timezone, concurrent changes, cancellation/merge/reassignment/reopening and any actual rate limits.
5. Evidence through Libration's real worker and operator interfaces: creation/linkage, degradation/recovery, protected manual entry, duplicate/conflict handling, independent verification and proof. Successful vendor CRUD alone is insufficient.

The request is prepared, not sent. Scope/sequence and resource questions remain pending. Access uncertainty holds vendor qualification, not every independent software task. No new founder question is added by this note.

## Evidence boundary

The Asset Essentials schema was publicly captured at `2026-09-14T08:48:19.661166Z`, HTTP 200, reported Last-Modified September 13, 2026. The extracted JSON is 2,222,972 bytes, SHA-256 `f33caabff9697abae87feb5804b76ae70e23adb7fe65be7f44192938b0820838`, held at `/tmp/asset-essentials-public-api-20260914-3c4mrt31/openapi.json`. Root independently verified its bytes/hash and the five selected route entries plus the absent v2 searches entry. This is a dated public-schema capture, not a deployed API observation. Root also read the official Asset Essentials update guide and AiM SDC catalog. Independent investigators examined each vendor separately.

No test, provider call, new product acceptance or complete-platform claim follows from this report. The current approval cure and its RED oracle are unchanged. The broader program still needs its actual authority enactment and decision-session close/start; the four campaign packages remain parked.
