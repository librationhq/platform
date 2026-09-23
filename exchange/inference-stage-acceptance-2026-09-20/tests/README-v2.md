# Acceptance test coverage successor v2

T0, off-cliff preparation only; no execution. Frozen v1 test, preparation, bindings and README remain unchanged.

The independent reviewer identified two absent discriminators: a second tagged run or second tagged event created during the same assembly transaction as its already coherent original trio. A historical reinsertion can fail for a different birth transaction; a competing helper can fail for identity mismatch before the SQL reverse-member guard. Neither establishes these exact branches.

The only changed method is `test_ordinary_sql_structural_guards_and_null_negatives`. Each new subcase creates the coherent trio using the actual ordinary runner, inserts one additional tagged member carrying the same acceptance UUID and a fresh run/staging UUID, and lets the actual outer COMMIT fire deferred checks. It requires exactly `Result run reverse membership differs` or `Result event reverse membership differs`, then independently proves original trio and extra member absent and health unchanged. No constraints, product paths, clocks, roles or callable behavior are substituted.

All seven other new method ASTs, every prior helper, original nine regression methods/IDs, relay, fixture, source and SQL order remain unchanged. The selected test module becomes `test_acceptance_v2.py` under the same alias. Counts stay 37 whole modules, four empty packages, 144 SQL files and 17 exact test IDs. PREPARATION-v2 and BINDINGS-v2 bind the successor and retained original evidence. The predecessor README's scope and limits still apply.

Explicit stop: independently review this delta and the eventual instrument successor before execution. No runtime pass or source qualification is granted by this test cure.
