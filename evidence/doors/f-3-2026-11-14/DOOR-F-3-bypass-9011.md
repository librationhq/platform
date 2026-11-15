*Saved verbatim from the report of door 9011 on F-3; nothing below this line is added or removed.*

# F-3 independent instrument-bypass reading — 9011

Reader: `/root/f1_bypass_checker`, independent of the F-3 maker and the earlier 9016 security / 9017 bypass readers. Scope: the fictional, no-consumer F-3 unit on clean `b9cb095b6c39b8f36ac82f1ee335e768b0535bca`, based on `ee6dc5920ca41ce9c4236c26bcf76e5783ea3b33`. This is a unit/source and evidence judgment, not an engine, package, CI, merge, or real-campus authorization judgment. I made no product or test edits and ran no tests.

## Byte and evidence binding

- The current 14-path manifest `units/9002/integration-main-ee6dc59/source-with-current-readers-sha256.json` is SHA-256 `09058f97764b240bd2e107e7de51c6aec7038ead2527dd3cc3925382a81404cf`; all 14 recorded hashes match the current worktree. The eight behavioral/fixture/test paths outside the map and register match the earlier ten-path v3 candidate exactly. The map and register were updated for the integrated main base and actual reader names. The four inherited main source paths are present in the 14-path pin.
- Maker report `units/9002/integration-main-ee6dc59/MAKER-FINAL-b9cb095.md` hashes to `9a3a9811497657ce724d0bca7e9bcd700e8a762777920513905e394b4466c36e`. I read the full current diff and the terminal result files, not only the maker conclusion. Current fresh logs show 53 static tests, 77 database tests and one full-corpus equivalence test on each of Python 3.12 and 3.14; every terminal says `OK`, with zero errors, failures or skips. Result rows exit 0. This is 131 fresh tests per interpreter.
- The original ten `test_migrations` tests passed on both interpreters. The isolated all-135 migration apply ended `db-apply: GREEN` under the reviewed isolated wrapper SHA-256 `40005cb0a12fbc342acb538a21cd1f52f2eba1f8235aa4bd7af81956d4522bb7`; its result records exit 0. These are carried observations, not fresh integrated runs. I independently matched all 138 paths and SHA-256 values in `apply-carry-inputs.json` to the current worktree (138/138), including the apply harness and migration tests. The historical two pre-test Docker permission failures remain historical failures, not test passes.

## Before/after check inventory

The integrated diff introduces one new table and one new helper module. It does not remove an existing guard. Before F-3 there was no `operator_roles` seat table, `holds`/`holders` query, or seeded registry-to-seat assertion. After F-3:

- `0135` requires an operator in the same tenant by composite FK; limits roles to the four named values; constrains campus-wide shield seats and zone/grantor shapes; prevents duplicate tenant/handle/role/zone grants, including NULL zones; and limits each shield role to one tenant seat. It enables and forces tenant row security. Its trigger refuses insertion or update of a shield seat when the tenant is not marked synthetic. The migration grants no new role privilege.
- `holds`/`holders` reject an unknown role and assert the session tenant, then query active seats with both the seat and operator bound to the requested tenant. A NULL campus-wide zone or literal equal zone is required for a hold. SQL parameters carry the tenant, role and zone. No downstream consumer calls these helpers in this unit.
- The apply harness adds a 0135 probe before its `GREEN`: seed visibility for the own campus as `spine_app`, no rows for another campus or empty context, cross-campus write rejection, fifth-role rejection, and shield refusal on a non-fictional campus while an approver grant remains admissible. Existing probes remain. The new role test module verifies the eight seeded rows against four source-registry fields, active/zone behavior, holders, named uniqueness and shape constraints, tenant/session row security, shield INSERT and UPDATE refusal, and unknown-role rejection. The registry's narrative `relied on by` field is not asserted; the report does not claim that it is.
- Existing static inventories were raised by the exact added surface: access relations 87 to 88; migration count 113 to 114; RLS enabled 66 to 67; governed FK edges 55 to 56; RI triggers 472 to 476. Their original checks and fixtures remain. The architecture map records one added module, two public functions, one test module, migration 0135 and its catalog deltas. The provisional register appendix gives the true fictional/no-consumer scope, preserves 9016/9017 authorship, and names the current independent 9018 security and 9011 bypass readings without presenting them as a completed package gate.

## Bypass judgment and boundary

No changed fixture hides a failed real-campus or consumer assertion: the only seeded shield seats are fictional, and the new test explicitly disclaims consumer authorization. The same-tenant FK, forced row security, synthetic shield-write trigger and helper predicates close the instrument bypasses they actually claim. I found no removed or weakened pre-existing check in the integration diff, nor a new path lacking a truthful map/register account.

FOLD-ROLE-1 remains a known bypass outside this unit's acceptance scope: `spine_app` can change a tenant's `synthetic` flag, seat a shield role, and change it back. The trigger checks the flag at seat-write time and does not make that flag immutable. No real-campus shield or AC-16 consumer use is justified until that dependency is closed and independently verified. The 0135 migration remains provisional and its live reverse/forward treatment is a later gate. The old full apply used its declared superuser posture and does not prove consumer privilege. Fresh all-head CI, engine and merge gates remain separate.

For the pinned fictional, no-consumer F-3 unit, with the stated carried-evidence limit, I find no instrument bypass or evidence misstatement requiring refusal.

SAFE
