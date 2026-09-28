# Separate proposal: deterministic loss qualification (not implemented)

The PhaseA source has no handshake; do not run a race and claim this proposal ran.
The positive run commands in tools/STRANGER_NAMESPACE.md apply to the frozen
candidate only after explicit PhaseB release. Loss qualification requires a new
small reviewed addition and a separately named lease; no current runtime grant.

Propose one fixed `held-descendant` toy qualification profile. PID1 creates an
owned pipe, starts only the fixed child that blocks on that pipe, records leader
and launching_closed, then durably publishes a ready.json containing attempt,
namespace, supervisor identity, leader identity, journal prefix length/hash and
phase `launches-closed-child-held`. It waits at most30seconds for a matching
release.json (attempt and one nonce established at invocation). Only PID1 writes
the ready marker; an arbitrary preexisting output directory refuses. The child
cannot exit normally before PID1 releases its pipe. A timeout is failure, never
an implicit release. All descendants/paths remain inside the already declared
one-container and owned-output scope. No imported successful receipt, arbitrary
command, synthetic backend or completion override is added.

Outer owner creates the specific container, retains ID/Created/image and checks
private PID/security/mount configuration. Wait for and validate this exact ready
marker against the journal prefix; failure to see it by deadline stops the case.
Use a new container/output for each case, keep the actual Docker command results,
and perform exact-ID identity recheck before any signal or cleanup.

1. Positive held control: publish matching release.json atomically; PID1 releases
   its fixed child, observes the reap and terminal ECHILD, and writes receipt.
   The original container must exit0 without OOM; public validator is consistency
   only and ordinary review still evaluates actual evidence.
2. Supervisor loss: after that same ready phase, `docker kill --signal KILL
   <verified-owned-ID>`. Retain command status, exact-ID final inspection and
   exit137 (or report the actual different result). Missing terminal receipt must
   refuse; container/namespace teardown cannot fill it. No release file is sent.
3. Journal path loss: after ready, atomically rename only owned events.jsonl to
   preserved-events-before-loss.jsonl in the same owned output. Keep those original
   bytes as evidence. Then publish the valid release. The open FD can still accept
   writes to the renamed inode: this deliberately measures loss of the promised
   journal path, not a write(2)/fsync failure. The supervisor must not recreate or
   silently bless it. Final original-path read/validation must fail; no successful
   receipt/qualification. Preserve the renamed final file and partial outputs.

A separate write/fsync-error injection would be another explicitly scoped control;
this path-loss case does not pretend to cover it. The handshake addition needs
pure negative tests for stale/foreign/duplicate/malformed release, premature ready,
readiness not bound to launching closure, missing journal prefix and timeout.
Parent review must verify no release or fault control can produce synthetic success.
No actual container, handshake, loss injection or observation is run in PhaseA.
