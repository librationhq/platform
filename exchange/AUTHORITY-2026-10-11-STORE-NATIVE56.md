# STORE native56 authority record (ruling 239)

The 56 native cases of the notification-activation store ran once, by hand, on the maker's machine, on the composed tree named below with migration 0129 present, under the founder's ruling 239 of 2026-10-11. Each case had its own owned container, created from the pinned local image and retired after the case; all 56 passed, and no container with the run's prefix remained. The runtime came from the Stage-A re-acquisition the same ruling authorized. This record binds that outcome to the exact bytes it ran: the gate's normal-path entry, `packages/spine/tests/test_notification_activation_store.py`, pins this file and refuses when it, or any input it pins, drifts.

What does not follow: the run used binding schema 1, the accepted run's mode, not the normal mode; it is evidence of these bytes on this machine, not of CI's Linux 3.12, which runs only the drift entry. The controller's 159 incumbent manifest rows (migrations 0001-0128 and the product modules the witnesses import) were checked by the controller at run time and are not re-checked by the gate. The fifteen contrasts were not run and keep their own record. The private result, receipt and intent stay in the maker's scratch; their identities are below.

## Bound identities

```json
{
  "basis_commit": "ad1460fbfbd2e1e2221b0ab0d1dcd1df628164eb",
  "basis_tree": "8676a2cc4daabfc0569f1f2500b10999867d1bcb",
  "case_seconds": {
    "max": 27.9,
    "median": 20.4,
    "min": 17.7,
    "sum": 1154.9
  },
  "clock": {
    "finish": "2026-10-11T15:33:33+0530",
    "source": "date, IST, one-second resolution; per-case seconds are the creation times of each case's intent and result files",
    "start": "2026-10-11T15:14:13+0530"
  },
  "containers": {
    "created_one_per_case_named": "act1-store-i56-4965-01..-56",
    "present_after": 0,
    "retired": 56
  },
  "dispatch": "ACT1-STORE-INSTALLED-56-R1",
  "duration_seconds": 1160,
  "egress": "PyPI's file host only, once, at Stage A (2026-10-11 15:08:33-15:08:38 IST): the seven pinned wheel URLs; the run fetched nothing (docker create --pull never; the case caller imports only the acquired site)",
  "local_vs_ci": "the 56 ran on local macOS CPython 3.14.3; CI runs Python 3.12 on Linux and runs only the drift entry, which reads this record",
  "machine": {
    "cpu": "Apple M1 Pro, 10 cores",
    "docker": "Docker Desktop 29.8.1 (client and server)",
    "image": "sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2 (local postgres:18-alpine)",
    "load": "four other workers' test containers were running when the run started; none was touched",
    "memory": "16 GiB",
    "os": "macOS 26.6.2 (25G83), Darwin 25.6.0 arm64",
    "psql": "psql (PostgreSQL) 18.6",
    "python": "CPython 3.14.3, Homebrew python@3.14 3.14.3_1 (52448 B cbf84109626aa101)",
    "server": [
      "PostgreSQL 18.6 on aarch64-unknown-linux-musl, compiled by gcc (Alpine 15.2.0) 15.2.0, 64-bit",
      "pgcrypto|1.4"
    ]
  },
  "mode": "binding schema 1, the accepted run's mode; the normal mode (schema 2) needs a deadline record no oracle writes",
  "overall": "all_56_pass",
  "pins": {
    "db/migrations/0129_notification_activation_store.sql": [
      56040,
      "93465f2498a932df8b4fecf40396e8bed6630348a52b647109b18c7950b09330"
    ],
    "exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/native/case_caller.py": [
      46925,
      "f4ee8dd6638e06af8e41cd45b0acd20dc923655e7017a46cfe673e76d51ee942"
    ],
    "exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/native/fixture.py": [
      18880,
      "a9bfa93371e8c051291ad0e5cfb4810e3e0801a51291e47e893941b2245058ce"
    ],
    "exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/native/operate.py": [
      61484,
      "276b288a2be764582a1123c5c022665e50c869ea5377921e75d6b8a2c413165e"
    ],
    "exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/test_notification_activation_store.py": [
      131778,
      "4a59a428fc0220a5fa1df3a16a2ef16756bbaaccd0d8b48ce46367ac28a68bba"
    ],
    "exchange/store-native56-2026-10-11/RUN-4965.json": [
      18181,
      "b768d6efd468ab98427919271154c1ff9eb09ffe9df59e60c625526f65672ad1"
    ],
    "exchange/store-native56-2026-10-11/STAGE-A-INTENT.json": [
      9760,
      "8b87396fa79517fbcacd15d0d1b00f16c2ea8eb5a39c6866dd9bde5e7dbd1e21"
    ],
    "packages/spine/activation/__init__.py": [
      81,
      "b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58"
    ],
    "packages/spine/activation/authority.py": [
      17671,
      "c2edd67dc8a5c97030a7c814629d3c89a72db343bab67baf8bbf62555335730e"
    ],
    "packages/spine/tests/notification_activation_store_data/cached-local-profile.json": [
      176054,
      "88759cb8d4e893c453820ca39f019e0b6274d983f016c586a1e4c6778ac9afc0"
    ],
    "packages/spine/tests/notification_activation_store_support.py": [
      42683,
      "c4d88fabc9ec115cb0a6346212ba28e8f352a979267f9d0c1dfe7c74e77138a7"
    ]
  },
  "result_private": [
    22646503,
    "b806848a0558c937d81037818136359f6b19c1cc9cff85252729feb548710aa1"
  ],
  "ruling": "the founder's ruling 239 of 2026-10-11 (exchange/RULINGS_2026-10-11.md): the evidence-run road",
  "stage_a": {
    "installed_file_count": 1153,
    "intent_record": "exchange/store-native56-2026-10-11/STAGE-A-INTENT.json",
    "private_intent": [
      286,
      "9e9fa9b9c2b3d79aa38e3c280baeffcb042a113c9097465ffabfb5152aa348bb"
    ],
    "producer": [
      48553,
      "a4abc7cf4f8c6318252474ea19275cf624d40841bd8d37b997f5b76b810e9ba9"
    ],
    "receipt": [
      174098,
      "ad71b7bfb46e1f62a36a1dece7d1b4e932e32da4254ba7d8aa022deb920064e7"
    ]
  },
  "verdicts": {
    "test_actual_app_and_registrar_cannot_set_role_invalidator": "pass",
    "test_actual_creator_future_sequence_defaults": "pass",
    "test_actual_mixed_write_40P01_victim": "pass",
    "test_application_dml_and_definer_call_denied": "pass",
    "test_apply_fixture_act_actual_mixed_cycle": "pass",
    "test_case_token_revocation_source_hook": "pass",
    "test_complete_admitted_source_hook_matrix": "pass",
    "test_constructor_and_trusted_context_errors": "pass",
    "test_cross_tenant_tables_and_function_refuse": "pass",
    "test_denied_signed_content_preserves_epoch_and_decision": "pass",
    "test_deterministic_reader_rollback_survivor": "pass",
    "test_deterministic_writer_rollback_survivor": "pass",
    "test_exact_replay_and_changed_request_bytes": "pass",
    "test_exact_sql_nested_numeric_text_vector": "pass",
    "test_expiry_change_stales_and_expired_revoke_commits": "pass",
    "test_fresh_ratify_authorize_after_elapsed_and_frozen_readiness": "pass",
    "test_global_cap_version_source_hook": "pass",
    "test_global_change_and_frozen_stop": "pass",
    "test_grant_chain_error_rolls_back_and_explicit_same_request_retry": "pass",
    "test_guard_update_zero_rows_and_self_assignment_refuse": "pass",
    "test_helper_acl_closure_and_actual_creator_future_objects": "pass",
    "test_immutable_history_and_registrar_source_ddl_denial": "pass",
    "test_independent_request_and_act_canonical_vectors": "pass",
    "test_independent_six_source_arrays": "pass",
    "test_installed_function_trigger_and_constraint_closure": "pass",
    "test_invalidator_has_no_authority_or_source_acl": "pass",
    "test_lock_success_is_separate_from_guard_writes": "pass",
    "test_missing_authorize_in_otherwise_eligible_fixture": "pass",
    "test_missing_owner_provisioned_control_refuses": "pass",
    "test_non_synthetic_gate_evidence_is_missing_binding": "pass",
    "test_notice_safety_source_hook": "pass",
    "test_notice_urgency_source_hook": "pass",
    "test_null_expiry_cannot_persist_positive": "pass",
    "test_operator_name_source_hook": "pass",
    "test_ordinary_bypass_and_hostile_search_path_controls": "pass",
    "test_per_call_time_advances_inside_one_transaction": "pass",
    "test_positive_chain_and_actual_reader_role": "pass",
    "test_production_reader_owns_global_tenant_control_order": "pass",
    "test_published_fixed_bundle_vector_and_null_predecessor": "pass",
    "test_record_fixture_bundle_actual_mixed_cycle": "pass",
    "test_registrar_authorize_without_ratify_and_pointer_bypass": "pass",
    "test_registrar_direct_chain_and_generated_input_acl": "pass",
    "test_registrar_grant_attempt_leaves_forbidden_effective_acl_unchanged": "pass",
    "test_revoke_after_ended_notice_and_source_restore": "pass",
    "test_revoke_after_synthetic_flip": "pass",
    "test_revoke_disabled_actor_and_nonrevival": "pass",
    "test_revoke_exact_target_and_no_second_revoke": "pass",
    "test_revoke_tenant_then_control_and_no_global_readiness_lock": "pass",
    "test_revoke_when_global_policy_is_missing": "pass",
    "test_role_membership_table_ownership_and_force_rls": "pass",
    "test_same_tenant_actor_prior_bundle_binding_negatives": "pass",
    "test_source_change_rollback_is_coherent": "pass",
    "test_source_helper_return_shape_and_application_encoder_denial": "pass",
    "test_stale_revision_and_competing_live_scope_refuse": "pass",
    "test_state_only_bookkeeping_preserves_bundle": "pass",
    "test_stored_foreign_and_self_bundle_predecessors_refuse": "pass"
  }
}
```
