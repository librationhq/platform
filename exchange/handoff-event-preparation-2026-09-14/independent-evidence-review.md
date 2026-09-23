# Independent evidence review — current handoff events

2026-09-14 · `/root/approval_code_review_two` · report-only T0, off-cliff.

**Verdict: ACCEPT the stated bounded current-behavior characterization.** Independent reproduction matches the complete held JSON and stdout bytes. No material mismatch was found in its observations or explicit scope. This verdict does not qualify the existing handoff implementation against architecture, approve a new design, establish clinical safety, or authorize implementation or landing. I authored neither the probe nor its capture and did not review the parent's separately drafted candidate.

## Boundary and reproduction

Before source hashing or imports, I parsed and validated the probe's explicit six-source allowlist against the exact public paths listed below, checked for forbidden components and traversal, and checked that no path component was a symlink or resolved outside the repository. All six captured hashes matched. The `packages` and `packages.spine` initializers required by the one product-module import were nonsymlink zero-byte files before execution. The imported `reasons.py` has no runtime imports beyond its future declaration.

I executed the unchanged probe in a separate Python process with bytecode disabled, redirected stdout into memory and compared the entire parsed JSON to the held capture. Result: exit 0, nine scenarios, exact full JSON equality and exact stdout-byte equality. No fields or timestamps were excluded. Stdout SHA-256 is `282bc4eaf074a5ebcf20dd3e43af537ed61e5fcd81acd3158b0933d5cb421e5e`. The capture remained byte-identical, and both packet artifacts and all six source hashes were rechecked before writing this report.

I inspected the two extracted production functions, the real output model and relevant console handoff route/model, statespec overlay declarations, and architecture §5.8. I did not import the application, console, release or statespec modules as a running service. No network, database, browser, provider, corpus, protected material, parked package, broad source sweep or full test suite was used. Only this report was written by the reviewer.

## Observed sequences

The table describes in-memory scripted state and captured staging payloads, not committed records. “Render” means calling `deflection_rendered`, not rendering a surface.

| Scenario | Observed result |
|---|---|
| Engaged; confirm without render | `ValueError`; remains engaged; no event |
| Engaged; render only | Returns sealed; becomes contact_attempted; stages deflection_sealed and contact_attempted |
| Engaged; render then confirm | Adds handoff_confirmed after the two render-path events; becomes handoff_confirmed |
| Engaged; duplicate render then confirm | Second render returns already_sealed and adds no event; confirmation then succeeds |
| Already contact_attempted without a held seal; render then confirm | Render adds only deflection_sealed; confirmation adds handoff_confirmed |
| No overlay; render | HTTPException 409; no event or overlay change |
| Already handoff_confirmed; render | HTTPException 409; no event or overlay change |
| Synthetic engaged state with an older seal | Returns already_sealed, advances to contact_attempted and adds only contact_attempted |
| Already contact_attempted; duplicate confirmation | First confirms; second raises ValueError; only one handoff_confirmed payload |

The captured SQL-statement counts also reproduced. They count calls intercepted by this cursor, not database round trips or performance. The script captures outcomes rather than asserting each against a fixed expected result; independent comparison with the held JSON establishes this particular reproduction. It is not a comprehensive regression or concurrency oracle.

## Meaning of the current event behavior

**Old M5a interpretation.** The current `deflection_rendered` body at `packages/spine/api/app.py:306` counts prior deflection seals by tenant/card, conditionally stages a seal, and conditionally updates an engaged card to contact_attempted. Its comments expressly interpret confirmed guidance rendering as the M5a contact attempt and describe a missing retry/cadence clock. This run demonstrates that selected implementation branch with a synthetic caller; it does not witness the comment's claimed actual render, recover or independently ratify a historical founder ruling, or establish that this interpretation meets the complete architecture contract.

Architecture §5.8, beginning at `ARCHITECTURE.md:1301`, separately describes exact reporter guidance, a standing-approved handoff projection, the standing artifact reference on each contact attempt, channel acknowledgment, retries/escalation and a named human confirmation. The raw render-path payloads captured here contain only `surface`, `report_ref` and a `system_job` actor. They contain no exact guidance text, classification, standing approval reference, destination, provider attempt or acknowledgment reference. That is an exact statement about these staging payload arguments. It is not a finding that all database defaults, later enrichment, proof records or every other producer lack those facts; none of those paths was exercised. The probe cannot turn a contact_attempted literal into evidence of delivery or service acceptance.

**Synthetic reengagement.** The fixture directly constructs an engaged card with a preexisting deflection_sealed entry. The event-count stub counts that literal; it does not reconstruct a prior engagement, proof history or a real reengagement transition. The branch shows that this supplied state gets no fresh deflection seal while the engaged-to-attempted compare/update still fires. Statespec contains an abstract overlay_reengage transition, and the app comment discusses the future need for per-engagement deduplication. Neither fact nor this fixture proves a production reengagement performer exists, that this initial state occurs in production, or that every possible path to it has been inspected. A preexisting seal could also model the deployment-boundary situation described in the app comment.

**Human confirmation and raw reason.** `confirm_handoff` at `packages/spine/triage/release.py:30` checks visible actor/reason text, calls a tenant assertion, conditionally advances contact_attempted to handoff_confirmed, and stages the supplied actor and reason. Here the assertion is a no-op and the reason deliberately says no contact occurred. The exact string is retained in the captured payload. This demonstrates raw visible-text acceptance at the selected helper seam; it does not establish a real person's truthful confirmation, a verified recipient acknowledgment, a clinical disposition, or a production authorization bypass. The visible console route at `console_api.py:998` obtains a `WitnessedOperator` through `require_operator` and passes that handle; its `HandoffIn` model bounds the reason and forbids extra fields. Those route/schema/guard behaviors were read but not executed. This experiment does not qualify them or justify describing a caller-supplied fictional helper actor as an authenticated operator.

## Instrument ceilings that must survive downstream reporting

- The cursor emulates responses to lock-bearing queries and conditional updates. It supplies no actual row locks, transaction commit/rollback, tenant isolation, constraints, durability, race behavior, retry behavior or failure atomicity. It does not validate the complete SQL semantics or every bound tenant/card parameter. Separate per-scenario connections and one synthetic card make its simplified event count sufficient for these scenarios only.
- No HTTP registration, request middleware, dependency injection, real session, authorization guard or database context is exercised. The environment object contains a supplied fictional tenant ID. A real tenant assertion is explicitly replaced.
- `DeflectionSealOut` is replaced with `SimpleNamespace`. The first-return capture contains only `sealed`; the real Pydantic model also declares `already_sealed=False`. These object captures are not exact API response serialization. The HTTPException outcomes are Python exceptions raised by the selected body, not observed HTTP exchanges.
- “Sealed” and “staged” are names in the selected function and capture. No durable staging row, proof fold, canonical-chain seal, cryptographic artifact or database commit was witnessed. A shared transaction in the source is not a tested crash-atomicity result here.
- No render, template, standing approval, real contact, phone/SMS attempt, provider response, retry ladder, clock, operator page, human judgment or emergency service was used. Confirmation changes only the scripted overlay; the experiment does not close a real card or establish the remaining terminal guards and support obligations.
- The nine sequences omit missing-card lookup, malformed IDs, invalid/oversize or invisible actor/reason inputs, multiple cards/tenants, concurrent callers and failure during SQL/event insertion. They do not qualify the entire emergency path or its privacy and clinical rules.

The instrument already discloses its main substitutions and synthetic reengagement. Keep these precise ceilings when citing it. No probe correction is required for the bounded observations; stronger claims require separate evidence and authority.

## Exact-byte binding

SHA-256 of packet artifacts:

| Artifact | SHA-256 |
|---|---|
| `characterize_current_handoff.py` | `ba67e42a498c480a410a341283256518a359d962d5b43652c9aac4382a68b668` |
| `characterization.json` | `282bc4eaf074a5ebcf20dd3e43af537ed61e5fcd81acd3158b0933d5cb421e5e` |

Six-source allowlist:

| Source | SHA-256 |
|---|---|
| `packages/spine/api/app.py` | `4a2b33e6776983313b2d40f22249a434fd1833192ede4e3ff99fb6f1023c4e5e` |
| `packages/spine/triage/release.py` | `aea85327a35d79118207b0bcd373d4ec31936876f48a47e5164668daeeecb7f5` |
| `packages/spine/reasons.py` | `0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f` |
| `packages/spine/api/console_api.py` | `bf25e61fff33a614443d194f0e06a13506a3f69133b2df0de255e21e0b2183fe` |
| `packages/spine/statespec/model.py` | `73ac43e65480e19d0a848cf74c8483bc8e898ef5aa2248a8a0592e4f17108742` |
| `ARCHITECTURE.md` | `8131b94d38f838b19c30531cc3f1caf72107cad33f5b13b4201af6c97984215f` |
