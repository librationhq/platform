"""One finite ACT1 ordering child. Source preparation runs/imports none of it.
PreparedSources stays in this child across exact supplemental BEGIN/COMMIT SQL.
The parent independently owns/reaps/restores NOLOGIN/retires the fresh cluster.
"""
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import signal
import sys
import traceback
import unittest
from time import monotonic
from datetime import datetime,timedelta,timezone
from uuid import UUID
P=Path("/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25")
R=Path("/private/tmp/libration-act1-f2-20261004")
ATTEMPT=Path("/private/tmp/libration-act1-sender-native-failures-20261004-r2")
DB="act1_sender_native_failures_20261004"
CREATOR="act1_sender_creator"
DISPATCH="ACT1-SENDER-NATIVE-REMAINING-3-R2-20261004"
PORT=55442
MANIFEST={'packages/spine/notify/send.py': [100466, '02b3b637afced7202cd0695abfa5a2b95429893c85129cdb56e9324e658a73ec'], 'packages/spine/notify/dispatch.py': [62901, '429e8becb42f290dd733fad7e35c7796e843eea0604d2d38f35bc725af96e39c'], 'packages/spine/notify/compose.py': [53354, 'ddec23b8b4692840b36ee30fa03a5110fed5a8d409702ea34176da5e47dc9452'], 'packages/spine/notify/token.py': [25480, 'cdeefa6c2cd7cdaca35c34760d4a1cd2caebe65a7e74ac4d7115c8b0c19665ac'], 'packages/spine/notify/templates.py': [31225, '2254b2e52d83541f694661bed463c4f57bded80776b21298e6a7a556c8408c05'], 'packages/spine/notify/cascade.py': [10932, '67d2ee066a6818b1097509c287367c4150d4269a355bef5569a95306fdfab962'], 'packages/spine/notify/locking.py': [1901, '47a1788d72d95f03f6d11b0c8384c834009e17f76dfe0aaf3c9dd1698aa42133'], 'packages/spine/notify/freeze.py': [9932, '68c743f6f80749aa9f5b330442f932a2856c7c39acefb81940f460a3d5ee5b8e'], 'packages/spine/notify/sms.py': [2506, '37c185aed3cbaa4fe966ee39693fcee9352749f4aeddfb319a388bab99059659'], 'packages/spine/notify/provider.py': [1411, '0aaeadccf933ae794e6c60abb362d40ca602f18da0356982d9458ec92a56f67e'], 'packages/spine/tenancy.py': [8226, '8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24'], 'packages/spine/criteria/people.py': [68081, '2e243784c103a2cf73da08e6c7a6bdd15a6a7ac320c4cf8adaee13938a461808'], 'packages/spine/criteria/expand.py': [27315, 'f1e08c1a5be274ec6fd914bcffd8824cca8c332038c8272845181c05e893fb5b'], 'packages/spine/reasons.py': [5974, '0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f'], 'packages/spine/workorder/contract.py': [17950, 'a28dcb03ccc14a2fccca2f6000d1bea34af3ee08b9286dea59f3acaa5fb42a41'], 'packages/spine/pii.py': [12848, 'a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e'], 'packages/spine/statespec/model.py': [46475, '19d68bf0446b69113df4d864eb8818ba3d354d514766190ed985a4c47a3abaf0'], 'packages/spine/understand/prompts.py': [41007, 'de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e'], 'packages/spine/understand/runs.py': [38195, '1f8f4f7a8801cc39ecd810e757a30d49d2c0b05f4e7758237876836520bc51ac'], 'packages/spine/understand/taxonomy.py': [5412, '6e64844f65938607dd337430912f534e6f5eb882325f865472848044d08228d2'], 'packages/spine/store/envelope.py': [10417, 'ff55ac9dd6558a7230a49b770bcba06852ba469488015bc803adb26aae2e3382'], 'packages/spine/understand/contracts.py': [21827, '679463cae233fafe3013a8b66f7c5dfb33b545f61d67289d49e3011f8d175839'], 'packages/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/notify/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/criteria/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/workorder/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/statespec/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/understand/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/store/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'db/migrations/0001_tenants_and_rls.sql': [3540, 'f98064ad0abb25928bc2f1005c67626bc7cae642564ba82d15f3b4da4c1471df'], 'db/migrations/0002_sealed_store.sql': [12625, '784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476'], 'db/migrations/0003_cards_and_tuple.sql': [7770, '4a46525ac69891c490b6a073c730ebfec33c416e3b21abc88b03883298df597d'], 'db/migrations/0004_intake_and_cures.sql': [11447, 'ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04'], 'db/migrations/0005_releases.sql': [18024, 'af116937959cdf5b7e2ecb6c93602f959b33caedcb6eead288047d40292f3a80'], 'db/migrations/0006_approvals_and_projections.sql': [10667, 'cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd'], 'db/migrations/0007_retention_and_residue.sql': [11927, '3cf852bc440ea536972ea7842d81624c50473fa2755d742f747d579b10bfbf92'], 'db/migrations/0008_intake_read_paths.sql': [5493, 'e7ab9fc9f85551f4c9772e31b47c1dede8186f8ac48fda89b93100f9a8b77da0'], 'db/migrations/0009_anchor_resolution.sql': [2904, 'a4456dfa6edbc3a4c3d10fba7a8eb08ec758ab41acaea4fe9e4e045e092e6096'], 'db/migrations/0010_overflow_channel.sql': [5382, '782076fd640ddfa1bcc3df2b619a83983ef495364a6849681b703f6b7494593b'], 'db/migrations/0011_content_keys.sql': [5680, 'abae4d1765b3be034af017958c94a7671b49dac2d988fe7aab7a2476d24fec0f'], 'db/migrations/0012_burst_deferral.sql': [3508, '93199a753bd759885803fddeca16f7407781f603b073855081a71a8d5dbb8c6e'], 'db/migrations/0013_triage_floor.sql': [4070, '9f4c4cf97f954af41be201affd275a1be6a335e2c94b3881641677da3933c49f'], 'db/migrations/0014_triage_read_paths.sql': [3079, 'ad486a8972902e4c6bfdb680fda1c79b1adec3f64f42c8f18942237e52d31663'], 'db/migrations/0015_console_read_path.sql': [7495, '2d0afb6fd61bdce25c5142b5c21bb5bd0392995aba988370fa0c3b8567a61bd2'], 'db/migrations/0016_queue_is_cards.sql': [4333, '2b032394d93069ca2837992d4b46a59e98c0ec2ca37c6956279ab0ba0153e153'], 'db/migrations/0017_console_definer_view.sql': [6633, '39b04ef9534e6867657995df292c85710b768bd107607260801c56349ba94072'], 'db/migrations/0018_one_triage_order.sql': [9744, 'd16831f5081dca95e06a3d74d3a431ab23799b6b3f225d16bdfa2c11c5b46f93'], 'db/migrations/0019_queue_honesty.sql': [4251, '9b45fad4a2fd2f5cb867a3e01afa37f02a36313e7ffdfb62a1bd3e9226e88360'], 'db/migrations/0020_overflow_is_visible.sql': [2840, '404e1b843ceb844f9f0813de9dbc68404603d9f1db41e4815169fd93b68b3356'], 'db/migrations/0021_shred_from_the_record.sql': [5810, 'd09946a123862d782f3092e3c7461298a28f48eec4f7f91c44034c1f68b239e7'], 'db/migrations/0022_no_phantom_cards.sql': [3923, '425d4d8d26edf7a7209ef4ee35cff339746a7ab6fcad493a433926b27cbf7fd3'], 'db/migrations/0023_backlog_says_deferred.sql': [2854, '93241700819b84699ee5c2f4f5f62d1cf190cd3c71a0e89b9219b4d36120ab7c'], 'db/migrations/0024_the_queue_filters_early.sql': [4507, '8306896c3097162eb511ba3226511afb5c0a89e03bc442ffd4106e955baae29d'], 'db/migrations/0025_raw_is_not_understood.sql': [4849, '4e733bb36450d6baad7f183d973e81b3a52c8b69585b1c5bdc440d6f033ba51b'], 'db/migrations/0026_declined_is_not_understood.sql': [4939, '41eba45160991b339a972dfca3d86f29b85590d88108a6ee89fef8eea892204e'], 'db/migrations/0027_the_comment_says_four_states.sql': [2345, '2e6bbb7981d3ff6150cea67fe592eba2758e1673408ccfcd403367a59e355dcd'], 'db/migrations/0028_the_evidence_and_its_read_time_shield.sql': [8344, 'df08842370adbd4c0129e4039f779100852fbf0c8c2f7cadfb5188f61972efcb'], 'db/migrations/0029_the_shield_learns_about_shredding.sql': [9262, 'b2e6eb476566245a15ec32cf73c93aa8107208f6007108f6e35a6081116fa8ff'], 'db/migrations/0030_the_shred_follows_the_ancestry.sql': [5550, 'aeb5a3929c82d97b85b0581b45bf450914425d1a731dabe480084b9e163b1368'], 'db/migrations/0031_the_graph_release.sql': [11411, '3bff2393282fe4c53919122be6646be7064681c6c554dfa2843c9591f5cb0732'], 'db/migrations/0032_the_synthetic_campus_graph.sql': [10582, 'ad67058ffdedc9c67c31db68bfabcb6970140676591952ee3c722f8e4952f41e'], 'db/migrations/0033_the_quarantine_follows_the_edges.sql': [6387, 'c7027e4890a918aa7e6d5a9d33bf7b375706915bfc5a43850408fdc882447b4f'], 'db/migrations/0034_the_type_gate_survives_replica_mode.sql': [2801, '9f4ec30d7c435e37884b8ffacee77398856f9e9131e619926bb420c19a19f166'], 'db/migrations/0035_the_ri_hardening_becomes_a_law.sql': [5623, 'ed6db61ec5572fa2a04772b79223787069b664a7e19a0e334ac8e5b9b3c52fe5'], 'db/migrations/0036_the_class_gate_the_law_actually_names.sql': [6970, '96e19269e7f879068704e23e3e24c3a7b148a74a66236f1dd6aac27da52b2ad5'], 'db/migrations/0037_the_third_companion_and_a_real_confidence.sql': [2646, '5e5c8ffce8b9f498fafba0502f0a2a9b135b962a52b6779e133cdff1ddb38f5e'], 'db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql': [10483, '3f09b1490d7938ebcd8345a3609072a4573ca69541b8a2b449cd55da3d5433b8'], 'db/migrations/0039_in_force_means_most_recently_ratified.sql': [3201, 'fd38781319641d6e068133dc7fc53ced636928abaea91806a6ab63315914d840'], 'db/migrations/0040_the_work_order_store.sql': [5910, '5ae9afc095d9761f99d85b39ae8568169f9b69b0e4388dc8b52a0dc7246c05f2'], 'db/migrations/0041_the_coherence_law_walked_back_in.sql': [3836, '657cef69ecb7711750b0b34d2f3d272e49b96c0f942776e01a6f6fcf42362478'], 'db/migrations/0042_an_abandoned_draft_never_crossed.sql': [3282, 'bb699048593a803f53c3dc99b7cab01543b45f9d81c7dcf73503567a8e152abe'], 'db/migrations/0043_a_node_id_is_a_name_and_two_corrections.sql': [3830, 'f81c21f57ac54a36ecb286d05756b8901f4373f9e1bcd7e50a6be10e3fcfb48a'], 'db/migrations/0044_the_cure_recreated_its_own_defect_one_field_over.sql': [6083, 'fa76f65c92a5ebeb25edde9b73ffa8c7371b3abc2e2f0b113ddb7a7f4c1227cc'], 'db/migrations/0045_one_law_both_engines_read_the_same.sql': [6812, '38ffee5c77e746bdc3cb22d5e382e2711f6a1ad70a05786e491f95d25ee86e2a'], 'db/migrations/0046_the_hardening_stops_naming_its_tables.sql': [6004, '277e59d24400dce5d045e09480c5f2ac4033a05a71cecb12833d94395c1db9fa'], 'db/migrations/0047_the_hardening_stops_naming_its_schema.sql': [6099, '669fdb1db106ec2e84b78b5c63cf7518504ed6ebe6a63aa9334fa754cd6e1fa6'], 'db/migrations/0048_the_assignment_and_the_restraint.sql': [10329, '34923afca1643bd8385dc4052f7ae88a6e6ec548912b56ba6b407ef1851aed73'], 'db/migrations/0049_the_incumbent_and_the_person_i_left_out.sql': [10069, 'd66a808e3a521c49784439143a29cfaf6cfa4e4fa3bb293179a667bdff2dd09c'], 'db/migrations/0050_the_memberships_mirror.sql': [8782, '63956b3a676d04ed626661e506f597773389c764b91c918f390b801d2225529b'], 'db/migrations/0051_the_map_assembled_across_relations.sql': [9075, 'e13ea9d91fd86a01a631e008b27f9ee92556d5f6f01a5b931f95edca29888287'], 'db/migrations/0052_the_expansion_law_reaches_its_reader.sql': [3471, 'ef6568191b3c9ab98fe137ad3629595521bbabdcb423a4400d429d427d45e2e3'], 'db/migrations/0053_the_replace_erased_what_0033_warned_about.sql': [1683, 'dcd91b88c3483c7cc5863c8de4febe20b0bc7df3329272c109e0482ef145922c'], 'db/migrations/0054_a_declaration_is_the_members_own.sql': [5546, 'c4cc579ded444d2b7cbbdbba2ef38544e401f3653e7e4a0ef98f43ceab224431'], 'db/migrations/0055_a_revocation_can_be_made_but_not_moved.sql': [5097, '40bf93faf65127abb7f508d99fb2925e2f8d1a4b369e8810581fc8d308a3676b'], 'db/migrations/0056_one_live_declaration_per_thing.sql': [2020, '3e97c0536da8d59e5fd98b7f0918b60668a7c0377096e6f15158ac9e98d1c53b'], 'db/migrations/0057_the_snapshot_says_what_it_counts.sql': [2690, '9e0c07cff6ee617ff33a2233d866cebc30647511b8e2cce43bda6d855768a218'], 'db/migrations/0058_the_digest_binds_the_recipient_set.sql': [2454, '2a688b0dff1ea1fa630b9bc9276f9609a5abda2a284d84cb9583bca77e943e8e'], 'db/migrations/0059_the_threshold_set_and_what_the_digest_does_not_cover.sql': [4195, 'e340c11b2103b7d116f7ad27537bb7e448c31a0821a1ec5dc789988f45dbc2ad'], 'db/migrations/0060_the_ratified_thresholds_are_named_not_denied.sql': [3944, 'd97c2bb6ee14a8dff6419028d5261ee406a02e784c33da1f2ea23d4ffddb9cf2'], 'db/migrations/0061_the_quotation_is_the_whole_row.sql': [3242, 'ddd2fca170d53980473399c1d0cd722f3c9c80fcadac4e8b338c4b9bedfe40f8'], 'db/migrations/0062_the_content_law_is_total.sql': [4347, '9080ec1ab9358d179234ea0046bbe95560140982dcabc29ce2e9ed3438e45713'], 'db/migrations/0063_what_the_alphabet_does_and_what_it_does_not.sql': [5219, '7243f2b51660dc23560fad9bd982bc79953c644c4a71db30ca11cc316192e6ba'], 'db/migrations/0064_one_live_token_per_authorization.sql': [2247, '97a11fc62ad84691489841bbda91df76defc36caef8b99f7191a78f66c619030'], 'db/migrations/0065_the_token_inherits_postgres_rendering.sql': [4137, 'c8dadc6f8106934042df69da0d441b60b52b96fcfbcc0bd065475121858ebd6d'], 'db/migrations/0066_the_breaker_holds_state.sql': [2136, '47d8b6669489c9bca22de3e2e9ca8d94acb1141fd566e0b1d1bef8601550363b'], 'db/migrations/0067_the_kill_switch_and_the_cap_are_stored.sql': [2400, '35e702c03caf47ab03729411749ed3eda07453f2f21204330c69a9c3c56a9da3'], 'db/migrations/0068_the_switch_cannot_be_mistyped_and_the_fence_reads_it.sql': [2490, '8fd3138760f271744aac87f47674191406cde1b67cf19928af6ecef527a0d142'], 'db/migrations/0069_the_machine_can_finally_reach_a_person.sql': [4012, '412c36d31251ce736210d897c2495126106df5491869bf8f33704365971c04e4'], 'db/migrations/0070_one_delivery_truth_with_its_guards.sql': [6655, '7565760c2f81cb15f76c4edaa58623531ccaaa80c4e06ceece51b67138029ace'], 'db/migrations/0071_the_whole_tuple_and_the_members_withdrawal.sql': [4297, 'f2eb72859366dd8d6e89266abf692c887de8917b409b88eb1c10a8ae4c12f9e7'], 'db/migrations/0072_the_whole_tuple_means_the_whole_tuple.sql': [4537, '7e78463570e6b0448168ed5014e879626a25c9d62bebfbca79ab52532476ec27'], 'db/migrations/0073_the_inversion_becomes_real_and_the_page_gets_its_token.sql': [6084, '60b25ab7048f2a4b6e82313fc444bb5c62c45644212daa72424246ad3aeb8a19'], 'db/migrations/0074_the_columns_say_only_what_a_fetch_can_prove.sql': [5321, 'b684cd3f772d8c0b49a0ba33dbc2659770ac45f0e6b55847ff2a3c8f67b29a2b'], 'db/migrations/0075_a_notice_learns_its_urgency_and_a_campus_gets_a_clock.sql': [11953, 'a21b2485bc4e3350290d2d155e282ef817a1ab1e95c72e218b1e2c91470d230a'], 'db/migrations/0076_the_rulings_become_rows.sql': [5860, '8a39780569379a003bf6926f994c491ece484bcca5b4e9fba827be3f1d2bf40b'], 'db/migrations/0077_a_notice_can_end_and_its_held_rows_end_with_it.sql': [5131, '5d7dada3f31ab74369db1aeaffd1149ba79cd1b5a3bb6394c49c401b8347613b'], 'db/migrations/0078_the_founders_pivot_reaches_the_intake_vocabulary.sql': [1644, 'e7575282319bbe38a6cc6f9652afde95007f3923c1f0985f7e53602ff4b4e2a9'], 'db/migrations/0079_the_refusal_gets_its_word.sql': [1641, 'aeac26da01617b3a29abe0c96420c91804d3c2363d7b1c33992e9b9006b669fb'], 'db/migrations/0080_the_model_spend_has_a_ceiling.sql': [5213, 'fc6710fc7599f14e6e665da36870a73ca4dd0744d46ea7933892ee88f1f8a072'], 'db/migrations/0081_an_endpoint_can_say_stop_before_we_know_whose_it_is.sql': [7046, '25d77f6377742a0495fa97f851f1ee091e3a68aa0189b2687c26c93369cab8bf'], 'db/migrations/0082_two_rulings_reconcile_the_clock_and_seal_the_ceiling.sql': [1508, '45397cbb2f522bf0a017b88aaeb8222588ca205a27871ff17db37a4fe7def133'], 'db/migrations/0083_the_gravest_switch_learns_who_and_why.sql': [31272, 'bde8473d5fa44509eb6374ada59fe50738d9fcb2b77e6444d9fd343034f435b8'], 'db/migrations/0084_the_assignment_learns_its_words.sql': [1574, '1ae59c2e0cd5aab855ae352a529f15976249a5daff9deded6d7d63c1315c2559'], 'db/migrations/0085_the_six_send_classes_are_named.sql': [3046, '9ec6a6c8539a77d8eb070772f2dfccfdcf962a08473c1cb594f6ba130698d58d'], 'db/migrations/0086_the_lineage_split_a_confession_is_not_an_assessment.sql': [4954, '05e3b60c5b3ed66428a44188c9afbed1137c19b463e7daffcfce110364875020'], 'db/migrations/0087_one_sealed_correction_is_confessed_once.sql': [6120, '2b0ed902621af79af01b49fe5f8145706414ef844c4ac721bd039d6d6ae1e597'], 'db/migrations/0088_the_one_inbound_edge_an_esp_accept_needs.sql': [5863, 'ed00b5a5ae506ae8fd6ada2a90f0685b2168c529d3bc01d77339385870f218c1'], 'db/migrations/0089_the_accept_moment_stops_moving.sql': [8931, '99d9be2b82c9b836d7d1bb6e4534b34c1125a4129050d567b334a66ef5d8fc1e'], 'db/migrations/0090_one_store_for_one_law_the_other_is_dead.sql': [3177, 'a2a5b30282091f3fc95825855be3aa7980fb15dd98cc7979ef875a55062b8db7'], 'db/migrations/0091_the_restore_reach_slate_becomes_rows.sql': [12202, '92b2946e3e52210e7e415aaab49a8d299b5b80962be50f787b69483678937299'], 'db/migrations/0092_the_seat_gets_a_witnessed_name.sql': [5632, 'e5e1a2bb6675fcedf634bd5f62c132589b84d0b2cf7d55e99a07c8f3fafa604d'], 'db/migrations/0093_the_tied_throws_learn_their_order.sql': [4712, '1a04fd5a3adebb817dba93fe3da5853c83f65e1fd4c802a6fdcd4da8ee214937'], 'db/migrations/0094_the_last_inch_gets_its_word_and_its_seal.sql': [7644, '43d9b5879427f74665ef73973a86d05b0d8eda0e73e7f293c525a2ad561c0f36'], 'db/migrations/0095_the_last_inch_gets_closed_by_a_name.sql': [8590, '7921471171f1947b82ff8c86ae9875e4c316484ecdf1e23a424aa2a99f7a3527'], 'db/migrations/0096_the_staged_seals_learn_their_order.sql': [6958, '071184ae403391a3618c7ecb7b1970b83fa2e213c4d8b38b240fcc1c47fca157'], 'db/migrations/0097_one_rail_item_per_notice.sql': [6981, 'd9fe925c53c1ec5bdf77e452992cd00dd510d9497108010ef8bc15be42e00600'], 'db/migrations/0098_the_heartbeat_leaves_one_honest_mark.sql': [5474, '9289227b0a9a7cc4d4a1cc52cd924109d227219a52736f346556189a7d83e0f2'], 'db/migrations/0099_the_seat_learns_the_name_its_campus_idp_uses.sql': [6678, '13ed20ff56a1e44ed4183b9d7ef2446e4d0147eee0ddfde1ab7afb3492b85736'], 'db/migrations/0100_the_overflow_column_learns_the_founders_sms.sql': [8508, '80db6a5a2d94f3ce2f3da871e5b5ef6bfa39d608352368cae5c1a58d4d81e5e4'], 'db/migrations/0101_the_quarantine_learns_who_put_a_report_back.sql': [8435, 'e0abea1ed745d4f62acf865638225db7758beef0102e8dae3f4cc2dce0364107'], 'db/migrations/0102_the_re_admission_gets_its_word.sql': [10454, 'f14279870a772302b65cfe4906752d28afd101bfcf964ed1cca4e4e8adcb9e58'], 'db/migrations/0103_the_words_a_person_reads_have_a_release.sql': [27895, '8a12db0ea898d8059aa13bab4df34a3153b18ddad151460e59d2424b80d14dbe'], 'db/migrations/0104_the_words_a_frightened_person_reads_are_his.sql': [5930, '6cad79341474312a31d582f20801d8fbf1f33a08452093a0d3b9aeb36855fe3e'], 'db/migrations/0105_the_mind_is_routed_by_ratified_rows.sql': [11004, '420bed163c6123a26e63ea5872f777584cf45c2beba5b6271cfeb5326c965e98'], 'db/migrations/0106_the_signed_words_cannot_move.sql': [14101, '725aeec037d580cf013f85d85db1f4b094dbdf165fd402c268d34cc729978379'], 'db/migrations/0107_a_stated_line_must_be_visible.sql': [15981, '069ade751b0d016662decb5239cff286ba9e5b147edd734b9415c69a089d9af2'], 'db/migrations/0108_the_seal_carries_the_model_that_answered.sql': [4039, '7c4fc29384280dcb6dcf25596a1148a9bee50ae690f62d38f1077a965a4f2da1'], 'db/migrations/0109_a_stated_line_may_not_reverse_itself.sql': [9682, '844a806a860c1b29632060d6e07566059e4603837229290f3622e27ca10e9d25'], 'db/migrations/0110_one_dead_letter_per_destroyed_report.sql': [5676, '74a5c599931fd9c0526759e337134b589e265a8977b4808c3dc3c7b5da9c6728'], 'db/migrations/0111_a_node_id_is_not_a_way_to_reach_a_person.sql': [8126, '7b2fce382d871924ec41716bafc17c56968a46a8fa68df42135400eb04abf161'], 'db/migrations/0112_the_appeal_cannot_be_removed.sql': [5089, '3a434b756727715458b13c3d7f4608e16bf65dc72b227700864d5710795d624a'], 'db/migrations/0113_card_deadline_floors_the_queue.sql': [3881, '0f11d61c44fd566fe20220e9d57711f176d61ac80f1667cbe008fbaa9efaa718'], 'db/migrations/0114_the_card_lands_before_the_mind_concludes.sql': [1834, 'a9987467a1e98cb81c62515d84db2fcdb72afe95fa5f44142fd152f17ae4dce1'], 'db/migrations/0115_the_clock_over_waiting.sql': [8159, 'e5503b991bb50c4d968af2b9e1e9ba5e877e91865079dcae3fd7c1274f1de3d6'], 'db/migrations/0116_the_role_that_rls_binds.sql': [4177, 'fb19c3d250818312d4330a78f65c504916b5513a204bd88b5cf92d701e9aebf4'], 'db/migrations/0117_the_meter_tells_the_truth.sql': [3672, '707b90d0cdffd4da3cc7a3b2a355f34ad254d517d5733b9f1e0dc90812490790'], 'db/migrations/0118_the_window_hour.sql': [2037, '46a58abd846625dcbf716a48edc1c79f4d830aa92b5e73b91afb31c8173b4699'], 'db/migrations/0119_the_campus_window.sql': [5514, 'c1cbbdb450c09a3190bc47870a5eb1dfd8e78122ba9695ffa09497769276f1ea'], 'db/migrations/0120_the_page_lane.sql': [14422, 'fa5c1598f96c12876d48524dcd094d0b201a1817c0c193c96626c54922d59639'], 'db/migrations/0121_the_high_need_arm.sql': [3160, 'd1715f8abe5c3832b7b69624919a64cd728498032273150539a7327ac37ca74c'], 'db/migrations/0122_the_assignment_grows_up.sql': [8269, '2971628e2557531e58d21a8f376342f0fcf39a04d6e0fbc7e4aec21e765541ca'], 'db/migrations/0123_the_second_ratification_names_the_first.sql': [8252, '77784553047889640c76c321754432958084be886f53de81dc4241c418958160'], 'db/migrations/0124_a_shreddable_home_for_ai_prose.sql': [12653, '05a476134d44a3fd93e7edf448f43ff492308dcf6f1b330dfb22c68120bf11eb'], 'db/migrations/0125_the_return_reads_a_notices_seals_by_its_id.sql': [2051, '06b4ebe2bd4a570b3934e2991a3658744b28afda61cd9f1aac1f1f62eab05ae2'], 'db/migrations/0126_stored_terminal_holds.sql': [9605, '1c1c301164bb6ec3d9553d6207eed4e727e2c48430d785d034a79e0be8f254f6'], 'db/migrations/0127_governed_emergency_handoff.sql': [150006, '1820b88539a73468c0b3fdeed7ac69ce747dcb5d0b3426e3954d79db896a5828'], 'db/migrations/0128_the_reporter_is_asked.sql': [9230, '48890f07a5a96c3112551b700680e89ff07d333d51b91bd3fa167dcf8c44338c']}
SELECTORS = ['test_cancel_active_delivery_query', 'test_guard_close_after_final_reads', 'test_either_victim_native_deadlock']
WITNESS_SELECTORS = ['test_resume_blocker_control', 'test_cancel_active_delivery_query', 'test_guard_close_after_final_reads', 'test_either_victim_native_deadlock']
INPUTS = {'sql': ('source/act1-store-2026-10-04/db/migrations/01NN_notification_activation_store.sql', 56023, '02b461c281872ed1615b1910cd2935dadbcc781afa4eee9242f1d49ab3ce1fcb'), 'authority': ('source/act1-store-2026-10-04/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'), 'init': ('source/act1-store-2026-10-04/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58'), 'sender_sql': ('source/act1-sender-2026-10-04/db/migrations/01NN_notification_activation_send_binding.sql', 40434, '856ce968fd4b964c110c56c1fbb227f7da01b4ab5f6865e89f8d2d11fdcb1c69'), 'send': ('source/act1-sender-2026-10-04/packages/spine/notify/send.py', 96444, 'd81b284c0f8a61aa9dc83da6975bf710c8c8a444f6274bd72ae4f4d7c2182c1f'), 'dispatch': ('source/act1-sender-2026-10-04/packages/spine/notify/dispatch.py', 60904, 'd5b973457b092dc25c86cb47eaa3c37c3e2c75687a5f08fb7becc5c348c82b6c'), 'entry': ('source/act1-sender-2026-10-04/packages/spine/notify/entry.py', 17380, '896a86ccb5d84c06b85958da55c2dd2cdc491a56c3b5a53742fd6535e4319cf1'), 'locking': ('source/act1-sender-2026-10-04/packages/spine/notify/locking.py', 2530, 'a052e41999cbfea84386594ec1454c3a1a022ff3ac38b216c3ff025d675340b6'), 'tenancy': ('source/act1-sender-2026-10-04/packages/spine/tenancy.py', 8608, '8396652410b2249fda0f5cee338ce0c33f595b8f34fa56c77e01a9ea2f454c8e'), 'witness': ('witnesses/act1-sender-native-failures-2026-10-04/test_notification_activation_native_failures.py', 34522, 'cd292f323f80d098baf8aa4adf9ad310d417267141074dd005062c67e56751d5'), 'custody_0': ('briefs/CODEX-ACT1-SENDER-FIRST-NATIVE-MAKER-2026-10-04.md', 10127, '9c7b0ec73a8d5c25da46489620479690d3ede690389262ac2d1eaee98f2df9d5'), 'custody_1': ('doors/CODEX-ACT1-SENDER-FIRST-WITNESS-INDEPENDENT-DOOR-2026-10-04.md', 14752, 'f238d25e9afc947b0e25a002718b024c048158abdb5e589825117221adfb151c'), 'custody_2': ('witnesses/act1-sender-first-2026-10-04/HANDOFF.md', 19104, '6f6e878e6568ee76289bb10f5c6b8c6c30e3f4fdc5bcdfdb19c76b888738a659'), 'custody_3': ('doors/CODEX-ACT1-SENDER-PRODUCT-INDEPENDENT-DOOR-2026-10-04.md', 31859, '11340fd91c06829e721bd7a99395c122845fce100db65e701f6eceafd63a52be'), 'custody_4': ('source/act1-sender-2026-10-04/HANDOFF.md', 31594, 'e1734fc0f93dcc3f8b154135cded501c8acab01d2923117353448d4f4d606d36'), 'custody_5': ('source/act1-sender-2026-10-04/MANIFEST.json', 15715, '3443d586571d1ed606842bc415b9da96b1d2cacfa325956e54ac45b85a7e1fea'), 'custody_6': ('investigations/CODEX-ACT1-SENDER-INTEGRATION-CONTRACT-2026-10-04.md', 69112, '27c0e5dedb89ef6268289b62f21e3fe6755953cb126c5a77cbf600ac630077d4'), 'custody_7': ('investigations/CODEX-ACT1-FIRST-SLICE-CONTRACT-2026-10-04.md', 63185, '84573b35949845284d94262165865ad79e0c47cff106d4c91413463391cdb391'), 'custody_8': ('source/act1-store-native-2026-10-04/HANDOFF.md', 21352, 'fd2faaee0e25c2f63bb4e932bfc5d3b000b33b5d4c9ff9484e2cda9fd802d232'), 'custody_9': ('doors/CODEX-ACT1-STORE-NATIVE-INDEPENDENT-DOOR-2026-10-04.md', 75866, '2105cc12b2f8a0aec7e93faa3a83030e55c121249c157c471a7e30b7a1adc7a0'), 'custody_10': ('source/act1-store-runtime-2026-10-04/HANDOFF.md', 12668, '7e95154285ffde6807ac43c4d7f0335f7009f7ebe9f37932e7da27d02a94f3e8'), 'custody_11': ('witnesses/act1-incumbent-authority-2026-10-04/test_activation_incumbent.py', 18307, 'f2e4c2582e6dc35848ce184d009ae7e6b93f113c0ffff48d1633d790c9e1b1b7'), 'custody_12': ('source/act1-store-native-2026-10-04/operate.py', 50461, 'cf1beb6f1c952c053fe6b0f25a9879f389da92030a0e2044785e2d8073f66c3b'), 'custody_13': ('source/act1-store-native-2026-10-04/case_caller.py', 43101, '606c390ad74e092972b3534e5f40ad33c46a4ff9e8e11aacc788c46131046c8a'), 'custody_14': ('source/act1-store-runtime-2026-10-04/fixture.py', 19004, 'b92a4be6822176ad9a96f0f12ab0e76090e30116a1cf3efa1b07c630240677dd'), 'fixture': ('source/act1-sender-native-failures-runtime-2026-10-04/fixture.py', 26042, '4bf1f3fe644bf6422433db02bfa5b90e122c5b3f2d02f16026d9ac391a71b658'), 'first_witness': ('witnesses/act1-sender-first-uuid-2026-10-04/test_notification_activation_sender.py', 30104, '1cd67c5bf442673137e874c08a3d990400a6be490da0e3086c52a914f3a396ce'), 'ordering_brief': ('briefs/CODEX-ACT1-ORDERING-NATIVE-SUPPORT-MAKER-2026-10-04.md', 9809, 'b07f9eb8899aed20fee70bef56453d03090b5b75561681df8ae1c4727cd76634'), 'ordering_witness_handoff': ('witnesses/act1-sender-ordering-core-2026-10-04/HANDOFF.md', 17425, '03860a1d4605ea6ccb021fe89c36c76b2a00525018c070ba9f1c98f57c03726c'), 'ordering_source_door': ('doors/CODEX-ACT1-SENDER-ORDERING-CORE-SOURCE-INDEPENDENT-DOOR-2026-10-04.md', 7917, 'c146b2102a5f2caa78da5c4e5c482252ce5c361efcba039b79b263964babbd16'), 'ordering_maker_brief': ('briefs/CODEX-ACT1-SENDER-ORDERING-CORE-WITNESS-MAKER-2026-10-04.md', 7976, '2343dd8375e8e55a1e334142387ac3a2cd4e75568bba640332c7235f9ce9c449'), 'ordering_plan_door': ('doors/CODEX-ACT1-SENDER-ORDERING-PLAN-INDEPENDENT-DOOR-2026-10-04.md', 5819, 'd67ce6bdf3ed79844fb1db14a1111f2c92de9fbffa1e0a373ae07fc149a52938'), 'ordering_reuse': ('investigations/CODEX-ACT1-ORDERING-FIXTURE-REUSE-2026-10-04.md', 5358, 'a2071190188447c0383636ee0fda555e47c535b683f0b44206ed27e0184fcf66'), 'starting_fixture': ('source/act1-sender-native-2026-10-04/fixture.py', 19565, 'b0ec6523a1301cf1a25d90f831f686fafb73ad8bbe7221c363dcb9c386e36491'), 'starting_caller': ('source/act1-sender-native-2026-10-04/case_caller.py', 49946, '1c28b33904fda6f789b40dcc14547eab2bc845b0cdac2aa62f605c3abce41e64'), 'starting_controller': ('source/act1-sender-native-2026-10-04/operate.py', 53077, '4ad5e5c8be06b3c8b18eb2134b618df93ddba942b7bc0bdc7531ff12fe0fd095'), 'origin_fixture': ('source/act1-sender-origin-native-2026-10-04/fixture.py', 26689, '3a12d6371a4c66441618d4b055eb0e72041f705abb5bc012f231ba231be79dc3'), 'ordering_helper': ('witnesses/act1-sender-ordering-core-2026-10-04/test_notification_activation_sender_ordering.py', 72037, '9ed25bef2564d43f3a3411e00302b6437c79291615457aebc288df27723df6ec'), 'native_witness_handoff': ('witnesses/act1-sender-native-failures-2026-10-04/HANDOFF.md', 21049, 'f5be713c1c997f293c6c549684487aa4db84aa568d61d2121bddaba4f931ae1d'), 'native_source_door': ('doors/CODEX-ACT1-NATIVE-FAILURE-WITNESS-INDEPENDENT-DOOR-2026-10-04.md', 9157, '5f14df7060f15cdd6b77f256a12060450962c16226658f9e5becbc4133684d05'), 'native_cure_door': ('doors/CODEX-ACT1-NATIVE-FAILURE-CURE-INDEPENDENT-DOOR-2026-10-04.md', 8073, 'b023f5bd5ce06ebee5c2392b09787090768a1e052fa708c4e8ab426b8a67284d'), 'native_support_charge': ('briefs/CODEX-ACT1-NATIVE-FAILURE-SUPPORT-MAKER-2026-10-04.md', 8707, '6da74021271612741a02aa36ea39ee14f6d0b08df52ecb740352c1bb41afdf90'), 'qualified_ordering_fixture': ('source/act1-sender-ordering-native-2026-10-04/fixture.py', 25878, '886b518962d40ad02ab0fb19e674be3d117637ada7563d971747d7c79b4f4cb2'), 'qualified_ordering_caller': ('source/act1-sender-ordering-native-2026-10-04/case_caller.py', 58729, '9247d12324e59b03842d309027936a80b654abcda7229eec4ef1d660bea3d97f'), 'qualified_ordering_controller': ('source/act1-sender-ordering-native-2026-10-04/operate.py', 55082, '15b9e05f03b9c7d13db8667b2aba1361bd9862c8f686c16c0bad3b24dc7eb5a7'), 'qualified_ordering_manifest': ('source/act1-sender-ordering-native-2026-10-04/MANIFEST.json', 63041, 'e6b0fd5b882a6b0d7773ae744602317bd3ae56cbdd8bcb2c354e84026d80e118'), 'qualified_ordering_result': ('doors/CODEX-ACT1-ORDERING-R3-INDEPENDENT-RESULT-DOOR-2026-10-04.md', 13940, '63d3345fe93a0c3f73168e6281a9774293731cec396bb81cbee0ea5e594d88a0'), 'qualified_ordering_r3_source': ('doors/CODEX-ACT1-ORDERING-R3-INDEPENDENT-DOOR-2026-10-04.md', 9563, '572e5fff2b472db54e86f71e838599485116e89181584fa63f47b1b689cebb5a')}

OVERLAYS = {'sql': 'db/migrations/01NN_notification_activation_store.sql', 'authority': 'packages/spine/activation/authority.py', 'init': 'packages/spine/activation/__init__.py', 'sender_sql': 'db/migrations/01NN_notification_activation_send_binding.sql', 'send': 'packages/spine/notify/send.py', 'dispatch': 'packages/spine/notify/dispatch.py', 'entry': 'packages/spine/notify/entry.py', 'locking': 'packages/spine/notify/locking.py', 'tenancy': 'packages/spine/tenancy.py'}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def checked(path,pin):
    b=Path(path).read_bytes()
    if [len(b),sha(b)]!=list(pin): raise ValueError("source identity mismatch: "+str(path))
    return b

def exception_info(info, depth=0):
    typ,exc,tb=info;frames=[]
    while tb:
        frames.append({"file":tb.tb_frame.f_code.co_filename,"function":tb.tb_frame.f_code.co_name,"line":tb.tb_lineno})
        tb=tb.tb_next
    diag=getattr(exc,"diag",None)
    diagnostics={key:getattr(diag,key,None) for key in (
        "severity","severity_nonlocalized","sqlstate","message_primary","message_detail","message_hint",
        "statement_position","internal_position","internal_query","context","schema_name","table_name",
        "column_name","datatype_name","constraint_name","source_file","source_line","source_function")}
    return {"module":typ.__module__,"type":typ.__qualname__,"message":str(exc),
        "sqlstate":getattr(exc,"sqlstate",None),"code":getattr(exc,"code",None),
        "notes":tuple(getattr(exc,"__notes__",())),"diagnostics":diagnostics,"frames":frames,
        "cleanup_errors":{name:exception_info((type(getattr(exc,name)),getattr(exc,name),getattr(exc,name).__traceback__),depth+1)
            for name in ("guard_cleanup_error","owned_phase_cleanup_error","witness_cleanup_error")
            if depth<4 and hasattr(exc,name)},
        "traceback":"".join(traceback.format_exception(*info))}

RECORD_FIELDS = {('act1_sender_ordering_witness', 'ModulePin'): ('name', 'path', 'size', 'digest'), ('act1_sender_ordering_witness', 'Evidence'): ('phase', 'thread', 'observed_monotonic', 'facts'), ('packages.spine.activation.authority', 'ActRequestV1'): ('tenant_id', 'request_id', 'act_id', 'bundle_id', 'act_kind', 'actor_operator_id', 'expected_revision', 'prior_act_id'), ('packages.spine.activation.authority', 'BundleReceiptV1'): ('tenant_id', 'bundle_id', 'bundle_digest', 'source_epoch', 'global_source_epoch', 'recorded_at'), ('packages.spine.activation.authority', 'ActReceiptV1'): ('tenant_id', 'act_id', 'request_id', 'bundle_id', 'revision', 'act_digest', 'recorded_at'), ('packages.spine.notify.entry', 'LocalSmsCallV1'): ('endpoint', 'body', 'client_ref', 'tenant_id', 'notice_id', 'approval_id', 'delivery_id', 'outbox_id', 'bundle_id', 'authorize_act_id', 'origin_authority_revision', 'observed_authority_revision', 'source_epoch', 'global_source_epoch', 'bundle_digest', 'provenance_class', 'entered_at'), ('act1_sender_native_failures_factory', 'CampusSources'): ('label', 'tenant_id', 'card_id', 'notice_id', 'approval_id', 'actor_operator_id', 'case_token_id', 'snapshot_id', 'entity', 'graph', 'member_refs', 'membership_ids', 'contact_ids', 'endpoint', 'outbox_id'), ('act1_sender_native_failures_factory', 'PreparedSources'): ('database', 'creator', 'expiry', 'campuses', 'phases', 'freeze_observations', 'completed_utc', 'completed_monotonic')}

def encode(v):
    if v is None or type(v) in (bool,int,str): return v
    if type(v) is float:
        if not math.isfinite(v): raise TypeError("nonfinite evidence number")
        return v
    if type(v) is UUID: return {"uuid":str(v)}
    if type(v) is datetime:
        if v.tzinfo is None or v.utcoffset()!=timedelta(0):
            raise TypeError("aware UTC evidence datetime required")
        return {"utc_datetime":v.isoformat()}
    if type(v) is bytes: return {"bytes_hex":v.hex()}
    if type(v) is memoryview: return {"bytea_hex":bytes(v).hex()}
    if type(v) is tuple: return {"tuple":[encode(x) for x in v]}
    if type(v) is list: return [encode(x) for x in v]
    if type(v) is dict:
        if any(type(k) is not str for k in v): raise TypeError("evidence keys must be strings")
        return {k:encode(x) for k,x in v.items()}
    cls=type(v);key=(cls.__module__,cls.__name__)
    fields=RECORD_FIELDS.get(key);module=sys.modules.get(cls.__module__)
    if fields is not None and module is not None and getattr(module,cls.__name__,None) is cls:
        return {"record_type":cls.__module__+"."+cls.__name__,
                "fields":{n:encode(getattr(v,n)) for n in fields}}
    raise TypeError("unsupported evidence type: "+cls.__qualname__)

def write(path,value):
    with path.open("x") as f:
        json.dump(encode(value),f,indent=2);f.write("\n")

def load_exact(label,name):
    path,n,h=INPUTS[label];target=P/path;checked(target,(n,h))
    spec=importlib.util.spec_from_file_location(name,target)
    if spec is None or spec.loader is None: raise ImportError("missing exact source loader")
    module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module)
    if Path(module.__file__).resolve()!=target.resolve(): raise ValueError("exact support loaded origin mismatch")
    checked(target,(n,h));return module

def rows(conn,sql,params=()):
    with conn.cursor() as cur:
        cur.execute(sql,params)
        return cur.fetchall() if cur.description is not None else []

def one(conn,sql,params=()):
    r=rows(conn,sql,params)
    if len(r)!=1: raise ValueError("expected one native evidence row")
    return r[0]

def modules(product,installed):
    observed={};site=R/"venv/lib/python3.14/site-packages"
    manifest={k:v for k,v in MANIFEST.items() if not k.startswith("db/")}
    manifest.update({path:list(INPUTS[label][1:]) for label,path in OVERLAYS.items() if not path.startswith("db/")})
    installed={k:(n,h) for k,n,h in installed}
    for name,module in sorted(sys.modules.items()):
        file=getattr(module,"__file__",None)
        if not file: continue
        path=Path(file).resolve()
        if name=="packages" or name.startswith("packages."):
            if not path.is_relative_to(product): raise ValueError("product import outside owned root: "+name)
            key=str(path.relative_to(product))
            if key not in manifest: raise ValueError("import beyond admitted graph: "+name)
            b=checked(path,manifest[key])
        elif path.is_relative_to(site):
            key=str(path.relative_to(site))
            if key not in installed: raise ValueError("import beyond acquired file set: "+name)
            b=checked(path,installed[key])
        else: continue
        observed[name]={"path":str(path),"bytes":len(b),"sha256":sha(b)}
    for label,name in (("fixture","act1_sender_native_failures_factory"),("ordering_helper","act1_sender_ordering_witness"),
                       ("witness","act1_sender_native_failures_witness"),("first_witness","act1_sender_frozen_witness")):
        rel,n,h=INPUTS[label];path=(P/rel).resolve()
        module=sys.modules.get(name)
        if module is None or Path(module.__file__).resolve()!=path:
            raise ValueError("exact external support loaded origin mismatch")
        b=checked(path,(n,h));observed[name]={"path":str(path),"bytes":len(b),"sha256":sha(b)}
    required=("packages.spine.criteria.people","packages.spine.notify.compose","packages.spine.notify.token",
              "packages.spine.activation.authority","packages.spine.notify.send",
              "packages.spine.notify.entry","packages.spine.notify.cascade","packages.spine.notify.dispatch",
              "packages.spine.notify.locking","packages.spine.tenancy","psycopg","pydantic","pydantic_core")
    if not all(n in observed for n in required): raise ValueError("required loaded identity absent")
    return observed

def capture_inventory(path, value):
    b=(json.dumps(encode(value),indent=2)+"\n").encode()
    if len(b)>1048576:
        raise ValueError("oversized complete inventory capture")
    with path.open("xb") as f:
        f.write(b)
    if path.read_bytes()!=b:
        raise ValueError("inventory capture readback mismatch")
    return {"path":str(path),"bytes":len(b),"sha256":sha(b)}

def catalog(conn, *, phase):
    expected_by_phase={
        "after_store_apply":{("spine","delivery_moves_are_lawful")},
        "after_sender_apply":{("spine","delivery_moves_are_lawful"),("activation","notice_delivery_origin_v1")},
        "after_apply":{("spine","delivery_moves_are_lawful"),("activation","notice_delivery_origin_v1")},
        "before_test":{("spine","delivery_moves_are_lawful"),("activation","notice_delivery_origin_v1")},
        "after_test":{("spine","delivery_moves_are_lawful"),("activation","notice_delivery_origin_v1")}}
    if phase not in expected_by_phase: raise ValueError("undeclared catalog phase")
    identity=one(conn,"SELECT current_database(),current_user,session_user,version(),current_setting('statement_timeout'),current_setting('lock_timeout'),current_setting('deadlock_timeout')")
    if identity[:3]!=(DB,CREATOR,CREATOR): raise ValueError("catalog authenticated owner mismatch")
    definitions=rows(conn,"SELECT n.nspname,p.proname,p.oid::regprocedure::text,"
        "p.proowner::regrole::text,p.prosecdef,p.proconfig,p.proacl::text,"
        "encode(sha256(convert_to(pg_get_functiondef(p.oid),'UTF8')),'hex'),"
        "pg_get_functiondef(p.oid),p.prokind,p.pronargs,p.prorettype::regtype::text "
        "FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace "
        "WHERE (n.nspname,p.proname) IN "
        "(('spine','delivery_moves_are_lawful'),('activation','notice_delivery_origin_v1')) "
        "ORDER BY 1,2,p.oid")
    expected=expected_by_phase[phase]
    if len(definitions)!=len(expected) or {(r[0],r[1]) for r in definitions}!=expected:
        raise ValueError("focused installed guard set mismatch for "+phase)
    for r in definitions:
        if r[2]!=r[0]+"."+r[1]+"()" or r[3]!=CREATOR or r[9:]!=("f",0,"trigger"):
            raise ValueError("focused installed guard identity mismatch")
        if type(r[8]) is not str or not r[8] or sha(r[8].encode("utf8"))!=r[7]:
            raise ValueError("focused installed guard definition/hash mismatch")
    return {
      "identity":identity,
      "focused_guard_phase":phase,
      "focused_guard_definitions":definitions,
      "schema":rows(conn,"SELECT nspname,nspowner::regrole::text,nspacl::text FROM pg_namespace WHERE nspname IN ('spine','activation') ORDER BY 1"),
      "roles":rows(conn,"SELECT rolname,rolcanlogin,rolsuper,rolbypassrls,rolcreatedb,rolcreaterole,rolreplication FROM pg_roles WHERE rolname IN ('spine_app','spine_activation_registrar','spine_activation_invalidator',%s) ORDER BY 1",(CREATOR,)),
      "memberships":rows(conn,"SELECT member::regrole::text,roleid::regrole::text,admin_option FROM pg_auth_members WHERE member IN (SELECT oid FROM pg_roles WHERE rolname IN ('spine_app','spine_activation_registrar','spine_activation_invalidator',%s)) ORDER BY 1,2",(CREATOR,)),
      "tables":rows(conn,"SELECT n.nspname,c.relname,c.relkind,c.relowner::regrole::text,c.relrowsecurity,c.relforcerowsecurity,c.relacl::text FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('spine','activation') ORDER BY 1"),
      "columns":rows(conn,"SELECT n.nspname,c.relname,a.attname,a.attacl::text FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE a.attnum>0 AND NOT a.attisdropped AND n.nspname IN ('spine','activation') ORDER BY 1,2,a.attnum"),
      "functions":rows(conn,"SELECT p.oid::regprocedure::text,p.proowner::regrole::text,p.prosecdef,p.proconfig,p.proacl::text,encode(sha256(convert_to(pg_get_functiondef(p.oid),'UTF8')),'hex') FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname IN ('spine','activation') ORDER BY 1"),
      "triggers":rows(conn,"SELECT t.tgrelid::regclass::text,t.tgname,t.tgenabled,t.tgisinternal,t.tgconstraint,t.tgdeferrable,t.tginitdeferred,t.tgfoid::regprocedure::text,pg_get_triggerdef(t.oid) FROM pg_trigger t WHERE t.tgrelid IN (SELECT c.oid FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname IN ('spine','activation')) ORDER BY 1,2"),
      "policies":rows(conn,"SELECT schemaname,tablename,policyname,permissive,roles,cmd,qual,with_check FROM pg_policies WHERE schemaname IN ('spine','activation') ORDER BY 1,2,3"),
      "defaults":rows(conn,"SELECT defaclrole::regrole::text,CASE WHEN defaclnamespace=0 THEN '<global>' ELSE defaclnamespace::regnamespace::text END,defaclobjtype,defaclacl::text FROM pg_default_acl WHERE defaclrole=%s::regrole ORDER BY 2,3",(CREATOR,)),
      "constraints":rows(conn,"SELECT n.nspname,c.relname,k.conname,k.contype,k.convalidated,"
          "k.condeferrable,k.condeferred,k.confrelid::regclass::text,pg_get_constraintdef(k.oid) "
          "FROM pg_constraint k JOIN pg_class c ON c.oid=k.conrelid JOIN pg_namespace n ON n.oid=c.relnamespace "
          "WHERE n.nspname IN ('spine','activation') ORDER BY 1,2,3"),
      "extensions":rows(conn,"SELECT extname,extversion,extowner::regrole::text FROM pg_extension WHERE extname='pgcrypto'"),
      "ledger":rows(conn,"SELECT version,file_sha256 FROM spine.schema_migrations ORDER BY version")}

class Result(unittest.TestResult):
    def __init__(self, *, witness_path, selector, apparatus_type, precondition_lines, helper_path):
        super().__init__();self.observed=[];self.apparatus=False
        self.witness_path=Path(witness_path).resolve();self.selector=selector
        self.lifecycle_path=Path(unittest.case.__file__).resolve()
        self.caller_path=Path(__file__).resolve()
        self.apparatus_type=apparatus_type;self.precondition_lines=precondition_lines
        self.helper_path=Path(helper_path).resolve()
    def capture(self,kind,test,info):
        r={"kind":kind,"test":str(test),**exception_info(info)}
        frames=[(Path(f["file"]).resolve(),f["function"]) for f in r["frames"]]
        if (self.caller_path,"interrupted") in frames:
            phase="controller_deadline_or_interruption"
        elif type(info[1]) is self.apparatus_type:
            phase="exact_witness_apparatus"
        elif any(Path(f['file']).resolve() in (self.witness_path,self.helper_path) and
                 (f['function'] in ('_fixtures','_modules','_sessions','_helper_custody','_driver_custody') or
                  f['function']=='_base' and f['line'] in self.precondition_lines)
                 for f in r['frames']) and not any(
                     '/packages/spine/' in f['file'] for f in r['frames']):
            phase="source_or_resource_preconditions"
        elif any((path,name) in frames for path in (self.witness_path,self.helper_path)
                 for name in ("setUp","tearDown")) or any(
                (self.lifecycle_path,name) in frames for name in ("_callSetUp","_callTearDown","_callCleanup")):
            phase="test_lifecycle"
        elif (self.witness_path,self.selector) in frames:
            phase="executed_test"
        else:
            phase="incomplete_test_execution"
        r["phase"]=phase;self.observed.append(r)
        if phase!="executed_test": self.apparatus=True
    def addFailure(self,test,info):
        self.capture("failure",test,info);super().addFailure(test,info)
    def addError(self,test,info):
        self.capture("error",test,info);super().addError(test,info)
    def addSubTest(self,test,subtest,info):
        if info is not None:
            self.capture("subtest_failure" if issubclass(info[0],test.failureException) else "error",subtest,info)
        super().addSubTest(test,subtest,info)
    def addExpectedFailure(self,test,info):
        self.capture("expected_failure",test,info);super().addExpectedFailure(test,info)

def result_record(result):
    return {"testsRun":result.testsRun,"successful":result.wasSuccessful(),"apparatus":result.apparatus,
        "errors":[{"test":str(t),"traceback":tb} for t,tb in result.errors],
        "failures":[{"test":str(t),"traceback":tb} for t,tb in result.failures],
        "skips":[{"test":str(t),"reason":reason} for t,reason in result.skipped],
        "expectedFailures":[{"test":str(t),"traceback":tb} for t,tb in result.expectedFailures],
        "unexpectedSuccesses":[str(t) for t in result.unexpectedSuccesses],
        "exceptions_and_subtests":result.observed}

def interrupted(signum,frame):
    raise TimeoutError("child deadline or interruption")

def main():
    evidence_complete=False
    conns=[];cleanup=[];work=None;result=None;witness=None;case=None;resource_labels=[];payload={"disposition":"apparatus_error","cleanup_errors":cleanup}
    for sig in (signal.SIGALRM,signal.SIGTERM,signal.SIGINT): signal.signal(sig,interrupted)
    signal.alarm(235)
    try:
        owned=json.load(sys.stdin);ordinal=owned["ordinal"];selector=owned["selector"]
        if type(ordinal) is not int or ordinal not in range(1,4) or selector!=SELECTORS[ordinal-1]:
            raise ValueError("exact frozen ordinal/selector required")
        work=ATTEMPT/f"case-{ordinal:02d}"
        if Path(__file__).resolve()!=work/"case_caller.py": raise ValueError("wrong exact child source path")
        if (owned["host"],owned["port"],owned["database"],owned["creator"],owned["dispatch"])!=("127.0.0.1",PORT,DB,CREATOR,DISPATCH):
            raise ValueError("target mismatch")
        intent=json.loads((work/"case-intent.json").read_bytes())
        if (intent["ordinal"],intent["selector"],intent["nonce"])!=(ordinal,selector,owned["nonce"]):
            raise ValueError("case intent mismatch")
        payload.update(ordinal=ordinal,selector=selector,nonce=owned["nonce"])
        for key in ("creator_password","app_password","registrar_password"):
            value=owned[key]
            if type(value) is not str or len(value)!=64 or any(c not in "0123456789abcdef" for c in value):
                raise ValueError("generated fixture credential shape mismatch")
        receipt=json.loads(checked(R/"acquired.json",(174090,"506e230a7d02dd409f4ccb461274184ac1971508644268c9b86e48abb2d72544")))
        checked(Path(sys.executable).resolve(),(52448,"cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43"))
        if sys.version_info[:3]!=(3,14,3): raise ValueError("pinned CPython version mismatch")
        product=ATTEMPT/"product"
        sys.path[:0]=[str(product),str(R/"venv/lib/python3.14/site-packages")]
        import psycopg
        import pydantic
        import pydantic_core
        from psycopg.rows import tuple_row
        from packages.spine.criteria import people
        from packages.spine.notify import compose,token,send,entry,cascade,freeze,dispatch,locking
        from packages.spine import tenancy
        from packages.spine.activation import authority
        if (psycopg.__version__,psycopg.pq.__impl__,pydantic.__version__,pydantic_core.__version__)!=("3.3.4","binary","2.13.5","2.46.5"):
            raise ValueError("native implementation/version mismatch")
        factory=load_exact("fixture","act1_sender_native_failures_factory")
        helper=load_exact("ordering_helper","act1_sender_ordering_witness")
        witness=load_exact("witness","act1_sender_native_failures_witness")
        first_witness=load_exact("first_witness","act1_sender_frozen_witness")
        if {n for n in witness.NotificationActivationNativeFailures.__dict__ if n.startswith("test_")}!=set(WITNESS_SELECTORS):
            raise ValueError("frozen test set mismatch")
        if (tuple(witness.SELECTORS)!=tuple(WITNESS_SELECTORS)
                or tuple(factory.SELECTORS)!=tuple(SELECTORS)
                or len(witness.LABELS)!=len(WITNESS_SELECTORS)
                or tuple((witness.LABELS[WITNESS_SELECTORS.index(x)],) for x in SELECTORS)!=factory.SUBCASES
                or witness._H is not helper):
            raise ValueError("exact native/helper selector and label binding required")
        payload["native"]={"python":sys.version,"executable":sys.executable,"psycopg":psycopg.__version__,
            "implementation":psycopg.pq.__impl__,"libpq":psycopg.pq.version(),"libpq_build":psycopg.pq.__build_version__,
            "pydantic":pydantic.__version__,"core":pydantic_core.__version__}
        payload["loaded_before"]=modules(product,receipt["site"])
        def connect(role,password):
            conn=psycopg.connect(host="127.0.0.1",port=PORT,dbname=DB,user=role,password=password,
                connect_timeout=5,sslmode="disable",gssencmode="disable",passfile="/dev/null",
                application_name=f"act1-sender-native-remaining-20261004-{ordinal:02d}",autocommit=True,row_factory=tuple_row,
                options=("-c statement_timeout=15000 -c lock_timeout=5000 -c idle_in_transaction_session_timeout=15000"
                         if role==CREATOR else
                         "-c statement_timeout=30000 -c lock_timeout=30000 -c idle_in_transaction_session_timeout=60000"))
            conns.append(conn)
            rows(conn,"SET SESSION CHARACTERISTICS AS TRANSACTION ISOLATION LEVEL READ COMMITTED")
            rows(conn,"SET TIME ZONE 'UTC'")
            return conn
        owner=connect(CREATOR,owned["creator_password"]);resource_labels.append((None,"owner",owner))
        if one(owner,"SELECT current_database(),current_user,session_user")!=(DB,CREATOR,CREATOR):
            raise ValueError("authenticated creator mismatch")
        observed=datetime.now(timezone.utc);expiry=observed+timedelta(days=1)
        sources=factory.prepare_sources(owner=owner,creator=CREATOR,expiry=expiry,selector=selector,driver=psycopg,
            people=people,compose=compose,token=token,freeze=freeze)
        payload["sources"]={"operation_clock_utc":observed,"expiry_utc":expiry,
            "database":sources.database,"creator":sources.creator,"campuses":sources.campuses,
            "freeze":sources.freeze_observations}
        construction={"selector":selector,"nonce":owned['nonce'],"completed_utc":sources.completed_utc,
            "completed_monotonic":sources.completed_monotonic,"phases":sources.phases,
            "loaded_inputs":payload["loaded_before"],"source_inputs":INPUTS,
            "native":payload['native'],"creator":sources.creator,"database":sources.database,
            "sources":sources.campuses,"freeze":sources.freeze_observations}
        construction_path=work/'raw-construction-custody.json'
        if construction_path != construction_path.resolve() or construction_path.is_symlink():
            raise ValueError("canonical nonsymlink construction destination required")
        construction_pin=capture_inventory(construction_path,construction)
        retained=json.loads(checked(construction_path,(construction_pin['bytes'],construction_pin['sha256'])))
        construction_completed=datetime.fromisoformat(retained['completed_utc']['utc_datetime'])
        construction_mono=retained['completed_monotonic']
        payload['construction_custody']=construction_pin
        payload["supplemental_applies"]={}
        for label in ("sql","sender_sql"):
            sql=checked(product/OVERLAYS[label],INPUTS[label][1:])
            apply={"registered_migration":False,"database":DB,"creator":CREATOR,
                "input_bytes":len(sql),"input_sha256":sha(sql),"applied_sha256":sha(sql),
                "complete":False,"started_utc":datetime.now(timezone.utc),
                "protocol":"exact unchanged SQL owns BEGIN/COMMIT on same IDLE autocommit creator"}
            apply['started_monotonic']=monotonic()
            if not (construction_completed < apply['started_utc'] and
                    construction_mono < apply['started_monotonic']):
                raise ValueError("retained source completion must precede both supplemental applies")
            checked(construction_path,(construction_pin['bytes'],construction_pin['sha256']))
            apply['construction_precedes']=True
            payload["supplemental_applies"][label]=apply
            write(work/(label+"-supplemental-intent.json"),apply)
            if owner.autocommit is not True or owner.info.transaction_status!=0:
                raise ValueError("creator not IDLE autocommit before supplemental SQL")
            statuses=[]
            with owner.cursor() as cur:
                cur.execute(sql.decode("utf8"),prepare=False)
                while True:
                    statuses.append(cur.statusmessage)
                    if len(statuses)>256: raise ValueError("unexpected apply result cardinality")
                    if not cur.nextset(): break
            apply.update(status_messages=statuses,completed_utc=datetime.now(timezone.utc),
                transaction_status=int(owner.info.transaction_status))
            if owner.info.transaction_status!=0 or not statuses or statuses[0]!="BEGIN" or statuses[-1]!="COMMIT":
                raise ValueError("exact SQL did not complete committed and IDLE")
            apply["complete"]=True
            observed_catalog=catalog(owner,phase="after_store_apply" if label=="sql" else "after_sender_apply")
            apply["catalog"]=capture_inventory(work/("raw-"+label+"-catalog.json"),observed_catalog)
            expected={Path(path).name[:4]:p[1] for path,p in MANIFEST.items() if path.startswith("db/")}
            actual=dict(observed_catalog["ledger"])
            if len(actual)!=128 or actual!=expected:
                raise ValueError("supplemental SQL altered incumbent ledger")
            write(work/(label+"-supplemental-result.json"),apply)
            if label=="sql":
                factory.provision_control(owner=owner,creator=CREATOR,driver=psycopg,sources=sources)
        payload["catalog_after_apply"]=capture_inventory(work/'raw-combined-after-apply.json',catalog(owner,phase="after_apply"))
        payload["seating_attempted"]=True
        for role,key in (("spine_app","app_password"),("spine_activation_registrar","registrar_password")):
            rows(owner,"ALTER ROLE "+role+" LOGIN PASSWORD '"+owned[key]+"'")
        resources=[]
        for campus in sources.campuses:
            connections={}
            for label in factory.HANDLES:
                role,key=("spine_activation_registrar","registrar_password") if label=='registrar' else ("spine_app","app_password")
                conn=connect(role,owned[key]);one(conn,"SELECT set_config('app.tenant_id',%s,false)",(str(campus.tenant_id),))
                connections[label]=conn;resource_labels.append((campus.label,label,conn))
            resources.append(connections)
        payload['sessions']=factory.resource_stamps(owner=owner,sources=sources,resources=resources,driver=psycopg)
        payload['timeouts']={'runtime':{'statement_timeout':'30s','lock_timeout':'30s',
            'idle_in_transaction_session_timeout':'1min'},'creator':one(owner,
            "SELECT current_setting('statement_timeout'),current_setting('lock_timeout'),"
            "current_setting('idle_in_transaction_session_timeout')")}
        loaded=modules(product,receipt["site"])
        bound_modules=(psycopg,authority,send,entry,dispatch,locking,tenancy,compose,token,cascade)
        module_pins=tuple(helper.ModulePin(name=m.__name__,path=loaded[m.__name__]["path"],
            size=loaded[m.__name__]["bytes"],digest=loaded[m.__name__]["sha256"]) for m in bound_modules)
        hp=loaded[first_witness.__name__]
        helper_pin=helper.ModulePin(name=first_witness.__name__,path=hp['path'],size=hp['bytes'],digest=hp['sha256'])
        fixtures,grants=factory.make_fixtures(sources=sources,selector=selector,owner=owner,resources=resources,
            driver=psycopg,authority=authority,send=send,entry=entry,dispatch=dispatch,locking=locking,
            tenancy=tenancy,cascade=cascade,compose=compose,token=token,witness=helper,
            first_witness=first_witness,product_root=str(product),module_pins=module_pins,
            first_witness_pin=helper_pin,construction_pin=construction_pin)
        payload['grants']=grants
        witness.NotificationActivationNativeFailures.fixtures={selector:fixtures}
        witness.NotificationActivationNativeFailures.evidence_by_test={}
        payload["catalog_before_test"]=capture_inventory(work/'raw-combined-before-test.json',catalog(owner,phase="before_test"))
        payload["loaded_seated"]=modules(product,receipt["site"])
        base_code=helper.NotificationActivationSenderOrdering._base.__code__
        # Source-precondition range ends before adapter creation and actual run_send.
        source_lines=Path(helper.__file__).read_text().splitlines()
        base_end=next(i+1 for i,line in enumerate(source_lines) if line.strip()=='self.adapter = f.entry.LocalSmsReceiptV1()')
        precondition_lines=range(base_code.co_firstlineno,base_end)
        case=witness.NotificationActivationNativeFailures(selector)
        result=Result(witness_path=witness.__file__,selector=selector,
            apparatus_type=witness.ApparatusFailure,precondition_lines=precondition_lines,helper_path=helper.__file__)
        before=[{'schedule':f.label,'sources':case._snapshot(f)} for f in fixtures]
        payload['durable_before']=capture_inventory(work/'raw-durable-before.json',before)
        case.run(result)
        after=[{'schedule':f.label,'sources':case._snapshot(f)} for f in fixtures]
        payload['durable_after']=capture_inventory(work/'raw-durable-after.json',after)
        payload["catalog_after_test"]=capture_inventory(work/'raw-combined-after-test.json',catalog(owner,phase="after_test"))
        payload["loaded_after"]=modules(product,receipt["site"])
        if payload['loaded_after'] != payload['loaded_seated']:
            raise ValueError("loaded module identities changed during selected test")
        checked(construction_path,(construction_pin['bytes'],construction_pin['sha256']))
        if result.testsRun!=1 or result.apparatus or result.skipped or result.expectedFailures or result.unexpectedSuccesses:
            payload["disposition"]="apparatus_error"
        else: payload["disposition"]="pass" if result.wasSuccessful() else "semantic_failure"
    except BaseException:
        payload["original_exception"]=exception_info(sys.exc_info());payload["disposition"]="apparatus_error"
    finally:
        signal.alarm(0)
        if result is not None: payload["unittest"]=result_record(result)
        if witness is not None and work is not None:
            try:
                records=witness.NotificationActivationNativeFailures.evidence_by_test.get(payload.get('selector'),())
                index=[]
                for sequence,record in enumerate(records,1):
                    retained={'sequence':sequence,'captured_utc':datetime.now(timezone.utc),'record':record}
                    capture=capture_inventory(work/f'raw-phase-{sequence:04d}.json',retained)
                    index.append({'sequence':sequence,'phase':record.phase,'thread':record.thread,
                        'observed_monotonic':record.observed_monotonic,**capture})
                payload['evidence_by_test']={payload.get('selector'):index}
                payload['deadlock_evidence_limits']=[encode(record) for record in records
                    if record.phase=='deadlock_evidence_limit']
                if result is not None and (not records or records[-1].phase!='witness_cleanup'):
                    payload['disposition']='apparatus_error'
                    payload['missing_complete_phase_evidence']=True
            except BaseException:
                cleanup.append(exception_info(sys.exc_info()));payload['disposition']='apparatus_error'
        payload['supplied_handle_terminal_status']=[
            {'schedule':schedule,'handle':label,'closed':conn.closed,
             'status':int(conn.info.transaction_status)} for schedule,label,conn in resource_labels]
        for conn in reversed(conns):
            try: conn.close()
            except BaseException: cleanup.append(exception_info(sys.exc_info()))
        if work is not None:
            try:
                write(work/"case-result.json",payload);evidence_complete=True
            except BaseException:
                print(json.dumps({"persistence_exception":exception_info(sys.exc_info())}),file=sys.stderr)
        else:
            print(json.dumps({"original_exception":payload.get("original_exception")}),file=sys.stderr)
    if not evidence_complete: return 2
    return 0 if payload["disposition"] in ("pass","semantic_failure") and not cleanup else 2

if __name__=="__main__":
    sys.exit(main())
