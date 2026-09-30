# Minimal 0127 alias repair — source-only maker handback

T2 fictional proof-adjacent repair proposal. No new runtime, project imports, resource action, checkout/ref/index, test/assertion, grant, guard-policy or external change. Source basis is immutable `ccd25e88178378d6798e1eaaeea8b18924870f19` (parent-declared tree `5bc7c67416e13ab314234a50f3739c67f3779cca`). Root owns all source integration and runtime.

## Measured regression, attributed to root

Read whole `scratchpad/cut-b-record-runtime-20260929/{stderr.txt,stdout.txt,result.json}`. Root's exact three-selector run reports 3 tests/16.530s: quarantine and disabled-ratifier PASS; claimed-task-owner/history ERROR at test line2877, UPDATE recovery_pending=false. PostgreSQL reports AmbiguousColumn for a.tenant_id in eh_episode_guard line109. That function declares `a spine.emergency_handoff_artifacts`, while the recovery-completion EXISTS query also names emergency_handoff_attempts `a`. The engine cannot resolve its two a-qualified fields. This is an execution error, not the expected named refusal.

The root result records returncode1, no timeout, source unchanged, worker85 container and its volume positively absent, and port free afterward. I did not rerun/probe those resources. Root stdout records PostgreSQL18.6, noninternal spine ALWAYS98, ordinary tables74/ENABLE59/FORCE59; those are this existing root run's observations, not a new maker measurement or authorization to edit any census anchor.

## Exact repair and conservation

One function, one query alias, two lines: in eh_episode_guard, source lines867–868, rename SQL alias `a` to `recovery_attempt` for `spine.emergency_handoff_attempts`, and change only its `.tenant_id` and `.episode_id` qualifiers. Keep declared artifact variable `a`, every assignment/use of it, outbox alias `o`, USING columns, equality operands, state set, refusal name, operation/proof selection, update expression, ordering and transaction behavior unchanged.

`0127_governed_emergency_handoff.sql` is the complete candidate; `alias-fix.patch` is the exact one-hunk +2/-2 patch. Baseline143727 bytes/SHA256 `1ab0849154e7fac243c9e65d610fa10ec0cddb9ed234e302e3b7866fa3e9fb74`; candidate143772 bytes/SHA256 `df1eb67edb4c1e2c006ff549e56c34186080fce4fe7e6b4fb0a45fe0d0d779b0`.

The exact reverse substitution restores every baseline byte. Thus PR103 grouping and PR104 rowbranch corrections remain exact, as do all other statements and all other migration functions. No test modification or new assertion is proposed: the existing actually failing claimed-owner/history method is the regression selector.

## Complete bounded source census

Inventoried all41 PL/pgSQL functions among50 total functions in0127: parameters, declared locals, range aliases and query-clause locations are retained in ALIAS-CENSUS.json. Manually inspected declaration/alias inventory, full changed function and derived-table query scope. Only the above `a` collision was found. The proposed `recovery_attempt` name is absent elsewhere in the baseline. Other aliases `a` (for example eh_existing_fact_mirror) do not collide with a declared/parameter `a` in that function; retained unchanged.

Own stdlib audit_source.py ran source-only and produced STATIC-CHECKS.json: exactly eh_episode_guard changed; exact full-file reverse restoration; every other function byte-identical; all SQL string literals identical; one baseline lexical name collision and none in candidate. This lexical census plus source inspection is not a PostgreSQL parser or proof against every kind of unqualified-column ambiguity. No speculative rewrite is included, and no SQL syntax/execution/behavioral GREEN is claimed.

Future root-owned regression: `packages.spine.tests.test_governed_handoff.GovernedHandoffCutBFinalCases.test_claimed_task_owner_does_not_restore_artifact_authority_or_erase_known_history`. Actual fresh runtime and any further findings remain owed. Frozen prior proposals, old tests and all specific held lanes remain untouched. Maker stops after this package; no SAFE/admission assertion.
