# Independent saved-outcome audit — first whole28 run

2026-09-23. `/root/whole_pass_independent_review`, maker of none of the instrument, tests or product. T0/off-cliff audit of saved files and bound sources only; no target import, SQL, runtime probe, Docker, Git, cure or rerun by this reviewer.

**FAILED — all 28 selected tests errored in shared setup; no whole journey or cleanup test body was reached.** Parent and child both record `passed: false`; the owned child exited 1. This result cannot qualify any of the proposed whole-pass, F1 or F2 behavioral claims. The separate retained37 PASS is unchanged and does not substitute for this failed cohort.

Exact saved output hashes:

| `run01/` file | Bytes | SHA-256 |
| --- | ---: | --- |
| `parent-results.json` | 161439 | `adca8a7923b5dfe92cb2df25b5aa173736f013c91ff4e8e16780fbcdd8fc47d2` |
| `child-results.json` | 264087 | `302d32d38b9c5633ddec7c1e96ff1948396634ed889735f772e2be916ac21e4f` |
| `tests.txt` | 39837 | `3acf6101d3db44a21e0810c7bb189c3a3e1333c9a6751a48ce0b799066fafa79` |
| `child-terminal.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |

The parent-recorded output hashes reproduce. Its runner/selector/runtime pins match the reviewed enabled runner `67f808c2fccbd1c263084acad97efb3912f96b814d7ce9d59943c2218b38639e`, selector `f53b6aea208f0405326751a5aaf108b5443a849a010d73450169fa0397ca2e7d` and runtime `9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946`. Preparation remains `1aed392421b11e84374420c1d62dcbcae6639ec844942ad92680b511ad2e4133` and source remains approved source-v6. Readiness and enabling reviews remain preparation evidence, not successful execution evidence.

All 28 individual result lines are `ERROR`, in exact preparation order: 22 journey IDs and six cleanup IDs. Their identities also equal the child's sorted inventory. I parsed every error block: all show `test_whole_pass_v1.py:112`, `setUp`, then Psycopg `connection.py:300`, `execute`, ending in `psycopg.errors.CheckViolation` for `a_cite_names_an_authority_and_a_date` on `spine.ai_model_routing`. There are 28 errors, zero assertion failures, zero skips and zero expected failures/unexpected successes. The result summary is `Ran 28 tests in 4.857s`, `FAILED (errors=28)`.

The failed fixture inserts cite `FICTIONAL WHOLE-PASS FIXTURE`. The already-applied migration `db/migrations/0105_the_mind_is_routed_by_ratified_rows.sql:103` requires a cite to match `^[A-Z][A-Za-z0-9-]+ [0-9]{4}-[0-9]{2}-[0-9]{2}$` when present. The fixture lacks that structure. This is a concrete fixture prerequisite failure, not evidence that the product routing constraint should be weakened. Every failed row is the first U1 route attempted during setup. Actual assembly and all selected test methods occur later and are unestablished; the empty child terminal contains no journey/cleanup observation markers. A prospective correction must retain the existing constraint and honestly identify fictional fixture authority/date, without implying founder production ratification.

The supporting instrument evidence is consistent despite the test failure:

- All **160 SQL inputs** match preparation paths, hashes and order. Each corresponding exact-container `psql -X ... -v ON_ERROR_STOP=1 -q` command returned 0. Three initial readiness polls returned 2, followed by a successful readiness poll; these are not SQL application failures.
- All **81 selected module origins** equal their prepared path/hash pairs. I independently reproduced the 424 observed runtime/source file hashes and all 15 recorded native image hashes. The child has 463 total recorded module origins. Host product/kernel match the bound runtime. The two system-library images use declared macOS host trust rather than standalone hashes. Public CA observations are unchanged and make no TLS claim.
- All **24 forbidden code identities**, including the actual generated ProviderHealth constructor, equal the preparation. Forbidden-call and audit-refusal arrays are empty. Current/thread profile and guard-code checks, trace restoration and host revalidation through cleanup are true. Startup/runtime/input drift arrays are empty; no cache was created. These describe this setup-failing run, not exercised whole-flow guard coverage.
- No unexpected live threads or remaining child cleanup threads are recorded. Parent records `child_reaped: true`, `child_exit_code: 1`, no interruption and `owned_container_absent: true`.

Saved Docker observations independently establish exact ownership: container `e182740181fb49b1a5e3f85ebfb3772231baeb28f2d5efdf7ed7e6be1511ae15`, name `libration-source-fence-a6668dfd658b47568e91a8a60ca4f3c0`, owner label `a6668dfd658b47568e91a8a60ca4f3c0`, and pinned image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a`. Both pre-use and pre-removal inspections agree, including sole database publication at `127.0.0.1:9878`. Exact-ID removal returned 0; the final exact-name listing returned 0 with empty output. This audit used those saved observations, not a new Docker query.

Child elapsed time is 6.253534208983183 seconds and parent elapsed time is 29.714244041009806 seconds. Early setup failure makes these timings unsuitable as whole-cohort performance evidence. Preserve this failed run and its four output files unchanged. Any corrected fixture, preparation and execution instrument require their own exact review before a new owned run. All first whole28 behavioral qualification and previously disclosed wider F2, human-ordering, restart and Q5 obligations remain open.
