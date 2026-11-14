*Saved verbatim from the report of maker 9072 on F-1; nothing below this line is added or removed.*

# Prepared ordinary F1 integration witnesses — no execution

Checker9072 did not make F1 product. This is inert preparation only, with no SAFE, test release, actual DB/resource-absence or runtime claim. No test/build/import/app/Docker process, fetch, commit or clone source edit was performed. `BASIS.json`, `RESOLUTION.json` and the whole current-main checker9071 applicability/ba43394 continuation were read. All writes are confined to this integration evidence folder. One readback used `git write-tree`, which returned the already-existing staged tree below; no ref/index/worktree mutation or new source was made. The driver itself uses read-only `ls-tree`/index comparison rather than that operation.

Bound source: owned `platform-f-9000-integration`, HEAD `c5009668e5e020c4ad46a05f27c3b8a60f947fb6`, MERGE_HEAD `ba43394a4a63f9331cbb3c36ef23b7b0de0ace7b`, branch `codex/f-9000-deflection-capability`, staged tree `91e14ab02b09bd7d8c2629937515f9d633219981`. Root's resolution records all16 prior non-map pins unchanged,21 incoming main delta paths exact and generated map hash `14f775668c2a53c1ea9d5365d830fe5d2ec25c26b1e9872cc303c4870efd223d`. This preparation adds complete semantic-index and tracked-live-byte bindings: `index-stage.z` and `tracked.sha256` cover2203 regular files (2193 mode100644,10 mode100755). No tracked symlink/gitlink or untracked nonignored file was observed. Prior F1 evidence retains its original applicability limits; the historical race REDs are not regraded.

`run-witness.py` is a one-leg-per-invocation orchestrator using the established owned runner pattern: explicit external release, full source/resource/gate preflight, one ordinary unittest process, raw output and terminal metadata, exact cleanup, post-source checks. It changes no unittest/product import, assertion, selector or internal bound, and has no monkeypatch/instrumentation entrypoint. It has not been executed or imported; syntax/runtime viability is unverified. Root should review it before any release.

The complete selectors, each once per interpreter, are:

1. `packages.spine.tests.test_journey_3_failure_stale_approvals` (`j3`).
2. `packages.spine.tests.test_journey_4_failure_interrupted_sessions` (`j4`).
3. `packages.spine.tests.test_archmap` (`archmap`, pure/non-DB).

Use Python3.12, then3.14, serially; require complete cleanup before reusing any allocated worker or starting another leg. The runner does not fail-fast or select private methods. Its actual test argv is exactly `<pinned-python> -B -m unittest -v <complete-module>`. `test_archmap` retains its own subprocess/audit probes and all default assertions. No full unchanged F1 suite or web build is added here.

Provisional allocation: Python312 worker9073, container `spine-intake-test-pg-9073`, port14574; Python314 worker9074, container `spine-intake-test-pg-9074`, port14575. These derive from db_util's unchanged5501+worker rule. Root must verify exclusive resource absence at release; this preparation did not inspect Docker, ports or worker processes. The driver refuses any existing exact-name container/occupied port before a DB leg. It checks the cached PG18 image ID from the owned9005 runner, Python binary pins, and the locally read Docker/OpenSSL binary pins. It pulls/installs nothing. A fresh shared `GATE-ACTIVE` check occurs immediately before every actual test process launch, after preflight; any marker refuses regardless of age. A later marker does not silently kill an already admitted leg; root owns interruption decisions.

Before each invocation root must author a fresh release JSON outside the clone, with the exact fields below. Preparing a release template does not authorize execution; no RELEASED file is created by this work.

```json
{
  "state": "RELEASED",
  "staged_tree": "91e14ab02b09bd7d8c2629937515f9d633219981",
  "version": "312",
  "leg": "j3",
  "worker": 9073,
  "port": 14574
}
```

After root's actual release, invoke the script with the corresponding version/leg/release path. For example, the inert invocation shape is `envs/python312/bin/python -B units/9000/integration-main-ba43394/run-witness.py 312 j3 --release <root-authored-release.json>`. Each leg gets an exclusive `run-<version>-<leg>/` evidence directory and refuses overwrite. `SERIAL-RUN-LOCK` protects this runner's invocations only; it does not replace root's shared resource admission.

The runner checks full tracked live bytes and executable modes against the frozen manifests, stage0 entries against the exact staged Git tree, HEAD/MERGE_HEAD/branch, absent object alternates and absent untracked source, both pre/post. Ignored Python bytecode and existing web dependencies/build outputs are not promoted into source identity; untracked executable source outside those dependency/output directories refuses. Tests are launched with a sanitized environment containing only HOME/PATH/LANG/DOCKER_HOST/allocated SPINE_TEST_WORKER. No key/provider/production configuration is inherited. J4's own production worker child still receives exactly the environment authored by the unchanged test.

Evidence includes actual wrapper/test PID, start/argv, interpreter path/hash/version, module raw log/SHA and exit, semantic source checks, actual observed descendant PID/parent/group/start/argv rows, and exact observed container ID. Parent exit0 plus the bound J4 source makes its own worker-exit0, verifier-exit0/GREEN and same-worker reconnect assertions reviewable. **Successful J4 child stdout lives in an anonymous TemporaryFile and is not retained by main's test.** Ephemeral child PIDs/exit status may not be externally observable; the runner labels them unknown and does not invent captures. OS process observations are evidence only for children actually sampled under its known parent; they are not a complete subprocess census.

J4 restarts only its assigned container. Its default bounds and assertions remain: two pre-restart beat marks, reportA anchored export, successful own-container restart, admitted reportB, later health/anchoredB with the same worker alive, worker SIGTERM exit0/reconnect log, then standalone verifier exit0/GREEN with CA/head and both intake events. It still does not prove a model, real API process, half-open socket recovery, database-down boot, later sustained beats or the exact reportB admission race. Temporary TSA/proof objects remain owned by test cleanups. `db_util.stop_db` and atexit removal remain unchanged; no cleanup shim runs inside the product/test process.

On normal terminal completion the driver reaps its parent, requires observed descendant absence, then verifies final own-container/port absence. If the fixture leaves a container, cleanup may remove only its exact newly observed ID with matching image/name/port/creation window; otherwise it refuses cleanup. It does not remove by a broad name/worker search. After an interrupt, the exact new process group receives SIGINT, then bounded TERM/KILL escalation only as needed, with parent wait/reap. Every interruption remains INCOMPLETE and leaves the serial lock even if observed cleanup succeeds. Any exception/unresolved descendant/container identity leaves evidence and lock; root must resolve the recorded owned identities and final absence before authorizing reuse. Unobserved orphan ownership after an interruption cannot be inferred from a clean parent exit.

No source or runtime SAFE is supplied by this preparation. Next action: root reviews source/pins/driver and the resource/gate state, then separately releases at most one leg. Actual results belong in the fresh run directory, preserving failure/interrupt records rather than replacing them. Ordinary final integration checker and exact-head gate/CI/landing remain owed. Required report disclosure scanning remains root's integration step; this checker launched no external scanner under this no-execution assignment.
