*Saved verbatim from the report of door 9072 on F-B1; nothing below this line is added or removed.*

# Restore oracle proposal9093 — independent challenge9072

Signed 2026-11-12. **The exact three-line allowance is source-supported and narrow enough for separately admitted verification. The synthetic negative-target tests overstate their value and should be narrowed. No runtime SAFE or restore acceptance.** No product edit, import, test/build or resource operation by this reviewer.

Read whole candidate/patch/report and all three actual raw hunks. Candidate SHA `378f279d298f240bfe935f76ea0ad06ce384a74906ca4bd38010e64a10c52004`, patch `24843dccd1ab002afde3a1767ae00b128d9f6b076a3b7ed8e5950e391393266d`, report `4958a4f48e7ac0329276a3a3399047a18ea08ba3a0891844bf870cc0a8854ff0`; these matched before/after. Product remains original `f38d98ea89a0547ef51cfe25d637203e00b013ff1c1492a7c37ff38be5d62ff4`. Actual restore-diff raw SHA `273e3dc0bbd80147da70dd6f368e731d36ad97dd96696dca43f92d8ddd5e0318`. Historical0083/0106 still contain the corresponding BETWEEN predicates.

## Semantic basis and scope

Independently opened the cited primary REL_18_0 source. [parse_expr.c](https://github.com/postgres/postgres/blob/REL_18_0/src/backend/parser/parse_expr.c#L1214-L1360) constructs a two-comparison AND for BETWEEN; BoolExpr analysis retains transformed children. [gram.y](https://github.com/postgres/postgres/blob/REL_18_0/src/backend/parser/gram.y#L18139-L18153) flattens an already-AND left operand during explicit AND parsing. [pg_dump.c](https://github.com/postgres/postgres/blob/REL_18_0/src/bin/pg_dump/pg_dump.c#L9045-L9054) obtains CHECK text through pg_get_constraintdef, and [ruleutils.c](https://github.com/postgres/postgres/blob/REL_18_0/src/backend/utils/adt/ruleutils.c#L8887-L8937) emits parentheses for the nested Boolean node. This corroborates the observed mechanism; it does not bind those source versions to the actual image binary.

All three full-line pairs match the actual hunks, including indentation, names, operands, casts, literals, operators and outer instruction-null branch. Only the inner conjunction grouping changes: (L AND U) AND trim AND regex becomes L AND U AND trim AND regex. These unchanged text predicates have no volatile/subquery operands; reassociation preserves conjunction truth values including NULL. This is a proof about these six literal lines, not arbitrary parenthesis deletion or all PostgreSQL deparsing differences.

The wrapper pins actual image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`; server/pg_dump patch versions were not captured in the reviewed raw. Capture them before making a patch-version attribution. REL_18_0 explanation plus an exact observed image-specific match supports a reviewed finite allowance, not a version-universal rule.

Each full original line must occur exactly once before replacement. Missing/duplicate/already-flat source refuses. Actual restored schema must equal the **entire** directionally transformed original dump; unrelated bytes, altered constraint values, policies, privilege and RLS text remain compared. No line is removed by name. Data comparison receives no added treatment; ledger/posture/census/replica checks,120s bounds and exact database cleanup stay intact. Existing restrict-token filtering is unchanged. Future legitimate source or formatting changes intentionally need review.

## Supported control-quality finding

The positive exact-output fixture and missing/duplicate/already-flat source guard tests exercise real helper behavior. Most added negative-target assertions do not: every call passes the same unmodified source to the helper, then assertNotEqual compares its fixed expected output to a deliberately changed byte string. Those cases mostly restate byte inequality and do not demonstrate rejection by an integrated acceptance path. They should not count as adversarial coverage against a widened oracle.

Smallest useful narrowing: retain the positive mapping and source-shape guards; pass bound/operator/regex/name-corrupted **source** into the helper and assert its exact-definition refusal, and test preservation of unrelated source bytes through transformation. Actual restored-target corruption should later exercise the real whole-schema equality seam, rather than add more expected-versus-corrupt inequality examples. No new parser, normalizer or harness framework is needed. This is a witness-quality limitation, not evidence that the current exact whole-schema equality accepts those corruptions.

The actual run restored/hardened but stopped at schema mismatch. Complete data equality and restored lawful/named23503 probes still need real execution, alongside meaningful fail-closed controls on final frozen bytes. Earlier success, this semantic reading and pure controls cannot supply those results. No historical SQL rewrite or broader equivalence allowance is authorized by this review.
