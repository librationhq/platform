# Retained-pass v3 instrument rebind

No material instrument defect found in this disabled successor. This review
covers only root's launcher and selection rebind. I authored the subject,
tests and schema correction; their independent approval belongs to the
separate reviewer. Original READINESS.md remains the instrument baseline.

- run_db-v3.py: `12a050f2be27a3ea9ab5078c7f67addbaf1378a2cd7b6353999400c23c2a8a80`
- SELECTION-v3.json: `5206bbe2bc68d4d35ee4adf10f37ded007d352739dda63ef04ec4c74062a7c7b`
- Tests PREPARATION-v2.json: `06b02bb7072ecf2aef5654b398e38f0a9d823a0929100ea236dee2738b7ebd87`

Static stdlib-only comparison confirms every launcher function/class AST is
unchanged. The only runner differences are fresh output run02, selection
filename and selection hash. The selection changes only the preparation
reference and SQL index 132 to candidate02/schema.sql
(`c25653bba35b9b1713fbf7cb52b2c5e4b51fcb088aeb75c905cbd4a6b603e4f1`).
The complete 16-module map, nine IDs, 135-input SQL order, fixture privileges,
runtime, parent lifecycle, port and process/network/native/CA controls remain
unchanged. Materialized SQL digest matches the successor preparation; 164
distinct referenced paths rehash without mismatch. run02 is absent.

Execution is still disabled with no review references. A narrow enabling
successor may bind the exact accepted independent source/test correction
review and this instrument review, set execution_enabled true and clear the
unmet text, updating only selection identity constants. Inspect that finite
delta before the bounded run. Preserve run01's schema failure. This review
neither proves the corrected SQL parses nor claims any test has passed.
No target import, SQL, Docker or test execution occurred.
