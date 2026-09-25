# DOOR 4553 — M-4, journey rehearsal 4 of 5: the Maintainer, recovering a failed system (maker 4547)

Written 2026-09-25 at 12:43:09 UTC (read in the writing command). Door: worker 4553 (Opus 5.5, xhigh). I spawned no agents, made nothing in the unit, and wrote nothing in any checkout. What I used: the throwaway worktree `<scratchpad>/4553/wt`, detached at the tip (created, removed, re-created once for one more sabotage, removed again; `git worktree list | grep -c 4553/wt` → 0); the container `spine-intake-test-pg-4553` only (removed at the end; `docker ps -a --filter name=spine-intake-test-pg-4553` prints nothing); and `<scratchpad>/4553/` for every driver, diff, run log and probe named below. `<scratchpad>` = `/private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad`.

## The tip and the bytes

- `git fetch origin claude/m4-j4-maintainer-recovers-4547 main`, then `git rev-parse` → `0342281703344fbfb28d2c7e63fd1fd76ceea805`, the brief's tip. `git merge-base` with `origin/main` → `d96e4277c8b1bf72ea762a0dcefe0bf117b00764`, and `git log --oneline -3` shows one commit on it (`03422817 test: essential journey 4 — …`). `origin/main` has since moved to `94a280e3` (journey 5's landing; see A8).
- `git diff --stat d96e4277 0342281…` → `ARCHITECTURE_MAP.md | 3 +-`, `…/tests/test_journey_4_maintainer_recovers.py | 559 +++…`, `2 files changed, 561 insertions(+), 1 deletion(-)`. `--numstat` → `2 1 ARCHITECTURE_MAP.md` and `559 0 packages/spine/tests/test_journey_4_maintainer_recovers.py`. Only the module and the map.
- `python3 tools/archmap.py --check` in the worktree → `archmap-exit=0`, `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`. The map's diff is the count line (`131 files … 125 match` → `132 files … 126 match`) and one list line, `test_journey_4_maintainer_recovers.py`.
- The maker's figures, driven: the module is 559 lines (`git show HEAD:<f> | wc -l`) with sha256 `51e788f53c9acc0bca9853e4bbe0221d0652a5794221522b190be50ed64fed30`, which begins with the maker's `51e788f53c9acc0b`. The map is 1417 lines with sha256 `63118fa7a1d0cf9b0f2732e83153ec49bac6e1231ef22ebb403724c86a17ea24`, which begins with the maker's `63118fa7a1d0cf9b`.
- Discovery was driven by import, never through `main()`, which runs the full sharded oracle. `statespec_shards.discover()` → 126 modules, the J-4 module among them. `partition(m, 6)` (n = `min(6, cpus − 2)` on this 10-cpu machine) → `check_complete` problems `[]`, sizes `[21, 21, 21, 21, 21, 21]`, J-4 in shard 6. That is the maker's line exactly.
- `python3 evals/check_landing.py --base d96e4277… --head 0342281…` → `check-exit=0`. It printed `sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched`, `trailers: ✓ 1 commit(s)` (`0342281 declares: unattended · rulings 89 99 · exchange/RULINGS_2026-09-24.md at d96e427`), `person-data: ✓ clean over 561 added line(s) in 2 file(s)` and `check_landing: ✓ all five checks clean`.
- The module is green on the tip. `SPINE_TEST_WORKER=4553 python3 -m unittest packages.spine.tests.test_journey_4_maintainer_recovers` → `exit=0`, last lines `Ran 1 test in 30.528s` / `OK`. The porcelain was empty afterwards.

## The legs

Every claim in the docstring's legs table was read against the assertion lines that carry it (line numbers are the tip's module). "Route" = an HTTP route through `TestClient` in this process; "process" = a real OS process; "beat" = `worker.beat` in this process; "seam" = a library function driven by hand.

| leg | property (the docstring's claim) and the lines that assert it | refusal and its lines | organ or seam | verdict |
|---|---|---|---|---|
| ⓪ found down (J-4) | report admitted while no worker ran (`_report` asserts `admitted`; `(received, none)` at 250); the read says no beat, mind unconfigured, db reachable, breaker closed (243-247) | cookieless `GET /api/console/health` → 401 (239-241); `/healthz` equals `{"status": "up"}` exactly (242) | routes | HOLDS. Red under s18, s19, s20, s28 and my d15 (below) |
| ① boot (J-4) | `python3 -m packages.spine.worker --once` with only PATH, DSN and tenant: exit 0, anchoring line, wires line, no calendar line, the one-ingredient gap line with its newline, mark set, mind unconfigured, card untouched (263-275) | a TSA dir with no `tsa.cnf`: exit 1, the sentence, mark still null (254-260) | process | HOLDS. Red under s01, s02, s12, s16, s21 |
| ② restart (J-4) | a `python3 -c` process running the real `beat` SIGKILLs itself at its first model call (exit −9, 281); card in `understanding`, nothing `understand.*` staged (282-283); lease released (284-295); next beat `(1, 0, 1)`, `(active, owner_assigned)`, notice `draft` (297-306) | `recovered: 0` (299-303); ONE `understand.pipeline_completed` on the card in ⑦ (522-523) | process, then beat | HOLDS. Red under s03, s04, s04b and my d06 (the setup fact) |
| ③ model outage (J-4) | closed `FakeProvider` behind the production assembler; four cards `triage_review`, `transport_error`, `needs_operator` (320-329); no notice (330-334); breaker outcomes `[False]*4` (335); health read open (337); posture read and receipt elevated (339-347); ratify route 200 and a mind-less beat routes and drafts `(1, 1)` (368-379) | live provider `connections == 0` and `breaker_open` (349-357); cookieless ratify 401 (364-367) | beat, routes | HOLDS. Red under s05, s06, s07, s22, s23, s24, s32, s33 |
| ④ sends stop and resume (J-4, J-3.delivery) | each reachable number handed once across the three beats (432-433); one rail item `executed` (434); rows `gateway_accepted`×2, `failed`, `endpoint_suppressed` (435-439); escalations route high-need first (440-447); walk 200 (448-452) | frozen beat armed 1, one refusal naming FREEZE, item `pending` (393-400); held beat `(0, [], [])` (410-416); woken claimant `EpochStale`, item `pending` (418-422) | routes, beat, and two hand-driven seams (`claim_for_send`, `proceed_to_wire`), disclosed | HOLDS. Red under s08, s09, s10, s25 and my d02, d07, d08, d09, d10 |
| ⑤ standing process stopped (J-4, G-J4-c's field) | `--interval 1` process: two new marks (457-468), SIGTERM → exit 0 and the stop sentence (465-471) | mark equal 1.5 s later, age grown (472-477) | process, route | HOLDS. Red under s11, s17, s27 and my d11 (at 469) and d16b (at 475, the standing-still line itself) |
| ⑥ release path in-process (J-4, G-J4-a) | `capture(db/migrations)` versions == the campus's `schema_migrations` (480-491) | `main()` with an empty environment → "gated release word"; with the word, no DSN → "SPINE_MIGRATE_DATABASE_URL" (492-498) | seam (`infra/migrate.py` imported), disclosed | HOLDS. Red under s13, s29, s30 |
| ⑦ authority, restart, stranger (J-4, I-5) | process with `SPINE_LOCAL_TSA_DIR`: exit 0, no "anchoring unconfigured", the pin sentence, mark moved (501-509); `_skeptic`: route export as a file, GREEN in the CLI's own process, `--ca` and `--head` pinned (510); story in order, counts (1, 1), moves, walk by `human`/`dean-rivera`, `claim.ratified` by the named human before a `route.resolved` (511-536) | walk's `actor_ref` rewritten → CLI exit 1, `RED [canonical]: event seq <walk seq>` (540-555) | process, route, CLI subprocess | HOLDS. Red under s14, s15, s26, s31 and my d04, d05, d12, d13, d17, d18 |

**Faked legs:** none found. The two hand-driven seams (④'s stall, ⑥'s release runner) are named in the docstring's WHICH SIDE OF THE LINE and in `ponytail:` comments; the model stubs and fake wires stand in for providers that do not exist (ruling 71), not for a built mechanism. No leg passes on an empty system: every property leg carries at least one sabotage that turns it red (the table above and the sabotage section).

**The not-walked list against the ledger rows.** Nothing unwalkable is claimed walked: J-4's "restarts are handled" is walked for a worker process (② and ⑦) and not for the database (named, and measured below); J-4's "a send crash and a restore are not" are named; J-3.delivery's refusal → `failed` → last-inch task is walked (④), its ambiguous send, reaper and dead-letter named; G-J4-b and G-J4-c named; G-J4-a walked in-process only and the apply named. Two walkable things are left out (advisories A1 and A2): the claim's CAS (`claim_for_send`'s `AND state = 'pending'`, my d14 green) and the API as a real process (uvicorn 0.52.0 is a pinned, installed dependency, so "the tree cannot walk them" is not true of G-J4-b).

## The sabotages

**The method.** A driver in my scratch folder (`4553/drive.py`) takes one sabotage at a time:
- it applies the diff with `git apply` and asserts that `git diff --name-only` shows that one file;
- it runs the module with `SPINE_TEST_WORKER=4553` and keeps the whole log (`4553/runs/<σ>.run`);
- it takes the last traceback frame inside the module as the red line;
- it restores the file with `git checkout -- <file>`;
- it asserts an empty porcelain before and after every σ.

Each exit code is read from `subprocess.run(...).returncode`, never through a pipe. No σ touched a sealed path, and none was committed.

### The maker's 34, re-driven from its own diffs (`4547/s*.diff`)

| σ | file | exit | red at line (leg) | the maker's line | same |
|---|---|---|---|---|---|
| s01 | `packages/spine/worker.py` | 1 | 267 (①) | 267 | yes |
| s02 | `packages/spine/worker.py` | 1 | 257 (①) | 257 | yes |
| s03 | `packages/spine/worker.py` | 1 | 299 (②) | 299 | yes |
| s04 | `packages/spine/worker.py` | 1 | 281 (②) | 281 | yes |
| s04b | `packages/spine/worker.py` | 1 | 299 (②) | 299 | yes |
| s05 | `packages/spine/api/app.py` | 1 | 340 (③) | 340 | yes |
| s06 | `packages/spine/understand/health_store.py` | 1 | 354 (③) | 354 | yes |
| s07 | `packages/spine/worker.py` | 1 | 376 (③) | 376 | yes |
| s08 | `packages/spine/notify/dispatch.py` | 1 | 398 (④) | 398 | yes |
| s09 | `packages/spine/notify/dispatch.py` | 1 | 419 (④) | 419 | yes |
| s10 | `packages/spine/worker.py` | 1 | 414 (④) | 414 | yes |
| s11 | `packages/spine/worker.py` | 1 | 469 (⑤) | 469 | yes |
| s12 | `packages/spine/worker.py` | 1 | 273 (①) | 273 | yes |
| s13 | `infra/migrate.py` | 1 | 493 (⑥) | 493 | yes |
| s14 | `packages/spine/worker.py` | 1 | 510 (⑦) | 510 | yes |
| s15 | `verifier/verify_libration_export.py` | 1 | 553 (⑦) | 553 | yes |
| s16 | `packages/spine/worker.py` | 1 | 270 (①) | 270 | yes |
| s17 | `packages/spine/api/console_api.py` | 1 | 476 (⑤) | 476 | yes |
| s18 | `packages/spine/api/console_api.py` | 1 | 240 (⓪) | 240 | yes |
| s19 | `packages/spine/api/app.py` | 1 | 242 (⓪) | 242 | yes |
| s20 | `packages/spine/api/console_api.py` | 1 | 244 (⓪) | 244 | yes |
| s21 | `packages/spine/worker.py` | 1 | 269 (①) | 269 | yes |
| s22 | `packages/spine/understand/health_store.py` | 1 | 335 (③) | 335 | yes |
| s23 | `packages/spine/api/console_api.py` | 1 | 337 (③) | 337 | yes |
| s24 | `packages/spine/api/console_api.py` | 1 | 365 (③) | 365 | yes |
| s25 | `packages/spine/notify/restore_reach.py` | 1 | 444 (④) | 444 | yes |
| s26 | `packages/spine/api/console_api.py` | 1 | 529 (⑦) | 529 | yes |
| s27 | `packages/spine/worker.py` | 1 | 467 (⑤) | 467 | yes |
| s28 | `packages/spine/api/console_api.py` | 1 | 244 (⓪) | 244 | yes |
| s29 | `infra/migrate.py` | 1 | 489 (⑥) | 489 | yes |
| s30 | `infra/migrate.py` | 1 | 496 (⑥) | 496 | yes |
| s31 | `packages/spine/worker.py` | 1 | 506 (⑦) | 506 | yes |
| s32 | `packages/spine/understand/pipeline.py` | 1 | 357 (③) | 357 | yes |
| s33 | `packages/spine/understand/pipeline.py` | 1 | 328 (③) | 328 | yes |

34 rows; exit=1 on all 34; the red line equals the maker's table on 34 of 34, and every leg equals the leg it names.

The maker's leg count re-counts from the table above: ⓪ 4 + ① 5 + ② 3 + ③ 8 + ④ 4 + ⑤ 3 + ⑥ 3 + ⑦ 4 = 34.

One note on s19, which returns a second field from `/healthz`. It goes red as a `ResponseValidationError` raised by the product's own `response_model`, not at the module's exact-dict assertion on line 242. My d15 below widens the model instead, and then the module's own assertion is what turns red.

### Mine: 19 one-hunk sabotages (`4553/mine/*.diff`; 15 red + 4 green = 19)

| σ | file | the hunk | result | what it shows |
|---|---|---|---|---|
| d01 a forged approval | `api/console_api.py` | the approve route records `approver_ref="ops-lead"` instead of the session's handle | **green** (`Ran 1 test in 29.090s`, `OK`) | the module never reads `notice.approved`'s actor, and no leg claims it (A3) |
| d02 an unapproved draft put on the rail | `worker.py` | `_arm_approved` arms `state IN ('approved', 'draft')` | red at 397 (④): `too many values to unpack (expected 1, got 2)`, a second refusal under the freeze | the fence refuses the lifts card's unapproved draft, and ④'s one-refusal unpack sees it |
| d03 an expired notice flies | `worker.py` | `_expire`'s sweep replaced by `ended = []` | **green** (`Ran 1 test in 30.663s`, `OK`) | no notice expires in this story, and no leg claims expiry (A4) |
| d04 export bytes altered before the stranger sees them | `api/console_api.py` | the export route rewrites `events[0].actor_ref` to `ops-lead` before serving | red at 510 (⑦): in its own process the CLI says `RED [canonical]: event seq 1 — the canonical bytes do not reflect the event's own columns` | the stranger's process catches altered served bytes |
| d05 the export's trailing event dropped | `api/console_api.py` | the export route serves every event except the last by seq | red at 510 (⑦): `RED [truncation]: the chain head is seq 52, not the pinned head seq 53 …` | the pinned head is what catches a truncation |
| d06 ②'s setup fact | `understand/pipeline.py` | the pipeline start's CAS writes `base = base`, so the card never leaves `received` | red at 282 (②): `'received' != 'understanding'` | the "card in `understanding`" setup fact bites |
| d07 ④ a frozen claim left stranded | `notify/dispatch.py` | when the freeze refuses `claim_for_send`, the item is left `claimed` (1-hour lease) before the raise | red at 400 (④): `'claimed' != 'pending'` | "the item back on `pending`" after the freeze bites |
| d08 ④ the fence's release is a no-op | `notify/dispatch.py` | `_release` returns at once | red at 422 (④): the item is `claimed`, not `pending` | "the item returns to `pending`" after `EpochStale` bites |
| d09 ④ the rail item is never `executed` | `notify/dispatch.py` | the fence's UPDATE sets `state = 'claimed'` | red at 434 (④): `claimed` ≠ `executed` | "one rail item, `executed`" bites |
| d10 ④ each number handed over twice | `notify/send.py` | the SMS wire is called twice per row | red at 432 (④): `['+15550152', '+15550152', '+15550154', '+15550154'] != ['+15550152', '+15550154']` | "each reachable number handed to a wire once" bites |
| d11 ⑤ the read invents a live mark | `api/console_api.py` | the health read reports `now()` whenever a mark exists | red at 469 (⑤): `-15 != 0`; the marks loop is fooled and SIGTERM lands before the handler is installed | ⑤ goes red, but not at the standing-still line; d16b isolates that line |
| d12 ⑦ `notice.dispatched` sealed twice | `notify/send.py` | `_seal` stages `notice.dispatched` twice | red at 522 (⑦): `(1, 2) != (1, 1)` | ⑦'s counts bite |
| d13 ⑦ the ratification sealed under another seat | `api/console_api.py` | the ratify route passes `actor_ref="ops-lead"` | red at 534 (⑦): `list.index(x): x not in list` | "the ratification by the named human" bites |
| d14 the claim's CAS dropped | `notify/dispatch.py` | `claim_for_send`'s UPDATE loses `AND state = 'pending'` | **green** (`Ran 1 test in 30.493s`, `OK`) | no second claimant ever tries a held item. The held beat attempts nothing because `_pending_items` filters (s10), not because of the CAS (A1) |
| d15 `/healthz` widened | `api/app.py` | `LivenessOut` gains `last_beat_at: str \| None = None` | red at 242 (⓪): `{'status': 'up', 'last_beat_at': None} != {'status': 'up'}` | the module's own exact-dict assertion bites |
| d16 a straggler holding the worker's stdio | `worker.py` | `run_forever`'s `finally` starts a child that inherits the pipes and writes the mark 0.7 s later | **green** (`Ran 1 test in 33.068s`, `OK`) | `communicate()` waits for every holder of the pipes, so the child has finished before `stopped` is read. A child holding the worker's pipes is still a worker process running, and the claim ("while no worker runs") does not cover it (A10) |
| d16b a detached straggler | `worker.py` | the same child with `DEVNULL` stdio and its own session, after 0.5 s | red at 475 (⑤): `'…12:30:17.456653Z' != '…12:30:16.787674Z'` | "the mark does not move while no worker runs" bites, inside its 1.5 s window |
| d17 ⑦ the story's order | `store/fold.py` | the fold seals each batch newest first (`ORDER BY created_at DESC, staging_seq DESC`) | red at 517 (⑦): `'route.resolved' not found in […]` after the pipeline's completion | the in-order story bites, while the verifier alone stays GREEN on the reordered chain |
| d18 ⑦ a failure sealed as an accept | `notify/send.py` | `delivery.state_changed` seals `to = gateway_accepted` when the row moved to `failed` | red at 526 (⑦): the sealed moves carry no `failed` | "three moves into sending (two accepts, one failure)" bites. Neither the rows (④) nor the verifier see it |

**Every leg the maker marked "asserted, with no sabotage of its own measured" now has a sabotage that turns it red at that leg:**
- ②'s setup fact: d06.
- ④'s item back on `pending` after the freeze: d07. Its one rail item `executed`: d09. Each number handed over once: d10.
- ⑤'s mark standing still: d16b.
- ⑦'s story order: d17. Its counts: d12. Its moves: d18. The ratification: d13.

**The four greens are advisories, not blocks.** Three are on properties that no leg of the docstring claims (d01, d03 and d14). The fourth is outside the claim's own words (d16). They are advisories A1, A3, A4 and A10.

## The stranger's process

- **The code.** `_skeptic` is borrowed from `test_living_loop` (lines 2498–2531 of that module). It fetches `GET /api/console/cards/{card}/export` through the gated route and writes the served bytes to a file. Then it runs `subprocess.run([sys.executable, VERIFIER, path, "--ca", ca_path, "--head", f"{head_seq}:{bytes(head_hash).hex()}"])`: a separate process, with the CA and the head pinned. It asserts exit 0, `GREEN:` and `head pinned and reached`. `VERIFIER` is `verifier/verify_libration_export.py`, the published CLI; its README says it runs "importing none of Libration's code".
- **The refusal** at lines 550–555 is a second `subprocess.run` of the same CLI, with `--ca` only.
- **No verifier runs in-process.** A grep of the module for `verify_export`, `tpv.`, `VERIFIER` and `_skeptic` finds only `tpv.VERIFIER` at line 550 and `_skeptic` at lines 196 and 510.
- **The command the stranger's process ran,** captured by a spy on `subprocess.run` in my probe (`4553/probe_lastinch.py`; the story ran unchanged and green, `Ran 1 test in 29.714s`, `OK`): `[python3.14, <wt>/verifier/verify_libration_export.py, <tmp>/libration-terminal-proof-…/proof.json, --ca, <tmp>/libration-terminal-tsa-…/ca.crt, --head, 53:4668997401d7e59a12ed4ab2b93d245b708b447575c0c6897aea431228e3bdff]` → `exit=0`, `GREEN: 6 anchored card(s); all 53 events covered and verified against your CA bundle(s) (head pinned and reached)`.
- **By hand,** on a copy of exactly that file (sha256 `b017058e2a9e09b048187d5fbd77bcd40fe2579fcbd0f58e0b015441da17ee53`) and that CA: `python3 verifier/verify_libration_export.py 4553/export/proof.json --ca 4553/export/ca.crt --head 53:4668997401d7…3bdff` → `byhand-exit=0`, `GREEN: 6 anchored card(s); all 53 events covered and verified against your CA bundle(s) (head pinned and reached)`, followed by six `anchored: card …` lines.
- **One flipped byte, by hand.** I changed one byte of the same file (`"gateway_accepted"` → `"gateway_accepteD"` at offset 52392; 1 byte differs, same length) → `flipped-exit=1`, `RED [canonical]: event seq 45 — the canonical bytes do not reflect the event's own columns`.
- **The maker's figures hold on my run:** 6 cards, 53 events, head `53:…`, and the walk's `restore_reach.resolved` at seq 52 (from my probe's read of the sealed events). Seq 53, the pinned head, is a `restore_reach.opened` for `loop-wren`. That is question (2)'s re-opened last inch, carried inside the verified export.

## The base modules

Each was run once on the tip with `SPINE_TEST_WORKER=4553` and the product bytes unchanged (the porcelain was empty before the runs):
- `packages.spine.tests.test_full_loop_rehearsal` → `exit=0`, `Ran 1 test in 20.042s`, `OK`
- `packages.spine.tests.test_living_loop` → `exit=0`, `Ran 20 tests in 41.894s`, `OK`
- `packages.spine.tests.test_walk_join` → `exit=0`, `Ran 1 test in 19.617s`, `OK`

## The walls

- **Fictional data only.**
  - The module has one address, `wren@example.edu`, at line 343.
  - Its numbers are the living loop's `+1555015x`, read from `loop.EP`.
  - Its seats are `dean-rivera` and `ops-lead`, and its campus is Loop Hall.
  - A regex over the module for addresses and phone shapes finds only line 343.
  - `check_landing`'s person-data check is clean over 561 added lines.
- **Nothing from the vault and nothing hold-close.** The module imports only the standard library, the product, and two test modules imported as modules (`test_living_loop` and `test_third_party_verifier`). It names no path outside the repository.
- **No sealed file and no never-open lane touched** (`check_landing`'s sealed-set check).
- **No product change:** the diff is the test module plus the regenerated map.
- **No new dependency, migration or mechanism:** the diff has no manifest, no `db/migrations` path and no product path.
- **The ledger is not edited** (it is not in the diff). The maker's proposed rows are judged in A6 and A7. J-4 stays AMBER and the RED gaps stay RED, so no unbuilt leg is proposed GREEN. Two parts of the proposed text are not true as written.

## The three questions the hand added

### (1) "A standing worker never recovers from a database restart": is it so on the real worker?

- **Read in the code.** `beat` wraps every organ in `except Exception` (`worker.py:1527`) and the mark in its own `except Exception` (`worker.py:1617`), so a `psycopg.OperationalError` never leaves `beat`. The only path that closes the dead connection and calls `_connect` again is `run_forever`'s `except WORLD` (`worker.py:2089`). It is therefore unreachable from a live beat, and every tick reuses the same `conn`. The function's own docstring promises the opposite: "RECONNECTS on a world failure … A worker that wedges quietly is worse than one that dies".
- **Driven** with `4553/probe_dbrestart.py`, on my container only. A real `python3 -m packages.spine.worker --interval 1` ran on a fresh campus.
  - The mark moved before the restart (`12:32:34.914732` → `12:32:36.951866`).
  - Then **`docker restart spine-intake-test-pg-4553`** (exit 0; the probe waited on `pg_isready`).
  - For 50 s after the database came back, reading every 5 s, the mark stood at `12:32:36.951866`. The process was still alive.
  - 52 `beat:` lines carried `OperationalError` (`the connection is closed` / `the connection is lost`, for every organ and for `last_beat`). **0 lines** said "reconnecting".
  - SIGTERM → exit 0, with every organ in `stopped_before` and `last_beat: OperationalError`.
- **The maker's own mode re-derived** (`pg_terminate_backend`, 1 backend): the mark froze at `12:33:58.840567` for 50 s, with 51 error lines, 0 reconnects and exit 0.
- **So it is so on the real worker, both for a killed connection and for a restarted server, and past `BACKOFF_SECONDS = 30`.**
  - The ledger's J-4 "restarts are handled" is false for the database half.
  - The journeys map's "Database restart: handled (reconnect loops)" (`evidence/maps/journeys-2026-09-24.md:687`) is false.
  - The module does not claim otherwise. Its docstring names this leg as not walked and as measured by the maker's probe, which is now re-derived.
  - A supervisor would see a live process whose mark has stopped. The only instrument that would tell anyone is G-J4-c's watcher, which is not built.
  - A product unit is owed (A6).

### (2) "A walked last inch is re-opened by the next sweep": is it so on the real routes?

- **Driven over the story unchanged.** My probe subclasses the class and reads in `tearDown`, after the story's own assertions have passed.
  - The named human's walk closed WREN's task at `12:31:33.544757`, through `POST /api/console/escalations/{id}/resolve`.
  - **0.37 s later** the standing worker's first beat opened a new task for the same person on the same notice (`opened_at 12:31:33.910063`, `channel_failed`, `high_need` true). It sealed it as `restore_reach.opened` for `loop-wren`, at seq 53, by `system_job`/`notify.restore_reach`. The export the stranger verified carries this event as its head.
  - **`GET /api/console/escalations`** then lists the new task first, as high-need, beside NADIA's standing task.
  - One more in-process beat opened nothing (`{'opened': 0, 'standing': 2}`).
  - I walked the new task through the route again (200) and beat once more. That opened **a third** task (`{'opened': 1, 'standing': 1}`); WREN's tasks now read resolved, resolved, open.
  - While the person's `failed` row still derives as unreached, a walk never stays walked.
- **The page.** On this campus `spine.pages` holds **0** rows and `spine.oncall_contacts` holds **0**, so nothing paged. That the any-hour high-need arm would page a re-opened task comes from reading `paging.py`'s docstring ("a resolved task re-breaching later is a NEW task_id and pages anew") and `0120`'s comment. It was not measured (A7).
- **So it is so on the real routes, and it is not news.**
  - Maker 4523 measured it (`evidence/makers/u11i-reterminalize-2026-09-24/MAKER-4523.md:402`).
  - Door 4525 recorded it as a caveat, "not as a defect" (`evidence/doors/u11i-reterminalize-2026-09-24/DOOR-4525.md:601-605`).
  - PR-19 (`exchange/PRESUMED_RULINGS.md`) presumes that ANY resolved task closes a person's reach for the return. It names "one unit changing the sweep so it never re-opens a task after a human's resolve" as its reversal cost.
- **What is new is the disagreement.** `open_restore_reach_tasks`'s docstring and 0091's comment call the re-open "a new fact", but nothing new happened to WREN. The sweep and PR-19's reading now disagree about the same person, and the any-hour arm would page on that disagreement. That is a question for the hand to put, not a defect of this unit (A7).

### (3) The DSN read from the environment: does the class truly build its own database, and is the dodge honest?

- **It does build its own database.**
  - `MaintainerRecovers.__dict__["setUpClass"].__func__ is LivingLoop.__dict__["setUpClass"].__func__` → True.
  - I called `MaintainerRecovers.setUpClass()` with `db_util.start_db` patched to record the call and stop. `start_db` is its first call (`4553/probe_dsn.py`).
  - `start_db` opens with `docker rm -f -v` on the worker's container and re-applies the migrations. The class therefore starts from a database destroyed and rebuilt, whichever class ran before it.
  - The environment value it reads is the one that same `setUpClass` seats (`os.environ["SPINE_DATABASE_URL"] = db_util.DSN`, `test_living_loop.py:389`). The spawned processes need that value anyway.
- **What the guard sees.**
  - `test_suite_integrity::SuiteIntegrityTest::test_every_DB_TOUCHING_TestCase_BUILDS_ITS_OWN_DATABASE` passes on the tip (`Ran 1 test in 0.962s`, `OK`).
  - I re-applied its rule to the module's bytes. The committed class reads `reads_db False, builds_db False`, so it is not an offender.
  - The same bytes with the two environment reads spelled `loop.db_util.DSN` read `reads_db True, builds_db False`: an offender. That was the maker's first cut.
  - A class that borrows a `setUpClass` that builds NOTHING, and never spells `.DSN`, `.TENANT` or `.connect(`, is not an offender either.
- **The verdict: honest, and not a ground.**
  - The invariant the guard exists for holds of this class at runtime, and I drove it: a class that touches the database destroys and rebuilds that database first.
  - The maker disclosed that the spelling avoids the trigger rather than satisfying it.
  - Journey 5's class passes the same way: `test_journey_5_verifier_establishes.py:115` borrows the same `setUpClass` and never spells `.DSN`.
  - What is weak is the guard. It is syntactic, and blind to a borrowed `setUpClass` in both directions. Changing it is a checker change (ruling 64), and it is the hand's (A5).

## BLOCKING

**None.**

## Advisory

- **A1. Two things are walkable and not walked. Neither is claimed, so neither blocks; the maker's brief lists "claim leases".**
  - **The claim's CAS.** `claim_for_send`'s `AND state = 'pending'` is never exercised, and d14 stays green. "While another worker holds the claim the beat attempts nothing" is true because of `_pending_items`' filter (s10). The cure is three lines: after the stall's claim, one hand-driven `claim_for_send` by a second claimant must raise `EpochStale` ("… was not pending …"). d14 then turns red.
  - **A stop in the middle of a beat with work pending.** ⑤ stops a worker that has nothing left to send. The process entry has no wires (ruling 71), so a mid-dispatch stop is walkable only in-process, through the stop flag. It is not walked, and ⑤ does not claim it.
- **A2. "LEGS NOT WALKED — the tree cannot walk them" is not true of G-J4-b.**
  - uvicorn 0.52.0 is pinned (`packages/spine/pyproject.toml:12`) and imports on this machine, and the Dockerfile's CMD serves the app with it. The API as a real process is walkable. It is left out under the brief's reuse rule and because G-J4-b has its own RED row.
  - Reword that bullet as "not walked here". Several other bullets (a dying claimant, an ambiguous send, a repeated refusal) are walkable as failures and unwalkable as recoveries, so "the recovery is not built" is the true header.
  - No leg is overclaimed.
- **A3. A forged approval goes unseen (d01 green).**
  - The module never reads the actor of `notice.approved`. That is the seal of the covenant's central human act (`notify/compose.py:866-876`: "a verifier sees a PERSON, not the machine, authorized the reach").
  - One assertion in ⑦ would bite on d01: `("notice.approved", "human", loop.SEAT)` among the card's `(literal, actor_type, actor_ref)`. The freeze and lift acts' names are not checked either.
  - The docstring claims only the ratification and the walk by name, so this does not block.
- **A4. No expired notice is walked (d03 green).**
  - No leg claims expiry. `test_living_loop::LivingLoop::test_an_EXPIRED_APOLOGY_NEVER_FLIES_and_the_sweeper_ENDS_it` owns it; I did not run it on d03.
  - It is recorded because the brief asked for this σ. No change is asked.
- **A5. The suite-integrity guard is blind to a borrowed `setUpClass`, in both directions (question 3).**
  - It is a checker question for the hand (ruling 64). One option is to resolve a class-level `setUpClass = X.__dict__["setUpClass"]` to X's body. Another is a runtime witness that `start_db` ran once per DB-touching class.
  - The maker's proposed `HEDGED` line for this module (`test_capability_ledger.py:274`) is likewise the hand's checker change. It is consistent with the five hedged witnesses, because this module drives the same OpenSSL path.
- **A6. The proposed J-4 row and G-J4-d are true to the module and to the row's law, with three corrections.**
  - "(not yet re-derived by a door)" is stale now. This report re-derives the database-restart failure in both modes (question 1); cite it.
  - "names every unconfigured seam at boot" is carried over from the existing row. The module witnesses three named gaps (anchoring, both wires, the mind's one ingredient) plus the configured calendar's silence.
    - The page lane's on-call contact is not named at boot. `main()` prints the anchoring, pin, calendar and wires lines and the mind's gap line, and nothing else. `paging.py` says the gap is named in "the beat log … every beat".
    - Either say which seams, or drop "every".
  - G-J4-d's evidence should cite this door: 50 s observed in each mode, for a killed backend and for a restarted container.
  - The defect under it belongs to `worker.py`, not to this unit: a world failure never reaches `run_forever`'s reconnect. It needs a product unit. Since `main`'s J-4 row says "restarts are handled" today, the row's text should change at this landing.
- **A7. The proposed G-J3-e overstates what was measured and misses the record.**
  - It says "for a high-need person the any-hour page arm pages again — measured by maker 4547". The maker's own report (§8, concern 2) says the arm "would page for it again". On this campus there are 0 pages and 0 on-call contacts (my probe). The page is read from `paging.py`, not measured. That is the errors ledger's hedge-promoted class (§3.5, E-5).
  - Write it as "would page (`paging.py`'s docstring); not measured, because this campus has no on-call contact".
  - The row should cite maker 4523 §9.3 (ii), door 4525 R3 and PR-19, which already carry the re-open. PR-19's reversal cost names the cure unit.
  - Whether a named human's walk closes a person's last inch in the sweep, as PR-19 already presumes for the return, reads as the founder's question and not an engineering default.
- **A8. The map conflicts with journey 5's landing by construction.**
  - `origin/main` is `94a280e3`, and its map already counts journey 5's module.
  - At the landing, regenerate with `python3 tools/archmap.py > ARCHITECTURE_MAP.md` and re-run `--check`. The maker's report says so too.
- **A9. The comment on line 382 overstates what `sent` holds.**
  - It says `sent` holds "every number any wire was handed from here on". `FakeWire.send` appends only numbers it accepts (`test_living_loop.py:147-152`), so WREN's refused number is never in `sent`.
  - The docstring's own claim ("each reachable number") is exact. Reword the comment to "every number a wire accepted from here on".
- **A10. ⑤'s standing-still check is a sample.**
  - It reads once when `communicate()` returns, which is after every holder of the worker's pipes has exited, and once 1.5 s later.
  - A writer inside the worker's process tree (d16), or one that writes after 1.5 s, is outside it.
  - That is consistent with the claim as worded ("while no worker runs"). If the hand wants the claim exact, name the window under WHAT THIS CANNOT DO.
- **A11. The doctrine's signal (S2) is not established for any sabotage.**
  - Neither the maker nor I ran E\* on a σ, so whether an end-to-end test already refuses each σ is not known.
  - Admitting this module to E\* is the hand's dated §8 append.

## Could not verify

- **CI's OpenSSL 3.0.x.** Every GREEN and RED here ran on this machine: OpenSSL 3.6.3 (`openssl version`) and Python 3.14.3. The hedge of doors 4506 and 4510 applies to this module unchanged. I did not observe CI.
- **Doctrine S2**, for the maker's 34 and for my 19 (A11).
- **Line 283's "nothing `understand.*` staged".** No sabotage isolates it. d06 isolates only the "card in `understanding`" half of ②'s setup facts.
- **Whether the any-hour page arm pages a re-opened high-need task.** I seeded no on-call contact, so it was not driven.
- **The API as a real process** (G-J4-b). I did not start uvicorn.
- **Green on `main` as it is now (`94a280e3`).** Everything here ran on the tip `03422817`.
- **The maker's own figures that have no oracle here:** its tokens, tool uses and wall time; its first sabotage pass at `fd478ff0`; its `test_tenancy_guard` run (I did not re-run it); and its account of the piped-driver slip, beyond its own words.

## Cost

- **Tokens:** about **333,139**. The session counter read 14,987,601 left at my first reading and 14,654,462 left at my last reading before writing; the figure is the difference. It is a context-token counter, not an API bill.
- **Tool uses:** about 180, counted by hand from this conversation (±10). There is no machine counter.
- **Wall time:** from `12:01:51Z` (my first command's clock) to 12:43:09Z (the writing command). Of that, the sabotage runs took about 22 min: 34 + 19 runs at 18–125 s each.
- **My slips, disclosed:**
  - Several of my command chains `cd`'d into my own throwaway worktree to run the module, the checkers and the probes. No record act was involved, and the worktree was mine and is removed.
  - One probe's `tearDown` first queried a column that does not exist (`created_at`). The story had already passed; I re-ran the probe with `opened_at`.
  - My first byte-flip searched for a string the export does not contain, and wrote nothing.
  - A `===` separator broke one read-only zsh command.
  - I read THE_HANDOFF's §2, §3, §5 and §8 from the main checkout's working tree, and the errors ledger's curated index from `origin/main`.

SAFE
