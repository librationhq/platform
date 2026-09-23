# Independent saved attempt-store run01 failure audit

2026-09-19. Reviewer `/root/qualification_store_source_review`. T0/off-cliff
saved-evidence review. I authored none of the implementation, tests or launcher;
I reviewed their sources before this run. Only saved files and standard-library
hash/JSON/text checks were used here. No rerun, target import, SQL, Docker,
provider/network or Git action occurred.

**FAILED during schema application; no child or test execution occurred.** The
parent applied the first 137 of 139 selected SQL inputs successfully. Applying
zero-based index 137, `schema-v3.sql`, exited `psql` with code 3:

> ERROR: number of referencing and referenced columns for foreign key disagree

The final fixture was never applied. `child_spawned` is false; child terminal,
test transcript and child-results files do not exist, matching their null output
hashes. The eight methods were not run. There is no test pass/failure count,
lease observation, blocker schedule, child guard result or actual subject-origin
inventory to infer from this failure. `child_reaped=false` describes no spawned
child, not evidence of a leaked child.

| Evidence | SHA-256 |
| --- | --- |
| Parent results | `c81e63ca81f3e61b1e4f4f96f8a42b0b5396b1c317b83e484125602dbb3bf1bf` |
| Executed runner | `976b4b1645da2ef5fcd6151a3de777eddec58c71caf627df58031c93c1ef0a25` |
| Executed selection | `beeaccfbdaf5ee192975ad490873c68590b14cbce9ad3035165f6d83fff26976` |
| Failed schema-v3 | `234698d9d0f25a33a5296d10198d1c84c02c68017b08d7aea17d768a5a8d5315` |
| Selected test preparation | `207d3bbec1ca73a340bfac941a986e4be851e2c5c456d9faf799f820a2f84830` |

The source accounts for the observed error. `inference_attempt_probe_releases`
declares a three-column foreign key `(tenant_id,attempt_id,probe_nonce)` but omits
the target column list after `REFERENCES inference_attempt_health_admissions`.
That table's primary key has two columns. Its separate intended three-column
UNIQUE constraint does not become the implicit reference target. The source
therefore mismatches the default target arity. This defect escaped the preceding
static reviews; the actual PostgreSQL application falsified their expectation of
a runnable schema. Making the intended target columns explicit is a narrow
source correction, requiring a preserved successor and independent review. This
run does not establish that it is the only remaining execution defect.

The enabled runner changes only the reviewed selector filename/hash. Selection
changes are the enable flag, exact source/readiness reports, the corrected test
review as an additional prerequisite and cleared fulfilled descriptions. No
source, test, clock, guard, budget or SQL order changed at enablement. Independent
rehashing of 381 structured reference occurrences over 198 distinct paths found
no mismatch. The actual `applied_sql` sequence exactly equals the first 137
prepared entries; there are 138 `psql` command records, 137 successful and the
one failed schema application. Thus this was a real attempted application of the
reviewed source, not a drifted or substituted schema.

Cleanup completed according to the saved commands. Container
`fb6420ecb7540d3e706d3b2afb8ad3d99248ed969f0062340de040ac60890149`
retains owner `206d613c1e074456be15969c031aeba7`, the exact cached PostgreSQL 18.6
ARM image, one loopback binding on 9876, 1 GiB/two CPUs/256 PIDs and no host bind
mount. Matching-ID removal with volumes returned zero; the final exact-name
listing is empty. The parent records owned-container absence, no input drift,
no interruption, no cache and 20.150 seconds elapsed. Both cache paths are absent
on read-only inspection. No new Docker probe was used by this audit.

The failed run and all earlier source/review records remain historical evidence.
A corrected schema and rebound instrument must earn a fresh actual result; the
unchanged test assertions must not be weakened to compensate for an application
error. No fictional attempt/health behavioral qualification, production authority,
activation, landing or platform-completion claim follows from run01. This failure
audit is complete; only the separately assigned successor review may continue.
