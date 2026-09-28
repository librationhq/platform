# PR57 future qualification plan — NOT EXECUTED; no lease

The following exact tracked text is copied from the frozen source documentation. It is a plan only. Read the complete tools/STRANGER_NAMESPACE.md for prior3 profiles and original create/inspect template. Frozen supervisor sourceSHA256 8f7bc96c1b092dfa7abba6b09f779de3c2ed9fc948b20e4917d2418c4aee3a88 must be used; finalcommit 452bc9c79443b44a71e70373ec014683884e6b08. A changed source invalidates this plan's binding until reviewed. Source acceptance and a closed parent reservation do not grant runtime permission.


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
