# Capture v2 — independent correction review

T0/off-cliff review of prospective T2 source and tests. I made none of this correction. This supplements, and preserves, `SOURCE-REVIEW.md` (`e8bf227c7cc631bfe63d3f45f656cc9d814c398f85f991775529f596a789b24e`). Static reads, hashes and AST comparisons only; no target import or execution.

**Source-ready for the finite ten-method qualification. F1 is corrected in source; no additional material defect found in the reviewed delta.** Runtime results, retained-pass integration and current authorization remain unestablished.

| Artifact | SHA-256 |
|---|---|
| `candidate02/prompts.py` | `3c8968ea135b9be349e831131a18af7048ce01ae1f20236f933347abd67f771a` |
| `tests/test_pass_inputs_v2.py` | `f57b9594ca425d025b5ad78be70f4e065a72f3e5d65aeffe3e7a3740325e4fbc` |
| `tests/PREPARATION-v2.json` | `6a80496dbaa68925bb174096701d7b248cc9d7b1c8560695bb27782c23cca30d` |
| `CORRECTION-v2.md` | `54dc1dcae0bf1c537ea429eb9afd96cf58a497e14d016c2640733619949077f4` |

I read the complete correction, both exact patches and both new test bodies. Static comparison confirms `capture_pass_inputs` alone changes in the subject, by wrapping only the bounded `load_release` call in `except ValueError` and raising the existing value-free `PassInputsUnavailable` from `None`. The loader, locks, raw data handling, frozen values, source-reference derivation and ratified strings remain unchanged. Psycopg database exceptions are outside that catch; this is a source conclusion, not an executed database-fault result. A broad catch around the whole capture was not introduced.

The added taxonomy method creates actual missing, wrong-kind, empty and 4097-leaf conditions. It checks the capture API's exact exception type and generic message, suppressed context, usable outer transaction after the nested rollback, idle status afterward, and later successful ordinary capture. It does not merely retest the loader in isolation. The added mixed-budget method inserts one report and 511 associated DEKs with real source witnesses, requires 512 captured versions with the correct kind counts, inserts the next DEK, and requires refusal while all 513 witnesses remain stored. It preserves the earlier snapshot and does not alter limits or delete evidence. These direct-report fixtures continue to carry null receipt IDs; no positive receipt issuance/transfer path is qualified by them.

All 17 original class method/helper source spans, including the original eight tests, are byte-identical; other existing top-level test functions are unchanged. Two new IDs are appended, yielding the exact declared ten. The patches reproduce the actual source differences. The selection changes only the complete prompts and test modules: ten whole modules, three empty package files, unchanged taxonomy and unchanged 134-entry SQL recipe/fixtures. Combined preparation/selection/schema verification rehashed 325 reference occurrences, 168 distinct paths, without discrepancy; the SQL digest remains `3b3f8fcb149227e8924259044b45d60c7e1597e5976de4ff0566c04ddeb15ca9`.

The original review's boundaries continue: historical capture is not qualified negative concern evidence, copied-source completeness, retained pass publication, current shield clearance or permission to call a provider. The unchanged source-writer contention test must still observe actual PostgreSQL blockers and committed freshness at runtime. Finite instrument readiness and actual ten-method outcomes remain separate obligations; this report is not a landing or platform verdict.
