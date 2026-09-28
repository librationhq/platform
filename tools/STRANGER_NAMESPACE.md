# Bounded namespace qualification candidate

PR55 Phase A is source and pure models only. This is not an available Stage2
backend. Production Stage2 remains unsupported; no ceremony integration occurs.
The stdlib tool accepts only three fixed toy scenarios, not an arbitrary command.
Its actual path requires Linux PID1, the Docker marker and a proc PID namespace.
The marker is a preflight hint, not authentication or a security boundary. The
outer owner must independently inspect a dedicated container with private PID
mode, no privileged flag, namespace handles, injected execs or host PID sharing.
Never invoke the supervisor as host init. No Docker API is used by this tool.

The supervisor records its namespace and PID/start ticks before launch, records
the direct child, closes further launches, then uses waitid(WNOWAIT) to retain a
terminated child's /proc identity before waitpid reaps it. Adopted descendants
remain inside the namespace across setsid and parent exit. Normal completion
requires a successful leader, successful reaped children, and terminal ECHILD
with launching closed. A five-second deadline refuses instead of hanging.
Failure exits PID1; namespace teardown is containment, never success. No PID
number alone is used to kill or clean anything. This is not a full fork history.

The fixed profiles are `direct`, `nested` (setsid plus double fork), and
`fast-orphan` (leader exits before a short-lived adopted descendant). All use
stdlib and finite subsecond sleeps. Descendants that finish too quickly need not
appear in a historical fork census; observed/reaped identities are recorded.
Known limits include malicious privileged escape, external namespace attachment,
host/daemon loss and daemon-created sibling resources. This qualifies no database
resource observer and gives no Docker socket to a child.

## Public validation boundary

`validate-records` reads `events.jsonl`, `receipt.json` and an outer binding.
It refuses unknown/extra/duplicate fields, missing/reordered lifecycle events,
foreign identities, unsuccessful child or container exits, OOM, incomplete
terminal records, stale leader identity, changed source, hash/length/count drift,
and truncated JSON. The outer binding names attempt, scenario, source SHA256,
namespace, supervisor `{pid,start_ticks}`, container ID, Created, image ID,
container state `exited`, exit code0 and `oom_killed:false`. The CLI additionally
requires its own source digest. Outer values must be retained from actual owned
container inspection, not copied from an untrusted attempt summary. Namespace
and PID1 identity originate in the bound start event; they are not independently
observed from macOS's process table. The outer private-PID-mode inspection is
therefore essential and distinct.

A zero validator exit means only `bounded_record_consistent:true`;
`runtime_qualified:false` and `ceremony_complete:false` remain explicit. A
fabricated, fully consistent model can pass structural validation: neither a
hash nor an imported binding authenticates execution. Separate ordinary/bypass
review of original runtime/outer identity evidence is required for qualification.
No CLI flag or receipt promotes synthetic data to measured success. Supervisor
exit0 is only its bounded toy-run result; loss of its final receipt, nonzero outer
exit, timeout, failed journal or incomplete external closure forbids qualification.

## Phase B: gated plan, not execution authority

A parent must first explicitly release the prior runtime reservation and grant a
unique runner/output lease. Elapsed time does not release it. Read-only pin the
already-local `python:3.12-slim` full image ID and RepoDigests, OS and architecture;
missing image refuses, never pulls. Preserve exact tool digest and source commit.
No build/install/credential/home/source-repository mounts are needed. For each
case use a new owned name and new external output parent, never `--rm`, so final
state and identity survive inspection. Mount only the exact supervisor file
read-only and that case's output parent read-write. The supervisor creates its
new `run` child directory. Before any create, the read-only pin command is:

```
docker image inspect python:3.12-slim --format '{{.Id}} {{json .RepoDigests}} {{.Os}} {{.Architecture}}'
```

A nonzero result stops; no pull. Example argument template after lease substitution:

```
docker create --name <leased-unique-name> --network none --cap-drop ALL \
  --security-opt no-new-privileges --pids-limit 32 --memory 128m --cpus 1 \
  --read-only --tmpfs /tmp:rw,noexec,nosuid,size=16m \
  --mount type=bind,src=<exact-tool>,dst=/supervisor.py,readonly \
  --mount type=bind,src=<new-case-output-parent>,dst=/evidence \
  --entrypoint python3 <immutable-local-image-id> -I /supervisor.py supervise \
  --attempt <unique-attempt> --scenario <direct|nested|fast-orphan> \
  --output /evidence/run
docker inspect <returned-container-id>
docker start <returned-container-id>
docker wait <returned-container-id>
docker logs <returned-container-id>
docker inspect <returned-container-id>
python3 <exact-tool> validate-records --output <case-output-parent>/run \
  --binding <outer-observation-binding.json>
```

No socket, ports, DB, host PID, privilege, network, settings, provider or private
keys. Pre-start inspect must bind returned full ID, Created, image and mount /
namespace / security configuration; refuse unexpected identity or configuration.
The inspected private PID mode and declared source are prerequisites not checked
by the purely structural validator. Record any actual volume IDs and inspect
them after removal; do not assume the base image creates none. Never remove a
pre-existing or unowned resource. After live ID+Created recheck, outer owner alone
may remove the exact owned ID with `docker rm -f -v <id>`, retaining return status
and positive exact-ID/actual-volume absence. No generic cleanup is implemented.

Qualification controls: direct child; nested sessions; fast parent/adopted child;
leader exits while descendant remains; successful descendant exit followed by
ECHILD. Compare lifecycle ordering, direct leader identity/status and terminal
receipt. Separately interrupt the owned supervisor before completion and disrupt
its owned journal output: missing/failed records must refuse even after teardown.
A deterministic loss injection must be reviewed before execution; do not infer
that racing a subsecond sleep hit the intended phase. Retain the exact injection
point and observer status. Reject a stale outer identity without manufacturing
host-wide PID churn. Rehashed record corruption is supplementary pure evidence,
not a real loss injection. If precise loss control needs a bounded supervisor
handshake, propose that small addition before Phase B rather than hiding a
production synthetic-success flag. No ordinary positive here grants a full
backend, resource-continuity guarantee, M5 completion or real-use permission.
