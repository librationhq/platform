# RUN INVENTORY — what a cloud agent needs to run the loop

**Scope.** One of four parallel inventories. This one answers only: *can the loop
and its gate EXECUTE in a Linux cloud container?* It does not answer whether the
campaign's authority, ceremony or sealed-path doctrine permits it.

**Subject.** `/Users/deepankerseth/Work/Libration AI Platform`, `main`, tip
`3bf4f8a`, clean tree. Read-only throughout: no gate run, no commit, no merge,
no edit. Everything executable was driven in a scratch clone at
`$HOME/.claude/jobs/b731f75e/tmp/platform-scratch`.

**Method.** Every number below carries the command that produced it. Where the
number comes from the campaign's own record instead of a fresh drive, it is
labelled **RECORD** with a `path:line`. Where it is arithmetic over measured
inputs it is labelled **DERIVED**. Nothing here is quoted from a document's
claim about itself without a drive behind it.

**Not opened**, per instruction: anything under `sheets/`, anything under
`exchange/founder-lane/`, any `DOSSIER`-named file, `crucible/ANSWERS*`, any
`.env` contents. `.env`'s *key name* was read by `sed -E 's/=.*/=<redacted>/'`;
no value was printed.

---

## 0 · THE MEASURING MACHINE, so every number has a frame

```
$ sw_vers; uname -m; sysctl -n hw.ncpu hw.memsize
macOS 26.6.2 (25G83) · arm64 · 10 cores · 17,179,869,184 bytes (17.18 GB)

$ docker info --format '{{.ServerVersion}} mem={{.MemTotal}} cpus={{.NCPU}} driver={{.Driver}}'
29.7.2  mem=8,319,504,384 (7.75 GiB)  cpus=10  driver=overlayfs  (Docker Desktop)

$ vm_stat  →  page size 16,384 bytes
free + inactive + purgeable = 3.71 GB of 17.18 GB
wired 2.26 GB · compressed 6.67 GB
```

The host was under real memory pressure at measurement time (6.67 GB
compressed). That matters for §3 and is the reason the OOM story is a property
of *this machine at that moment*, not of the code.

---

## 1 · THE DEPENDENCY TABLE

| # | Name | Req/Opt | How it arrives today | A cloud container needs | What breaks without it | Command driven |
|---|------|---------|----------------------|--------------------------|------------------------|----------------|
| 1 | `git` ≥2.x | **REQUIRED** | Apple Git 2.50.1 | `apt install git`. Needs `hash-object --no-filters`, `update-index --fsmonitor`, `worktree`, `ls-remote`, `write-tree`, `status --porcelain -z` | `loop.sh` exits 1 at line 51 (`command -v git`); `land.sh` cannot derive, stage, bind or commit; `test_crucible_boot.py` fails closed | `git --version` → `2.50.1 (Apple Git-155)`; `grep -rn "hash-object\|--no-filters\|fsmonitor" packages crucible scripts` |
| 2 | `docker` CLI **+ a reachable daemon** | **REQUIRED** | Docker Desktop 29.7.2 VM, socket `unix:///Users/deepankerseth/.docker/run/docker.sock` | A daemon inside or reachable from the container: DinD, a mounted socket, or a remote `DOCKER_HOST`. **This is the crux.** | Measured: `FileNotFoundError: [Errno 2] No such file or directory: 'docker'` raised in `setUpClass`; `Ran 0 tests in 0.006s / FAILED (errors=1)`. Fails LOUDLY, never skips. Would hit **93 of 116** test modules, plus `db/apply_harness.py` | `PATH=/tmp/emptybin:... python3.14 -m unittest packages.spine.tests.test_correction` |
| 3 | Image `pgvector/pgvector:pg18` | **REQUIRED** | Already local (arm64, 156,792,102 B) | `docker pull` on **linux/amd64** — a ~157 MB egress on first shard. `db_util.start_db()` allows `timeout=600` explicitly for this | Container start fails → every db-backed module errors | `docker image inspect pgvector/pgvector:pg18 --format '{{.Size}} {{.Arch}}'` → `156792102 arm64` |
| 4 | `python3` on PATH | **REQUIRED** | `/opt/homebrew/bin/python3` → **3.14.3** | Any ≥3.12. `evals/run_evals.py` GATES/GATE_CHECKS spawn the literal string `python3` via `shlex.split` | `run_evals.py:268` `FileNotFoundError` → *"a missing gate is a FAILURE, not a skip"* → oracle red | `which -a python3; python3 -V`; `sed -n '38,80p' evals/run_evals.py` |
| 5 | `python3.12` as a **separate binary** | Optional (advisory) | `/opt/homebrew/bin/python3.12` → 3.12.14 | `apt install python3.12` only if `tools/session.py doctor` is used | `session.py doctor` reports it absent: *"the second interpreter the witnesses are proved on is absent"*. **Not** wired into the gate (`grep -c 'session.py' scripts/land.sh evals/run_evals.py` → 0 0) | `tools/session.py:2123-2129`; `python3.12 -V` |
| 6 | Python deps: `psycopg[binary]==3.3.4`, `fastapi==0.141.1`, `uvicorn==0.52.0`, `procrastinate==3.9.0`, `httpx==0.28.1` | **REQUIRED** (4 of 5 actually imported) | Installed **globally** into Homebrew python3.14 site-packages. **No venv, no root `pyproject.toml`, no `requirements.txt`, no lockfile.** | The exact `pip install` line already in `ai-code-gates.yml:47-51` | *"a missing dep FAILS the suite, never skips (D-081.4)"* — `db_util.py:4` | `python3.14 -c "import importlib.metadata as m; ..."` → psycopg 3.3.4, fastapi 0.141.1, uvicorn 0.52.0, httpx 0.28.1, **procrastinate NOT INSTALLED** |
| 6a | — the `procrastinate` anomaly | — | **Absent on the gate interpreter today** | — | Nothing. `grep -rln procrastinate packages evals db tools` → 3 files, all **comments/docstrings only**; `import procrastinate` appears nowhere. The declared dep is unimported | `python3.14 -c "import procrastinate"` → `ModuleNotFoundError` |
| 7 | `node` + `npm` | **REQUIRED** for `land.sh` | node v26.0.0, npm 11.12.1 (Homebrew) | `apt`/nodesource node 22+ (CI pins `node-version: "22"`; Dockerfile builds on `node:26-slim`) | `land.sh:373-374` — `npm --prefix web test` / `run build` die → *"land: ✗ RED — web tests failed. Nothing committed."* | `node -v; npm -v`; `sed -n '373,375p' scripts/land.sh` |
| 8 | `web/node_modules` | **REQUIRED** for `land.sh` | 142 MB on disk, **gitignored** (`web/.gitignore:1`), 0 files tracked | `npm ci` in `web/` → registry.npmjs.org egress | `npm test` fails | `git ls-files web \| grep -c node_modules` → `0`; `du -sh web/node_modules` → `142M` |
| 9 | `gh` CLI | **REQUIRED** for `land.sh` | gh 2.92.0, **auth in the macOS keychain** | `apt install gh` + `GH_TOKEN`/`gh auth login --with-token`. Scopes in use: `gist, read:org, repo, workflow` | `land.sh:337` refuses **before** the gate: *"`gh` is not on PATH, and the landing ends in a pull request. Caught here rather than after the gate has run."* | `gh --version`; `gh auth status` → *"Logged in to github.com account DeepankerSeth (keyring)"* |
| 10 | Git remote credentials | **REQUIRED** for `land.sh` | `credential.helper=osxkeychain`; remote is **HTTPS** (`https://github.com/librationhq/platform.git`) | A token in the env or a credential store. HTTPS remote means no SSH key needed | `land.sh:340` `git fetch -q origin main` fails under `set -e` | `git remote -v`; `git config --get-all credential.helper` |
| 11 | Network egress | **REQUIRED** for `land.sh`, **optional** for `run_evals.py` alone | Laptop network | `github.com` (fetch/push/PR), `registry.npmjs.org` (npm ci), `registry-1.docker.io` (image pull) | `land.sh` refuses at the fetch. `run_evals.py` on its own needs no egress once the image and node_modules are local | `sed -n '336,345p' scripts/land.sh` |
| 12 | `shasum` | **REQUIRED** | `/usr/bin/shasum` (also `/sbin/sha256sum`) | **Perl.** `shasum` is a perl script; `debian:slim`/`python:3.14-slim` do **not** carry it | `test_crucible_boot.py:45-49` — *"is not on PATH — this witness cannot run, so it FAILS rather than skips (a guard that cannot run fails closed)"*. `crucible/boot.sh` uses `shasum -a 256` at :434, :469, :487 | `which shasum sha256sum`; `sed -n '45,49p' packages/spine/tests/test_crucible_boot.py` |
| 13 | `bash` | **REQUIRED** | GNU bash **3.2.57** (stock macOS) | Any bash ≥3.2. `land.sh` is deliberately bash-3.2-safe (`land.sh:216`), so Linux bash 5 is a superset | `land.sh`, `loop.sh`, `crucible/boot.sh` do not run | `bash --version` |
| 14 | `openssl` with the `ts` subcommand | **REQUIRED** by `packages/spine/proof/tsa.py` | `/opt/homebrew/bin/openssl` 3.6.3 (preferred), `/usr/bin/openssl` 3.6.3 | Ubuntu/Debian `openssl` — **already handled**: `tsa.py:48-58` discovers `/opt/homebrew/bin/openssl` → `shutil.which("openssl")` → `"openssl"`, and the CA bundle list already includes `/etc/ssl/certs/ca-certificates.crt` and `/etc/pki/tls/certs/ca-bundle.crt` | Timestamp proof paths fail | `sed -n '44,58p' packages/spine/proof/tsa.py`; `openssl version` |
| 15 | TSA egress (`timestamp.digicert.com`, `timestamp.sectigo.com`) | Optional for the gate | Laptop network | Only if a real stamp is minted | Nothing in the gate: `test_tsa_charter.py:7` — *"WITHOUT any network"* | `grep -n "network" packages/spine/tests/test_tsa_charter.py` |
| 16 | `psql`, `pg_isready` | **REQUIRED**, but **inside the image** | Not on the host at all | Nothing — they arrive with `pgvector/pgvector:pg18` and are reached by `docker exec` | n/a | `which psql` → not found; `db_util.py:67,75` |
| 17 | Host TCP ports `5502 … 5501+N` | **REQUIRED** | `-p {PORT}:5432` per worker; `PORT = 5501 + SPINE_TEST_WORKER` | Free ports on the docker host. Worker 941 → 6442 (drove it) | Container start fails with a port conflict | `db_util.py:26`; drove `SPINE_TEST_WORKER=941` |
| 18 | `/tmp` writable, `fcntl.flock` | **REQUIRED** | `/tmp/spine-shard-gate.lock` | Standard on Linux. Overridable via `SPINE_SHARD_LOCK` | Second sharded run refuses loudly naming the holder's pid | `statespec_shards.py:118, 308-345` |
| 19 | POSIX process groups (`start_new_session=True`, `os.killpg`) | **REQUIRED** | macOS | Linux — same semantics | Orphaned shard children on Ctrl-C | `statespec_shards.py:347-365, 402-418` |
| 20 | A writable working tree | **REQUIRED** | — | — | `land.sh` stages, commits, checks out a branch. `loop.sh` commits a checkpoint every iteration | `sed -n '258,262p' scripts/land.sh` |
| 21 | A TTY | **NOT required** | — | — | Nothing. `land.sh` and `loop.sh` are non-interactive; no `read`, no prompt. CI drives `run_evals.py` headless every landing | `grep -c "read -p\|read -r " scripts/land.sh loop.sh` → 0 |
| 22 | `AGENT_CMD` (agent CLI, headless) | **REQUIRED** by `loop.sh` only | Operator-supplied env var | Whatever agent CLI the container runs | `loop.sh:18` — `${AGENT_CMD:?Set AGENT_CMD to your agent CLI headless command}` | `sed -n '18p' loop.sh` |
| 23 | gstack at `~/.claude/skills/gstack/bin` | **REQUIRED by harness policy**, not by the loop | Global install on the laptop | `git clone --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack && ./setup --team` | `.claude/settings.json` PreToolUse hook on `Skill` emits `{"permissionDecision":"deny"}`. **Only blocks Skill calls** — Bash, Read, Edit are untouched, so `land.sh` and `loop.sh` still run | `cat .claude/hooks/check-gstack.sh`; `cat .claude/settings.json` |
| 24 | `SessionStart` hook `.claude/hooks/libration-initiate.sh` | Runs unconditionally | In-repo | Nothing extra | **Degrades correctly.** With no `~/Work/Libration Docs`, `$ROOT/3_Engineering.md` exists → TRAVELING mode: *"the law travels with this repo"*. Only the third branch (neither vault nor traveling pair) blocks, and it cannot fire here | `cat .claude/hooks/libration-initiate.sh` (lines 30-44); `ls 1_Vision.md 3_Engineering.md` |
| 25 | `~/Work/Libration Docs` (the vault) | **NOT required to run** | Sibling directory | Nothing | `evals/check_record.py:186-193` *deliberately never walks it* — vault cites are classed `VAULT_CITE`, not `MISSING_FILE`. `check_record` is not a gate row anyway | `grep -rn "check_record" evals/run_evals.py scripts/land.sh` → nothing |
| 26 | `~/Work/libration-campaign` | **NOT required** | Sibling scratch dir | Nothing | Doctrine says so and the tree confirms it: `evidence/` is **on main, 223 files**, `evidence/briefs/` 62 files, `evidence/NEXT_FREE.md` present | `git ls-tree -r --name-only main -- evidence/ \| wc -l` → `223` |
| 27 | `.env` (`FIREWORKS_API_KEY`) | **NOT required by the gate** | Gitignored file on the laptop | Only for paid mind-runs | Read solely by `evals/tranche/canary62.py:92`; the tranche is **not** a GATES row and runs are held on the founder's word (`evals/tranche/run62.sh:5-11`) | `grep -rn FIREWORKS_API_KEY evals packages --include="*.py"`; `git check-ignore -v .env` |
| 28 | macOS keychain / Docker Desktop VM / Homebrew paths / `~/.codex` / `~/.cursor` | **NOT required** | — | — | Only two macOS strings exist in the whole codebase and **both are inside `print()` advice text**, never executed: `db/apply_harness.py:204` (`pgrep -x 'Docker Desktop'`, `open -a`) and `tools/session.py:2163` (`open -a Docker`) | `grep -rn "open -a\|osascript\|launchctl\|pbcopy\|vm_stat\|sw_vers" packages evals db tools scripts crucible verifier infra loop.sh` |

---

## 2 · THE DATABASE — how Postgres actually arrives

`packages/spine/tests/db_util.py`, 82 lines, is the whole protocol. There is no
`docker-compose`, no fixture server, no testcontainers library.

```python
IMAGE     = "pgvector/pgvector:pg18"                       # :10
WORKER    = int(os.environ.get("SPINE_TEST_WORKER", "0"))  # :24
CONTAINER = "spine-intake-test-pg" + (f"-{WORKER}" if WORKER else "")  # :25
PORT      = 5501 + WORKER                                  # :26
MIGRATIONS = sorted((REPO/"db"/"migrations").glob("[0-9]*.sql"))       # :29
```

`start_db()` (:52-78) does exactly five things: `docker rm -f -v CONTAINER`;
`docker run -d --name CONTAINER -e POSTGRES_PASSWORD=test -p PORT:5432 IMAGE
-c max_connections=150` (timeout 600, sized for a cold image pull); poll
`docker exec … pg_isready` up to 60×1s; `sleep(2)`; then feed **every**
migration through `docker exec -i … psql -v ON_ERROR_STOP=1`.

**Measured, driven fresh (isolated container name, no shard sweep could touch it):**

```
$ python3 probe_pg.py <scratch clone>          # mirrors start_db() byte-for-byte
migrations: 123
TIME: container ready 1.4s | 123 migrations applied in 12.7s | total 14.1s
  IDLE (pre-migration):  114.5 MiB
  DURING migrations:     PEAK 219.4 MiB   mean 149.2 MiB
  SETTLED (post):        121.8 MiB
```

Sampling was ~2s effective (`docker stats --no-stream` costs ~1s itself), so the
219.4 MiB peak is a **floor on the true peak**, not a ceiling. Stated as
measured, not rounded up.

**One container per shard, at a time.** The name is keyed to the worker, and
`start_db()` opens with `docker rm -f`, so a shard never holds two. Six shards =
six containers.

**Measured, six concurrent, same protocol:**

```
$ python3 probe6.py <scratch clone>
6 containers × 123 migrations, all green
WALL: 17.9s (vs 14.1s solo — 27% slower, so it parallelises well)
POSTGRES FOOTPRINT: min 176 MiB · PEAK 793 MiB · mean 280 MiB
```

Worst case if the six peaks ever aligned: 6 × 219.4 = **1,316 MiB**. Measured
aggregate peak, peaks unaligned: **793 MiB**. Both numbers are well inside any
cloud container worth calling one.

**What `SPINE_TEST_WORKER` is for**, in the file's own words (`db_util.py:12-23`):
*"THE ONE-TEST-PROCESS LAW, KEPT BY GIVING EACH PROCESS ITS OWN DATABASE… A
worker index names a container and a port."* Worker **0** — an unset variable —
is the legacy identity (`spine-intake-test-pg`, port 5501), left free so a
hand-run `unittest discover` cannot collide with a shard run, which numbers
from 1.

**What breaks when two agents share a worker id:** `start_db()`'s unconditional
`docker rm -f -v` deletes the other agent's database mid-test. `evidence/NEXT_FREE.md`
states it plainly: *"two agents sharing an id destroy each other's database
mid-run."* The record carries the real incident —
`evals/statespec_shards.py:51-59`, **RECORD**: *"On 2026-08-11 a second worktree
sitting at the pre-lock commit ran ITS copy of this runner concurrently: its
`start_db()` removed this run's `spine-intake-test-pg-1` mid-test, shard 1 died
on a docker name conflict, and the gate read RED with three errors that were not
test failures."*

**The collision is a same-daemon problem.** Container names and `/tmp` locks are
scoped to one Docker daemon and one filesystem. **Two agents in two separate
cloud containers, each with its own daemon, cannot collide at all** — the entire
worker-id ledger becomes unnecessary the moment agents stop sharing a machine.
It becomes necessary again if they share a mounted docker socket.

**Leak note.** `sweep()` (`statespec_shards.py:367-400`) exists because the suite
has more `start_db()` sites than `stop_db()` ones. Measured today:
`grep -c` over `packages/spine/tests/test*.py` → **113 `start_db()`** and
**59 `stop_db()`** occurrences. The docstring says 64/29 and 88 migrations —
those are stale; it is 113/59 and 123 migrations now.

---

## 3 · MEMORY AND SHARD WIDTH — which half is the code, which is the machine

### The formula, read from the source and driven

`evals/statespec_shards.py:443-446`:

```python
requested = os.environ.get("SPINE_SHARDS")
n = int(requested) if requested else min(6, (os.cpu_count() or 3) - 2)
n = max(1, min(n, len(modules), MAX_SHARDS))     # MAX_SHARDS = 16
```

Driven against the real `discover()` in a scratch root:

```
$ SPINE_TESTS_ROOT=<scratch> python3 -c "import statespec_shards as s; ..."
modules discovered: 116     cpu_count here: 10     MAX_SHARDS: 16
  cpus= 2 -> 1       cpus= 4 -> 2       cpus=16 -> 6
  cpus= 3 -> 1       cpus= 8 -> 6       cpus=32 -> 6
```

**The verdict on "code vs machine":**

- **PROPERTY OF THE CODE** — the formula `min(6, cpus-2)`, the hard ceiling
  `MAX_SHARDS = 16`, the clamp to `len(modules)`, the 1800s per-row timeout at
  `evals/run_evals.py:267`, and the flock. None of these move with the host.
- **PROPERTY OF THE MACHINE** — `os.cpu_count()`, and only that. It is the single
  input the formula reads from the world.
- **PROPERTY OF NEITHER — an explicit operator choice** — CI's `SPINE_SHARDS: 6`.
  It is an env override that *decouples* width from `cpu_count`, and it is only
  safe there because each of the six legs is a **separate `ubuntu-latest` runner
  running exactly one slice** via `SPINE_SHARD_INDEX`. One runner, one container.
- **PROPERTY OF THE MOMENT** — the OOM. Not of the code, and not even durably of
  the machine.

### The OOM, and why it is not what the shorthand says

**RECORD**, `evidence/captures/README-the-seventh-kill.md:9-10`: *"The evidence
landing's fifth gate attempt died at 573 capture lines… **The operating system
killed the shell for low memory.**"* Probe at the time: *"free memory / swap |
**66 MB / 0.00 MB**"*, *"largest consumer | Docker's virtual machine, **2.4 GB**"*.

**That diagnosis was then corrected twice by the campaign's own next pass.**
**RECORD**, `evidence/makers/COORD-CURE_ROUND_5_2026-09-06.md:517-530`:

> *"1. **A 4x arithmetic error.** Apple Silicon uses **16,384-byte** pages; I
> computed every memory figure with 4,096… Real reclaimable memory was 3.7 GB,
> not the 0.97 GB I reported. 2. **Wrong culprit.** I blamed Docker reserving
> 7.7 GB of 16 GB… Measured: **all Docker processes hold 0.44 GB resident**; the
> 8 GB `MemTotal` is a *lazy ceiling*… Lowering it would have freed nothing.
> [3.] The real cause was the oracle's own fan-out: `min(6, cpus - 2)` gives 6
> shards on this 10-core machine… Onto a machine already compressing 6 GB, that
> tripped the harness watchdog."*

My own fresh measurement agrees with the corrected reading and puts a number on
it: six containers cost **793 MiB measured / 1,316 MiB worst-case**, against a
host that today shows only **3.71 GB** free+inactive+purgeable and **6.67 GB
compressed**. Six shards is affordable on any machine with ~2 GiB genuinely free;
it is unaffordable on a laptop already running a swarm of agents. **A cloud
container sized ≥4 GB RAM has no memory problem here at all.**

### The real cloud hazard is the CLOCK, not the memory

**DERIVED** from measured inputs (113 `start_db()` sites × 14.1s measured setup):

| `SPINE_SHARDS` | container-setup floor | vs the 1800s cap at `run_evals.py:267` |
|---|---|---|
| 1 | **1,593 s (26.6 min)** | 207 s of headroom for 2,122 assertions |
| 2 | 797 s (13.3 min) | comfortable |
| 4 | 398 s (6.6 min) | comfortable |
| 6 | 266 s (4.4 min) | comfortable |

**The model is validated by the record at both ends.**
- N=2: derived floor 797 s. **RECORD**,
  `evidence/makers/COORD-RED_arch_gate_2026-09-06.md:14-17`: *"statespec-shards:
  RED ❌ · 116 modules · 2116 tests · 2 shards · wall 934.9s"* → 797 s of setup +
  ~138 s of assertions.
- N=1: derived floor 1,593 s. **RECORD**,
  `evals/records/door-the-unicode-pin-cure-2026-08-30.md:528`: *"Ran 1898 tests in
  1865.884s / OK"* on a single worker → 1,593 s of setup + ~273 s of assertions.
- N=1 outcome, measured: **RECORD**, `COORD-RED_arch_gate_2026-09-06.md:109-111`:
  *"It went RED again — `✗ TIMEOUT`… the serial shard run exceeded thirty minutes."*
- The same collapse already happened on a cloud runner: **RECORD**,
  `3_Engineering.md:1321-1322`: *"a small runner collapsed the suite to ONE
  shard: 1544s against the ruled 1800s cap, and v1.21's added tests pushed it over
  — `spine-statespec: ✗ TIMEOUT`."*

**So: a cloud container with ≤3 vCPUs silently computes `SPINE_SHARDS = 1` and
the oracle times out at 1800 s. Nothing warns.** The refusals in
`statespec_shards.py` cover an out-of-range `SPINE_SHARD_INDEX` and a partition
that is not the suite; they do **not** cover "this width cannot finish in time".

The campaign's own measured width table, **RECORD**,
`COORD-RED_arch_gate_2026-09-06.md:120-124`:

```
| shards      | wall   | outcome                                   | containers      |
| 6 (default) | ~fast  | killed for memory — landing A, twice      | ~1 GiB postgres |
| 2           | 935s   | completed; 3 gaierror once; GREEN twice   | ~360 MiB        |
| 1           | >1800s | TIMEOUT                                   | one container   |
```

### How many tests, measured today

```
$ ls packages/spine/tests/test*.py | wc -l                          → 116 modules
$ grep -rhoE "^\s+def test_[a-zA-Z0-9_]+" .../test*.py | wc -l      → 2122 methods
$ grep -rl db_util .../test*.py | wc -l                             →  97 import db_util
$ modules with >=1 start_db()                                       →  93
$ ls db/migrations/[0-9]*.sql | wc -l                               → 123 migrations (790,335 B)
```

One real db-backed module, driven end to end on an isolated worker:

```
$ SPINE_TEST_WORKER=941 /usr/bin/time -l python3.14 -m unittest packages.spine.tests.test_correction
Ran 7 tests in 14.933s — OK
15.31 real · maximum resident set size 54,067,200 (54.1 MB)
```

The Python side is **~54 MB**. All the weight is the container. Per shard:
≈ 220 MiB (postgres peak) + ≈ 54 MB (python) ≈ **275 MiB**.

---

## 4 · PYTHON AND TOOLCHAIN VERSIONS

| Where | Pin | Driven |
|---|---|---|
| `.github/workflows/ai-code-gates.yml:41` | `python-version: "3.12"` | reads 3.12.14 on the runner |
| **Local gate** (`land.sh:375` → `python3`) | **whatever `python3` resolves to** — here **3.14.3** | `python3 -V` → `Python 3.14.3` |
| `packages/spine/pyproject.toml:8` | `requires-python = ">=3.12"` (a floor, not a pin) | `cat` |
| `Dockerfile:58` | `FROM python:3.14-slim` | `cat` |
| `Dockerfile:34` | `FROM node:26-slim` (build stage) | `cat` |
| `ai-code-gates.yml:117` | `node-version: "22"` | `cat` |
| `/usr/bin/python3` (system) | 3.9.6 — **not** what PATH resolves to | `/usr/bin/python3 -V` |

**Three interpreters in one system, and they disagree.** `land.sh:436-439` says
so out loud: *"This gate ran $(python3 -V); `ai-code-gates.yml` pins
python-version 3.12, and a stdlib that moves between them — `unicodedata`'s
table did, on 2026-08-30 — reds there and is silent here."*

**Driven, the divergence itself:**

```
$ python3.14 -c "import unicodedata; print(unicodedata.unidata_version)"  → 16.0.0
$ python3.12 -c "import unicodedata; print(unicodedata.unidata_version)"  → 15.0.0
$ /usr/bin/python3 -c "..."                                               → 13.0.0
```

**The known instance in this repo's records**, `evals/records/door-the-unicode-pin-cure-2026-08-30.md`:
- :1-8 — *"Cured after PR #71 landed green on the local gate (3.14.3 / unidata
  16.0.0) and came back RED on CI (`shard 3 of 6`, `Ran 381 tests`, `FAILED
  (failures=6, errors=16)`) at the pinned 3.12."*
- :248-253 — `15.0.0 alpha=136104  16.0.0 alpha=141028  delta=4924`, all 4,924
  previously *unassigned*.
- :463-517 — the door's *"FINDING THAT OUTRANKS THE FINDINGS"*: the same table is
  read live in production by `packages/spine/intake/damper.py::_script_evidence`,
  where **744 of 744** classified code points flip verdict between the tables.
- The follow-up round, `door-the-unicode-table-round-2026-08-30.md:56-92`, found a
  **fourth** leg (`tripwire.py`'s `\b`) where the direction **reverses** — the
  shipping 3.14 interpreter misses a tripwire hit that CI's 3.12 catches. Both
  door rounds returned **REFUSE**. :842-898 states the sweep method itself was
  incomplete: *"the next sweep must enumerate the PREDICATES, not the CALLS."*
  No later record closing this was found.

**Counter-measurement, so the risk is not overstated.** The canon-pins gate is
version-stable:

```
$ python3.14 evals/check_pins.py  → exit 0, 0.05s
$ python3.12 evals/check_pins.py  → exit 0, 0.02s
$ diff <outputs>                  → IDENTICAL
```

**For a cloud container the implication is a choice, not a blocker:** run 3.12
and you match CI exactly and lose the local/CI second witness; run 3.14 and you
reproduce today's laptop, including the open Unicode exposure. Either is
buildable. Neither is currently decided by anything in the repo — `land.sh` just
takes whatever `python3` resolves to.

---

## 5 · THE GATE ITSELF (`scripts/land.sh`, 451 lines)

**Order of operations** (`land.sh:48-49`): *"Derive → stage → BIND → NAME THE
BRANCH → verify → BIND again → commit → push → open the pull request → STOP."*

**What it needs beyond the repo:**

| Need | Where | Detail |
|---|---|---|
| A message file argv[1] | :174-177 | refuses without it |
| A writable tree + index | :259-260, :363, :396-407 | stages, `write-tree`, `checkout -b`, `commit` |
| `gh` on PATH **and authenticated** | :337 | checked *before* the gate — deliberately |
| Network to `origin` | :340-345 | `git fetch -q origin main`, `git ls-remote --heads` |
| node + npm + `web/node_modules` | :373-374 | `npm --prefix web test`, `run build` |
| `python3` + docker daemon + deps | :375 | `python3 evals/run_evals.py` |
| A TTY | — | **no** |

**Refusal conditions, enumerated from the source:**

1. `FOUNDER_HELD` contains a glob character (`*`, `?`, `[`, `:(`) — :229-233.
2. `FOUNDER_HELD` names a path the tree does not carry as dirty — :251-254.
3. Every dirty path is held → nothing to land — :256.
4. **The binding, asked twice** (:301 before verification, :392 after): residue ≠
   declared held, either direction — :278-298.
5. The message's first line slugifies to nothing — :320-323.
6. The derived branch equals `main` — :324-327.
7. A local branch of that name exists — :328-333.
8. `gh` not on PATH — :337.
9. `origin` already carries that branch — :341-345.
10. Web tests red / web build red / oracle red — :373-375.
11. **The index moved during verification** (`TREE_BEFORE != TREE_AFTER`) — :379-383.
12. `HEAD` is not on the derived branch after checkout — :403-406.
13. `gh pr create` fails (branch pushed, PR not opened) — :425-428.

Warning-not-refusal: branch not current with `origin/main` (:349-359) — reported
twice, never repaired.

**`LAND_VERIFY`** (:365-376, :410-413) replaces all three verification commands
with one shell command and **disables every remote act**. It exists so the
witness in `test_landing_control.py` can drive the script without a container
farm. It is announced in a banner on every run that uses it.

**Wall clock, from the record.**
- **MEASURED, one traced run:** `evidence/captures/README-captures.md:29` — *"That
  run finished GREEN in 640 seconds and opened PR #114."* Corroborated at
  `evidence/doors/banner-door-arch-round4.md:144`.
- **ASSERTED and explicitly not re-derivable:** the *"528–704 seconds"* range at
  `README-captures.md:22-23` is downgraded by the same door at
  `evidence/captures/README.md:114-116` — *"cannot be re-derived from these files:
  no capture records a wall-clock total for its run."*
- **MEASURED, the killed-gate boundary:** `README-captures.md:20-21` — *"Every kill
  stops in the same place: 409–411 lines… 28–31 seconds in, no verdict, files left
  STAGED, no branch and no PR."*
- **Capture ledger:** `evidence/captures/README.md:74-77` — *"**35 GREEN, 1 RED, 6
  killed.**"* The single RED was environmental: Docker Desktop was down
  (`land-capture-letter-records.txt:438`).

**Measured fresh, the web leg** (scratch clone):

```
$ npm ci        →  2.31 s   (WARM npm cache — a cold container pays the tarball download; 142 MB on disk)
$ npx vitest run → 25.18 s  →  Test Files 10 passed · Tests 257 passed
$ npm run build →  2.73 s   →  dist 337.37 kB js / 15.28 kB css
```

The web leg of the local gate is **≈28 s**. Note the CI comment at
`ai-code-gates.yml:99-102` says *"226 tests across 9 files, 24.3s"* — measured
today it is **257 across 10**. That comment is stale.

---

## 6 · THE WORKER-ID LEDGER

`evidence/NEXT_FREE.md`, 1,146 bytes, on `main`. Its whole content is a list and
a re-derivation command.

**Allocation:** by hand, by whoever writes a brief. *"Update this file whenever
you spend one, in the same edit that writes the brief."*

**Enforcement: none, mechanically.** The only machine-level guards are
(a) `statespec_shards.py`'s flock, which the file's own docstring at :50-59 says
*"guards this runner against ITSELF; it is not a machine-wide mutex on the
container names"*, and (b) the disclosed residual that a hand-run
`SPINE_TEST_WORKER=N` sits outside that lock by convention.

**Driven, both drivers:**

```
$ grep -rho 'SPINE_TEST_WORKER[= ]*[0-9]*' ~/Work/libration-campaign/briefs/ | grep -o '[0-9]\{3\}' | sort -un
257 259 260 263 264 265              ← the file's own command (laptop-only path)

$ grep -rho 'SPINE_TEST_WORKER[= ]*[0-9]*' evidence/briefs/ | grep -o '[0-9]\{3\}' | sort -un
257 259 260 263 264 265              ← the same command over the REPO's own briefs
```

**They agree exactly.** The ledger's substrate is fully inside the repo since
ruling 3 of 2026-09-05 (`git ls-tree -r --name-only main -- evidence/briefs/ | wc -l`
→ **62**). Only the *command printed in the file* hardcodes
`/Users/deepankerseth/Work/libration-campaign/briefs/`, which is a path
`exchange/THE_HANDOFF.md:1665-1668` itself declares optional: *"Its absence is
never a failure and nothing may depend on it. If you are on another machine, you
are not missing anything."*

**Would two cloud agents collide?**
- **Sharing one docker daemon** (mounted socket, or two agents in one container):
  **yes.** Both read "266 is next free" from the same tip and both take 266.
  The flock is only a partial guard here, and precisely so: two *runner-driven*
  sharded runs — even from two different clones — do collide on the default
  `/tmp/spine-shard-gate.lock` and the second refuses loudly. What it does **not**
  bind is a hand-run `SPINE_TEST_WORKER=N python3 -m unittest …`, which the
  docstring at `:50-59` names as a disclosed residual: *"nothing stops two
  hand-runs from choosing the same N and destroying each other."* An agent doing
  door-lens work by hand is exactly that shape.
- **Each in its own container with its own daemon:** **no, structurally.**
  Container names, ports and `/tmp` are per-daemon and per-filesystem. The whole
  hazard is a shared-machine hazard.

---

## 7 · ANYTHING ELSE A FRESH LINUX CONTAINER WOULD NOT HAVE

**Clone weight, measured:**

```
$ git clone --no-hardlinks <repo> scratch
$ du -sh scratch scratch/.git         → 231M total, 208M in .git
$ git ls-files | wc -l                → 937 tracked files
worktree without .git                 → 23 MB
```

A `--depth 1` clone from GitHub is ~23 MB; full history is 208 MB.

**In-repo agent-harness furniture** (present, harmless, listed for completeness):
`.claude/settings.json` + 2 hooks, `.cursor/rules/`, `.devin/rules/`,
`.windsurf/rules/`, `.gstack/` (daemon logs), `session/harness/` (9 adapters).

**Two standing witnesses already enforce machine-independence** — this is the
strongest single portability signal in the repo, and both are inside the gate:

- `packages/spine/tests/test_session_tool.py:1668-1704`,
  `TestNothingDependsOnThisMachine`: regex `/(?:Users|home)/[A-Za-z0-9_.-]+/`
  over **every** `.py` under `tools/` and `packages/spine/tests/`. Its own
  docstring names the incident: *"This was covenantal until CI refused PR #131: a
  case guarded by `os.path.isdir("/Users/<someone>/Work/...")` skipped on the
  runner and ran here, so eight green gates never saw it."*
- `packages/spine/tests/test_suite_integrity.py:225-268`: refuses `__unittest_skip__`
  on any collected object — `@skip`, `@skipIf`, `@skipUnless`, class or method —
  **and** `@expectedFailure`. *"If a skip is ever genuinely right, that is a
  founder decision — a recorded amendment, not a decorator."*

Consequence: **the suite has no environment-conditional skips.** Anything a
container lacks turns RED, loudly. Driven: only 13 skip-related tokens exist in
the whole tests tree and every one is inside the guards' own prose or a detector.

**The one doctrinal line about cloud agents is now stale on its own terms.**
`session/harness/copilot.md:63-64`: *"**Do not delegate campaign work to a cloud
agent**: it cannot see `evidence/` on this machine and cannot hold the ceremony."*
The first half is cured by the tree — `evidence/` is on `main`, 223 files, driven
above. The second half (ceremony) is not a RUN question and belongs to a sibling
inventory.

**`evidence/briefs/free-tree-window-*.sh` carry BSD-only `sed -i ''`** — 4 files
of 11. `grep -rl "sed -i ''" --include="*.sh" .` → `free-tree-window-arc5.sh`,
`-4a.sh`, `-arc5b.sh`, `-3b.sh`. GNU sed reads `''` as the script and fails.
These are per-landing helper scripts, not gate machinery.

**`deploy-gate-a.yml` costs nothing:** `on: workflow_dispatch: {} # ONLY. Never on
push.` — and `gh run list --workflow=deploy-gate-a.yml` returns `[]`. It has never
run.

---

## 8 · PORTABLE AS-IS

Works unchanged in a Linux container, no edit to any file:

1. **`loop.sh`** — pure POSIX/bash, one binary check (`git`), `awk` extraction of
   the per-loop instruction, `git add/commit`, `$AGENT_CMD`, `$SUCCESS_CMD`.
2. **`scripts/land.sh`** — written bash-3.2-safe on purpose (`:216`), `LC_ALL=C`
   on every `tr` (`:313-315`), NUL-delimited status parsing, `:(literal)`
   pathspecs. Nothing BSD-only. It needs `gh`+auth+network, but that is
   provisioning, not portability.
3. **`evals/run_evals.py`**, **`evals/check_pins.py`**, **`evals/statespec_shards.py`**,
   **`db/apply_harness.py`**, **`packages/spine/tests/db_util.py`** — stdlib only
   plus `subprocess`. `fcntl.flock`, `start_new_session`, `os.killpg`,
   `os.cpu_count` are all Linux-native.
4. **`packages/spine/proof/tsa.py`** — the Homebrew path is a *preference* with a
   `shutil.which` fallback, and the CA-bundle list already carries the Debian and
   RHEL paths (`:52-58`). This was already fixed for CI.
5. **`infra/migrate.sh:57-60`** — already portable: *"linux: sha256sum; mac:
   shasum -a 256"*.
6. **`.claude/hooks/libration-initiate.sh`** — falls back to TRAVELING mode using
   `./1_Vision.md` + `./3_Engineering.md`, both in-repo.
7. **The Postgres protocol** — `pgvector/pgvector:pg18` publishes linux/amd64 and
   linux/arm64; ports, names and migrations are daemon-relative.
8. **The whole test suite's machine-independence** — enforced, not hoped for, by
   the two witnesses in §7.

## 9 · PORTABLE WITH A NAMED CHANGE

Each item names the exact change. None is a redesign.

| # | Item | The named change |
|---|------|------------------|
| 1 | **Python deps** | Run the line already in `ai-code-gates.yml:47-51`: `pip install "psycopg[binary]==3.3.4" "fastapi==0.141.1" "uvicorn==0.52.0" "procrastinate==3.9.0" "httpx==0.28.1"`. No new file needed. |
| 2 | **`web/node_modules`** | `npm ci --prefix web` once at container build (~142 MB). |
| 3 | **`gh` authentication** | Set `GH_TOKEN` in the container env, or `gh auth login --with-token`. The keychain does not travel. Scopes needed: `repo`, `workflow`, `read:org`. |
| 4 | **Git push credentials** | Same token via `GIT_ASKPASS`/`credential.helper store`, or let `gh auth setup-git` do it. Remote is HTTPS, so no SSH key. |
| 5 | **`shasum`** | `apt-get install -y perl` (or add a `sha256sum` fallback to `crucible/boot.sh:434,469,487` and `test_crucible_boot.py:45`, exactly as `infra/migrate.sh:59-60` already does). Perl is the one-line version. |
| 6 | **Shard width** | **Size the container ≥8 vCPU** so `min(6, cpus-2)` yields 6, or set `SPINE_SHARDS` explicitly. Do **not** leave it to default on a 2–4 vCPU box: at width 1 the derived floor is 1,593 s against an 1,800 s cap. |
| 7 | **Interpreter choice** | Decide, once, whether the container runs 3.12 (matches CI, loses the second witness) or 3.14 (matches the laptop and the Dockerfile). Today `land.sh` silently takes whatever `python3` resolves to. Pin it in the image. |
| 8 | **`evidence/NEXT_FREE.md`'s driver** | Repoint the command from `/Users/deepankerseth/Work/libration-campaign/briefs/` to the in-repo `evidence/briefs/`. **Driven above: both return the identical set.** One-line edit; the ledger becomes machine-independent. |
| 9 | **`sed -i ''` in 4 brief scripts** | `sed -i.bak` (portable both ways) or `sed -i` (GNU). Only `evidence/briefs/free-tree-window-{3b,4a,arc5,arc5b}.sh`. |
| 10 | **gstack** | `git clone --depth 1 https://github.com/garrytan/gstack.git ~/.claude/skills/gstack && ./setup --team` in the image, per `CLAUDE.md:258-259`. Without it only *Skill* calls are denied; Bash/Read/Edit and therefore the gate are unaffected. |
| 11 | **Image pre-pull** | `docker pull pgvector/pgvector:pg18` at image build, so the first shard does not pay ~157 MB inside the 600 s `start_db()` budget. |
| 12 | **Concurrency guard for shared daemons** | If more than one agent shares a docker socket, give each its own `SPINE_TEST_WORKER` band and its own `SPINE_SHARD_LOCK`. If each agent gets its own daemon, this need vanishes. |

## 10 · NOT PORTABLE

**Exactly one item, and it is UNBUILT rather than a hard limit:**

1. **A Docker daemon inside/reachable from the agent container.**
   `db_util.start_db()` shells out to the `docker` CLI 4 times per database, and
   `db/apply_harness.py` does the same. 93 of 116 test modules and one of the
   three GATES rows depend on it. Measured failure without it:
   `FileNotFoundError: 'docker'` in `setUpClass`, `Ran 0 tests / FAILED (errors=1)`.
   **Why unbuilt, not hard:** this is ordinary provisioning — Docker-in-Docker
   (`--privileged`), a mounted `/var/run/docker.sock`, or a remote `DOCKER_HOST`.
   GitHub's `ubuntu-latest` already does it, twelve times a landing, and has for
   the whole campaign. Nothing in the code assumes a *local* daemon: it assumes a
   *reachable* one, and reaches it only through the CLI. **No code change is
   required — only a container that has a daemon.**

**Hard limits found: ZERO.** Nothing in the RUN path requires macOS, Apple
Silicon, Docker Desktop's VM, the keychain, Homebrew, `~/Work`, `~/.codex`,
`~/.cursor`, or a TTY. The two macOS strings in the tree are inside `print()`
advice and never execute.

**Two candidates I checked and cleared:**
- *The vault* (`~/Work/Libration Docs`) — `check_record.py:186-193` deliberately
  never walks it; the SessionStart hook has a TRAVELING branch that uses in-repo
  files.
- *`~/Work/libration-campaign`* — the tree confirms `evidence/` landed on `main`
  (223 files), and `THE_HANDOFF.md:1665-1668` declares the scratch dir optional.

---

## 11 · THE RECURRING COST

### Per landing, CI — MEASURED TODAY via `gh`

```
$ gh run list --workflow=ai-code-gates.yml --limit 15 --json ...
15 most recent completed runs:  min 10.0 · median 12.4 · max 12.8 minutes wall

$ gh api repos/librationhq/platform/actions/runs/34059563954/jobs
   1.45 min  console witnesses (vitest)
   7.68 min  shard 1 of 6
  11.45 min  shard 2 of 6
  12.07 min  shard 3 of 6
   9.07 min  shard 4 of 6
   8.05 min  shard 5 of 6
   8.12 min  shard 6 of 6
   0.07 min  success-condition (the oracle)
      —      AI code review (advisory) — skipped
```

- **Wall clock: ~12.6 min**, bounded by the slowest shard.
- **Raw job time: 57.9 min.**
- **Billed Actions minutes: ~64/landing** (ubuntu 1×, GitHub rounds each job up
  to the whole minute — 8 billed jobs).
- Cross-check against the record: `evidence/captures/ci-watch-115.txt` (PR #115)
  shows shards 7m28s–9m50s and vitest 1m32s. Today's numbers are ~20% higher —
  the suite has grown.
- The *"9–32 minutes"* at `scripts/land.sh:118` is **ASSERTED**; the subagent
  searched and found no per-run data behind either endpoint. Today's 15-run
  spread is **10.0–12.8 min**.
- Each shard job runs the **whole** oracle, not a slice of it — canon-pins,
  db-apply and the four gate-checks run six times per landing. That is deliberate
  and stated at `ai-code-gates.yml:24-33`.

### Per landing, the local gate

- **MEASURED, one traced run: 640 s** (`evidence/captures/README-captures.md:29`).
- Composition, driven fresh: web leg **28 s** (vitest 25.2 s + build 2.7 s);
  canon-pins **0.05 s**; the rest is `spine-statespec` + `db-apply` + 4
  gate-checks. At width 6 the statespec floor is **266 s**; at width 2,
  **RECORD** measures the whole row at **934.9 s**.
- **The 528–704 s range is ASSERTED and expressly non-re-derivable**
  (`evidence/captures/README.md:114-116`). Do not carry it forward as measured.
- A killed gate costs **28–31 s** and leaves files staged, no branch, no PR
  (`README-captures.md:20-21`).

### Per shard, container memory

| Quantity | Measured | Command |
|---|---|---|
| One container, idle | **114.5 MiB** | `probe_pg.py` |
| One container, peak during 123 migrations | **219.4 MiB** (≥, sampling-limited) | `probe_pg.py` |
| One container, settled | **121.8 MiB** | `probe_pg.py` |
| Six concurrent, aggregate peak | **793 MiB** | `probe6.py` |
| Six concurrent, worst case if peaks aligned | 1,316 MiB (DERIVED) | 6 × 219.4 |
| Python shard process, max RSS | **54.1 MB** | `/usr/bin/time -l` |
| **Per shard, total** | **≈275 MiB** | derived from the two above |

`statespec_shards.py:40-47` records the 2026-08-11 figures — *"idles around 38
MiB, settles near 80 MiB… PEAKS at ~179 MiB"* with 88 migrations. At 123
migrations today those are **114.5 / 121.8 / 219.4**. The docstring is stale in
the direction of understating.

### Per shard, wall clock

| Quantity | Measured |
|---|---|
| `start_db()` — container ready | **1.4 s** |
| `start_db()` — 123 migrations applied | **12.7 s** |
| `start_db()` total | **14.1 s** |
| Six concurrent `start_db()` | **17.9 s** (only 27% over solo) |
| `start_db()` static call sites in `test*.py` | **113** |
| Container-setup floor, whole suite | **1,593 s ÷ N** (DERIVED, validated at N=1 and N=2 against the record) |

### Other recurring costs

| Item | Cost | Measured |
|---|---|---|
| Clone, full history | 208 MB `.git` + 23 MB worktree | `du -sh` |
| Clone, `--depth 1` | ~23 MB | worktree measured |
| `npm ci` | 142 MB on disk; **2.31 s warm-cache** — a cold container pays the tarball download, which I did **not** measure and will not estimate | `du -sh node_modules`; `/usr/bin/time -p npm ci` |
| Image pull | 156,792,102 B, once per container image | `docker image inspect` |
| Anonymous volumes | `-v` is on both removal paths (`db_util.py:49`, `statespec_shards.py:394-399`). **RECORD**, `db_util.py:39-48`: without it this machine once carried *"3,649 orphaned volumes, 164.7 GB"* | `sed -n '39,49p' packages/spine/tests/db_util.py` |
| `deploy-gate-a.yml` | **zero** — dispatch-only, never run | `gh run list --workflow=deploy-gate-a.yml` → `[]` |

---

## 12 · MEASUREMENT HYGIENE — what I did not measure, and did not estimate

- **A cold `npm ci`.** Mine ran against a warm npm cache (2.31 s). I am not
  guessing the cold number.
- **A cold `docker pull` on a metered link.** I have the image size
  (156,792,102 B) but not a transfer time.
- **A full local gate wall-clock at any shard width.** Running it was out of
  scope by instruction. The 640 s figure is the record's, cited as such.
- **Anything on linux/amd64.** Every drive above is arm64 macOS. The image
  publishes amd64; I did not verify migration timing there. **Expect the derived
  1,593 s floor to move on different hardware — it is 113 × a measured 14.1 s,
  and 14.1 s is an M1-class number.**
- **The true container memory peak.** `docker stats --no-stream` costs ~1 s, so
  my sampling was ~2 s. 219.4 MiB is a floor on the peak.
- **Whether the suite passes under 3.12.** No deps are installed for 3.12 on this
  laptop (measured), so I could not run it. The Unicode records say it does not,
  in at least four places, and that two door rounds refused the cure.

---

## 13 · THE SINGLE BIGGEST RUN OBSTACLE

Not memory, and not macOS. It is that **`SPINE_SHARDS` defaults to
`min(6, cpu_count() - 2)`, so a small cloud container silently computes a
partition of 1 or 2 and the oracle runs into `run_evals.py`'s 1800 s timeout** —
derived floor 1,593 s of container setup alone at width 1, against 1,800 s, with
2,122 assertions still to run. The same collapse has already happened once on a
cloud runner (`3_Engineering.md:1321-1322`, `1544s against the ruled 1800s cap`,
`spine-statespec: ✗ TIMEOUT`) and once locally (`COORD-RED_arch_gate_2026-09-06.md:109-111`).
It is cured by one env var and an adequately-sized container — but nothing in the
code warns, and the failure reads as a timeout rather than as a misconfiguration.

---

*Driven 2026-09-08 against `main` @ `3bf4f8a`. Scratch clone at
`$HOME/.claude/jobs/b731f75e/tmp/platform-scratch`; probe scripts at
`$HOME/.claude/jobs/b731f75e/tmp/probe_pg.py` and `probe6.py`. All probe
containers removed (`cloud-inventory-probe-pg`, `cloud-probe6-pg-1..6`,
`spine-intake-test-pg-941`). The subject repository was not modified: no edit, no
commit, no gate run, no merge.*
