# RET-1 full installation through R4: the one dispatch (prepared, NOT run)

Maker 4934, 2026-10-11. This is **prepared for the hand, who dispatches it after a door**. I did not run it. Every path below is absolute on this Mac, because the backend refuses relative paths and symlinked ones.

`U` = `/Users/deepankerseth/Work/.libration-platform-worktrees/ret1-install-4934/exchange/ret1-install-2026-10-11`
`S` = `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4934`

## 0. Before it can run: the door turns the two admissions

As committed, both `U/BACKEND-ADMISSION.json` and `U/INSTALLER-ADMISSION.json` read `"verdict": "PREPARED_PENDING_DOOR"`, and on that verdict the dispatch below refuses. It was run once on these exact bytes: exit 1, `RET1_BACKEND_QUALIFICATION_SCOPE`, no output home created and no Docker resource (HANDOFF.md §3a). Turning the admissions is a door's act, and each step lands in a new commit (never an amend):

1. In both admissions, set `verdict` to `SOURCE_READY_FOR_NATIVE_QUALIFICATION` and `review_ref` to `{path, sha256}` of the door's own report.
2. In `U/CONFIG.json`, replace `backend_qualification.sha256` and `installer_qualification.sha256` with the new admission digests. The paths do not change.
3. In `U/launch-r4.py`, replace `CONFIG_SHA` with the new `CONFIG.json` digest.
4. In `U/DISPATCH-ARGV.json`, replace `argv[7]` with the new `launch-r4.py` digest.

Nothing else moves. `ret1_owned_backend_r4.py` (`3f04cc41…`) and every other pin stay as they are.

## 1. Checks just before the command (each one prints, so read it)

```bash
docker info --format '{{.ServerVersion}}'
docker image inspect --format '{{.Id}} {{.Architecture}}' sha256:be00fbbf7442f37197c6ae60ac62ba55782987850b884fc4190c2af98be030bd
docker ps -a --filter name=ret1-fixture-94- --format '{{.Names}}'
docker network ls --filter name=ret1-fixture-94- --format '{{.Name}}'
docker volume ls --filter name=ret1-fixture-94- --format '{{.Name}}'
/usr/sbin/lsof -nP -iTCP:5595 -sTCP:LISTEN
ls -d "$S" "$S/ret1-full-install-output-20261011"
git -C /Users/deepankerseth/Work/.libration-platform-worktrees/ret1-install-4934 status --porcelain
```

What each must show:
- `docker info` prints a server version, so the daemon is up.
- The image line prints `sha256:be00fbbf… arm64`. It is never pulled; the backend runs `--pull never`.
- The three `ret1-fixture-94-` listings print nothing.
- `lsof` prints nothing and exits 1, so port 5595 is free.
- `ls` prints `S` and says the output home does not exist. The backend creates the output home itself and refuses if it already exists.
- `status` prints nothing.

If the scratchpad has been cleared, `mkdir -p "$S"` first, because the output home's parent has to exist.

## 2. The command (one line)

```bash
/opt/homebrew/bin/python3 -I -c 'import json,os,sys;a=json.load(open(sys.argv[1]));os.chdir(a["cwd"]);os.execve(a["argv"][0],a["argv"],a["environment"])' /Users/deepankerseth/Work/.libration-platform-worktrees/ret1-install-4934/exchange/ret1-install-2026-10-11/DISPATCH-ARGV.json > /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4934/full-install.stdout 2> /private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4934/full-install.stderr; echo "exit=$?"
```

`DISPATCH-ARGV.json` holds the 10-03 invocation's literal shape. The interpreter is `/opt/homebrew/bin/python3 -I -S -B -c <bootstrap>`, and the bootstrap is MANIFEST-R2.json `argv[5]`, byte for byte. That bootstrap authenticates `launch-r4.py` by its sha256 and runs `main()`. The environment is exactly `PATH=/usr/bin:/bin LANG=C LC_ALL=C` and the working directory is `U`. `execve` replaces the wrapper process, so `exit=` is the launcher's own status: 0 only for `OBSERVED_COMPLETE`. There is no pipe, so nothing hides that status.

## 3. Capture

- The outer streams go to `S/full-install.stdout` and `S/full-install.stderr`. Stdout is one JSON line with `status`, `result_path`, `primary_failure` and `cleanup_failure`.
- The output home is `S/ret1-full-install-output-20261011/`. For every native command R4 writes `NNN.intent.json`, `NNN.stdout`, `NNN.stderr` and `NNN.result.json`, plus the `NATIVE.json` index. The R5 runner writes `preinstall/` there (receipt, case allocation, legacy seed) and R4's probe writes `transport/driver/`. The launcher writes `POSTINSTALL.sql` and `INSTALLATION-RESULT.json`.

## 4. The phases to expect (`installation_phase`, in order)

1. `INITIALIZATION`: absence of the four names, image identity, the labelled volume, then `initdb` in the `-init` container on `--network none`.
2. The labelled non-internal bridge network and the server container, published on `127.0.0.1:5595`, then readiness through `docker exec pg_isready`.
3. `HOST_TRANSPORT` (new in R4). `NetworkSettings.Ports` must be exactly `{"5432/tcp":[{"HostIp":"127.0.0.1","HostPort":"5595"}]}`, otherwise `RET1_BACKEND_PORTS_UNPUBLISHED`. Then comes one SCRAM host connection through the R5 runner's own driver loader. Its identity must be `postgres`/`postgres`/port 5432/database `postgres`, otherwise `RET1_BACKEND_HOST_IDENTITY`.
4. `BASELINE_1` … `BASELINE_128`: main's 128 migrations at f05c1bc6 (973,880 B), fed through `docker exec psql -v ON_ERROR_STOP=1`. On 10-03 the whole run took 412.16 s and failed at sequence 145, the preinstall (C:…/investigations/CODEX-RET1-U4-FULL-INSTALLATION-RUN-2026-10-03.md:27,33), so expect minutes here.
5. `PYTHON_PREINSTALL`, then `PYTHON_PREINSTALL_VERIFY`. The R5 runner (`1874398e…`) seeds the twenty fictional tenants and the four legacy births.
6. `SUCCESSOR`: the R2 SQL `UNALLOCATED.sql` (206,470 B, `9ac2ae95…`).
7. `INSTALLATION_EXITED_ZERO`. After it the launcher runs the postchecks (`POSTINSTALL_SERVER_IDENTITY`, `POSTINSTALL_SCOPED_READ`), stops once, and observes the four exact names absent. The status is then `OBSERVED_COMPLETE`.

## 5. Cleanup

- **If `start()` fails**, it cleans up after itself: it reconciles any unresolved creation, then removes the server, network, init container and volume, in that order. The launcher does not call stop a second time.
- **If `start()` succeeds**, the launcher calls stop once and records the four absences in `final_absence`.
- **Either way, afterwards**, run the three name listings from §1 again, plus the three label listings for this instance:

```bash
docker ps -a --filter label=libration.ret1.fixture=9e38c4eb-b381-417a-9018-3f63e0c09669 --format '{{.Names}}'
docker network ls --filter label=libration.ret1.fixture=9e38c4eb-b381-417a-9018-3f63e0c09669 --format '{{.Name}}'
docker volume ls --filter label=libration.ret1.fixture=9e38c4eb-b381-417a-9018-3f63e0c09669 --format '{{.Name}}'
```

All six must print nothing. If the result reports `cleanup_failure`, or a listing prints a name, **stop and report it**. A second stop or a hand deletion is outside the record (the 10-05 preparation forbids both), so that is the hand's decision.

## 6. Expected failure: neither a pass nor a fail

**PostgreSQL has never parsed R2.** INV-M §6.1 counts 68 functions, 39 triggers and five PLPython bodies in it, and R2 needs `plpython3u`. The R5 preinstall has never run natively either. R4's probe has now exercised R5's `load_driver` and a SCRAM connection once, in the transport witness, but it has not exercised the seed, the allocator or anything after them. **A failure in setup — a baseline, the preinstall, R2's parse, or a postcheck shape — is a setup failure, neither a pass nor a fail of any witness** (T closeout:109, as INV-M §5 cites it). It points to a cure with its own door, never to an automatic retry: the backend has no replay, and the consumed names and output home are not reused. A run that does exit `OBSERVED_COMPLETE` establishes installation only. No ledger row moves.
