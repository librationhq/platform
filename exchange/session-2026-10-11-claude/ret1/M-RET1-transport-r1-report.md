*Saved verbatim by the orchestrating hand from worker 4934's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 10:44 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

MAKER 4934: RET-1 host-transport qualification, round 1

The construct fix works on this Mac. With R4, Docker publishes the port and a password-authenticated host connection returns the expected database identity. Putting `--internal` back makes R4 refuse before any migration. Every Docker resource I created is gone. The full installation is prepared but not run, and both admissions stay `PREPARED_PENDING_DOOR`, so the dispatch refuses until a door turns them.

**Where it is:**
- Worktree: `/Users/deepankerseth/Work/.libration-platform-worktrees/ret1-install-4934`
- Branch: `claude/ret1-install-4934`, built on main `a2eed0dfb42a3416b5ef437168285d245d555c81`. Local only: no push, no fetch, `tools/session.py` not run.
- Commit `5b3be7726931242161857dca1d902c144797ef6e`. **Nothing was pushed.** The commit message ends with the required `Claude-Session` / `Co-Authored-By` paragraph.
- Numstat: 12 files, 3,870 lines added, 0 removed, all under `exchange/ret1-install-2026-10-11/`.

| File | Lines | sha256 (16 hex) |
|---|---:|---|
| `ret1_owned_backend_r4.py` | 564 | `3f04cc413e8b6d2d` |
| `R4-DIFF.md` | 107 | `964427dcb7a45c98` |
| `BACKEND-ADMISSION.json` | 11 | `7539b238954f3325` |
| `INSTALLER-ADMISSION.json` | 1001 | `ef174dd3fc7892ac` |
| `CONFIG.json` | 999 | `8aa97d48f04a2de0` |
| `launch-r4.py` | 157 | `9216c3a0b6759e2f` |
| `DISPATCH-ARGV.json` | 24 | `f9f5d726bd40632e` |
| `DISPATCH.md` | 81 | `44c5af728982ce87` |
| `HANDOFF.md` | 108 | `d08818c3051af476` |
| `transport_witness.py` | 72 | `7ec62cc0501cc36f` |
| `TRANSPORT-WITNESS-RED.json` | 364 | `6f1b52e17ca81274` |
| `TRANSPORT-WITNESS-GREEN.json` | 382 | `459e8b0862f222c9` |

**R3 to R4: three hunks, 52 lines added, 1 removed**
1. **The network (`@@ -361,7 +361,14 @@`).** `network create` loses `'--internal'` and nothing else changes; the `--publish 127.0.0.1:<port>:5432` is untouched. A `ponytail:` comment names the ceiling: the container now has ordinary bridge egress. The upgrade path is to keep `--internal` and add a host-reachable relay, or to try a bridge option that turns NAT masquerade off (unmeasured).
2. **The check before migrations (`@@ -380,6 +387,16 @@`).** After `pg_isready` and before `BASELINE_1`, under the new phase `HOST_TRANSPORT`, R4 reads `container inspect --format '{{json .NetworkSettings.Ports}}'`. Anything other than exactly `{'5432/tcp':[{'HostIp':'127.0.0.1','HostPort':str(self.port)}]}` raises `RET1_BACKEND_PORTS_UNPUBLISHED`. It then calls `self._host_identity()`.
3. **The host connection (`@@ -410,6 +427,40 @@`).** `_host_identity` starts a fresh `/opt/homebrew/bin/python3 -I -S -B` child that authenticates the R5 runner by sha256. It loads the driver with the runner's own `load_driver`, connects with the runner's exact arguments (R5:378) and runs its identity query (R5:379). Acceptance follows the runner's rule: role, port and database exact; a bridge address is kept as observed. Otherwise it raises `RET1_BACKEND_HOST_IDENTITY`. It uses the preinstall's registered 120 s bound, so no new timer.

`difflib` over both files: R3 lines 1–363 equal R4 lines 1–363, then R4 is offset by +7, +17 and +51. Every check R3 makes is unchanged: both admission gates (:67–92), the image pin, `--pull never`, the baseline and successor binding, the driver pin, the labels and names, and stop.

**Admission-refusal witness**
I ran the dispatch line itself on the committed pending bytes (capture written 05:07:05Z). Result: `exit=1`, stderr 0 bytes, stdout verbatim:
`{"cleanup_failure": null, "primary_failure": {"code": "RET1_BACKEND_QUALIFICATION_SCOPE", "type": "BackendReadiness"}, "result_path": null, "status": "FAILED", "version": 1}`
The output home was not created, and the three `ret1-fixture-94-` listings printed nothing.

**Transport witness**
- The accepting verdicts existed only in **scratch copies**: `transport_witness.py` derives them into `S/witness-*/` and requires the committed admissions to be pending.
- The witness refuses the first `BASELINE_` command before it fires. R4's own failure path then runs `stop()`.
- Here `S` is the session scratchpad `/4934`.

*Red first.* I ran R4 with `'--internal'` put back (`S/sabotage_r4_internal.py`, `3f847baa6998134e`), 05:07:33–05:07:47Z, giving `exit=0`.
- Requested: `{"5432/tcp":[{"HostIp":"127.0.0.1","HostPort":"5595"}]}`
- Effective: `{"5432/tcp":[]}`
- Code: `RET1_BACKEND_PORTS_UNPUBLISHED` at `HOST_TRANSPORT`, with 0 baselines fired.
- This measures Docker's rule on Docker Desktop 29.8.1, which INV-M §7 had listed as not established.

*Green.* R4 itself, 05:08:18–05:08:22Z, giving `exit=0`.
- `docker container inspect --format '{{json .NetworkSettings.Ports}}'`, step 17, rc 0:
  `{"5432/tcp":[{"HostIp":"127.0.0.1","HostPort":"5595"}]}`
- Identity query, step 19, rc 0, 2.35 s, stderr 0 B:
  `["postgres", "postgres", "172.18.0.2/32", 5432, "postgres"]`
- All 32 native steps (0–31) exited 0 with outcome `EXITED`.
- The failure history has one entry: `START`, `RET1_WITNESS_STOP_BEFORE_FIRST_BASELINE`, phase `BASELINE_1`. 0 baselines fired; remaining resources `[]`.

**Cleanup proof**
- After each run, all four exact names (container, `-init`, `-data` volume, `-net` network) were observed `ABSENT`.
- Label filters for the red run (`b79a047d-…`) and the green run (`33606ce9-…`), plus the name filter `ret1-fixture-94-`, printed nothing on `docker ps -a`, `network ls` and `volume ls`; each exited 0.
- `lsof -iTCP:5595 -sTCP:LISTEN` exited 1.
- `docker ps -a` shows only `spine-intake-test-pg-1019` and `spine-intake-test-pg-732`. Both were there before I started, and I did not touch them.

**Dispatch line (prepared, not run)**
After the door turns both admissions (verdict, `review_ref`), three digests must be updated in new commits: CONFIG's admission digests, `CONFIG_SHA` in `launch-r4.py`, and `argv[7]` in `DISPATCH-ARGV.json`. `DISPATCH.md` §0 lists the steps. Then:

```
/opt/homebrew/bin/python3 -I -c 'import json,os,sys;a=json.load(open(sys.argv[1]));os.chdir(a["cwd"]);os.execve(a["argv"][0],a["argv"],a["environment"])' /Users/deepankerseth/Work/.libration-platform-worktrees/ret1-install-4934/exchange/ret1-install-2026-10-11/DISPATCH-ARGV.json > $S/full-install.stdout 2> $S/full-install.stderr; echo "exit=$?"
```

- **Invocation:** the argv uses MANIFEST-R2's bootstrap byte for byte, with the environment `PATH`/`LANG`/`LC_ALL` only.
- **Output home:** `S/ret1-full-install-output-20261011`.
- **Expected phases:** `INITIALIZATION`, network and server, then `HOST_TRANSPORT`, then `BASELINE_1..128`, `PYTHON_PREINSTALL` (+`_VERIFY`), `SUCCESSOR`, `INSTALLATION_EXITED_ZERO`, then the postchecks and a single stop. Success is `OBSERVED_COMPLETE`, exit 0.
- **Cleanup check:** the six listings by label `9e38c4eb-b381-417a-9018-3f63e0c09669` and by name.
- **Expected-failure note, carried from INV-M:** PostgreSQL has never parsed R2. A setup failure is neither a pass nor a fail.

**Where I went beyond or short of the brief**
- **One red run in addition to the single green.** Ruling 99 asks for red first. The red cost one extra create-and-remove cycle and was cleaned up the same way.
- **`launch-r4.py` changes five constants, not three.** It also changes `BACKEND_PATH` and `BACKEND_SHA`, so that it loads R4 at all. And it changes the literals `worker=41`, `result['worker']=41` and `host_port=5542` to 94/94/5595, because the backend refuses a worker that does not match.
- **Two files the brief did not name:** `DISPATCH-ARGV.json`, which keeps the dispatch to one shell line, and the witness instrument with its two result files.
- **Admission `review_ref`:** the pending admissions point to `R4-DIFF.md`; the scratch copies point to the committed pending admission.
- **Baseline and module paths are read in place from this worktree at `a2eed0dfb`:** 128/128 and 9/9 matched their pins. The 10-03 input home was not reused. **The worktree must stay as it is until the dispatch.**
- **Tests not run:** `test_tenancy_guard` and `test_suite_integrity`. The brief allows no module tests and gives no container name. The only SQL I added is a table-free identity `SELECT`, copied from R5, in `exchange/`. The guard sweeps only `packages/spine`, and it needs a database container I was not given.
- **Not read:** the private INVOCATION.json and CUSTODY.json, and every walled path.
- **Records:** the brief's `P/doors/CODEX-RET1-U4-BACKEND-INSTALLER-R3*.md` is actually filed as `CODEX-RET1-U4-INSTALLER-R3-INDEPENDENT-DOOR-2026-10-03.md`.
- **Scratch hygiene:** one early scratch file landed at the scratchpad root; I moved it into `4934/` straight away.

**Not established**
- Whether R2 installs, and whether the R5 seed and allocator run natively. The probe proves only the driver load and the authenticated connection.
- Whether dropping `--internal` is acceptable against the isolation promise. That is the door's call, and `R4-DIFF.md` names it.
- Whether the scratchpad survives until the dispatch. `DISPATCH.md` says to recreate the parent directory first.

**Revert:** `git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ret1-install-4934 revert --no-edit 5b3be7726931242161857dca1d902c144797ef6e`

Records: `/Users/deepankerseth/Work/.libration-platform-worktrees/ret1-install-4934/exchange/ret1-install-2026-10-11/HANDOFF.md`, `R4-DIFF.md` and `DISPATCH.md` in the same directory.
