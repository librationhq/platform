# The fifth gate went RED on a Docker teardown race, not on the landing

`land-capture-arch-8.txt`, 538 lines. **`RESULT: RED`. Nothing committed.**

## What passed

`drift` ×5 · `card: intact` · **`canon-pins ✓`** · **`spine-statespec ✓`** — the
sharded oracle, all 116 modules and 2,116 tests — · **`db-apply ✓`**.

## What failed, and it is one cause four times

Four gate-checks, every one inside `db_util.start_db()`:

| check | error |
|---|---|
| `notice-invariants` | `0014_triage_read_paths.sql failed: Error response from daemon: container …` |
| `action-plane-typed` | `0001_tenants_and_rls.sql failed: … relation "schema_migrations" already exists` |
| `policy-floors` | `container start failed: container is marked for removal and cannot be started` |
| `pii-lint` | `container start failed: Conflict. The container name "/spine-intake-test-pg" is already in use` |

**The mechanism, measured.** `packages/spine/tests/db_util.py:24` —
`WORKER = int(os.environ.get("SPINE_TEST_WORKER", "0"))`. None of the four checks in
`run_evals.py` sets it, so **all four share worker 0**, `spine-intake-test-pg`. They
run back to back; `start_db()` does an unconditional `docker rm -f` then `docker run`,
and **Docker's removal is asynchronous** — `rm -f` returns before the container is
gone, so the next `run` meets a name still in use or a container marked for removal.
The third error is the same race one layer down: a half-removed volume left the schema
behind, so the migrations replayed onto a dirty database.

## Why this is not the landing's defect, and not mine to fix here

The race is in `db_util.py`, which this landing does not touch and which has nothing
to do with harness-agnostic resume. Fixing it is a product change needing its own
maker, its own door and its own landing. **Repairing it inside this landing would be
scope creep dressed as diligence** — and it would put an unrelated product edit into a
commit whose whole claim is that it changes records and adds an instrument.

The one thing that is mine: the worker-0 container left running by my own gate. No
other worker's container exists and `spine-the62` is absent, so clearing it is lawful.

**Recorded, not resolved.** If a later run hits it again, it is a real flake worth a
fork to the founder rather than another retry.
