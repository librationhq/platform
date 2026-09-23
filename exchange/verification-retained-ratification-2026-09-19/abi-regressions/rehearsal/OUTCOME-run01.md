# Independent ABI outcome audit — 2026-09-19

T0/off-cliff saved-evidence review by runtime_preflight_review. I authored none
of these ABI subjects, successor tests, fixtures, shared instrument or wrappers.
I reused the separately authored source/readiness reviews and inspected the
actual records; I did not rerun, import targets, invoke SQL/Docker or alter any
executed input. The separate identity-seam candidate I authored is not selected
by either run.

**Both finite runs passed: seven pipeline methods and five tail methods, with
zero failures, errors, skips, expected failures or unexpected successes.** The
test logs and child identities agree with each exact selection. Pipeline tests
took 1.414 seconds; tail tests took 0.947 seconds. Both child terminals are empty.
This supports these twelve regressions against the selected F-010 interfaces;
it is not a full-pipeline, heartbeat, provider or platform verdict.

| Saved artifact | SHA-256 |
| --- | --- |
| Pipeline `run_db-v2.py` | `e57b01ab9d33de1b7b593a0746e06dfbb4e1bd01d37a9de545e8be73008fd8d3` |
| Pipeline `SELECTION-v2.json` | `8602f632564a42b9efbc5c7d504ecef7dace318c508d897386c77ca6f14c2d42` |
| Pipeline `run01/parent-results.json` | `026e6b1e3cfe119131e810e8cb838e2df4263df097f8737abd6574dd3f0f8d98` |
| Pipeline `run01/child-results.json` | `baece9a8281754e6b767f4966e1ddedfa065dc400730d3f075a248352cb7375f` |
| Pipeline `run01/tests.txt` | `049f9eb733ab399ad5d11d65d6f2188236272b9e7a103acfaa694068b15e658c` |
| Tail `run_db-v2.py` | `f7552582744d34339f449a0b2ef90ebd31406778cfa77d28fc296f732e745910` |
| Tail `SELECTION-v2.json` | `8109f5ef5b5a705d4ecc89c7f36f2705080db75e6003508923d44115a4637675` |
| Tail `run01/parent-results.json` | `758269ca4c3ba08e962198ffcd94d15cf2bd2042fe944fb3c264793ba7577563` |
| Tail `run01/child-results.json` | `c1cf141538b4be1da82b4d22de998651aa0b9e90ba2056881f04bac79eecca60` |
| Tail `run01/tests.txt` | `7a04a71bfa384d005517acd5ddbfd8308baaa7d05e5f192cdacbf475810d9f82` |

Each parent's output hashes match its saved files. Both wrappers retain shared
instrument `a25d4c54e421db1f803d654b815c577dcc737b9528cad28f68dfea7c1b069aa5`.
The enabling patches change only descriptions and selection bindings; the two
actual source/instrument review references rehash correctly. The enabled
selections retain a stale `unmet_prerequisites` sentence from preparation. That
descriptive metadata is inconsistent with their true enabled state and bound
reviews; it is not missing review evidence. The executed files remain intact.

The pipeline pass preserves start CAS and terminal/landing atomicity; actual
step recording returns the persisted run ID and actor-linked staging record;
all four deferred fault legs require exact PZ101–PZ104 rather than prerequisite
PZ100, verify complete rollback and then retry successfully. Source-entry tests
require actual `pg_blocking_pids` evidence and `enter_case_source_write` as the
waiting query before mutation. Callback/checkout/legacy-lease invariants and
type-only best-effort failure handling also pass.

The tail pass records U2 through an ordinary owned source connection and binds
successful routing to that returned ID. It preserves populated and zero-member
assessment behavior, routing exception, both late SQL/COMMIT rollback legs and
recovery limited to advancing to triaged. The concurrency method observes the
first tail blocked at the deliberately locked notice relation, the second at
source admission behind the first, no externally visible partial advance, and
the second caller's exact CAS refusal after release. The completion marker and
remaining claims are still structural fixtures, not a genuine complete model
pass. The logs record passing assertions, not separately serialized backend
IDs or every caught SQL exception; the above scope follows the bound test
bodies and their successful execution.

Both suites assert `spine_app` with no superuser/BYPASSRLS and use real typed
owners. Test connection observers delegate to real psycopg; they do not replace
subject functions or return fake SQL results. The child records all 7 pipeline
and 29 tail forbidden function identities, zero forbidden calls/audit refusals,
intact guards through cleanup, restored profiles and no surviving test threads.

I independently rehashed all 162/209 selection reference occurrences and all
360/410 observed runtime files, respectively, with no discrepancy. The actual
15/62 selected module origins match the bound sources among 397/447 total
observed origins. Each run applied exactly its ordered 133 SQL inputs; all 133
`psql -X ... ON_ERROR_STOP=1` command records exit zero. Each native inventory
retains its fourteen initial images and adds only the qualified Pydantic core
image; all fifteen file hashes match. Host identity, the two explicitly trusted
system dyld names and public CA observations remain stable. There is no input,
runtime or startup-module drift, cache creation, or recorded interruption.

Both child processes exited zero and were reaped. Pipeline parent/child times
are 21.413/2.528 seconds; tail times are 21.113/2.186 seconds, within the stated
360/150-second bounds. Two saved inspections per run agree on the exact owned
container, owner label, cached ARM image, loopback-only port 9862/9863 and
1 GiB / 2 CPU / 256 PID limits. The exact IDs
`2ff48661b9f799f3a6c3c589f03d6a3c80fa3208e10449b22cbe322b4a345a10`
and `214f30fd37df496bc902c034f9d7a2e5ee8861d89c517a323afed9660f688122`
were removed with successful owned `rm -f -v`, followed by empty exact-name
absence checks. Startup `pg_isready` no-response attempts preceded success;
they are not failed test/SQL commands. Interruption evidence ends at the
recorded finalization signal cutoff, after child reaping and cleanup.

Native libpq remains outside Python's socket audit, and macOS shared-cache
images remain host-trusted rather than standalone-file-hashed. These results
do not qualify full orchestration, folded proof, sending, provider behavior,
HTTP authority, LivingLoop, CMMS, deployment, current-pass authenticity or
full-platform acceptance. No additional runtime run is needed to support this
bounded audit.
