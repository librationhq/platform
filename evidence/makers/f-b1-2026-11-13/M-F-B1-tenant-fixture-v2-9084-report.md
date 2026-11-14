*Saved verbatim from the report of maker 9084 on F-B1; nothing below this line is added or removed.*

# Unit9007 tenant fixture V2 — maker9084, source only / unrun

Frozen2026-11-12T15:47:50Z. Requested Sol/high; observed served identity/effort unexposed. Maker, never checker; no acceptance claim. T2 fictional fixture-order cure. Owned clone `platform-f-9007-bootstrap-ri`, measured HEAD `ba43394a4a63f9331cbb3c36ef23b7b0de0ace7b`, branch `codex/f-9007-bootstrap-ri`.

Changed ONLY `packages/spine/tests/test_tenant_coherence.py` in product tree. SHA256 `fd3b24f3957cb50e8411f828eb32247834e146569547c245bf0da8baaa83816c`. Narrow delta +8/-4 against exact saved V1 `2f8ac980a7c59910427a640518704898fc3b408f093f6ee905a7de8905c9638e`: move existing tenant/card DML after BOTH existing schema FK creations and ALWAYS-state assertions; run the original replica probes in a second schema loop. One comment explains the pending-trigger ordering requirement. No assertion, constraint, callback, bound, product implementation or cleanup changed.

The existing rollback-only outer transaction remains. Both FK CREATEs and their original ['A','A'] assertions run before any fixture tenant/card inserts or replica transition. The same complete lawful/foreign rows, successful rowcount, exact23503/`bootstrap_new_fk_binding` refusal, one-row count, origin restoration and complete derived pending0 census remain intact.

Read the actual recorded failure excerpt and verified raw-log SHA `a939c1eafa6ef8b7b9339d61af5a6676b9493d95a142098bee8d3a3e5e68d445` at `units/9007/execution/hardener-312-v1/raw.log`: CREATE FK after cards DML raised ObjectInUse ('cards' has pending trigger events), followed by two aborted-transaction errors in this test. The run's other stack failures remain separate; this source cure does not address or reinterpret them. Provisional0135 belongs exclusively to maker9088; no SQL edited here. No apply edit.

Artifacts in this directory:
- `test_tenant_coherence.v1.py.txt`: exact pre-cure file.
- `V1-V2.diff`: exact narrow fixture-order cure.
- `FULL.diff`: full candidate tenant-module diff against committed base.
- `SOURCE.sha256`: exact cured source pin.

Actual tests/imports/compilation/builds/DB/Docker/sockets/process/resource operations/commits/pushes=0. `git diff --check -- packages/spine/tests/test_tenant_coherence.py` exited0 without diagnostics; source readback/hash/diff only. Runtime success, failure clearance and resource cleanup remain unestablished until root's admission and actual rerun. Reviewer9072 remains independent.

Rechecked unchanged frozen files: hardener `d222bdb001572bf586229e8aa57c7182299ec6a553b9f668f277a7f98e242c95`; bootstrap boundary `e2455486fdc53decfbf69143f2040a96a7183d8d5be75416cafee25e92a137f7`; release boundary `ad73d2e2a18e8e86e1062636abb627e1c92356baa75f43ad028aa1d8c438134f`. Root notified of freeze; no subsequent source edits.

Next: independent source reading9072, then root-controlled verification. Source work stops here.
