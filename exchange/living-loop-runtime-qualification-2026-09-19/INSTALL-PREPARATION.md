# Offline HTTP dependency installation — proposed only

2026-09-19. `/root/runtime_preflight_review`; T0/off-cliff preparation for a
fresh prospective T2 runtime. No installation, target import, network, database,
API, provider or prior-environment mutation occurred. Root owns actual commands
after independent plan review.

`INSTALL-PLAN.json` binds all sixteen staged wheels, their actual archive
metadata, the existing Python 3.12.14 ARM64 executable, and the new scratch
`/private/tmp/libration-living-loop-runtime-a616srbn`. The proposed `venv` path
does not yet exist. This reuses the seven qualified pipeline wheel bytes and
adds the nine pure-Python distributions identified by the independent runtime
investigation. FastAPI 0.141.1 and HTTPX 0.28.1 retain their selected versions;
no application dependency declaration changes.

Stdlib-only static inspection independently rehashed all staged archives and
checked all 529 archive files: 513 SHA256/size RECORD entries agree and the
sixteen RECORD files are the only unhashed members. There are no duplicate or
overlapping installed archive paths, traversals, symlinks, special files,
startup hooks, bytecode or archive script payloads. The thirteen native members
are the existing driver/Pydantic selection; all nine additions are pure Python.
All 23 active dependency edges and sixteen Python constraints admit the
measured Python 3.12.14/macOS ARM64 selection. Full exact Requires-Dist text,
active edge checks and inactive-marker accounting remain in the plan.

FastAPI, HTTPX and IDNA declare CLI entry points; AnyIO declares its pytest
plugin; annotated-doc's entry-point sections are empty. Installer-generated
wrappers are inert artifacts here. No CLI, pytest/plugin loader or additional
extra is invoked. Hash consistency does not independently authenticate a
package publisher or establish absence of malicious behavior.

The plan supplies sequential argv lists for a **new** isolated venv and an
offline install using `--no-index --no-deps --require-hashes
--only-binary=:all: --no-compile`, with exact local requirements. The environment
is an explicit small whitelist, with `PIP_CONFIG_FILE=/dev/null`, no inherited
proxy/index/credential settings, and scratch-local temporary storage. The
standard interpreter's bundled pip wheel is separately bound as bootstrap
tooling, not a seventeenth target distribution. No pip upgrade/download or
system-site-packages reuse is proposed. Both commands have finite deadlines;
root must retain exits/output and reap failures. Rehash inputs and require the
new venv still absent immediately before creating it.

Installation is not preflight qualification. The next instrument must verify
installed bytes, retain the source-only import gate/Pydantic plugin refusal,
and use actual FastAPI/Pydantic/TestClient JSON, sync/async handlers,
headers/cookies and lifespan. The documented HTTPX fallback produces a visible
Starlette UserWarning; capture and assert it rather than hiding it. Portal and
worker-thread shutdown, no DNS/outbound/process activity, and actual packaged
and resolved external OpenSSL images need observed checks. The plan binds the
known stdlib/OpenSSL candidates but does not call them an exhaustive loaded set.
Repository/API imports and LivingLoop execution remain later reviewed steps.
