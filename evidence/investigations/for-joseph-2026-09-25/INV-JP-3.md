*Offered copy (branch session GOAL [a03a17], 2026-09-26 01:10 IST): measured at `origin/main` `96a6c051` (25 September 2026) unless a branch is named inside; the record has since moved to `e04556f5` (journey 4 landed 01:02 IST on the 26th) — what aged is listed in `CROSSCHECK-2026-09-26.md`. 0 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4); nothing else differs from the report the agent wrote. Offered to the build session for its own verification, docket line and records landing; not landed by the offering hand.*

# JP-3 — Journey 4 (a maintainer recovers a failed system) and operational readiness

Investigator JP-3 (Opus 5.5, xhigh). Report only: I made nothing in the repository, committed nothing, pushed nothing, spawned no agents, **ran no test**, and created no worktree and no container. Every GREEN or RED below is someone else's run (a door's, a maker's, or CI's log), copied with its source. Home-directory paths are written `~` (records door 4537 B4 classes the build machine's account name as person-data by shape). Nothing from a walled path was opened; every search excluded `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*` and `.env`.

**The tip.** `git -C "~/Work/Libration AI Platform" fetch -q origin` (exit 0), then `git rev-parse origin/main` → `96a6c05129f70a03cc4f224ec58ea096cd113305` at 23:22:50 IST, and the same after a second fetch at 23:30:10 IST. Main did not move while I read. "On main" below means `git show origin/main:<path>` at `96a6c051`, never a working tree. Branches were read the same way, read-only.

**Citations.** `path:line` is at `96a6c051` unless a branch is named. `D25-ev:<n>` is line n of `exchange/DOCKET-2026-09-25.md` on the evidence branch `claude/checkpoint-continuation-20260923` at `2f494d79` (the branch moved from `43100ddd` to `2f494d79` at 23:25:29 IST while I read; I pinned the later sha; 333 lines). Main's copy of that docket is 201 lines and carries none of journey 4's landing lines (`grep -n -E '#246|#247|shard 3|4559|4561|4553|4547|journey 4|J-4|G-J4'` over main's copy printed nothing).

**Three corrections to the brief's premises (each with its bytes):**
1. Door 4553's report **is** under `evidence/` — `evidence/doors/m4-j4-2026-09-25/DOOR-4553.md` on both landing branches (`9dbf34ed` and `5be8218d`; the v1→v2 diff touches only the ledger and the log line, so the copy is the same). It is **not on main** (`git cat-file -e origin/main:evidence/doors/m4-j4-2026-09-25/DOOR-4553.md` failed). I read that landed copy (its line 1 discloses one account-name redaction), not the scratchpad original.
2. **The shard-3 diff reads the other way round.** The module *expects* `(['transport_error'], True)` and *got* `(['breaker_open', 'transport_error'], True)`. CI job 108168113193 (#246), log lines 258–265: `First differing element 0:` / `['breaker_open', 'transport_error']` / `['transport_error']` / `- (['breaker_open', 'transport_error'], True)` / `+ (['transport_error'], True) : {'cause': ['breaker_open', 'transport_error'], 'gated_at_u1': False, 'needs_operator': True, …}`; the assertion is `test_journey_4_maintainer_recovers.py:327-329` (first argument = actual). Maker 4561 made the same correction ("The breaker opened **too early**, on the first outage card. It did not fail to open", MAKER-4561 §Verdict), and D25-ev:333 records it against D25-ev:317. Job 108172314898 (#247) carries the same payload, `Ran 442 tests in 469.122s` / `FAILED (failures=1)`.
3. #246 and #247 were each also refused by the CI records door (`libration-door[bot]`, `CHANGES_REQUESTED`, verdict line `RECORDS REFUSED` on both; §5).

---

## 1 · What of journey 4 is on main, and what is not

| artifact | where it is (ref @ sha) | on main? |
|---|---|---|
| The product the journey exercises (`worker.py`, `api/app.py`, `api/console_api.py`, `notify/*`, `infra/migrate.py`, `verifier/…`) | `origin/main` @ `96a6c051` | **Yes.** The journey adds no product byte: door 4553, "No product change: the diff is the test module plus the regenerated map" (DOOR-4553.md:151) |
| Rehearsal module `packages/spine/tests/test_journey_4_maintainer_recovers.py` (559 lines, blob `1def9c7c…`) | maker `claude/m4-j4-maintainer-recovers-4547` @ `03422817`; landing `claude/land-m4-j4-2026-09-25` @ `9dbf34ed` (commit `2b70a7e2`); landing v2 `claude/land-m4-j4-v2-2026-09-25` @ `5be8218d` (commit `f9831ee0`); `claude/shard3-isolation-4561` @ `755d8797` (commit `060969d2`) | **No** (`git cat-file -e` failed; `git ls-tree -r --name-only origin/main` has no `journey_4`) |
| Door 4553 report, `SAFE` on `03422817`, "BLOCKING — None." | `evidence/doors/m4-j4-2026-09-25/DOOR-4553.md` on both landing branches | **No** |
| Maker 4547 report | `evidence/makers/m4-j4-2026-09-25/MAKER-4547.md` on both landing branches | **No** |
| J-4 row, corrected | landing branches only (v1 text refused by the CI door; v2 text in §5) | **No** — main's J-4 row is the old one (`exchange/CAPABILITY_LEDGER.md:220`) |
| New gap rows `G-J4-d`, `G-J3-e` (RED) and their ids | landing branches only (`CAPABILITY_LEDGER.md` +2 rows, `CAPABILITY_LEDGER_IDS.txt` +2 lines) | **No** — main: rows 204, RED 62 (`CAPABILITY_LEDGER.md:100,109`); branch: rows 206, RED 64 |
| The log line "landing M-4 journey 4 …" | `session/HANDOFF_LOG.md` on landing branches (22:29 IST on v1, 22:41 IST on v2) | **No** (main's log ends at the 18:52 IST journey-2 line) |
| #246 (v1) | GitHub: `CLOSED`, `mergedAt: null`, created 2026-09-25T16:59:30Z, closed 17:10:49Z (`gh pr view 246`) | — |
| #247 (v2) | GitHub: `CLOSED`, `mergedAt: null`, created 17:11:29Z, closed 17:23:08Z (`gh pr view 247`) | — |
| CI on the module | #246 run 36164277629 and #247 run 36165553696, both `failure`; check runs on each head: `shard 3 of 6|completed|failure`, `success-condition (the oracle)|completed|failure`, `the door (libration-door)|completed|failure`, the other five shards, vitest and the deterministic checker `success` (`gh api …/commits/<sha>/check-runs`) | The module has **never run green on CI**: `gh run list --branch` is `[]` for the 4547, 4559 and 4561 branches |
| Shard-3 cure (a test-fixture change: `FakeProvider.close()` shuts the listener down first; `test_living_loop.py` +21/−1; no product byte) | `claude/shard3-isolation-4561` @ `755d8797` | **No.** Undoored: door 4568 is briefed (`exchange/session-prepared-2026-09-25/briefs/shard3-isolation-DOOR-4568.md` on the evidence branch); no report found at `2f494d79` |
| G-J4-d cure (`worker.py` +18/−1: `if conn.closed: raise psycopg.OperationalError(...)` inside `beat`'s `organ()`; witness `test_worker_seams.py::StandingWorkerReconnects`, +129) | `claude/worker-db-restart-4559` @ `f3051bc2` (one commit on `96a6c051`) | **No.** Undoored: door 4564 briefed (`…/briefs/worker-db-restart-DOOR-4564.md`); no report found; no CI run |
| Docket lines for all of the above | D25-ev:286–296, 313–333 (evidence branch only) | **No** |

**Net.** Everything the journey *drives* is on main; every piece of *evidence* that it works — the module, its door, its maker report, the corrected J-4 row, the two new gap rows, and both cures — is on branches. The third cut is "prepared" (D25-ev:333) and not pushed as a branch at 23:30 IST.

---

## 2 · Journey 4's legs, and the failure paths, in the four columns

**How I applied the columns (conservative reading, stated).** PROVEN needs a door that drove it *and* the evidence on main. No journey-4 leg can be PROVEN today, because the witness and door 4553 are on branches only. Two more facts hold for every leg: door 4553's runs were on macOS (OpenSSL 3.6.3, Python 3.14.3 — DOOR-4553.md:259), and the module has only ever run on CI's Linux red (§1). Where an underlying mechanism has its own GREEN row on main, I name it separately.

### 2a · The legs (from the module's own markers, `test_journey_4_maintainer_recovers.py` on the branches)

| leg | column | what exists | what is missing |
|---|---|---|---|
| ⓪ the campus as the maintainer finds it (module :237–250) | **BUILT, NOT PROVEN** | Door 4553: "HOLDS. Red under s18, s19, s20, s28 and my d15" (DOOR-4553.md:23). On main the routes are witnessed in isolation by `test_health_seam.py` (`test_healthz_answers_WITHOUT_a_session` :215, `test_healthz_LEAKS_NOTHING` :223, `test_the_honest_picture_REFUSES_without_a_session` :261, `test_no_beat_ever_recorded_reads_as_ABSENT_and_not_as_zero` :356) | The module is not on main. No ledger row cites `test_health_seam` (`grep -c test_health_seam` over main's ledger → 0). The API runs as `TestClient`, never as a process (G-J4-b RED) |
| ① the boot (:252–275) | **BUILT, NOT PROVEN** | A real OS process (`python3 -m packages.spine.worker --once`): exit 0 naming the gaps; a `SPINE_LOCAL_TSA_DIR` without `tsa.cnf` gives exit 1 and no beat. Door: "HOLDS. Red under s01, s02, s12, s16, s21" (:24). On main only in-process: `test_living_loop.py:1650` calls `worker.main(["--once"])` inside the test; `test_worker_seams.py:260` says "in-process"; the broken-authority refusals are `test_worker_seams.py:123, :139, :209` (row I-5 AMBER, `CAPABILITY_LEDGER.md:238`; `test_worker_seams` is on the `HEDGED` list, :30–37) | Not on main. **No test on main starts the worker as an OS process** (`git grep 'spine\.worker'` over `packages/spine/tests` finds only a Dockerfile string at `test_health_seam.py:913`). The boot names three seams, not "every" one: door 4553 A6, "The page lane's on-call contact is not named at boot" |
| ② the restart — a worker SIGKILLed mid-pass (:277–306) | **BUILT, NOT PROVEN** | Door: "HOLDS. Red under s03, s04, s04b and my d06" (:25). On main, strand recovery is witnessed in-process (`test_stale_clock.py`; journeys map :648–650) | Not on main. Door could not verify line 283's "nothing `understand.*` staged": "No sabotage isolates it" (:261). A worker dying between routing and drafting has "no automated recovery" (`worker.py:204-209`) |
| ③ the model outage (:308–379) | **BUILT, NOT PROVEN** | Four cards `triage_review` / `transport_error` / `needs_operator`, the durable breaker opens, 911 line elevated, 0 connections under the open breaker, a human's ratification routed by a mind-less beat. Door: "HOLDS. Red under s05, s06, s07, s22, s23, s24, s32, s33" (:26) | Not on main. **Red on CI's Linux twice** (§1). Cause (maker 4561, undoored): the fixture's "dead" provider answers the first connect on Linux ("`answered=200` of 200" before the cure; "`refused=200` of 200" after). The provider is a local fake; L-S2 on main: "Witnessed only on a stand-in … The last real-provider record is 2026-08-26" (AMBER, `CAPABILITY_LEDGER.md:122`) |
| ④ the sends stop and resume (:381–452) | **BUILT, NOT PROVEN** (the freeze refusal alone is **PROVEN**) | Door: "HOLDS. Red under s08, s09, s10, s25 and my d02, d07, d08, d09, d10" (:27). **PROVEN on main, in isolation:** R-S7.freeze GREEN (`CAPABILITY_LEDGER.md:277`, door 4522) and R-S7.epoch GREEN (:275, door 4464 and `evals/records/redoor-d122-2026-08-24.md`) | Not on main. The stall is driven by hand through `claim_for_send`/`proceed_to_wire` (module :404–422). The claim's CAS is never exercised (door A1: d14 stays green). A forged approval goes unseen (A3: d01 green). Fake wires only (ruling 71), and **a running worker wires no provider at all** (`worker.py:2201-2206`: "so `run_forever` gets neither and nothing sends before a provider") |
| ⑤ the standing process, stopped (:454–477) | **BUILT, NOT PROVEN** | A real `--interval 1` process beats twice; SIGTERM → exit 0 and "beat: stop requested — finishing the current organ"; the mark stands still and the age grows. Door: "HOLDS. Red under s11, s17, s27 and my d11 … and d16b" (:28) | Not on main (on main the stop is the in-process flag; journeys map :633–635). Door A10: "⑤'s standing-still check is a sample". The watcher is **NOT STARTED** (G-J4-c RED) |
| ⑥ the release path, in this process (:479–498) | **BUILT, NOT PROVEN** as a leg | `infra/migrate.py`'s `capture` equals the campus's `schema_migrations`; `main()` refuses without the word and without the owner DSN. Door: "HOLDS. Red under s13, s29, s30" (:29). **The runner itself is PROVEN in a local container** by door 4447 on main: `SPINE_TEST_WORKER=4447 python3 -m unittest packages.spine.tests.test_migration_release` → "`Ran 18 tests in 36.499s`" / "`OK`", PostgreSQL 18.6 in a container (`evidence/doors/u2-landing-floor-2026-09-24/DOOR-4447.md:78-82`) — though no ledger row carries it | Applying the release to a deployed database is **NOT STARTED**: G-J4-a RED (:203); the image ships no `infra/` or `db/` (`Dockerfile:104-113`); the deploy workflow's migrate job refuses in both branches (`deploy-gate-a.yml:96-103`, ending `exit 1 # remains a refusal until the ruled shape replaces this step`). Door 4447 could not verify "The runner under the production posture: a non-superuser owner, RDS, …" |
| ⑦ the authority, the restart, the stranger (:500–555) | **BUILT, NOT PROVEN** | A restarted process with the local TSA; the export GREEN in the published CLI's own process with CA and head pinned; the rewritten walk `RED [canonical]`. Door re-ran it by hand: "`GREEN: 6 anchored card(s); all 53 events covered and verified against your CA bundle(s) (head pinned and reached)`", and one flipped byte gave "`RED [canonical]: event seq 45 …`" (:129–131) | Not on main. The OpenSSL hedge: "CI's OpenSSL 3.0.x … I did not observe CI" (:259); the module is not yet on `HEDGED` (an owed checker change — maker §4, door A5). Local test authority only (I-5 AMBER); the production signer is G-I-6g WAITS-FOUNDER (:211) |

### 2b · The failure paths

| failure path | column | the evidence |
|---|---|---|
| Model outage | **BUILT, NOT PROVEN** | Leg ③. Also, maker 4561's open concern 1 on **main's** own witness: "The living loop's dead-wire witness was almost certainly passing on CI against a live wire … **This is inferred from the probe and not measured on that test.**" |
| Database restart | On main it **fails**. Its cure is **IN PROGRESS**. Main's J-4 row is **CLAIMED, NOT SUPPORTED** (§6) | Door 4553 drove it on the real worker: "For 50 s after the database came back, reading every 5 s, the mark stood at `12:32:36.951866`"; "52 `beat:` lines carried `OperationalError` … **0 lines** said "reconnecting""; "**So it is so on the real worker, both for a killed connection and for a restarted server, and past `BACKOFF_SECONDS = 30`.**" (:160–167). The cause is `beat`'s per-organ `except Exception` (`worker.py:1527-1528`) and the mark's (`:1615-1618`), so `run_forever`'s `except WORLD` (`:2089`) never fires from a live beat. The cure `f3051bc2`: its maker reports red on main ("the mark stood at 2026-09-25 17:12:28.563883+00:00 for 60 s") and green on the cure ("`Ran 2 tests in 82.713s`, `OK`") — the maker's runs, undoored, never on CI |
| The worker stopped | SIGTERM clean stop: **BUILT, NOT PROVEN** (leg ⑤). Anyone noticing: **NOT STARTED** | G-J4-c RED: "A watcher on `last_beat_at` that pages on a stopped beat" (`CAPABILITY_LEDGER.md:205`); `worker.py:218-220`: "nothing anywhere WATCHES this column". Once 4559 lands, maker 4559 concern 1 applies: "A stop during a backoff is now reachable and is not honoured promptly" (no unit yet) |
| The sends stopped and resumed | Freeze refusal: **PROVEN** (R-S7.freeze). Resume with nothing lost or doubled: **BUILT, NOT PROVEN** (leg ④). A claimant dying with its lease, a send crash mid-fan-out, a repeatedly refused item: **NOT STARTED**. A real send from a running process: **NOT STARTED** | G-A10-a RED: "`resume_send` and `mark_ambiguous` wired into the beat, a claim reaper and a visible dead-letter, on provisional thresholds" (:176); `worker.py:192-203` names them unwired; SC-P4.live-delivery is SCOPE-PHASE-4 (:321); ruling 85: the SES domain is his act and "Twilio waits for the pilot shape" (`exchange/RULINGS_2026-09-24.md:838-866`) |
| A broken authority | **BUILT, NOT PROVEN** | Leg ①'s refusal as a real process (branch). On main, in-process: `test_worker_seams.py:209` `test_a_BROKEN_authority_refuses_BEFORE_any_connection`; I-5 AMBER; the module is `HEDGED` |
| A stranger's verification after recovery | **BUILT, NOT PROVEN** | Leg ⑦ |
| A database restore | **NOT STARTED** | G-A15-d RED: "A restore inside the anchor cadence: a restore target and the re-execution legs" (:195); `evals/run_evals.py:175-183`: exit-drill "WAIVED … There is no deployment, no infrastructure to rebuild and no restore target" |

---

## 3 · Operational readiness — what it would take to run this for a campus

### 3a · Per capability

| capability | column | evidence |
|---|---|---|
| The one container image (`Dockerfile`, a sealed file) | **BUILT, NOT PROVEN** | `Dockerfile:1-123`: API, heartbeat and intake worker share one image, `python:3.14-slim`, non-root. Static checks only, no ledger row: `test_health_seam.py:800-882` (pins match, test dep not installed, non-root, three commands one image). **No CI job builds it**: `git grep -i docker` over `ai-code-gates.yml` and `door.yml` → nothing. The only recorded build is the blind investigation at `82c10592` (2026-09-01): "docker build EXIT 0 … /healthz 200" (`exchange/blind-investigation-2026-09-01/FABLE-RECORD.md`, F-42). Interpreters differ: the image is 3.14 (`Dockerfile:58`), CI is 3.12 (`ai-code-gates.yml:53`), the doors ran 3.14.3 |
| The API as a real process (uvicorn) | **BUILT, NOT PROVEN** | `Dockerfile:123` CMD. G-J4-b RED: "A process-level E\* test: uvicorn and the worker as real processes (not `TestClient`), ending in the CLI's verdict" (:204). Main's J-4 row: "No door ran a uvicorn process". No test on main starts uvicorn |
| The heartbeat worker as a real process | **BUILT, NOT PROVEN** | Only the branch module (legs ①②⑤⑦) and the 4559 witness run it as a process; on main every process-entry test is in-process (§2a ①) |
| Survives a database restart | On main it **fails**; its cure is **IN PROGRESS** | §2b |
| Liveness mark and the operator's health read | **BUILT, NOT PROVEN** | The mark: `worker.py:1463-1484`, `test_living_loop.py:1578`. The read: `console_api.py:512-586`, `test_health_seam.py:261-436`. Neither has a GREEN ledger row (J-4 AMBER) |
| A watcher, a staleness alarm, a page on a stopped beat | **NOT STARTED** | G-J4-c RED; `infra/cloudwatch.tf:59-64`: "NAMED OPEN, NOT BUILT: §IV-A step 9's "one staleness alarm on `last_beat_at`" …" |
| Paging a human | The seam is **BUILT, NOT PROVEN**. A real pager is **NOT STARTED** | I-10 AMBER (:243). `paging.py` header: "A page row therefore claims only that the LAW ran — the trigger fired, the row and seal exist, the ack clock is live — never that anything physical was sent". The page organ is skipped whole without a calendar window (`worker.py:1593-1604`) |
| Logs | Process logging is **BUILT**; an operated log pipeline is **NOT STARTED** | `worker.py:2146` `logging.basicConfig(level=logging.INFO, format="%(message)s")`; one line per beat only "when something moved or something failed" (`:2048-2059`). CloudWatch group `/ecs/spine-heartbeat`, 90 days, "**90 IS A BUILD GUESS, not a ruled number**", in unapplied text (`fargate.tf:22-28`) |
| Alarms | **NOT STARTED** | One alarm in unapplied text, `api_5xx` (`cloudwatch.tf:33-57`), to an SNS topic with no subscriber: "Until then: alarms land on the topic and the topic has no subscriber" (:30–31) |
| Infrastructure as code (App Runner, Fargate, RDS, S3 Object Lock, Secrets Manager, network, IAM, ECR) | The text is **BUILT, NOT PROVEN**. Any deployment is **NOT STARTED** (ruled Phase 2) | `infra/README.md:3-6`: "Every file in this directory is REVIEWED TEXT awaiting his §II items + his go word … It is STRUCTURALLY UN-APPLIABLE"; `infra/gate.tf:29-40` (a validation no value passes). Never planned or applied. Once, on 2026-09-01, `tofu validate` was green and `tofu fmt -check` exited 3 (FABLE-RECORD F-76). I-12 is SCOPE-PHASE-2: "Cloud (AWS/ECS, Gate A): "REVIEWED TEXT, NOT AN ACT". It is not an integration in Phase 1 (ruling 85)" (:245) |
| The deploy workflow | **BUILT**, inert, never run | `gh run list --workflow deploy-gate-a.yml` → `[]`. `gh variable list` names only `DOOR_EFFORT`, `DOOR_HARD_TIMEOUT` and `DOOR_MODEL`, so no `GATE_A_OIDC_ROLE_ARN` is set; `gh secret list` names only `CLAUDE_CODE_OAUTH_TOKEN`, `DOOR_APP_ID` and `DOOR_APP_PRIVATE_KEY`. **Even when wired, it cannot complete a deploy**: `migrate` exits 1 on both paths (`deploy-gate-a.yml:96-103`), and `deploy` needs it (`:107`). Open, read by me and not driven: F-34, a single-architecture `docker build` (`deploy-gate-a.yml:80`) for an ARM64-pinned Fargate task (`fargate.tf:37-40`). `git log` shows `Dockerfile`, `fargate.tf` and this workflow unchanged since 2026-08-23 |
| Migrations at deploy time | The runner is **PROVEN** in a local container (door 4447). At deploy it is **NOT STARTED** | §2a ⑥. The path from CI to the private RDS is an "OPEN SEAM, NAMED" (`deploy-gate-a.yml:87-92`) |
| Backups and PITR | **NOT STARTED** | `rds.tf:46-55` (unapplied text): 14 days, "**14 IS A BUILD GUESS, not a ruled number**" |
| Restore and the exit drill | **NOT STARTED** | G-A15-d RED; the exit-drill waiver (`run_evals.py:175-183`) |
| WORM retention (S3 Object Lock) | **NOT STARTED** | `s3_object_lock.tf` (unapplied); COMPLIANCE mode; the retention variable has no default: "HIS WORD" (`variables.tf:24-28`) |
| Secrets | Five names are **BUILT**; runtime seating is **NOT STARTED** (his hand) | `secrets.tf:31-59`, names only, "There is NO aws_secretsmanager_secret_version resource in this tree and none may ever be added" (:12–13). The code reads `SPINE_DATABASE_URL` and `SPINE_TENANT_ID` at boot (`worker.py:2148-2149`). The health read reads only whether the key is present (`console_api.py`, `mind` field docstring) |
| TLS and DNS | **NOT STARTED** | `apprunner.tf:88-101` (unapplied); the DNS records are his |
| A real model provider in the loop | **BUILT, NOT PROVEN** | L-S2 AMBER (above). Without the funded key the mind is `unconfigured` (module ① asserts the gap line) |
| Real SMS and email from a running process | **NOT STARTED** | `worker.py:2201-2206`; ruling 85 |
| A real time-stamp authority | **WAITS-FOUNDER** | G-I-6g (:211). The local test authority is I-5 AMBER |
| More than one campus | **NOT STARTED** (I found no row for an orchestrator) | `worker.py:222-230`: one tenant per process; "multi-tenant scheduling is an orchestrator's job" |
| CI (the oracle) | Runs on every PR | `ubuntu-latest`, Python 3.12, six shards, node 22 (`ai-code-gates.yml:40-108`). Branch protection requires `success-condition (the oracle)` and `the deterministic checker`, with `required_approving_review_count: 0` and `enforce_admins: true` (`gh api repos/librationhq/platform/branches/main/protection`). It never builds the image. Two gate-checks are waived (judgment-invariants, exit-drill; CI log lines 274–275) |
| The release path of the record — the freeze and the stamp (the founder's) | The stamp ran once, as a rehearsal. The re-freeze is his act | `crucible/boot.sh:61` `CRUCIBLE_TIP="08dd6252b91221e1bf3d869c32a9caad0a805a5d"`, landed by `5cfa88f8`: "stamp: the rehearsal freeze at 08dd625 writes the tip and the manifest's hash table (#163)", 2026-09-12. Its body says later landings "make `--verify` refuse until the re-freeze the docket names before the crucible pass opens". I did not run `boot.sh` (walled). This freezes the record; it is not a product release |

### 3b · The deployment story, plainly

**The record says the platform has never run anywhere but a developer's machine and CI, and every measurement I could make agrees.** In the record's words: "Nothing is deployed. Gate A has not been built, let alone executed." (`crucible/BOOK_II_THE_RATIFIED_DESIGN.md:2059`, measured at `2f492a5`), and the oracle's own waiver, printed on every CI run: "There is no deployment, no infrastructure to rebuild and no restore target" (`evals/run_evals.py:177-178`). By ruling, AWS/ECS "stays Phase 2" (ruling 85, `RULINGS_2026-09-24.md:838`), and Phase 1's timed floors run "on the pinned small box" (ruling 96, `:1315-1330`).

Where it has run, per the record:
- the founder's macOS machine, with Postgres in per-worker Docker containers (every door and maker run cited here);
- GitHub Actions `ubuntu-latest` runners, for CI;
- one local `docker build` and container boot (2026-09-01, FABLE-RECORD F-42);
- maker 4561's Linux harness in Docker Desktop's VM (MAKER-4561, "Not CI's machine").

What I measured:
- the deploy workflow has zero runs;
- there is no cloud variable or secret on the repository (names only; §3a);
- `Dockerfile`, `fargate.tf` and the workflow are unchanged since 2026-08-23.

What I could not check: any cloud account. I have no access, and it is out of bounds. "Never deployed" is therefore the record's claim, consistent with everything measurable from here, and not proven absolutely.

### 3c · Never exercised, anywhere in the record

- The API as a process in any test.
- The image built by CI (it was built once by hand, on 2026-09-01).
- `tofu plan` and `tofu apply`.
- The deploy workflow.
- The migration runner against RDS or under the production role.
- Backups, PITR, a restore, the exit drill.
- A real SMS or email send from a running worker.
- A real TSA from the worker.
- A real model provider inside a rehearsal (the last real-provider record is 2026-08-26).
- A physical page.
- A staleness alarm.
- A kill harness mid-send (AC-10).
- The intake worker as a deployed process (it has no task definition: `fargate.tf:12-16`).
- An ARM64 image.
- Journey 4 green on CI.
- A standing worker recovering from a database restart. That has been exercised only on a branch, by its maker.

---

## 4 · What an operator sees at 2 a.m., and what they cannot see

**Sees:**
- **`GET /healthz`** (public) answers `{"status": "up"}` and nothing else. Its own docstring: "A green `/healthz` is fully compatible with a campus whose database is gone and whose worker has been dead for days." (`api/app.py:1249-1289`)
- **`GET /api/console/health`** (operator session) returns `db_reachable`, `last_beat_at`, `last_beat_age_seconds`, `provider_breaker_open`, `spend_ceiling_reached`, `spend_this_month_usd` and `mind` (`console_api.py:401-586`). The age is a number with no threshold: "AN AGE IS A FACT; A THRESHOLD WOULD BE A VERDICT." (:437). With the database fully down, the route answers 500, because the session gate itself reads the database: "The blunt operational signal for a dead database is this route 500-ing, and the runbook should say so." (:405–415)
- **The worker's own output:**
  - at boot, the anchoring, pin, calendar and wires lines on stdout and the mind's gap line on stderr (`worker.py:2156-2209`);
  - then one JSON line per beat, only when something moved or failed (`:2048-2059`);
  - `beat: the world failed (…) — reconnecting in 30s` (`:2090`), which on main is **never reached** by a database death inside a beat;
  - `beat: stop requested — finishing the current organ` (`:2110`).
- **The console's gated lists:** the escalations (last-inch tasks, high-need first; leg ④) and the quarantine.
- **Pages:** rows with channel `seam`, never a physical page (`paging.py`).
- **CloudWatch, if Gate A were ever applied:** the heartbeat log group and one 5xx alarm to a topic nobody subscribes to.

**Cannot see:**
- **A stopped or wedged worker, unless someone reads the age.** Nothing watches `last_beat_at` (G-J4-c; `worker.py:218-220`). On main, after a database restart, the worker process stays alive, logs an `OperationalError` line every beat, and its mark never moves (door 4553 Q1). No page is sent.
- **Work that silently never finishes:** an item `claimed` forever (no reaper), an item refused every beat (no dead-letter), an ambiguous send (terminal, with no reconcile) (`worker.py:192-203`; G-A10-a).
- **Whether anyone was reached.** A running worker has no wire, so nothing sends at all (`worker.py:2201-2206`). In the tests, delivery states are a fake's.
- **Metrics.** None is emitted. The staleness alarm "needs an emitted metric or a scheduled probe that only exists once something runs" (`cloudwatch.tf:59-62`).
- **A last inch that stays walked.** The next sweep re-opens a task a named human resolved (G-J3-e; door 4553 Q2).

---

## 5 · Open findings (verbatim) and owners

**On the landing branches (not on main):**
- **G-J4-d** (RED; identical on v1 and v2): "A standing worker survives a database restart: a world failure inside a beat reaches run_forever's reconnect (today beat's organ isolation catches it, every organ reports OperationalError on every beat and the mark never moves again — maker 4547's probe, 40 s observed)". *Owners:* maker 4559's cure; door 4564 (briefed, no verdict found); the hand lands it.
- **G-J3-e** (RED, v2 text): "A last inch a named human walked stays walked: today the next sweep opens a NEW task for the same person on the same notice (0091's partial index; `derive_unreached` still reads the `failed` row as unreached), and for a high-need person the any-hour page arm would page again — read from paging.py by maker 4547 and door 4553, not driven (0 pages and 0 on-call contacts on the J-4 rehearsal's campus). Whether a walked task counts as reach may be canon's (ARCHITECTURE.md's guard terminal names "a named human who accepts the last-inch task")". *Owner:* the founder's reading of PR-19 first (the evening note §4, `exchange/HANDOFF-2026-09-25-evening.md` on `claude/land-records-8v2-2026-09-25`), then a product unit.
- **J-4 row, v2 text** (AMBER), in part: "The process names the unconfigured seams its boot line lists, and a model outage is handled; a database restart under a standing worker is not (door 4553 drove it: a killed connection and a restarted server, past BACKOFF_SECONDS = 30)." *Owner:* the hand, at the third cut (D25-ev:333).

**Door 4553** (`DOOR-4553.md`, branches only). "## BLOCKING / **None.**", verdict `SAFE`. Its advisories, headings copied:
- "A1. Two things are walkable and not walked. Neither is claimed, so neither blocks; the maker's brief lists "claim leases"."
- "A2. "LEGS NOT WALKED — the tree cannot walk them" is not true of G-J4-b."
- "A3. A forged approval goes unseen (d01 green)."
- "A4. No expired notice is walked (d03 green)."
- "A5. The suite-integrity guard is blind to a borrowed `setUpClass`, in both directions (question 3)."
- "A6. The proposed J-4 row and G-J4-d are true to the module and to the row's law, with three corrections."
- "A7. The proposed G-J3-e overstates what was measured and misses the record."
- "A8. The map conflicts with journey 5's landing by construction."
- "A9. The comment on line 382 overstates what `sent` holds."
- "A10. ⑤'s standing-still check is a sample."
- "A11. The doctrine's signal (S2) is not established for any sabotage."

Owners: A5 and A11 are the hand's (checker changes under ruling 64; the E\* append). A1, A3 and A9 are cures to the module (a maker). A6 and A7 are the ledger text (the hand; applied in v2).

**The CI records door on #246** (review by `libration-door[bot]`, `CHANGES_REQUESTED`, 2026-09-25T17:08:59Z; meta line "model served: claude-haiku-4-5-20251001, claude-opus-5; effort requested: xhigh"). Its grounds:
- "**B1 — the banner names a file that does not exist.**"
- "**B2 — a landed ledger sentence is refuted by the door copy landed beside it.**"
- "**B3 — the J-4 row asserts a capability its own new sentence and its own door deny.**"
- "**B4 — a hedge stripped: "would page" landed as "measured".**"
- "**B5 — a universal that exceeds its cited witness.**"

Verdict: "RECORDS REFUSED". *Owner:* the hand. D25-ev:315 accepts all five.

**The CI records door on #247** (`CHANGES_REQUESTED`, 17:23:52Z). Its grounds:
- "**B1 — BLOCKING.** Commit `5be8218d` / PR §2: "eight legs, in the module's own order" followed by an enumeration that inverts legs ② and ③ against the module's own order, omits leg ⑥ (the release path) entirely, and counts one of leg ④'s refusals as a leg to reach eight."
- "**B2 — BLOCKING.** Commit `f9831ee0` / PR §1: "with nothing configured (**every missing seam named**, its beat recorded)" — the universal that the carried door report A6 measured false …"

Verdict: "RECORDS REFUSED". *Owner:* the hand. D25-ev:321 accepts both for the third cut.

**Shard 3 red** on #246 and #247 (§1). *Owners:* maker 4561's cure (`755d8797`) and door 4568 (briefed, no verdict found). The maker's verdict: "No module leaks into another. The red is not caused by test order. It comes from Linux versus macOS, and it lives in a test fixture, not in the product."

**Maker 4561, open concern 1** (a finding about **main**): "The living loop's dead-wire witness was almost certainly passing on CI against a live wire. … This is inferred from the probe and not measured on that test." *Owner:* the hand, to brief a unit if wanted.

**Maker 4559, open concerns** (opening words copied):
1. "A stop during a backoff is now reachable and is not honoured promptly."
2. "Under `--once`, a connection that dies mid-beat now exits non-zero".
3. "The beat that noticed the death is not logged as a beat."
4. "The ceiling (the `ponytail:` line): a half-open socket, with no RST and no FIN, is not detected."
5. "Journey 4's docstring goes stale once both land."
6. "CI is not observed."
7. "The hedge."

*Owners:* door 4564 weighs them; follow-up units are the hand's.

**On main, unchanged:**
- **G-J4-a** RED: "U2d: ship `infra/migrate.py` in the image, or state the host prerequisite (door 4447 A2)". Shipping it in the image edits the sealed `Dockerfile`, so it is the founder's.
- **G-J4-b** RED (quoted in §3a).
- **G-J4-c** RED (quoted in §2b).
- **G-A10-a** RED (quoted in §2b).
- **G-A15-d** RED (quoted in §2b).
- **The owed `HEDGED` pin** for the journey-4 module (maker §4; door A5): a checker change, the hand's.

**Not carried by any ledger row that I found:** FABLE-RECORD F-34 (a single-architecture image for an ARM64 task) and F-42 (nothing builds the image between arcs), both 2026-09-01. `git grep -i 'ARM64|buildx|F-34'` over the ledger, both dockets, `fix_plan.md`, `infra`, `.github`, `DECISIONS.md` and `FORKS.md` returns only `fargate.tf:38`. *Owner:* the hand, to decide whether to row them. A fix touching `Dockerfile` is the founder's (sealed).

---

## 6 · Documents that claim more than the bytes prove

1. **Main's J-4 row** (`exchange/CAPABILITY_LEDGER.md:220`): "The process names every unconfigured seam at boot, and model outage and restarts are handled."
   - "restarts are handled" is false for the database half (door 4553 Q1).
   - "every unconfigured seam" is refuted by door 4553 A6 ("The page lane's on-call contact is not named at boot").
   - The corrected text exists only on the branches. **This row is wrong on main today.**
2. **The journeys map:**
   - `evidence/maps/journeys-2026-09-24.md:605`: "The process is restart-tolerant";
   - `:623`: "`worker.run_forever` reconnects on `damper.WORLD` failures";
   - `:687`: "**Database restart: handled** (reconnect loops)".

   All three are false for a database death during a beat (door 4553: "The journeys map's "Database restart: handled (reconnect loops)" … is false").
3. **`packages/spine/worker.py` on main:**
   - `:334`: "A world failure must not kill the standing process — it reconnects";
   - `:2066`: `run_forever` "RECONNECTS on a world failure".

   Both hold only for a failure outside `beat` (at `_connect`). Inside a beat, the per-organ catch at `:1527-1528` swallows it (door 4553 Q1 cites `worker.py:1527`, `:1617`, `:2089`).
4. **`packages/spine/tests/test_living_loop.py:296-297`** (`FakeProvider.close`): "A later connect is REFUSED". Maker 4561 measured it false on Linux ("`answered=200` of 200"). So main's dead-wire witness may pass on CI against a live wire (inferred, not measured).
5. **`infra/README.md:9-10`** names "`GATE_A_REVIEW_SHEET.md` at the repo root" as the founder-facing walkthrough. It is absent on main and absent from main's history (`git log origin/main -- GATE_A_REVIEW_SHEET.md DEPLOY_RUNBOOK.md` printed nothing). I did not search walled paths or the vault.
6. **`infra/README.md:150-155`** predicts "`fmt`/`validate` green". FABLE-RECORD F-76 drove `tofu fmt -check` to "EXIT 3" on 2026-09-01. The three files are unchanged since; I did not re-drive it.
7. **`Dockerfile:10-21`**: "three services, one digest". Deployed as written, that digest is single-architecture while the Fargate task is ARM64 (F-34, read, not driven).
8. **The brief, and D25-ev:317**, read the shard-3 diff backwards (correction 2 above). D25-ev:333 records the correction.

**Stale in the other direction (they claim less than the bytes):**
- `exchange/THE_HANDOFF.md:309-311` says `boot.sh` "is not stamped" and still holds the placeholder. Main's `crucible/boot.sh:61` carries the 2026-09-12 rehearsal stamp (#163).
- `evals/run_evals.py:178-179` (a sealed file) says IaC "does not exist yet". `infra/*.tf` has existed as un-appliable text since `2ec50c62` (#28, 2026-08-23).
- The module's own "LEGS NOT WALKED — the tree cannot walk them" is untrue of G-J4-b (door A2).
- The journeys map's "the production worker **never anchors**" (`:609`) predates `main()`'s local-TSA wiring (I-5).

---

## 7 · Could not verify (and who owns resolving it)

- **Door 4564's verdict on `f3051bc2` and door 4568's on `755d8797`.** Only their briefs exist at `2f494d79`. *Owner:* those doors; then the hand.
- **CI on either cure.** Neither branch has a run, and I may not open a PR. *Owner:* the hand, at the third cut.
- **CI's OpenSSL 3.0.x path for leg ⑦** (the hedge of doors 4506, 4510 and 4553). *Owner:* a door that records a CI run.
- **Maker 4561's inference about main's dead-wire witness.** *Owner:* a unit the hand may brief.
- **F-34 and F-76 as of today.** I read them from the 2026-09-01 record, and the bytes they rest on are unchanged since 2026-08-23 (`git log`). I ran no `docker build` and no `tofu`. *Owner:* the hand.
- **Any cloud account's state.** No access, and out of bounds. *Owner:* the founder.
- **Whether `GATE_A_REVIEW_SHEET.md` or `DEPLOY_RUNBOOK.md` exist in the vault.** Walled. *Owner:* the founder.
- **Which door, if any, drove `test_health_seam`.** No ledger row cites it, and I did not trace its history. *Owner:* the hand.
- **The intake worker's process behaviour, and uvicorn's logging configuration.** Not examined.
- **The door-4553 original in the orchestrator's scratchpad.** Not opened; I read the landed copy.
- **Any figure from a run.** I ran no test; every such figure is copied from its runner.

---

## 8 · Cost, and my slips

- **Tokens:** the session counter read 14,987,734 left at my first read and 14,623,042 left at my last read before writing. That is **364,692** by difference: a context-token counter, not a bill.
- **Tool uses:** about 113, counted by hand (±5). There is no machine counter.
- **Wall time:** from 23:22:50 IST (my first command's `date`) to the end clock appended below, read by `date` in the writing command.
- **Nothing delegated.** I spawned no agents.

**Slips, disclosed.** All were in read-only commands, and none touched the repository.
- One command chain began `cd /private/tmp &&` before a `gh pr view --repo …` (the `cd` was unnecessary).
- zsh's `:e` modifier ate two `git show $B:exchange/…` refs and a loop's `"$b:exchange/…"`. Each printed a failure or an empty file; I caught each by the exit code or `wc`, and re-ran it with the ref quoted.
- An `echo ======` failed on zsh's `=` expansion.
- The first CI-log fetch failed on terminal escapes (exit 1, empty file) and was re-run with `--allow-escape-sequences`.

**Scratch files.** I wrote working copies into the session scratchpad, which the orchestrator's session shares (door 4553's header names the same session id):
- the directories `j4/`, `j4v2/`, `main/`, `infra/` and `cloud/`, which hold only my files;
- at its root: `THE_HANDOFF.md`, `MAKER-4559.md`, `MAKER-4561.md`, `review-246.md`, `review-247.md`, `reviews-24{6,7}.json`, `checks-<sha>.txt`, `shard3-1081*.log`, `docket-ev*.md`, `docket-{checkpoint,land-records}*.md` (three empty) and `evbranch-files.txt`.

I cannot prove that none of those root names existed before I wrote them.

**End clock (read by `date` in the writing command):** 2026-09-25 23:41:12 IST
