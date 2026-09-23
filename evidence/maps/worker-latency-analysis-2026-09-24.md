# Worker latency analysis — where the source11 whole-pass 21.68 s goes, and whether source12 can clear 10 s

*Report-only investigation, 2026-09-24. Author: a delegated claude-fable investigator
that made none of the code, instruments or evidence it analyses. Writes this one
file and nothing else. Every number below is recomputed from the saved JSON
records by stdlib scripts; every OUTCOME/README/REVIEW sentence is treated as a
claim, never as an anchor.*

- **Repo tip at start:** `1779ec0e` (`git rev-parse --short HEAD`, verified before any reading).
- **Worktree:** `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/new-session-10d07a`
- **Evidence root:** `exchange/inference-whole-pass-2026-09-23/monitoring-wait-source11-v1/`
  (`OUTCOME-run01.md`, `README.md`, `SELECTION*.json`, `PREPARATION.json`,
  `run01/{parent-results.json,child-results.json,tests.txt,child-terminal.txt}`).
- **Method:** stdlib python/shell only (json, hashlib, re, collections, statistics).
  No product/candidate module imported or run; no test, instrument, docker, psql or
  network. Walls honoured: nothing under `sheets/`, `exchange/founder-lane/`,
  `exchange/sealed-lane/`, any `*DOSSIER*`, `crucible/ANSWERS*`, any `.env`, the
  campaign build tree, the vault, or `~/.codex/` was opened.
- **Question:** the failing method
  `WholePassContracts.test_worker_commits_capture_before_provider_and_drafts_exactly_once`
  keeps an unchanged 10 s wait; the pipeline span measured 21.676665 s wall with
  0.310655 s calling-thread CPU. Where does the wall go, and can source12
  (composing the two live dispatch phases) plausibly bring the method under 10 s?

**Hedge convention.** "consistent with" means the saved records do not contradict
it; "established" means the saved records show it directly; "caused by" is never
used unless a record names the cause. Every count carries its definition and, where
it has parts, its split.

**Findings are appended below in the order they were made** (the investigator may be
stopped mid-turn; a partial file is still an honest file). The accounting section at
the end lists what could not be determined and anything corrected along the way.

---

## 0. What the saved records are, and what I recomputed

`run01/child-results.json` (SHA-256 `08da1c0a…051bd9`, 1,972,151 bytes) carries two
record sets I used. Hashes of all four `run01/` files match the OUTCOME's table
(recomputed with `shasum -a 256`).

- **`worker_path_diagnostic`**: 974 records, 487 `call` + 487 `return`, on 6 threads,
  over 17 function identities. Each record carries `at` (monotonic seconds),
  `thread_cpu` (that thread's CPU clock), `thread`, and per-function fields
  (`stage`, `operation`, `backend_pid`, `caller`, `step`, `steps`, `stages`,
  `returned_bool`, …). I paired them LIFO per thread into 487 inclusive spans with
  no mismatch and no unreturned call (the pairing script asserts both). All times
  below are relative to **T0 = the `run_pipeline` call, monotonic 878096.268366**.
- **`postgres_wait_observer.samples`**: 281 windows (each with `before`/`after`
  monotonic stamps and its own `query_wall_seconds`), 3,162 backend rows in all.
  A row carries `pid`, `state`, `wait_event_type`/`wait_event`, `blocking_pids`,
  `backend_start/xact_start/query_start/state_change` epochs. **No query text and no
  lock tags.** The sampler window is **−3.913 s .. +14.211 s** relative to T0; the
  pipeline ended at **+21.677 s**, so rounds 2's tail and all of round 3 after
  +14.21 s are unsampled.
- Definitions used throughout: a **unit** is one owned transaction on one backend
  (`_Flight._owned` on a worker thread, or a `_persistence_unit` / pre-dispatch
  owner elsewhere); a **fence entry** is one `appeal_security_fence._enter` span;
  a **command** is one client→server round trip (an `execute()`, or a
  `BEGIN`/`COMMIT`/`SAVEPOINT`/`RELEASE` psycopg issues as its own statement).

## 1. The critical path: where 21.676665 s goes

### 1a. Pipeline-thread segments (thread ⟨A⟩), gaps included — sums to the span

| Segment | Start | End | Wall (s) | Thread CPU (s) |
|---|---:|---:|---:|---:|
| `run_pipeline` head (before `_run_captured_pass`) | 0.000 | 0.030 | 0.030 | — |
| `_start_pass` (1 persistence unit, 3 fences) | 0.030 | 0.453 | 0.422 | 0.019 |
| gap | | | 0.014 | |
| **Round 1** `['u1']` | 0.466 | 3.997 | **3.530** | 0.047 |
| gap + 3 pass-level fence entries (u5 structural seal etc.) | 3.997 | 4.464 | 0.468 | ≈0.004 |
| **Round 2** `['u2','u3','u4','u5']` (u5 never dispatched: structural, test line 688) | 4.464 | 13.215 | **8.751** | 0.104 |
| **Round 3** `['u6','u7','u8']` | 13.215 | 21.233 | **8.018** | 0.099 |
| `_seal_pipeline` (1 persistence unit, 3 fences) | 21.233 | 21.668 | 0.435 | 0.019 |
| tail | 21.668 | 21.677 | 0.009 | |
| **Total** | | | **21.677** | **0.311** |

The pipeline thread's CPU is 0.311 s (1.4 % of wall). Worker-thread CPU inside the
seven `dispatch_fictional_attempt` spans totals 0.667 s; the observer thread 0.125 s.
**All CPU together is ≈1.1 s of the 21.7 s.** The rest is waiting — and §2 says on what.

### 1b. Inside each round: what is serial and what overlaps

Each round launches one non-daemon thread per dispatched stage, waits for all of them
(`slot.ready`, polled at 25 ms), then runs `_collect_durable_stage` for each stage
**serially on the pipeline thread** (pipeline.py `_run_captured_round`, lines 496–601:
the collect loop is in the `finally` after the wait loop). Measured:

| Round | Pre-dispatch (thread start → first `dispatch_fictional_attempt`) | Dispatch phase (round start → last dispatch return) | Serial collects | Round wall |
|---|---:|---:|---:|---:|
| 1 (u1 alone) | 0.243 | 2.525 (dispatch itself 2.282) | 1.005 (u1) | 3.530 |
| 2 (u2,u3,u4 in parallel threads) | 0.19–0.40 per thread | 6.965 | 1.786 (0.619+0.514+0.652) | 8.751 |
| 3 (u6,u7,u8) | 0.20–0.46 per thread | 5.938 | 2.079 (0.718+0.615+0.745) | 8.018 |

The seven collects total **4.870 s wall / 0.207 s CPU** and never overlap anything:
they are pure critical path, unchanged by source12.

### 1c. Inside one dispatch: four units, one connection each

Every `_Flight._owned` unit opens a **new** `_DeadlineConnection` (a new backend PID —
the fence records show one PID per unit: e.g. u1 = 1250/1251/1252/1254), runs one
`tenant_transaction`, and closes. Plus one pre-dispatch owner per stage (PID 1249 for
u1). So a healthy dispatch = 5 connections and 5 transactions. Measured for **u1, the
only dispatch that ran alone (uncontended)**:

| u1 unit | Wall (s) | Thread CPU (s) | Fence entries | Fence wall (s) | Connection open (s) |
|---|---:|---:|---:|---:|---:|
| pre-dispatch owner (open + fence + `read_fictional_current_locked`) | 0.243 | 0.010 | 2 | 0.086 | 0.040 |
| admit | 0.731 | 0.030 | 7 | 0.258 | 0.034 |
| `_phase` before_connect ("preconnect") | 0.499 | 0.030 | 8 | 0.181 | 0.029 |
| `_phase` before_request ("prerequest") | 0.611 | 0.024 | 6 | 0.232 | 0.036 |
| settle | 0.242 | 0.010 | 3 | 0.085 | 0.033 |
| **dispatch total** (2.282 s) − units (2.083 s) = network + gaps | **0.199** | | | | |

So a **solo** dispatch spends ≈2.08 s in database units, ≈0.20 s on the wire to the
fictional peer, and ≈0.10 s of CPU. This matches the OUTCOME's 0.731/0.499/0.611/0.242
and 7/8/6/3 exactly.

### 1d. The longest dependency chain

Rounds are strictly sequential (`for round_ in ROUNDS`), collects follow their round,
and — as §2 establishes — the three "parallel" dispatchers of rounds 2 and 3 are
serialized end-to-end by one row lock. The longest chain is therefore the whole
pipeline: **start_pass 0.42 → u1's 5 units + wire 2.53 → u1 collect 1.01 → inter-round
0.47 → round-2 fence chain 6.99 (16 units incl. the landing) → 3 collects 1.79 →
round-3 fence chain 5.85 (12 units) → 3 collects 2.08 → seal 0.44 ≈ 21.6 s**; the
remainder is the 25 ms `slot.ready` polling granularity and sub-10 ms gaps. There is
**no** two-branch overlap anywhere that shortens this chain except the ≈0.2 s wire
call per dispatch and the 0.03–0.04 s CPU per unit.

### 1e. The landing and the barrier

- `_land_the_card` fired at **+4.501861** (= `card_landing_seconds` 4.5 after
  `state.started_at`, which is 1.8 ms before T0) and returned `True` at +5.033891;
  wall 0.532 s, of which its first fence entry waited **0.323 s** on the chain (PID
  1262 blocked by 1261 and 1259 — the u3 and u2 pre-dispatch owners; 4 sampled rows).
  Its COMMIT instant is not recorded; the OUTCOME is right that this is not evidence
  about the five-second visibility promise.
- The test's `held.wait(10)` starts right after `self.start(run, …)` returns, which is
  after the job's connection is ready (`job.ready.wait(3)`, ratification base line
  125) and before `worker_once` runs. The job thread's first recorded fence is at
  **−0.339 s**, the test thread's last is at **−0.592 s**; so the wait began between
  those, and the pipeline's budget to reach `run_pipeline`'s return was **≈9.4–9.7 s**.
  At +9.5 s the pipeline was in round 2 with **no** dispatcher past its preconnect
  unit (u4's prerequest unit had been queued since +8.518 and acquired the fence at
  +10.095). The miss was not close: the pipeline needed 2.3× the budget.

## 2. Where waiting accumulates

### 2a. Lock waits by kind and by who blocks whom

Counted from the 3,162 sampler rows: **219 rows have `wait_event_type='Lock'`: 118
`transactionid` + 101 `tuple`.** Of these, **218 carry ≥1 `blocking_pids`** — that is
the OUTCOME's "218 (117 transactionid, 101 tuple)"; the one row it excludes is window
166, PID 1266, `transactionid` with an empty blocker list at +6.775 s. They occur in
**118 distinct windows**. Every one of the 219 rows' full `[before, after]` window
lies inside a fence-entry span of the same backend PID (recomputed; 0 uncontained),
confirming the OUTCOME's containment claim and extending it by one row.

The blocking graph is a **single FIFO chain**: every waiter's blocker is exactly the
unit that acquired the fence immediately before it (blocked → blocker, sampled rows in
parentheses): 1259←1260 (2) · 1261←1259 (4) · 1262←1261 (4) · 1263←1262 (5) ·
1264←1263 (16) · 1265←1264 (27) · 1266←1265 (24) · 1267←1266 (25) · 1268←1267 (24) ·
1269←1268 (23) · 1270←1269 (21) · 1271←1270 (9) · 1272←1271 (4) · 1273←1272 (6) ·
1280←1281 (2) · 1282←1280 (5) · 1283←1282 (2) · 1284←1283 (9) · 1285←1284 (7).
Each waiter shows `tuple` first, then `transactionid` — the PostgreSQL row-lock queue
(`SELECT … FOR UPDATE` on the tenant fence row issued by
`spine.enter_case_security_admission`, per `security_fence.py:36-58` and its
docstring "Reentrant admission always issues the real SELECT FOR UPDATE"). The
blocker's own state in the same sample is `idle in transaction`/`ClientRead` in 92
of 218 references and itself `Lock`-waiting in 104 — i.e. the holder is usually
waiting for **its own client's next command**, not executing SQL.

**Which PIDs are which** (from the fence records' `backend_pid` and the enclosing
`_owned` span's `stage`/`operation`): round-2 chain = 1260 u4-pre → 1259 u2-pre →
1261 u3-pre → 1262 landing → 1263 u4-admit → 1264 u2-admit → 1265 u3-admit → 1266
u4-preconnect → 1267 u2-preconnect → 1268 u3-preconnect → 1269 u4-prerequest → 1270
u2-prerequest → 1271 u3-settle → 1272 u4-settle → 1273 u2-settle. Round 3 = 1281
u7-pre → 1280 u6-pre → 1282 u8-pre → 1283 u7-admit → 1284 u6-admit → 1285 u8-admit →
(unsampled after +14.21 s) 1286 u7-preconnect → 1287 u6 → 1288 u8 → 1289 u7-settle →
1290 u6-settle → 1291 u8-settle.

### 2b. Is the U2–U5 parallelism serialized by a tenant-level fence? Established, three ways

1. **Acquisition follows the previous holder's end by 5–118 ms, every time.** Round-2
   chain: 16 units from the first acquisition (+4.557) to the last end (+11.429) span
   **6.991 s**; the sum of holds (acquire → unit end) is **6.448 s (92.2 %)**; the 15
   hand-off gaps are 64/54/99/118/13/18/15/15/8/10/21/26/9/5/69 ms. Round 3: 12 units,
   span **5.854 s**, holds **5.532 s (94.5 %)**, gaps 80/110/59/13/11/12/10/15/3/3/8 ms.
2. **First-fence wait vs. subsequent fences.** Across all 267 fence entries (32.47 s
   summed wall), the **56 first-in-backend entries sum to 25.22 s** (p50 0.057 s, p90
   1.640 s, max 1.869 s) while the **211 subsequent entries sum to 7.25 s** (p50 0.034 s,
   p10 0.020, p90 0.050). The first entry of a unit is the one that queues; once the row
   is held, re-entries never wait. Per-thread first-entry sums: u2/u7 thread 8.52 s,
   u3/u8 thread 8.21 s, u4 thread 3.85 s, u6 thread 3.48 s, pipeline thread 1.13 s.
   Summed waits in round 2 are 13.28 s over three threads for a 6.99 s chain: that is
   what "three threads waiting for one lock" looks like.
3. **The lock row is one row for everyone.** The pipeline thread's landing unit (1262)
   and all three dispatchers queue on the same chain; the fixture is one tenant, so a
   tenant-level fence and a global one are indistinguishable here — "tenant-level" is
   the fence's own claim (`enter_case_security_admission(tenant_id)`), consistent with
   the record, not proven by it beyond one tenant.

Consequence: in rounds 2 and 3 the database work of the three dispatchers is
**additive**, not parallel. A dispatcher's unit takes 0.70–0.92 s of hold at this host
latency (§3); three dispatchers × 5 units ≈ 15 holds ≈ 6.4 s, exactly the chain.

### 2c. The product's own 6 s clock fired because of the chain

`_Flight.deadline = started + min(first_progress_seconds=6.0, hard_timeout=30)`
(composition.py:224; BUDGETS pipeline.py:678). u4's dispatch started at **+4.653905**
and its prerequest unit died at **+10.655** (deadline +10.653905); u2's started at
**+4.746320** and died at **+10.748** (deadline +10.746320) — both within 2 ms of
`started + 6.000`. Both units had `_current` return and then no `returned_bool`. This
is established: at this latency the fence chain alone pushes the second and third
dispatchers past the product's first-progress budget in round 2, so the *healthy* path
is unreachable here regardless of the test's 10 s barrier. (u3, u6, u7, u8 went from
preconnect straight to settle within 1 ms — a transport failure the record does not
explain; the OUTCOME's caution about fixture teardown stands for those.)

### 2d. Time inside fence spans vs outside, and what the server was doing

Server-side, for the 444 sampled rows of product backends (PID ≥ 1246): **49.3 % are
lock-waiting, 39.6 % are `idle in transaction`/`ClientRead` (server done, waiting for
the client's next command), and only 9.5 % are `active` executing SQL or `WalSync`.**
So even the holder of the lock spends most of its hold waiting for the client, not
running queries. Client-side CPU is ≈5 % of wall (§1a). What fills the gap is the
**round trip itself** — §3 measures it.

## 3. Round-trip accounting: commands per owner, and what one round trip costs here

### 3a. Static command counts, from the selected sources (not from the OUTCOME)

Read from the paths the run's `SELECTION.json` binds: `security_fence.py` (candidate01),
`tenancy.py` (tenant-context-errors/candidate01), `qualification_store.py`
(candidate11), `attempts.py` (candidate11), `composition.py` (candidate10),
`acceptance.py` and `inspection.py` (candidate10), `pass_basis.py`, `helper.py`
(candidate01), `pipeline.py` (candidate07). One command = one round trip as defined
in §0. Fence entries are what the diagnostic counts as "source-fence entries".

| Building block | Commands | How |
|---|---:|---|
| **F** fence entry `_enter` | **5** | `assert_tenant_transaction` (1 SELECT) · SAVEPOINT · assert again (1) · `SELECT spine.enter_case_security_admission(uuid)` · RELEASE |
| **T** `tenant_transaction` bracket | **8** | BEGIN · current_setting · set_config · … body … · assert (1) · RESET · RESET · set_config · COMMIT |
| **R** `read_fictional_current_locked` | **9** | F + scope kind + `lock_fictional_inference_current` + the head/route read + clock |
| `attempts._current` | 14 | `_read` (2) + `check_fictional_pass_inputs` + R + `lock_fictional_attempt` + settlements∪releases |
| `revalidate_fictional_attempt` | **21** | F + `_protocol` + `attempts._current` (14) + `revalidate_fictional_attempt_health` |
| `admit_fictional_health` | **21** | F + `_protocol` + `attempts._current` (14) + `admit_fictional_attempt_health` |
| **I** `inspect_dispatch_sources` (batch of k) | 16 | F + 11 statements (attempts, scope, pass row, head, runs, reports, ancestry, cards, receipts, DEKs, versions) |
| **A** `require_current_fictional_results` | 9 (u1) / 39 (one usable dep) / 41 (three) | F + runs + lock_current [+ R + admissions + scope + I + assert_time×deps + results + claims-equality] + check_inputs + capture |
| **C** composition `_Flight._current` | 23 / 53 / 55 | F + A + R |
| `admit_fictional_attempt` | 30 | F + protocol + scope + generation + check_inputs + R + generation + `assert_current_effect` (F + 3) + INSERT + `_read` (2) |
| connection open | (handshake, counted separately) | measured 0.036 s p50 here |

**Per unit (source11 as run = source10 composition):**

| Unit | u1 | u2–u4 | u6–u8 | Fence entries predicted / observed |
|---|---:|---:|---:|---|
| pre-dispatch owner (T + F + R) | 22 | 22 | 22 | 2 / 2 |
| admit (T + C + capture + admit_attempt + dispatch-check + I + record_phase) | **80** | **110** | **112** | 7 / 7 · 9 / 9 |
| preconnect `_phase` (T + C + revalidate 21 + capture + I + admit_health 21 + record) | **91** | **121** | **123** | 8 / 8 · 10 / 10 |
| prerequest `_phase` (T + C + revalidate 21 + capture + I + record) | **70** | **100** | **102** | 6 / 6 · 7 / (aborted) |
| settle (T + F + owner + `settle_fictional_terminal`) | ≈25 | ≈25 | ≈25 | 3 / 3 |
| **dispatch total** | **288** | **378** | **384** | |

Fence-entry predictions match every observed unit, which is the check that the static
reading follows the same code path the run took. Note what the counts say about the
**shape** of a unit: in a u2–u4 preconnect unit, 10 fence entries × 5 = **50 of 121
commands (41 %) are fence bookkeeping**, and the T bracket is 8 more (7 %): almost half
of every unit's round trips are protocol, not domain reads.

Per healthy pipeline: dispatch units = 288 + 3×378 + 3×384 = **2,574** commands and 35
connection opens; pipeline-thread units (start_pass, landing, 7 collects × 2–3 units,
u5 seal, seal_pipeline) add roughly **450** more (approximate: those helpers were not
all read statement-by-statement) and ≈21 opens. Because of the chain (§2b), essentially
all of these are **sequential on the critical path**: ≈**3,000 round trips**.

### 3b. What one round trip cost in this run — four independent measurements

| Measurement | Definition | Value (source11 run) |
|---|---|---:|
| uncontended fence entry ÷ 5 | the 211 non-first fence entries, exactly 5 commands each | p50 **6.7 ms** (p10 4.1, p90 10.0) |
| observer's own query | `query_wall_seconds` of the sampler's 281 identical one-statement queries, separate thread and connection | p50 **7.8 ms** (p90 13.1, max 28.1) |
| unit hold ÷ static count | five unit types: u2–u4 admit 0.835 s/110, u2–u4 preconnect 0.822/121, u6–u8 admit 0.836/112, u6–u8 preconnect 0.835/123, u1 admit 0.631/80 | **6.8–7.9 ms** |
| connection open | `_DeadlineConnection.open`, 31 calls | p50 **36 ms** (p90 47) |

Central value **≈7 ms per round trip, range 4–10 ms**, on this host (macOS 26.6.2,
arm64, Docker Desktop, loopback 127.0.0.1:9878, container bounded to 2 CPU / 1 GiB).
Server-side the backends were idle-waiting-for-client in 40 % of product rows and
executing in 9.5 % (§2d), and client CPU was ≈5 % of wall: the 7 ms is **consistent
with the client↔container round-trip path**, not with SQL execution time and not with
client computation. The records cannot say which hop on that path (Docker Desktop's
userspace port forwarding is on it; so is the Python scheduler with six threads).

### 3c. The same instrument, the same host, three runs, one calibration line

The wait sampler's identical query is a latency probe that no source change touches.
Recomputed from the three sampler runs' saved records (dates from the earliest
`backend_start_epoch_us` in each):

| Run (2026-09-23 UTC) | Source | Pipeline wall | Result | Observer query p50 | Uncontended fence p50 | Conn. open p50 | u1 admit unit | u1 dispatch (4 units) |
|---|---|---:|---|---:|---:|---:|---:|---:|
| wait-v1, 12:38 | source08 | **4.406 s** | PASS | **0.7 ms** | **2.3 ms** | 6.5 ms | 0.074 s | 0.245 s |
| source10, 13:38 | source10 | 20.828 s | FAIL | 5.8 ms | 26.1 ms | 26.9 ms | 0.678 s | 2.37 s |
| source11, 14:17 | source11 | 21.677 s | FAIL | 7.8 ms | 33.6 ms | 36.3 ms | 0.731 s | 2.08 s |

Within one hundred minutes on one machine, **every per-round-trip measure rose 9–15×**
(observer 0.7→7.8 ms; fence 2.3→33.6 ms; open 6.5→36 ms), and u1's uncontended admit
unit — the same code path, running alone — rose 0.074→0.731 s (9.9×). The command
counts did not change by anything like that (source10 batched inspections; source11
removed one assertion per wrapper). This is **established host-state variation**, not
a source-change effect: the "physical latency cause" the earlier diagnoses left
unqualified is a ~10× rise in per-round-trip latency to the Docker PostgreSQL between
the passing run and the failing ones. What raised it is not in the records.

## 4. What source12 removes, and where the pipeline would land

### 4a. The change, counted

`candidate12/source.patch` changes only `_Flight._phase`'s `unit` (SOURCE-REVIEW.md
and README.md agree; I read the patch). It replaces
`attempts.revalidate_fictional_attempt` (21 commands, §3a) with inlined `_protocol` (1)
+ `_read` (2) + `lock_fictional_attempt` (1) + settlements∪releases (1) +
`revalidate_fictional_attempt_health` (1) = **6**, reusing `self._current`'s value; and
in the before_connect phase replaces `attempts.admit_fictional_health` (21) with one
direct `admit_fictional_attempt_health` call (**1**).

| Per unit | source11 | source12 | removed |
|---|---:|---:|---:|
| preconnect `_phase` (u1 / u2–u4 / u6–u8) | 91 / 121 / 123 | 56 / 86 / 88 | **35** (2 fence entries = 10, 2 locked reads = 18, 2 `check_fictional_pass_inputs`, 1 protocol, 1 read pair, 1 attempt lock, 1 union check) |
| prerequest `_phase` | 70 / 100 / 102 | 55 / 85 / 87 | **15** (1 fence entry, 1 locked read, 1 check_inputs) |
| admit, settle, pre-dispatch, all pipeline-thread units | unchanged | unchanged | 0 |
| **per dispatch** | 288 / 378 / 384 | 238 / 328 / 334 | **50** |
| **per healthy pipeline (7 dispatches)** | 2,574 (+≈450 pipeline-thread) | 2,224 (+≈450) | **350 = 13.6 % of dispatch-unit commands, ≈11.6 % of the critical path** |

No lock is removed or narrowed: every `_phase` unit still opens its own connection,
brackets its own transaction, and enters the fence through `self._current` first, so
the **chain of §2b is untouched** — source12 shortens each phase unit's hold by 35 or
15 round trips and nothing else.

### 4b. The model, back-tested on the run it comes from

Wall ≈ fixed + N_seq × L + N_open × open(L), where N_seq is the sequential round-trip
count on the critical path (all database units are serialized by the chain), L the
per-round-trip latency, open(L) ≈ 5 L + 3 ms (fits 36 ms at L = 7 and 6.5 ms at
L = 0.7), and fixed ≈ 1.6 s (wire calls to the peer 0.2 s × 3 rounds on the path, CPU
on the path ≈ 0.6 s, `slot.ready` polling and hand-offs ≈ 0.4 s).

Back-test on the **observed degraded** run (units that actually ran: u1 full 288; u2
348 and u4 350 with truncated prerequest; u3/u6/u7/u8 without prerequest 278/282/282/282;
pipeline-thread ≈ 450 → N_seq ≈ 2,560; 52 opens): predicted **21.5 s** at L = 7 ms vs
observed **21.68 s**. The model is within 1 % on its own data, which is a consistency
check, not a validation on new data.

### 4c. The estimate — as a range, every assumption named

Assumptions: (A1) the chain persists (source12 does not touch it); (A2) L is what the
host gives — two measured states, 0.5–0.7 ms and 4–10 ms (central 7); (A3) the healthy
path runs all four units per dispatch (the observed run did not); (A4) pipeline-thread
units ≈ 450 commands (±20 %); (A5) fixed ≈ 1.6 s (±0.5 s); (A6) no `first_progress`
expiry is modelled (§2c says it will fire at the slow latency, which only makes the
healthy path *un*reachable, not faster).

| Host state | source11 healthy (N_seq ≈ 3,024, 56 opens) | **source12 healthy (N_seq ≈ 2,674, 56 opens)** | Barrier (≈9.4–9.7 s) |
|---|---:|---:|---|
| slow, as measured in this run, L = 7 ms | ≈ **24.9 s** | ≈ **22.4 s** | missed by ≈13 s |
| slow band, L = 4–10 ms | 15.0–34.8 s | **13.6–31.3 s** | missed |
| fast, as measured 12:38 UTC, L = 0.5–0.7 ms | ≈ 3.5–4.0 s | ≈ **3.3–3.7 s** | cleared by ≈6 s (source08 measured 4.41 s) |
| **latency at which each just clears 9.5 s** | L ≤ **≈2.3 ms** | L ≤ **≈2.6 ms** | |

**Answer to the question asked:** on a host in the state this run measured, source12
plausibly lands at **≈22 s (13–31 s)** — it does not clear ten seconds, and it does not
come within a factor of two of it. It raises the tolerable per-round-trip latency from
≈2.3 ms to ≈2.6 ms (+13 %), while the host has been measured at 0.7 ms and at 7.8 ms
on the same day. **Whether the next run passes or fails will be decided by which
latency state the host is in, not by source12** — a pass would not show source12
helped, and a fail would not show it did not, unless the run also records its
latency state (§5, H3). Additionally, at L = 7 ms the §2c product clock still fires
for the second and third dispatchers of round 2 (their chain wait exceeds 6 s), so the
healthy path is not merely slow but unreachable.

## 5. If it does not clear: the dominant remaining cost and the smallest cure class — hypotheses

**Dominant remaining cost (established):** ≈2,700 sequential database round trips on
the critical path (after source12), at whatever the host's per-trip latency is, made
sequential by the tenant fence chain that adds the three parallel dispatchers' units
together (§2b) and by the serial collects (§1b). Everything else — CPU (≈1 s), wire
(≈0.6 s), connection handshakes (≈2 s at the slow latency, 0.3 s at the fast) — is
second order at the slow latency.

Hypotheses, ordered by what the evidence supports, each with the evidence for and
against. None is a design decision; every one touches a reviewed boundary and is a
fork for the founder.

- **H3 — measure the host's latency state before believing any speed result (a
  measurement discipline, not a code cure; needed first).** *For:* the observer's
  identical query moved 0.7 → 5.8 → 7.8 ms across three runs on one day (§3c) and
  fully accounts for the 4.4 s ↔ 21.7 s spread; the earlier CPU3/CPU4 pair (16.1 s vs
  8.6 s, same source) already showed 2× run-to-run variance. *Against:* it changes no
  product behaviour and the AC-5 floor must hold on a real host — but a qualification
  that cannot say which host state it ran in cannot be compared to any other. Smallest
  form: publish the sampler's `query_wall_seconds` p50 as a calibration line in every
  OUTCOME and refuse cross-state speed comparisons.
- **H1 — fewer round trips per fence entry and per unit bracket, semantics unchanged
  (cure class: fewer sequential round trips).** *For:* fence entries are exactly 5
  commands each (two client-side tenant assertions, SAVEPOINT, the lock statement,
  RELEASE) and there are 267 of them in this degraded run — ≈1,070 of ≈2,560
  commands (≈40 %) are fence protocol, plus 8 per unit for the T bracket. Folding the
  assertions into the lock statement server-side would remove ≈4 commands per entry
  without changing which row is locked, when, or by whom — at L = 7 ms that is ≈7 s
  off a healthy source12 pipeline (≈22 → ≈15 s), and it lifts the tolerable latency to
  ≈4 ms. *Against:* still not under 10 s at L = 7 ms; and the fence's two assertions
  are deliberate (source11's own review "retaining the actual fence's initial and
  nested owner assertions"), so this edits a security boundary — founder's word, not a
  maker's.
- **H2 — narrower fence hold (cure class: narrower fence).** *For:* the chain is a
  strict FIFO on one row with the lock held for 92–95 % of the chain span; if the three
  dispatchers overlapped, rounds 2–3 would fall from Σ(15 units) toward max(5 units),
  ≈2/3 off ≈12.8 s at L = 7 ms. *Against:* the hold is the admission semantics
  ("acquire actual UPDATE before source-dependent reads and downstream locks"), the
  source12 review names "blanket lock weakening" as not justified, and the currentness
  checks inside each unit depend on the exclusive hold. Largest gain, largest change.
- **H4 — fewer transactions per owner (merge preconnect/prerequest).** *For:* saves one
  unit's T + open + first-fence wait per dispatch. *Against:* the source12 review
  explicitly does not justify "merged preconnect/prerequest authority"; gain ≈30
  commands + one hand-off per dispatch, small.
- **H5 — connection reuse across a dispatch's units.** *For:* 56 opens × 36 ms ≈ 2 s at
  slow latency. *Against:* 0.3 s at fast latency (the cost diagnostic's "connection
  setup is small" was measured in the fast state); each unit's fresh connection is part
  of the custody model.
- **H6 — the serial collects (4.87 s, 22 % of wall).** *For:* strictly serial, two or
  three fresh persistence units each, unchanged by source12. *Against:* their reads are
  the acceptance record; they could only be trimmed by the same protocol compression as
  H1, which already counts them.

What none of these hypotheses can do is make the observed source11 run's arithmetic
come out under ten seconds at 7 ms per round trip without a ≈3× reduction in
sequential round trips or a ≈3× reduction in latency. Source12 is a 1.14× reduction.

## 6. Accounting

### 6a. What I could not determine from the saved records

- **Which hop carries the 7 ms.** The records show the server idle-waiting for the
  client in 40 % of product rows and executing in 9.5 %, and client CPU at ≈5 % of
  wall; they do not show the Docker port-forward, the VM, the Python scheduler or the
  monitoring callbacks separately. "Consistent with the client↔container round-trip
  path" is as far as the evidence goes.
- **What changed on the host between 12:38 and 14:17 UTC.** No load average, process
  list or Docker VM metric is recorded. The 10× rise is established; its cause is not.
- **The healthy path at this latency.** It was never observed (u2/u4 hit the product's
  6 s clock; u3/u6/u7/u8 lost their transport within 1 ms of the preconnect return for a
  reason the records do not state). Every "healthy source11/source12" number in §4 is
  a model, not a measurement — back-tested within 1 % on this run's own degraded path.
- **COMMIT instants.** Unit end = the `_owned` return after `conn.close()`; the lock
  release is a few ms earlier. Hold times are therefore upper bounds by that margin.
- **Round 3 waits after +14.21 s.** Unsampled; the diagnostic's first-fence walls
  (1.60–1.66 s for u6/u7/u8's preconnect units) are the only evidence there, and they
  match round 2's sampled pattern.
- **Pipeline-thread unit command counts (≈450).** Estimated from the functions read,
  not counted statement-by-statement for `record_fictional_stage_result`,
  `discover_fictional_terminal`, `finish_pass` and `settle_fictional_terminal`'s
  reads; ±20 % is my honest band, and it moves the §4 estimates by ≈±0.6 s at L = 7.
- **Whether the fence is tenant-level or global.** One tenant in the fixture; the
  fence's own contract says tenant-level. Not distinguishable here.

### 6b. What I got wrong and corrected along the way

- My first pass at the record schema looked for a `name` key; the key is `function`.
  Re-run, no downstream effect.
- My first blocked-row count was 219, the OUTCOME's is 218. Both are right under their
  definitions: 219 rows have `wait_event_type='Lock'`; 218 of them list ≥1 blocker; the
  odd one is window 166 / PID 1266 / `transactionid` / empty `blocking_pids`. §2a gives
  both.
- A quick fence-entry cross-check formula I wrote for u2+ units predicted 8/9/7 against
  the observed 9/10/7 — the formula omitted the batch inspection's fence entry inside
  the acceptance path; the static counts themselves (A(1) = 39 includes I = 16) were
  right, and the corrected check matches 9/10/7. §3a reports the corrected match.
- I briefly read the sampler's `stop_requested_at` (+14.26 s) as "10 s after the wait
  started" and nearly placed the wait's start at +4.26 s. The test source (line 668–670)
  and the thread records place the wait's start at −0.59..−0.34 s; the sampler stop is
  tied to fixture cleanup, not to the wait. §1e uses the corrected placement.

### 6c. Every headline number, with its definition and split

- **21.676665 s** — `run_pipeline` call→return on thread ⟨A⟩ (T0 = 878096.268366).
  Split (§1a): 0.030 head + 0.422 start_pass + 0.014 gap + 3.530 round 1 + 0.468
  inter-round + 8.751 round 2 + 8.018 round 3 + 0.435 seal + 0.009 tail = 21.677.
- **0.310655 s** — thread-CPU delta on that thread over the same span. Other CPU:
  0.667 s inside the seven dispatch spans (worker threads), 0.125 s observer thread.
- **Round 2 = 8.751 s** = 6.965 dispatch phase (round call → last dispatch return) +
  1.786 serial collects (0.619 + 0.514 + 0.652). Its fence chain: 16 units from +4.557 to
  +11.429 = 6.991 s span, 6.448 s summed holds (92.2 %), 13.282 s summed first-fence
  waits across three threads.
- **Round 3 = 8.018 s** = 5.938 dispatch phase + 2.079 collects (0.718 + 0.615 + 0.745).
  Chain: 12 units, 5.854 s span, 5.532 s holds (94.5 %), 10.875 s summed waits.
- **Round 1 = 3.530 s** = 0.243 pre-dispatch + 2.282 dispatch (units 0.731 + 0.499 +
  0.611 + 0.242 = 2.083; wire + gaps 0.199) + 1.005 collect.
- **Landing** — call +4.501861, return +5.033891, wall 0.532030, first-fence wait 0.323.
- **487 spans** — LIFO pairing of 974 records per thread; 267 are fence entries
  (56 first-in-backend summing 25.221 s; 211 subsequent summing 7.252 s; total 32.473 s
  summed across six threads — not additive to wall).
- **281 windows / 3,162 rows / 219 (218) lock rows / 118 windows with a lock row** —
  §2a definitions; all 219 contained in same-PID fence spans.
- **≈7 ms per round trip (4–10)** — four measurements in §3b; **0.5–0.7 ms** in the
  12:38 UTC run (§3c).
- **288 / 378 / 384** commands per healthy source11 dispatch (u1 / u2–u4 / u6–u8);
  **238 / 328 / 334** under source12; **2,574 → 2,224** per pipeline's dispatch units
  (−350, −13.6 %); ≈450 pipeline-thread commands unchanged; opens 35 + ≈21.
- **≈22.4 s (13.6–31.3)** — modelled healthy source12 pipeline at L = 7 ms (4–10);
  **≈3.3–3.7 s** at L = 0.5–0.7 ms; clears 9.5 s only for **L ≤ ≈2.6 ms**
  (source11: ≤ ≈2.3 ms).
- **9.4–9.7 s** — the pipeline's budget under `held.wait(10)`, from the wait's start
  window −0.592..−0.339 s.
- **6.000 s** — `first_progress_seconds`; expiry matched u4's and u2's prerequest abort
  to within 2 ms (+10.653905 → +10.655; +10.746320 → +10.748).

### 6d. Files read (all read-only; nothing imported or run)

`monitoring-wait-source11-v1/{OUTCOME-run01.md, INSTRUMENT-REVIEW.md, READINESS.md,
ENABLING-REVIEW.md, SELECTION.json, run01/*}`; `monitoring-wait-v1/run01/child-results.json`
and `monitoring-wait-source10-v1/run01/child-results.json` (raw records only, for §3c);
the OUTCOMEs of worker-path-diagnostic-v2, worker-cost-diagnostic,
worker-batch-diagnostic, worker-cpu-diagnostic-v4, monitoring-wait-v1,
monitoring-wait-source10-v1, admission-diagnostic; `candidate12/{source.patch,
SOURCE-REVIEW.md, README.md}`; `candidate10/README.md`, `candidate11/README.md`; the
bound sources listed in §3a; `monitoring-worker-v2/test_worker.py` (lines 200–300,
625–720) and the ratification base's `start`/`finish`. Scripts: stdlib only
(`json`, `collections`, `statistics`, `datetime`, `hashlib` via `shasum`), kept in
the session scratchpad, no file written anywhere but this report.

*End of report. Repo tip unchanged at `1779ec0e` throughout.*

---

**TIP MOVED — recorded per the brief's stop rule (appended, not rewritten).** At the
final check, after §6 was written, `git rev-parse --short HEAD` printed `7b7834ce`, not
`1779ec0e`. Every file this report analyses was read while the tip was `1779ec0e`
(verified at the start of the session, before any reading); the closing line of §6d
("unchanged throughout") was true when written and is corrected by this note. Read-only
`git diff --stat 1779ec0e..7b7834ce` over the analysed evidence paths (source11/wait-v1/
source10 run directories, candidate12 patch and review, candidate10 composition):
`<no differences>`. The investigator stopped here.

*Cured 2026-09-24 (the records door, worker 4425, finding T1–T2): the pipeline thread's CPython identity, a ten-digit machine numeric the person-data gate reads as a telephone shape, is written ⟨A⟩ at its two mentions; the original bytes are on the evidence branch `claude/checkpoint-continuation-20260923` at the commit that added this file. No value here is person-data.*
