Saved by accountable Codex hand at 2026-10-23T21:57:22.043145+00:00. Private independent source review6127; original body follows verbatim. Original SHA256 073bed1f8df1575aa660fa9571a27d97734f1ead657950505d7cf20e8bc5bb4f. No runtime/integration acceptance follows.

---

# 6127 — Independent bypass review of neutral current fixture source

T2 OFF-CLIFF. Delegated independent checker; root made the candidate and this reviewer made none of it. Private static review only. **Judgment: APPROVE the narrow two-leaf source proposal against the admitted contracts. No supported blocking defect was found.** This judgment does not approve an installed composition, wrapper integration, execution, adoption, landing, or runtime acceptance. All 22 new definitions and all 34 original Atomic definitions remain UNRUN.

## Subject and exact basis

The reviewed subject is the unchanged 6121 pair:

- `candidate/packages/spine/tests/paging_preparation_fixture_support.py`: 9,865 bytes, SHA256 `c1348799d0e336efe8a4c716819caf4547f3e8e611775540d0567299f5309f0b`.
- `candidate/packages/spine/tests/test_current_preparation_support.py`: 14,768 bytes, SHA256 `d31e83737ee5b4f4a2547128a6548614038ba2305beb674ebccf7efc0c9e06cb`.

Both paths are relative to `/Users/deepankerseth/Work/libration-campaign/codex-reviews-2026-10-16/6121/`. Source references below use `support`, `controls`, `delivery`, `configured SQL`, `ACK SQL`, `Atomic`, and `configured fixture` for their exact objects in INPUTS.json. No path in a report or import expanded admission. The accepted 6113 investigation was used as the interface requirement, and 6116 only as planning metadata, never as proof that its referenced bodies were installed or accepted together. No 6125 or other concurrent review judgment, stopped 6115/6117/6118 body, or unadmitted transitive body was read.

## Bypass findings and checked boundaries

**No correction is required to these two leaves on the source evidence reviewed.** The following are the substantive challenges and their resolutions, rather than assumed guarantees.

1. **Settings ownership and revision bypass.** `support:86-106` refuses a missing/same-object initial installer before reading, refuses a changed tenant/backup marker, reads every settings revision and the page count in one statement, refuses first ownership when either settings or any page already exists, performs one explicit INSERT, rereads, and assigns its marker only after an exact revision-1 comparison. There is no ON CONFLICT, revision minting, swallowed failure, adoption of unowned state, or retry. On reuse it freshly checks the entire expected settings array. `support:62-71` uses the same policy/registration values as the configured fixture and configured SQL. The SQL settings guard at `configured SQL:37-49` requires the actual owner and rejects a duplicate/nonincreasing revision with `23514/paging_prepare_binding` before the primary-key conflict. The configured missing, disabled, duplicate and later-revision cases remain explicit because this unit does not adapt either original fixture or move installation into common setup.

2. **A forged marker or wrong installer is not authenticated by the helper.** The same-object check is a Python object-identity guard; it does not establish distinct backend identity, database identity, role, writer exclusion, or authorized custody. A caller that forges local fixture attributes can also forge the marker. Those facts do not turn the marker into security authority: the helper docstring and integration interface explicitly require qualified connections and external ownership. The SQL owner check and tenant guard are actual dependencies, but their installed presence is unproved. Do not report the runtime-connection control as proving backend/role separation or treat this static approval as that proof.

3. **Actual current production and stage.** `support:125-147` retains the four original callback paths and governed sweeps; it neither inserts a convenient replacement page nor fabricates a retention clock. The selected journey spans `202-260,272-301` show real ordinary/fold/reach/handoff producer calls, and `Atomic:64-71,82-101` supplies the same delegation. `support:109-122` requires one positively observed joined-v1, nonhistorical birth with a birth marker and aware original timestamps. Missing/disabled birth policy is intentionally not rejected here, so the genuine preparation refusals remain reachable. `configured SQL:186-229,321-347` records current birth origin/settings at successful creation; installing settings afterward does not repair that birth. Transitive provider implementation and installation beyond the admitted spans remain unreviewed.

4. **Issued pair and stale/inconsistent observation.** First preparation calls the real configured API without injected time (`support:183-193`; `delivery:373-504`). The following one-statement join binds tenant/page, companion/flow backup and clock, matching issued transaction markers, issued page, policy, subject, delivery class, original deadline and primary responsibility. It requires current birth policy/registration and nonnull birth/backup revision facts. Effective expiry is the minimum of the two finite retention timestamps; `support:172-179` refuses false/null bindings, invalid or naive timestamp values, changed original sent/deadline, non-integer or nonpositive frozen duration, observation before preparation, and already elapsed observed expiry. This is corroboration of actual query results under qualified source, schema and exclusive ownership, not authentication of supplied Python objects or a substitute for the product's complete coherence checks. The current SQL issuance/pair/first-flow/deferred guards at `129-184,253-319` remain unchanged and relevant.

5. **Uncertainty and prior-page reuse.** `support:130-147` clears page and preparation fields before a new actual producer begins and publishes the new page only after readback validates it. `support:188-193` clears all six prepared fields before configured preparation and publishes none if the API or observation raises. Installer and observation uncertainty do not create a success marker. No exception is translated into synthetic successful state and no hidden retry is present. A refusal before any operation begins, such as the idle-connection check, is not a claim that an operation was attempted. Explicit replay preserves a previously observed pair and baseline; it does not invent a recovered outcome after uncertainty.

6. **Replay and time extension.** `support:196-203` refuses absent observations, freezes the observed backup rather than mutable fixture backup, and passes the recorded clock and explicit observation time unless the test deliberately overrides arguments. It does not invoke a new configured wall-time replay. Actual delivery loading enforces high-water/coherence and the current-birth wall-expiry veto (`delivery:277-320,507-512`); explicit fictional time is available only for a synthetic tenant (`:93-103`). Current SQL operational and ACK vetoes remain at `configured SQL:357-412` and `ACK SQL:157-198`. The helper does not renew clocks or override those vetoes. Atomic wrappers must deliberately select replay; calling the configured preparation function again would still have its documented wall-time behavior.

7. **Frozen backup interval.** The new boundary control at `controls:130-144` compares actual stored backup `next_due_at` with transfer plus observed frozen `ack_seconds`, then requires manual_required just after that actual due time. `delivery:523-547,625-669` and `ACK SQL:488-503` support that relationship. It avoids the original Atomic line-380 calculation `deadline - self.at`, which becomes a shorter interval once `at` is a later preparation observation. This control has not actually run, and does not itself adapt the original Atomic test.

8. **Read ownership and durability ceiling.** `_query` (`support:43-52`) requires idle autocommit, creates its own read-only transaction, uses transaction-local UTC, checks the session tenant and commits only its own read scope. `_idle` precedes page/preparation work; it does not roll back an enclosing caller transaction. Product preparation owns its own transaction. The same caller connection performs the subsequent readback, so it is not a fresh-backend, crash, storage-durability, or source/process-identity witness. `tenancy.assert_session_tenant` is only a tenant-context check. The proposed tests retain the inherited explicit qualification selectors and custody; merely importing their fixture would load a larger unqualified graph. No target import occurred.

## All 22 controls: static causal census

These are direct authored definitions, not discovery results, executed cases, successful cases, or a sum with the original suite. The PostgreSQL class has 10 definitions; the model class has 12. Each body was read. Subtests do not add definitions.

| Class / lines | Definition | Causal scope and limit |
|---|---|---|
| PostgreSQL 32-50 | test_four_actual_producers_keep_original_dates_and_observe_issued_pairs | Four actual callback paths, original dates, observed stored pair/duration, primary phase and live expiry; source only. |
| PostgreSQL 52-61 | test_repeated_tenant_setup_does_not_insert_another_revision | Two produced pages, one exact revision row; no implicit installation on reuse. |
| PostgreSQL 63-74 | test_missing_settings_remain_missing_and_late_install_does_not_repair_birth | Missing birth then later settings still raises actual Unconfigured and creates no flow. Source guard order supports the intended refusal. |
| PostgreSQL 76-85 | test_explicit_disabled_settings_are_not_enabled_by_the_helper | Explicit disabled revision remains false and configured preparation refuses. |
| PostgreSQL 87-99 | test_explicit_duplicate_revision_is_refused_and_new_revision_stays_explicit | Exact CheckViolation/constraint, then explicit revision 2 observed at birth and backup; no generic database-error substitution. |
| PostgreSQL 101-110 | test_database_revision_drift_is_not_hidden_by_the_local_marker | Additional stored revision causes local reuse refusal and remains present. |
| PostgreSQL 112-123 | test_explicit_replay_preserves_frozen_pair_and_observation_time | Explicit pair/time replay and unchanged older read, then exact Expired at retained expiry; real wall veto still applies. |
| PostgreSQL 125-128 | test_runtime_connection_cannot_be_used_as_installer | Same Python connection object refused before ownership; does not establish backend/role identity. |
| PostgreSQL 130-144 | test_backup_interval_uses_frozen_duration_after_preparation_observation | Actual backup due tuple and subsequent manual boundary; native FictionalPort construction remains unqualified. |
| PostgreSQL 146-151 | test_outer_transaction_is_refused_without_rolling_it_back | Guard refusal leaves an explicit enclosing transaction usable. |
| Model 159-164 | test_first_settings_require_explicit_installer_before_any_read | Exact missing-installer branch; state read not reached. |
| Model 166-173 | test_lost_install_reply_never_creates_a_success_marker_or_retries | One mocked install failure, absent marker; no actual commit-loss claim. |
| Model 175-181 | test_existing_unowned_settings_are_not_adopted_or_overwritten | Nonempty unowned state refuses before installer call. |
| Model 183-189 | test_settings_after_page_birth_are_refused_before_install | Existing page refuses before installation. |
| Model 191-197 | test_wrong_tenant_marker_cannot_be_reused | Mismatched marker refuses before read; no security authentication claim. |
| Model 199-211 | test_lost_preparation_reply_returns_no_frozen_pair_and_never_reads | One preparation failure, no following observation, stale exposed fields removed. |
| Model 213-221 | test_uncertain_observation_after_commit_does_not_fabricate_pair | API-return/read-failure orchestration only; mocked return does not demonstrate a database commit. |
| Model 223-231 | test_replay_uses_observed_pair_not_mutable_fixture_backup | Exact call binds recorded clock/backup/time. |
| Model 233-238 | test_missing_pair_cannot_invoke_replay | Missing observation refuses before API call. |
| Model 240-247 | test_uncertain_settings_confirmation_never_marks_success | One install then failed confirmation, absent marker. |
| Model 249-258 | test_new_producer_failure_cannot_leave_the_previous_page_or_clock_in_context | Real helper clears prior page/clock/time before callback failure; sweep not called. |
| Model 260-276 | test_incoherent_or_nonfinite_observation_cannot_become_fixture_authority | Independent false birth, null binding/expiry, changed deadline and boolean-duration mutants reach the intended assertions. This is defensive supplied-row testing, not SQL bypass evidence. |

The model controls are correctly labeled models. They patch narrow observation/call boundaries and do not replace the PostgreSQL witnesses. The exact duplicate constraint control is supported by the actual SQL. I found no assertion weakened to accept an earlier unrelated failure, no inherited duplicate Atomic test execution through the new class, and no deleted original causal obligation. Runtime guard order and success still require execution evidence.

## Independent static verification and coverage

A standard-library file/JSON/SHA256 check freshly matched all 28 admitted objects, including both complete candidate leaves. All five admitted supplemental semantic spans matched their stated byte counts and digests: journey lines 1-310, and runtime lines 1-95, 390-394, 404-432 and 434-439. Only those spans were semantically read in the two bounded objects; complete bytes were read for identity. All other admitted bodies were read whole. INPUTS.json records each actual identity and coverage. The brief and admission digests match registration.

Nonexecuting `ast.parse` of the two candidates confirmed syntax structure, direct method definitions and helper imports. It counted 22 = 10 + 12. A separate AST inventory counted 34 original Atomic methods; the original Atomic/configured whole-file hashes match admission. The helper imports datetime and actual paging/delivery/tenancy only: no fixture/TestCase import, connection creator, environment selector, or current/historical helper cross-import. STATIC-CHECKS.json preserves the exact test names and ranges. These checks establish source identity and structure only; they did not execute target bodies.

## Preserved integration and qualification obligations

The original Atomic and configured fixture are unchanged. Their public wrappers, all 34 original causal obligations, historical prepared seeds, legacy historical/current split, current issuance-refusal controls, seven-table snapshot interface, all lock/fault boundaries, raw-thread custody and 18 capture-only journeys remain owed. A separate integration must preserve those obligations; these 22 controls do not replace them.

Before any runtime work, the exact complete source/import/initializer graph and reconciled symbolic SQL composition must be independently selected and reviewed, actual schema/roles/default privileges and separate installer authority must be proven, tenant and database identities/deadlines must be qualified, and competing writers must be excluded across installation/birth/preparation transactions. The supplemental runtime tenant-context correction and custody spans are intended dependencies, not installed source. Unadmitted shutdown/HTTP/holds/reach/triage/runtime dependencies were not followed. FictionalPort creates locks/events; its presence and native use are not qualified by its pinned text. Fresh ordinary backend observation, original time windows, phase construction/order, process and native-worker custody and a separately authorized execution route remain required. These are explicit installation/runtime prerequisites, not newly discovered defects in the narrow helper.

No target import, eval, compile, discovery, test, SQL parsing/execution, database/native/process/provider/network work, source edit/adoption, Git mutation, public action, spending, account/host change, protected read, vault write, or child dispatch occurred. Review writes are confined to 6127.

## Completion and explicit stop

Bounded independent source review is complete. No supported source correction is being omitted or silently downgraded. No runtime success, whole-platform completion or permission is inferred. Original registration is 2026-10-23T21:51:10.236757+00:00; mandatory stop is 22:16:10.236757 UTC and hard stop is 22:21:10.236757 UTC, unchanged. Completion and seal times are recorded in COMPLETION.json. REPORT.md and FINAL.md are byte-identical. OUTPUT-INDEX.json gives the recursive census and explicitly leaves its own digest unhashed to avoid self-reference.

**STOP: unit 6127 ends after sealing this handback. No next firing, retry, correction implementation, execution or public action is armed by this review. Source judgment is never runtime acceptance.**
