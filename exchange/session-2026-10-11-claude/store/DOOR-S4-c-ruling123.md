# DOOR-S4-c: second door under ruling 123 over the STORE gate cures (worker 4876)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

*2026-10-11, 05:27–05:38 IST, read from `date`. I am report-only and built none of this.*

- **Subject:** W = `/Users/deepankerseth/Work/.libration-platform-worktrees/store-gate-cures-4862`, branch `claude/store-gate-cures-4862`, delta `d1f0cba2d` → `758fb6b9e302bc1832f8048e1553d74af3fcc25c`. That is five commits touching four files: `git diff --stat` → `176 insertions(+), 13 deletions(-)`.
- **Method:** every run used `git archive` exports by sha, with the walled paths excluded, under `.../scratchpad/4876/{base,tip}`. All database work ran on container `spine-intake-test-pg-4876`, image `sha256:2ba9ca5f…` (local, nothing pulled).
- **State at the end:** `git -C W status --porcelain --ignored | wc -l` → `0`. HEAD is still `758fb6b9e…`. `docker ps -a --filter name=spine-intake-test-pg-4876` → 0 lines. No other worker's container was touched.

**Ruling 123's question: does this change "bind unreviewed bytes or weaken the instrument?" My answer is NO.** The evidence follows.

## Bind unreviewed bytes: no

**(a) The pins are unchanged, and 0129 is untouched.**
- `git diff d1f0cba2d 758fb6b9e -- db/apply_harness.py | grep -n SHA256` printed nothing (`exit-grep=1`).
- `git diff --name-only … -- db/migrations/ | wc -l` → `0`.
- The constants, read by AST from both exports:
  - base: `STORE_MIGRATION_SHA256 93465f2498a932df…`, `STORE_HOOK_BODY` 5231 B, sha256 `ef313536288e4a25…`;
  - tip: identical.
- The pin sits at `db/apply_harness.py:237–238`, and the hook comment and body at `:252–253`.
- `shasum -a 256` of 0129 gives `93465f2498a932df8b4fecf40396e8bed6630348a52b647109b18c7950b09330` at both base and tip. That is the digest DOOR-S1 (4849) reviewed (its report, line 24).

**(b) `ALLOWED_WEAKENINGS["0129"]` (`test_migrations.py:190`) is exactly the shapes of the reviewed 0129.**
- My `count0129.py` uses the module's own `_WEAKENING` over `strip_comments` of the tip 0129. It prints `weakening found: 29 {'CREATE ROLE': 2, 'GRANT': 26, 'ALTER FUNCTION': 1}` and `equal-in-order: True`.
- The entry lists the same 29 entries.
- It printed each statement. In file order:
  - the two `CREATE ROLE … NOLOGIN NOSUPERUSER NOBYPASSRLS …`;
  - 26 GRANTs, ending with `GRANT spine_activation_invalidator TO CURRENT_USER` and `GRANT CREATE ON SCHEMA activation TO spine_activation_invalidator`;
  - `ALTER FUNCTION activation.invalidate_owned_source() OWNER TO spine_activation_invalidator`.
- L6 compares the ordered list for equality (`:1645–1656`), so the entry admits nothing beyond these 29.
- Sabotage on a scratch copy (a run beyond the named checks): appending one `GRANT SELECT ON spine.tenants TO spine_app;` to 0129 → `FAIL: test_no_silent_weakening_after_migration_zero` / `Lists differ: [… 'ALTER FUNCTION', 'GRANT'] != […]`.
- The other enumerations, from `enums-base.json` and `enums-tip.json`:
  - `AW keys added ['0129'] removed [] changed []`;
  - `GT added ['activation.global_source_epoch'] removed []`.
- That GLOBAL_TABLES name is already in the harness's `GLOBALS` at base (`db/apply_harness.py:70–71`). DOOR-S1 §1 confirms that line came from the singleton candidate.
- `PLPGSQL_SELECT_INTO["0129"]` (`:129–133`):
  - My script finds `select-into: 27 all inside $$: True` (28 `$$` markers).
  - The targets equal the enumeration (`enum equal: True`).

**(c) The authority re-pin is a proposal over exactly the disclosed bytes.**
- `shasum`: base blob `150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2`, 16942 B. Tip blob and W both `c2edd67dc8a5c97030a7c814629d3c89a72db343bab67baf8bbf62555335730e`, 17671 B.
- I applied `git diff d1f0cba2d 758fb6b9e -- packages/spine/activation/authority.py` to a copy of the base blob: `apply-exit=0`, sha256 `c2edd67d…730e`, 17671 B, and `cmp` against the tip gives `0`. So the new bytes are the base plus the disclosed diff and nothing else.
- `git diff --name-only … -- packages/spine/tests/notification_activation_store_data/ | wc -l` → `0`. No accepted evidence file was edited.
- The old digest's footprint at base: `git grep -c 150ba9b0dee1547a d1f0cba2d` (walled paths excluded) → `files=19 lines=60`, `exchange-files=15`. That matches the record's line 29.
- **The record names no reviewing door.** `AUTHORITY-REPIN.md:3–5` says it is "a proposal for a reviewed record, not the record itself … A checker that did not make it decides". It claims no review that has not happened. See A1.

**(d) No sealed or bound file was touched.**
- The delta's four files are `db/apply_harness.py`, `exchange/store-gate-cures-2026-10-11/AUTHORITY-REPIN.md`, `packages/spine/activation/authority.py` and `packages/spine/tests/test_migrations.py`.
- None is in `tools/session.py`'s `SEALED` (12 paths, printed from the tip). None is canon, `evals/*` or the root `.gitignore`.
- `tools/stranger_sources.json`: `cmp` base/tip `0`. Its 14 `files` keys overlap the delta in `[]`.

## Weaken the instrument: no

**(a) The harness: only the four calls change.**
- `astcmp_harness.py`: `psql call count: base 276 tip 276`. Changed calls are at tip lines `[2383, 2415, 2426, 2502]`.
- After stripping `tenant=TENANT` from those four, and setting the bind probe's `user` back to `'postgres'`: `AST equal to base after stripping: True`.
- So no `named=`, `expect_fail`, assertion, role list, constant or step changed. Everything else in the diff is comments (`:2370–2382`).
- One correction to the brief's wording: `user="spine_app"` (`:2388`) changes the value of an existing keyword. It is not an addition (A2).

I drove the semantics on my container with `probe_0083c.py`. It applies 129 migrations, then the harness's own `ALTER ROLE spine_app LOGIN` act from `:1399`. Results:
- **Anonymous flip, harness form** (no tenant, no actor, as postgres): `exit=3`, `ERROR: the gravest switch is never anonymous: …`, `CONTEXT: PL/pgSQL function spine.a_freeze_names_its_human() line 101 at RAISE`.
  - PL/pgSQL line 1 is 0083's file line 198 (the `$$`), so line 101 is `0083…sql:298`, the BEFORE-seat raise.
  - The trigger is `send_policy_freeze_names_its_human`, BEFORE UPDATE (`0083:359`).
  - 0129's hook was attached: the catalogue lists `activation_policy_source:invalidate_owned_source` on `send_policy`.
  - With the tenant set, the result is the same (line 101).
- **Seat-open** (the only `expect_fail` among the three campus probes):
  - base form (no tenant): `ACT1 refusal / CONTEXT_INVALID / activation.invalidate_owned_source() line 17`;
  - tip form (`tenant=TENANT`, postgres): `exit=3`, `ERROR: this switch is already where you are putting it: …`, `CONTEXT: PL/pgSQL function spine.a_freeze_names_its_human() line 59 at RAISE`. That is `0083:256`, the AFTER seat's `IF TG_OP = 'INSERT' AND NOT moved`.
  - `a_freeze_names_its_human` is defined only in 0083 (`grep -ln`). The refusal is 0083's own, carrying the harness's exact `named=` text.
- **Frozen arrival and campus lift:** the base forms are refused `CONTEXT_INVALID`. The tip forms give `exit=0`, `campus rows: 1 tenant episodes: 1`, then `campus frozen now: f tenant episodes: 2`.
- **Bind:** the base form is refused `CONTEXT_INVALID`. The tip form (spine_app plus TENANT) gives `exit=0` and `global harness episodes: 2`. `global epoch: 2` shows that 0129's hook ran on the real path.

**(b) `test_migrations.py`: one exception added, no assertion removed.**
- `astcmp_tm.py`: added `assign:PLPGSQL_SELECT_INTO`. Changed: `ALLOWED_WEAKENINGS`, `GLOBAL_TABLES`, `test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING` and `test_counting_tripwire_no_invisible_shapes`.
- `_SELECT_INTO` and `_WEAKENING` patterns are unchanged (`SELECT_INTO same True | WEAKENING same True`).
- The anchor test: `replaced: [126, 67] equal after 126->106, 67->64: True`. Only the two anchors moved.
- The tripwire: its first four statements are equal. `assertNotRegex(text, _SELECT_INTO, …)` became `into = [...]` plus `assertEqual(into, PLPGSQL_SELECT_INTO.get(version, []), …)`.
- Assertion census: base `assertEqual 19, assertNotRegex 1`; tip `assertEqual 20`. Every other count is equal, so none was removed.
- Sabotage (beyond the named checks), each on a scratch copy:
  - `SELECT … INTO sabotage_t` appended to 0128 → `Lists differ: ['sabotage_t'] != []`;
  - a 28th in 0129 → `Lists differ`.
- Tip: `Ran 10 tests in 0.474s` / `OK`. Base: `Ran 10 tests in 0.471s` / `FAILED (failures=4)`. The four, verbatim:
  1. `FAIL: test_ENABLE_REPLICA_TRIGGER_IS_AN_ENUMERATED_WEAKENING` — `AssertionError: 126 != 106 : the ENABLE ALWAYS TRIGGER anchor moved. …`
  2. `FAIL: test_counting_tripwire_no_invisible_shapes` — `AssertionError: Regex matched: 'SELECT x.tenant_id,x.synthetic,x.timezone INTO t' …`
  3. `FAIL: test_no_silent_weakening_after_migration_zero` — `AssertionError: Lists differ: ['CREATE ROLE', 'CREATE ROLE', 'GRANT', 'G[235 chars]ION'] != []`
  4. `FAIL: test_rls_law_every_table` — `AssertionError: 'tenant_id' not found in '\n    singleton smallint PRIMARY KEY CHECK (singleton = 1), …`

**(c) `authority.py`: behaviour unchanged.**
- I re-drove 4862's `session_equiv.py` method from a copy pointed at my exports, extended with a hex-letter expected tenant (whose upper case is a real variation) and role `spine_app`.
  - Result: `cases=96 differing=0`, and `maker-subset cases=24 differing=0`.
  - Outcome classes: `{'refusal:CONTEXT_INVALID': 80, 'ok': 4, 'native:psycopg.errors.InvalidTextRepresentation': 12}`.
  - The four `ok` cases are both expected tenants, each matched in lower and upper case, as registrar under read committed.
- The guard is untouched: `cmp` on `packages/spine/tenancy.py` gives `0` (`assert_session_tenant` at `:78`).
- The guard is not copied: no string constant containing `current_tenant` or `app.tenant_id` remains at the tip (`[]`). At base it was at line `270`. The call is at `authority.py:280`.
- `test_tenancy_guard`, tip: `Ran 11 tests in 19.950s` / `OK`.
- `test_tenancy_guard`, base: `FAIL: test_NO_MODULE_KEEPS_A_PRIVATE_COPY_OF_THE_LAW` / `AssertionError: Lists differ: [] != ['packages/spine/activation/authority.py']` / `… read the tenant context directly instead of calling the one guard` / `Ran 11 tests in 21.212s` / `FAILED (failures=1)`.
- The test names the file, not the line. Line 270 is where base `_session`'s constant sits, which I found by reading the file.

**(d) The gate: GREEN at the tip, RED at the base, at the bind probe.** I used 4862's `run_gate.py` method, copied and pointed at the exports.
- **Tip** (05:33:30–05:34:45): `gate-tip-exit=0`, 169 lines, 129 `• applied` lines. Last line: `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`.
  - The stdout sha256 `94616793a83e241059ee98da2af22e42879c2ccebcb6cfbab1f1838bac8c21ac` is byte-identical to the maker's `gate-c1c.stdout` (`diff-vs-maker=0`).
- **Base** (05:35:00–05:35:55): `gate-base-exit=1`, 147 lines. stderr: `✗ psql failed (as postgres):` / `SET app.freeze_actor = 'harness';SET app.freeze_reason = 'probe: the bind is real';UPDATE spine.send_policy …` / `ERROR:  ACT1 refusal` / `DETAIL:  CONTEXT_INVALID` / `CONTEXT:  PL/pgSQL function activation.invalidate_owned_source() line 17 at RAISE`.
- The first 147 lines of the two runs differ only at lines 131–132, by an oid and by catalogue ordering (A4).
- So the cures move the verdict only by bringing the probes under the approved D6 context. No check was loosened.

## BLOCKING

**None.**

## Advisory

- **A1. `AUTHORITY-REPIN.md` names no reviewing door, and landing without the re-pin leaves a known-stale pin.**
  - It claims no review, which is honest. But it should name the doors that sign `c2edd67d…` before anyone acts on it.
  - The refresh it proposes (steps 2–3: `native-source.json`, then the two support-file pins of its digest) is itself a re-binding under ruling 123. It needs its own ordinary door and a second door, a register entry and a revert path.
  - Until then the tip runs `c2edd67d` while `native-source.json` and three accepted authority records attest `150ba9b0`. The instrument stays sharp: by the maker's reading, the store's normal entry would refuse when run with its binding. But nothing that runs today catches the drift (I did not run that entry; see Could not verify).
- **A2. The bind probe now runs as `spine_app` (`db/apply_harness.py:2388`), a value change rather than a pure addition.**
  - It does not loosen anything. It is a success probe under a less-privileged role; the episode-count assertion (`:2390–2394`) is unchanged; and the refusal probe at `:2362–2365` stays postgres.
  - Driven: `exit=0`, 2 episodes.
- **A3. Under the new tripwire, 0129's integrity in the corpus law depends on the db-apply gate.**
  - The tripwire (`test_migrations.py:1615–1621`) is equivalent for every version except 0129. For 0129 it checks targets by position.
  - A top-level `SELECT … INTO t` at the same position would pass this law. It would be refused only by the harness's 0129 digest (`:237–238`, db-apply), as the `ponytail:` comment at `:126–128` says.
  - Both are in the oracle, but the corpus law now leans on another instrument for this one version. A reviewer should accept that knowingly.
- **A4. Gate stdout lines 131–132 are not stable from run to run.**
  - In my base run the admission line printed `oid 19264` (tip: `19261`). The native-values line printed the same CHECK texts and FK tuples in a different order: `CHECK multiset equal True order equal False`.
  - This code is identical at base and tip, so it is not this delta's doing. But any record that pins those lines' bytes will flake.
- **A5. The 0129 entry cites no `named=` probe, though the L6 failure message asks for one.**
  - It cites the D2/D3 catalogue checks instead. Both exist: `check_d2_custody` at `db/apply_harness.py:789` and `check_d3_privileges` at `:828`.
  - `test_every_CITED_probe_name_is_a_LIVE_probe_name` passes because nothing is cited. Whether catalogue assertions are an adequate re-witness is the ordinary door's question on the law change.

## Could not verify

- **Which doors are "this delta's three", and whether the ordinary door has signed the new `authority.py` bytes.** No record I read names them.
- **Whether every byte of the base harness `2b85d057…` was reviewed.** DOOR-S1's re-check reviewed `95f63f74…` (3407 lines), and the base carries later commits. That composition is outside this delta, and I did not establish it.
- **The installed 56-selector store entry and `test_notification_activation_store_support`:** not run, because they are not named. That nothing running catches the stale pin is the maker's reading, not my measurement.
- **CI on Linux:** not observed.
- **Disclosed method notes:**
  - Three sabotages and the 96-case extension go beyond the named checks.
  - The sabotage copies were partial: each also errored in `test_tuple_checks_match_the_model` (`ModuleNotFoundError: No module named 'packages.spine.statespec'`), an artifact of the copy. The targeted test went red each time.
  - One early read-only `git grep` used `cd` into W. Nothing was written.
- **Report file: not saved.** My operating instructions forbid a sub-agent writing report `.md` files and writing in any worktree, so I did not attempt `exchange/session-2026-10-11-claude/store/DOOR-S4-c-ruling123.md`. This text is the report, to be saved verbatim.
- **Scratch:** `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4876/` holds `gate-{tip,base}.std{out,err}`, `probe-0083c.out`, `session-equiv.out`, `tm-{base,tip}.out`, `tg-{base,tip}.out`, `sab{1,2,3}.out` and `scripts/`.

SAFE
