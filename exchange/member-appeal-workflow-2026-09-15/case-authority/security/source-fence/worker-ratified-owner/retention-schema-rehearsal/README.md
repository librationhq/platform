# Finite retention-schema rehearsal launcher

2026-09-19. Root-authored T0/off-cliff local qualification instrument for a
prospective T2 schema. No execution has occurred. Independent test-source and
launcher-readiness review precede the run.

`SELECTION.json` binds the frozen six-method preparation, four actual source
modules plus its test alias, and 134 ordered SQL inputs. It uses the already
qualified psycopg-only runtime from `local-spine-runtime-qualification-2026-09-19`;
the Pydantic pipeline runtime is not selected. No product function is extracted.
Only the exact existing parent and child lifecycle bodies are reused from
`source-fence/driver-rehearsal/run_db.py`, with their line spans and byte hashes.
The subject loader, snapshot helper and lifecycle-node selector retain their
reviewed predecessor bytes. The new bindings validate this suite's metadata,
ordered prefix, schema, fixture, modules, methods and runtime.

The lifecycle owns one uniquely named and labelled local cached ARM PostgreSQL
container, no pull or host mount, bound only to `127.0.0.1:9850`, with the existing
1 GiB, two CPU and 256 PID limits. Atomic container port binding establishes
availability. The parent bounds main work at 360 seconds and the child at 150;
each ordinary subprocess is bounded at 30 seconds or less. Cleanup commands
each have their own 20-second ceiling; child termination/reaping stays bounded.
Exact identity, label and image checks precede removal and absence recording.

Run outputs go exclusively into a new `run01/` directory. The source/read gate,
isolated interpreter flags, binary-driver assertion, module/native inventories,
cache absence and before/after input hashes remain. The Python audit hook is not
a native-network sandbox. Fixture database roles and passwords are fictional.

Unlike earlier silent suites, `child-terminal.txt` is expected to contain
`RETENTION_OBSERVATION` JSON lines recording actual locks and final schedules.
The unchanged parent hashes and preserves that file; it does not require it to
be empty. Ordinary failure traces and all failed attempts must remain intact.

No worker, ratifier, fold, provider, recovery discharge, purge, historical
coverage qualification, production grant, activation or landing is claimed by
this scope. A pass establishes only the selected schema assertions.
