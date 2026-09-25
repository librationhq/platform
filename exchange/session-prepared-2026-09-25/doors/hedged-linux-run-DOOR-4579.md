# DOOR 4579: the HEDGED witnesses run on Linux at CI's OpenSSL (the recorder's report)

*Door 4579 wrote this report. It made nothing, landed nothing and spawned no agents. It is report-only, and every figure below is copied from a log line by the command named beside it. The runs were made 2026-09-25 21:26–21:38 UTC (2026-09-26 02:56–03:08 IST), read from `date -u` inside each run's own log.*

## The sha run

- `git fetch origin` gave origin/main = **`e04556f53c33540b384a729d2c4e7f25e55865e0`** ("evidence: journey 4's door (4553), the maker's report, the J-4 ledger rows, the log line", committed 2026-09-26T01:02:11+05:30).
- The throwaway worktree was `git worktree add --detach /Users/deepankerseth/Work/.libration-platform-worktrees/door-4579-hedged e04556f5…`. It was mounted **read-only** into the harness. `git status --porcelain --ignored` printed 0 lines after all runs, so the harness wrote nothing into the tree. The worktree was then removed with `git worktree remove`.
- CI ran the same sha: run **36180281243** (push, main, headSha `e04556f53c33…`, conclusion `success`) from `gh run list --repo librationhq/platform --branch main`.
- The hedge this run answers is cited from the run sha, re-derived with `git show e04556f5:<path> | grep -n`:
  - `exchange/CAPABILITY_LEDGER.md:30` is the "could-not-verify, applied uniformly" paragraph.
  - `exchange/CAPABILITY_LEDGER.md:37` reads "…so the hedge stands until a door records one."
  - `packages/spine/tests/test_capability_ledger.py:274–282` is the `HEDGED` dict, with five entries: the loop-ends test by name, `test_third_party_verifier.py`, `test_proof_verify.py`, `test_tsa_charter.py` and `test_worker_seams.py`.

## The harness (image, OpenSSL versions, Python)

**What CI is, measured from run 36180281243's own log** (`gh run view 36180281243 --log`, saved to scratch `4579/ci-run-36180281243.log`) and from the runner image's readme:

| item | CI's value | source |
|---|---|---|
| OS | `Image: ubuntu-24.04`, `Version: 20260920.314.1`; Operating System `Ubuntu` / `24.04.5` / `LTS` | log lines 10–17 (the same in every shard) |
| OpenSSL | `- OpenSSL 3.0.13-0ubuntu3.15`; `libssl-dev │ 3.0.13-0ubuntu3.15` | `Ubuntu2404-Readme.md` at tag `ubuntu24/20260920.314`, lines 94 and 289 (curl of raw.githubusercontent.com) |
| kernel | `- Kernel Version: 6.17.0-1022-azure` | same readme, line 10 |
| Python | `Successfully set up CPython (3.12.14)`; `pythonLocation: /opt/hostedtoolcache/Python/3.12.14/x64` | shard 2 log lines 484, 496ff |
| pip line | `python -m pip install --quiet "psycopg[binary]==3.3.4" "fastapi==0.141.1" "uvicorn==0.52.0" "procrastinate==3.9.0" "httpx==0.28.1"` | `.github/workflows/ai-code-gates.yml:60–62` (read, not edited); `python-version: "3.12"` at line 53 |

So `ubuntu-latest` resolves to **24.04**, and 24.04 is what the harness used.

**The harness** (scratch `4579/harness/harness.dockerfile`, image tag `spine-linux-4579:u2404-py31214`, since removed):
- `FROM --platform=linux/amd64 ubuntu:24.04@sha256:008173c23f95b170204355c12626cb5a965d779a7e1283b09e9cffbb1bf33ca3`.
- `apt-get install openssl git ca-certificates curl docker.io` (the distribution's OpenSSL).
- **CI's own interpreter build.** The image carries `python-3.12.14-linux-24.04-x64.tar.gz` from `actions/python-versions` release `3.12.14-31661455385`, which is the tarball setup-python installs (URL taken from that repository's `versions-manifest.json`; sha256 of the download `5a03168292516f6dd6dcf630f4bf5369b108abd7c699a7e1db37f1e622257fff`). Its own `setup.sh` installed it into `/opt/hostedtoolcache/Python/3.12.14/x64`, and `PATH`, `LD_LIBRARY_PATH` and `pythonLocation` were set as CI's log shows them.
- The workflow's pip line, copied byte for byte.
- The docker CLI on the host socket. The database container was `spine-intake-test-pg-4579` (`SPINE_TEST_WORKER=4579`, port 10080), with `--network host`.

**What the harness printed**, the same in every run's log (lines 1–7 of each; this is `00-probe.log` and the head of `01`–`08`):
```
== uname -a: Linux docker-desktop 7.0.12-linuxkit #1 SMP PREEMPT Thu Aug 27 14:02:21 UTC 2026 x86_64 x86_64 x86_64 GNU/Linux
== os: Ubuntu 24.04.5 LTS
== openssl version: OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
== openssl which: /usr/bin/openssl  dpkg: openssl 3.0.13-0ubuntu3.15 / libssl3t64 3.0.13-0ubuntu3.15
== python ssl.OPENSSL_VERSION: OpenSSL 3.0.13 30 Jan 2024
== python: Python 3.12.14 at /opt/hostedtoolcache/Python/3.12.14/x64/bin/python; sys.version: 3.12.14 (main, Aug 13 2026, 02:47:42) [GCC 13.3.0]
```
The probe also printed:
- `client 29.1.3 api 1.52 / server 29.8.0` (the docker CLI in the harness and the host daemon);
- `pip list`: `fastapi 0.141.1`, `httpx 0.28.1`, `procrastinate 3.9.0`, `psycopg 3.3.4`, `psycopg-binary 3.3.4`, `psycopg-pool 3.3.3`, `uvicorn 0.52.0`.

The harness's OpenSSL package version `3.0.13-0ubuntu3.15` is the same string as the runner readme's.

## Each module's result lines, verbatim (each alone in its own process)

Each run was `run.sh <suffix> python -m unittest packages.spine.tests.<module>` in a fresh `--rm` container with `SPINE_TEST_WORKER=4579`. Its whole output was captured with `> logs/NN-….log 2>&1`, and `== exit=$rc` was printed inside the container after the command. Every figure below comes from `grep -n -E '^== openssl version|^== python ssl|^Ran |^OK$|^FAILED|^== exit'` per log. In each log the OpenSSL lines come before the result lines.

**`test_third_party_verifier`** (`logs/01-test_third_party_verifier.log`)
```
4:== openssl version: OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
6:== python ssl.OPENSSL_VERSION: OpenSSL 3.0.13 30 Jan 2024
14:Ran 21 tests in 74.589s
16:OK
17:== exit=0
```
**`test_proof_verify`** (`logs/02-test_proof_verify.log`)
```
4:== openssl version: OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
6:== python ssl.OPENSSL_VERSION: OpenSSL 3.0.13 30 Jan 2024
14:Ran 14 tests in 53.837s
16:OK
17:== exit=0
```
**`test_tsa_charter`** (`logs/03-test_tsa_charter.log`)
```
4:== openssl version: OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
6:== python ssl.OPENSSL_VERSION: OpenSSL 3.0.13 30 Jan 2024
33:Ran 9 tests in 22.140s
35:OK
37:== exit=0
```
**`test_worker_seams`** (`logs/04-test_worker_seams.log`)
```
4:== openssl version: OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
6:== python ssl.OPENSSL_VERSION: OpenSSL 3.0.13 30 Jan 2024
24:Ran 13 tests in 51.367s
26:OK
27:== exit=0
```
**The loop-ends test, by name** (`logs/05-loop-ends.log`; the command was `python -m unittest -v packages.spine.tests.test_living_loop.LivingLoop.test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT`)
```
4:== openssl version: OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
6:== python ssl.OPENSSL_VERSION: OpenSSL 3.0.13 30 Jan 2024
18:Ran 1 test in 47.364s
20:OK
21:== exit=0
```
Its verbose line reads `ok` after the test's name (log lines 12–15).

**Cross-check of the counts against the source.** `grep -c 'def test_'` at e04556f5 gives `test_third_party_verifier.py` 21, `test_proof_verify.py` 14, `test_tsa_charter.py` 9 and `test_worker_seams.py` 13. These equal the four `Ran N` lines.

## The one-process run

`logs/06-one-process.log`. The command was `python -m unittest -v <the loop-ends test by name> packages.spine.tests.test_third_party_verifier packages.spine.tests.test_proof_verify packages.spine.tests.test_tsa_charter packages.spine.tests.test_worker_seams`, in one container and one interpreter:
```
4:== openssl version: OpenSSL 3.0.13 30 Jan 2024 (Library: OpenSSL 3.0.13 30 Jan 2024)
6:== python ssl.OPENSSL_VERSION: OpenSSL 3.0.13 30 Jan 2024
131:Ran 58 tests in 285.381s
134:OK
135:== exit=0
```
The count sums: 58 = 1 + 21 + 14 + 9 + 13. `grep -c -E '(\.\.\. ok$|^ok$)'` over the verbose log gives **58**: one `ok` per test, and no other status.

## Skips, partials, failures

- `grep -n -i -E 'skip|expected failure|unexpected success|Traceback|^ERROR|^FAIL'` over all nine logs printed nothing (exit 1).
- `grep -n 'skip'` over the five hedged source files printed nothing either: they carry no skip decorator or call.
- **No hedged module skipped, and none was partial.** Every run exited 0.

## The verifier's own run, by hand

1. **The export.** `harness/make_export.py` ran `TheStandaloneVerifier.setUpClass()` from `test_third_party_verifier`: its fixture walk and its fresh local test-TSA, over a real database. The script copied the export and the CA the caller trusts out of band into scratch `4579/export/`, then ran the fixture's `tearDownClass()` and `db_util.stop_db()`. Log `07-make-export.log`: `card f507e78d-7732-4bd8-8e83-a39602bcd552 bundle copied to /out/proof.json, CA to /out/ca.crt`, `== exit=0`.
2. **The verdict.** In a fresh harness container (`logs/08-verifier-cli.log`, with the same six environment lines at its head), I ran `python verifier/verify_libration_export.py /out/proof.json --ca /out/ca.crt`. This is the published CLI. It resolves `openssl` on PATH (`verifier/verify_libration_export.py:501`), which here is `/usr/bin/openssl` 3.0.13:
```
53d0006d0b07c9fd0519b9e5be688890bd77738f96d4e119c29890324d4af5d4  /out/proof.json
78ecbc041c8699ee51d3679d89e4cd41dc1924040fe8bce969d799c995ec574b  /out/ca.crt
GREEN: 1 anchored card(s); all 3 events covered and verified against your CA bundle(s) (HEAD NOT PINNED — a deleted trailing card is undetectable; pass --head SEQ:ROWHASH_HEX to close it)
anchored: card f507e78d-7732-4bd8-8e83-a39602bcd552 at 2026-09-25T21:37:51Z (checkpoint 76367e3a-686d-48b5-806d-1110a4182a8c)
cli_exit=0
```

## What differs from CI (what I could not match)

- **The CPU architecture, natively.** CI runs x64 natively (`/opt/hostedtoolcache/Python/3.12.14/x64`). This machine is an arm64 host (`docker info`: `aarch64`, Docker Desktop 29.8.0, 10 CPUs to its VM). The harness ran the **amd64** userland under Docker Desktop's emulation: `uname -m` reports `x86_64`, and the OpenSSL `.deb` and the Python tarball are the amd64 builds. Which emulator ran them (Rosetta or QEMU) was not established.
- **The kernel.** CI's is `6.17.0-1022-azure`; mine was `7.0.12-linuxkit`.
- **The runner's CPU.** CI's log names none. Mine is the Apple host's, emulated.
- **The image.** CI runs on the full hosted runner image `ubuntu-24.04` `20260920.314.1`. Mine was the `ubuntu:24.04` container image (24.04.5) with a minimal apt set. The OpenSSL package version is the same string; the rest of the installed software differs, and node/npm were not installed.
- **The Python build.** It is the same release artifact CI's tool cache is built from. I did not compare its bytes with CI's `/opt/hostedtoolcache` copy. Its `setup.sh` upgraded pip to the current release at build time. Transitive dependency versions (e.g. `psycopg-pool 3.3.3`) were not compared with CI's.
- **The database.** CI's docker daemon runs on the runner. Mine was the host's Docker Desktop daemon, reached through the socket, with `--network host` inside its VM. The database was the same image, `pgvector/pgvector:pg18`, started by the same `db_util.start_db()`. Every database-backed run printed `unknown PostgreSQL timezone: 'Etc/UTC'; will use UTC`; I did not check whether CI prints it too.
- **The invocation.** CI runs these modules through `evals/run_evals.py` → `evals/statespec_shards.py`, inside a shard's partition, beside other modules, with shard worker ids. I ran them with `python -m unittest` directly: each alone, then the five together, with worker 4579. The checkout was read-only here and writable in CI.

## BLOCKING

**None.**

## Advisory

- **A1. This report is the record the brief names. It is not yet "in the tree".** Ledger line 37 says "no record of those runs is in this tree, so the hedge stands until a door records one".
  - Whether this record lifts the hedge is the orchestrator's decision: landing it, or amending `HEDGED` and the rows' AMBER.
  - Dropping an entry from `HEDGED` is a checker change (`test_capability_ledger.py`'s own comment names it as one a door must read).
- **A2. The run was under emulation.** Every OpenSSL binary and library is Ubuntu's amd64 build, the same package version as CI's runner, but it executed under Docker Desktop's x86_64 emulation on arm64, not on native x64 silicon.
  - I know of no mechanism by which emulation would change `openssl ts` results, but I did not measure it.
  - A native x64 Linux run (CI printing `openssl version` itself) would remove this last difference. The workflow is sealed, so that is the founder's hand.
- **A3. The by-hand CLI run was the untampered case only, as the brief asked, with the head not pinned.**
  - The refusal legs (the five tampers, the malformed rows, the planted imprint, the ESS path) and the pinned-head legs ran inside `test_third_party_verifier` in the same harness. All 21 of its tests printed `ok` in the one-process run.
  - No tampered bundle was run through the CLI by hand.
- **A4. The brief's line range for `HEDGED` (274–290) is wider than the dict.** The dict spans `test_capability_ledger.py:274–282` at e04556f5. The brief's range covers it, so nothing is lost.
- **A5. The verdict word follows this brief (GREEN / RED / PARTIAL), not the standing SAFE / REFUSED shape.** An extractor keyed on SAFE / REFUSED will not match this report's last line.

## Could not verify

- **CI's own OpenSSL at test time.** No CI log prints `openssl version` or `ssl.OPENSSL_VERSION`; this is the co-founder account's measurement for run 36145808852, and it holds for run 36180281243 too (`grep -i openssl` over its log printed nothing). CI's value is taken from the runner image's published readme (`OpenSSL 3.0.13-0ubuntu3.15`), not from a CI process.
- **CI's per-module result lines** for these witnesses. The shard log prints the gate line (`• gate: spine-statespec $ python3 evals/statespec_shards.py`) but no module names or `Ran N` lines (`grep -E 'test_third_party_verifier|…|Ran [0-9]+ test'` over run 36180281243's log printed none). I did not compare my lines with CI's.
- **Native x64 behaviour, the emulator's identity, and CI's CPU model** (see A2).
- **Byte-equality of my Python 3.12.14 with CI's tool-cache copy.** Only the release and URL are the same.
- **Whether the transitive pip resolution matches CI's.**

## Cost

- **Agents.** One agent (this door, Opus 5.5). No sub-agents.
- **Tokens.** About 138k by this session's context counter (15,000,000 at start, 14,861,842 before this report was written). That is a counter reading, not the cost ledger.
- **Wall time.** 21:20:37 UTC (the fetch) to about 21:40 UTC. The test runs themselves took 74.6 + 53.8 + 22.1 + 51.4 + 47.4 + 285.4 s by their own `Ran` lines.
- **Docker.**
  - One image was built (`spine-linux-4579:u2404-py31214`) and one base image pulled (`ubuntu:24.04`, absent before).
  - Ten `--rm` containers ran: `probe-4579`, then `spine-linux-4579-{probe,m1,m2,m3,m4,m5,all,mk,cli}`.
  - The database container `spine-intake-test-pg-4579` was re-created by each `start_db()` and removed by the final `stop_db()` (`docker rm -f -v`).
- **Cleanup, measured.**
  - `docker ps -a | grep -E '4579|ubuntu:24.04'` printed nothing.
  - Both images were removed with `docker rmi` (`Deleted: sha256:fb119f89…`, `Deleted: sha256:008173c2…`), and no `4579` or `ubuntu` image remains.
  - The worktree was removed (`git worktree list | grep -c door-4579` → 0).
  - The build cache was not pruned (pruning is machine-wide).
- **Files written.** Only scratch `…/scratchpad/4579/` (the harness, the CI log, the runner readme, the manifest, the Python tarball, `logs/00–08`, `export/`) and this report.
- **Log sha256s:**
  - 01 `2df9404e…`
  - 02 `d36e14dd…`
  - 03 `4cc65f75…`
  - 04 `99f0d49e…`
  - 05 `9b090337…`
  - 06 `2e37d501…`
  - 07 `4cc012a7…`
  - 08 `206f0b35…`

GREEN
