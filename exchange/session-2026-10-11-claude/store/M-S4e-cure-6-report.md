*Saved verbatim by the orchestrating hand from worker 4862's final SubagentHandback message on cure 6 (a fuller second hand-back superseding the first; the harness refuses sub-agent report writes); extracted by scratchpad/handback.py at 07:30 IST, 2026-10-11. Disclosure: the text below is the maker's own; nothing added or removed.*

# Worker 4862, cure 6: both cures done, gate GREEN

Both cures are committed on `claude/store-gate-cures-4862-r2`, starting from `315a46e23`. The database gate is GREEN on the new tip `830c3c1575e0f8dc2ec3785a6294b0ab89aa74b9`, and all five modules you named pass. Nothing is pushed, the tree is clean (`git status` prints 0 lines), and my container `spine-intake-test-pg-4862` is removed (`docker ps -a` prints 0 lines). Times are IST, 07:20–07:27.

## Commits
| sha | subject | numstat | file sha256 |
|---|---|---|---|
| `3b0406a83` | STORE: the console belt probe grants its leak function to the reader, as 0129's contracted defaults require (cure 6, option 1) | 3/0 `packages/spine/tests/test_console.py` | `c7ff515a15c90d7c…` |
| `830c3c1575e0f8dc2ec3785a6294b0ab89aa74b9` | STORE: the tenant-coherence pins register 0129's nine foreign keys: governed 53 -> 61, internal RI 456 -> 492 (cure 6) | 24/4 `packages/spine/tests/test_tenant_coherence.py` | `df5c0913c44ebdf0…` |

## 1. The console belt probe
**The change.** Right after `CREATE FUNCTION pg_temp.leak`, the probe runs `GRANT EXECUTE ON FUNCTION pg_temp.leak(text) TO {READER_ROLE}`. One dated comment line names the reason: 0129's global revoke of PUBLIC EXECUTE, under the Q92 R2 defaults row.

**The assertion is byte-unchanged.** Its seven lines start `self.assertNotIn(f"LEAKED:{foreign_card}", notices, "a FOREIGN tenant's row reached a caller-supplied function below the tenant belt — …")`. They hash to sha256 `5dd895f58de473cf…` both before (lines 1797–1803) and after (lines 1800–1806).

**Red, at 315a46e23:**
```
ERROR: test_the_tenant_BELT_holds_even_when_RLS_DOES_NOT
psycopg.errors.InsufficientPrivilege: permission denied for function leak
Ran 54 tests in 16.481s
FAILED (errors=1)
```

**Green:** `Ran 54 tests in 16.196s` / `OK`.

## 2. The coherence pins
**What I measured.** I ran the file's own predicates on all 129 migrations (scratch `fk-probe.out`). 0129 has nine foreign keys whose referencing table is in the `activation` schema:

| foreign key | counts toward the governed pin? |
|---|---|
| `notice_bundles` → `notices` | yes |
| `notice_bundles` → `approvals` | yes |
| `notice_bundles` → `operators` | yes |
| `notice_bundles` → itself | yes |
| `notice_acts` → `notice_bundles` | yes |
| `notice_acts` → itself | yes |
| `notice_acts` → `operators` | yes |
| `campus_control` → `notice_acts` (last_act_id) | yes |
| `campus_control.tenant_id` → `tenants` | no: excluded as the registry's own edge |

- **Governed pin:** 53 + 8 = 61.
- **Internal RI pin:** all nine keys join tenant-scoped tables, and the catalog counts exactly 36 internal triggers on them, so 456 + 36 = 492. The test's ENABLE ALWAYS check (`soft == []`) still holds.
- **These match your 61 and 492**, so there was no reason to stop.

**The records.** Each pin carries a movement record in maker 4718's style. Each record also notes that FD1c's branch moves the same pins by +5 and +24 and will re-measure after STORE lands. I did not measure that branch.

**Red, at 3b0406a83:**
```
AssertionError: 492 != 456 : the internal RI trigger count moved to 492 …
AssertionError: 61 != 53 : the governed foreign-key count moved to 61 …
Ran 6 tests in 16.264s
FAILED (failures=2)
```

**Green:** `Ran 6 tests in 15.954s` / `OK`.

## Runs on the tip, 830c3c157
One module per shell call, `SPINE_TEST_WORKER=4862`:

| run | result |
|---|---|
| gate | exit 0, `db-apply: GREEN — migration zero applies and its laws hold on real PostgreSQL`; stdout 169 lines, sha256 `94616793a83e2410…` |
| `test_console` | `Ran 54 tests in 17.323s` / `OK` |
| `test_tenant_coherence` | `Ran 6 tests in 16.277s` / `OK` |
| `test_access_matrix` | `Ran 6 tests in 16.746s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 38.695s` / `OK` |
| `test_archmap` | `Ran 13 tests in 5.838s` / `OK` |

## Drafted CHECKER_CHANGES entry (ruling 64)
"2026-10-11 · packages/spine/tests/test_console.py · test_the_tenant_BELT_holds_even_when_RLS_DOES_NOT · commit 3b0406a83 (maker 4862). The probe now grants EXECUTE on its pg_temp.leak(text) to the console reader role immediately after creating it. Why: 0129:13 (the STORE, Q92 R2) revokes PUBLIC EXECUTE on functions the applier creates later, globally. The approved policy's defaults row (DEFINER-GATE-POLICY-PROPOSAL.r1.md:86) requires restrictive actor-global defaults, and a schema-scoped revoke cannot remove PUBLIC's global default (measured). Without the grant the attack could not reach its own condition (InsufficientPrivilege), so the probe errored instead of witnessing. Unchanged: the probe's assertion (byte-identical, sha256 5dd895f58de473cf… over its seven lines), the RLS-bypass setup, and the fresh-connection attacker. The probe still proves that a foreign tenant's row does not reach a caller-supplied function below the tenant belt when RLS does not bind. Red: permission denied for function leak, Ran 54 / FAILED (errors=1). Green: Ran 54 / OK. Checker that did not build it: pending."

The same form would cover the two coherence pins, if you want them recorded as checker changes too.

## Not done, as instructed
- the access-matrix `tearDownClass` hygiene;
- the 56-entry PRECONDITION;
- the stale authority pin;
- anything in `db/migrations`; 0129 is unchanged.

## Revert
This keeps history:
```
git -C "/Users/deepankerseth/Work/.libration-platform-worktrees/store-gate-cures-r2" revert --no-edit 315a46e23bdcd30830af7cfbf80b99ff277a9a35..830c3c1575e0f8dc2ec3785a6294b0ab89aa74b9
```

## Earlier rounds
The cure 3–5 report went to you by SendMessage. It covers the commits `43212b6b9`, `e5fa7d360`, `94174282e` and `315a46e23`, the 75-module sweep table, the measurements behind stopping cure 5, and their revert line.

## Files are in
`/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-phase-1-784211/aa26989d-8186-45a9-ad0a-25bf7602d819/scratchpad/4862/`
- c6-console-red.out
- c6-console-green.out
- c6-coh-red.out
- c6-coh-green.out
- fk-probe.out
- tip6/

