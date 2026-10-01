*Saved by the orchestrator from bypass door 4817's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# BYPASS DOOR 4817: ruling 64 on the per-worker template fixture (`db_util.py`) and ruling 123 on its re-binding

## Basis
- **Who I am.** I am BYPASS DOOR 4817, running as Claude Opus 5.5. My definition pins extra-high effort. The founder asked for high. I ran as defined.
- **Independence.** I made none of what I judge. That covers plan 4735, the witness module of maker 4752, the build of maker 4797, and every prior door. I spawned no agent. I pushed nothing, used no `gh` and no network, and wrote nothing outside `<S>/4817/`. I did not read door 4816's verdict.
- **Tips.**
  - Judged: `fd31329c4362ca7a462885d4bab06df5870d13f5`, tree `83dd56e5…`. It is 3 commits (`81827d4c`, `c5653a1c`, `fd31329c`) on `91dbcdbf`, which descends from `aec4670b`.
  - Read from W2's object store. I made a detached worktree at `<S>/4817/wt`. The only commands I ran against W2 were git object reads and `worktree add`/`remove`.
- **Read whole:**
  - this unit's brief, the standing door brief r17, and door 4816's brief (for the sources);
  - `THE_HANDOFF.md` §2, §3 and §8 (with §8.8); §4.7 is the records door's, so I did not read it;
  - `TESTING_DOCTRINE.md`;
  - `STANDING_AUTHORITY.md` rules 28, 36 and 38;
  - on `main` `85434a0e`: rulings 64 and 89, ruling 123, and the whole of `CHECKER_CHANGES.md` entries 1–24 (with 12, 14 and 23 in full);
  - plan 4735, plan door 4750, maker 4752's brief and both reports, and builder 4797's brief and report;
  - at the tip: `db_util.py`, `test_zero_leak_template.py`, `tools/stranger.py`, `stranger_capture.py`, `STRANGER_STAGE1.md`, the contract, and the suite-integrity guard;
  - the sealed runner's `partition`, `run_shard` and `sweep` (imported, never run).
- **Clock.** Host `date`, IST: start 07:29:19, end 08:31:21 (03:01:21 UTC).
- **Rooting.** Every test run went through `<S>/4817/run.py` with `python3 -B -P` and the worktree first on `sys.path`. All 24 run logs print `db_util module: <S>/4817/wt/packages/spine/tests/db_util.py`. My drive scripts insert the same root.
- **Database.** Worker 4817, container `spine-intake-test-pg-4817`, port 10318. Runs were sequential.

## Part 1 — ruling 64: "Does this change weaken, skip, or give a bypass to any check the instrument performs?"

**1.1 Guarantees before and after, judged** (base = `91dbcdbf`'s fixture, which is `aec4670b`'s, sha `1fdd84c3…`; tip = `b3c16662…`).

| # | At 91dbcdbf (fresh container every class) | At fd31329c | Verdict | Pinned by (my run) |
|---|---|---|---|---|
| 1 | Every class gets all migrations, in order, `ON_ERROR_STOP`, into `postgres`; a failure raises with the migration's name | Once per process into `spine_template`; each class's `postgres` is a clone. A failed build leaves `_SEALED` None and the next class retries | same content, moved to a witness | l (σ9 red at :368) |
| 2 | No row or sequence step crosses classes | `DROP … WITH (FORCE)` + `CREATE … TEMPLATE` per class | same | d (σ5 red at :268) |
| 3 | Roles, attributes, memberships and role settings are fresh | Fingerprint terms `r\|`, `m\|`, `s\|` force a loud rebuild | same for all the tree writes | e, f, g, h (σ6door reddens e only; σ6m f; σ6s g; σ6r e and h) |
| 4 | Parameter privileges are fresh | `a\|` term | same | i (si at :319) |
| 5 | Databases are fresh; a template cannot be pre-written | The seal, `d\|` and the template's session count `z\|` | same | b (s3 at :233, s4 at :236), c (sc at :252); my drives B and G |
| 6 | The settings file and server settings are fresh | `f\|` and `g\|` terms | same | o (so at :409); `g\|` alone has no witness |
| 7 | Tablespaces, prepared transactions and slots are fresh | `t\|`, `p\|` and `l\|` terms | same, but **no witness** | my σT: all 15 witnesses green while a tablespace reaches the next class. `p\|` is vacuous: `max_prepared_transactions` = 0 |
| 8 | The migration corpus is today's | Corpus digest check | same | j (s7 at :333) |
| 9 | `docker rm -f -v` + `docker run` on every class, unconditionally | Only on a (re)build; `_live()` checks id and running flag | moved | a (s1 at :213), k (s8 ERROR at :349) |
| 10 | `stop_db` removes the container and its volume | Drops the clone; `cluster=True` is the old path | moved | a (s2 at :217) |
| 11 | At process exit nothing happens; the container is left whenever the last class skipped `stop_db` | Removed iff this process built it | **stronger** | m (sm at :380), n (sn at :394). The owner-prefix check has **no witness**: my σH leaves m and n green |
| 12 | Rebuilds are silent | Every rebuild after the first prints a line on stderr | new | l's second leg (sl at :369) |
| 13 | Fresh filesystem, shared catalogs outside the fingerprint, no surviving backend, fresh template0/1, cluster counters reset | All of these persist within a process | **weaker, new with this landing** | none. Driven below (B1) |
| 14 | Minted identities are fresh per class | Shared per process (A8) | weaker | none needed: no reader (grep of product, migrations and verifier) |
| 15 | A leaked client reconnects into the next database | Same hazard, with a ~0.2 s gap instead of 15–25 s | same class | none (disclosed) |
| 16 | SIGKILL leaves the container | Same; the hook is skipped | same | disclosed (`ponytail:` at :102–104) |

**1.2 Cross-run (i): the new witnesses over the OLD fixture.** I laid `91dbcdbf`'s `db_util.py` over the tip, uncommitted.
- Result: `Ran 15 tests in 557.045s` / `FAILED (failures=12, errors=1)`.
- FAIL: a, b, c, e, f, g, h, i, j, k, m, o.
- ERROR: l, with `TypeError: start_db() got an unexpected keyword argument 'fresh_cluster'`.
- Green: d and n, both green by construction.
- This is exactly the twelve-plus-one the maker reports.
- At the clean tip: `Ran 15 tests in 326.205s` / `OK`. The exit hook left 0 containers.

**1.3 Cross-run (ii): every sabotage, one hunk on my copy of the tip, uncommitted.** I re-derived each one as an exact single replacement (`<S>/4817/mksigma.py`).
- 16 of the 18 are `cmp`-equal to the builder's.
- s5 differs only in placement: my clone sits under the first `if reason:`, the builder's under a moved one. Same semantics.
- sm differs by one blank line.
- **The count is eighteen, not nineteen** (A1).
- Every run below restored `db_util.py` to `b3c16662…` and left `git status --porcelain` at 0 lines (`<S>/4817/batch.jsonl`).

| σ | witness | summary | first red |
|---|---|---|---|
| s1 always rebuild | a | `Ran 1 test in 81.041s` `FAILED (failures=1)` | :213, the ids differ |
| s2 stop removes container | a | `28.488s` `FAILED (failures=1)` | :217 `'' != '251f…'` |
| s3 seal without ALLOW_CONNECTIONS false | b | `23.943s` F=1 | :233 `OperationalError not raised` |
| s4 no `d\|` | b | `24.346s` F=1 | :236 |
| sc no `z\|` | c | `22.761s` F=1 | :252 `1 != 0 : a row written into the template after its seal reached the next class` |
| s5 clone only on rebuild | d | `24.549s` F=1 | :268 |
| s6door no `rolbypassrls` | e–h | `Ran 4 tests in 96.467s` F=1 | e only, :281/:199 |
| s6m no `m\|` | e–h | `104.594s` F=1 | f only, :290/:199 |
| s6s no `s\|` | e–h | `93.490s` F=1 | g only, :299/:199 |
| s6r no `r\|` | e–h | `66.393s` `FAILED (failures=2)` | e and h, :281 and :308 |
| si no `a\|` | i | `24.938s` F=1 | :319/:199 |
| s7 no corpus check | j | `25.084s` F=1 | :333 `[(1,)] != [(0,)]` |
| s8 no container check | k | `23.464s` `FAILED (errors=1)` | :349 → `RuntimeError: psql on template1 failed: … No such container` |
| s9 migrate into `postgres` | l | `69.264s` F=1 | :368 `Tuples differ` |
| sl loud line gated on `_SEALED` | l | `67.716s` F=1 | :369 `assertRebuilt` |
| sm no exit hook | m | `41.059s` F=1 | :380 |
| sn exit hook unconditional | n | `18.895s` F=1 | :394 |
| so no `f\|` | o | `19.619s` F=1 | :409/:199 |

Every first-red line equals the builder's table.

**1.4 Cross-run (iii): my own drives** (`<S>/4817/drive/drive.py`, real class boundaries in one process). At the tip: `Ran 14 tests in 113.756s` / `OK`.
- **A role created in class 1 is absent in class 2,** and the rebuild line names "moved since the seal".
- **A template written after its seal** is never cloned, by two routes:
  - B: `IS_TEMPLATE false ALLOW_CONNECTIONS true`, write, re-seal;
  - G: a different database renamed in under `spine_template` and re-sealed, caught by `z|`.
- **A `pg_file_settings` write without reload** forces a rebuild (C). Witness o is also green.
- **A tablespace** forces a rebuild (D).

My own sabotages, which the maker never tried:
- **σT (the `t|` term removed).**
  - The 15 witnesses: `Ran 15 tests in 318.402s OK`.
  - My D pair: `Ran 2 tests in 18.763s FAILED (failures=1)`, `[(1,)] != [(0,)]`. The tablespace reaches class two silently.
- **σH (the exit hook without its owner check).**
  - m and n: `Ran 2 tests in 57.138s OK`.
  - My child process builds the container, then puts a foreign one under the name and exits. Under σH the foreign container is removed. At the tip it is left alone (`85d10ea8da20`), and I then removed it.

**1.5 Revert one move alone.**
- Digest alone (the `aec4670b` contract over the tip): `test_stranger` `Ran 34 tests in 1.536s` / `FAILED (errors=44)`. All 44 errors read `Refused: source differs from reviewed contract: packages/spine/tests/db_util.py`.
- Bytes alone (base `db_util.py` + the tip contract, on a planted root): REFUSED.
- "Widen one pin by one" does not apply. The unit moves no count, anchor or allowance; its one pinned value is a sha256.

**1.6 Incumbents at the clean tip.**
- `test_stranger` + `test_suite_integrity` + `test_gate_shards`: `Ran 55 tests in 48.676s` / `OK`.
- `check_source()` on the worktree: PASS, 14 files bound.
- Syntax trees:
  - `db_util.py` at `81827d4c` ≡ `fd31329c`;
  - `test_suite_integrity.py` base ≡ tip once docstrings are stripped (unequal with them);
  - `test_process_export.py` and `test_migration_release.py` ≡ base once their one keyword is removed;
  - `db_util.py` lines 1–49 are unchanged;
  - the witness module is unchanged from base to tip.
- Census (by syntax tree): 166 `start_db` call sites in 113 files; 152 in `setUpClass`. Outside `setUpClass`/`tearDownClass`, only `test_process_export` (:57 `fresh_cluster`, :89).
- Partition (imported from the sealed runner):
  - 153 → 154 modules;
  - shard sizes `[26,26,26,25,25,25]` → `[26,26,26,26,25,25]`;
  - 0 of 153 moved;
  - `test_zero_leak_template` lands in shard 4;
  - `check_complete` returns `[]`.

**1.7 The two keyword accommodations are the right ones.**
- **`test_process_export`** must have a container of its own. It patches `_run` to bind 127.0.0.1 and asserts the container is gone after stop. A clone runs no `docker run`, so `fresh_cluster=True` is required.
- **`test_migration_release`** runs its own container under the worker's name. It needs `stop_db(cluster=True)` to free the name. A plain `stop_db` would leave the template container in the way.
- **Who else acts outside its own database** (grep of tests for `docker`, `pg_ctl`, `ALTER SYSTEM`, `pg_reload_conf`, `COPY … TO`, `TO PROGRAM`, `lo_export`, `pg_file_write`, `CREATE TABLESPACE`, `ON PARAMETER`, `COMMENT ON ROLE|DATABASE|TABLESPACE`, replication slots and origins, `CREATE/ALTER/DROP DATABASE`, `os.fork`, `multiprocessing`):
  - `test_worker_seams` (`docker restart`/`stop`/`start` at :613/:731/:700). It is right on clones: the id persists and a stopped container trips `_live()`.
  - The role writers `test_console`, `test_assignment` and `test_tenancy_guard`. They restore in `finally`, and the fingerprint backs them.
  - `test_migration_release`, in its own container.
  - `test_gate_shards`, against a decoy `docker`.
  - Nothing else.
- **Cluster-wide reads.**
  - The four cluster-wide advisory-lock reads (`test_confession` :1869 and :2091, `test_pipeline` :2557, `test_journey_4` :293) all assert **zero**. A leaked lock fails them loudly; it cannot pass them falsely.
  - The xid spoof at `test_governed_handoff` :1009–1027 is unaffected by growing xids.
  - No test holds a session token at module level.

**1.8 The disclosed ceilings — which are new with this landing.**
- **New, and driven.** I ran the same drive pairs (E/F/I) at the tip and with the old fixture laid over it:

  | Leftover in class 1 | Class 2 at the tip | Class 2 with the old fixture |
  |---|---|---|
  | `COMMENT ON ROLE spine_app` | `[('door 4817 fictional probe',)]` | `[(None,)]` |
  | Advisory lock held by a leaked `template1` backend | `[(1,)]` | `[(0,)]` |
  | A file written by `COPY … TO '/tmp/…'` | `[(26,)]` | `[(None,)]` |

  - Neither run printed a rebuild line.
  - Run lines: `Ran 6 tests in 20.063s OK` at the tip; `Ran 6 tests in 107.611s OK` with the old fixture.
  - Replication origins share the same mechanism (a shared catalog in PGDATA, destroyed by `docker rm -f -v`); I established that by reading, not by driving.
  - So **four of the five named ceilings are weakenings THIS landing introduces.** Each is disclosed with a `ponytail:` mark and an upgrade path (`db_util.py`:85–95), but described as pre-existing (B1).
- **Predates the landing.** Only the reconnecting leaked child.
- **Not weakenings.** `pg_tablespace` and role oids are in the fingerprint, but unwitnessed (σT shows it). SIGKILL behaves the same as at base.
- **New but not named anywhere:** `pg_subscription`, `pg_shseclabel`, template0/template1 contents, cluster counters and statistics, and leaked threads as well as children (A2). No test in the tree reaches any of them.

**1.9 Register-entry draft (builder's report, "The drafted register entry").** Its shape follows the precedents: what changed, why, the control, A9, ruling 123's five conditions, doors, ceilings, revert (U2 with U1, one command newest first, each U2 revert carrying its digest), and digest. What it lacks is in A1–A3.

**Answer to Part 1: NO.** No check in the tree is weakened, skipped or bypassed at this tip:
- every assertion's bytes are unchanged, or AST-equal but for one keyword;
- every state the tree's tests write is fingerprinted and witnessed, and all 18 sabotages redden their named witness;
- the instrument's own isolation is weaker than a fresh container in the respects of 1.8. Those are latent (no test writes them) and adjudicated as named ceilings (door 4750's A1, the hand's brief). But their disclosure misstates their novelty (B1).

## Part 2 — ruling 123: "Does this re-binding of `db_util.py` bind unreviewed bytes or weaken the instrument?"
- **The digests.**
  - The contract binds `1fdd84c3…7673` at `91dbcdbf`/`aec4670b`, `40d08f2a…77d9` at `81827d4c`, and `b3c16662…8b8b` at `fd31329c`.
  - Each equals that commit's `db_util.py` sha256.
  - Every tip digest equals the tip's bytes (0 mismatches).
- **Field by field,** `aec4670b`/`91dbcdbf`/`81827d4c` against the tip: the keys, `reviewed_base` `ac26388c`, the 6 `required_ids` and the 14 names are equal. Only `db_util.py` differs.
- **The other 13 files.** `git diff --quiet aec4670b fd31329c -- <the other 13>` gives rc 0.
- **Planted roots from git objects only** (`<S>/4817/planted.py`):

  | Files at | aec4670b contract | 81827d4c contract | tip contract |
  |---|---|---|---|
  | `81827d4c` | REFUSED `…db_util.py` | PASS, 14 files | REFUSED |
  | tip | REFUSED `…db_util.py` | REFUSED `…db_util.py` | PASS, 14 files |

- **The refusal was recorded first, both times.** In the maker's logs, `refusal-first.log` (mtime 03:16:09 IST) reads `check_source: Refused: source differs from reviewed contract: packages/spine/tests/db_util.py`. That precedes `81827d4c` (committed 03:25:57). `refusal-first-2.log` (04:21:25) precedes `fd31329c` (04:21:44). Both precede this NO.
- **What the replay rests on at the tip.**
  - `tools/stranger.py replay` runs `_child` in a new session. Its journeys import `db_util`. Journey 1's `start_db` builds one container from nothing and migrates once; journeys 2–5 get clones. `test_capability_ledger` uses no database.
  - On a normal exit the child's hook removes that container. A supervisor timeout's SIGKILL skips the hook (`STRANGER_STAGE1.md` already leaves escaped containers to the owner).
- **The stranger's conclusion** rests on: ten route responses whose head is bracketed by database reads; fourteen CLI verdicts (grammar, status, head pin); the lifecycle; and blob identity.
  - None of these reads a minted value. The verifier has 0 matches for `operator_id|created_at|applied_at|updated_at|password`, and no product module reads `schema_migrations`.
  - A clone equals a fresh migration but for those values: witness l, green at the tip.
  - CLI reuse demands equal body, CA, head, source, verifier and mode. Bodies carry run-time ids, so seed identities shared across journeys change no verdict.
  - The re-binding changes no line of the instrument's own code.
- **Answer to Part 2: NO.** The digest binds exactly the reviewed bytes `b3c16662…`, and it weakens nothing the replay checks.
  - This NO covers those bytes only. B1's cure changes `db_util.py`, which needs a third digest move under ruling 123 afresh.

## What a person sees
- **Members, operators, recipients:** nothing.
- **A maintainer or door:**
  - the same test names and verdicts, and faster shards;
  - a rebuild line on stderr, which a green oracle never prints;
  - containers removed at exit by the process that built them.

## BLOCKING

**B1. The bound fixture and the witness header say the un-fingerprinted ceilings already existed with the old fixture. For four of the five that is false, and it hides the very weakening ruling 64 asks about.**
- **The text.**
  - `db_util.py`:83–84: "**What it does not see** (door 4750's A1; each a hazard of the old fixture too, with a 15-25 s gap in place of a fraction of a second)".
  - `test_zero_leak_template.py`:27–28 (U1's bytes): "CEILINGS NO WITNESS HERE REACHES CHEAPLY (door 4750's A1), each a hazard today as well, with a longer gap".
- **Driven at `fd31329c` against the old fixture** (1.8): a shared-object comment, an advisory lock held by a leaked `template1` backend, and a superuser-written file all reach the next class at the tip, silently. Under the old fixture none does. Replication origins fail the same way, by reading.
- **Where the claim came from.** It was true only of the reconnecting child. Plan 4735 §9 says it of "Leaked child processes" alone, and door 4750's A10 row says "(the same hazard as today, by reading)" of that row alone. The makers relayed it onto every ceiling (§3.5).
- **Cure.** Words only. Name the filesystem beyond the settings file, the advisory lock, `pg_shdescription` and replication origins as **new with the clone fixture**, and the leaked child as the one that predates it.
  - In `db_util.py` this is a bound file: the cure needs a third digest move, with the refusal recorded first, one digest, and an ordinary door and a ruling-123 door on those bytes.
  - In the witness header it must be done by a non-builder, since the builder may not touch witness bytes.

**B2. The suite-integrity guard's new premise overstates what the witnesses cover.**
- `test_suite_integrity.py` (commit `c5653a1c`, whose message says the same) now reads: "`test_zero_leak_template` witnesses that a row, a sequence step and each cluster-wide leftover are gone for the next class".
- That universal is false at the tip. A shared-object comment, a leaked backend's advisory lock and a container file all reach the next class with no rebuild (1.8), and `db_util.py`'s own comment lists them as unseen.
- **Cure.** Words only, not bound: "each cluster-wide leftover the fixture's fingerprint reads (`db_util.py` names those it does not)", and the same in the message if the commit is carried.

## Advisory
- **A1. Fix the count of sabotages in the register draft and the builder's report: it is eighteen, not nineteen.**
  - The builder's table and its batch (`sigma_batch.py`: 1 tip run + 18 σ) both hold eighteen. This brief carried the same nineteen.
  - Cure: "eighteen one-hunk sabotages", enumerated (§3.3).
- **A2. Gaps in the register draft against its precedents (entries 14, 23, 24).**
  - Add a **Commits** bullet: makers and model, `40d08f2a…` bound at `81827d4c`, and landed shas found by their `cherry picked from` lines.
  - **Condition 4's evidence must be retrievable at the landing** (rule 38). The refusal logs live only in `<S>/4797/logs/`, so carry the maker's report as evidence.
  - Name which door answered which question. Door 4817 answered 64 and 123 in separate lines, as door 4704 alone did in entry 23.
  - Correct A9's sentence:
    - "six required tests run … on clones" should be five; the ledger test uses no database;
    - "removes that container at exit" holds on a normal exit only.
  - Ceilings:
    - mark the four as new (B1);
    - add the in-fingerprint, unwitnessed terms `l|` and `g|` (and `p|`, vacuous at `max_prepared_transactions` 0);
    - add the unnamed `pg_subscription`, `pg_shseclabel`, template0/template1 contents, cluster counters and statistics, and leaked threads.
  - Carry forward door 4704's A1: `reviewed_base` `ac26388c` is stale.
  - The keyword accommodations follow the note precedent after entry 13.
- **A3. Two load-bearing hunks have no witness.**
  - The `t|` term (σT: 15 green, tablespace carried).
  - The exit hook's owner check (σH: m and n green; my child shows the foreign container destroyed).
  - Both are disclosed. Cheap legs exist if the hand wants them pinned: my D pair (one build) and `hook_child.py`.
- **A4. A8's wording names the wrong signing secret.**
  - The journey, `LivingLoop` and console classes set a fixed `SPINE_SESSION_SECRET="test-session-secret"` and never restore it. With shared operator ids, a token from one class is valid in the next under that fixed secret, not only the per-process one.
  - No test carries a token across classes (grep).
- **A5. All three commit trailers cite "ruling 148", which is the campus-exit ceremony.**
  - The basis is PR-148 with rulings 64, 89 and 123.
  - Re-cut the trailers at landing; carried as written they would state a false basis. This is door 4816's charge 7.
- **A6. `db_util.py`:72–74 can be sharpened in the same cure as B1.**
  - "with the cluster as it was at the seal" is true only of the fingerprinted state. The next block qualifies it, but "its fingerprinted state" would make the sentence true on its own.

## Could not verify
- **Ruling 123's condition 1** (the ordinary door's signature on these bytes): door 4816's verdict was not mine to read.
- **CI/Linux:** fingerprint stability (the `z|` stats flush, sound by reading of the engine's flush-before-ReadyForQuery), clone timings, and the exit hook.
- **Not run by me:** the named replay, the full oracle, and the whole tree on clones (the builder's six-shard claim).
- **Leaked threads and children:** whether any thread or child in the 30 modules that spawn them outlives its class.
- **By reading only:** replication origins, `pg_subscription` and `pg_shseclabel`.
- **The bytes behind the 03:16 refusal log:** the log names no digest. That they were `40d08f2a…` rests on the maker's report. My refusals are reproduced from committed objects.
- **Maker 4752's prototype runs:** not re-run.
- **Dangling volumes:** not attributable on a shared daemon. Every removal I issued carried `-v`.

## Closure
- **Container:** `spine-intake-test-pg-4817` is gone (`docker ps -a --filter …` → 0). Every removal carried `-v`. I touched no other container and never touched `spine-scratch-pg`.
- **Worktree:** `git -C W2 worktree remove --force <S>/4817/wt` rc 0, and `worktree list` shows none of mine. It was clean (0 porcelain lines) at `fd31329c` before removal.
- **Processes:** none of mine running (0).
- **Orchestrator's worktree:** 0 status lines.
- **What I wrote,** only under `<S>/4817/`:
  - scripts: `run.py`, `batch.py`, `mksigma.py`, `planted.py`, `astcmp.py`, `drive/drive.py`, `drive/hook_child.py`;
  - `sigma/`, `logs/`, `batch.jsonl`, the `planted-*` roots, and `CHECKER_CHANGES.main.md`;
  - fictional data only.
- **Slips, disclosed.**
  - One pair of drive runs was void. zsh did not split `$N`, so it ran 0 tests in 0 s and touched no database. The old-fixture overlay laid during it was restored (sha `b3c16662…`, 0 porcelain lines), and the pair was re-run.
  - I ran one read-only `docker exec … psql -c "show max_prepared_transactions"` into my own container while σ s1 was running. s1 still reddened at its predicted :213.
- **Harness refusals:** none.

REFUSED
NO
NO
