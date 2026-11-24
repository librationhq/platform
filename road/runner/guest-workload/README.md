# Offline ARM64 workload entry

Install `supervisor.py`, `archive_input.py`, `workload.py`, and the corresponding approved `road/runner/job_input.py`, `road/scan.py`, `road/tier.py`, and `road/path_map.toml` under `/opt/libration` with their repository layout. Keep the files and their parents root-owned without group or other write access. The prepared Linux ARM64 guest runs one command as root after the private engine is ready and its inventory verified by the image builder.

```sh
/usr/local/bin/python3.14 -I /opt/libration/road/runner/guest-workload/supervisor.py run
```

Make boot wait for the one job entry, then power the guest down cleanly on either command outcome. An exit of 70 means infrastructure failed and leaves no valid receipt. A successful guest supervisor command writes an outer receipt for either a red or green test result. The VM launcher's timeout remains the outer deadline. Mount the guest root on `/dev/vda`. Provision `/dev/vda`, `/dev/vdb`, and `/dev/vdc` as root-owned with mode `0600`. The input attachment is read-only and the result attachment starts zeroed with exactly 8 MiB. Expose only loopback. Do not assign a virtual NIC, directory share, or host engine to this guest.

## Prepared image and daemon

Create a dedicated unprivileged account with UID and GID 1000 inside the guest image. Use an isolated Docker Engine 29.5 or newer running rootless with cgroup v2 and systemd delegation for this account. Its data root is `/var/lib/libration-job/docker`, home is `/var/lib/libration-job`, and socket is `/run/user/1000/docker.sock`. Create a root-owned empty Docker client configuration directory `/etc/libration/docker-client`, readable by the job UID. The daemon starts fresh with no containers. Seed the two approved ARM64 images from immutable build inputs before starting the supervisor. Keep `/srv/libration-workload` root-owned and mode `0755`, and leave `work` absent. The guest supervisor owns the root-only verified source backing under `/run`. Each disposable VM gets one mutable working copy. CLI requests to the daemon run as UID/GID 1000.

Write a root-owned `/etc/libration/workload.json` with these exact string keys. The two image fields contain local image IDs in `sha256:<64 lowercase hex digits>` form. The three file fields contain lowercase SHA-256 digests for the exact candidate dependency recipes the baked image supports.

| Key | Pinned content |
| --- | --- |
| `workload_image` | Linux ARM64 workload image ID |
| `database_image` | Linux ARM64 PostgreSQL image ID loaded under `pgvector/pgvector:pg18` |
| `requirements_sha256` | `road/requirements.txt` |
| `package_sha256` | `web/package.json` |
| `package_lock_sha256` | `web/package-lock.json` |

The workload image contains the same approved `workload.py` at its installed path, CPython 3.14 at `/usr/local/bin/python3.14` with the hash-locked dependencies installed, Node 26 and npm/npx on `/usr/local/bin:/usr/bin:/bin`, Git, Docker CLI, OpenSSL, Perl `shasum`, and the ordinary test utilities. The native ARM64 output of offline `npm ci` for the approved manifest and lock lives at `/opt/libration/node_modules`. The workload links that immutable dependency tree into the mutable checkout and does no package installation during the run. Bake a mount target for the Unix socket at `/var/run/docker.sock` (or `/run/docker.sock` when `/var/run` is a symlink). No image is pulled at runtime. Dependency lock changes and database reference changes require refreshed, approved asset evidence.

The container's UID 0 maps to guest UID 1000 under the rootless daemon. The container has dropped capabilities, no privilege escalation, a read-only image filesystem, writable `/tmp`, and the writable guest-only checkout. The only daemon socket mounted is the job's own. The workload uses the guest's host network namespace to reach database loopback publications. Verify actual rootless host-network reachability and cgroup limits on the first isolated ARM64 boot. The VM configuration supplies two CPUs and 4 GiB as the current outer bounds.

## Checkout, phases, and receipt

The supervisor takes the exact `/dev/vdb` USTAR format described in the adjacent `job-input.md`. It verifies canonical headers, pathname and inventory rules, modes, resource bounds and end padding before launching any candidate code. It reconstructs only the projected Git index from the verified file bytes. There is no original history or remote. The archive's SHA is carried into the root-issued result as the original checked-out revision.

The suite runs `python3 road/suite.py run --tree . --job K/8 --workers 2`, with its normal unfiltered unittest and module output. A fixed run first invokes `python3 road/suite.py fixed --tree .` and, if successful, independently runs `npx vitest run` from `web` with npm offline. This is the same phase order as the protected hosted workflow. The preloaded database tag takes the place of the hosted download. The supervisor waits for actual processes. Only an ordinary exit 0 or 1 with nonempty output produces phase evidence. An engine or dependency error, signal termination, timeout, or output that exceeds the buffer cannot become an ordinary pass.

The outer #881 envelope is unchanged. Its payload starts with `LIBRATION-WORKLOAD-1\n`, the 40-byte lowercase checkout SHA, and `\n`. Each following frame has a one-byte phase code, one-byte outcome, big-endian unsigned 32-bit payload length, and that many opaque log bytes. The guest root constructs all frame headers. Outcomes `0` and `1` indicate a normal pass or fail. Outcome `2` is a skipped Vitest leg with zero bytes, exactly when the preceding oracle failed. A suite payload contains one suite frame. A fixed payload contains oracle and Vitest frames in order.

| Code | Hosted step |
| --- | --- |
| `1` | `One job of the suite` |
| `2` | `The oracle's rows that need a database, once` |
| `3` | `The console's witnesses` |

Require exact frame lengths and SHA agreement when reading the artifact. Treat every log byte as data and escape it before sending it through GitHub output. The enclosing `candidate.log` is now a framed binary payload. GitHub comparison needs a protected consumer that emits the approved checkout and phase observations before #880 evaluates them.

## Fixture verification

Run on the Mac with the pinned Python environment and native `web/node_modules` already installed. Set `LIBRATION_TEST_NODE_MODULES` when the packages live in a different task checkout. The fixture uses the real job-input packer, prepares a Git index, runs a real two-worker fictional shard using `road/suite.py`, runs the fixed driver with a fictional oracle and a real Vitest case, and checks signal handling and receipt bytes. The fixtures do not invoke Docker or boot an image. Actual deployment evidence must still cover rootless socket identity, guest-only permissions, loopback for both database workers and the fixed job, native image and dependency identities, and clean poweroff and cancellation behavior.

```sh
python3.14 road/runner/guest-workload/test_workload.py -v
```
