# Independent code review: approval integrity

**Verdict: DO NOT LAND.** One confirmed P1 privacy finding remains in the reviewed product. The concurrency/content-binding mechanism passed the focused checks below. This verdict covers the submitted product, not a future cure or a later comprehensive adversarial pass.

Reviewer: delegated Codex agent `/root/approval_code_review_one`, report-only, maker of no submitted product or test file. Base `eb18e296d91b619dfa7359eb26694c789e6d84c7`; HEAD `33c8c225c982054a55cc72dbd7b52fdd0af746ae`; working-tree bytes are recorded in [code-review-one-manifest.json](code-review-one-manifest.json). The manifest enumerates every reviewed path: 15 paths from `git diff --name-only BASE`, plus four untracked paths (the acceptance brief, design report, and two production modules), for 19 paths total.

The report/probes are T0 fictional sandbox work; the submitted implementation is T2, adjacent to authorization and proof integrity. I read START_HERE, the whole THE_HANDOFF, the Codex adapter, the Card, the local acceptance brief, and applicable source/spec context. The session instrument reports an in-flight-state disagreement and cannot authenticate GitHub or fetch checkpoint refs; neither was treated as a clean external state. No full oracle, deployment, send, gate edit, vault access, hidden case access, founder-sheet access, or parked-package work was performed. Product and canon remained untouched by this reviewer.

Pins, from tool output:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0  1_Vision.md
```

## P1: new authenticated read exposes role-restricted declaration flags

**Confidence: 10/10.** Location: `packages/spine/api/console_api.py::console_approval_review`, lines 1643–1650; `packages/spine/notify/approval_review.py::read_approval_review`, lines 45–48. Related rendering: `web/src/console/CaseRoom.tsx::ReviewSignPanel`, lines 662–675.

The route checks only witnessed operator identity and tenant, then returns the entire artifact. The newly reachable artifact contains `criteria_trace` groups with `declared` and `high_need` flags. The graph-release role restriction is not checked. The UI additionally exposes the flags directly. Motivating lines:

```python
# console_api.py
operator: WitnessedOperator = Depends(require_operator),
return read_approval_review(
    conn, tenant_id=os.environ["SPINE_TENANT_ID"],
    notice_id=str(notice_id), approver_ref=operator.handle)

# approval_review.py
artifact = rendering_artifact(conn, tenant_id=tenant_id,
                              snapshot_id=str(row[0]), notice_id=notice_id)
return review_for_artifact(conn, terms=terms,
                           approver_ref=approver_ref, artifact=artifact)

# compose.py::rendering_artifact, lines 188–191
criteria_trace = [
    {"declared": d, "high_need": h, "under_doubt": u, "stale": s,
     "edge_types": list(e), "people": n}
    for (d, h, u, s, e), n in sorted(grouped.items())]
```

```tsx
// CaseRoom.tsx, lines 664–665
{trace.declared ? ' · declared dependency' : ''}
{trace.high_need ? ' · additional support need' : ''}
```

Authority: `ARCHITECTURE.md` §5.6, lines 723–724, says “declared-dependency flags are visible only to the roles the graph release names”; its authorized-insider threat row at line 1898 repeats role-scoping as a restraint. `session.py::WitnessedOperator` (374–382), `_SEAT_SELECT` (474 onward), and `require_operator` (521 onward) establish identity/active seat/tenant, with no role or graph-release grant. I found no adjudication lifting this restriction in targeted searches of fix_plan, DECISIONS, FORKS, RESEARCH, and evals/records. A witnessed identity does not establish the separately required grant.

The reproduction uses real fictional `declared_dependencies` rows, the production `assess_and_draft` / `seal_assessment` path, and the actual authenticated HTTP endpoint. It does not invent trace JSON or bypass the supported assessment writer. [code-review-one-privacy.py](code-review-one-privacy.py) and [its capture](code-review-one-privacy.txt) reproduce four observations: two audience sizes × two seeded operator identities.

```text
audience=1, ops-lead:    HTTP 200; declared=true; high_need=true; people=1;
                        sample_count=0; sample_suppressed=below_k
audience=1, dean-rivera: HTTP 200; declared=true; high_need=true; people=1;
                        sample_count=0; sample_suppressed=below_k
audience=6, ops-lead:    HTTP 200; declared=true; high_need=true; people=6;
                        sample_count=5; sample_suppressed=null
audience=6, dean-rivera: HTTP 200; declared=true; high_need=true; people=6;
                        sample_count=5; sample_suppressed=null
```

For one person, sample suppression does not hide that person's sensitive classification from someone who knows the audience. For the six-person declaration-only audience, every sampled reason reference is necessarily in the disclosed declared/high-need class. The refs are actual dependency-row IDs emitted by the engine, not inline member names. I did not demonstrate name resolution through a second endpoint and do not claim that stronger exploit. Neither operator request checks a release-defined role grant, and the fixture's graph release grants none. The existing public notice response lacks these trace/flag fields; this new endpoint creates the exposure.

**Required correction:** enforce the release-defined audience-evidence authority before serving restricted fields, or prepare an explicitly withheld review projection with the same shape for every audience and re-evaluate its approval-binding contract. Do not fix only the UI or only the sample: the HTTP payload and small-audience trace are sufficient. A refusal triggered only by the presence of declarations also reveals their presence. No parked package needs to be changed to close this newly introduced read.

The absence of a full recipient list does not excuse this defect: full-list access logging and dependency-flag role scoping are different clauses in the same governing paragraph. The design report's no-full-list disclaimer is true, but it is not authority to expose the restricted flags.

## Checks completed

The independent corrected DB run is [code-review-one-probe-corrected.txt](code-review-one-probe-corrected.txt): **16 passing tests**, consisting of ten submitted ApprovalReview tests inherited by the probe class and six additional reviewer tests. Their definitions are in [code-review-one-probe.py](code-review-one-probe.py). The additional tests drive:

- instruction-writer-first contention, measured using `pg_blocking_pids`, followed by stale refusal;
- changes to owner, urgency, expiry, safety-adjacent status, and approvable lifecycle state;
- rollback of a successful inner approval when the outer transaction fails;
- commitment reconstruction solely from the retained approval artifact/digest and approval event's review terms, with no duplicate body in the event;
- review GET business-row counts unchanged and public read free of the new trace fields;
- two concurrent approval attempts, a measured wait, one successful signature/event, and one refusal.

The ten submitted tests additionally exercise reason-only rejection, stale instruction replacement, unchanged exact artifact/actor, non-transferability across notices/operators, missing-session/missing-notice behavior, both winning orders for supported snapshot insertion, instruction-update blocking when approval wins, and event-write rollback.

A separate [cross-tenant probe](code-review-one-cross-tenant.txt) passed: an actual foreign-tenant notice and an absent notice returned identical authenticated 404 bodies. This used the same reviewer DB worker after confirming its previous container was absent.

The independent [UI probes](code-review-one-ui.test.tsx) passed in [code-review-one-ui-resolved.txt](code-review-one-ui-resolved.txt): operator replacement and notice replacement each cancel the pending hold, issue no approval request, clear the reason, and disable confirmation. The tests use jsdom; they do not claim visual layout or accessibility acceptance.

The submitted UI run in [code-review-one-submitted-ui-final.txt](code-review-one-submitted-ui-final.txt) passed **65 tests across two files**: CaseRoom and ApprovalReview. That capture predates the parent's last helper-wait refinement; I read the final refinement but do not relabel this capture as a run of later bytes. Its preservation of the original positive/negative assertions is visible in the final diff. Parent-side final full-web and full-oracle results remain separate evidence.

The final test setup change from aliased class setup/teardown to explicit `start_db`/`stop_db` and identical fictional fixture setup was independently read. The later privacy reproduction ran successfully using that explicit final setup. No gate selection, threshold, or sealed test instrument changed in the submitted diff.

Review of the production code found that:

- `ApproveIn` still forbids extra actor/snapshot/content parameters and now requires the commitment; `require_operator` supplies the actual actor.
- `locked_notice` acquires lineage coordination before the notice row and rechecks the card/lineage after waiting. `seal_assessment` takes the same lineage lock before insertion. Supported callers were traced, including C1b's newly inserted notice, reassessment, and the instruction route.
- Full artifact plus snapshot digest and mutable terms are included in the current commitment; comparison precedes the approval INSERT; the outer transaction contains the artifact reads, INSERT, notice transition, and staged event.
- The confession exact-snapshot postcondition and freeze reads remain present. The disclosed final freeze-check/commit window is not closed by this cure and was not presented as closed.
- `artifact_hash` and historical artifact interpretation are unchanged. The approval event keeps a pointer and review context; `store/fold.py` retains payload keys except the separate `_actor` envelope.

The acceptance basis and design report are evidence, not proof that these behaviors are complete. The red-first commit/capture claims agree with their actual changed paths and observed failure text. The baseline reason-only request returned 200; missing new endpoints account for the other backend reds; the two UI reds displayed public words. I did not rerun those historical reds because the supplied history already establishes their temporal order and the current regression tests were independently driven.

## Limitations, reviewer errors, and stop

The complete oracle, external CI, browser layout, full accessibility, privileged SQL bypass, monotonic assessment order, postapproval expiry policy, audience-view role system, and platform readiness were not verified by this review. The current hash is not proof of human comprehension; its own docstring correctly says so.

The first independent action-term probe mistakenly assigned `safety_adjacent=False` when it was already false. Its 200 was a fixture error, not a product failure. The corrected probe toggles the reviewed value and passes; both captures remain. The first off-tree UI launcher failed on a Vite temporary-directory permission, and the next on resolving the JSX runtime outside the web root. An off-tree native-loader configuration with explicit runtime aliases then ran the two probes successfully. The early submitted UI run reproduced the asynchronous sign-panel fixture timing failures; the parent disclosed test-only corrections, which were read. No earlier failing capture was overwritten.

`git diff --check BASE` also reports a new blank line at EOF in the historical UI-red capture. I did not treat historical capture whitespace as a product defect or rewrite its evidence.

All DB use was reserved to `SPINE_TEST_WORKER=24130`, container `spine-intake-test-pg-24130`. Its absence was verified before each startup and after the final probe. No other worker's database was touched. All authored files are off-tree in this report directory. The skill's review checklist was used within the report-only assignment; no fix-first product mutation, external comment, telemetry upload, or approval was made.

Durable lesson from this review: a canonical artifact suitable for immutable storage is not automatically an authorized HTTP response. The stored trace's privacy rules must be enforced at the newly introduced read, even when counts and samples already have a k-threshold.

**Recorded stop:** ordinary code review complete, current product refused for P1. The parent owns the cure and its authorization; any changed product needs a new review of its actual bytes. The parent's proposed uniform safe projection is not approved by this report. In particular, binding only public fields plus immutable snapshot identity is narrower than the current acceptance requirement that every full-artifact change stale the review: renderer-derived fields such as k-threshold/sample policy or link-rule versions can change independently of snapshot identity. That tradeoff must be resolved explicitly, not represented as preservation of the original full-artifact promise.

### Read-back addendum

After the report manifest was captured, the parent began adding the privacy regression `ApprovalReview.test_review_withholds_restricted_data_for_small_and_larger_audiences`. I read that new test and its fixture: it uses real declarations and production assessment, checks both seeded operators, and demands that ordinary/protected responses omit the sensitive fields with the same shape. It is proposed cure work against the P1 above, not a green claim from my earlier run. The manifest remains the exact original reviewed snapshot rather than silently rebinding the old captures. At this read-back the only drift from that manifest was this test file; product hashes still matched.


### Later design challenge, separate from the verdict above

The parent accepted the P1 and requested bounded feedback on a revised binding design. A full-review commitment salted with an HMAC-derived per-input opening preserves the hidden artifact in the commitment; disclosure of that opening nevertheless permits dictionary testing of the approved hidden values. Retaining the opening in the proof event would therefore defeat the intended withholding: `proof/export.py::export_card` exports event payloads, and identity/tenant access is not a graph-role grant. The parent accepted that objection.

The next proposal retains the 32-byte opening only on the immutable approval row beside the existing artifact and snapshot digest, while the event keeps the commitment and safe action context. A bounded source inspection found that the existing notice reader selects the artifact but returns only signed words through its typed projection; the public token page and approval response select named fields; the proof exporter reads events without joining approvals. This supports the narrower claim that private row retention creates no observed new HTTP exposure path. It is not a finding that database access implements graph-role authorization.

Required checks for that revision include recursive absence of the opening and snapshot digest from actual serialized GET/approval/ledger/export responses, including folded event payloads; immutable 32-byte opening storage and compatibility with historical NULL rows; and reconstruction from retained artifact/digest/event terms without current rendering or the current master key. The parent has now begun changing production files, including `notify/approval_review.py` and a new migration `0124_the_review_opening_stays_private.sql`. Those changing bytes are outside this report's original manifest and passing captures. This design feedback does not clear the original DO NOT LAND verdict; review of the completed cure is a separate act.
