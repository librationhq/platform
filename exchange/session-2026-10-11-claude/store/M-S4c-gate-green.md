# M-S4 completion: cure 1 under Road B, gate GREEN (worker 4862)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

The database gate is now **GREEN** on my container (exit 0). One commit finishes cure 1, and all six test modules pass on the new tip. Nothing was pushed (`ls-remote` prints 0 lines) and my container is gone (`docker ps -a` prints 0 lines). Times are IST, read from `date`, 04:19–04:26.

## The commit
- **Commit:** `758fb6b9e302bc1832f8048e1553d74af3fcc25c` — `STORE: the 0083 campus probes act under the campus they seat; the gate is GREEN (F1, Road B)`.
- **numstat:** `3	3	db/apply_harness.py`.
- **The change:** three `psql()` calls gain `tenant=TENANT` and nothing else:
  - the rowless campus seated open: the INSERT near line 2418, `named="this switch is already where you are putting it"`
  - its frozen arrival: the INSERT near line 2429
  - the closing campus lift: the UPDATE near line 2505
- **Unchanged:** no grant, no edit to 0129, no `named=` string, no assertion and no role. All three still run as `postgres`.
- **Commit body:** carries the red and green lines and ends with the Claude-Session and Co-Authored-By paragraph.

**Branch** `claude/store-gate-cures-4862`, five commits on base `d1f0cba2d340eb9baf35cf8e18823f66ba49009e`:

| sha | what it does |
|---|---|
| `5503522756f0fb7d4cd101348db474646b41ee0e` | F1, part 1 |
| `861a8117a481e38198fc2712f8b8cd19ed3f2216` | F3 |
| `7d190948a3a55e3cc64ec413d83f1fd7e83429e6` | F1 follow-up |
| `d39328277016632c94c1d8d81634cbe7087b8bca` | F4 |
| `758fb6b9e302bc1832f8048e1553d74af3fcc25c` | F1 completion, this commit |

**Files at the tip, against the base:**

| file | +/− | lines | sha256 |
|---|---|---|---|
| `db/apply_harness.py` | +18 / −4 | 3443 | `1765fe09081d80601db7f72b9047a5b1a85be69142169e7717b9fd8288cfbe5f` |
| `packages/spine/activation/authority.py` | +17 / −4 | 428 | `c2edd67dc8a5c97030a7c814629d3c89a72db343bab67baf8bbf62555335730e` |
| `packages/spine/tests/test_migrations.py` | +72 / −5 | 2035 | `4bfdc0021241e5ede178acbd3b492bb18860e70a53d41dec7e7985ffeb34645a` |
| `exchange/store-gate-cures-2026-10-11/AUTHORITY-REPIN.md` | +69 / −0 | 69 | `ac5725c91afee091bc3f5e55445f8cd2357410f953667bbb0c8343dbf65a06be` |

`git status --porcelain`: 0 lines.

## Red, before this commit
Gate at `7d190948a`, `gate-exit=1`, from `gate-c1b.stderr`, verbatim:
```
✗ EMPTY WITNESS: refusal came from something other than 'this switch is already where you are putting it' (as postgres):
psql:<stdin>:1: ERROR:  ACT1 refusal
DETAIL:  CONTEXT_INVALID
CONTEXT:  PL/pgSQL function activation.invalidate_owned_source() line 17 at RAISE
```

## The gate, after this commit
**Run:** `SPINE_TEST_WORKER=4862 python3 <scratch>/4862/run_gate.py`, the same method as before, with no edit to the harness's container constant. It ran from 04:22:47 to 04:23:40 and printed **`gate-exit=0`**.

**Captures:**
- `gate-c1c.stdout`: 169 lines, sha256 `94616793a83e241059ee98da2af22e42879c2ccebcb6cfbab1f1838bac8c21ac`.
- `gate-c1c.stderr`: 1 line, sha256 `2a4e6f8ea37cf9d282ef1923f4c7645df91d3f6e2e71878272476fe462c04ed9`. It holds only my runner's own line, `[4862] gate container: spine-intake-test-pg-4862`.

There are 129 `• applied` lines. Line 129, verbatim:
```
• applied 0129_notification_activation_store.sql · sha reconciled 93465f2498a9…
```

**Admission line** (stdout line 131), verbatim:
```
• definer: admitted exactly one, activation.invalidate_owned_source() RETURNS pg_catalog.trigger, oid 19261, owner spine_activation_invalidator, body sha256 ef313536288e4a259771929a2a57a9335b083ed791b0fe8d0eab193451e460f8 (5231 B). Q92 R2: D1, D2, D3 within its stated universe, D4 shape and attachments, D5, and D6's catalogue half held at this snapshot. D4's RLS clause is step 3's (ENABLE/FORCE RLS and a policy, held above) and step 3b's policy check (the exact tenant USING/WITH CHECK, next; it refuses the run if it fails). D6 behaviour and the named ceilings are the native witness's: spine_app outside activation; sequences and MAINTAIN; table and sequence defaults; EXECUTE outside activation; roles beyond the four principals. Every other user definer stays refused
```

**Native-values line** (stdout line 132), verbatim:
```
  native values to confirm: hook proconfig ['search_path=pg_catalog, pg_temp']; regprocedure activation.bundle_bytes_v1(activation.notice_bundles); CHECK texts ['CHECK ((singleton = 1))', 'CHECK ((epoch >= 0))', 'CHECK (activation_lock_guard)', 'CHECK ((source_epoch >= 0))', 'CHECK ((authority_revision >= 0))', 'CHECK ((octet_length(last_act_digest) = 32))', 'CHECK (activation_lock_guard)', 'CHECK ((((authority_revision = 0) AND (last_act_id IS NULL) AND (last_act_digest IS NULL)) OR ((authority_revision > 0) AND (last_act_id IS NOT NULL) AND (last_act_digest IS NOT NULL))))']; format_type ['activation.global_source_epoch.singleton smallint', 'activation.global_source_epoch.epoch bigint', 'activation.global_source_epoch.activation_lock_guard boolean', 'activation.campus_control.tenant_id uuid', 'activation.campus_control.source_epoch bigint', 'activation.campus_control.authority_revision bigint', 'activation.campus_control.last_act_id uuid', 'activation.campus_control.last_act_digest bytea', 'activation.campus_control.activation_lock_guard boolean']; FK target/enforced/validated [('spine.tenants', True, True), ('activation.notice_acts', True, True)]
```
Lines 131 and 132 are byte-identical to the earlier run's (the sha256 of the two lines is `5ac52886…` in both runs).

**The 0083 line** (stdout line 148). It names the bind probe and the seat probes, verbatim:
```
• the gravest switch (0083): an UNNAMED flip refused BY NAME · the NAMED flip lands and its two episodes appear without anyone inserting one (the bind) · episode DELETE refused BY NAME · a rowless campus SEATED OPEN refused BY NAME and its FROZEN arrival is exactly ONE episode (the arrival test is the FENCE's reading) · a re-statement that moves NEITHER switch refused BY NAME · BOTH SWITCHES' own DELETE, TRUNCATE and RE-KEY refused BY NAME (an unfreeze is an UPDATE) — so the platform row's ABSENCE cannot be manufactured · ALL THREE DELETEs (the log, the campus switch, the platform switch) still refused under session_replication_role=replica (ENABLE ALWAYS)
```

**The 0127 line** (stdout line 168, the last probe), verbatim:
```
• 0127: real complete artifact proofs satisfy the card-free predicates; missing/wrong scope and card attachment refuse by their named guards. Four page subjects admit real rows and bogus_kind refuses. Global settings remain typed and immutable. Predicate evidence only, no canonical/export or delivery claim.
```

**GREEN line** (stdout line 169), verbatim:
```
db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL
```

## Tests re-run on the tip `758fb6b9e`
All with `SPINE_TEST_WORKER=4862`, through `<scratch>/4862/ut.py`, from 04:24:14 to 04:26:09:

| module | result |
|---|---|
| `test_notification_activation_store_definer_catalog` | `Ran 13 tests in 48.069s` / `OK`. It printed `native branch: 0129 PRESENT: the exact hook must be admitted natively; container spine-intake-test-pg-4862` |
| `test_notification_activation_store_support` | `Ran 44 tests in 1.347s` / `OK` |
| `test_migrations` | `Ran 10 tests in 0.759s` / `OK` |
| `test_tenancy_guard` | `Ran 11 tests in 17.092s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 38.490s` / `OK` |
| `test_archmap` | `Ran 13 tests in 5.651s` / `OK` |

## Container
The harness's own `finally` and the tests' teardown removed it. `docker ps -a --filter name=spine-intake-test-pg-4862` printed 0 lines at 04:26:26, so I ran no separate `docker rm`.

## Still open (unchanged from M-S4)
- **The store's pin on `authority.py` is stale.** The refresh is proposed for review in `AUTHORITY-REPIN.md`. No running test catches the stale pin.
- **Two `test_migrations` additions need a reviewer's ruling.** They are law changes: the `PLPGSQL_SELECT_INTO` enumeration and the `GLOBAL_TABLES` entry for `activation.global_source_epoch`.
- **The installed 56-selector entry still stops at `PRECONDITION`.** It was not run and is not mine to cure.

## Revert
To undo this commit alone, keeping history: `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/store-gate-cures-4862" revert --no-edit 758fb6b9e302bc1832f8048e1553d74af3fcc25c`.

To undo the whole unit, keeping history: `git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/store-gate-cures-4862" revert --no-edit d1f0cba2d340eb9baf35cf8e18823f66ba49009e..758fb6b9e302bc1832f8048e1553d74af3fcc25c`.

To discard the branch entirely (your call): `git -C "/Users/deepankerseth/Work/Libration AI Platform" worktree remove "/Users/deepankerseth/Work/.libration-platform-worktrees/store-gate-cures-4862"`, then `git -C "/Users/deepankerseth/Work/Libration AI Platform" branch -D claude/store-gate-cures-4862`.

## Files are in
`/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4862/`
- `gate-c1c.stdout`
- `gate-c1c.stderr`
- `msg-c1c.txt`
- `tip-*.out` (one per test module)

