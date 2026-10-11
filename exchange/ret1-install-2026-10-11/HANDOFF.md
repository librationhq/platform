# RET-1 installation, host-transport qualification, round 1 — handoff

Maker 4934. Clock (UTC, from `date -u`): started 05:04:09Z, last run ended 05:08:22Z, 2026-10-11. Branch `claude/ret1-install-4934` off main `a2eed0dfb`, local only (no push, no fetch). This is an `exchange/`-only unit on fictional data only. No ledger row moves, nothing is written under `db/` or `packages/`, and no vault, provider, account, deployment or paid act is involved. No door has judged anything here. **C** = `/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923` (read-only), **P** = C:`exchange/session-prepared-2026-09-25`. A digest below is the first 16 hex characters of `shasum -a 256`.

## 1. What and why

The accepted R3 owned backend creates its network with `--internal` and asks Docker to publish `127.0.0.1:<port>:5432`. Readiness and all 128 baselines run through `docker exec`, so nothing in R3 tests the host path until the Python preinstall tries to connect, roughly seven minutes in (P/investigations/CODEX-RET1-HOST-TRANSPORT-GAP-2026-10-05.md; INV-M §2). This unit makes four things:

1. **R4**, which is R3 plus the construct fix and nothing else (`R4-DIFF.md`, three hunks, 52 lines added and 1 removed). It drops `--internal` and keeps the labelled bridge and the loopback publish. Before any migration it asserts the effective `NetworkSettings.Ports` (`RET1_BACKEND_PORTS_UNPUBLISHED`), then makes one SCRAM host connection through the R5 runner's own driver loader, using the runner's identity query and acceptance rule (`RET1_BACKEND_HOST_IDENTITY`).
2. **Fresh fictional bindings**: worker 94 and port 5595 (`5501+worker`). Gate shards are workers 1–16 (`evals/statespec_shards.py`, `MAX_SHARDS = 16`), and `git grep` found no other use of worker 94 or port 5595 on main or C. Instance `9e38c4eb-b381-417a-9018-3f63e0c09669`, output home `S/ret1-full-install-output-20261011`. Both admissions are **`PREPARED_PENDING_DOOR`**.
3. **A transport witness**, run red and then green, with accepting admissions in a **scratch copy only**.
4. **The full-installation dispatch, prepared** (`DISPATCH.md`, `DISPATCH-ARGV.json`), not run.

## 2. Bindings

**This unit** (`exchange/ret1-install-2026-10-11/`):

| File | Bytes | Lines | sha256 |
|---|---:|---:|---|
| `ret1_owned_backend_r4.py` | 37,613 | 564 | `3f04cc413e8b6d2d` |
| `R4-DIFF.md` | 10,055 | 107 | `964427dcb7a45c98` |
| `BACKEND-ADMISSION.json` (pending) | 501 | 11 | `7539b238954f3325` |
| `INSTALLER-ADMISSION.json` (pending) | 52,279 | 1,001 | `ef174dd3fc7892ac` |
| `CONFIG.json` | 52,222 | 999 | `8aa97d48f04a2de0` |
| `launch-r4.py` | 12,746 | 157 | `9216c3a0b6759e2f` |
| `DISPATCH-ARGV.json` | 1,368 | 24 | `f9f5d726bd40632e` |
| `DISPATCH.md` | 8,088 | 81 | `44c5af728982ce87` |
| `transport_witness.py` | 4,898 | 72 | `7ec62cc0501cc36f` |
| `TRANSPORT-WITNESS-RED.json` | 5,232 | 364 | `6f1b52e17ca81274` |
| `TRANSPORT-WITNESS-GREEN.json` | 5,537 | 382 | `459e8b0862f222c9` |

**What the config binds, all unchanged and all read in place:**
- Runner R5 `P/source/ret1-u4-fixture-2026-10-03/legacy_seed_runner_r5.py`, 29,833 B, `1874398e1963963e`. The 10-03 run bound the original runner, `f661bed7…`.
- Seed `preinstall_seed.py`, 2,774 B, `0b63417159389878`.
- Allocator `case_allocation.py`, 6,890 B, `41053e0311632b40`.
- Dependency manifest `BACKEND-MANIFEST-R3.json`, 25,176 B, `706d9c48e1397164`, which is the manifest R5 pins.
- Baseline manifest `P/investigations/CODEX-RET1-U4-BASELINE-INSTALLER-INVENTORY-2026-10-03.json`, 36,819 B, `ddb88213c582ab11`.
- Successor `P/source/ret1-rx2-report-2026-10-03/migration/UNALLOCATED.sql`, 206,470 B, `9ac2ae9518f10b79`.
- Image `sha256:be00fbbf…`, arm64, tag `libration-ret1-u4-local:20261003-a`, present locally and never pulled.

**The baseline migrations and the nine original modules are read from this worktree at `a2eed0dfb`, not from a copy.** Before binding them I checked all 128 against the baseline manifest (0 mismatches; 128 files, 973,880 B) and all nine against `original_project_modules` (0 mismatches). The 10-03 attempt's `/private/tmp/libration-ret1-u4-full-install-inputs-20261003/` paths were not reused. **The worktree must therefore stay at this commit until the dispatch.**

`launch-r4.py` is `launch-r2.py` (12,715 B, `58105f3ee8cc44d7`) with these changes and no others: `CONFIG_PATH`, `CONFIG_SHA`, `OUTPUT`, `BACKEND_PATH`, `BACKEND_SHA`, and the worker literal `41→94` / `5542→5595` at its lines 121–122 (`diff -u` is two hunks). The bootstrap in `DISPATCH-ARGV.json` is MANIFEST-R2.json `argv[5]` (5,932 B, `013d9e8226716c54`), byte for byte.

## 3. What was run (every exit code read from the run)

**a. Admission refusal: the dispatch line on the committed pending bytes**, capture 05:07:05Z. Command: `DISPATCH.md` §2, with stdout and stderr redirected to `S/refusal.*`.
- Result: `exit=1`. Stderr is 0 bytes. Stdout is verbatim:
  `{"cleanup_failure": null, "primary_failure": {"code": "RET1_BACKEND_QUALIFICATION_SCOPE", "type": "BackendReadiness"}, "result_path": null, "status": "FAILED", "version": 1}`
- Afterwards `ls -d S/ret1-full-install-output-20261011` printed "No such file or directory", and the three `ret1-fixture-94-` listings printed nothing.
- The run passed the interpreter, environment, launcher, config and backend pins, then refused at R4:79–80, before any Docker command. **This is the evidence that the admission gate holds.**

**b. Red, a sabotage**, 05:07:33.51Z–05:07:47.74Z, 31 native commands. The backend was a scratch copy of R4 with `'--internal'` put back (`S/sabotage_r4_internal.py`, `3f847baa6998134e`, one line different from R4).
- Command: `env -i PATH=/usr/bin:/bin LANG=C LC_ALL=C /opt/homebrew/bin/python3 -I -S -B U/transport_witness.py S/sabotage_r4_internal.py S/witness-red RET1_BACKEND_PORTS_UNPUBLISHED`, giving `exit=0` (the expected code was observed).
- Requested ports, `HostConfig.PortBindings`: `{"5432/tcp":[{"HostIp":"127.0.0.1","HostPort":"5595"}]}`.
- Effective ports, `NetworkSettings.Ports`: `{"5432/tcp":[]}`.
- Code `RET1_BACKEND_PORTS_UNPUBLISHED` at `installation_phase` `HOST_TRANSPORT`. Baseline commands fired: 0. Remaining resources: `[]`. The four exact names were observed `ABSENT`.
- **This measures Docker's rule on this machine (Docker Desktop 29.8.1): an `--internal` network with a publish request gets no effective binding.** INV-M §7 had listed that rule as not established.

**c. Green, R4 itself**, 05:08:18.19Z–05:08:22.46Z, 32 native commands. Command: as in (b), with `U/ret1_owned_backend_r4.py S/witness-green RET1_WITNESS_STOP_BEFORE_FIRST_BASELINE`, giving `exit=0`.

`docker container inspect --format '{{json .NetworkSettings.Ports}}'` (seq 17, rc 0, stderr 0 B):
```
{"5432/tcp":[{"HostIp":"127.0.0.1","HostPort":"5595"}]}
```

The host identity probe (seq 19, the R5 runner's loader, a SCRAM connection to 127.0.0.1:5595; rc 0, 2.35 s, stderr 0 B):
```
["postgres", "postgres", "172.18.0.2/32", 5432, "postgres"]
```
That is `session_user`, `current_user`, `inet_server_addr()`, `inet_server_port()` and `current_database()`. The server address is the container's bridge address, kept as observed, exactly as the runner allows.

Every native exit code in the green run, seq 0–31, is 0 with outcome `EXITED`. In order:
- the four absence listings and the image identity check;
- the volume create and its label inspect;
- the init create, inspect, `start -a` and exit inspect;
- the network create and its inspect;
- the server create and its inspect;
- `start`, then one `pg_isready` exec;
- `HOST_PORTS`, then `WITNESS_REQUESTED_PORTS`, then `HOST_TRANSPORT`;
- an inspect and rm for each of the server, network, init container and volume;
- the four final absence listings.

The witness refused the first `BASELINE_1` command before it fired. R4's own failure path then ran its own `stop()`. The failure history has one entry: `START`, `RET1_WITNESS_STOP_BEFORE_FIRST_BASELINE`, `installation_phase` `BASELINE_1`. Baselines fired: 0. Remaining resources: `[]`.

**d. Cleanup proof.** After each run, the label filters for that run's instance (`b79a047d-…` red, `33606ce9-…` green) and the name filter `ret1-fixture-94-` printed nothing. That is `docker ps -a`, `docker network ls` and `docker volume ls`, each with exit 0. `lsof -iTCP:5595 -sTCP:LISTEN` exited 1. `docker ps -a` showed only `spine-intake-test-pg-1019` and `spine-intake-test-pg-732`, which existed before this unit and were not touched.

Scratch evidence stays under `S` (= the session scratchpad`/4934`): `witness-{red,green}/output/` holds per-command captures and `NATIVE.json`, with digests `b3bb7e8062ef9414` for red and `f28ec2157aa314e5` for green. The committed `TRANSPORT-WITNESS-*.json` files are those runs' `WITNESS-RESULT.json`, byte for byte (`cmp` exit 0).

## 4. What was not run, and where this goes beyond the brief

**Not run:** the 128 baselines, the R5 preinstall (seed and allocator), R2, the postchecks, any test, the gate, and anything under `db/` or `packages/`. I did not read, seek or reuse the private INVOCATION.json or CUSTODY.json, the 10-03 names, or its input home.

**Beyond the brief, disclosed:**
- **One red run besides the single green.** Ruling 99 asks for red first. The red cost one more owned create-and-remove cycle and was cleaned the same way.
- **`launch-r4.py` changes more than the three constants the brief named.** R4 needs `BACKEND_PATH` and `BACKEND_SHA`, and worker 94 needs the `41`/`5542` literals, because the backend refuses a config whose worker differs from the caller's.
- **Two files the brief did not list:** `DISPATCH-ARGV.json`, which holds the literal argv so the dispatch is one shell line, and the witness instrument with its two results.
- **The pending admissions' `review_ref` names `R4-DIFF.md`**, the record the door reads; the door replaces it with its own report. The scratch accepting copies name the committed pending admission instead.
- **The R3 door the brief calls `CODEX-RET1-U4-BACKEND-INSTALLER-R3*.md` is filed as** `P/doors/CODEX-RET1-U4-INSTALLER-R3-INDEPENDENT-DOOR-2026-10-03.md`.

## 5. Not established
- **Whether R2 installs, and whether the R5 seed and allocator run natively.** The probe proves R5's driver load and a SCRAM connect only.
- **Whether dropping `--internal` meets the isolation promise.** That is the door's call; R4-DIFF.md names it.
- **Whether the driver projection the probe leaves under `output/transport/` would collide with anything in the full run.** It sits beside `preinstall/` and is never read by the runner.
- **Whether the scratchpad survives until dispatch.** DISPATCH.md §1 says to recreate the parent if it does not.

## 6. Revert
`git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ret1-install-4934 revert --no-edit <this unit's commit>`. The branch is local and unmerged, and nothing outside `exchange/ret1-install-2026-10-11/` changed.


## 10:54 IST, 2026-10-11 — the hand's turn of the admissions, on door 4935's word

Door 4935 (report saved verbatim at `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/ret1/DOOR-RET1-transport-r1.md`, sha256 `d0da973dc6430215a1e1569ac293cd82eb1d8f326c676eac36f9f819027c635c`, unedited from here on because the backend re-hashes `review_ref` at construction) returned SAFE: no R3 check weakened; the Ports assertion and the host identity probe fail-closed; the construct change "an honest cure of a contradiction, and an acceptable, disclosed narrowing". **The hand's decision, recorded as the door's A1 asks:** for this owned fixture the container's egress denial that `--internal` provided is retired, because the construct it was part of prevented the loopback host transport the same backend promised (measured red on Docker Desktop 29.8.1); inbound stays loopback-only and is now asserted; no provider is reached; the R2 bodies import only `json`, `datetime` and `uuid`; no founder ruling or settlement line requires egress denial for the fixture (door 4935's search, and INV-G's C18); the two hand-lineage lines that named that boundary (the four-cures brief :22; the baseline-installer inventory :55) are retired for this fixture by this line, pointing back to the gap record's :21; the ACT-0 sister unit keeps network-none with a relay, so the two fixtures now differ in posture. R4's own comment attributes the "no ruling found" finding to INV-M §2; the finding is INV-G :70 (C18) and the door's search — the bytes of R4 are left alone. Both admissions now read `SOURCE_READY_FOR_NATIVE_QUALIFICATION` with `review_ref` → the report above; the cascading digests are: `BACKEND-ADMISSION.json` 63870141e550335d0df42e07fece747d49989441d61e1dc522d0f98e380a72b0, `INSTALLER-ADMISSION.json` 152db9549795bb6df50dae34c7ea7206759b977a3ca384b30dbb4931d9e58cfe, `CONFIG.json` 0bbea5f22a26a4718bb3a6dfb0e90f2a07ef6730d3a161f6b3dd4dccd92affcc, `launch-r4.py` 1025baab9439e6cdc06325c43e7e0fe5847e5e338ffbcb34253e51a697d80e90; `DISPATCH-ARGV.json` carries the launcher's new digest. The earlier digests cited above in this file and in `R4-DIFF.md` and `DISPATCH.md` are the pre-turn ones. The dispatch is the hand's, once.
