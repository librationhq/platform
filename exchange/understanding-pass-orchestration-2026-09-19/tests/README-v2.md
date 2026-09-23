# Fixture isolation correction

Read `README.md` for the unchanged ten-method scope. The original test,
preparation and launcher remain preserved and unexecuted.

Independent review found that the graph-mutation subcase appends a node whose
label contains the shared `LATER` sentinel. The following subcase correctly
captures that already-existing label; the original blanket sentinel exclusion
would then reject truthful rendering before reaching its intended conclusion.

`test_pass_orchestration_v2.py` adds one per-subcase sentinel derived from the
existing marker and that subcase's fixed name. The report/graph mutation and
the prompt exclusion assertion use that same exact new marker. Thus prior
material is allowed when it was genuinely captured, while material added after
the current capture remains forbidden. The graph-node exclusion, actual parser
leaf-set assertions, stale-tail refusal, all other assertions and all ten method
identities are unchanged. Product, SQL, fixture privileges, runtime and port are
unchanged. `fixture-isolation-v2.patch` is the complete test delta.

`PREPARATION-v2.json` selects the successor test and binds its predecessor.
Static AST comparison confirms every other class/function is unchanged. No
target import, SQL, test, Docker or runtime execution was performed. Independent
source review and launcher rebinding/readiness are still required.
