# Independent candidate03 source review

2026-09-23 · `/root/whole_pass_independent_review`. T0/off-cliff, report-only exact successor review. I authored none of this source cure and performed no target import, SQL or runtime execution.

**Approved as the narrow source successor for separately reviewed qualification.** No blocking defect found in this two-character syntax correction. This is not successful PostgreSQL setup or a unit-test pass.

Independently verified `BINDINGS-v3.json`: 4,006 bytes, SHA `f200a8c05c5c14c29cdaa90d1454f6f585ed8cfcf1c7fe4f33cc2e14b92165fc`, and all 14 direct bound references. Candidate03/schema.sql is 32,186 bytes, SHA `3eb1960f95d52cab61a437f985667e7533baf537ec5acde76057478420fdad80`; the exact reproduced patch is 997 bytes, SHA `00af0bdbf56aa76311c7fca7571250aff2406cf32d7892847703a0d865da17a7`. Every other schema byte matches candidate02.

The only change wraps the CASE operand of `x.literal IS DISTINCT FROM` at file lines 112–113 in parentheses. This addresses the actual setup failure recorded in unit-rehearsal-v1/OUTCOME-run01.md, SHA `9e13afdf8135b1547586f36caa66b4f895345c48c5620a413b4a438904b2f9b1`: the procedural IF scan otherwise stops at that CASE's first THEN. The grouping preserves the intended model-declined/completed literal choice, all surrounding disjunctions, NULL semantics, guards, locks, ownership and error code. It requires no broader CASE rewriting or weakened validation.

The Python evidence helper remains byte-identical (`e764c13fb42fa2108ac9ea78c927cab343760c4d1e50df90cb0d472fa8aaff70`). The base binding now explicitly names the already reviewed source08 (`5a02886bda33991c280efced855ea8ea93d7e6a0934df3d7644fec76c3746dca`), matching the separately prepared unit path. Historical draft artifacts remain ancestry; this source binding selects zero tests and grants no execution by itself. The actual 17-method preparation/instrument successor must select this exact schema before any new run.

The failed candidate02 output and prior reviews remain preserved. All Q5 runtime behavior—including historical membership, publication, actual fold/quarantine, unknown-COMMIT recovery and cleanup—still needs evidence. Missing attempted-use production, whole-worker integration and responsible-human delivery remain outside this source cure; no completion, activation or landing claim is made.
