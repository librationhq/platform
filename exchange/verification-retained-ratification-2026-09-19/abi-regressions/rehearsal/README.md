# Two finite ABI rehearsals — execution disabled

T0/off-cliff instrument preparation. No target import, SQL, test, database,
Docker or service execution was performed. The exact independently reviewed
`../PREPARATION-v2.json` and its subjects/tests/fixtures are unchanged.

| Entry point | Whole modules / empty initializers | Methods | SQL inputs | Loopback port | Fresh output |
| --- | --- | --- | --- | --- | --- |
| `pipeline/run_db.py` | 15 / 3 | 7 | 133 | 9862 | `pipeline/run01/` |
| `tail/run_db.py` | 62 / 11 | 5 | 133 | 9863 | `tail/run01/` |

Each entry point fixes its own suite, paths, selection digest and shared
`common.py` digest. It retains its actual `__file__` while compiling the common
source under that source's actual filename. Both wrapper and common source are
bound before execution, admitted to the import-origin instrument and included
in observed-file and final input-drift records. No argument or ambient
environment chooses a different suite. Each invocation owns a separate fresh
container and preserves its distinct ordinary-role fixture password.

The common code adapts accepted F-010 `rehearsal/run_db-v3.py`. It still selects
the unchanged original `driver-rehearsal/run_db.py` parent function by full-file
and whole-line span hashes (lines 204–370). The cached-image, explicit local
Docker endpoint, unique owner label, loopback mapping, clean stdin child,
150-second child/360-second parent deadline, interruption, process reaping,
owner-checked removal and preserved-result machinery are unchanged. A live
port collision fails Docker's atomic bind; no existing container is removed.
The limited saved-instrument search under F-010 and integrated-worker found no
existing port selection for 9862/9863. This is not a claim that the live ports
have been probed or reserved.

`adaptation.patch` records the complete common-code difference from F-010 v3.
Bindings now materialize exactly one of the reviewed 15/62-module subsets and
the identical first 132 SQL inputs plus that suite's unchanged fixture. The
shared source binds the base preparation, current preparation and explicit
inventory; it does not import historical test modules. `configure` retains
the original exact ordinary/admin credentials and keyword interface. Method
discovery must equal all seven or five identities, with no skips, expected
failures or unexpected successes accepted.

The qualified HTTP-v5 helper and runtime-v2 manifest are reused unchanged,
including their actual passing prerequisite and independent outcome audit.
No HTTP library is imported merely to satisfy an inventory. Both selected
closures genuinely use the real parser and must load its qualified
Pydantic-core image. Actual native images, host identity, module origins,
public default CA file and directory identity are observed before/after; no
HTTP, TLS, provider or system shared-cache signature qualification is claimed.

The child retains the Python audit refusal of IP sockets, binding, DNS and
process creation. Only local Unix stream socketpair construction is admitted;
native libpq uses the exact owned fictional database DSNs. This audit does
not mediate native libpq syscalls or constitute a general sandbox.

Call-only tracing refuses seven exact ordinary function identities for the
pipeline suite and 29 for the tail, listed in each selection and fixed in the
common code. It allows actual recording, persistence helpers and lease work;
the tail also allows actual deterministic routing/assessment/draft and narrow
sealed-strand recovery. Full pipeline orchestration, provider construction or
transport, worker heartbeat/main, sending, folding and checkpointing remain
outside these runs. The guard is checked through thread/test cleanup and does
not replace product functions or the tests' existing connection observers and
profiles. Reviewed module initialization occurs before those function code
identities exist; loading a whole module does not grant all its entry points.

Both selections are deliberately disabled and bind only the accepted source
review. An independent instrument review and root-reviewed narrow enabling
successor are required before either entry point may run. No review hash has
been invented. Later execution must externally supply the exact chosen
wrapper SHA and qualified preflight parent SHA. All output directories are
absent at preparation. `STATIC-VALIDATION.json` records source parsing, direct
binding checks, real initializer counts, exact method inventories and finite
repository import-symbol checks; it is not runtime evidence.

These runs would preserve older ownership/fault/concurrency assertions across
F-010's return and provenance interfaces. They do not replace F-010's fourteen
actual behavior tests, LivingLoop's eighteen methods, canonical public-walk
migration work, human authority, model quality, CMMS, deployment or platform
acceptance. The tail's completion marker remains an explicitly structural
fixture, not proof of a complete model pass.
