# ACT1 incumbent witness — finite source closure

2026-10-04. Maker F2, GPT-6.1 Sol High. T2 source investigation; no runtime, database or activation cliff crossed. Root and a different checker retain acceptance.

## Scope and status

Authority: `briefs/CODEX-ACT1-INCUMBENT-SOURCE-CLOSURE-2026-10-04.md`, 4123 bytes / SHA256 `55f417bb2ecb6a02aa4c8b2aceebbce87ca9ca458d2ef6c14bf72474761d1bf2`. Product basis: `origin/main=f05c1bc6be77437b03643cf3e9b7aac83a8eb36b`. Every product read used its committed Git blob. This report closes the finite admitted product source graph for the two frozen incumbent cases. Native dependency source/identity and owned fixture qualification remain open. All behavioral results are **UNRUN**.

The earlier HANDOFF's partial source limits remain historical facts. This new report fills those limits; it does not rewrite the handback. Preserved read-back identities:

- `test_activation_incumbent.py`: 18307 / `f2e4c2582e6dc35848ce184d009ae7e6b93f113c0ffff48d1633d790c9e1b1b7`.
- `HANDOFF.md`: 19067 / `3c44a458ca2d74553d6039778735372965b7d44b3f24d83170749bbe2458b208`.

Sole new artifact: this report. No witness, handback, product, test, canon or ACT0/Q45 destination was edited. No product module was imported or executed. No tests, native apparatus, SQL, connections, database/container discovery, socket/provider actions or Git mutations ran. The annex was read only to locate exclusions. No held path was read or hashed.

## Closed product import graph

The frozen witness imports `psycopg` and `psycopg.pq.TransactionStatus` only after explicit target/connection binding checks. It then imports `criteria.people`, `notify.compose`, `notify.dispatch`, `notify.send` and `notify.token` in setUp.

Actual reachable edges, including static imports inside function bodies:

- people → reasons, criteria.expand, workorder.contract, tenancy; its active-card guard → statespec.model.
- compose → notify.freeze, locking, templates, token, reasons, statespec.model, tenancy.
- templates → pii, tenancy, understand.prompts.
- prompts → tenancy, understand.runs, understand.taxonomy.
- runs → pydantic.ValidationError, store.envelope, tenancy, understand.contracts.
- contracts → pydantic.BaseModel/ConfigDict/Field/field_validator and typing.Literal.
- envelope → tenancy plus standard-library hashlib/secrets.
- dispatch → psycopg.Connection, tenancy, standard-library json/uuid.
- send → cascade, compose, dispatch, sms, reasons, tenancy; its local dispatch imports stay within this graph.
- sms → notify.provider; provider defines the declared wire gate, with no vendor construction.
- expand/locking/token → tenancy; freeze → reasons. Other leaves use standard-library definitions.

No reached import edge goes to a held path. Comment/docstring references to api routes, worker, proof/export, vault or historical evidence are not imports and were not followed. Full-source and AST inspection found no `__import__`, `exec`, `eval`, importlib loader or other computed import route in these product modules. This is limited to this finite product graph; unknown native third-party loader behavior remains an open edge.

Full read spans below include earlier completed functions plus newly read contiguous complements, with output truncation recovered before claiming closure. Prompts 1–380 + 381–760; runs 1–330 + 331–714; model 1–440 + 441–869. Send's earlier 123–762 and 778–1067 readings were completed by 1–122, 763–777 and 1068–1775; the truncated 1234–1321 portion was explicitly recovered. People's earlier class/sealing readings were completed by 1–49, 266–623 and 751–758. Compose, dispatch, token and templates received every missing header/function complement and intervening blank/decorator span. The other modules were fully read; earlier completed locking's 1–43 reading was reused. AST parsing inspected source text only.

Paths in this table are relative to `packages/spine/`; Git blob IDs and SHA256 identify exactly the read bytes.

| Module | Full read span | Bytes | Git blob | SHA256 |
|---|---:|---:|---|---|
| notify/send.py | 1–1775 | 100466 | 1b8860d44421945c5b21c270ebb4fed91cc6cf99 | 02b3b637afced7202cd0695abfa5a2b95429893c85129cdb56e9324e658a73ec |
| notify/dispatch.py | 1–1059 | 62901 | ecddd62416a9f337c33b5c73858455096c874db3 | 429e8becb42f290dd733fad7e35c7796e843eea0604d2d38f35bc725af96e39c |
| notify/compose.py | 1–897 | 53354 | 1ad1beeb49632ef307a484192f0b8c205e8ed4a8 | ddec23b8b4692840b36ee30fa03a5110fed5a8d409702ea34176da5e47dc9452 |
| notify/token.py | 1–489 | 25480 | 685cd1752eb94dabcd817278bb70c582f5af6039 | cdeefa6c2cd7cdaca35c34760d4a1cd2caebe65a7e74ac4d7115c8b0c19665ac |
| notify/templates.py | 1–577 | 31225 | b5e3806b267a4e74f86ca62cbe981f18c50b1043 | 2254b2e52d83541f694661bed463c4f57bded80776b21298e6a7a556c8408c05 |
| notify/cascade.py | 1–212 | 10932 | 8e8de36129b4a3f62f090d8918cd46d4993727b6 | 67d2ee066a6818b1097509c287367c4150d4269a355bef5569a95306fdfab962 |
| notify/locking.py | 1–43 | 1901 | ae3aefc99ac5755425cb60da39c81060df98a50f | 47a1788d72d95f03f6d11b0c8384c834009e17f76dfe0aaf3c9dd1698aa42133 |
| notify/freeze.py | 1–174 | 9932 | 8ab151f9c1d945f0f1bec7b83875e8fadb2982a8 | 68c743f6f80749aa9f5b330442f932a2856c7c39acefb81940f460a3d5ee5b8e |
| notify/sms.py | 1–50 | 2506 | 36ab494c4f61c3b8eb99d5ee56644548369f3615 | 37c185aed3cbaa4fe966ee39693fcee9352749f4aeddfb319a388bab99059659 |
| notify/provider.py | 1–31 | 1411 | fb995e85d754405a9c9ef8186a00689385ad8dd9 | 0aaeadccf933ae794e6c60abb362d40ca602f18da0356982d9458ec92a56f67e |
| tenancy.py | 1–149 | 8226 | 1b97189cef7980d7d1cb00163adf6ed4d9b91767 | 8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24 |
| criteria/people.py | 1–1260 | 68081 | 0315e371865c118d27314115d2eecb1bf4b089b6 | 2e243784c103a2cf73da08e6c7a6bdd15a6a7ac320c4cf8adaee13938a461808 |
| criteria/expand.py | 1–505 | 27315 | 5d4882d1959f02e3213228271b5fa9624bac618b | f1e08c1a5be274ec6fd914bcffd8824cca8c332038c8272845181c05e893fb5b |
| reasons.py | 1–102 | 5974 | 292f82ec868508114062118727cedac3b6e9915e | 0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f |
| workorder/contract.py | 1–375 | 17950 | 30da11b4bad37009cd00f16e857ce1bc0b692869 | a28dcb03ccc14a2fccca2f6000d1bea34af3ee08b9286dea59f3acaa5fb42a41 |
| pii.py | 1–232 | 12848 | f1fca34ef76638890a3b4dcb3132fb3828036781 | a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e |
| statespec/model.py | 1–869 | 46475 | e976d89446c87f130895f83877d2110c653ee8ce | 19d68bf0446b69113df4d864eb8818ba3d354d514766190ed985a4c47a3abaf0 |
| understand/prompts.py | 1–760 | 41007 | 382d43f898a3f66ae45f3e0f5ec678dff1ee5d87 | de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e |
| understand/runs.py | 1–714 | 38195 | 4ca008b2bf3d00d32d106837818d03a6840a5bd7 | 1f8f4f7a8801cc39ecd810e757a30d49d2c0b05f4e7758237876836520bc51ac |
| understand/taxonomy.py | 1–100 | 5412 | 9dfb1b62a2c354f1dbc6618fda32d1b39486d108 | 6e64844f65938607dd337430912f534e6f5eb882325f865472848044d08228d2 |
| store/envelope.py | 1–189 | 10417 | 08dbc2f1007e73a24f6ea8549e84bd359337a637 | ff55ac9dd6558a7230a49b770bcba06852ba469488015bc803adb26aae2e3382 |
| understand/contracts.py | 1–454 | 21827 | 6f00d67a451bd234948b12f2ef9f8bade09dc99f | 679463cae233fafe3013a8b66f7c5dfb33b545f61d67289d49e3011f8d175839 |

Eight package initializers are each empty: 0 bytes, read span empty, Git blob `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391`, SHA256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`.

- packages/__init__.py
- packages/spine/__init__.py
- packages/spine/notify/__init__.py
- packages/spine/criteria/__init__.py
- packages/spine/workorder/__init__.py
- packages/spine/statespec/__init__.py
- packages/spine/understand/__init__.py
- packages/spine/store/__init__.py

### Import-time execution and actual calls

Product import executes literal/container setup, enum/NamedTuple/Protocol/dataclass construction, dataclass field/decorator calls, regex compilation, statespec's `INITIAL = CardState()`, and people's two `not_consumed(...)` declarations. Contracts executes Pydantic configuration, class/metaclass/Field/validator registration; that third-party code requires exact native dependency qualification. Send 1307 executes `secrets.token_bytes(32)` for an ephemeral email-stop key. Thus import includes an OS entropy operation. No product top-level provider construction, database connection, shell command or socket route was found. None of these observations qualifies third-party import behavior.

The cases actually call production Recipient/Audience/dedupe/seal_assessment, compose_notice/record_approval/artifact_hash, issue_token/snapshot_commitment, current_epoch and run_send. Their production call paths use the supplied synchronous database connections, SQL guards, typed snapshot and signed rendering, dispatch epoch/claim/proceed, consent/channel planning and the explicitly supplied FakeSMS.send. No email adapter is supplied or email contact constructed. SMS's sole adapter object is the frozen in-memory FakeSMS; provider.py only checks its declared wire. Full imports of runs/contracts/envelope remain necessary even though these cases do not call understanding/model-provider/envelope persistence functions. The typed audience does not call resolve_people, union_declared_dependencies or the full graph expansion.

Send 965 reads `SPINE_PAGE_BASE_URL` during the drive; its default is the same fictional `https://notice.example.edu` expected by the witness. A qualified runtime must bind this exact value in its controlled environment, since ambient override changes the oracle. Send 1319's `SPINE_SESSION_SECRET` read occurs only inside the uncalled email-stop key function; this report neither reads nor requests that secret. Cascade may load `ZoneInfo('UTC')`; exact interpreter/zoneinfo availability remains a native input. No fictional URL is fetched by this graph.

## Committed dependency declaration and remaining native edges

Fully read `packages/spine/pyproject.toml` 1–19: 622 bytes, Git blob `117e0d96640d2639b6ebd578fa1f5697045acc1d`, SHA256 `54725f913ab12c9a29e0d4f8e5edf517eab737dbd30f641ba4a25c79133620c1`.

- Interpreter requirement is `>=3.12`; it does not identify an exact interpreter build, architecture, stdlib, unittest, entropy or timezone data.
- Direct psycopg pin is `psycopg[binary]==3.3.4`. Exact wheel/native psycopg-binary/libpq identity and import implementation remain owed; a version requirement does not bind the installed binary.
- FastAPI 0.141.1, uvicorn 0.52.0 and procrastinate 3.9.0 are declared; httpx 0.28.1 is the optional test dependency. These are not direct imports of this witness's finite product graph.
- Pydantic is imported by runs/contracts but has no direct pin in this declaration. A qualified resolved Pydantic version, wheel/hash, pydantic-core/native identity and transitive dependencies must be supplied. A transitive resolver outcome is not established here.
- Usual root-level dependency filenames and the direct spine tree were checked by admitted Git metadata; no root declaration or direct spine lock among those inspected candidates was found. This is not a claim that every repository directory lacks a lock.

No installed environment/client/session/config inspection, package install, network lookup or runtime identity probe was performed. Python/docker appearing on PATH does not supply any identity, ownership, permission or provisioning proof.

## Exact migration order and fixture dependencies

Git tree metadata identifies 128 SQL migrations, ordered lexicographically from 0001 through 0128 without a gap. Required fixture bootstrap is the **complete current sequence**, retaining all later guards, immutable releases, RLS and permission changes. This report authorizes no subset and no existing database reuse.

The exact filename stream is each full relative path plus LF, in the order below: 7028 bytes / SHA256 `a3bbf1dd0e6f5795853955d101ecd82d9c4f0f8bbbcaf66be2739d22618abf84`. Every migration blob was independently read as admitted DDL for byte/hash and external-directive inspection. This is not a claim of a full semantic review of all 128 bodies. The content identity stream is `path<TAB>decimal_bytes<TAB>lowercase_sha256<LF>`, in the same order; its exact digest is recorded immediately after this section's list. The pinned commit plus names binds the Git blobs.

No active psql include/shell/meta directive or COPY PROGRAM/file route, dblink/foreign server/table/user mapping, or plpython/plperl declaration was found by the bounded DDL inspection. No held include was exposed. Only explicit CREATE EXTENSION found was `pgcrypto` in 0092 at line 38. Its server-side package/implementation and PostgreSQL engine identity remain separately owed; absence of a held include is not permission to bootstrap.

Required seeded/current relations and laws for the two cases:

- 0001 creates the migration ledger/tenant context/RLS and the fictional seed tenant later referenced by 0092's operator seed. The case's fresh tenant is separate; `activated_at` is only historical data, not authority.
- 0002–0006 establish event staging/outbox, card/audience/notice coherence, releases, approval/snapshot/token/projection bindings and constraints. 0005 seeds `synthetic-campus-ontology/v0`, including entity `space`. The fixture inserts a fresh graph release using that ontology; 0031 supplies graph_releases/nodes/views. No expansion seed replaces these.
- 0050 membership and 0069 member-contact/current delivery definitions supply the fictional member and SMS consent. 0070 removes legacy deliveries and enforces projection transitions; the witness snapshots delivery_projections.
- 0067 seeds send_policy (blast cap 150, global freeze false) and tenant freezes. 0075 adds urgency/tenant timezone and quiet/cascade policy fields; 0076 ratifies the policy rows; 0082 sets final quiet hours 22:00–07:00 and seals the cascade ceiling. The fixture sets UTC and elevated ordinary urgency. Existing global policy defaults must be intact; fabricated policy bypasses are not a qualified bootstrap.
- 0081's channel suppression guards remain in force; the fresh fictional member has no pre-existing suppression. No real endpoint or external wire is configured.
- 0092 needs pgcrypto. Its unrelated operator seed still depends on 0001's seeded tenant because the complete sequence applies.
- 0103 creates immutable notice templates and slot/content guards. 0104 retains seven founder-ratified v1 bodies. **0106 adds instruction, seeds notice-templates/v2 and seals signed content/approval-pointer mutation.** Existing release selection orders authority, date and release ID; v2 wins the same-date v1/v2 tie. The ordinary elevated template and empty optional instruction render the ratified text. A v1-only schema would misstate current fixture prerequisites.
- 0116 creates/limits spine_app and grants current application table/function access, including narrow event-staging insertion. The future caller must supply a fixture writer compatible with complete immutable/RLS/trigger laws and a separate actual spine_app connection. Role/login/effective identity, NOSUPERUSER/NOBYPASSRLS/nonownership and privileges require later native proof.

These seed/dependency statements used admitted DDL. 0001, 0005, 0067, 0075, 0076, 0082, 0092, 0103, 0104, 0106 and 0116 were fully read across completed readings. Other foundational DDL readings were the bounded relation/guard spans already disclosed in HANDOFF; their complete byte hashes and static directive inspection do not upgrade them to full semantic readings. No migration helper was imported or executed and no Docker configuration subtree was inspected.

### Ordered filename stream

```text
db/migrations/0001_tenants_and_rls.sql
db/migrations/0002_sealed_store.sql
db/migrations/0003_cards_and_tuple.sql
db/migrations/0004_intake_and_cures.sql
db/migrations/0005_releases.sql
db/migrations/0006_approvals_and_projections.sql
db/migrations/0007_retention_and_residue.sql
db/migrations/0008_intake_read_paths.sql
db/migrations/0009_anchor_resolution.sql
db/migrations/0010_overflow_channel.sql
db/migrations/0011_content_keys.sql
db/migrations/0012_burst_deferral.sql
db/migrations/0013_triage_floor.sql
db/migrations/0014_triage_read_paths.sql
db/migrations/0015_console_read_path.sql
db/migrations/0016_queue_is_cards.sql
db/migrations/0017_console_definer_view.sql
db/migrations/0018_one_triage_order.sql
db/migrations/0019_queue_honesty.sql
db/migrations/0020_overflow_is_visible.sql
db/migrations/0021_shred_from_the_record.sql
db/migrations/0022_no_phantom_cards.sql
db/migrations/0023_backlog_says_deferred.sql
db/migrations/0024_the_queue_filters_early.sql
db/migrations/0025_raw_is_not_understood.sql
db/migrations/0026_declined_is_not_understood.sql
db/migrations/0027_the_comment_says_four_states.sql
db/migrations/0028_the_evidence_and_its_read_time_shield.sql
db/migrations/0029_the_shield_learns_about_shredding.sql
db/migrations/0030_the_shred_follows_the_ancestry.sql
db/migrations/0031_the_graph_release.sql
db/migrations/0032_the_synthetic_campus_graph.sql
db/migrations/0033_the_quarantine_follows_the_edges.sql
db/migrations/0034_the_type_gate_survives_replica_mode.sql
db/migrations/0035_the_ri_hardening_becomes_a_law.sql
db/migrations/0036_the_class_gate_the_law_actually_names.sql
db/migrations/0037_the_third_companion_and_a_real_confidence.sql
db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql
db/migrations/0039_in_force_means_most_recently_ratified.sql
db/migrations/0040_the_work_order_store.sql
db/migrations/0041_the_coherence_law_walked_back_in.sql
db/migrations/0042_an_abandoned_draft_never_crossed.sql
db/migrations/0043_a_node_id_is_a_name_and_two_corrections.sql
db/migrations/0044_the_cure_recreated_its_own_defect_one_field_over.sql
db/migrations/0045_one_law_both_engines_read_the_same.sql
db/migrations/0046_the_hardening_stops_naming_its_tables.sql
db/migrations/0047_the_hardening_stops_naming_its_schema.sql
db/migrations/0048_the_assignment_and_the_restraint.sql
db/migrations/0049_the_incumbent_and_the_person_i_left_out.sql
db/migrations/0050_the_memberships_mirror.sql
db/migrations/0051_the_map_assembled_across_relations.sql
db/migrations/0052_the_expansion_law_reaches_its_reader.sql
db/migrations/0053_the_replace_erased_what_0033_warned_about.sql
db/migrations/0054_a_declaration_is_the_members_own.sql
db/migrations/0055_a_revocation_can_be_made_but_not_moved.sql
db/migrations/0056_one_live_declaration_per_thing.sql
db/migrations/0057_the_snapshot_says_what_it_counts.sql
db/migrations/0058_the_digest_binds_the_recipient_set.sql
db/migrations/0059_the_threshold_set_and_what_the_digest_does_not_cover.sql
db/migrations/0060_the_ratified_thresholds_are_named_not_denied.sql
db/migrations/0061_the_quotation_is_the_whole_row.sql
db/migrations/0062_the_content_law_is_total.sql
db/migrations/0063_what_the_alphabet_does_and_what_it_does_not.sql
db/migrations/0064_one_live_token_per_authorization.sql
db/migrations/0065_the_token_inherits_postgres_rendering.sql
db/migrations/0066_the_breaker_holds_state.sql
db/migrations/0067_the_kill_switch_and_the_cap_are_stored.sql
db/migrations/0068_the_switch_cannot_be_mistyped_and_the_fence_reads_it.sql
db/migrations/0069_the_machine_can_finally_reach_a_person.sql
db/migrations/0070_one_delivery_truth_with_its_guards.sql
db/migrations/0071_the_whole_tuple_and_the_members_withdrawal.sql
db/migrations/0072_the_whole_tuple_means_the_whole_tuple.sql
db/migrations/0073_the_inversion_becomes_real_and_the_page_gets_its_token.sql
db/migrations/0074_the_columns_say_only_what_a_fetch_can_prove.sql
db/migrations/0075_a_notice_learns_its_urgency_and_a_campus_gets_a_clock.sql
db/migrations/0076_the_rulings_become_rows.sql
db/migrations/0077_a_notice_can_end_and_its_held_rows_end_with_it.sql
db/migrations/0078_the_founders_pivot_reaches_the_intake_vocabulary.sql
db/migrations/0079_the_refusal_gets_its_word.sql
db/migrations/0080_the_model_spend_has_a_ceiling.sql
db/migrations/0081_an_endpoint_can_say_stop_before_we_know_whose_it_is.sql
db/migrations/0082_two_rulings_reconcile_the_clock_and_seal_the_ceiling.sql
db/migrations/0083_the_gravest_switch_learns_who_and_why.sql
db/migrations/0084_the_assignment_learns_its_words.sql
db/migrations/0085_the_six_send_classes_are_named.sql
db/migrations/0086_the_lineage_split_a_confession_is_not_an_assessment.sql
db/migrations/0087_one_sealed_correction_is_confessed_once.sql
db/migrations/0088_the_one_inbound_edge_an_esp_accept_needs.sql
db/migrations/0089_the_accept_moment_stops_moving.sql
db/migrations/0090_one_store_for_one_law_the_other_is_dead.sql
db/migrations/0091_the_restore_reach_slate_becomes_rows.sql
db/migrations/0092_the_seat_gets_a_witnessed_name.sql
db/migrations/0093_the_tied_throws_learn_their_order.sql
db/migrations/0094_the_last_inch_gets_its_word_and_its_seal.sql
db/migrations/0095_the_last_inch_gets_closed_by_a_name.sql
db/migrations/0096_the_staged_seals_learn_their_order.sql
db/migrations/0097_one_rail_item_per_notice.sql
db/migrations/0098_the_heartbeat_leaves_one_honest_mark.sql
db/migrations/0099_the_seat_learns_the_name_its_campus_idp_uses.sql
db/migrations/0100_the_overflow_column_learns_the_founders_sms.sql
db/migrations/0101_the_quarantine_learns_who_put_a_report_back.sql
db/migrations/0102_the_re_admission_gets_its_word.sql
db/migrations/0103_the_words_a_person_reads_have_a_release.sql
db/migrations/0104_the_words_a_frightened_person_reads_are_his.sql
db/migrations/0105_the_mind_is_routed_by_ratified_rows.sql
db/migrations/0106_the_signed_words_cannot_move.sql
db/migrations/0107_a_stated_line_must_be_visible.sql
db/migrations/0108_the_seal_carries_the_model_that_answered.sql
db/migrations/0109_a_stated_line_may_not_reverse_itself.sql
db/migrations/0110_one_dead_letter_per_destroyed_report.sql
db/migrations/0111_a_node_id_is_not_a_way_to_reach_a_person.sql
db/migrations/0112_the_appeal_cannot_be_removed.sql
db/migrations/0113_card_deadline_floors_the_queue.sql
db/migrations/0114_the_card_lands_before_the_mind_concludes.sql
db/migrations/0115_the_clock_over_waiting.sql
db/migrations/0116_the_role_that_rls_binds.sql
db/migrations/0117_the_meter_tells_the_truth.sql
db/migrations/0118_the_window_hour.sql
db/migrations/0119_the_campus_window.sql
db/migrations/0120_the_page_lane.sql
db/migrations/0121_the_high_need_arm.sql
db/migrations/0122_the_assignment_grows_up.sql
db/migrations/0123_the_second_ratification_names_the_first.sql
db/migrations/0124_a_shreddable_home_for_ai_prose.sql
db/migrations/0125_the_return_reads_a_notices_seals_by_its_id.sql
db/migrations/0126_stored_terminal_holds.sql
db/migrations/0127_governed_emergency_handoff.sql
db/migrations/0128_the_reporter_is_asked.sql
```

Content identity stream: 16010 bytes / SHA256 `4d36f4f699981293cbab8fe7360c0a4c123600935466710df472942e29334412`.

## Finite remaining inputs and next action

No unclosed unheld product source import edge remains for these two cases. The exact native third-party/interpreter graph is unqualified; no third-party source was read and no native import executed. Before any connection, a later narrowly authorized operation packet must bind:

1. Exact clean interpreter/build/architecture/stdlib and controlled import roots at the pinned product basis, plus exact resolved psycopg 3.3.4 binary/libpq and Pydantic/core/transitive artifact identities and source/import behavior; controlled PAGE_BASE and UTC zoneinfo availability.
2. Separately owned immutable PostgreSQL/native image or engine identity, pgcrypto, migration applying tool/permissions and the full ordered 128 migration identities/ledger verification. No mutable image, fixed-container deletion or stale database fallback is supplied here.
3. An actual exclusive loopback host/port/database and fixture login, separate spine_app login, credentials supplied through the owner's authorized mechanism, permission to provision/use/retire that resource, and a lifecycle/evidence owner. Bind ownership/permission **before** opening either connection. Post-connection database-name/migration/role checks prove compatibility, not ownership.
4. Two distinct synchronous psycopg connections with explicit target, autocommit/IDLE/READ COMMITTED and tuple rows, and a small qualified caller that constructs exactly the two existing cases, retains structured before/after/callback/result/exception evidence and retires the exclusive database after collection. Evidence apparatus/output authority is still owed; ACT0 machinery is not presumed qualified.

Smallest next action: root and the different checker review this frozen source closure and the witness; resolve the exact native dependency identities and ownership/runtime packet for those two selectors. No test/provisioning command or general runner is proposed or dispatched here. Once separately authorized and qualified, incumbent baseline reachability and safety red can be measured. D3 remains the open typed authority/refusal contract for the product cure and post-cure acceptance; it is not silently guessed by these incumbent cases. An unexpected setup/import/native error is apparatus debt, not behavioral red or acceptance.

All behavior remains **UNRUN**. Source closure is a maker report, not self-acceptance.
