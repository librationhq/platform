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

## 2026-09-28 — PR57 source correction and held qualification profile

The original24438 candidate was independently refused for accepting booleans or
floats in start.supervisor through Python equality. The start event now passes
its own strict identity predicate before matching the strict outer binding.
Prior reports/refusals and the original three toy scenario strings remain.
The following is an additive source proposal/implementation, not a runtime result.
The preceding text's unimplemented-handshake limitation is historical for24438;
this section specifies the new `held` profile. No PhaseB lease is granted here.

`held` starts one fixed child with two inherited pipe ends. Child owns only the
acknowledgement write end and release read end; parent closes those copies and
retains the acknowledgement read end and release write end. Child writes exactly
READY followed by newline, closes its acknowledgement end, then reads at most4
release bytes. Only exactly GO followed by newline exits0; EOF/other bytes exit3.
PID1 receives acknowledgement through EOF within3seconds and checks that the child
has not exited before publishing readiness. This proves acknowledgement and a
live unreleased dependency at the checks, not an observed kernel-blocked state or
an eternal promise the child cannot subsequently fail. Death while awaiting a
release refuses. Child status and terminal ECHILD are still required afterward.

Held events are start, leader, launching_closed, ready, release, zero-or-more
reaped entries including successful leader, empty, complete. Ready cannot precede
closed launching; no missing, duplicate or out-of-phase handshake is accepted.
Held start and outer binding additionally contain a32-lowercase-hex nonce generated
once with secrets.token_hex(16) in a fresh exclusive output directory. It is a
correlation token, not authority or an authenticity proof. Non-held schemas stay
unchanged. The output directory must not preexist; caller/outer owner supplies a
unique attempt and fresh parent per case. No global nonce registry is claimed.

Ready's exact fields are schema(integer1), attempt, nonce, source_sha256, scenario
`held`, phase `child-acknowledged-unreleased`, namespace, supervisor and leader
{pid,start_ticks}, prefix_bytes, prefix_sha256 and prefix_records. Identity and
count/version fields use exact JSON integer types. The prefix is the actual three
fsynced journal records before ready, including its exact byte boundaries. Release
has those exact fields, with phase `release-held-child`, plus ready_sha256 binding
the canonical original ready file. Both files use sorted-key JSON plus one newline;
other bytes, duplicate keys, missing/extra fields, type substitutions and foreign
bindings refuse. A preexisting release refuses; actual release ctime must be newer
than ready publication (coarse/equal clock resolution conservatively refuses).

The ready journal prefix is fsynced before publication. Markers and receipt use a
new same-directory temporary file, file fsync, atomic hard-link publication that
fails if the final name exists, temporary unlink and directory fsync. This does
not replace old evidence. It is the declared filesystem protocol, not a host-loss
or Docker Desktop mount durability guarantee; unsupported link/fsync behavior
fails closed. Owned regular-file device/inode identity is checked with lstat and
O_NOFOLLOW reads. Journal path loss, symlink/replacement and changed final bytes
refuse; no journal is recreated. Marker identities/bytes are rechecked through
release and before receipt. These checks are observations at defined boundaries,
not atomic protection against a malicious concurrent writer after finalization.

Release is allowed15seconds after ready; final reaping has the existing5seconds
from release. Readiness has3seconds. All are monotonic checks between operations;
blocking filesystem/process/Docker calls need an outer bound. Missing release is
a timeout, never implicit GO. Failure of pipe/journal/markers/status cannot produce
a validated normal receipt. Missing original journal path remains refused even
if the open FD or renamed copy survives. Path rename is not a write/fsync fault.

### Exact later held cases, still requiring separate release

Keep the original direct/nested/fast-orphan positive plan. For each of the three
held cases, use the original create template with `--scenario held`, a new name,
attempt and output parent. Never --init (Python must be PID1), --rm, --pid host,
Docker socket, namespace handles, ports/network, privilege, home/credential/source
repo mounts. Before start, retain full ID+Created, image ID and actual security,
private-PID and mount configuration; inspect actual volumes instead of assuming0.
Pin the exact supervisor digest. Start an outer45second wall-clock budget no later
than the start command; each Docker/validation call has its own at-most5second
budget, always bounded by the remaining outer time. Readiness must arrive within
10seconds of start and at the exact fsynced three-record prefix. Slow or ambiguous
operations fail qualification; no retry becomes a hidden continuation.

The outer controller reads canonical ready bytes with no symlink, checks source,
attempt, scenario, namespace, supervisor/leader identities, nonce and prefix against
its original retained start/leader/launch-close records and actual container scope.
`validate_ready(ready, expected_context, expected_leader, prefix)` checks that
predicate. Retain ready and prefix bytes before the injection. Context must be
constructed from those bound observations, never a generic imported success claim.
Then choose exactly one case:

1. Positive: construct release as ready with only phase changed to
   `release-held-child` and added ready_sha256 of the original ready bytes. Publish
   with `publish_once(output/'release.json', marker_bytes(release))`; never replace.
   Retain it, wait/inspect actual exit0/OOM-false, validate original files with the
   actual outer binding, and review successful reap/empty/complete evidence.
2. Supervisor loss: after that same verified ready point, re-inspect live exact
   ID+Created and `docker kill --signal KILL <owned-ID>`. Send no release. Retain
   actual signal/wait/inspect results;137 is expected, never manufactured. Missing
   terminal receipt and/or nonzero outer exit must refuse. Teardown is not success.
3. Journal path loss: at ready, verify original journal inode/prefix; atomically
   rename that owned events.jsonl to an unused preserved-events.jsonl in the same
   output directory. Do not overwrite any prior evidence. Publish the valid release
   exactly as above. The original path must stay absent; source refuses rather than
   recreating or accepting a replacement. Preserve prefix, ready/release, renamed
   final bytes and actual partial/error result. No write/fsync-failure claim follows.

On any outer deadline or uncertain response, stop the qualification claim. Recheck
live exact ID+Created before signalling/removal; only the separately leased owner
may `docker rm -f -v <owned-ID>`. Each cleanup call is bounded5seconds with an
additional at-most15second closure budget; inability to establish closure remains
incomplete and blocks reuse. Record exact-ID/actual-volume absence and every error.
Never treat permission failure as absence or broaden cleanup. A surviving final
receipt, zero validator exit or namespace teardown alone grants no runtime signature.
These commands, controls and timing rules have not been executed by this source unit.

PR57 source follow-up: standalone validate_ready and validate_release also enforce
ready shape/types directly, even when caller context is identically malformed.
Matching caller context remains correlation only, never authentication. This
closes an additional pure-model gap found in intermediate3c87 without rewriting
that commit or its evidence.
