*Saved verbatim by the orchestrating hand from worker 4931's SubagentHandback message (the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 09:47 IST, 2026-10-11. Disclosure: the text below is the investigator's own; nothing added or removed.*

# INV 4931: RET-1/RX-2 installation unit

Clock: 2026-10-11 04:14:44 UTC (`date -u`). Tips: main `a2eed0dfb` (the same as local origin/main; I did not fetch), C `e884b36e9`, T `820f50b88`. This is a report only. I made one read-only Docker query (`docker image inspect` on the pinned image) and two version reads on the host Python. I started no container, ran no test and fetched nothing. I opened no walled path, and no search printed a walled line. P = C:`exchange/session-prepared-2026-09-25`. A sha below is the first 16 hex characters of `shasum -a 256`.

## 0. Corrections to the brief and to INV-G
1. **The brief names the wrong SQL.** 187,643 B / `5403b7b9…` is the first cut, and it was **refused** (P/doors/…PRODUCT-SOURCE-DOOR:5 "REFUSED for product source readiness"; the R2 door lists it at :33 as "Refused original SQL"). It survives only in C commit `4296bd953` (re-hashed: 187643 B, `5403b7b9…`). The accepted successor is in `migration/`: **206,470 B / `9ac2ae95…`** (R2 door:28). The backend binds only that file (backend:113).
2. **Main has 128 migrations, not 129.** At `a2eed0dfb`, `db/migrations` holds 128 files totalling 973,880 B, the same as at `f05c1bc6`, and `db/` has no diff between the two commits. 0129 exists only on unlanded branches, and two units claim it: `0129_notification_activation_store.sql` (8 store/act1-store branches) and `0129_member_web_attempts.sql` (fd1c-python-4855/4908).
3. **The installation has run once.** On 2026-10-03 (worker 41, port 5542) all 128 baseline migrations exited 0. The Python preinstall then failed at phase LOAD with `RET1_PREINSTALL_DRIVER`, before CONNECT. R2 and the postchecks were never reached (P/investigations/CODEX-RET1-U4-FULL-INSTALLATION-RUN-2026-10-03.md:5–7; its result door:5 "installation/product/fixture readiness is REFUSED"). Still unrun: the R5 runner, the R2 SQL, the postchecks and every witness.
4. The backend is at P/source/ret1-u4-fixture-2026-10-03/ret1_owned_backend.py. INV-G's citations :63, :364 and :369 are confirmed there.
5. P/doors holds **28** CODEX-RET1-* files, not eight. I could not find the hand's list of eight, so the table carries the ones that bear the load.
6. The postchecks are not private. They are `postcondition()` in the ordinary file `launch-r2.py:37–96`.

## 1. Pieces

| Piece | Path | Bytes / sha | Door: verdict |
|---|---|---|---|
| Python tree: 6 modified main files + 4 new `packages/spine/retention/*` | P/source/ret1-rx2-report-2026-10-03/tree; MANIFEST.json | 14285 / 74c459df8b93dfaf | PRODUCT-SOURCE-R2 (18887 / 659af78dd192d5d3):5 "Qualified PASS / SOURCE READY at this finite correction scope." |
| SQL successor | …/migration/UNALLOCATED.sql | 206470 / 9ac2ae9518f10b79 | same door |
| Report witnesses r4: 9+11 = 20 methods, the "20/71" | P/witnesses/ret1-rx2-report-lifecycle-r4-2026-10-03 | contract 27465 / 06d123d5fc040731 | REPORT-WITNESS-R4 (4507 / 7ae2926e639127ff):5 "PASS for the sole r3 source-predicate correction." |
| Completion witness r5: 6 files, 71,412 B; 7 methods | P/witnesses/ret1-u4-completion-r5-2026-10-03 | test 9142 / 288c6d409bd5e5e6 | COMPLETION-WITNESS-R5 (12030 / 8d0ef12b56bbcef3):5 "SOURCE_READY for the limited B01–B07 baseline source subset, subject to separately qualified setup and an explicit runtime dispatch." |
| Owned backend R3 | P/source/ret1-u4-fixture-2026-10-03/ret1_owned_backend.py | 33934 / 98f793dca1bca587 | INSTALLER-R3 (10757 / e1a34b06921a4c6a):5 "SOURCE READY FOR A SEPARATELY BOUND NATIVE INSTALLATION QUALIFICATION." |
| Runner R5 | …/legacy_seed_runner_r5.py | 29833 / 1874398e1963963e | R5-DIRECTORY (5379 / 5040a63d8fda80fd):7 "SOURCE-QUALIFIED" |
| Seed; allocator | …/preinstall_seed.py; …/case_allocation.py | 2774 / 0b63417159389878; 6890 / 41053e0311632b40 | LEGACY-SEED-SOURCE (9757 / 8fbfa6ae50b0e22f):5 "SOURCE READY" |
| Launcher + postchecks | P/source/ret1-u4-installation-invocation-2026-10-03/launch-r2.py | 12715 / 58105f3ee8cc44d7 | INSTALLATION-INVOCATION (11060 / 73c3cb89d086fea1):5 "READY FOR ONE SEPARATELY BOUND ROOT DISPATCH". The 10-03 run used it up. |
| The 10-03 run | (row above) | — | FULL-INSTALLATION-RESULT (14080 / 1a3b3e7920917373):5 "FAILED" |
| Driver | — | — | DRIVER-LOAD-ONLY-R4-RESULT (9052 / 57717686550b6da6):5 "QUALIFIED PASS" |
| Image `sha256:be00fbbf…`: tag `libration-ret1-u4-local:20261003-a`, arm64, 501,567,239 B, **present locally** (C9) | recipe P/source/ret1-u4-backend-2026-10-03 | — | IMAGE-RESULT (8288 / 103688391dbb9939):5 "PASS — observed finite image construction only." |
| Fixture adapter | …/fixture_adapter.py | 81691 / 074ecee81b02901f | FIXTURE-CURES-R2 (15536 / 905ff1fdc31bd63c):5 "NOT READY". Root later accepted it at source level, but "Six product-bound branches remain UNBOUND" (C:exchange/PRESUMED_RULINGS.md:3274). |
| Baseline manifest (pinned at backend:96) | P/investigations/CODEX-RET1-U4-BASELINE-INSTALLER-INVENTORY-2026-10-03.json | 36819 / ddb88213c582ab11 | — |
| Private invocation; custody file | records omit the location on purpose (prep:15) | 167078 / ce301ed350efcd2c; 772 / b7ddf0f370c6c525 (prep:19–20) | none |

**What "accepted, source-only, unrun" means.** A different checker read the bytes and found no defect within the named scope. Nothing was imported, nothing was parsed by PostgreSQL, nothing was executed, and no door grants a run. The R2 door:11–13 says it "does not arm a run, prove SQL installation…". Three rows in the table are executed facts instead: the image build (PASS), the R4 driver import (PASS) and the 10-03 installation (FAILED).

## 2. Installation, from the source

**What the host must have:**
- The Docker client `/usr/local/bin/docker`, talking to `unix:///var/run/docker.sock` (backend:65). Here that path is a link into Docker Desktop.
- `/opt/homebrew/bin/python3` (backend:429). Here it is 3.14.3.
- psycopg 3.3.4 binary: 105 files plus 2 metadata files, pinned at a user-site path under the account home (backend:142,151). Version 3.3.4 is present; I did not check the file hashes.
- Host port 5501+worker (backend:155).
- The pinned image (backend:63), checked as arm64/linux, user 70:70 (backend:340). The backend never pulls (`--pull never`, :318).

**The order of installation (backend:332–395):**
1. Check that the names it will create are absent; create a labelled volume.
2. Run `initdb` in an init container with `--network none`; the fixture password goes in on stdin (:360–361).
3. Create the network and the server container.
4. Wait for `pg_isready` through `docker exec`.
5. Run the 128 baseline migrations through `docker exec psql`. They must match the f05c1bc6 manifest: 128 files, 973,880 B, `count==128` (:99), and exactly 129 SQL files in the config (:101).
6. Run the Python preinstall over **host TCP 127.0.0.1:port** (runner:378). It seeds four legacy births and the case allocation.
7. Run the R2 SQL.
8. Run the postchecks through `docker exec` (launch-r2.py:56–95). They require PostgreSQL 180006, the `retention_private` schema, the three signatures (`spine.register_report_source(uuid,uuid,uuid,uuid)`, `spine.prepare_due_report_act(uuid,uuid,bigint,bigint)`, `spine.report_retention_work(uuid)`), twenty synthetic tenants with `activated_at` null, and four legacy joins with no backfill.

The backend refuses to start without two admission JSONs whose verdict is `SOURCE_READY_FOR_NATIVE_QUALIFICATION` (:68–92); in its own words, "Matching a hash is not acceptance" (:38). R2 needs `CREATE EXTENSION plpython3u` (SQL:13), so main's `pgvector/pgvector:pg18` fixture cannot install it.

**The network construct.**
- backend:364: `self._run('network','create','--internal','--label',label,self.network,…)`
- backend:369: `self._create(self.name,label,'--network',n,'--publish',f'127.0.0.1:{self.port}:5432',…)`

**Why the two cannot both hold.** An `--internal` bridge has no route to the host network. Docker programs no port mapping for a container whose only network is internal: the publish request stays in HostConfig, and the effective `NetworkSettings.Ports` stays empty. On Docker Desktop the host cannot reach container IPs at all, so with no publication there is no host path. That is Docker's documented behaviour as I know it. I did not re-read the docs (no fetch), and nobody has measured it here. ACT's R2 run observed exactly this shape: publication requested, effective Ports empty, `Connection refused` (P/investigations/CODEX-RET1-HOST-TRANSPORT-GAP-2026-10-05.md:15). Because readiness and the baselines go through `docker exec`, the fault would show only at the preinstall CONNECT, after about seven minutes of baselines (the 10-03 run took 412 s to reach that point, RUN:27).

**Smallest correct construct.**
- Drop `--internal` at :364, leaving a labelled bridge for the one instance, and keep the publish bound to 127.0.0.1.
- Before the first baseline, check that `container inspect` shows `NetworkSettings.Ports` exactly `5432/tcp → 127.0.0.1:<port>`.
- Then make one authenticated host psycopg connection with the runner's identity query. That is the gap record's own boundary (:21).

What this gives up is egress denial for the container (`plpython3u` is untrusted). For host Python that denial never held anyway (ACT apparatus plan door:59). The gap record says it "neither authorizes deleting --internal nor asserts that changing that flag is sufficient" (:21), so a checker must judge the change against the isolation promise.

## 3. The private invocation

**What the records say:**
- "SOURCE/OPERATION PROPOSAL FROZEN; UNARMED pending different N/root qualification and a separate exact root dispatch" (prep:5).
- "Root's present charge authorizes this preparation/private custody, not a run" (:9).
- "The remaining authority gap is therefore an explicit once-only root dispatch after independent packet qualification and resource reservation. No new founder policy choice is established." (:11)

**What the invocation does.** It keeps the 128 baselines, R2, the nine modules, the driver closure, and public-U3 set to false. It rebinds the R5 runner, a fresh fictional instance and fresh paths. Its launcher "changes only CONFIG_PATH, CONFIG_SHA and OUTPUT constants from launch-r2.py" (:32). It adds a supervision procedure (:36).

**What a maker can rebuild.** Every input is in the ordinary record: launch-r2.py, CONFIG.json, both admission files, the R3 manifest, the baseline manifest, R5 and main's migrations. Nothing in the invocation is beyond reconstruction; the only unique thing about it is custody of those exact bytes. My inference, not a recorded reason, is that it was kept private because such files carry absolute paths that name the account (launch-r2.py:7,9; backend:142).

**Answer.** The N/root qualification is a control over the custody and dispatch of *that* packet. The general rule behind it is the hand's, not the founder's. A continuation of PR-298 (PRESUMED_RULINGS, the section timed 2026-10-03 13:39:52 UTC) says: "Any later full installation needs coherent reviewed successor/config/admission bindings and a separate exact dispatch." PR-298 is a presumed ruling, which the founder can strike. So a maker building its own fictional invocation from the source is a different act. Under PR-298 it still owes a different checker's review and one exact dispatch by the orchestrator. **It does not wait on the founder, and it must never seek out the private file.**

## 4. Founder dependencies
- PROG:622 (committed 2026-09-30, `e8e08a56c`): "Depends on: his ratification of the retention values (72)."
- SET:78 (PR-210; SET was created 2026-10-01, `d09a27814`): "RX-2 builds its performers and is not blocked on him; a real campus's schedule is ratified at its seating with counsel." SET:158 lists the dependency as "—".
- Ruling 209 (C:exchange/RULINGS_2026-09-30.md:488, recorded 2026-10-01): "Every number is registered … and binds the fictional campus only." It replaces ruling 72's weekly ratification. PRESUMED_RULINGS:3096 adds: "founderR209 for provisional fictional retention numbers, PR-210 for the one-schedule engineering disposition".
- **SET and ruling 209 are later than PROG:622 and supersede it.**
- **The values are provisional and fictional-only** (`fictional_schedule.json`, 2514 B / a358116c…, which reads `"decision": "R209/PS110-113"`):
  - report_content: 2,592,000 s (30 days) from first receipt.
  - ai_prose: on the source clock.
  - intake_metadata: 604,800 s (7 days); performer UNBOUND.
  - reporter_identity: 2,592,000 s after the card closes; performer UNBOUND.
  - exercise: 2 s.
  - Eleven other classes: UNBOUND.
- **Reserved to him, and untouched by an installation:**
  - a real campus's schedule (SET:184 D-5; SET:207 act 13);
  - counsel before any real erasure (SET:206 act 12);
  - activation.

  The installation uses no provider, account, deployment or paid act.

## 5. The smallest honest unit

**The SQL is kept in `exchange/` by design.** The Python tree names product paths, but the SQL's header reads "UNALLOCATED … Source-only, T3; no migration number" (SQL:1–2). SQL-HANDOFF:7 says "the artifact remains off the product/canon cliff in exchange. No migration number, production activation, executable fixture or backend installation is selected here." **So the unit is an installation qualification in `exchange/`, not a product landing.**

**Steps (one maker, a different checker):**
1. Branch off `a2eed0dfb` and write only under `exchange/ret1-install-<id>/`. `db/` and the tree's six main files are unchanged since f05c1bc6 (C5, C6), so the f05c1bc6 bindings still hold byte for byte.
2. Write a new backend file, R4, that carries the construct fix and nothing else. R3 stays as accepted.
3. Write a fresh fictional config, admissions, instance and output home.
   - Use a worker id that no other runner uses; the gate's shards start at 1 (db_util:21–23).
   - The launcher is launch-r2.py with its three constants changed.
4. One dispatch runs the 128 baselines, the R5 preinstall, R2 and the postchecks. A setup failure counts as neither a pass nor a fail (T closeout:109).

**Acceptance evidence:**
- the effective Ports line;
- the identity returned by the host connection;
- every native exit code;
- the postcheck JSON;
- the removal of all four created resources, plus a listing showing they are gone (the 10-03 door:9 records that absence as UNOBSERVED);
- then a door.

**Ledger rows: none move.**
- G-A15-c stays RED until the mechanism exists on main (LEDGER:81, :199).
- G-A15-d and G-FM-4 (LEDGER:200, :221) need RX-5, and RX-5 has no plan (PROG:632–636).
- J-4 is already AMBER (LEDGER:225), and its restore leg is unbuilt.

A native r5 run is a second unit. It needs a compatible owned `db_util`, a case allocation and installation receipts (completion HANDOFF:31). The most it can yield is preservation results for B01–B04 and B07, plus possible reds at B05/B06 that point at a later product cure.

**The unit must not:**
- seek the private invocation, or reuse its paths or the consumed 10-03 attempt;
- touch a provider, pull an image, or edit P's frozen files;
- touch another worker's resources;
- write to `db/migrations/` or `packages/`;
- claim a deployment, an activation or a ledger move.

## 6. Effort and risk
1. **PostgreSQL has never parsed R2** (R2 door:14–15). It declares 68 functions, 39 triggers and five PLPython bodies. It adds a `uuid` import, about which SQL-CURES-R2:107 says "the original four-body backend assumption is insufficient". Expect cycles of failure and cure, each with its own door.
2. **Landing R2 on main would break every test that inserts a report.** This is from reading, not from a run.
   - `ret_ordinary_report_birth` fires AFTER INSERT on spine.reports and is ENABLE ALWAYS (SQL:968–969).
   - It calls `ingress_auth`, which refuses any superuser session user (SQL:357–359, `OV_TENANT_REFUSED`).
   - Main's tests connect as the superuser `postgres` (db_util:27).
   - 37 direct report inserts sit in 18 files under `packages`: 17 test or harness files plus `intake.py` (C7).
3. **Numbering.** STORE and FD1c both claim 0129. The backend is hard-bound to f05c1bc6, 128 files, 973,880 B and 129 SQL files (:96–113), so whichever 0129 lands first forces a rebinding and a fresh review, and R2 has never been tried on top of either. T closeout:108 adds: "one migration-bearing unit at a time".
4. **The shared ACT allocation (prep:11)** was Codex root's reservation of one native run slot ("Root reserves port55442/native slot", PRESUMED_RULINGS:4539), not a Docker resource. I found no record of its release; T closeout:3 says "No next runtime is armed." The physical limits are:
   - a Docker daemon shared with other workers (the backend refuses foreign names and labels, :276–308);
   - a port collision with `db_util` if the two use the same worker number (both use 5501+worker).
5. **Tied to this Mac.** The hard-coded host paths mean this cannot run in CI, and upgrading psycopg breaks the driver pin.

## 7. Not established
- Docker's measured rule for `--internal` with publish.
- Whether R2 installs.
- Whether the 105 driver files still match their pins.
- Whether the ACT allocation was released.
- Which eight doors the hand listed.
- Who "N" is.
- Whether the private bytes still exist (not searched).
- How either 0129 interacts with R2.
- Whether any founder ruling requires egress denial (I did not repeat the search; INV-G's C18 found none).

## Commands
- C1: `git log --oneline -1` in main, C and T; `git rev-parse --short main origin/main`
- C2: `wc -c` and `shasum -a 256` over the source, fixture, witness and invocation directories and the RET1 doors
- C3: `grep -n -m1 '\*\*'` on each door
- C4: `git -C C show 4296bd953:…/UNALLOCATED.sql | shasum -a 256` (then `| wc -c`)
- C5: `git ls-tree -r -l <a2eed0dfb|f05c1bc6b> db/migrations/ | awk` gives `128 973880` for both; `git diff --name-status f05c1bc6b a2eed0dfb -- db/` is empty
- C6: `git diff --stat f05c1bc6b a2eed0dfb --` over the six tree paths and `packages/spine/retention/` is empty
- C7: `git grep -n -i -E 'INSERT INTO +(spine\.)?reports' a2eed0dfb -- packages | wc -l` gives 37; with `-l`, 18 files
- C8: for each branch, `git ls-tree --name-only <b> db/migrations/ | grep -E '/01(29|3[0-9])'`
- C9: `docker image inspect --format '{{.Id}} {{.Architecture}} {{.Size}} {{json .RepoTags}}' sha256:be00fbbf…` (exit 0)
- C10: `python3 -I -c` reading `sys.version`; `importlib.metadata.version('psycopg' / 'psycopg-binary')`
- C11: `git show a2eed0dfb:exchange/CAPABILITY_LEDGER.md | grep -n` for the rows; `sed -n '67,82p'` for the definitions
