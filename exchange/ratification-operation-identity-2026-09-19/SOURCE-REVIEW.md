# Independent operation-identity source review

2026-09-19 · retention_schedule_review · T0/off-cliff review of prospective T2 source/test preparation. I authored neither candidate, fixture nor test. No target import, SQL, test, database, network, Docker or Git action occurred. Only this report was written.

**Bounded source APPROVE. No material defect found in the INSERT/return seam or its seven-method preparation. Ready for separately reviewed finite fictional execution, not a runtime pass, HTTP retry implementation or landing.** The exact-operation authority and reconciliation requirements in the existing `RETRY-CONTRACT.md` remain owed; this packet does not purport to implement them.

| Frozen artifact | SHA-256 |
| --- | --- |
| `candidate01/apply.py` | `35baca62ec9aea16dd3f99710791b906dcb6116929fde92b8615d2c1e1e330cd` |
| `candidate01/ratify.py` | `6ba766b24d1556ee50bc4b30827ffeab87bc10173139379ca900e3d4ade2682e` |
| `candidate01/SOURCE-BINDINGS.json` | `3b0bd66634aae0f57fa377ddf66e9f472e574c2caa0bb979e84a744be353e08f` |
| `candidate01/candidate.patch` | `6ce5d1846008d1bc74bf87e36149080072577c9c67c03e29dd35581f61bc6d17` |
| `tests/test_operation_identity.py` | `0de6acf53da7af2a64217c0b9507322160642ef84b9db5cd300af7d2bcba755a` |
| `tests/fixture.sql` | `e9454784b8b82c1654fa23c98166bd36a5b2f0eb47ba11df2c6a29900f7233a1` |
| `tests/PREPARATION.json` | `9961f431c67fe19ab1c4a39b51d57075a5d65de00816543d025febc13209fb57` |
| `README.md` | `450d74356e3c779ad4fe6956d9129b7aeeb1bea5602cd721879d7927c8a66506` |

## Source and transaction judgment

I read the README, complete patch, source bindings, retry contract, full tests/fixture, preparation, actual changed functions and their relevant predecessor/tenancy/fence/schema logic. The concatenated two-file diff reproduces the saved patch exactly. Only `commit_action` changes in the F-010 apply predecessor (`aac332f054e30661466530b535ea6c3c3f3dcbeb3b4aba254a8333fd0aa64ee4`), with its other eight top-level functions unchanged. Only `ratify` changes in the classified retention predecessor (`80d372bd03f02376a95f19d6b8b142bcf97ba9628fb0301464fd02df649ddf9b`), with its other four functions unchanged; its only new import is `UUID`.

Both supplied identities are type-checked before fence entry. No string conversion or UUID-version requirement is introduced. The generic engine additionally refuses an explicit identity for an INTERNAL action before entering its owner; an ordinary internal action still performs its existing CAS without staging and returns `None`. Existing positional arguments remain valid because the new generic parameter is keyword-only.

Omission still executes an INSERT without a `staging_id` column, preserving the database default. The explicit branch parameterizes the actual supplied UUID into the INSERT. Both return the value fetched from that INSERT's `RETURNING staging_id`; neither guesses the result, searches for a latest row, upserts, swallows a conflict nor mints a replacement. The ratifier returns that exact nested result.

The state update and staging insertion remain inside the same existing savepoint/transaction. The ratifier retains exclusive security admission before card and predecessor locks; the generic engine retains source-write admission before its CAS, preserving an already exclusive mode. The typed outer tenant owner remains active through deferred COMMIT checks. Python's return exits the nested contexts but cannot prove the outer owner committed: the documented pending-result limitation and test's explicit late-commit failure match the implementation. No externally visible response timing is implemented here.

Existing actor/reason bytes, claim fields, literal membership, current base eligibility, pending-human classification, sealed predecessor validation and `supersedes_seq` rules are unchanged. In particular, an erased/unclassifiable prior source still refuses a fresh act rather than inferring an actor, clearing the hold or treating a fresh UUID as recovery. The unchanged F-010 machine-basis code is retained; this narrow suite does not requalify its entire behavior.

## Schema and test judgment

The recipe materializes exactly 134 inputs: the pinned F-010 first 132, then unchanged retained-source schema `339a1c5985bf22a1f912cf3bec048a74da76945b82df6e9eff3709139983d8be`, then this fixture. The 132-prefix contains neither that retention candidate nor a previous test fixture. Ordered digest is `16cbaa0f8bfd2583a5ce39038dca647d51656072b71d68325b4f68dd2c40fb8a`. The 13 complete modules include five actual empty initializers; all 24 repository from-import symbols resolve to the selected map. Static inventory confirms seven exact methods and sixty assertion call sites. I rehashed 171 bound-reference occurrences / 161 distinct paths without discrepancy. Counts are preparation checks, not evidence of executed assertions.

The existing global raw staging primary key rejects an extant duplicate. The unchanged retained-source AFTER guard checks a committed captured identity after insertion/arbitration and refuses tenant-local reuse even under a different literal after raw erasure. It uses its existing READ COMMITTED requirement and immutable four-field witness; the selected exact-origin 0128 also retains completed associations. The packet accurately avoids claiming permanent global cross-tenant identity uniqueness or retained coverage of every generic non-claim operation. No new schema, retention duty, actor ledger or coverage-enable capability is introduced by the product delta.

The tests use actual ordinary app operations and a separately restricted eraser. Setup checks role flags/membership, FORCE RLS, lack of table ownership, app DELETE denial, and eraser absence of payload SELECT/INSERT. Privileged setup creates a fresh fictional tenant/fence with coverage true; it is not evidence that a production historical population is complete. The fixture grants no new DELETE to `spine_app` and no witness mutation or enable authority. It does not independently establish every foreign-tenant/RLS control.

The deferred `PX961` fault is a real constraint trigger. It requires the explicit fictional application name, ordinary role, synthetic fixture tenant, admission mode, moved card and actual captured witness. The method must obtain the returned UUID before COMMIT fails, observe the uncommitted row only on its own connection, confirm the separate reader sees the old state, then prove rollback and one successful same-ID retry. This is a meaningful outer-commit test, not an injected Python exception or an error accepted as success.

Other methods require exact generated/explicit row identities and full payload equality; invalid-type refusal before owner entry; actual raw-key conflicts and unchanged card/source state; retained reuse refusal after ordinary-role raw erasure, including another card/literal; preserved pending and published sequential supersession; and generic CAS/literal/internal-action behavior. Publication in the sequential fixture is actual source-bound event insertion with the selected outcome triggers and folded update in one owner. Its bytes are explicitly structural: no fold, chain-head advancement or cryptographic proof is claimed, and no subsequent real publisher is run against that fixture.

## Remaining qualification

A separately reviewed launcher must bind this exact map/recipe/runtime, discover all seven methods, retain every failure and cleanup observation, and restrict execution to its fresh owned fictional database (proposed loopback 9861). There are no test threads, mocks of SQL, product replacements, worker, provider or HTTP imports in this packet.

These sequential tests do not re-prove the retained schema's concurrent capture/erase/arbitration schedules, concurrent same-operation reconciliation, lost responses, authenticated review issuance, current operator/card/shield authority, token/payload matching, key rotation, publication races or API commit-uncertainty messaging. A supplied UUID is not permission or proof of the original reviewed act. Those are the existing retry/authority integration obligations, not new founder questions or policy changes created by this seam. No real-data activation, parked-package action, canonical enactment, platform completion or separate comprehensive adversarial-pass verdict follows.
