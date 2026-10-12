*Saved verbatim by the orchestrating hand from worker 5065's SubagentHandback message (DOOR-WIRE-a round 3, the fresh ordinary door over the wire's round-3 delta 611412197..c942de956; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 01:39 IST, 2026-10-12. Disclosure: the text below is the agent's own; nothing added or removed.*

# DOOR 5065: ordinary door over round 3 of the Twilio wire, `611412197..c942de956` (report-only)

I am door 5065 (worker id 5065). I built none of this unit and wrote nothing in W or H. I made no fetch, no push, ran no gate and made no provider call. The clock (`date`, IST) read Mon Oct 12 00:44:43 at the start and 01:37:01 at the end. Interpreter: Python 3.14.3. CI pins 3.12, so this is **not the same oracle**.

## Measured opening and close
- **W's HEAD** was `c942de95630c3e43f8322e88a2999527f179c87a` at the start and the same at 01:36:06. W's `status --porcelain` was empty at the start and 0 lines at the end.
- **H** is at `a2eed0dfb`. Its porcelain was 5 lines at the end, the same five entries the session-start snapshot showed. I wrote nothing in H.
- **Containers.** At the start none had 5065 in its name. Mid-run my own `spine-intake-test-pg-5065` was left up after a module run (first seen after `test_access_matrix`; that module's class leaves it). I removed it with `docker rm -f -v spine-intake-test-pg-5065` (exit 0). At the end `docker ps -a --format '{{.Names}}' | grep -c 5065` gave **0**. The apply harness's `spine-scratch-pg-5065` removed itself (its `finally`).
- **The export.** `git -C W archive --format=tar -o …/c942.tar c942de956 -- . ':!sheets' ':!exchange/founder-lane' ':!exchange/sealed-lane' ':!*DOSSIER*' ':!crucible/ANSWERS*' ':!.env' ':!**/.env'` exited 0, and tar exited 0.
  - It held 1,757 files, the same count as `ls-tree` filtered of walled names, and contained no walled name.
  - After every sabotage I restored the file from the archive and ran `cmp` against `git show c942de956:<path>`: exit 0 each time.
  - At the end all 1,757 archive members compared byte-equal. `/private/tmp/claude-501/5065` is deleted (`ls`: No such file or directory).
- **Scripts** (`drive2.py`, `sab.py`, `asserts.py`, `pii_scan.py`) are in the session scratchpad's `5065/` directory, outside every repository.
- **Slips, disclosed:**
  1. **I wrote one file into W.** The brief's command `python3 -P W/tools/archmap.py --check` sets no `PYTHONDONTWRITEBYTECODE`. archmap imports `packages.spine.statespec.explore` (`archmap.py:188`), so the run wrote `W/packages/spine/statespec/__pycache__/explore.cpython-314.pyc` (13,097 bytes, mtime 01:10:28). It is gitignored, no tracked byte moved, and porcelain stays 0. `find W -newer <my archive>` lists that one file only. I left it in place, because deleting it would be a second write (A9).
  2. The apply harness ran under `-I`, which ignores `PYTHONDONTWRITEBYTECODE`, and wrote `db/__pycache__/apply_harness.cpython-314.pyc` inside my export only. It was deleted with the export.
  3. My drive scripts import fastapi and psycopg from the user site, so they ran as `python3 -P -E -B` from the scratch directory. `sab.py` and `asserts.py` ran under `-I`.
- **Walls.** I never opened `sheets/`, `exchange/founder-lane/` or `exchange/sealed-lane/`. No search printed a walled line. My fixture token was composed at run time and never printed.
- **What I read:** THE_HANDOFF §2, §3 and §8; rulings 254 and 256 (`RULINGS_2026-10-11.md:81`, `:89`), 235 (`:5`), 64 (`RULINGS_2026-09-24.md:78`) and 89 (`:989`); the three maker reports; the three round-2 door reports; entries 33, 33a and 33b (`W/exchange/CHECKER_CHANGES.md:727`, `:740`, `:772`); and STATE §"20:36 IST" (`STATE-2026-10-11.md:622`).

## Item 1: commits, numstat, the migration, the walls
- **Ten commits.** `git -C W rev-list --count 611412197..c942de956` gave `10`. Oldest first they are: 344339864, f9b458706, 409156ce1, 21fa5b648, 967cc1d0a, acc0c7504, 3ef541e7b, 9244b0838, 77a4255d1, c942de956.
- **Per commit.** `git show --numstat` summed per commit gives +40, +218/−40, +24/−13, +15, +16/−11, +65/−40, +68, +5, +16/−12 and +25. Each equals the report.
  - 344339864 touches only `test_twilio_wire.py` (+40): the witness lands before its cure.
  - c942de956 touches only the register (+25/0).
- **Per file.** `git -C W diff --numstat 611412197..c942de956` gives 16 files. Every figure the report names matches: test_twilio_wire 192/26, app.py 61/4, the migration 65/0, sms.py 48/35. The others are: map 5/4, register 25/0, console_api 14/14, dispatch 5/3, test_access_matrix 8/2, test_governed_handoff 1/1, test_health_seam 35/17, test_migrations 18/2, test_schema_immutability 2/1, test_send_worker 5/4, test_tenant_coherence 7/2, worker 1/1.
- **The headline total does not match.** `git diff --shortstat 611412197..c942de956` printed `16 files changed, 492 insertions(+), 116 deletions(-)`. The per-file and per-commit sums are also 492, and my person-data scan counted 492 added lines. The report's (and the brief's) "+509/−116" is wrong by 17 insertions (A5). The whole unit is `17 files changed, 1919 insertions(+), 73 deletions(-)`, which matches the report's 1,919.
- **The migration.** `db/migrations/0129_an_inbound_message_is_taken_once.sql` is present. Its header opens "THE NUMBER IS PROVISIONAL, AND IT COLLIDES ON PURPOSE", names the sibling claimants and the mind's 0130, and says "The hand assigns the landed number at integration".
- **No walled path.** `git diff --name-only a2eed0dfb..c942de956 | grep -E -c '^(sheets/|exchange/founder-lane/|exchange/sealed-lane/)|DOSSIER|crucible/ANSWERS|\.env'` gave `0`.

## Item 2: the durable claim
**Read.**
- `app.py:107-161`, `_claim_inbound`:
  - It opens its own `psycopg.AsyncConnection` (not autocommit), runs `set_config('app.tenant_id', …, true)`, then `INSERT … ON CONFLICT DO NOTHING`, and sets `taken = cur.rowcount == 1` (`:138`).
  - The connection is held open across the `yield`. It runs `commit()` only `if taken and kept`, otherwise `rollback()` (`:151`). A route exception skips the commit, and the `finally` closes the connection, which rolls the claim back.
  - `except psycopg.OperationalError` (`:139`) means "run unclaimed".
- `sms.py:477-486`: the claim is taken after the signature check and the sid check and before the route. `keep()` is called only on a 2xx, and the 409 is sent inside the claim.
- Installed at `app.py:161` as `app.add_middleware(TwilioInbound, claim=_claim_inbound)`. These are the only construction sites (`grep -rn 'TwilioInbound(\|add_middleware('`): app.py:161 and three in the tests.

**Driven** (`drive2.py`, my own container, through the real `api.app`):
- **D1, two processes:**
  - This process first, then a fresh `python3 -P` subprocess with the same signed request: `200`, then `('409', 0)`; reports 1, seen 1.
  - Reversed (the subprocess first): `('200', 0)`, then this process `409`; reports 1.
- **D2, two copies in flight** (the real route slowed at its first `_conn`): statuses `[200, 409]`, reports 1, seen 1. **Backends lock-waiting on `sms_inbound_seen` mid-route: 1.** So the second copy waits on the uncommitted row, then gets 409.
- **D2b, the first copy's route fails while the second waits:** statuses `[200, 500]` (the 500 raised `OperationalError`), reports 1, seen 1. The rollback hands the row to the waiter.
- **D3, a non-2xx** (the route's `_conn` raises `OperationalError`): `500`, seen 0, reports 0. Retry: `200`, seen 1, reports 1. Replay: `409`, reports 1.
- **D4, the `ponytail:` window** (the claim's connect raises, the route's database works):
  - Signed START: `200`, seen **0**.
  - STOP with the claim healthy: `200`, consent `[True]`.
  - **The START replayed: `200`, consent `[False]`.**
  - **What it admits:** a message taken in that window never gets a claim row, so *every later* replay of that captured request is processed, and consent can be reversed. The docstring (`app.py:121-125`) says "a later replay of it is handled again", so it is disclosed. See A2.
- **D4b** (my extension: the same catch with `lock_timeout = '150ms'` on the claim's session): statuses **`[200, 200]`**, the route ran twice, reports **2**, log "the replay memory is unreachable (LockNotAvailable); the route runs unclaimed" (A1).
- **D5** (a signed sid outside 0129's CHECK, migration line 47): `500`, reports 0. Idle-in-transaction backends went 0 → **1** (A4).

**The maker's red, re-driven.** Sabotage `durable_removed` replaces the durable claim with a per-process memory claim in `app.py`. Running test_twilio_wire gave `FAIL: test_a_SECOND_PROCESS_refuses_the_sid_the_first_TOOK` / `AssertionError: Lists differ: ['200'] != ['409']` / `Ran 31 tests` / `FAILED (failures=1)`. The baseline export run was `Ran 31 tests in 30.036s` / `OK`.

**My own sabotage `commit_always`** (`app.py:151` becomes `await conn.commit()`): test_twilio_wire gave `Ran 31 tests` / `OK`. The durable release is unwitnessed (A3).

## Item 3: the witnesses of round 3, each re-driven red
| sabotage (one hunk, export) | run | result |
|---|---|---|
| raw-path check inert (`sms.py:391` → `if False:`) | test_twilio_wire | `FAILED (failures=7)`, 7 × `AssertionError: 1 != 0 : a spelling was read`, one per spelling |
| declared length ignored (`too_large = False`) | test_twilio_wire | `FAILED (failures=1)`, `AssertionError: 1 != 0` (body='declared') |
| 5055's S4: URL unset + no signature admitted | test_twilio_wire | `FAILED (failures=1)`, `AssertionError: 200 != 403 : …<Message>processed</Message>…` in `test_the_URL_UNSET_and_NO_signature_is_403_and_reaches_NOTHING` |
| S5b: only 302 refused | TheSenderAgainstTheFake | `FAILED (failures=3)`: `'twilio refused: HTTP 404, error 20404' != 'twilio refused: HTTP 301, error None'`, the same for 303, plus the 302 subtest (A6) |
| S6b: a blank sid or from-number counts as set | the health witness | `FAILED (failures=2)`, `'twilio' != 'guarded'` on legs "the sid blank" and "the from-number blank" |
| S6c: health never reads the from-number | the health witness | `FAILED (failures=1)`, `'twilio' != 'guarded'` on leg "the from-number blank" |
| S7: route before claim | test_twilio_wire | `FAILED (failures=4)`, among them `2 != 1 : both copies reached the route` (my form also lets replays reach the route, so three replay witnesses go red too) |
| S3b: the key takes in the query (alnum-filtered, to stay inside the CHECK) | test_twilio_wire | `FAILED (failures=1)`, `Tuples differ: (200, 200) != (200, 409)` |

- **Eight legs.** `test_health_seam.py:437` drives eight legs (nothing; token blank; token alone; sid+token; sid blank; from blank; URL unset; all four) through `sms.wire_state` (`sms.py:137`).
- **The pinned key set is unmoved.** The round-3 diff of test_health_seam has no `set(body)` hunk (`grep -c` = 0), and the pin block hashes identically at both tips (`3bc01400…`).
- **The unsigned-query comment** is at the signature check, `sms.py:418-422`.

## Item 4: the stale texts
- **Corrected:** `test_send_worker.py`'s docstring, `dispatch.py:749-753`, app.py's "carries to Twilio as TwiML", and `worker.py:1782` (now "adapter (the SMS seam — none given to this worker)", with the map row moved).
- **Nothing stale left:** `git grep` at c942de956 for "no provider exists at T0", "the outbound seam carries it at the wire gate", "there is no provider, no credential", "There is no provider in", `wire_configured` and `SEEN_MAX` in code returns nothing.
- **C-W28, red first, both directions** (`test_C_W28_only_the_concrete_fake_is_recognised_in_the_seam`):
  - old pin against the new string: `AssertionError: {'unconfigured': 'adapter (the SMS seam — none given to this worker)'} != {'unconfigured': 'adapter (the SMS seam — no provider exists at T0)'}`;
  - old string against the new pin: the reverse `AssertionError`.
- **Journey 4 is untouched:** `git diff a2eed0dfb..c942de956 -- packages/spine/tests/test_journey_4_maintainer_recovers.py | wc -l` gave `0`.

## Item 5: entry 33b
- **A pure tail append.** The hunk is `@@ -768,3 +768,28 @@`. The first 770 lines at c942de956 hash the same as the whole file at 611412197 (`f1546dcde4fbee59`).
- **The verdicts it quotes match the saved reports** (`sed -n`):
  - 5053: line 155 `**None.**`, line 188 `SAFE`;
  - 5054: line 187 `**None.**`, line 240 `SAFE`;
  - 5055: line 18 "…round 2 weakens no existing check, skips none and adds no bypass.", line 154 `**None.**`, line 210 `SAFE`.
- **Every moved assertion** (`asserts.py`, door 4951's definition, 611412197 → c942de956) equals 33b:
  - health 91 → 88: removed 3 × `'unconfigured'` and 1 × `'twilio'`, added 1 × `expected`;
  - migrations: 106 → 107 and 64 → 65;
  - access 85 → 86;
  - coherence 456 → 460;
  - immutability: 12 → 12 calls, the set going 23 → 24 names;
  - governed_handoff: the C-W28 pair;
  - test_twilio_wire: 27 → 31 tests, 84 → 96 calls, 1 replaced and 12 added;
  - send_worker: 83 → 83.
- **Every red, re-driven at the old value with the migration present:**
  - `AssertionError: 107 != 106 : the ENABLE ALWAYS TRIGGER anchor moved…`;
  - `AssertionError: 86 != 85 : the surface count moved to 86…`;
  - `AssertionError: 460 != 456 : the internal RI trigger count moved to 460…`;
  - `AssertionError: Lists differ: ['spine.sms_inbound_seen'] != []`;
  - the C-W28 red above.
  - The RLS 65 anchor sits behind the ALWAYS assertion in the same test, so it is witnessed by the green run, not by its own red.
- **The worker fork.** It is cited to the section heading at `STATE-2026-10-11.md:622`, and the quoted phrase is at `:624` (`grep -n -o`).
- **The J1 conflicts.** `git -C W merge-tree a2eed0dfb c942de956 c4f105b96` (the legacy three-argument form, which writes no objects) gave 5 conflict blocks: map 1, register 1, and **app.py 3** (the route decorator; "Nothing here SENDS"; the stale-adapter passage). That matches the report.
- **The resolution, read from both sides, is sound:**
  - J1's 503s are `JSONResponse(status_code=503, content={"reply": …})` (c4f105b96 app.py:870, :938). The guard turns them into TwiML 200, and the claim rolls back on the 503.
  - J1's `raise` when `out is not None` is the "500 after save" that 33b names.
  - `SmsUnrecorded` and `SMS_REPLY_CONTRACT` are defined above the decorator.
  - J1's `test_the_OPENAPI_document_declares_the_answers_the_wire_gives` asserts the contract sentence is in the route docstring. That sentence sits on J1's side of conflict block 2, and 33b's resolution keeps "J1's … contract sentences" (A7).

## Item 6: modules, the apply harness, map, person-data
Each module ran as `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=5065 PYTHONPATH=W python3 -P -m unittest packages.spine.tests.<m>`, one per shell call, no `cd`. A `-c` check shows the modules resolve from W. `env | grep -c '^TWILIO_'` gave 0.

| module | result |
|---|---|
| test_twilio_wire | 31 in 42.099s, OK |
| test_health_seam | 32 in 32.541s, OK |
| test_sms_inbound | 13 in 29.306s, OK |
| test_api | 23 in 49.161s, OK |
| test_send_worker | 20 in 21.652s, OK |
| test_cascade_wire | 11 in 19.457s, OK |
| test_delivery_receipt_matrix | 16 in 49.869s, OK |
| test_fictional_register | 13 in 13.801s, OK |
| test_pii | 18 in 25.933s, OK |
| test_suite_integrity | 6 in 57.860s, OK |
| test_sms_help | 4 in 27.794s, OK |
| test_tenancy_guard | 11 in 40.053s, OK |
| test_journey_3_recipient_guided | 1 in 52.776s, OK |
| test_journey_4_maintainer_recovers | 1 in 47.270s, OK |
| test_migrations | 10 in 0.816s, OK |
| test_schema_immutability | 5 in 40.785s, OK |
| test_access_matrix | 6 in 31.183s, OK |
| test_tenant_coherence | 6 in 37.398s, OK |
| test_governed_handoff | 91 in 830.583s, OK |

All 19 passed, and every count equals the maker's.

- **The apply harness:** `python3 -I -c "import sys; sys.path.insert(0, '<export>/db'); import apply_harness as h; h.CONTAINER='spine-scratch-pg-5065'; sys.exit(h.main())"` exited 0 (01:10:58–01:12:49).
  - It printed `• applied 0129_an_inbound_message_is_taken_once.sql · sha reconciled cfe2c5b6cc55…`, then `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
  - The SECURITY DEFINER enumeration returns 1 on any hit, so a GREEN means it found none.
- **Map:** `python3 -P W/tools/archmap.py --check` printed `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0.
- **Person-data:** `pii.non_fictional_pii` over the added lines gave `added lines: 1919 per-line hits: 0 joined hits: 0` for the unit and `492 … 0 … 0` for round 3.
- **Credential shapes** over round 3's added lines: AC+32hex 0, SK+32hex 0, bare 32-hex 0, a whole `+1500555` number 0.

## BLOCKING

**None.**

## Advisory

- **A1. `_claim_inbound`'s `except psycopg.OperationalError` (`app.py:139`) catches more than "the database cannot take the claim".**
  - In psycopg 3.3.4, `LockNotAvailable`, `QueryCanceled`, `DeadlockDetected`, `TooManyConnections` and `AdminShutdown` are all `OperationalError` subclasses (measured).
  - D4b: with a lock timeout on the claim's session, two copies in flight both reached the route, giving `[200, 200]` and 2 reports.
  - No file in the export sets `lock_timeout` or `statement_timeout` for the app (grep), so this is not reachable as shipped. Phase 2 deployment settings are unknown.
  - The docstring's premise, that the route then meets the same database and fails too, does not hold for a timeout. Neither the docstring nor 33b names it.
  - A cure for the orchestrator to weigh: treat only a failed connect as unreachable, and fail closed on any error after the connection is open.
- **A2. The `ponytail:` window, driven (D4).**
  - A message taken while the claim cannot connect, but the route's database can, gets no claim row. Every later replay of it is then processed: a replayed START after a later STOP put the member back on (consent `[True]` → `[False]`).
  - The code's docstring discloses it. 33b's ceiling sentence ("leaves that one message unrecorded") drops the replay consequence, and "unrecorded" reads as "not saved", which is the opposite of what happens.
  - It is strictly narrower than round 2's per-process memory. `TooManyConnections` also lands on this path.
- **A3. The durable claim's release on a non-2xx has no witness.**
  - `commit_always` leaves test_twilio_wire 31/31 green. The release is witnessed only against the `_memory_claim` stub.
  - The code holds it (D3, D2b). A database-class witness (a non-2xx, then the same sid gets 200) would close the gap.
- **A4. A signed `MessageSid` outside 0129's CHECK leaves a connection open.**
  - It raises `CheckViolation`, an `IntegrityError` that is not caught. The request fails closed (500, 0 reports), but the claim's connection stays open: idle-in-transaction backends went 0 → 1 (D5).
  - Only a holder of the token can reach this, and Twilio's sids fit the CHECK.
- **A5. The figure "+509/−116" in the maker's report, and repeated in the brief, is not git's.**
  - `--shortstat` gives `492 insertions(+), 116 deletions(-)`, and the per-file and per-commit sums agree (THE_HANDOFF §3.18).
- **A6. The redirect witness shares one `target` across its three subtests (`test_twilio_wire.py:364`).**
  - Under S5b the 302 subtest fails on the 301 subtest's leftover request. Its failure message carries the redirected GET's Authorization header (the test's own fiction, truncated by unittest).
  - The red holds. Only the diagnosis is muddled.
- **A7. The J1 resolution: 33b states it precisely, the maker's report loosely.**
  - The report's "keeping both sides' docstring sentences", read literally, keeps J1's stale "the outbound seam carries it at the wire gate" and "there is no provider adapter yet".
  - 33b's version is the sound one. The integrator must keep J1's contract sentence, because J1's OpenAPI test reads it from the docstring.
  - The composed tree is still unrun (door 5010 A8, door 5054 A3).
- **A8. `guarded` covers two states the console cannot tell apart.**
  - It reads `guarded` both when the guard works (token and URL placed) and when it refuses everything (token placed, URL unset). The `ConsoleHealth.sms_wire` comment and `wire_state`'s docstring disclose this.
  - Round 2's dangerous inverse (`twilio` while every inbound request is refused) is cured.
- **A9. The brief's archmap command writes bytecode into the worktree.**
  - It wrote `explore.cpython-314.pyc` into W (opening, slip 1). I left the file for the orchestrator to remove or keep.
  - Future briefs should prefix `PYTHONDONTWRITEBYTECODE=1` (or `-B`) on archmap and on any `-I` run.
- **A10. Still open from earlier rounds, outside this round's reach:**
  - the founder's fork on ruling 254's premise (door 5008 A1, door 5055 A9);
  - J1's real 503 through `TwilioInbound`;
  - doctrine S2 against E\*, not established in any round, including mine;
  - WIRE_GATE_CHECKLIST 2b's replay wording, which the durable table now changes and which is the hand's to update.

## Could not verify
- **Twilio's real behaviour:** signed requests from Twilio, the magic numbers, redirects, opt-out handling. No provider was called.
- **The composed J1 + wire tree:** judged by reading only. I built and ran nothing.
- **The claim under a non-superuser role.** My drives and the tests connect as `postgres`, which bypasses RLS. The apply harness's RLS and catalog laws passed with 0129 applied, but I did not drive `_claim_inbound` as `spine_app` or as the owner under FORCE RLS. That is door 5066's schema read.
- **Whether the deployment will set `lock_timeout` or `statement_timeout`.** A1's reach depends on it.
- **The maker's red at 344339864 itself.** I re-drove it by sabotage in the tip export and got the same string.
- **What happens to the connection left open in D5:** not measured.
- **Doctrine S2:** I ran no end-to-end module under any sabotage.
- **The interpreter:** Python 3.14.3 here, 3.12 in CI. Not the same oracle.
- **The activation sheet:** walled, never opened.
- **Door 5066's findings:** not read.

SAFE
