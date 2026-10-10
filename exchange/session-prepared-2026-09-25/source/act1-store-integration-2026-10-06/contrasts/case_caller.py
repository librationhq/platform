"""One finite ACT1 store child. Source preparation runs/imports none of it.
PreparedSources stays in this child across exact supplemental BEGIN/COMMIT SQL.
The parent independently owns/reaps/restores NOLOGIN/retires the fresh cluster.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
import signal
import sys
import traceback
import unittest
from datetime import datetime,timedelta,timezone
from uuid import UUID
P = None
R = None
ATTEMPT = None
DB="act1_store_20261004"
CREATOR="act1_store_creator"
DISPATCH = 'ACT1-STORE-INSTALLED-CONTRASTS-15-R1'
PORT = None
MANIFEST = {'packages/spine/notify/send.py': [100466, '02b3b637afced7202cd0695abfa5a2b95429893c85129cdb56e9324e658a73ec'], 'packages/spine/notify/dispatch.py': [62901, '429e8becb42f290dd733fad7e35c7796e843eea0604d2d38f35bc725af96e39c'], 'packages/spine/notify/compose.py': [53354, 'ddec23b8b4692840b36ee30fa03a5110fed5a8d409702ea34176da5e47dc9452'], 'packages/spine/notify/token.py': [25480, 'cdeefa6c2cd7cdaca35c34760d4a1cd2caebe65a7e74ac4d7115c8b0c19665ac'], 'packages/spine/notify/templates.py': [31225, '2254b2e52d83541f694661bed463c4f57bded80776b21298e6a7a556c8408c05'], 'packages/spine/notify/cascade.py': [10932, '67d2ee066a6818b1097509c287367c4150d4269a355bef5569a95306fdfab962'], 'packages/spine/notify/locking.py': [1901, '47a1788d72d95f03f6d11b0c8384c834009e17f76dfe0aaf3c9dd1698aa42133'], 'packages/spine/notify/freeze.py': [9932, '68c743f6f80749aa9f5b330442f932a2856c7c39acefb81940f460a3d5ee5b8e'], 'packages/spine/notify/sms.py': [2506, '37c185aed3cbaa4fe966ee39693fcee9352749f4aeddfb319a388bab99059659'], 'packages/spine/notify/provider.py': [1411, '0aaeadccf933ae794e6c60abb362d40ca602f18da0356982d9458ec92a56f67e'], 'packages/spine/tenancy.py': [8226, '8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24'], 'packages/spine/criteria/people.py': [68081, '2e243784c103a2cf73da08e6c7a6bdd15a6a7ac320c4cf8adaee13938a461808'], 'packages/spine/criteria/expand.py': [27315, 'f1e08c1a5be274ec6fd914bcffd8824cca8c332038c8272845181c05e893fb5b'], 'packages/spine/reasons.py': [5974, '0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f'], 'packages/spine/workorder/contract.py': [17950, 'a28dcb03ccc14a2fccca2f6000d1bea34af3ee08b9286dea59f3acaa5fb42a41'], 'packages/spine/pii.py': [12848, 'a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e'], 'packages/spine/statespec/model.py': [46475, '19d68bf0446b69113df4d864eb8818ba3d354d514766190ed985a4c47a3abaf0'], 'packages/spine/understand/prompts.py': [41007, 'de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e'], 'packages/spine/understand/runs.py': [38195, '1f8f4f7a8801cc39ecd810e757a30d49d2c0b05f4e7758237876836520bc51ac'], 'packages/spine/understand/taxonomy.py': [5412, '6e64844f65938607dd337430912f534e6f5eb882325f865472848044d08228d2'], 'packages/spine/store/envelope.py': [10417, 'ff55ac9dd6558a7230a49b770bcba06852ba469488015bc803adb26aae2e3382'], 'packages/spine/understand/contracts.py': [21827, '679463cae233fafe3013a8b66f7c5dfb33b545f61d67289d49e3011f8d175839'], 'packages/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/notify/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/criteria/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/workorder/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/statespec/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/understand/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'packages/spine/store/__init__.py': [0, 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855'], 'db/migrations/0001_tenants_and_rls.sql': [3540, 'f98064ad0abb25928bc2f1005c67626bc7cae642564ba82d15f3b4da4c1471df'], 'db/migrations/0002_sealed_store.sql': [12625, '784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476'], 'db/migrations/0003_cards_and_tuple.sql': [7770, '4a46525ac69891c490b6a073c730ebfec33c416e3b21abc88b03883298df597d'], 'db/migrations/0004_intake_and_cures.sql': [11447, 'ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04'], 'db/migrations/0005_releases.sql': [18024, 'af116937959cdf5b7e2ecb6c93602f959b33caedcb6eead288047d40292f3a80'], 'db/migrations/0006_approvals_and_projections.sql': [10667, 'cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd'], 'db/migrations/0007_retention_and_residue.sql': [11927, '3cf852bc440ea536972ea7842d81624c50473fa2755d742f747d579b10bfbf92'], 'db/migrations/0008_intake_read_paths.sql': [5493, 'e7ab9fc9f85551f4c9772e31b47c1dede8186f8ac48fda89b93100f9a8b77da0'], 'db/migrations/0009_anchor_resolution.sql': [2904, 'a4456dfa6edbc3a4c3d10fba7a8eb08ec758ab41acaea4fe9e4e045e092e6096'], 'db/migrations/0010_overflow_channel.sql': [5382, '782076fd640ddfa1bcc3df2b619a83983ef495364a6849681b703f6b7494593b'], 'db/migrations/0011_content_keys.sql': [5680, 'abae4d1765b3be034af017958c94a7671b49dac2d988fe7aab7a2476d24fec0f'], 'db/migrations/0012_burst_deferral.sql': [3508, '93199a753bd759885803fddeca16f7407781f603b073855081a71a8d5dbb8c6e'], 'db/migrations/0013_triage_floor.sql': [4070, '9f4c4cf97f954af41be201affd275a1be6a335e2c94b3881641677da3933c49f'], 'db/migrations/0014_triage_read_paths.sql': [3079, 'ad486a8972902e4c6bfdb680fda1c79b1adec3f64f42c8f18942237e52d31663'], 'db/migrations/0015_console_read_path.sql': [7495, '2d0afb6fd61bdce25c5142b5c21bb5bd0392995aba988370fa0c3b8567a61bd2'], 'db/migrations/0016_queue_is_cards.sql': [4333, '2b032394d93069ca2837992d4b46a59e98c0ec2ca37c6956279ab0ba0153e153'], 'db/migrations/0017_console_definer_view.sql': [6633, '39b04ef9534e6867657995df292c85710b768bd107607260801c56349ba94072'], 'db/migrations/0018_one_triage_order.sql': [9744, 'd16831f5081dca95e06a3d74d3a431ab23799b6b3f225d16bdfa2c11c5b46f93'], 'db/migrations/0019_queue_honesty.sql': [4251, '9b45fad4a2fd2f5cb867a3e01afa37f02a36313e7ffdfb62a1bd3e9226e88360'], 'db/migrations/0020_overflow_is_visible.sql': [2840, '404e1b843ceb844f9f0813de9dbc68404603d9f1db41e4815169fd93b68b3356'], 'db/migrations/0021_shred_from_the_record.sql': [5810, 'd09946a123862d782f3092e3c7461298a28f48eec4f7f91c44034c1f68b239e7'], 'db/migrations/0022_no_phantom_cards.sql': [3923, '425d4d8d26edf7a7209ef4ee35cff339746a7ab6fcad493a433926b27cbf7fd3'], 'db/migrations/0023_backlog_says_deferred.sql': [2854, '93241700819b84699ee5c2f4f5f62d1cf190cd3c71a0e89b9219b4d36120ab7c'], 'db/migrations/0024_the_queue_filters_early.sql': [4507, '8306896c3097162eb511ba3226511afb5c0a89e03bc442ffd4106e955baae29d'], 'db/migrations/0025_raw_is_not_understood.sql': [4849, '4e733bb36450d6baad7f183d973e81b3a52c8b69585b1c5bdc440d6f033ba51b'], 'db/migrations/0026_declined_is_not_understood.sql': [4939, '41eba45160991b339a972dfca3d86f29b85590d88108a6ee89fef8eea892204e'], 'db/migrations/0027_the_comment_says_four_states.sql': [2345, '2e6bbb7981d3ff6150cea67fe592eba2758e1673408ccfcd403367a59e355dcd'], 'db/migrations/0028_the_evidence_and_its_read_time_shield.sql': [8344, 'df08842370adbd4c0129e4039f779100852fbf0c8c2f7cadfb5188f61972efcb'], 'db/migrations/0029_the_shield_learns_about_shredding.sql': [9262, 'b2e6eb476566245a15ec32cf73c93aa8107208f6007108f6e35a6081116fa8ff'], 'db/migrations/0030_the_shred_follows_the_ancestry.sql': [5550, 'aeb5a3929c82d97b85b0581b45bf450914425d1a731dabe480084b9e163b1368'], 'db/migrations/0031_the_graph_release.sql': [11411, '3bff2393282fe4c53919122be6646be7064681c6c554dfa2843c9591f5cb0732'], 'db/migrations/0032_the_synthetic_campus_graph.sql': [10582, 'ad67058ffdedc9c67c31db68bfabcb6970140676591952ee3c722f8e4952f41e'], 'db/migrations/0033_the_quarantine_follows_the_edges.sql': [6387, 'c7027e4890a918aa7e6d5a9d33bf7b375706915bfc5a43850408fdc882447b4f'], 'db/migrations/0034_the_type_gate_survives_replica_mode.sql': [2801, '9f4ec30d7c435e37884b8ffacee77398856f9e9131e619926bb420c19a19f166'], 'db/migrations/0035_the_ri_hardening_becomes_a_law.sql': [5623, 'ed6db61ec5572fa2a04772b79223787069b664a7e19a0e334ac8e5b9b3c52fe5'], 'db/migrations/0036_the_class_gate_the_law_actually_names.sql': [6970, '96e19269e7f879068704e23e3e24c3a7b148a74a66236f1dd6aac27da52b2ad5'], 'db/migrations/0037_the_third_companion_and_a_real_confidence.sql': [2646, '5e5c8ffce8b9f498fafba0502f0a2a9b135b962a52b6779e133cdff1ddb38f5e'], 'db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql': [10483, '3f09b1490d7938ebcd8345a3609072a4573ca69541b8a2b449cd55da3d5433b8'], 'db/migrations/0039_in_force_means_most_recently_ratified.sql': [3201, 'fd38781319641d6e068133dc7fc53ced636928abaea91806a6ab63315914d840'], 'db/migrations/0040_the_work_order_store.sql': [5910, '5ae9afc095d9761f99d85b39ae8568169f9b69b0e4388dc8b52a0dc7246c05f2'], 'db/migrations/0041_the_coherence_law_walked_back_in.sql': [3836, '657cef69ecb7711750b0b34d2f3d272e49b96c0f942776e01a6f6fcf42362478'], 'db/migrations/0042_an_abandoned_draft_never_crossed.sql': [3282, 'bb699048593a803f53c3dc99b7cab01543b45f9d81c7dcf73503567a8e152abe'], 'db/migrations/0043_a_node_id_is_a_name_and_two_corrections.sql': [3830, 'f81c21f57ac54a36ecb286d05756b8901f4373f9e1bcd7e50a6be10e3fcfb48a'], 'db/migrations/0044_the_cure_recreated_its_own_defect_one_field_over.sql': [6083, 'fa76f65c92a5ebeb25edde9b73ffa8c7371b3abc2e2f0b113ddb7a7f4c1227cc'], 'db/migrations/0045_one_law_both_engines_read_the_same.sql': [6812, '38ffee5c77e746bdc3cb22d5e382e2711f6a1ad70a05786e491f95d25ee86e2a'], 'db/migrations/0046_the_hardening_stops_naming_its_tables.sql': [6004, '277e59d24400dce5d045e09480c5f2ac4033a05a71cecb12833d94395c1db9fa'], 'db/migrations/0047_the_hardening_stops_naming_its_schema.sql': [6099, '669fdb1db106ec2e84b78b5c63cf7518504ed6ebe6a63aa9334fa754cd6e1fa6'], 'db/migrations/0048_the_assignment_and_the_restraint.sql': [10329, '34923afca1643bd8385dc4052f7ae88a6e6ec548912b56ba6b407ef1851aed73'], 'db/migrations/0049_the_incumbent_and_the_person_i_left_out.sql': [10069, 'd66a808e3a521c49784439143a29cfaf6cfa4e4fa3bb293179a667bdff2dd09c'], 'db/migrations/0050_the_memberships_mirror.sql': [8782, '63956b3a676d04ed626661e506f597773389c764b91c918f390b801d2225529b'], 'db/migrations/0051_the_map_assembled_across_relations.sql': [9075, 'e13ea9d91fd86a01a631e008b27f9ee92556d5f6f01a5b931f95edca29888287'], 'db/migrations/0052_the_expansion_law_reaches_its_reader.sql': [3471, 'ef6568191b3c9ab98fe137ad3629595521bbabdcb423a4400d429d427d45e2e3'], 'db/migrations/0053_the_replace_erased_what_0033_warned_about.sql': [1683, 'dcd91b88c3483c7cc5863c8de4febe20b0bc7df3329272c109e0482ef145922c'], 'db/migrations/0054_a_declaration_is_the_members_own.sql': [5546, 'c4cc579ded444d2b7cbbdbba2ef38544e401f3653e7e4a0ef98f43ceab224431'], 'db/migrations/0055_a_revocation_can_be_made_but_not_moved.sql': [5097, '40bf93faf65127abb7f508d99fb2925e2f8d1a4b369e8810581fc8d308a3676b'], 'db/migrations/0056_one_live_declaration_per_thing.sql': [2020, '3e97c0536da8d59e5fd98b7f0918b60668a7c0377096e6f15158ac9e98d1c53b'], 'db/migrations/0057_the_snapshot_says_what_it_counts.sql': [2690, '9e0c07cff6ee617ff33a2233d866cebc30647511b8e2cce43bda6d855768a218'], 'db/migrations/0058_the_digest_binds_the_recipient_set.sql': [2454, '2a688b0dff1ea1fa630b9bc9276f9609a5abda2a284d84cb9583bca77e943e8e'], 'db/migrations/0059_the_threshold_set_and_what_the_digest_does_not_cover.sql': [4195, 'e340c11b2103b7d116f7ad27537bb7e448c31a0821a1ec5dc789988f45dbc2ad'], 'db/migrations/0060_the_ratified_thresholds_are_named_not_denied.sql': [3944, 'd97c2bb6ee14a8dff6419028d5261ee406a02e784c33da1f2ea23d4ffddb9cf2'], 'db/migrations/0061_the_quotation_is_the_whole_row.sql': [3242, 'ddd2fca170d53980473399c1d0cd722f3c9c80fcadac4e8b338c4b9bedfe40f8'], 'db/migrations/0062_the_content_law_is_total.sql': [4347, '9080ec1ab9358d179234ea0046bbe95560140982dcabc29ce2e9ed3438e45713'], 'db/migrations/0063_what_the_alphabet_does_and_what_it_does_not.sql': [5219, '7243f2b51660dc23560fad9bd982bc79953c644c4a71db30ca11cc316192e6ba'], 'db/migrations/0064_one_live_token_per_authorization.sql': [2247, '97a11fc62ad84691489841bbda91df76defc36caef8b99f7191a78f66c619030'], 'db/migrations/0065_the_token_inherits_postgres_rendering.sql': [4137, 'c8dadc6f8106934042df69da0d441b60b52b96fcfbcc0bd065475121858ebd6d'], 'db/migrations/0066_the_breaker_holds_state.sql': [2136, '47d8b6669489c9bca22de3e2e9ca8d94acb1141fd566e0b1d1bef8601550363b'], 'db/migrations/0067_the_kill_switch_and_the_cap_are_stored.sql': [2400, '35e702c03caf47ab03729411749ed3eda07453f2f21204330c69a9c3c56a9da3'], 'db/migrations/0068_the_switch_cannot_be_mistyped_and_the_fence_reads_it.sql': [2490, '8fd3138760f271744aac87f47674191406cde1b67cf19928af6ecef527a0d142'], 'db/migrations/0069_the_machine_can_finally_reach_a_person.sql': [4012, '412c36d31251ce736210d897c2495126106df5491869bf8f33704365971c04e4'], 'db/migrations/0070_one_delivery_truth_with_its_guards.sql': [6655, '7565760c2f81cb15f76c4edaa58623531ccaaa80c4e06ceece51b67138029ace'], 'db/migrations/0071_the_whole_tuple_and_the_members_withdrawal.sql': [4297, 'f2eb72859366dd8d6e89266abf692c887de8917b409b88eb1c10a8ae4c12f9e7'], 'db/migrations/0072_the_whole_tuple_means_the_whole_tuple.sql': [4537, '7e78463570e6b0448168ed5014e879626a25c9d62bebfbca79ab52532476ec27'], 'db/migrations/0073_the_inversion_becomes_real_and_the_page_gets_its_token.sql': [6084, '60b25ab7048f2a4b6e82313fc444bb5c62c45644212daa72424246ad3aeb8a19'], 'db/migrations/0074_the_columns_say_only_what_a_fetch_can_prove.sql': [5321, 'b684cd3f772d8c0b49a0ba33dbc2659770ac45f0e6b55847ff2a3c8f67b29a2b'], 'db/migrations/0075_a_notice_learns_its_urgency_and_a_campus_gets_a_clock.sql': [11953, 'a21b2485bc4e3350290d2d155e282ef817a1ab1e95c72e218b1e2c91470d230a'], 'db/migrations/0076_the_rulings_become_rows.sql': [5860, '8a39780569379a003bf6926f994c491ece484bcca5b4e9fba827be3f1d2bf40b'], 'db/migrations/0077_a_notice_can_end_and_its_held_rows_end_with_it.sql': [5131, '5d7dada3f31ab74369db1aeaffd1149ba79cd1b5a3bb6394c49c401b8347613b'], 'db/migrations/0078_the_founders_pivot_reaches_the_intake_vocabulary.sql': [1644, 'e7575282319bbe38a6cc6f9652afde95007f3923c1f0985f7e53602ff4b4e2a9'], 'db/migrations/0079_the_refusal_gets_its_word.sql': [1641, 'aeac26da01617b3a29abe0c96420c91804d3c2363d7b1c33992e9b9006b669fb'], 'db/migrations/0080_the_model_spend_has_a_ceiling.sql': [5213, 'fc6710fc7599f14e6e665da36870a73ca4dd0744d46ea7933892ee88f1f8a072'], 'db/migrations/0081_an_endpoint_can_say_stop_before_we_know_whose_it_is.sql': [7046, '25d77f6377742a0495fa97f851f1ee091e3a68aa0189b2687c26c93369cab8bf'], 'db/migrations/0082_two_rulings_reconcile_the_clock_and_seal_the_ceiling.sql': [1508, '45397cbb2f522bf0a017b88aaeb8222588ca205a27871ff17db37a4fe7def133'], 'db/migrations/0083_the_gravest_switch_learns_who_and_why.sql': [31272, 'bde8473d5fa44509eb6374ada59fe50738d9fcb2b77e6444d9fd343034f435b8'], 'db/migrations/0084_the_assignment_learns_its_words.sql': [1574, '1ae59c2e0cd5aab855ae352a529f15976249a5daff9deded6d7d63c1315c2559'], 'db/migrations/0085_the_six_send_classes_are_named.sql': [3046, '9ec6a6c8539a77d8eb070772f2dfccfdcf962a08473c1cb594f6ba130698d58d'], 'db/migrations/0086_the_lineage_split_a_confession_is_not_an_assessment.sql': [4954, '05e3b60c5b3ed66428a44188c9afbed1137c19b463e7daffcfce110364875020'], 'db/migrations/0087_one_sealed_correction_is_confessed_once.sql': [6120, '2b0ed902621af79af01b49fe5f8145706414ef844c4ac721bd039d6d6ae1e597'], 'db/migrations/0088_the_one_inbound_edge_an_esp_accept_needs.sql': [5863, 'ed00b5a5ae506ae8fd6ada2a90f0685b2168c529d3bc01d77339385870f218c1'], 'db/migrations/0089_the_accept_moment_stops_moving.sql': [8931, '99d9be2b82c9b836d7d1bb6e4534b34c1125a4129050d567b334a66ef5d8fc1e'], 'db/migrations/0090_one_store_for_one_law_the_other_is_dead.sql': [3177, 'a2a5b30282091f3fc95825855be3aa7980fb15dd98cc7979ef875a55062b8db7'], 'db/migrations/0091_the_restore_reach_slate_becomes_rows.sql': [12202, '92b2946e3e52210e7e415aaab49a8d299b5b80962be50f787b69483678937299'], 'db/migrations/0092_the_seat_gets_a_witnessed_name.sql': [5632, 'e5e1a2bb6675fcedf634bd5f62c132589b84d0b2cf7d55e99a07c8f3fafa604d'], 'db/migrations/0093_the_tied_throws_learn_their_order.sql': [4712, '1a04fd5a3adebb817dba93fe3da5853c83f65e1fd4c802a6fdcd4da8ee214937'], 'db/migrations/0094_the_last_inch_gets_its_word_and_its_seal.sql': [7644, '43d9b5879427f74665ef73973a86d05b0d8eda0e73e7f293c525a2ad561c0f36'], 'db/migrations/0095_the_last_inch_gets_closed_by_a_name.sql': [8590, '7921471171f1947b82ff8c86ae9875e4c316484ecdf1e23a424aa2a99f7a3527'], 'db/migrations/0096_the_staged_seals_learn_their_order.sql': [6958, '071184ae403391a3618c7ecb7b1970b83fa2e213c4d8b38b240fcc1c47fca157'], 'db/migrations/0097_one_rail_item_per_notice.sql': [6981, 'd9fe925c53c1ec5bdf77e452992cd00dd510d9497108010ef8bc15be42e00600'], 'db/migrations/0098_the_heartbeat_leaves_one_honest_mark.sql': [5474, '9289227b0a9a7cc4d4a1cc52cd924109d227219a52736f346556189a7d83e0f2'], 'db/migrations/0099_the_seat_learns_the_name_its_campus_idp_uses.sql': [6678, '13ed20ff56a1e44ed4183b9d7ef2446e4d0147eee0ddfde1ab7afb3492b85736'], 'db/migrations/0100_the_overflow_column_learns_the_founders_sms.sql': [8508, '80db6a5a2d94f3ce2f3da871e5b5ef6bfa39d608352368cae5c1a58d4d81e5e4'], 'db/migrations/0101_the_quarantine_learns_who_put_a_report_back.sql': [8435, 'e0abea1ed745d4f62acf865638225db7758beef0102e8dae3f4cc2dce0364107'], 'db/migrations/0102_the_re_admission_gets_its_word.sql': [10454, 'f14279870a772302b65cfe4906752d28afd101bfcf964ed1cca4e4e8adcb9e58'], 'db/migrations/0103_the_words_a_person_reads_have_a_release.sql': [27895, '8a12db0ea898d8059aa13bab4df34a3153b18ddad151460e59d2424b80d14dbe'], 'db/migrations/0104_the_words_a_frightened_person_reads_are_his.sql': [5930, '6cad79341474312a31d582f20801d8fbf1f33a08452093a0d3b9aeb36855fe3e'], 'db/migrations/0105_the_mind_is_routed_by_ratified_rows.sql': [11004, '420bed163c6123a26e63ea5872f777584cf45c2beba5b6271cfeb5326c965e98'], 'db/migrations/0106_the_signed_words_cannot_move.sql': [14101, '725aeec037d580cf013f85d85db1f4b094dbdf165fd402c268d34cc729978379'], 'db/migrations/0107_a_stated_line_must_be_visible.sql': [15981, '069ade751b0d016662decb5239cff286ba9e5b147edd734b9415c69a089d9af2'], 'db/migrations/0108_the_seal_carries_the_model_that_answered.sql': [4039, '7c4fc29384280dcb6dcf25596a1148a9bee50ae690f62d38f1077a965a4f2da1'], 'db/migrations/0109_a_stated_line_may_not_reverse_itself.sql': [9682, '844a806a860c1b29632060d6e07566059e4603837229290f3622e27ca10e9d25'], 'db/migrations/0110_one_dead_letter_per_destroyed_report.sql': [5676, '74a5c599931fd9c0526759e337134b589e265a8977b4808c3dc3c7b5da9c6728'], 'db/migrations/0111_a_node_id_is_not_a_way_to_reach_a_person.sql': [8126, '7b2fce382d871924ec41716bafc17c56968a46a8fa68df42135400eb04abf161'], 'db/migrations/0112_the_appeal_cannot_be_removed.sql': [5089, '3a434b756727715458b13c3d7f4608e16bf65dc72b227700864d5710795d624a'], 'db/migrations/0113_card_deadline_floors_the_queue.sql': [3881, '0f11d61c44fd566fe20220e9d57711f176d61ac80f1667cbe008fbaa9efaa718'], 'db/migrations/0114_the_card_lands_before_the_mind_concludes.sql': [1834, 'a9987467a1e98cb81c62515d84db2fcdb72afe95fa5f44142fd152f17ae4dce1'], 'db/migrations/0115_the_clock_over_waiting.sql': [8159, 'e5503b991bb50c4d968af2b9e1e9ba5e877e91865079dcae3fd7c1274f1de3d6'], 'db/migrations/0116_the_role_that_rls_binds.sql': [4177, 'fb19c3d250818312d4330a78f65c504916b5513a204bd88b5cf92d701e9aebf4'], 'db/migrations/0117_the_meter_tells_the_truth.sql': [3672, '707b90d0cdffd4da3cc7a3b2a355f34ad254d517d5733b9f1e0dc90812490790'], 'db/migrations/0118_the_window_hour.sql': [2037, '46a58abd846625dcbf716a48edc1c79f4d830aa92b5e73b91afb31c8173b4699'], 'db/migrations/0119_the_campus_window.sql': [5514, 'c1cbbdb450c09a3190bc47870a5eb1dfd8e78122ba9695ffa09497769276f1ea'], 'db/migrations/0120_the_page_lane.sql': [14422, 'fa5c1598f96c12876d48524dcd094d0b201a1817c0c193c96626c54922d59639'], 'db/migrations/0121_the_high_need_arm.sql': [3160, 'd1715f8abe5c3832b7b69624919a64cd728498032273150539a7327ac37ca74c'], 'db/migrations/0122_the_assignment_grows_up.sql': [8269, '2971628e2557531e58d21a8f376342f0fcf39a04d6e0fbc7e4aec21e765541ca'], 'db/migrations/0123_the_second_ratification_names_the_first.sql': [8252, '77784553047889640c76c321754432958084be886f53de81dc4241c418958160'], 'db/migrations/0124_a_shreddable_home_for_ai_prose.sql': [12653, '05a476134d44a3fd93e7edf448f43ff492308dcf6f1b330dfb22c68120bf11eb'], 'db/migrations/0125_the_return_reads_a_notices_seals_by_its_id.sql': [2051, '06b4ebe2bd4a570b3934e2991a3658744b28afda61cd9f1aac1f1f62eab05ae2'], 'db/migrations/0126_stored_terminal_holds.sql': [9605, '1c1c301164bb6ec3d9553d6207eed4e727e2c48430d785d034a79e0be8f254f6'], 'db/migrations/0127_governed_emergency_handoff.sql': [150006, '1820b88539a73468c0b3fdeed7ac69ce747dcb5d0b3426e3954d79db896a5828'], 'db/migrations/0128_the_reporter_is_asked.sql': [9230, '48890f07a5a96c3112551b700680e89ff07d333d51b91bd3fa167dcf8c44338c'], 'db/migrations/0129_notification_activation_store.sql': [56040, '93465f2498a932df8b4fecf40396e8bed6630348a52b647109b18c7950b09330'], 'packages/spine/activation/authority.py': [16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'packages/spine/activation/__init__.py': [81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}
SELECTORS=['test_m1_clean', 'test_m1_altered', 'test_m2_clean', 'test_m2_altered', 'test_m3_clean', 'test_m3_altered', 'test_m4_clean', 'test_m4_altered', 'test_m6_clean', 'test_m6_altered', 'test_m7_clean', 'test_m7_altered', 'test_g3_clean', 'test_g3_common_fault', 'test_g3_comparator']
WITNESS_SELECTORS=['test_positive_chain_and_actual_reader_role', 'test_actual_app_and_registrar_cannot_set_role_invalidator', 'test_actual_creator_future_sequence_defaults', 'test_actual_mixed_write_40P01_victim', 'test_application_dml_and_definer_call_denied', 'test_apply_fixture_act_actual_mixed_cycle', 'test_case_token_revocation_source_hook', 'test_complete_admitted_source_hook_matrix', 'test_constructor_and_trusted_context_errors', 'test_cross_tenant_tables_and_function_refuse', 'test_denied_signed_content_preserves_epoch_and_decision', 'test_deterministic_reader_rollback_survivor', 'test_deterministic_writer_rollback_survivor', 'test_exact_replay_and_changed_request_bytes', 'test_exact_sql_nested_numeric_text_vector', 'test_expiry_change_stales_and_expired_revoke_commits', 'test_fresh_ratify_authorize_after_elapsed_and_frozen_readiness', 'test_global_cap_version_source_hook', 'test_global_change_and_frozen_stop', 'test_grant_chain_error_rolls_back_and_explicit_same_request_retry', 'test_guard_update_zero_rows_and_self_assignment_refuse', 'test_helper_acl_closure_and_actual_creator_future_objects', 'test_immutable_history_and_registrar_source_ddl_denial', 'test_independent_request_and_act_canonical_vectors', 'test_independent_six_source_arrays', 'test_invalidator_has_no_authority_or_source_acl', 'test_lock_success_is_separate_from_guard_writes', 'test_missing_authorize_in_otherwise_eligible_fixture', 'test_missing_owner_provisioned_control_refuses', 'test_non_synthetic_gate_evidence_is_missing_binding', 'test_notice_safety_source_hook', 'test_notice_urgency_source_hook', 'test_null_expiry_cannot_persist_positive', 'test_operator_name_source_hook', 'test_per_call_time_advances_inside_one_transaction', 'test_production_reader_owns_global_tenant_control_order', 'test_published_fixed_bundle_vector_and_null_predecessor', 'test_record_fixture_bundle_actual_mixed_cycle', 'test_registrar_authorize_without_ratify_and_pointer_bypass', 'test_registrar_direct_chain_and_generated_input_acl', 'test_registrar_grant_attempt_leaves_forbidden_effective_acl_unchanged', 'test_revoke_after_ended_notice_and_source_restore', 'test_revoke_after_synthetic_flip', 'test_revoke_disabled_actor_and_nonrevival', 'test_revoke_exact_target_and_no_second_revoke', 'test_revoke_tenant_then_control_and_no_global_readiness_lock', 'test_revoke_when_global_policy_is_missing', 'test_role_membership_table_ownership_and_force_rls', 'test_same_tenant_actor_prior_bundle_binding_negatives', 'test_source_change_rollback_is_coherent', 'test_source_helper_return_shape_and_application_encoder_denial', 'test_stale_revision_and_competing_live_scope_refuse', 'test_state_only_bookkeeping_preserves_bundle', 'test_installed_function_trigger_and_constraint_closure', 'test_ordinary_bypass_and_hostile_search_path_controls', 'test_stored_foreign_and_self_bundle_predecessors_refuse']
INPUTS = {'fixture': ['PACKAGE:contrasts/fixture.py', 19077, '970163a57ce1209fa02e9b65b35823411c9fe398eb31e0a70022909d7092a306'], 'witness': ['PACKAGE:test_notification_activation_store.py', 131778, '4a59a428fc0220a5fa1df3a16a2ef16756bbaaccd0d8b48ce46367ac28a68bba'], 'sql': ['REPO:db/migrations/0129_notification_activation_store.sql', 56040, '93465f2498a932df8b4fecf40396e8bed6630348a52b647109b18c7950b09330'], 'authority': ['REPO:packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['REPO:packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58'], 'contrast': ['PACKAGE:contrasts/contrast_witness.py', 24255, '6994c50e811ae8fa1e868daae91632b2dc66af32f30199a409b8a5cf425a7496'], 'contrast_manifest': ['PACKAGE:contrasts/CONTRAST-MATRIX.json', 9064, 'e4f609e732964ebe8f418cc41bb5c6291fa8c10e78c6b3ab7f27be3d414accda']}

CASES=[{'selector': 'test_m1_clean', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'clean', 'contrast': 'M1', 'expectation': 'clean_positive'}, {'selector': 'test_m1_altered', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'm1_guard_row', 'contrast': 'M1', 'expectation': 'targeted_negative'}, {'selector': 'test_m2_clean', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'clean', 'contrast': 'M2', 'expectation': 'clean_positive'}, {'selector': 'test_m2_altered', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'm2_missing_reader_exec', 'contrast': 'M2', 'expectation': 'targeted_negative'}, {'selector': 'test_m3_clean', 'fixture_selector': 'test_helper_acl_closure_and_actual_creator_future_objects', 'variant': 'clean', 'contrast': 'M3', 'expectation': 'clean_positive'}, {'selector': 'test_m3_altered', 'fixture_selector': 'test_helper_acl_closure_and_actual_creator_future_objects', 'variant': 'm3_schema_defaults', 'contrast': 'M3', 'expectation': 'conditional_negative'}, {'selector': 'test_m4_clean', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'clean', 'contrast': 'M4', 'expectation': 'clean_positive'}, {'selector': 'test_m4_altered', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'm4_without_expiry', 'contrast': 'M4', 'expectation': 'targeted_negative'}, {'selector': 'test_m6_clean', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'clean', 'contrast': 'M6', 'expectation': 'clean_positive'}, {'selector': 'test_m6_altered', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'm6_replay_no_compare', 'contrast': 'M6', 'expectation': 'targeted_negative'}, {'selector': 'test_m7_clean', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'clean', 'contrast': 'M7', 'expectation': 'clean_positive'}, {'selector': 'test_m7_altered', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'm7_transaction_clock', 'contrast': 'M7', 'expectation': 'targeted_negative'}, {'selector': 'test_g3_clean', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'clean', 'contrast': 'G3', 'expectation': 'clean_positive'}, {'selector': 'test_g3_common_fault', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'g3_common_fault', 'contrast': 'G3', 'expectation': 'deferred_backstop'}, {'selector': 'test_g3_comparator', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'g3_comparator', 'contrast': 'G3', 'expectation': 'targeted_negative'}]
VARIANTS = {'clean': {'sql': ['REPO:db/migrations/0129_notification_activation_store.sql', 56040, '93465f2498a932df8b4fecf40396e8bed6630348a52b647109b18c7950b09330'], 'authority': ['REPO:packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['REPO:packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'm1_guard_row': {'sql': ['PACKAGE:variants/m1_guard_row/db/migrations/0129_notification_activation_store.sql', 56034, '590c5782691484e1a48db21887b830764cd530b640c0787a0b66d776e0c40d02'], 'authority': ['PACKAGE:variants/m1_guard_row/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['PACKAGE:variants/m1_guard_row/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'm2_missing_reader_exec': {'sql': ['PACKAGE:variants/m2_missing_reader_exec/db/migrations/0129_notification_activation_store.sql', 55988, '38d8bbc357593d102c1e41937a83eeaefcd2edd4d85ca08063f9cd3489648725'], 'authority': ['PACKAGE:variants/m2_missing_reader_exec/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['PACKAGE:variants/m2_missing_reader_exec/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'm3_schema_defaults': {'sql': ['PACKAGE:variants/m3_schema_defaults/db/migrations/0129_notification_activation_store.sql', 56061, '765f711357bba581154f559f857bb394fcaabe04e8f632af55698362a26aa794'], 'authority': ['PACKAGE:variants/m3_schema_defaults/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['PACKAGE:variants/m3_schema_defaults/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'm4_without_expiry': {'sql': ['PACKAGE:variants/m4_without_expiry/db/migrations/0129_notification_activation_store.sql', 56033, 'dded2bbd6f20a91295a19dfc4dcf9660fb76d0a35a535ecfe6ea11c1fafc8a98'], 'authority': ['PACKAGE:variants/m4_without_expiry/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['PACKAGE:variants/m4_without_expiry/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'm6_replay_no_compare': {'sql': ['PACKAGE:variants/m6_replay_no_compare/db/migrations/0129_notification_activation_store.sql', 56040, '93465f2498a932df8b4fecf40396e8bed6630348a52b647109b18c7950b09330'], 'authority': ['PACKAGE:variants/m6_replay_no_compare/packages/spine/activation/authority.py', 16792, '78ca5387a247223d775f2f3ae0685afc28561e4a17b51b85abaf41f83b4fa099'], 'init': ['PACKAGE:variants/m6_replay_no_compare/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'm7_transaction_clock': {'sql': ['PACKAGE:variants/m7_transaction_clock/db/migrations/0129_notification_activation_store.sql', 56046, '3a20ccd5852f052ad4a28f9a9e9f5eb91474cb695e4014cb770cc82eaa9a3a36'], 'authority': ['PACKAGE:variants/m7_transaction_clock/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['PACKAGE:variants/m7_transaction_clock/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'g3_common_fault': {'sql': ['PACKAGE:variants/g3_common_fault/db/migrations/0129_notification_activation_store.sql', 55768, '440a28cff19e2575942cfde2803e57922718685dd2028eeb48bba3c3276ded26'], 'authority': ['PACKAGE:variants/g3_common_fault/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['PACKAGE:variants/g3_common_fault/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'g3_comparator': {'sql': ['PACKAGE:variants/g3_comparator/db/migrations/0129_notification_activation_store.sql', 54694, '923df528565b58a6ca1c66f26041f7cd1d8c2ab3d4631c3f9f77ad056d1dc2b8'], 'authority': ['PACKAGE:variants/g3_comparator/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['PACKAGE:variants/g3_comparator/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def checked(path,pin):
    b=Path(path).read_bytes()
    if [len(b),sha(b)]!=list(pin): raise ValueError("source identity mismatch: "+str(path))
    return b

def exception_info(info):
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
        "sqlstate":getattr(exc,"sqlstate",None),"diagnostics":diagnostics,"frames":frames,
        "traceback":"".join(traceback.format_exception(*info))}

def encode(v):
    if isinstance(v,UUID): return str(v)
    if isinstance(v,datetime): return v.isoformat()
    if isinstance(v,(bytes,memoryview)): return {"bytea_hex":bytes(v).hex()}
    raise TypeError("unsupported evidence type: "+type(v).__qualname__)

def write(path,value):
    f=None;primary=None
    try:
        f=path.open("x")
        json.dump(value,f,indent=2,default=encode);f.write("\n");f.flush()
        import os
        os.fsync(f.fileno())
    except BaseException as exc: primary=exc
    finally:
        if f is not None:
            try: f.close()
            except BaseException as exc:
                if primary is None: primary=exc
                else: primary.add_note("secondary child evidence close failure: "+repr(exc))
    if primary is not None: raise primary

def load_exact(label,name):
    path,n,h=INPUTS[label];target=input_path(path);checked(target,(n,h))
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
    manifest.update({"packages/spine/activation/authority.py":list(INPUTS["authority"][1:]),
                     "packages/spine/activation/__init__.py":list(INPUTS["init"][1:])})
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
    required=("packages.spine.criteria.people","packages.spine.notify.compose","packages.spine.notify.token",
              "packages.spine.activation.authority","psycopg","pydantic","pydantic_core")
    if not all(n in observed for n in required): raise ValueError("required loaded identity absent")
    return observed

def catalog(conn):
    return {
      "identity":one(conn,"SELECT current_database(),current_user,session_user,version(),current_setting('statement_timeout'),current_setting('lock_timeout'),current_setting('deadlock_timeout')"),
      "schema":rows(conn,"SELECT nspname,nspowner::regrole::text,nspacl::text FROM pg_namespace WHERE nspname IN ('spine','activation') ORDER BY 1"),
      "roles":rows(conn,"SELECT rolname,rolcanlogin,rolsuper,rolbypassrls,rolcreatedb,rolcreaterole,rolreplication FROM pg_roles WHERE rolname IN ('spine_app','spine_activation_registrar','spine_activation_invalidator',%s) ORDER BY 1",(CREATOR,)),
      "memberships":rows(conn,"SELECT member::regrole::text,roleid::regrole::text,admin_option FROM pg_auth_members WHERE member IN (SELECT oid FROM pg_roles WHERE rolname IN ('spine_app','spine_activation_registrar','spine_activation_invalidator',%s)) ORDER BY 1,2",(CREATOR,)),
      "tables":rows(conn,"SELECT c.relname,c.relkind,c.relowner::regrole::text,c.relrowsecurity,c.relforcerowsecurity,c.relacl::text FROM pg_class c JOIN pg_namespace n ON n.oid=c.relnamespace WHERE n.nspname='activation' ORDER BY 1"),
      "columns":rows(conn,"SELECT n.nspname,c.relname,a.attname,a.attacl::text FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid JOIN pg_namespace n ON n.oid=c.relnamespace WHERE a.attnum>0 AND NOT a.attisdropped AND (n.nspname='activation' OR (n.nspname='spine' AND a.attname='activation_lock_guard')) ORDER BY 1,2,a.attnum"),
      "functions":rows(conn,"SELECT p.oid::regprocedure::text,p.proowner::regrole::text,p.prosecdef,p.proconfig,p.proacl::text,encode(sha256(convert_to(pg_get_functiondef(p.oid),'UTF8')),'hex') FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='activation' ORDER BY 1"),
      "triggers":rows(conn,"SELECT t.tgrelid::regclass::text,t.tgname,t.tgenabled,t.tgfoid::regprocedure::text,pg_get_triggerdef(t.oid) FROM pg_trigger t WHERE NOT t.tgisinternal AND t.tgfoid IN (SELECT p.oid FROM pg_proc p JOIN pg_namespace n ON n.oid=p.pronamespace WHERE n.nspname='activation') ORDER BY 1,2"),
      "policies":rows(conn,"SELECT schemaname,tablename,policyname,permissive,roles,cmd,qual,with_check FROM pg_policies WHERE schemaname='activation' ORDER BY 1,2,3"),
      "defaults":rows(conn,"SELECT defaclrole::regrole::text,CASE WHEN defaclnamespace=0 THEN '<global>' ELSE defaclnamespace::regnamespace::text END,defaclobjtype,defaclacl::text FROM pg_default_acl WHERE defaclrole=%s::regrole ORDER BY 2,3",(CREATOR,)),
      "extensions":rows(conn,"SELECT extname,extversion,extowner::regrole::text FROM pg_extension WHERE extname='pgcrypto'"),
      "ledger":rows(conn,"SELECT version,file_sha256 FROM spine.schema_migrations ORDER BY version")}

class Result(unittest.TestResult):
    def __init__(self):
        super().__init__();self.observed=[];self.apparatus=False
    def capture(self,kind,test,info):
        r={"kind":kind,"test":str(test),**exception_info(info)};self.observed.append(r)
        if kind=="error" or any(f["function"] in ("setUp","tearDown") for f in r["frames"]):
            self.apparatus=True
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

def input_path(path):
    if path.startswith("REPO:"): return REPOSITORY/path[5:]
    if path.startswith("PACKAGE:"): return P/path[8:]
    raise ValueError("unknown source location kind")


def main():
    global P,R,ATTEMPT,PORT,REPOSITORY
    evidence_complete=False
    conns=[];cleanup=[];work=None;result=None;payload={"disposition":"apparatus_error","cleanup_errors":cleanup}
    for sig in (signal.SIGALRM,signal.SIGTERM,signal.SIGINT): signal.signal(sig,interrupted)
    signal.alarm(235)
    try:
        owned=json.load(sys.stdin);ordinal=owned["ordinal"];selector=owned["selector"]
        b=owned["invocation_binding"]; P=Path(owned["package"]);R=Path(b["acquisition"]);ATTEMPT=Path(b["attempt"]);PORT=b["port"];REPOSITORY=Path(b["repository"])
        if type(ordinal) is not int or ordinal not in range(1,16) or selector!=SELECTORS[ordinal-1]:
            raise ValueError("exact frozen ordinal/selector required")
        binding=CASES[ordinal-1]
        packet=json.loads(checked(input_path(INPUTS["contrast_manifest"][0]),INPUTS["contrast_manifest"][1:]))
        if packet["matrix"]!=CASES or packet["variants"]!=VARIANTS:
            raise ValueError("exact literal contrast matrix/source binding mismatch")
        for label,(path,n,h) in INPUTS.items(): checked(input_path(path),(n,h))
        for label,value in VARIANTS[binding["variant"]].items(): INPUTS[label]=value
        work=ATTEMPT/f"case-{ordinal:02d}"
        if Path(__file__).resolve()!=work/"case_caller.py": raise ValueError("wrong exact child source path")
        if (owned["host"],owned["port"],owned["database"],owned["creator"],owned["dispatch"])!=("127.0.0.1",PORT,DB,CREATOR,DISPATCH):
            raise ValueError("target mismatch")
        intent=json.loads((work/"case-intent.json").read_bytes())
        if (intent["ordinal"],intent["selector"],intent["nonce"])!=(ordinal,selector,owned["nonce"]):
            raise ValueError("case intent mismatch")
        if intent["binding"]!=binding: raise ValueError("exact case binding intent mismatch")
        payload.update(ordinal=ordinal,selector=selector,nonce=owned["nonce"],
                       binding=binding,selected_source=VARIANTS[binding["variant"]])
        for key in ("creator_password","app_password","registrar_password"):
            value=owned[key]
            if type(value) is not str or len(value)!=64 or any(c not in "0123456789abcdef" for c in value):
                raise ValueError("generated fixture credential shape mismatch")
        receipt=json.loads(checked(R/"acquired.json",(174090,"506e230a7d02dd409f4ccb461274184ac1971508644268c9b86e48abb2d72544")))
        checked(Path(sys.executable).resolve(),(52448,"cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43"))
        if sys.version_info[:3]!=(3,14,3): raise ValueError("pinned CPython version mismatch")
        product=work/"product"
        sys.path[:0]=[str(product),str(R/"venv/lib/python3.14/site-packages")]
        import psycopg
        import pydantic
        import pydantic_core
        from psycopg.rows import tuple_row
        from packages.spine.criteria import people
        from packages.spine.notify import compose,token
        from packages.spine.activation import authority
        if (psycopg.__version__,psycopg.pq.__impl__,pydantic.__version__,pydantic_core.__version__)!=("3.3.4","binary","2.13.5","2.46.5"):
            raise ValueError("native implementation/version mismatch")
        factory=load_exact("fixture","act1_store_owned_factory")
        witness=load_exact("witness","act1_store_frozen_witness")
        if {n for n in witness.NotificationActivationStore.__dict__ if n.startswith("test_")}!=set(WITNESS_SELECTORS):
            raise ValueError("frozen test set mismatch")
        contrast=load_exact("contrast","act1_store_finite_contrasts")
        if list(contrast.SELECTORS)!=SELECTORS: raise ValueError("finite contrast selector mismatch")
        case_class=contrast.make_case_class(witness)
        if {n for n in case_class.__dict__ if n.startswith("test_")}!=set(SELECTORS):
            raise ValueError("finite contrast direct method inventory mismatch")
        payload["native"]={"python":sys.version,"executable":sys.executable,"psycopg":psycopg.__version__,
            "implementation":psycopg.pq.__impl__,"libpq":psycopg.pq.version(),"libpq_build":psycopg.pq.__build_version__,
            "pydantic":pydantic.__version__,"core":pydantic_core.__version__}
        payload["loaded_before"]=modules(product,receipt["site"])
        def connect(role,password):
            conn=psycopg.connect(host="127.0.0.1",port=PORT,dbname=DB,user=role,password=password,
                connect_timeout=5,sslmode="disable",gssencmode="disable",passfile="/dev/null",
                application_name=f"act1-store-20261004-{ordinal:02d}",autocommit=True,row_factory=tuple_row,
                options="-c statement_timeout=15000 -c lock_timeout=5000 -c idle_in_transaction_session_timeout=15000")
            conns.append(conn)
            rows(conn,"SET SESSION CHARACTERISTICS AS TRANSACTION ISOLATION LEVEL READ COMMITTED")
            return conn
        owner=connect(CREATOR,owned["creator_password"])
        if one(owner,"SELECT current_database(),current_user,session_user")!=(DB,CREATOR,CREATOR):
            raise ValueError("authenticated creator mismatch")
        observed=datetime.now(timezone.utc);expiry=observed+timedelta(days=1)
        sources=factory.prepare_sources(owner=owner,creator=CREATOR,expiry=expiry,driver=psycopg,
            people=people,compose=compose,token=token)
        payload["sources"]={"operation_clock_utc":observed,"expiry_utc":expiry,"database":sources.database,
            "creator":sources.creator,"typed_class":type(sources).__module__+"."+type(sources).__qualname__,
            "primary_tenant":sources.primary.tenant_id,"foreign_tenant":sources.foreign.tenant_id,
            "notice":sources.primary.notice_id,"approval":sources.primary.approval_id}
        payload["catalog_before_apply"]=catalog(owner)
        sql=checked(product/"db/migrations/0129_notification_activation_store.sql",INPUTS["sql"][1:])
        literal=b"'(computed by the apply harness at apply time)'"
        if sql.count(literal)!=1: raise ValueError("installed0129 ledger placeholder changed")
        applied_sql=sql.replace(literal,("'"+sha(sql)+"'").encode())
        apply={"registered_migration":True,"database":DB,"creator":CREATOR,"input_bytes":len(sql),
            "input_sha256":sha(sql),"applied_sha256":sha(applied_sql),"complete":False,"started_utc":datetime.now(timezone.utc),
            "protocol":"installed0129 placeholder-only apply on same IDLE actual creator after genuine base128 preparation"}
        payload["supplemental_apply"]=apply;write(work/"supplemental-intent.json",apply)
        if owner.info.transaction_status!=0: raise ValueError("creator not IDLE before supplemental SQL")
        statuses=[]
        with owner.cursor() as cur:
            cur.execute(applied_sql.decode("utf8"),prepare=False)
            while True:
                statuses.append(cur.statusmessage)
                if len(statuses)>256: raise ValueError("unexpected apply result cardinality")
                if not cur.nextset(): break
        apply.update(status_messages=statuses,completed_utc=datetime.now(timezone.utc),transaction_status=int(owner.info.transaction_status))
        if owner.info.transaction_status!=0 or not statuses or statuses[0]!="BEGIN" or statuses[-1]!="COMMIT":
            raise ValueError("exact SQL did not complete committed and IDLE")
        apply["complete"]=True
        payload["catalog_after_apply"]=catalog(owner)
        expected={Path(path).name[:4]:pin[1] for path,pin in MANIFEST.items() if path.startswith("db/")}
        expected["0129"]=sha(sql)
        actual=dict(payload["catalog_after_apply"]["ledger"])
        if len(actual)!=129 or actual!=expected: raise ValueError("installed0129 actual final129 ledger mismatch")
        write(work/"supplemental-result.json",apply)
        payload["seating_attempted"]=True
        for role,key in (("spine_app","app_password"),("spine_activation_registrar","registrar_password")):
            rows(owner,"ALTER ROLE "+role+" LOGIN PASSWORD '"+owned[key]+"'")
        app=connect("spine_app",owned["app_password"])
        registrar=connect("spine_activation_registrar",owned["registrar_password"])
        writer=connect("spine_app",owned["app_password"])
        foreign=binding["fixture_selector"] in ("test_cross_tenant_tables_and_function_refuse", "test_stored_foreign_and_self_bundle_predecessors_refuse")
        observer=connect("spine_app" if foreign else CREATOR,owned["app_password"] if foreign else owned["creator_password"])
        sessions=[]
        for label,conn,tenant in (("owner",owner,sources.primary.tenant_id),("app",app,sources.primary.tenant_id),
            ("registrar",registrar,sources.primary.tenant_id),("writer",writer,sources.primary.tenant_id),
            ("observer",observer,sources.foreign.tenant_id if foreign else sources.primary.tenant_id)):
            one(conn,"SELECT set_config('app.tenant_id',%s,false)",(str(tenant),))
            sessions.append({"label":label,"identity":one(conn,"SELECT current_database(),current_user,session_user,spine.current_tenant(),pg_backend_pid()"),
                "flags":one(conn,"SELECT rolsuper,rolbypassrls,rolcreatedb,rolcreaterole,rolreplication FROM pg_roles WHERE rolname=session_user"),
                "transaction_status":int(conn.info.transaction_status)})
        payload["sessions"]=sessions
        fixture=factory.make_fixture(sources=sources,selector=binding["fixture_selector"],owner=owner,app=app,registrar=registrar,
            writer=writer,observer=observer,driver=psycopg,authority=authority,compose=compose,witness=witness)
        case_class.fixtures={selector:fixture}
        case_class.binding=binding
        case_class.pre_apply_defaults={key:payload["catalog_before_apply"][key] for key in ("identity","defaults")}
        payload["catalog_before_test"]=catalog(owner)
        payload["loaded_seated"]=modules(product,receipt["site"])
        case=case_class(selector);result=Result();case.run(result)
        payload["actual_deadlock_victim"]=getattr(case,"actual_deadlock_victim",None)
        payload["loaded_after"]=modules(product,receipt["site"])
        payload["contrast_observation"]=getattr(case,"contrast_observation",{})
        classification=contrast.classify(binding,result,payload["contrast_observation"])
        payload["contrast_classification"]=classification
        if classification=="setup_error": payload["disposition"]="apparatus_error"
        elif classification=="unmatched_semantic_failure": payload["disposition"]="semantic_failure"
        elif classification in ("clean_positive","deferred_backstop","targeted_negative","non_discriminating"):
            payload["disposition"]="pass"  # classification receipt; original unittest remains unchanged
        else: raise ValueError("unexpected finite contrast classification")
    except BaseException:
        payload["original_exception"]=exception_info(sys.exc_info());payload["disposition"]="apparatus_error"
    finally:
        signal.alarm(0)
        if result is not None: payload["unittest"]=result_record(result)
        for conn in reversed(conns):
            try: conn.close()
            except BaseException: cleanup.append(exception_info(sys.exc_info()))
        if work is not None:
            try:
                write(work/"case-result.json",payload);evidence_complete=True
            except BaseException:
                payload["persistence_exception"]=exception_info(sys.exc_info())
                print(json.dumps(payload,default=encode),file=sys.stderr)
        else:
            print(json.dumps(payload,default=encode),file=sys.stderr)
    if not evidence_complete: return 2
    return 0 if payload["disposition"] in ("pass","semantic_failure") and not cleanup else 2

if __name__=="__main__":
    sys.exit(main())
