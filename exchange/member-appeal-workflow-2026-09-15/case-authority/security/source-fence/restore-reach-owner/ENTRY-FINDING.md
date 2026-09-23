# Restore-reach worker entry: bounded findings

T0/off-cliff, independent source-only investigation. No implementation, target imports, SQL, services or tests ran.

**Ownership conclusion: no adapter change is warranted by this selected source-fence composition.** Worker `_sweep` (1281–1301) passes its legacy connection to the actual opener and returns counts. `_connect` (317–343) explicitly supplies autocommit plus tenant context; `run_forever` (1628–1671) calls the beat without an enclosing transaction. The selected `assert_session_tenant` (82–127) deliberately still accepts that shape; actual owner validation is a separate contract.

`restore_reach.py` derives through tenant-checked reads (394–663), reads notice/card associations, and inserts only `restore_reach_tasks` and `event_staging` (665–759). Each non-refused person's row and opening event share one `conn.transaction()`; append/return occurs after that transaction exits. The partial unique index from 0091 makes already-standing obligations insert nothing and stage nothing. A later failure can leave earlier task transactions committed; the sweep is intentionally not all-or-nothing.

Neither write relation is in `source_fence.prospective.sql`'s eight guarded tables or `case_access.prospective.sql`'s added AI/notice mutation guards (249–277). Notice FK checking is not a notice update and invokes no notice mutation trigger. The selected receipt event guard (532–567) returns unchanged for `restore_reach.opened`. No provider call occurs in this module. Wrapping the entire sweep would collapse its per-task commits into savepoints and change the timestamp boundary it explicitly preserves. No such remedy is recommended.

**Separate supported privacy defect: refusal text can log a member reference.** The timeout map names only SMS/email. The unknown-channel branch (468–476) raises `ValueError` containing `member_ref`. Worker `organ` (1204–1207) copies `str(exc)` into `errors.last_inch`; `_log_beat` (1614–1625) serializes that dictionary, called by `run_forever` (1647–1648). The count-only successful `_sweep` return and the separate `UnclassifiablePerson` logger do not intercept this exception.

This path is not excluded by the inspected channel/state constraints: 0006:107–126 admits `in_app`, `push`, and `voice`; 0070:35–52 admits `failed`, with direct INSERT creation freedom. 0089's identity guard applies to UPDATE. A sole schema-admissible fictional `push`/`failed` projection, with no reached sibling, reaches this refusal before snapshot/high-need classification. This is source support, not a demonstrated current producer or real-data incident. The nearby unknown-suppression refusal (355–391) also includes the reference and detail; it must not be mistaken for the already sanitized classification logger.

Minimal privacy remedy to prepare separately: preserve loud refusal and existing channel policy, but give sweep failures a structured safe diagnostic (kind and appropriate notice/count identifiers) instead of logging private exception text. Retain sensitive diagnostic details only on an authorized path. Do not turn the failure into a successful zero count.

Owed proof: actual ordinary-role PostgreSQL sweep showing row/event atomicity, idempotent re-sweep, per-task commit behavior and unchanged legacy context under selected guards; then a fictional unknown-channel failure through the actual beat/log boundary proving no member reference or raw detail escapes while the failure remains visible. Direct callers can supply an ambient transaction because the opener itself does not enforce idle/autocommit; the no-change finding is scoped to the selected worker contract, not arbitrary callers. No full restore-reach, paging, privacy, proof/fold or platform acceptance follows.

## Finite source bindings

Paths are relative to the repository root; hashes are SHA256. Reads were limited to the named relevant functions/schema spans, not a whole-worker audit.

| Source | SHA256 |
| --- | --- |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/machine-owner/tail-candidate01/worker.py` | `cde65026aaea60e5e9f3b02dadfdc49900a503f2d7b5200ab202f4c7c9594dd3` |
| `packages/spine/notify/restore_reach.py` | `4ef90e03b084ae824f89138e302366d644d5f5f873a93d69498c42f181a50c9a` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/tenant-context-errors/candidate01/tenancy.py` | `bbd3d8f5368626b7d20ee5de02abc9ff69fb04a671029183a6fe6183e251a6cc` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/source-fence/schema/source_fence.prospective.sql` | `8b565bed2207f95f6d17b6e2c9e2e141a367eccbbf6d40a30d623dfe323835e5` |
| `exchange/member-appeal-workflow-2026-09-15/case-authority/security/case-access/schema/case_access.prospective.sql` | `743cf5acadb72ec47eb96933bd4ac4c267adf5b8d757bfc247bdeccb72ecd3de` |
| `db/migrations/0002_sealed_store.sql` | `784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476` |
| `db/migrations/0006_approvals_and_projections.sql` | `cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd` |
| `db/migrations/0007_retention_and_residue.sql` | `3cf852bc440ea536972ea7842d81624c50473fa2755d742f747d579b10bfbf92` |
| `db/migrations/0070_one_delivery_truth_with_its_guards.sql` | `7565760c2f81cb15f76c4edaa58623531ccaaa80c4e06ceece51b67138029ace` |
| `db/migrations/0089_the_accept_moment_stops_moving.sql` | `99d9be2b82c9b836d7d1bb6e4534b34c1125a4129050d567b334a66ef5d8fc1e` |
| `db/migrations/0091_the_restore_reach_slate_becomes_rows.sql` | `92b2946e3e52210e7e415aaab49a8d299b5b80962be50f787b69483678937299` |
| `db/migrations/0094_the_last_inch_gets_its_word_and_its_seal.sql` | `43d9b5879427f74665ef73973a86d05b0d8eda0e73e7f293c525a2ad561c0f36` |
| `db/migrations/0095_the_last_inch_gets_closed_by_a_name.sql` | `7921471171f1947b82ff8c86ae9875e4c316484ecdf1e23a424aa2a99f7a3527` |
| `exchange/r3-intake-engagement-2026-09-15/iterations/iteration-06/prospective/receipt_engagement.sql` | `c2b8132682295ac51b8d355ca000c52ac55035b4f2795da2d77944bb7508c7d5` |

## Logging-boundary refinement after parent challenge

The first recommendation above is too narrow if implemented only at the sweep's exception sites. `_log_beat` copies every nonempty/non-unconfigured organ value into `interesting`, retains nested content, and uses `json.dumps(..., default=str)`. Therefore neither this ownership conclusion nor last-inch exception sanitization would establish its stated “never a person” rule across a beat.

Prefer a finite safe projection at `_log_beat` itself: explicitly approved per-organ counter/status fields, strict value types and fixed failure markers; omit unknown fields, exception prose, arbitrary detail and unvalidated strings. Any permitted record identifier needs an explicitly safe representation. Retain failure visibility rather than converting refusal to success or a zero count. This provides one enforceable output boundary instead of requiring every future producer to sanitize every error correctly. Raw detailed return values still require separate authorized-consumer analysis; this report does not qualify them.

The suppression branch is independently concrete: `_obligation_survives` includes both `member_ref` and `detail!r` in its ValueError. The inspected 0070 declaration adds `detail text` without a value check; 0089 permits detail mutation. Given a legitimately classified candidate with an unrecognized suppression detail and no reached sibling, that private content follows the same beat-error logging path. This needs its own fictional regression alongside the unknown-channel case. No current producer prevalence is asserted.

All-organ/nested logging closure remains unestablished. No additional dispatch/provider producer reads or implementation were performed for this refinement.
