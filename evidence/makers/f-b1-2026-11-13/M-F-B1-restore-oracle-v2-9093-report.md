*Saved verbatim from the report of maker 9093 on F-B1; nothing below this line is added or removed.*

# Restore-schema witness proposal 9093 V2

Status: source-only candidate, unexecuted, not SAFE or accepted. Maker requested Sol/high; actual served model is not exposed. Root owns execution and resources. The product file remains unmodified by this maker. Next action: independent source review, then root-authorized execution if accepted for execution.

## V1 correction

Independent checker 9072 correctly rejected V1's synthetic target inequality controls: they supplied unchanged source to the helper and compared its result to deliberately different strings. Those assertions did not exercise refusal by the new helper. V1 and its report remain preserved, but their target-corruption control claims are withdrawn. V2 passes each corrupted source definition into the helper and requires its exact-definition guard to raise. No controls have been executed by this maker.

## Preserved inputs and artifacts

- Full original: `test_hardener_names_its_catalogs.original.py`, SHA256 `f38d98ea89a0547ef51cfe25d637203e00b013ff1c1492a7c37ff38be5d62ff4`.
- V1 candidate: `test_hardener_names_its_catalogs.candidate.py`, SHA256 `378f279d298f240bfe935f76ea0ad06ce384a74906ca4bd38010e64a10c52004` (preserved).
- V2 candidate: `test_hardener_names_its_catalogs.candidate-v2.py`, SHA256 `254b22066178951953bdff07eaf557b7f850e0d6df35cdf3a8795224792e6f10`.
- Narrow V2 change: `candidate-v2.patch`; incremental V1-to-V2 change: `v1-to-v2.patch`. V1 `candidate.patch` remains preserved. The three complete observed before/after line pairs are unchanged.
- Read the complete current witness, `AGENTS.md`, `START_HERE.md`, Codex adapter, constitution Card/cliff definitions, and handoff walls. Pins read: Card `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`; Vision `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`.
- Historical source: `db/migrations/0083_the_gravest_switch_learns_who_and_why.sql:113-130,185-191` and `db/migrations/0106_the_signed_words_cannot_move.sql:85-89`. Neither historical file was edited.
- Exact failed run: `../execution/restore-diff-312/raw.log:14-44`. It contains three and only three schema diff hunks. The proposed six literal lines were copied from that raw diff, without copying the giant `BOOTSTRAP_CHECKED` line into the report. The original raw log remains intact.

The failed run reached a successful actual restore (36.374670 seconds) and explicit hardening of 472 pending RI triggers (2.213562 seconds). It failed at schema equality. Data equality and the restored lawful/named-23503 write leg were therefore not executed. Earlier module successes do not close this failure.

## Cause, with primary evidence

The historical SQL uses `length(...) BETWEEN 1 AND 512` as the first child of a longer AND chain. The parser initially represents BETWEEN as an A_Expr. During analysis, `transformAExprBetween` turns that child into a fresh AND of >= and <=; `transformBoolExpr` transforms and retains each child without flattening it. Thus the stored tree has AND(AND(lower,upper),trim,regex). [PostgreSQL REL_18_6 parse_expr.c, lines 1224-1311 and 1338-1370](https://github.com/postgres/postgres/blob/REL_18_6/src/backend/parser/parse_expr.c#L1224-L1370).

pg_dump asks `pg_get_constraintdef` for CHECK definitions. The deparser emits a parenthesis pair for each AND node when pretty-parentheses mode is off, exposing that nested child. [pg_dump.c, lines 9056-9065](https://github.com/postgres/postgres/blob/REL_18_6/src/bin/pg_dump/pg_dump.c#L9056-L9065), [ruleutils.c, lines 8889-8939](https://github.com/postgres/postgres/blob/REL_18_6/src/backend/utils/adt/ruleutils.c#L8889-L8939).

Restoring reparses the deparsed explicit AND chain, rather than the historical BETWEEN syntax. The grammar routes AND through `makeAndExpr`, which appends to an already-AND left child. Parentheses do not create a separate expression node. The restored tree is AND(lower,upper,trim,regex), so its dump lacks the nested pair. The outer `instruction IS NULL OR ...` remains. [gram.y, lines 14129-14132 and 14347-14353](https://github.com/postgres/postgres/blob/REL_18_6/src/backend/parser/gram.y#L14129-L14353), [makeAndExpr, lines 18139-18153](https://github.com/postgres/postgres/blob/REL_18_6/src/backend/parser/gram.y#L18139-L18153).

This explains exactly the three observed two-byte losses; it is not an assumption that arbitrary parentheses are irrelevant. The three concrete changes only reassociate conjunctions of the same length/btrim/regex predicates; operands, comparison operators, bounds, casts, null branch, and regex literal do not move or change.

Version evidence: root's `../execution/apply-312-v1/POSTGRES-VERSIONS.json` records owned-container binary probes for `postgres` and `pg_dump`: both report PostgreSQL `18.6 (Debian 18.6-1.pgdg12+2)`, with image ID `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. This maker read that evidence and opened the official PostgreSQL repository's REL_18_6 versions of all four files cited above. The relevant BETWEEN transformation, transformBoolExpr child retention, grammar AND flattening, CHECK deparse request, and BoolExpr parentheses code are present in that patch release. This links the primary-source mechanism to the probed binary version; it does not claim a Debian source-to-binary reproducible-build proof or a live SQL server-version query. The earlier failed run's wrapper independently checks the same cached image ID (`../execution/run_restore_diff_312.py:21,46`).

## Smallest proposed cure

`_schema_after_pg18_restore` produces one expected restored dump from the original dump. Each of the three complete original constraint lines, with leading/trailing newline, must occur exactly once. Only then is that complete line replaced with its complete, pinned restored line. No other bytes are transformed. The actual restored dump must equal the resulting complete expected dump byte-for-byte.

This is deliberately directional. A changed source definition, missing/duplicate line, or already-flat source fails closed and requests review. A changed restored bound, operator, literal, name, surrounding table, policy, privilege, function, RLS setting, or other schema byte fails equality. A target retaining the original nested form also fails: the accepted transformation is exactly the demonstrated one. Future PostgreSQL formatting changes or legitimate changes to these constraints need a reviewed update rather than an automatic expanded allowance.

The diagnostic still receives the untransformed source dump and actual restored dump, so all raw hunks remain visible on failure. Data dumps receive no added treatment. Migration ledger equality, all-schema dumping, hardener and callback metadata, RI censuses, 120-second bounds, real restore, final lawful write and exact named SQLSTATE 23503 violation, rollback, and owned database cleanup remain intact. The existing PG18 client restrict-token treatment is unchanged.

The alternative of rewriting the old migrations is forbidden history mutation. General whitespace/parenthesis removal would accept unexamined changes. A second restore database or a generic parser/canonicalizer would add resources and a broader equivalence relation without being needed for this fully enumerated difference.

## Controls included, still unexecuted

The DB-free unittest class retains the exact positive transformation and the six-byte length-difference check. For each of the three original definitions it changes lower bound, upper bound, AND to OR, regex negation, and regex character class, then passes that changed source into `_schema_after_pg18_restore` and requires `AssertionError`. A helper that only recognizes the constraint name or accepts a changed literal would fail these negative controls. Missing, duplicate, and already-flat source definitions likewise must raise.

V2 contains no synthetic target inequality controls and makes no control-based claim that an unrelated restored schema mutation has been exercised. Target recovery assurance remains the integrated full-dump equality assertion, which has not yet completed successfully with this candidate. These controls also do not independently prove PostgreSQL behavior; the historical SQL, observed raw diff, patch-version primary sources, and actual restore provide that evidence. An independent checker must review the six literal lines, not merely their names.

## Remaining runtime and review obligations

Root owns proportional execution and resources. At minimum the V2 helper control test and the actual complete restore witness remain owed, followed by required normal validation on the final product bytes and an independent checker signoff. The successful restore must reach complete-schema comparison, complete-data equality, migration-ledger and hardener/callback checks, lawful replica write, named `work_orders_tenant_card_fkey`/23503 rejection, and owned-database cleanup. Earlier failed runs do not establish those unexecuted legs.

Root will decide whether and how to execute additional integrated corrupt-bound/operator/other-schema controls. This proposal does not mandate three full restore reruns, and V1's more prescriptive control schedule is superseded. Any such controls must stay in owned disposable resources and leave historical migrations unchanged. No deployment, commit, push, or acceptance follows from this source-only report.

Clean stop for this lane: proposal and artifacts are written; no tests/imports/builds/DB/resources/commits/pushes or foreign-session interactions were performed. Only the assigned `units/9007/restore-oracle-9093` folder was written. Root owns the next action.
