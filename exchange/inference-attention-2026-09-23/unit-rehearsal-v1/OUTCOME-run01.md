# Independent saved outcome audit — Q5 unit run01

2026-09-23 · `/root/whole_pass_independent_review`. Read-only audit of saved output and bound inputs; no execution, Docker probe or source/test cure by this reviewer.

**FAILED during SQL setup. No child or unit test ran.** The first 160 SQL files completed; file 161, Q5 candidate02/schema.sql, failed with psql exit 3 while compiling `check_historical_queue_run`. The two remaining fixture files were not attempted. The 17 selected methods have no execution result from this run.

| Artifact | Bytes | SHA-256 |
| --- | ---: | --- |
| `run01/parent-results.json` | 163,696 | `9edda7be449fb424be77552743adff0cb7ab571233cbe4523bd2d4843cd5963e` |
| `run_db-enabled.py` | 33,393 | `48cbb1c5ee586a402193574c539e07466602bf4e0356271a322386f9d50531f0` |
| `SELECTION-enabled.json` | 65,344 | `d3371dd550fc6920b7a8f59a21ee0ab68993b3a5025b0aa473132daada7bfbc3` |
| Failed candidate02/schema.sql | 32,184 | `7a88799936fec33e1c985af0e23183303bc6110ba5e66bdc5e277c50c613962b` |

The selected preparation remains `UNIT-PREPARATION-v1.json`, SHA `b705c35780605371ccea4a28ed29b4bb3789fd061de4eafae68bd43db35e7523`: 83 declared modules, 163 ordered SQL files, 17 explicit methods. Independently rehashed 549 reference occurrences across 279 paths in selector/preparation. The parent's 83 selected module mappings match that inventory exactly; these are declared mappings, **not observed child import origins**. Its 160 applied SQL entries match the ordered prefix exactly. There are 161 psql command records: 160 exit zero and the final one exits 3 with the same diagnostic recorded in the parent's error.

The diagnostic identifies an unexpected end at `IS DISTINCT FROM CASE WHEN ...` on statement-relative line 72. The exact source location is candidate02/schema.sql lines 112–113, inside the PL/pgSQL IF at line 111. The unparenthesized CASE's first THEN terminates the procedural IF-expression scan, leaving an incomplete SQL expression. PostgreSQL 18's primary parser source corroborates the mechanism: `expr_until_then` reads to K_THEN, and the scanner stops at that token when parenthesis depth is zero. [PostgreSQL PL/pgSQL parser](https://raw.githubusercontent.com/postgres/postgres/REL_18_STABLE/src/pl/plpgsql/src/pl_gram.y).

The minimal recommended successor encloses only that CASE expression in parentheses: `IS DISTINCT FROM (CASE ... END)`. No predicate, literal, admission, lock or error classification needs changing for this syntax defect. This recommendation is not a successful compilation claim; the corrected exact source must earn setup and test evidence. My earlier source-v2 review missed this syntax defect. Its source approval remains historical and is superseded by this actual setup failure for runtime readiness; no previous bytes are changed.

The parent saved `child_spawned=false`, `child_reaped=false`, and null hashes for `child-terminal.txt`, `tests.txt`, and `child-results.json`; all three files are absent. False `child_reaped` is inapplicable here because no child existed, not evidence of an unreaped process. Parent elapsed time is 36.685659165959805 seconds, with no recorded interruption, input drift or cache creation. There is no child guard, fold, callback, origin, assertion or timing result to infer.

The saved 177-command record establishes owned containment: initial exact-name lookup empty; cached pinned arm64/Linux image; one owned container `970f4915a3137a74bd5aa85e26f166f8bed8150fb23f191fe0939c2e0e9270d5`, owner label `971cdfb065244d66a9cab09d77599c7d`; both inspections match that ID, label, image, 127.0.0.1:9878 binding, 1 GiB/2 CPU/256 PID limits. Readiness returns six 2s then zero. Final removal targets that exact owned ID with volumes, exits zero, and the final exact-name lookup is empty. This agrees with `owned_container_absent=true`; no current Docker state was queried.

Q5 historical membership, publication, fold/quarantine and recovery behavior remain unqualified by this run. Source08 product behavior and the separate monitoring candidate are not evaluated by a setup-only failure.
