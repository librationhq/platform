*Saved verbatim from the report of door 8328 on DB-APPLY-READINESS-RACE; nothing below this line is added or removed.*

#8328 door r2: DB-APPLY-READINESS-RACE on main e9eee22d2

Worker 8328, the signing door of DB-APPLY-READINESS-RACE, stream L, root 6319; the same reader's second reading; run as Opus 5.5 at high effort, as the brief states. I built none of this unit. My first reading (worker 8327, `W/8327/FINAL.md`) is a working read on main 8e90377c0, a main that is gone; it signs nothing, and this report stands alone. Each of its findings that still holds is repeated below, marked "re-run" or "carried, inputs unmoved". Began 2026-11-15T03:59:59Z (`W/8328/STARTED`; my first command checked the brief's digest, 2b144b66ae00fbf6…, equal, and the second wrote STARTED). Where I worked: my own clone `~/Work/libration-worktrees/dbr-sign-8327/clone`, now on a local `main` at e9eee22d2 (porcelain 0), a new merged worktree `merged2` (e9eee22d2 merged with TIP, merge commit `5bf938a`, local only), and `W/8328/`. Nothing written in E, in H or on any origin; nothing pushed; no `codex/*` ref read. My only container: `spine-intake-test-pg-8328`.

The package this report signs, as root's dry printed it and as my own dry printed it:

PACKAGE 4197098435e418b7

- `git ls-remote https://github.com/librationhq/platform.git` at 04:00Z: main `e9eee22d2a44c7ce…` (read in full), `claude/db-apply-readiness-8322` `8b04398b357a93e3bead153b730c543d35a0e0cc` (TIP, unmoved). Merge base of TIP with main: `4c3a9b289`. Root's CHECK (`E/check-console.txt`): every pre-merge refusal passed on main at e9eee22d2, register entry 66 next.
- At the close (04:09:12Z) `ls-remote` read the same main e9eee22d2 and the same TIP.
- **The unit in one paragraph** (the evidence is in the items below): the change moves only the readiness wait of the db-apply leg into `wait_for_spine`, which asks `spine` over the container's socket and then over TCP on 127.0.0.1 in the same attempt. On this image the temporary server listens on no TCP address, so the new wait is true only on the server that stays. My first reading drove the fault (main's wait, run from the host as the leg runs it, returned true on the temporary server in 1 of 20 starts and the next statement met `FATAL:  the database system is shutting down`) and the cure (TIP's wait never true while the temporary server answered, in 30 starts and in a held-open case). Every other function and every statement after the wait is AST-equal to main's; the new condition contains the old one. Both the image and the function are unmoved since (item 8), so those drives carry.

## 1. What moved

`git diff --stat 8e90377c0 e9eee22d2` (one commit, RA-1, pull request 417): 17 files, +2740 −25: `ARCHITECTURE_MAP.md`; `db/migrations/0139_the_living_audience_is_compared.sql`; `evidence/doors/ra-1-2026-11-15/DOOR-RA-1-banner-r4-8326.md` and its `README.md`; `evidence/makers/ra-1-2026-11-15/M-RA-1-cure-r4-8298-report.md` and its `README.md`; `fix_plan.md`; `packages/spine/criteria/people.py`; `packages/spine/notify/audience_delta.py`, `draft.py`, `living_audience.py`, `living_candidate.py`; `packages/spine/tests/test_living_audience.py`, `test_living_audience_cure.py`; `packages/spine/worker.py`; `session/HANDOFF_LOG.md`; `tools/landing/manifests/ra-1-recut.toml`.
- Among this unit's four paths: none (`comm` of the two name lists, RA-1's against the unit's over `4c3a9b289..8b04398b3`: 0; and the unit's paths against everything main changed since the base: empty).
- The engine: unmoved. `git diff --name-only 8e90377c0 e9eee22d2 -- tools/landing ':!tools/landing/manifests' evals .github` prints nothing; the only path under `tools/landing` is RA-1's own manifest.
- Inputs of my rows: `db/migrations/` gains 0139, which the db-apply leg applies and `test_migrations` reads, so both are re-run (item 5); `ARCHITECTURE_MAP.md` moved, so the map check is re-run; `fix_plan.md` and the log moved, which the dry reads, so the dry is re-run.

## 2. The texts

- **My dry** on main e9eee22d2 with main's engine, in my clone on a local `main` (porcelain 0 before and after): `/opt/homebrew/bin/python3 -m tools.landing dry --manifest E/db-apply-readiness-race.toml --clone <my clone> --hand <H> --out W/8328/dry --tip 8b04398b357a93e3bead153b730c543d35a0e0cc`, exit 0, 04:01Z, local date 2026-11-15: the PACKAGE line quoted above; 69 banner lines plus 1 blank at `fix_plan.md` line 19 (longest 78); the entry after the log's line 1999; records lane 0 reports in 0 parts; the final maker's report pinned at f3e3bc7ddf9aede6. `W/8328/dry` against `E/out` by `cmp`: the same 8 files, 8 of 8 EQUAL, `DRY-STAMP.json` included. The manifest copy `E/db-apply-readiness-race.toml` is byte-equal to the manifest at TIP (`cmp`).
- **Against the package I read first** (`E/prev-857ec2e155688e09/`, which `cmp` finds byte-equal, file by file, to my first dry `W/8327/dry`), word by word (`difflib` over whitespace-split words): `banner.txt` and `banner-wrapped.txt` 1 changed span each, `0138 (F-3 #405)` to `0139 (RA-1 #417)`, in the engine's measured sentence "it adds no migration, so … stays main's last"; `land-msg.txt` and `dry/land-msg.txt` 2 spans each, the base `8e90377c0.` to `e9eee22d2.` and the same migration span; `log-entry.txt`, `README-doors.md`, `README-makers.md`: 0; `DRY-STAMP.json`: `base`, `package` and three text digests. Every one is a generated line (a base, a count the engine measures, a digest). Every hand sentence (the title, `what_it_is`, `what_it_does_not_do`, `checker_moves`, `what_does_not_change`, the merge note, the basis statement) stands byte-equal to the package I read first.
- Hand sentences that speak of main, a base or a number, re-read against e9eee22d2: the unit's added lines (`git diff -U0 4c3a9b289 8b04398b3`, grep for `0138|0139|138|139|main|last migration` and the two main shas) name `main()` the function only, twice; none names main's state, a migration count or a main sha. "it adds no migration" and "no … migration … moves" stay true. The engine's "0139 (RA-1 #417) stays main's last" is true of e9eee22d2.
- Carried, inputs unmoved (the hand sentences byte-equal, the code they describe blob-equal, item 3): my first reading's text findings. The comment above the wait no longer says it asks for "THE PROPERTY IT ACTUALLY NEEDS" (which my drive showed false); what stands is true of TIP and of this image. Two LEDGER findings, A2 and A3.

## 3. The merged tree

- The unit's four paths in `merged2` (e9eee22d2 + TIP) against `merged` (8e90377c0 + TIP), by `git rev-parse HEAD:<path>`: `db/apply_harness.py` 63ae4fed8b0d both; `packages/spine/tests/test_migrations.py` 8d6121bb224b both; `exchange/CHECKER_CHANGES.md` 5b76983dba09 both; the manifest 08da277d3c17 both. RA-1 touched none of them (item 1).
- No path changed on both sides (item 1). The register's `register-append` row is exercised by a clean merge; the dry's console prints for it: `exchange/CHECKER_CHANGES.md: main's file whole, then the unit's 15 lines over `4c3a9b289` whole, no line dropped; a generated landing note numbers the entry`, and CHECK names register entry 66 next.

## 4. Ruling 241, A59, the rest

- The installed screen `W/6319/tools/r241_screen.py`: its sha256 equal to the one the brief names (`shasum -a 256`, compared whole); the pin file the brief names (`W/6319/pins/dbr2-e9eee22d2-…`) hashes to the sha256 the brief names (`4a86edf4…`, compared whole). (Re-run.)
- `--textfile` over each text, against my clone at main e9eee22d2, with both pin flags (`W/8328/scratch/screens.sh`, outputs `W/8328/scratch/r241-*.txt`): every run exit 0 and every output holds the brief's pin line (`grep -cF` 1 in each). Failing hits, all PRIOR, NEW 0 in every text: `banner-wrapped.txt` 2; `banner.txt` 2; `land-msg.txt` 3; `dry/land-msg.txt` 3; `log-entry.txt` 1; `README-doors.md` 2; `README-makers.md` 1; the manifest 1 (`db-apply-readiness-race.toml:63`, the PRIOR root measured). The same counts as on 8e90377c0.
- Over the unit's range (`<clone> 8b04398b3 --frm 4c3a9b289`, both pin flags): exit 0, pin line present, `FAILING HITS: 6 | by class: {'BRANCH-MESSAGE': 1, 'PRIOR': 5}`: BRANCH-MESSAGE in commit message 1 (`78d48248e`) line 8, length 24; PRIOR at `exchange/CHECKER_CHANGES.md:3897`, `:3898`, `:3902` and the manifest `:63`. No NEW row.
- `person_terms.py` (re-run): range mode `4c3a9b289..8b04398b3`: `person terms: NEW 0, INHERITED 0, over 26 new object(s)`; `--file` over the 8 package texts, the manifest copy and the one save: `person terms: NEW 0 in 9 file(s)`.
- The two counts, carried, inputs unmoved: the range `4c3a9b289..8b04398b3` is the same pair of commits I counted at 8327 (204 added lines, 0 beginning with a plus sign, 0 quoted header paths), equal to root's; TIP and the merge base are unmoved (`ls-remote`, `git merge-base`), so the diff's bytes are the same.

## 5. Runs

On `merged2`, `SPINE_TEST_WORKER=8328`, `PYTHONDONTWRITEBYTECODE=1`, markers absent and the oracle check 0 before each:
- `packages.spine.tests.test_migrations` whole (it holds the witness, and it reads `db/migrations`, which moved): re-run. 3.14.3, 04:00Z: `Ran 14 tests in 3.486s`, `OK`; 3.12.14 (`W/6406/venv312/bin/python`): `Ran 14 tests in 3.991s`, `OK`.
- `python3 tools/archmap.py --check` (re-run; the map moved): `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- `db/apply_harness.py` whole, once (re-run; the migration corpus moved): `W/8328/scratch/harness8328.py` imports the merged tree's `db/apply_harness.py` unedited, sets `CONTAINER` to my `spine-intake-test-pg-8328` from the calling process (the file's fixed name is shared), and calls its `main()`; 3.14.3, start 04:00:21Z, oracle 0 and both markers absent before it. The log: 139 migrations applied, the last `• applied 0139_the_living_audience_is_compared.sql · sha reconciled …`, then the closing line `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`; `HARNESS-EXIT 0 duration 511.2s`. The harness removed its container (`docker ps -a` lists none of mine after).
- Carried, inputs unmoved, with the command that shows it: the witness's bites (main's logic red `5 != 11` and `True is not false`; the maker's sabotage S3 red; my sabotage D red; my sabotage E green, A1) ran on main 8e90377c0 at 02:29Z; their inputs are the test module and the harness, blob-equal (item 3), and the class reads no migration. The AST comparison (only `main` differs at top level; the 351 statements after the wait, the 6 before the `try`, and the `finally` AST-equal) ran in my first reading on the harness at main and at TIP: `git rev-parse e9eee22d2:db/apply_harness.py 8e90377c0:db/apply_harness.py` gives 821dad0969a2bf74 twice, and TIP's blob is unmoved. The shard deal: the unit adds no test module, so CI's six shards are the same with or without it (shown on 8e90377c0 in my first reading); RA-1 added two modules (`test_living_audience`, `test_living_audience_cure`), so the positions on e9eee22d2 differ from those I listed then, and I did not re-derive them.

## 6. The saves and the record

- No bridge (ruling 330): main's own gate and CI are the route.
- The unit's glob matches one save in H's record folder, `M-DB-APPLY-READINESS-RACE-8322-report.md`, the manifest's `final_maker` path (`exchange/session-2026-10-11-claude/M-DB-APPLY-READINESS-RACE-8322-report.md`). Its sha256 (re-run) f3e3bc7ddf9aede614311b36180a87ba2d4e382b723f605197ca8d86601a12fb equals this dry's `DRY-STAMP.json` `final_maker`. What I checked of it, carried with that digest unmoved: its first line is the unit-form header, one empty line follows, and the rest equals `W/8322/FINAL.md` byte for byte (33,764 bytes); its last line is `COMPLETE`; I read it whole as a claim and re-derived what this signing rests on.
- The two record checks, by program: the manifest has no `[[decisions]]` rows, so no DOOR- save is owed beyond this report; the manifest states no opening line for its glob. No mismatch.
- Every commit the texts name is on origin: TIP `8b04398b3` is the head of `claude/db-apply-readiness-8322` (`ls-remote`), with `78d48248e` and `a5046c0d8` its ancestors (`git cat-file -e` in my clone, fetched from origin); `4c3a9b289` and `e9eee22d2` are on main.

## 7. Anything the landing made false

Where I looked: the unit's added lines (item 2's grep), the manifest's fields, the register entry, the comment and docstring of the wait, the witness docstring, the 8 package texts, and the engine's measured sentences. RA-1 adds a migration and product modules; nothing in the unit speaks of either. The only sentence whose truth moved is the engine's own "stays main's last", which the engine re-measured (0139). No finding.

## 8. The leg on this main

- The harness run: item 5.
- My drives of the fault and of the cure (first reading, items 2 and 3 there; summarised in the head of this report): carried, inputs unmoved. They rest on the image and on `wait_for_spine`. The image, by `docker image inspect pgvector/pgvector:pg18 --format '{{.Id}}'` now: `sha256:2ba9ca5f2e7daa0f…`, the id I drove and whose entrypoint I read (line 297 `-c listen_addresses=''` for the temporary server; line 311 its fast stop; line 384 `exec "$@"`; the sample configuration's `listen_addresses = '*'`). The function: `db/apply_harness.py` blob 63ae4fed8b0d at TIP and in both merged trees (item 3).

## 9. Ruling 64, restated

The file is unmoved since I read it (`git rev-parse` of `db/apply_harness.py` at main 8e90377c0 and e9eee22d2: 821dad0969a2bf74 both; at TIP 63ae4fed8b0d), so the table of my first reading stands: every refusal the leg made before the wait (`docker info`, egress probe, pull, `docker run`), at it (a 30-second step timeout; ninety attempts ending in `` db-apply: ✗ the scratch `spine` database never answered ``) and after it is the same, at the same place, AST-equal; one case that passed at main (the socket answers, TCP never does) now waits and, after ninety attempts, refuses with the same line; nothing that refused at main passes at TIP.

In the ruling's terms:

no check is weakened and none is bypassed.

## BLOCKING

**None.**

## Advisory

- **A1. ADVISORY (witness gap; carried, inputs unmoved: test module blob 8d6121bb224b, harness blob 63ae4fed8b0d): the stand-in classes an empty `-h` as TCP.** `packages/spine/tests/test_migrations.py`, `TestScratchReadinessWait._drive`'s runner: `tcp = host is not None and not host.startswith("/")`.
  - My sabotage E (`"-h", "127.0.0.1"` changed to `"-h", ""` in `wait_for_spine`) left all four tests green (first reading, 02:29Z). On the real image `psql -h ""` connects over the Unix socket: in seven containers, `SELECT coalesce(inet_server_addr()::text, 'unix-socket')` sent with `-h ""` returned `unix-socket` each time. The temporary server serves that socket, so that edit would bring the race back while the witness stayed green, and no end-to-end run refuses it (a whole harness run rarely meets the window).
  - Cure for root to weigh, not owed by this landing: have the stand-in assert the TCP call's host is `127.0.0.1`. Not a block: no code in the unit is wrong; the witness is weaker than it reads.
- **A2. LEDGER (wording; carried, bytes unmoved): the "checker moves" texts leave out the instrument that moved.** `tools/landing/manifests/db-apply-readiness-race.toml:73` to `:75` and `exchange/CHECKER_CHANGES.md:3899`. The engine's own refusal text asks `checker_moves` to say what instrument moved (`tools/landing/checks.py:311` to `:312`); the instrument is `db/apply_harness.py`. The same entry's "What changed" names it, and precedent entries use the same form, so no reader is misled about the code. Class: wording; reason: an "only" that omits the moved instrument.
- **A3. LEDGER (wording; carried, bytes unmoved): moved comment lines narrate history.** `db/apply_harness.py:678` to `:684` at TIP ("`pg_isready` IS A PROXY…", "The gate failed with … on a loaded machine"), above a function that never calls `pg_isready`. Main's lines 699 to 705 moved unchanged, not new text. Class: narration (A54); reason: moved, not authored by this unit.
- **A4. ADVISORY (behaviour, outside the unit's power; carried, image id and function blob unmoved): the cure rests on one property of an image CI pulls by tag.** `db/apply_harness.py:165` (`IMAGE = "pgvector/pgvector:pg18"`); TIP 688 to 693 state the property.
  - Driven in my first reading: with the entrypoint edited so its temporary server listened on 127.0.0.1 and held open by a 15-second init script, TIP's wait returned true on that temporary server. Its condition contains main's, so it is never weaker than main's wait: no weakening, no bypass. But a future image that changed the entrypoint's line 297 would quietly bring the race back.
  - The property is in the upstream entrypoint's own comment ("does not listen on external TCP/IP"), and the comment above the wait states it. A digest pin, or a one-line check that the temporary server has no TCP listener, would make a change loud; that is a new decision, not this unit's.
- **A5. ADVISORY (observation; re-run): the leg's length on this host.** This reading's one whole run took 511.2 s at e9eee22d2 with only my screens beside it. Under load in my first reading one run took 1,714.0 s against the oracle's 1,800-second bound on the leg. CI's whole oracle steps on main's three push runs before e9eee22d2 took 371 to 1,087 s per shard. The length is the probes' and the host's, not the wait's.
- **A6. ADVISORY (re-run): the dry console's code-diff figure differs by 40 bytes between root's clone and mine** (70,921 and 70,881; at 8e90377c0 it was 67,763 and 67,723) while all 8 package files are byte-equal. It enters no text. Not investigated.
- **A7. ADVISORY (carried; `packages/spine/tests/db_util.py` unmoved by RA-1): `db_util.py:221` to `:228` waits on `pg_isready` and then sleeps 2 s**, which the same temporary server can satisfy. Outside this unit; the maker named it; not driven.
- Dropped from my first reading: nothing. The neighbour note changes: RA-1 has landed and GATE-PIN-ONLY did not land (its pull request 418 closed unmerged, per the brief), so no neighbour shares a path with this unit now; entry 66 is next.

## Could not verify

- CI's runners: nothing of mine ran on Linux; my drives ran on this arm64 host's Docker VM against the local image; CI pulls the tag for linux/amd64, so the entrypoint CI runs is not proven byte-equal to the one I read; the race's rate on CI is not measured.
- The `-h ""` reading in A1 was measured against the server that stays; that it would reach the temporary server rests on its being the Unix socket.
- The image's `pg_hba.conf` rule for 127.0.0.1 was not read.
- The 3.12 run is the macOS venv, not CI's Linux 3.12.
- Rows left to CI, named: `test_fictional_register`, `test_pii`, `test_suite_integrity`, `test_tenancy_guard`, and RA-1's two new modules (not this unit's).

## Waits and slips

- No wait: GATE-ACTIVE and HOLD-READERS-6319 were absent at every reading (03:59:59Z, 04:00:21Z before the harness, and 04:09:12Z at the close).
- Slip: the brief asks that the first command write STARTED; my first command checked the brief's digest and listed W/8328 (03:59:50Z), and STARTED was written nine seconds later.

SAFE
