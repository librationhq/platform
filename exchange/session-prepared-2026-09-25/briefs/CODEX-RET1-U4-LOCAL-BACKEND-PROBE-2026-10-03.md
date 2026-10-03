# RET1/U4: inspect existing local database images

## Assignment and boundary

After the Python source freeze is saved and handed to B/root, F acts as investigator for this bounded dependency check. B/root independently verify its evidence. This is ordinary work under PR298, with the inherited T3/person-privacy and word-loss cliff. It neither accepts F's product source nor authorizes its execution.

Determine whether either already-present image contains the actual PostgreSQL/PLPython/embedded-Python components needed by the selected fixed backend. Metadata alone did not establish this. Preserve absence or incompatibility as facts; do not choose a weaker canonicalizer or interpreter.

## Inputs

The prior complete metadata report is `investigations/CODEX-RET1-U4-EXISTING-BACKEND-INVENTORY-2026-10-03.md`, 9622 bytes, SHA256 2ddd922c3c65f53a441da99bfaf272e3d7bd7f935fb458646c675201d6b87999. Root's successful reads observed exactly these local linux/arm64 images:

- sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a (pgvector/pgvector:pg18)
- sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2 (postgres:18-alpine)

Use these content IDs with `--pull=never`; no tag resolution, download or install. Accepted U4 final-boundary/backend report remains controlling: `investigations/CODEX-OV1B-U4-FINAL-BOUNDARY-AND-BACKEND-2026-10-03.md`, 22340 bytes, SHA256 3c4b09d03b8b2aa599b16e49f63daa8a9d28d251bcda129898415885e94a37fb. Read its backend clauses completely if not retained from earlier reading. Existing metadata does not prove the exact CPython 3.14 backend, library availability or runtime behavior.

## Actual probe

At most one newly created disposable diagnostic container per exact image. Use Docker's local Unix socket, with a distinct task name for each image, `--rm`, `--pull=never`, `--network=none`, `--read-only`, `--log-driver=none`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`, and `--user=65534:65534`. Supply no environment override, host bind mount, volume, port or credential. Override the entrypoint to `/bin/sh`; never run the image's database initialization script or PostgreSQL server. A name collision stops that item; do not adopt or remove an existing container.

Run only bounded public-image component observations: `postgres --version`; `pg_config --version`, `--configure`, `--pkglibdir`, `--sharedir`; `python3 --version` and `python3.14 --version` if present; presence and SHA256 (where a hash utility exists) of the exact returned library directory's `plpython3.so` and exact returned share directory's `extension/plpython3u.control`. If the library exists, an available `ldd` may report its linked system-library names. Treat these outputs as version/presence/linkage metadata, never as a successfully initialized extension or interpreter-import test.

Use fixed shell source with no `eval` or supplied command text, no directory sweep, no environment/configuration inspection and no generic filesystem copying. Paths obtained from pg_config select only the two named component files. A missing command/file is a reported native absence, not permission to install it. Read-only metadata commands do not prove a database works. No subject module, migration, fixture, test, held consumer, SQL, API or provider is run.

The existing engine may need normal sandbox escalation for its local socket. A native permission or missing-file error is preserved and classified accurately. An automatic approval guard refusal stops that exact action: save its verbatim refusal, tell root and do not retry or route around it. No new paid run, real account/person/provider, deployment, sealed edit, product-tree write, Git mutation or database maintenance is authorized.

## Deliverable

Save `investigations/CODEX-RET1-U4-LOCAL-BACKEND-PROBE-2026-10-03.md` under the record. Give the exact image IDs and actual argv, native exit/status and component observations, elapsed time from a clock, whether each disposable probe finished, and any uncertainty. Separate actual PostgreSQL version, PLPython file presence/linkage and embedded-interpreter qualification; none substitutes for the others. State precisely what additional backend construction or qualification is necessary, if any, without doing it.

Raw native errors that expose local account paths remain local until root reviews their disclosure; do not copy arbitrary raw captures into the public-cloud record. The earlier Q41 raw37 refusal remains scoped and unchanged. A narrow report of approved image facts is the deliverable, not an archive of host metadata. Do not rebuild a helper/receipt pipeline for this simple observation. This is one bounded probe, not a second architecture plan or a cost exercise.
