*Saved verbatim from the report of maker 9093 on F-B1; nothing below this line is added or removed.*

# Restore-schema witness proposal 9093

Status: source-only candidate, unexecuted, not SAFE or accepted. Maker requested Sol/high; actual served model is not exposed. Root owns execution and resources. The product file remains unmodified by this maker. Next action: independent source review, then root-authorized execution if accepted for execution.

## Preserved inputs and artifacts

- Full original: `test_hardener_names_its_catalogs.original.py`, SHA256 `f38d98ea89a0547ef51cfe25d637203e00b013ff1c1492a7c37ff38be5d62ff4`.
- Full candidate: `test_hardener_names_its_catalogs.candidate.py`, SHA256 `378f279d298f240bfe935f76ea0ad06ce384a74906ca4bd38010e64a10c52004`.
- Narrow change: `candidate.patch` (102 lines of unified diff, including context).
- Read the complete current witness, `AGENTS.md`, `START_HERE.md`, Codex adapter, constitution Card/cliff definitions, and handoff walls. Pins read: Card `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`; Vision `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`.
- Historical source: `db/migrations/0083_the_gravest_switch_learns_who_and_why.sql:113-130,185-191` and `db/migrations/0106_the_signed_words_cannot_move.sql:85-89`. Neither historical file was edited.
- Exact failed run: `../execution/restore-diff-312/raw.log:14-44`. It contains three and only three schema diff hunks. The proposed six literal lines were copied from that raw diff, without copying the giant `BOOTSTRAP_CHECKED` line into the report. The original raw log remains intact.

The failed run reached a successful actual restore (36.374670 seconds) and explicit hardening of 472 pending RI triggers (2.213562 seconds). It failed at schema equality. Data equality and the restored lawful/named-23503 write leg were therefore not executed. Earlier module successes do not close this failure.

## Cause, with primary evidence

The historical SQL uses `length(...) BETWEEN 1 AND 512` as the first child of a longer AND chain. The parser initially represents BETWEEN as an A_Expr. During analysis, `transformAExprBetween` turns that child into a fresh AND of >= and <=; `transformBoolExpr` transforms and retains each child without flattening it. Thus the stored tree has AND(AND(lower,upper),trim,regex). [PostgreSQL REL_18_0 parse_expr.c, lines 1214-1301 and 1328-1360](https://github.com/postgres/postgres/blob/REL_18_0/src/backend/parser/parse_expr.c#L1214-L1360).

pg_dump asks `pg_get_constraintdef` for CHECK definitions. The deparser emits a parenthesis pair for each AND node when pretty-parentheses mode is off, exposing that nested child. [pg_dump.c, lines 9045-9054](https://github.com/postgres/postgres/blob/REL_18_0/src/bin/pg_dump/pg_dump.c#L9045-L9054), [ruleutils.c, lines 8887-8937](https://github.com/postgres/postgres/blob/REL_18_0/src/backend/utils/adt/ruleutils.c#L8887-L8937).

Restoring reparses the deparsed explicit AND chain, rather than the historical BETWEEN syntax. The grammar routes AND through `makeAndExpr`, which appends to an already-AND left child. Parentheses do not create a separate expression node. The restored tree is AND(lower,upper,trim,regex), so its dump lacks the nested pair. The outer `instruction IS NULL OR ...` remains. [gram.y, lines 14129-14132 and 14347-14353](https://github.com/postgres/postgres/blob/REL_18_0/src/backend/parser/gram.y#L14129-L14353), [makeAndExpr, lines 18139-18153](https://github.com/postgres/postgres/blob/REL_18_0/src/backend/parser/gram.y#L18139-L18153).

This explains exactly the three observed two-byte losses; it is not an assumption that arbitrary parentheses are irrelevant. The three concrete changes only reassociate conjunctions of the same length/btrim/regex predicates; operands, comparison operators, bounds, casts, null branch, and regex literal do not move or change.

Version limitation: cited source is PostgreSQL REL_18_0. The fixture source names `pgvector/pgvector:pg18`, while the actual execution wrapper independently checks cached image ID `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a` (`../execution/run_restore_diff_312.py:21,46`). This maker did not query the running server or image. Root will capture server and pg_dump patch versions in its next authorized execution; until then this is an observed-match explanation from the release's primary source, not a verified patch-version claim.

## Smallest proposed cure

`_schema_after_pg18_restore` produces one expected restored dump from the original dump. Each of the three complete original constraint lines, with leading/trailing newline, must occur exactly once. Only then is that complete line replaced with its complete, pinned restored line. No other bytes are transformed. The actual restored dump must equal the resulting complete expected dump byte-for-byte.

This is deliberately directional. A changed source definition, missing/duplicate line, or already-flat source fails closed and requests review. A changed restored bound, operator, literal, name, surrounding table, policy, privilege, function, RLS setting, or other schema byte fails equality. A target retaining the original nested form also fails: the accepted transformation is exactly the demonstrated one. Future PostgreSQL formatting changes or legitimate changes to these constraints need a reviewed update rather than an automatic expanded allowance.

The diagnostic still receives the untransformed source dump and actual restored dump, so all raw hunks remain visible on failure. Data dumps receive no added treatment. Migration ledger equality, all-schema dumping, hardener and callback metadata, RI censuses, 120-second bounds, real restore, final lawful write and exact named SQLSTATE 23503 violation, rollback, and owned database cleanup remain intact. The existing PG18 client restrict-token treatment is unchanged.

The alternative of rewriting the old migrations is forbidden history mutation. General whitespace/parenthesis removal would accept unexamined changes. A second restore database or a generic parser/canonicalizer would add resources and a broader equivalence relation without being needed for this fully enumerated difference.

## Controls included, still unexecuted

The added DB-free unittest class exercises the same helper used by the witness. Its positive fixture accepts the exact three transformations and requires a six-byte length difference. For each allowed line it changes lower bound, upper bound, AND to OR, regex negation, and regex character class; each target must differ from the expected dump. It checks missing/duplicate/already-flat source definitions fail closed. It also rejects an unrelated CHECK bound change, unrelated parentheses-only change, and ENABLE-to-DISABLE RLS change. These are falsifiable controls against a cure that deletes lines by name or normalizes all parentheses.

The controls do not independently prove PostgreSQL behavior; the historical SQL, observed raw diff, primary source explanation, and the actual restore leg provide that evidence. An independent checker must review the six pinned literal lines, not merely accept the mapping's names.

## Required runtime obligations

1. Preserve source SHA checks and normal resource ownership. Capture actual server version and pg_dump version with the same pinned image. No candidate execution has occurred in this lane.
2. Run `RestoreSchemaGroupingAllowanceTest`, plus a separate mutation control that broadens an allowed line to ignore a changed bound; the control must turn red. Root may implement this as a throwaway candidate mutation in its own isolated execution lane.
3. Execute the actual restore witness with the candidate. It must finish complete-schema comparison, complete-data equality, migration-ledger and hardener/callback checks, lawful replica write, named `work_orders_tenant_card_fkey`/23503 rejection, and owned-database cleanup. Record failure as failure; none of these unexecuted legs can be inferred from the earlier run.
4. Independently falsify the integrated schema assertion: arrange a controlled altered upper bound or AND-to-OR in one restored constraint before the dump, then an unrelated schema/RLS change. The whole-schema assertion must reject both; roll back or discard that owned database afterward. Do not mutate the source fixture or historical migrations to perform this control. These controls may run separately from the normal witness in a root-owned disposable database.
5. Run the required whole modules/normal validation on the final product bytes and obtain an independent checker signoff. Maker 9093 cannot sign this cure. No deployment, commit, push, or acceptance follows from this source-only report.

Clean stop for this lane: proposal and artifacts are written; no tests/imports/builds/DB/resources/commits/pushes or foreign-session interactions were performed. Only the assigned `units/9007/restore-oracle-9093` folder was written. Root owns the next action.
