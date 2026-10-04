"""Finite four-control G124 ACT1 store rehearsal; source preparation is static only.
No acquisition stage, downloader, install or old B operation is callable here.
Separate exact dispatch is required. Every case gets one fresh owned cluster.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import secrets
import signal
import subprocess
import sys
import time
import traceback
C=Path("/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923")
P=C/"exchange/session-prepared-2026-09-25"
SOURCE=P/"source/act1-store-contrasts-2026-10-04"
R=Path("/private/tmp/libration-act1-f2-20261004")  # acquisition read-only
ATTEMPT=Path("/private/tmp/libration-act1-store-contrasts-20261004-r1")
PUBLIC=P/"evidence/act1-store-contrasts-2026-10-04/attempt-r1"
DB="act1_store_20261004"
CREATOR="act1_store_creator"
PORT=55442
DISPATCH="ACT1-STORE-CONTRASTS-R1-20261004"
PY = "/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14"
FRAMEWORK = "/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/Python"
PIP = "/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/lib/python3.14/ensurepip/_bundled/pip-26.0-py3-none-any.whl"
DOCKER = "/Applications/Docker.app/Contents/Resources/bin/docker"
IMAGE = "sha256:d3e1620b530c944afa6e887d22eb899824da68e19c52024bf98f5220c88a65b2"
BASIS = "f05c1bc6be77437b03643cf3e9b7aac83a8eb36b"
NATIVE = {
    PY: [52448, "cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43"],
    FRAMEWORK: [5438400, "e5728c35bdc26dee85e45b3fb94780afc1c9f97ced6b0af64d54e4eab3422e0a"],
    PIP: [1787564, "1ab61ea65559aee4de1f1775468577d54c3e5850cf0ee1ccdef45510c9a6102a"],
    DOCKER: [42998560, "1ab15b88db480318cc18a8b9def555e21b3c6afae1543bfa28191ec9b4fc8ce0"],
}
WHEELS = [
  [
    "psycopg-3.3.4-py3-none-any.whl",
    213001,
    "b6bbc25ccf05c8fad3b061d9db2ef0909a555171b84b07f29458a447253d679a",
    "https://files.pythonhosted.org/packages/5c/e0/7b3dee031daae7743609ce3c746565d4a3ed7c2c186479eb48e34e838c64/psycopg-3.3.4-py3-none-any.whl"
  ],
  [
    "psycopg_binary-3.3.4-cp314-cp314-macosx_11_0_arm64.whl",
    4687023,
    "1fbaa292a3c8bb61b45df1ad3da1908ccee7cb889db9425e3557d9e34e2a4829",
    "https://files.pythonhosted.org/packages/92/58/5b40dbc9d839045c9dae956960e4fb6d20bcabe6c59a2aa34fc3a371913f/psycopg_binary-3.3.4-cp314-cp314-macosx_11_0_arm64.whl"
  ],
  [
    "pydantic-2.13.5-py3-none-any.whl",
    472589,
    "346a034f080da3755d8e9cb5e00e8b07de1d39e4f6e2c87d8ab7cafa0b269a73",
    "https://files.pythonhosted.org/packages/eb/47/c95ffc2009878c7aac0c5e08528022dcb885933252a88b5f170058014464/pydantic-2.13.5-py3-none-any.whl"
  ],
  [
    "pydantic_core-2.46.5-cp314-cp314-macosx_11_0_arm64.whl",
    1920497,
    "1a353f84de772f423b5ffb11d7ae352fbbef0f446f3c0b0af0f8236d7233606e",
    "https://files.pythonhosted.org/packages/ae/d5/d8a4eb6d6c7f66b91dd37c576d76e9e60fba900caf5372c17bcf949febc2/pydantic_core-2.46.5-cp314-cp314-macosx_11_0_arm64.whl"
  ],
  [
    "annotated_types-0.8.0-py3-none-any.whl",
    13427,
    "f072f4d804ea359e4eaf198b1af7a8b0943881a87f31bb764f8bf219bb9419e0",
    "https://files.pythonhosted.org/packages/99/91/8acff4f5e50511b911bbccb72b8628a49c68ce14148cd9f6431094859a90/annotated_types-0.8.0-py3-none-any.whl"
  ],
  [
    "typing_inspection-0.4.4-py3-none-any.whl",
    14750,
    "65b8397ba37ccbce054456aaccddfc91e6e3083c92824df348d96ca832f3f147",
    "https://files.pythonhosted.org/packages/67/81/4add07e5172b7ac40d8ed5ff580409a7801a4fe26d529bdd915401dabfbe/typing_inspection-0.4.4-py3-none-any.whl"
  ],
  [
    "typing_extensions-4.16.0-py3-none-any.whl",
    45571,
    "481caa481374e813c1b176ada14e97f1f67a4539ce9cfeb3f350d78d6370c2e8",
    "https://files.pythonhosted.org/packages/49/d3/b8441a820a491ddfc024b0b0cf0393375b75ea13866d9c66727e54c2fc80/typing_extensions-4.16.0-py3-none-any.whl"
  ]
]
MANIFEST = {
    "packages/spine/notify/send.py": [100466,"02b3b637afced7202cd0695abfa5a2b95429893c85129cdb56e9324e658a73ec"],
    "packages/spine/notify/dispatch.py": [62901,"429e8becb42f290dd733fad7e35c7796e843eea0604d2d38f35bc725af96e39c"],
    "packages/spine/notify/compose.py": [53354,"ddec23b8b4692840b36ee30fa03a5110fed5a8d409702ea34176da5e47dc9452"],
    "packages/spine/notify/token.py": [25480,"cdeefa6c2cd7cdaca35c34760d4a1cd2caebe65a7e74ac4d7115c8b0c19665ac"],
    "packages/spine/notify/templates.py": [31225,"2254b2e52d83541f694661bed463c4f57bded80776b21298e6a7a556c8408c05"],
    "packages/spine/notify/cascade.py": [10932,"67d2ee066a6818b1097509c287367c4150d4269a355bef5569a95306fdfab962"],
    "packages/spine/notify/locking.py": [1901,"47a1788d72d95f03f6d11b0c8384c834009e17f76dfe0aaf3c9dd1698aa42133"],
    "packages/spine/notify/freeze.py": [9932,"68c743f6f80749aa9f5b330442f932a2856c7c39acefb81940f460a3d5ee5b8e"],
    "packages/spine/notify/sms.py": [2506,"37c185aed3cbaa4fe966ee39693fcee9352749f4aeddfb319a388bab99059659"],
    "packages/spine/notify/provider.py": [1411,"0aaeadccf933ae794e6c60abb362d40ca602f18da0356982d9458ec92a56f67e"],
    "packages/spine/tenancy.py": [8226,"8a116a7e9e44466a6a98cfa536f26842429a2e69e4fc1dfc7bbcb88d94afda24"],
    "packages/spine/criteria/people.py": [68081,"2e243784c103a2cf73da08e6c7a6bdd15a6a7ac320c4cf8adaee13938a461808"],
    "packages/spine/criteria/expand.py": [27315,"f1e08c1a5be274ec6fd914bcffd8824cca8c332038c8272845181c05e893fb5b"],
    "packages/spine/reasons.py": [5974,"0ff984fe38264793bc4f9cba3f7ed12436f51ab33514a0abfda49aa7f90e411f"],
    "packages/spine/workorder/contract.py": [17950,"a28dcb03ccc14a2fccca2f6000d1bea34af3ee08b9286dea59f3acaa5fb42a41"],
    "packages/spine/pii.py": [12848,"a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e"],
    "packages/spine/statespec/model.py": [46475,"19d68bf0446b69113df4d864eb8818ba3d354d514766190ed985a4c47a3abaf0"],
    "packages/spine/understand/prompts.py": [41007,"de38ef49874c030eaa9e2b06afea13a3e9e30d39bba72d82a106d26f922a2a4e"],
    "packages/spine/understand/runs.py": [38195,"1f8f4f7a8801cc39ecd810e757a30d49d2c0b05f4e7758237876836520bc51ac"],
    "packages/spine/understand/taxonomy.py": [5412,"6e64844f65938607dd337430912f534e6f5eb882325f865472848044d08228d2"],
    "packages/spine/store/envelope.py": [10417,"ff55ac9dd6558a7230a49b770bcba06852ba469488015bc803adb26aae2e3382"],
    "packages/spine/understand/contracts.py": [21827,"679463cae233fafe3013a8b66f7c5dfb33b545f61d67289d49e3011f8d175839"],
    "packages/__init__.py": [0,"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"],
    "packages/spine/__init__.py": [0,"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"],
    "packages/spine/notify/__init__.py": [0,"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"],
    "packages/spine/criteria/__init__.py": [0,"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"],
    "packages/spine/workorder/__init__.py": [0,"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"],
    "packages/spine/statespec/__init__.py": [0,"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"],
    "packages/spine/understand/__init__.py": [0,"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"],
    "packages/spine/store/__init__.py": [0,"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"],
    "db/migrations/0001_tenants_and_rls.sql": [3540,"f98064ad0abb25928bc2f1005c67626bc7cae642564ba82d15f3b4da4c1471df"],
    "db/migrations/0002_sealed_store.sql": [12625,"784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476"],
    "db/migrations/0003_cards_and_tuple.sql": [7770,"4a46525ac69891c490b6a073c730ebfec33c416e3b21abc88b03883298df597d"],
    "db/migrations/0004_intake_and_cures.sql": [11447,"ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04"],
    "db/migrations/0005_releases.sql": [18024,"af116937959cdf5b7e2ecb6c93602f959b33caedcb6eead288047d40292f3a80"],
    "db/migrations/0006_approvals_and_projections.sql": [10667,"cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd"],
    "db/migrations/0007_retention_and_residue.sql": [11927,"3cf852bc440ea536972ea7842d81624c50473fa2755d742f747d579b10bfbf92"],
    "db/migrations/0008_intake_read_paths.sql": [5493,"e7ab9fc9f85551f4c9772e31b47c1dede8186f8ac48fda89b93100f9a8b77da0"],
    "db/migrations/0009_anchor_resolution.sql": [2904,"a4456dfa6edbc3a4c3d10fba7a8eb08ec758ab41acaea4fe9e4e045e092e6096"],
    "db/migrations/0010_overflow_channel.sql": [5382,"782076fd640ddfa1bcc3df2b619a83983ef495364a6849681b703f6b7494593b"],
    "db/migrations/0011_content_keys.sql": [5680,"abae4d1765b3be034af017958c94a7671b49dac2d988fe7aab7a2476d24fec0f"],
    "db/migrations/0012_burst_deferral.sql": [3508,"93199a753bd759885803fddeca16f7407781f603b073855081a71a8d5dbb8c6e"],
    "db/migrations/0013_triage_floor.sql": [4070,"9f4c4cf97f954af41be201affd275a1be6a335e2c94b3881641677da3933c49f"],
    "db/migrations/0014_triage_read_paths.sql": [3079,"ad486a8972902e4c6bfdb680fda1c79b1adec3f64f42c8f18942237e52d31663"],
    "db/migrations/0015_console_read_path.sql": [7495,"2d0afb6fd61bdce25c5142b5c21bb5bd0392995aba988370fa0c3b8567a61bd2"],
    "db/migrations/0016_queue_is_cards.sql": [4333,"2b032394d93069ca2837992d4b46a59e98c0ec2ca37c6956279ab0ba0153e153"],
    "db/migrations/0017_console_definer_view.sql": [6633,"39b04ef9534e6867657995df292c85710b768bd107607260801c56349ba94072"],
    "db/migrations/0018_one_triage_order.sql": [9744,"d16831f5081dca95e06a3d74d3a431ab23799b6b3f225d16bdfa2c11c5b46f93"],
    "db/migrations/0019_queue_honesty.sql": [4251,"9b45fad4a2fd2f5cb867a3e01afa37f02a36313e7ffdfb62a1bd3e9226e88360"],
    "db/migrations/0020_overflow_is_visible.sql": [2840,"404e1b843ceb844f9f0813de9dbc68404603d9f1db41e4815169fd93b68b3356"],
    "db/migrations/0021_shred_from_the_record.sql": [5810,"d09946a123862d782f3092e3c7461298a28f48eec4f7f91c44034c1f68b239e7"],
    "db/migrations/0022_no_phantom_cards.sql": [3923,"425d4d8d26edf7a7209ef4ee35cff339746a7ab6fcad493a433926b27cbf7fd3"],
    "db/migrations/0023_backlog_says_deferred.sql": [2854,"93241700819b84699ee5c2f4f5f62d1cf190cd3c71a0e89b9219b4d36120ab7c"],
    "db/migrations/0024_the_queue_filters_early.sql": [4507,"8306896c3097162eb511ba3226511afb5c0a89e03bc442ffd4106e955baae29d"],
    "db/migrations/0025_raw_is_not_understood.sql": [4849,"4e733bb36450d6baad7f183d973e81b3a52c8b69585b1c5bdc440d6f033ba51b"],
    "db/migrations/0026_declined_is_not_understood.sql": [4939,"41eba45160991b339a972dfca3d86f29b85590d88108a6ee89fef8eea892204e"],
    "db/migrations/0027_the_comment_says_four_states.sql": [2345,"2e6bbb7981d3ff6150cea67fe592eba2758e1673408ccfcd403367a59e355dcd"],
    "db/migrations/0028_the_evidence_and_its_read_time_shield.sql": [8344,"df08842370adbd4c0129e4039f779100852fbf0c8c2f7cadfb5188f61972efcb"],
    "db/migrations/0029_the_shield_learns_about_shredding.sql": [9262,"b2e6eb476566245a15ec32cf73c93aa8107208f6007108f6e35a6081116fa8ff"],
    "db/migrations/0030_the_shred_follows_the_ancestry.sql": [5550,"aeb5a3929c82d97b85b0581b45bf450914425d1a731dabe480084b9e163b1368"],
    "db/migrations/0031_the_graph_release.sql": [11411,"3bff2393282fe4c53919122be6646be7064681c6c554dfa2843c9591f5cb0732"],
    "db/migrations/0032_the_synthetic_campus_graph.sql": [10582,"ad67058ffdedc9c67c31db68bfabcb6970140676591952ee3c722f8e4952f41e"],
    "db/migrations/0033_the_quarantine_follows_the_edges.sql": [6387,"c7027e4890a918aa7e6d5a9d33bf7b375706915bfc5a43850408fdc882447b4f"],
    "db/migrations/0034_the_type_gate_survives_replica_mode.sql": [2801,"9f4ec30d7c435e37884b8ffacee77398856f9e9131e619926bb420c19a19f166"],
    "db/migrations/0035_the_ri_hardening_becomes_a_law.sql": [5623,"ed6db61ec5572fa2a04772b79223787069b664a7e19a0e334ac8e5b9b3c52fe5"],
    "db/migrations/0036_the_class_gate_the_law_actually_names.sql": [6970,"96e19269e7f879068704e23e3e24c3a7b148a74a66236f1dd6aac27da52b2ad5"],
    "db/migrations/0037_the_third_companion_and_a_real_confidence.sql": [2646,"5e5c8ffce8b9f498fafba0502f0a2a9b135b962a52b6779e133cdff1ddb38f5e"],
    "db/migrations/0038_the_queue_owes_the_implicated_chain_its_silence.sql": [10483,"3f09b1490d7938ebcd8345a3609072a4573ca69541b8a2b449cd55da3d5433b8"],
    "db/migrations/0039_in_force_means_most_recently_ratified.sql": [3201,"fd38781319641d6e068133dc7fc53ced636928abaea91806a6ab63315914d840"],
    "db/migrations/0040_the_work_order_store.sql": [5910,"5ae9afc095d9761f99d85b39ae8568169f9b69b0e4388dc8b52a0dc7246c05f2"],
    "db/migrations/0041_the_coherence_law_walked_back_in.sql": [3836,"657cef69ecb7711750b0b34d2f3d272e49b96c0f942776e01a6f6fcf42362478"],
    "db/migrations/0042_an_abandoned_draft_never_crossed.sql": [3282,"bb699048593a803f53c3dc99b7cab01543b45f9d81c7dcf73503567a8e152abe"],
    "db/migrations/0043_a_node_id_is_a_name_and_two_corrections.sql": [3830,"f81c21f57ac54a36ecb286d05756b8901f4373f9e1bcd7e50a6be10e3fcfb48a"],
    "db/migrations/0044_the_cure_recreated_its_own_defect_one_field_over.sql": [6083,"fa76f65c92a5ebeb25edde9b73ffa8c7371b3abc2e2f0b113ddb7a7f4c1227cc"],
    "db/migrations/0045_one_law_both_engines_read_the_same.sql": [6812,"38ffee5c77e746bdc3cb22d5e382e2711f6a1ad70a05786e491f95d25ee86e2a"],
    "db/migrations/0046_the_hardening_stops_naming_its_tables.sql": [6004,"277e59d24400dce5d045e09480c5f2ac4033a05a71cecb12833d94395c1db9fa"],
    "db/migrations/0047_the_hardening_stops_naming_its_schema.sql": [6099,"669fdb1db106ec2e84b78b5c63cf7518504ed6ebe6a63aa9334fa754cd6e1fa6"],
    "db/migrations/0048_the_assignment_and_the_restraint.sql": [10329,"34923afca1643bd8385dc4052f7ae88a6e6ec548912b56ba6b407ef1851aed73"],
    "db/migrations/0049_the_incumbent_and_the_person_i_left_out.sql": [10069,"d66a808e3a521c49784439143a29cfaf6cfa4e4fa3bb293179a667bdff2dd09c"],
    "db/migrations/0050_the_memberships_mirror.sql": [8782,"63956b3a676d04ed626661e506f597773389c764b91c918f390b801d2225529b"],
    "db/migrations/0051_the_map_assembled_across_relations.sql": [9075,"e13ea9d91fd86a01a631e008b27f9ee92556d5f6f01a5b931f95edca29888287"],
    "db/migrations/0052_the_expansion_law_reaches_its_reader.sql": [3471,"ef6568191b3c9ab98fe137ad3629595521bbabdcb423a4400d429d427d45e2e3"],
    "db/migrations/0053_the_replace_erased_what_0033_warned_about.sql": [1683,"dcd91b88c3483c7cc5863c8de4febe20b0bc7df3329272c109e0482ef145922c"],
    "db/migrations/0054_a_declaration_is_the_members_own.sql": [5546,"c4cc579ded444d2b7cbbdbba2ef38544e401f3653e7e4a0ef98f43ceab224431"],
    "db/migrations/0055_a_revocation_can_be_made_but_not_moved.sql": [5097,"40bf93faf65127abb7f508d99fb2925e2f8d1a4b369e8810581fc8d308a3676b"],
    "db/migrations/0056_one_live_declaration_per_thing.sql": [2020,"3e97c0536da8d59e5fd98b7f0918b60668a7c0377096e6f15158ac9e98d1c53b"],
    "db/migrations/0057_the_snapshot_says_what_it_counts.sql": [2690,"9e0c07cff6ee617ff33a2233d866cebc30647511b8e2cce43bda6d855768a218"],
    "db/migrations/0058_the_digest_binds_the_recipient_set.sql": [2454,"2a688b0dff1ea1fa630b9bc9276f9609a5abda2a284d84cb9583bca77e943e8e"],
    "db/migrations/0059_the_threshold_set_and_what_the_digest_does_not_cover.sql": [4195,"e340c11b2103b7d116f7ad27537bb7e448c31a0821a1ec5dc789988f45dbc2ad"],
    "db/migrations/0060_the_ratified_thresholds_are_named_not_denied.sql": [3944,"d97c2bb6ee14a8dff6419028d5261ee406a02e784c33da1f2ea23d4ffddb9cf2"],
    "db/migrations/0061_the_quotation_is_the_whole_row.sql": [3242,"ddd2fca170d53980473399c1d0cd722f3c9c80fcadac4e8b338c4b9bedfe40f8"],
    "db/migrations/0062_the_content_law_is_total.sql": [4347,"9080ec1ab9358d179234ea0046bbe95560140982dcabc29ce2e9ed3438e45713"],
    "db/migrations/0063_what_the_alphabet_does_and_what_it_does_not.sql": [5219,"7243f2b51660dc23560fad9bd982bc79953c644c4a71db30ca11cc316192e6ba"],
    "db/migrations/0064_one_live_token_per_authorization.sql": [2247,"97a11fc62ad84691489841bbda91df76defc36caef8b99f7191a78f66c619030"],
    "db/migrations/0065_the_token_inherits_postgres_rendering.sql": [4137,"c8dadc6f8106934042df69da0d441b60b52b96fcfbcc0bd065475121858ebd6d"],
    "db/migrations/0066_the_breaker_holds_state.sql": [2136,"47d8b6669489c9bca22de3e2e9ca8d94acb1141fd566e0b1d1bef8601550363b"],
    "db/migrations/0067_the_kill_switch_and_the_cap_are_stored.sql": [2400,"35e702c03caf47ab03729411749ed3eda07453f2f21204330c69a9c3c56a9da3"],
    "db/migrations/0068_the_switch_cannot_be_mistyped_and_the_fence_reads_it.sql": [2490,"8fd3138760f271744aac87f47674191406cde1b67cf19928af6ecef527a0d142"],
    "db/migrations/0069_the_machine_can_finally_reach_a_person.sql": [4012,"412c36d31251ce736210d897c2495126106df5491869bf8f33704365971c04e4"],
    "db/migrations/0070_one_delivery_truth_with_its_guards.sql": [6655,"7565760c2f81cb15f76c4edaa58623531ccaaa80c4e06ceece51b67138029ace"],
    "db/migrations/0071_the_whole_tuple_and_the_members_withdrawal.sql": [4297,"f2eb72859366dd8d6e89266abf692c887de8917b409b88eb1c10a8ae4c12f9e7"],
    "db/migrations/0072_the_whole_tuple_means_the_whole_tuple.sql": [4537,"7e78463570e6b0448168ed5014e879626a25c9d62bebfbca79ab52532476ec27"],
    "db/migrations/0073_the_inversion_becomes_real_and_the_page_gets_its_token.sql": [6084,"60b25ab7048f2a4b6e82313fc444bb5c62c45644212daa72424246ad3aeb8a19"],
    "db/migrations/0074_the_columns_say_only_what_a_fetch_can_prove.sql": [5321,"b684cd3f772d8c0b49a0ba33dbc2659770ac45f0e6b55847ff2a3c8f67b29a2b"],
    "db/migrations/0075_a_notice_learns_its_urgency_and_a_campus_gets_a_clock.sql": [11953,"a21b2485bc4e3350290d2d155e282ef817a1ab1e95c72e218b1e2c91470d230a"],
    "db/migrations/0076_the_rulings_become_rows.sql": [5860,"8a39780569379a003bf6926f994c491ece484bcca5b4e9fba827be3f1d2bf40b"],
    "db/migrations/0077_a_notice_can_end_and_its_held_rows_end_with_it.sql": [5131,"5d7dada3f31ab74369db1aeaffd1149ba79cd1b5a3bb6394c49c401b8347613b"],
    "db/migrations/0078_the_founders_pivot_reaches_the_intake_vocabulary.sql": [1644,"e7575282319bbe38a6cc6f9652afde95007f3923c1f0985f7e53602ff4b4e2a9"],
    "db/migrations/0079_the_refusal_gets_its_word.sql": [1641,"aeac26da01617b3a29abe0c96420c91804d3c2363d7b1c33992e9b9006b669fb"],
    "db/migrations/0080_the_model_spend_has_a_ceiling.sql": [5213,"fc6710fc7599f14e6e665da36870a73ca4dd0744d46ea7933892ee88f1f8a072"],
    "db/migrations/0081_an_endpoint_can_say_stop_before_we_know_whose_it_is.sql": [7046,"25d77f6377742a0495fa97f851f1ee091e3a68aa0189b2687c26c93369cab8bf"],
    "db/migrations/0082_two_rulings_reconcile_the_clock_and_seal_the_ceiling.sql": [1508,"45397cbb2f522bf0a017b88aaeb8222588ca205a27871ff17db37a4fe7def133"],
    "db/migrations/0083_the_gravest_switch_learns_who_and_why.sql": [31272,"bde8473d5fa44509eb6374ada59fe50738d9fcb2b77e6444d9fd343034f435b8"],
    "db/migrations/0084_the_assignment_learns_its_words.sql": [1574,"1ae59c2e0cd5aab855ae352a529f15976249a5daff9deded6d7d63c1315c2559"],
    "db/migrations/0085_the_six_send_classes_are_named.sql": [3046,"9ec6a6c8539a77d8eb070772f2dfccfdcf962a08473c1cb594f6ba130698d58d"],
    "db/migrations/0086_the_lineage_split_a_confession_is_not_an_assessment.sql": [4954,"05e3b60c5b3ed66428a44188c9afbed1137c19b463e7daffcfce110364875020"],
    "db/migrations/0087_one_sealed_correction_is_confessed_once.sql": [6120,"2b0ed902621af79af01b49fe5f8145706414ef844c4ac721bd039d6d6ae1e597"],
    "db/migrations/0088_the_one_inbound_edge_an_esp_accept_needs.sql": [5863,"ed00b5a5ae506ae8fd6ada2a90f0685b2168c529d3bc01d77339385870f218c1"],
    "db/migrations/0089_the_accept_moment_stops_moving.sql": [8931,"99d9be2b82c9b836d7d1bb6e4534b34c1125a4129050d567b334a66ef5d8fc1e"],
    "db/migrations/0090_one_store_for_one_law_the_other_is_dead.sql": [3177,"a2a5b30282091f3fc95825855be3aa7980fb15dd98cc7979ef875a55062b8db7"],
    "db/migrations/0091_the_restore_reach_slate_becomes_rows.sql": [12202,"92b2946e3e52210e7e415aaab49a8d299b5b80962be50f787b69483678937299"],
    "db/migrations/0092_the_seat_gets_a_witnessed_name.sql": [5632,"e5e1a2bb6675fcedf634bd5f62c132589b84d0b2cf7d55e99a07c8f3fafa604d"],
    "db/migrations/0093_the_tied_throws_learn_their_order.sql": [4712,"1a04fd5a3adebb817dba93fe3da5853c83f65e1fd4c802a6fdcd4da8ee214937"],
    "db/migrations/0094_the_last_inch_gets_its_word_and_its_seal.sql": [7644,"43d9b5879427f74665ef73973a86d05b0d8eda0e73e7f293c525a2ad561c0f36"],
    "db/migrations/0095_the_last_inch_gets_closed_by_a_name.sql": [8590,"7921471171f1947b82ff8c86ae9875e4c316484ecdf1e23a424aa2a99f7a3527"],
    "db/migrations/0096_the_staged_seals_learn_their_order.sql": [6958,"071184ae403391a3618c7ecb7b1970b83fa2e213c4d8b38b240fcc1c47fca157"],
    "db/migrations/0097_one_rail_item_per_notice.sql": [6981,"d9fe925c53c1ec5bdf77e452992cd00dd510d9497108010ef8bc15be42e00600"],
    "db/migrations/0098_the_heartbeat_leaves_one_honest_mark.sql": [5474,"9289227b0a9a7cc4d4a1cc52cd924109d227219a52736f346556189a7d83e0f2"],
    "db/migrations/0099_the_seat_learns_the_name_its_campus_idp_uses.sql": [6678,"13ed20ff56a1e44ed4183b9d7ef2446e4d0147eee0ddfde1ab7afb3492b85736"],
    "db/migrations/0100_the_overflow_column_learns_the_founders_sms.sql": [8508,"80db6a5a2d94f3ce2f3da871e5b5ef6bfa39d608352368cae5c1a58d4d81e5e4"],
    "db/migrations/0101_the_quarantine_learns_who_put_a_report_back.sql": [8435,"e0abea1ed745d4f62acf865638225db7758beef0102e8dae3f4cc2dce0364107"],
    "db/migrations/0102_the_re_admission_gets_its_word.sql": [10454,"f14279870a772302b65cfe4906752d28afd101bfcf964ed1cca4e4e8adcb9e58"],
    "db/migrations/0103_the_words_a_person_reads_have_a_release.sql": [27895,"8a12db0ea898d8059aa13bab4df34a3153b18ddad151460e59d2424b80d14dbe"],
    "db/migrations/0104_the_words_a_frightened_person_reads_are_his.sql": [5930,"6cad79341474312a31d582f20801d8fbf1f33a08452093a0d3b9aeb36855fe3e"],
    "db/migrations/0105_the_mind_is_routed_by_ratified_rows.sql": [11004,"420bed163c6123a26e63ea5872f777584cf45c2beba5b6271cfeb5326c965e98"],
    "db/migrations/0106_the_signed_words_cannot_move.sql": [14101,"725aeec037d580cf013f85d85db1f4b094dbdf165fd402c268d34cc729978379"],
    "db/migrations/0107_a_stated_line_must_be_visible.sql": [15981,"069ade751b0d016662decb5239cff286ba9e5b147edd734b9415c69a089d9af2"],
    "db/migrations/0108_the_seal_carries_the_model_that_answered.sql": [4039,"7c4fc29384280dcb6dcf25596a1148a9bee50ae690f62d38f1077a965a4f2da1"],
    "db/migrations/0109_a_stated_line_may_not_reverse_itself.sql": [9682,"844a806a860c1b29632060d6e07566059e4603837229290f3622e27ca10e9d25"],
    "db/migrations/0110_one_dead_letter_per_destroyed_report.sql": [5676,"74a5c599931fd9c0526759e337134b589e265a8977b4808c3dc3c7b5da9c6728"],
    "db/migrations/0111_a_node_id_is_not_a_way_to_reach_a_person.sql": [8126,"7b2fce382d871924ec41716bafc17c56968a46a8fa68df42135400eb04abf161"],
    "db/migrations/0112_the_appeal_cannot_be_removed.sql": [5089,"3a434b756727715458b13c3d7f4608e16bf65dc72b227700864d5710795d624a"],
    "db/migrations/0113_card_deadline_floors_the_queue.sql": [3881,"0f11d61c44fd566fe20220e9d57711f176d61ac80f1667cbe008fbaa9efaa718"],
    "db/migrations/0114_the_card_lands_before_the_mind_concludes.sql": [1834,"a9987467a1e98cb81c62515d84db2fcdb72afe95fa5f44142fd152f17ae4dce1"],
    "db/migrations/0115_the_clock_over_waiting.sql": [8159,"e5503b991bb50c4d968af2b9e1e9ba5e877e91865079dcae3fd7c1274f1de3d6"],
    "db/migrations/0116_the_role_that_rls_binds.sql": [4177,"fb19c3d250818312d4330a78f65c504916b5513a204bd88b5cf92d701e9aebf4"],
    "db/migrations/0117_the_meter_tells_the_truth.sql": [3672,"707b90d0cdffd4da3cc7a3b2a355f34ad254d517d5733b9f1e0dc90812490790"],
    "db/migrations/0118_the_window_hour.sql": [2037,"46a58abd846625dcbf716a48edc1c79f4d830aa92b5e73b91afb31c8173b4699"],
    "db/migrations/0119_the_campus_window.sql": [5514,"c1cbbdb450c09a3190bc47870a5eb1dfd8e78122ba9695ffa09497769276f1ea"],
    "db/migrations/0120_the_page_lane.sql": [14422,"fa5c1598f96c12876d48524dcd094d0b201a1817c0c193c96626c54922d59639"],
    "db/migrations/0121_the_high_need_arm.sql": [3160,"d1715f8abe5c3832b7b69624919a64cd728498032273150539a7327ac37ca74c"],
    "db/migrations/0122_the_assignment_grows_up.sql": [8269,"2971628e2557531e58d21a8f376342f0fcf39a04d6e0fbc7e4aec21e765541ca"],
    "db/migrations/0123_the_second_ratification_names_the_first.sql": [8252,"77784553047889640c76c321754432958084be886f53de81dc4241c418958160"],
    "db/migrations/0124_a_shreddable_home_for_ai_prose.sql": [12653,"05a476134d44a3fd93e7edf448f43ff492308dcf6f1b330dfb22c68120bf11eb"],
    "db/migrations/0125_the_return_reads_a_notices_seals_by_its_id.sql": [2051,"06b4ebe2bd4a570b3934e2991a3658744b28afda61cd9f1aac1f1f62eab05ae2"],
    "db/migrations/0126_stored_terminal_holds.sql": [9605,"1c1c301164bb6ec3d9553d6207eed4e727e2c48430d785d034a79e0be8f254f6"],
    "db/migrations/0127_governed_emergency_handoff.sql": [150006,"1820b88539a73468c0b3fdeed7ac69ce747dcb5d0b3426e3954d79db896a5828"],
    "db/migrations/0128_the_reporter_is_asked.sql": [9230,"48890f07a5a96c3112551b700680e89ff07d333d51b91bd3fa167dcf8c44338c"],
}
A_RECEIPT_PIN = [174090, "506e230a7d02dd409f4ccb461274184ac1971508644268c9b86e48abb2d72544"]
A_INTENT_PIN = [286, "2dac5df4d83cd2549044770e75938de5e2f664ecb52ec8b9bdf622d348813a2c"]
A_PRODUCER = {"operate": "01aca2bd52e482427d6061d0c52b294945c90efe9bb0350ab520802e8ef529b9",
              "case_caller": "604d75c4a9a28c60309107461ea464f8064d7b4be417eeeccf3f895930275750"}
SELECTORS=['test_m1_clean', 'test_m1_altered', 'test_m2_clean', 'test_m2_altered', 'test_m3_clean', 'test_m3_altered', 'test_m4_clean', 'test_m4_altered', 'test_m6_clean', 'test_m6_altered', 'test_m7_clean', 'test_m7_altered', 'test_g3_clean', 'test_g3_common_fault', 'test_g3_comparator']
INPUTS={'fixture': ('source/act1-store-contrasts-2026-10-04/fixture.py', 19201, '2806cbc3a24f98536edc7311346a1609151715a1ad87e43c5ec4a047c5a83fa7'), 'witness': ('witnesses/act1-store-2026-10-04/test_notification_activation_store.py', 131778, '4a59a428fc0220a5fa1df3a16a2ef16756bbaaccd0d8b48ce46367ac28a68bba'), 'sql': ('source/act1-store-2026-10-04/db/migrations/01NN_notification_activation_store.sql', 56023, '02b461c281872ed1615b1910cd2935dadbcc781afa4eee9242f1d49ab3ce1fcb'), 'authority': ('source/act1-store-2026-10-04/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'), 'init': ('source/act1-store-2026-10-04/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58'), 'product_handback': ('source/act1-store-2026-10-04/HANDOFF.md', 8872, 'd2776506f3905ccda89fb29c67ac8465cfa97d3cb1b359f36199f876872d9b7a'), 'fixture_handback': ('source/act1-store-runtime-2026-10-04/HANDOFF.md', 12668, '7e95154285ffde6807ac43c4d7f0335f7009f7ebe9f37932e7da27d02a94f3e8'), 'witness_handback': ('witnesses/act1-store-2026-10-04/HANDOFF.md', 34203, '9d78aa670ea7acb64c9539ccf9d9b08705655b1d41fe5c41183b600168451afe'), 'contract': ('investigations/CODEX-ACT1-FIRST-SLICE-CONTRACT-2026-10-04.md', 63185, '84573b35949845284d94262165865ad79e0c47cff106d4c91413463391cdb391'), 'product_door': ('doors/CODEX-ACT1-STORE-PRODUCT-INDEPENDENT-DOOR-2026-10-04.md', 13174, 'ec7909acfbc5bbe3f48a278126b173481c5d07a2db0a66e1af0d8f7e9c8cd4d4'), 'fixture_door': ('doors/CODEX-ACT1-STORE-FIXTURE-INDEPENDENT-DOOR-2026-10-04.md', 7701, '69531c2264dd5df10fd17ffaddbd1013f8c953a449dbe38058222084196cb054'), 'contrast': ('source/act1-store-contrasts-2026-10-04/contrast_witness.py', 21778, '3e3e0b3cafb5b4ffe7740a1d999d116ce352e6c1f80ae524f9884accf658af83'), 'contrast_manifest': ('source/act1-store-contrasts-2026-10-04/MANIFEST.json', 32588, 'ae7aec039904604b761b73b7fb0e5a1df8f9f0a8daa578b492aafa8754286553'), 'native_handback': ('source/act1-store-native-2026-10-04/HANDOFF.md', 21352, 'fd2faaee0e25c2f63bb4e932bfc5d3b000b33b5d4c9ff9484e2cda9fd802d232'), 'native_controller_basis': ('source/act1-store-native-2026-10-04/operate.py', 50461, 'cf1beb6f1c952c053fe6b0f25a9879f389da92030a0e2044785e2d8073f66c3b'), 'native_caller_basis': ('source/act1-store-native-2026-10-04/case_caller.py', 43101, '606c390ad74e092972b3534e5f40ad33c46a4ff9e8e11aacc788c46131046c8a'), 'fixture_basis': ('source/act1-store-runtime-2026-10-04/fixture.py', 19004, 'b92a4be6822176ad9a96f0f12ab0e76090e30116a1cf3efa1b07c630240677dd'), 'contrast_proposal': ('investigations/CODEX-ACT1-STORE-REMAINING-WITNESSES-2026-10-04.md', 27815, '48260c298f91613dd319413351c5988997eabb5c56ab16620f99c7e26d029f59'), 'contrast_proposal_door': ('doors/CODEX-ACT1-STORE-REMAINING-WITNESSES-INDEPENDENT-DOOR-2026-10-04.md', 10129, 'd5a6efb0c1408494022e121cf06b0a58679516d04586a5ef40537f89ec7b844e'), 'contrast_brief': ('briefs/CODEX-ACT1-STORE-FINITE-CONTRASTS-MAKER-2026-10-04.md', 8702, '2a3bfc0c0da6bcddd09a6815a6c7430d447f2d4b41f7eb78c2b197b1b89769a4'), 'variant_clean_sql': ['source/act1-store-contrasts-2026-10-04/variants/clean/db/migrations/01NN_notification_activation_store.sql', 56023, '02b461c281872ed1615b1910cd2935dadbcc781afa4eee9242f1d49ab3ce1fcb'], 'variant_clean_authority': ['source/act1-store-contrasts-2026-10-04/variants/clean/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'variant_clean_init': ['source/act1-store-contrasts-2026-10-04/variants/clean/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58'], 'variant_m1_guard_row_sql': ['source/act1-store-contrasts-2026-10-04/variants/m1_guard_row/db/migrations/01NN_notification_activation_store.sql', 56017, '13be5403512c2467d456c31e68d464774960462df4dd4a71c08b41f1fde6c7b1'], 'variant_m1_guard_row_authority': ['source/act1-store-contrasts-2026-10-04/variants/m1_guard_row/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'variant_m1_guard_row_init': ['source/act1-store-contrasts-2026-10-04/variants/m1_guard_row/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58'], 'variant_m2_missing_reader_exec_sql': ['source/act1-store-contrasts-2026-10-04/variants/m2_missing_reader_exec/db/migrations/01NN_notification_activation_store.sql', 55971, 'cc3e03324ed0e0e1df50e41323aa4a6d8b70fb658f2a0877bb5bfa3c6c268e1b'], 'variant_m2_missing_reader_exec_authority': ['source/act1-store-contrasts-2026-10-04/variants/m2_missing_reader_exec/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'variant_m2_missing_reader_exec_init': ['source/act1-store-contrasts-2026-10-04/variants/m2_missing_reader_exec/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58'], 'variant_m3_schema_defaults_sql': ['source/act1-store-contrasts-2026-10-04/variants/m3_schema_defaults/db/migrations/01NN_notification_activation_store.sql', 56044, '9df69112c45c28f20d2833e4f588750c3327dd2231c7797a1d0d45a57e2bc2f3'], 'variant_m3_schema_defaults_authority': ['source/act1-store-contrasts-2026-10-04/variants/m3_schema_defaults/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'variant_m3_schema_defaults_init': ['source/act1-store-contrasts-2026-10-04/variants/m3_schema_defaults/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58'], 'variant_m4_without_expiry_sql': ['source/act1-store-contrasts-2026-10-04/variants/m4_without_expiry/db/migrations/01NN_notification_activation_store.sql', 56016, '583b64d1c789a82bbdabcc1cb6f2dce65525541b19162ee261a7fa43f026b3a9'], 'variant_m4_without_expiry_authority': ['source/act1-store-contrasts-2026-10-04/variants/m4_without_expiry/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'variant_m4_without_expiry_init': ['source/act1-store-contrasts-2026-10-04/variants/m4_without_expiry/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58'], 'variant_m6_replay_no_compare_sql': ['source/act1-store-contrasts-2026-10-04/variants/m6_replay_no_compare/db/migrations/01NN_notification_activation_store.sql', 56023, '02b461c281872ed1615b1910cd2935dadbcc781afa4eee9242f1d49ab3ce1fcb'], 'variant_m6_replay_no_compare_authority': ['source/act1-store-contrasts-2026-10-04/variants/m6_replay_no_compare/packages/spine/activation/authority.py', 16792, '78ca5387a247223d775f2f3ae0685afc28561e4a17b51b85abaf41f83b4fa099'], 'variant_m6_replay_no_compare_init': ['source/act1-store-contrasts-2026-10-04/variants/m6_replay_no_compare/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58'], 'variant_m7_transaction_clock_sql': ['source/act1-store-contrasts-2026-10-04/variants/m7_transaction_clock/db/migrations/01NN_notification_activation_store.sql', 56029, '31358348bf85e3290dcda9a278ee5ad2f080420e16d8ba835042328ab013efa3'], 'variant_m7_transaction_clock_authority': ['source/act1-store-contrasts-2026-10-04/variants/m7_transaction_clock/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'variant_m7_transaction_clock_init': ['source/act1-store-contrasts-2026-10-04/variants/m7_transaction_clock/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58'], 'variant_g3_common_fault_sql': ['source/act1-store-contrasts-2026-10-04/variants/g3_common_fault/db/migrations/01NN_notification_activation_store.sql', 55751, 'fbe224862e11d00700fa1206cdce4d2e38bd610433b388d87ae33c9a91e6b66b'], 'variant_g3_common_fault_authority': ['source/act1-store-contrasts-2026-10-04/variants/g3_common_fault/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'variant_g3_common_fault_init': ['source/act1-store-contrasts-2026-10-04/variants/g3_common_fault/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58'], 'variant_g3_comparator_sql': ['source/act1-store-contrasts-2026-10-04/variants/g3_comparator/db/migrations/01NN_notification_activation_store.sql', 54677, '8e91a5c29b4be5db6d00cce35fe6bde3a981e076487dac215e920e6c2ff08d90'], 'variant_g3_comparator_authority': ['source/act1-store-contrasts-2026-10-04/variants/g3_comparator/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'variant_g3_comparator_init': ['source/act1-store-contrasts-2026-10-04/variants/g3_comparator/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}
CALLER_PIN=[61279, 'b15a2714a5d34cf73620b7026858f40b40796b8c7272461198f818fa4ecc17ac']

WORK=ATTEMPT
END=0.0
OP_END=0.0
CLEANING=False
CHILDREN=[]
PASSWORDS=[]
COMMANDS=[]
CLEANUP_ERRORS=[]
SEQ=0
NAME=None
CASES=[{'selector': 'test_m1_clean', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'clean', 'contrast': 'M1', 'expectation': 'clean_positive'}, {'selector': 'test_m1_altered', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'm1_guard_row', 'contrast': 'M1', 'expectation': 'targeted_negative'}, {'selector': 'test_m2_clean', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'clean', 'contrast': 'M2', 'expectation': 'clean_positive'}, {'selector': 'test_m2_altered', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'm2_missing_reader_exec', 'contrast': 'M2', 'expectation': 'targeted_negative'}, {'selector': 'test_m3_clean', 'fixture_selector': 'test_helper_acl_closure_and_actual_creator_future_objects', 'variant': 'clean', 'contrast': 'M3', 'expectation': 'clean_positive'}, {'selector': 'test_m3_altered', 'fixture_selector': 'test_helper_acl_closure_and_actual_creator_future_objects', 'variant': 'm3_schema_defaults', 'contrast': 'M3', 'expectation': 'conditional_negative'}, {'selector': 'test_m4_clean', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'clean', 'contrast': 'M4', 'expectation': 'clean_positive'}, {'selector': 'test_m4_altered', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'm4_without_expiry', 'contrast': 'M4', 'expectation': 'targeted_negative'}, {'selector': 'test_m6_clean', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'clean', 'contrast': 'M6', 'expectation': 'clean_positive'}, {'selector': 'test_m6_altered', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'm6_replay_no_compare', 'contrast': 'M6', 'expectation': 'targeted_negative'}, {'selector': 'test_m7_clean', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'clean', 'contrast': 'M7', 'expectation': 'clean_positive'}, {'selector': 'test_m7_altered', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'm7_transaction_clock', 'contrast': 'M7', 'expectation': 'targeted_negative'}, {'selector': 'test_g3_clean', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'clean', 'contrast': 'G3', 'expectation': 'clean_positive'}, {'selector': 'test_g3_common_fault', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'g3_common_fault', 'contrast': 'G3', 'expectation': 'deferred_backstop'}, {'selector': 'test_g3_comparator', 'fixture_selector': 'test_positive_chain_and_actual_reader_role', 'variant': 'g3_comparator', 'contrast': 'G3', 'expectation': 'targeted_negative'}]
VARIANTS={'clean': {'sql': ['source/act1-store-contrasts-2026-10-04/variants/clean/db/migrations/01NN_notification_activation_store.sql', 56023, '02b461c281872ed1615b1910cd2935dadbcc781afa4eee9242f1d49ab3ce1fcb'], 'authority': ['source/act1-store-contrasts-2026-10-04/variants/clean/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['source/act1-store-contrasts-2026-10-04/variants/clean/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'm1_guard_row': {'sql': ['source/act1-store-contrasts-2026-10-04/variants/m1_guard_row/db/migrations/01NN_notification_activation_store.sql', 56017, '13be5403512c2467d456c31e68d464774960462df4dd4a71c08b41f1fde6c7b1'], 'authority': ['source/act1-store-contrasts-2026-10-04/variants/m1_guard_row/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['source/act1-store-contrasts-2026-10-04/variants/m1_guard_row/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'm2_missing_reader_exec': {'sql': ['source/act1-store-contrasts-2026-10-04/variants/m2_missing_reader_exec/db/migrations/01NN_notification_activation_store.sql', 55971, 'cc3e03324ed0e0e1df50e41323aa4a6d8b70fb658f2a0877bb5bfa3c6c268e1b'], 'authority': ['source/act1-store-contrasts-2026-10-04/variants/m2_missing_reader_exec/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['source/act1-store-contrasts-2026-10-04/variants/m2_missing_reader_exec/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'm3_schema_defaults': {'sql': ['source/act1-store-contrasts-2026-10-04/variants/m3_schema_defaults/db/migrations/01NN_notification_activation_store.sql', 56044, '9df69112c45c28f20d2833e4f588750c3327dd2231c7797a1d0d45a57e2bc2f3'], 'authority': ['source/act1-store-contrasts-2026-10-04/variants/m3_schema_defaults/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['source/act1-store-contrasts-2026-10-04/variants/m3_schema_defaults/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'm4_without_expiry': {'sql': ['source/act1-store-contrasts-2026-10-04/variants/m4_without_expiry/db/migrations/01NN_notification_activation_store.sql', 56016, '583b64d1c789a82bbdabcc1cb6f2dce65525541b19162ee261a7fa43f026b3a9'], 'authority': ['source/act1-store-contrasts-2026-10-04/variants/m4_without_expiry/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['source/act1-store-contrasts-2026-10-04/variants/m4_without_expiry/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'm6_replay_no_compare': {'sql': ['source/act1-store-contrasts-2026-10-04/variants/m6_replay_no_compare/db/migrations/01NN_notification_activation_store.sql', 56023, '02b461c281872ed1615b1910cd2935dadbcc781afa4eee9242f1d49ab3ce1fcb'], 'authority': ['source/act1-store-contrasts-2026-10-04/variants/m6_replay_no_compare/packages/spine/activation/authority.py', 16792, '78ca5387a247223d775f2f3ae0685afc28561e4a17b51b85abaf41f83b4fa099'], 'init': ['source/act1-store-contrasts-2026-10-04/variants/m6_replay_no_compare/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'm7_transaction_clock': {'sql': ['source/act1-store-contrasts-2026-10-04/variants/m7_transaction_clock/db/migrations/01NN_notification_activation_store.sql', 56029, '31358348bf85e3290dcda9a278ee5ad2f080420e16d8ba835042328ab013efa3'], 'authority': ['source/act1-store-contrasts-2026-10-04/variants/m7_transaction_clock/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['source/act1-store-contrasts-2026-10-04/variants/m7_transaction_clock/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'g3_common_fault': {'sql': ['source/act1-store-contrasts-2026-10-04/variants/g3_common_fault/db/migrations/01NN_notification_activation_store.sql', 55751, 'fbe224862e11d00700fa1206cdce4d2e38bd610433b388d87ae33c9a91e6b66b'], 'authority': ['source/act1-store-contrasts-2026-10-04/variants/g3_common_fault/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['source/act1-store-contrasts-2026-10-04/variants/g3_common_fault/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}, 'g3_comparator': {'sql': ['source/act1-store-contrasts-2026-10-04/variants/g3_comparator/db/migrations/01NN_notification_activation_store.sql', 54677, '8e91a5c29b4be5db6d00cce35fe6bde3a981e076487dac215e920e6c2ff08d90'], 'authority': ['source/act1-store-contrasts-2026-10-04/variants/g3_comparator/packages/spine/activation/authority.py', 16942, '150ba9b0dee1547a5d501438b4f09f6466f9554e2839c8047c1e4e9b104019f2'], 'init': ['source/act1-store-contrasts-2026-10-04/variants/g3_comparator/packages/spine/activation/__init__.py', 81, 'b2ae040e6749c8bcecd189cd79b2165992db4b82b718a9abb9508404379c3a58']}}

def sha(b):
    return hashlib.sha256(b).hexdigest()

def checked(path, pin):
    b = Path(path).read_bytes()
    if [len(b), sha(b)] != pin:
        raise ValueError("identity mismatch: " + str(path))
    return b

def save(name, value, exclusive=False):
    remaining(1)
    p = WORK / name
    b = (json.dumps(value, indent=2) + "\n").encode()
    if exclusive:
        with p.open("xb") as f:
            f.write(b)
            f.flush()
            os.fsync(f.fileno())
    else:
        temp = p.with_suffix(p.suffix + ".new")
        with temp.open("wb") as f:
            f.write(b)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp, p)

def redacted(value):
    if isinstance(value, str):
        for secret in PASSWORDS:
            value = value.replace(secret, "[credential removed]")
        return value
    if isinstance(value, list):
        return [redacted(v) for v in value]
    if isinstance(value, dict):
        return {k: redacted(v) for k, v in value.items() if k not in
                ("fixture_password", "app_password", "password", "POSTGRES_PASSWORD")}
    return value

def interrupted(signum, frame):
    if CLEANING:
        CLEANUP_ERRORS.append({"type": "cleanup_interruption", "signal": signum})
        if signum == signal.SIGALRM:
            raise TimeoutError("retirement/publication deadline reached")
    else:
        raise TimeoutError("operation deadline or interruption")

def remaining(limit):
    left = END - time.monotonic()
    if left <= 0:
        raise TimeoutError("operation deadline reached")
    return min(limit, left)

def terminate(proc):
    errors = []
    if proc.poll() is None:
        try:
            os.killpg(proc.pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        except BaseException as exc:
            errors.append(problem(exc))
        try:
            proc.wait(timeout=2)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            except BaseException as exc:
                errors.append(problem(exc))
            try:
                proc.wait(timeout=2)
            except BaseException as exc:
                errors.append(problem(exc))
    return errors

def command(argv, limit=30, data=None, extra_env=None, allowed_failure=False):
    global SEQ
    SEQ += 1
    env = {"PATH": "/usr/bin:/bin", "LC_ALL": "C", "PIP_CONFIG_FILE": "/dev/null"}
    env.update(extra_env or {})
    outpath, errpath = WORK / f"raw-{SEQ}.stdout", WORK / f"raw-{SEQ}.stderr"
    proc = None
    try:
        with outpath.open("xb") as out, errpath.open("xb") as err:
            proc = subprocess.Popen(argv, stdin=subprocess.PIPE, stdout=out, stderr=err,
                                    env=env, cwd=WORK, start_new_session=True)
            CHILDREN.append(proc)
            try:
                proc.communicate(input=data, timeout=remaining(limit))
            except BaseException:
                CLEANUP_ERRORS.extend(terminate(proc))
                raise
        if outpath.stat().st_size > 1048576 or errpath.stat().st_size > 1048576:
            raise ValueError("command output exceeds bounded capture")
        stdout, stderr = outpath.read_bytes(), errpath.read_bytes()
        COMMANDS.append({"sequence": SEQ, "returncode": proc.returncode,
                         "stdout_sha256": sha(stdout), "stderr_sha256": sha(stderr)})
        if proc.returncode and not allowed_failure:
            raise RuntimeError("command failed: " + redacted(stderr.decode(errors="replace")[:4000]))
        return proc.returncode, stdout, stderr
    finally:
        if proc is not None:
            CLEANUP_ERRORS.extend(terminate(proc))

def docker(args, **kw):
    return command([DOCKER, "--config", str(WORK / "docker-config"),
                    "--host", "unix:///var/run/docker.sock", *args], **kw)

def site_identity():
    base = R / "venv/lib/python3.14/site-packages"
    rows, total = [], 0
    for p in sorted(base.rglob("*")):
        if p.is_symlink():
            raise ValueError("site contains symlink")
        if p.is_file():
            b = p.read_bytes()
            total += len(b)
            if len(rows) >= 10000 or total > 200000000:
                raise ValueError("site exceeds exact operation bounds")
            rows.append([str(p.relative_to(base)), len(b), sha(b)])
    if not rows:
        raise ValueError("empty acquired site")
    return rows

def inspect(name):
    fmt = '{{json .Id}} {{json .Image}} {{json .Config.Labels}}'
    rc, out, err = docker(["container", "inspect", name, "--format", fmt],
                         limit=5, allowed_failure=True)
    if rc:
        if b"No such" in err:
            return None
        raise RuntimeError("exact-name inspect failed: " + redacted(err.decode(errors="replace")))
    # Three JSON values, without reading container environment or credentials.
    decoder, values, rest = json.JSONDecoder(), [], out.decode().strip()
    for _ in range(3):
        value, offset = decoder.raw_decode(rest)
        values.append(value)
        rest = rest[offset:].lstrip()
    if rest:
        raise ValueError("container inspect shape mismatch")
    return values

def owned(info, nonce):
    return bool(info and info[1] == IMAGE and len(info[0]) == 64
                and all(c in "0123456789abcdef" for c in info[0])
                and (info[2] or {}).get("libration.act1.owner") == "act1-store-20261004"
                and (info[2] or {}).get("libration.act1.intent") == nonce)

def psql(cid, sql, limit=30):
    return docker(["exec", "-i", cid, "psql", "-X", "-v", "ON_ERROR_STOP=1",
                   "-U", CREATOR, "-d", DB, "-A", "-t", "-q"],
                  data=sql, limit=limit)

def problem(exc):
    tb=exc.__traceback__;frames=[]
    while tb:
        frames.append({"file":tb.tb_frame.f_code.co_filename,"function":tb.tb_frame.f_code.co_name,"line":tb.tb_lineno})
        tb=tb.tb_next
    return {"module":type(exc).__module__,"type":type(exc).__qualname__,"message":str(exc),"frames":frames,
            "traceback":"".join(traceback.format_exception(type(exc),exc,exc.__traceback__))}

def source_identity():
    return {"operate":sha(Path(__file__).read_bytes()),"case_caller":sha(checked(SOURCE/"case_caller.py",CALLER_PIN))}

def acquisition_identity():
    receipt=json.loads(checked(R/"acquired.json",A_RECEIPT_PIN))
    intent=json.loads(checked(R/"acquisition-intent.json",A_INTENT_PIN))
    if (receipt.get("complete") is not True or receipt.get("stage")!="A"
        or receipt["source"]!=A_PRODUCER or intent["stage"]!="A" or intent["source"]!=A_PRODUCER
        or receipt["intent_sha256"]!=A_INTENT_PIN[1]
        or receipt["native"]!={p:NATIVE[p] for p in (PY,FRAMEWORK,PIP)}
        or receipt["wheels"]!=[[x[0],x[1],x[2]] for x in WHEELS]
        or receipt["site"]!=site_identity()):
        raise ValueError("original acquisition/installed-file receipt mismatch")
    for path,pin in NATIVE.items(): checked(path,pin)
    for name,size,digest,url in WHEELS: checked(R/"wheels"/name,[size,digest])
    return {"receipt":A_RECEIPT_PIN,"intent":A_INTENT_PIN,"producer":A_PRODUCER,"native":NATIVE,
            "wheels":[[x[0],x[1],x[2]] for x in WHEELS],"installed_file_count":len(receipt["site"])}

def basis():
    rc,out,err=command(["/usr/bin/git","-C",str(C),"rev-parse","origin/main"],limit=10)
    if out.decode().strip()!=BASIS: raise ValueError("origin/main moved from frozen basis")

def materialize(binding):
    basis()
    product=WORK/"product";product.mkdir()
    migrations=WORK/"migrations";migrations.mkdir()
    applied={};modules={}
    for path,pin in MANIFEST.items():
        rc,b,err=command(["/usr/bin/git","-C",str(C),"show","origin/main:"+path],limit=10)
        if [len(b),sha(b)]!=pin: raise ValueError("incumbent source mismatch: "+path)
        if path.startswith("db/migrations/"):
            literal=b"'(computed by the apply harness at apply time)'"
            if b.count(literal)!=1: raise ValueError("ledger literal cardinality changed")
            sql=b.replace(literal,("'"+pin[1]+"'").encode())
            (migrations/Path(path).name).write_bytes(sql)
            applied[path]={"input_sha256":pin[1],"applied_sha256":sha(sql)}
        else:
            target=product/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
            modules[path]=pin
    basis()
    for label,path in (("sql","db/migrations/01NN_notification_activation_store.sql"),
        ("authority","packages/spine/activation/authority.py"),("init","packages/spine/activation/__init__.py")):
        origin,n,h=VARIANTS[binding["variant"]][label];b=checked(P/origin,[n,h])
        target=product/path;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
        if label!="sql": modules[path]=[n,h]
    result={"basis":BASIS,"incumbent":MANIFEST,"modules":modules,"migrations":applied,
            "overlays":VARIANTS[binding["variant"]],"binding":binding}
    save("materialized.json",result,exclusive=True)
    return result

def ensure_owned(cid,nonce):
    info=inspect(cid)
    if not owned(info,nonce) or info[0]!=cid: raise ValueError("CID/image/nonce ownership changed")
    return info

def retire(cid,nonce,attempted,restore_roles):
    global END,CLEANING
    CLEANING=True;END=time.monotonic()+75;signal.alarm(75)
    r={"ownership":"unestablished","retired":False,"errors":CLEANUP_ERRORS}
    for child in CHILDREN:
        try: CLEANUP_ERRORS.extend(terminate(child))
        except BaseException as exc: CLEANUP_ERRORS.append(problem(exc))
    if cid is None and attempted:
        try:
            info=inspect(NAME)
            if owned(info,nonce): cid=info[0];r["ownership"]="proved_recovery_for_retirement_only"
            elif info is None: r["ownership"]="uncertain_create"
            else: r["ownership"]="mismatched"
        except BaseException as exc: CLEANUP_ERRORS.append(problem(exc))
    if cid:
        r["cid"]=cid
        try:
            ensure_owned(cid,nonce)
            if r["ownership"]=="unestablished": r["ownership"]="proved"
            if restore_roles:
                sql=b"DO $owned$ BEGIN IF EXISTS(SELECT 1 FROM pg_roles WHERE rolname='spine_app') THEN ALTER ROLE spine_app NOLOGIN; END IF; IF EXISTS(SELECT 1 FROM pg_roles WHERE rolname='spine_activation_registrar') THEN ALTER ROLE spine_activation_registrar NOLOGIN; END IF; END $owned$; SELECT rolname||'|'||CASE WHEN rolcanlogin THEN 't' ELSE 'f' END FROM pg_roles WHERE rolname IN ('spine_app','spine_activation_registrar') ORDER BY rolname;"
                rc,out,err=psql(cid,sql,limit=10);actual=out.decode().splitlines()
                r["nologin_actual"]=actual
                r["absent_runtime_roles"]=sorted({"spine_app","spine_activation_registrar"}-{line.split("|")[0] for line in actual})
                if any(not line.endswith("|f") for line in actual): raise ValueError("existing runtime role not restored NOLOGIN")
                r["nologin_restored_for_all_existing_roles"]=True
        except BaseException as exc: CLEANUP_ERRORS.append(problem(exc))
        for args in (["stop","--time","5",cid],["rm","-v",cid]):
            try:
                ensure_owned(cid,nonce);docker(args,limit=12)
                r["stopped" if args[0]=="stop" else "removed"]=True
            except BaseException as exc: CLEANUP_ERRORS.append(problem(exc))
        if r.get("removed"):
            try:
                if inspect(NAME) is not None: raise ValueError("container remains after owned removal")
                r["retired"]=True
            except BaseException as exc: CLEANUP_ERRORS.append(problem(exc))
    if attempted and not r["retired"] and not CLEANUP_ERRORS:
        CLEANUP_ERRORS.append({"type":"incomplete_retirement","message":"create outcome not proved absent"})
    return r

def captured_files():
    return [{"name":f.name,"bytes":f.stat().st_size,"sha256":sha(f.read_bytes())}
            for f in sorted(WORK.glob("raw-*")) if f.is_file()]

def read_child(ordinal,selector,nonce):
    target=WORK/"case-result.json"
    if not target.is_file() or target.stat().st_size>1048576: raise ValueError("missing/oversized complete child evidence")
    b=target.read_bytes();value=json.loads(b)
    if (value.get("ordinal"),value.get("selector"),value.get("nonce"))!=(ordinal,selector,nonce):
        raise ValueError("child evidence identity mismatch")
    return value,[len(b),sha(b)]

def run_case(ordinal,selector,binding):
    global WORK,SEQ,COMMANDS,CHILDREN,CLEANUP_ERRORS,CLEANING,END,NAME
    WORK=ATTEMPT/f"case-{ordinal:02d}";WORK.mkdir(mode=0o700)
    SEQ=0;COMMANDS=[];CHILDREN=[];CLEANUP_ERRORS=[];CLEANING=False
    END=min(OP_END,time.monotonic()+300);signal.alarm(max(1,int(END-time.monotonic())))
    NAME=f"act1-store-20261004-{ordinal:02d}";nonce=secrets.token_hex(32)
    cid=None;attempted=False;restore_roles=False
    r={"ordinal":ordinal,"selector":selector,"binding":binding,"name":NAME,"nonce":nonce,
       "disposition":"apparatus_error","commands":COMMANDS}
    try:
        save("case-intent.json",{"ordinal":ordinal,"selector":selector,"nonce":nonce,"name":NAME,
             "binding":binding,"image":IMAGE,"endpoint":["127.0.0.1",PORT],"database":DB,"creator":CREATOR},exclusive=True)
        materialized=materialize(binding);r["materialized"]=materialized
        r["materialization_commands"]=list(COMMANDS)
        (WORK/"docker-config").mkdir(mode=0o700)
        if inspect(NAME) is not None: raise ValueError("preexisting exact container name collision")
        rc,out,err=docker(["image","inspect",IMAGE,"--format","{{json .Id}}"],limit=10)
        if json.loads(out)!=IMAGE: raise ValueError("immutable cached image mismatch")
        credentials=[secrets.token_hex(32) for _ in range(3)];PASSWORDS.extend(credentials)
        attempted=True
        try:
            rc,out,err=docker(["create","--pull","never","--restart","no","--name",NAME,
                "--label","libration.act1.owner=act1-store-20261004","--label","libration.act1.intent="+nonce,
                "--publish","127.0.0.1:55442:5432","--tmpfs","/var/lib/postgresql:rw,nosuid,nodev,size=536870912",
                "--env","POSTGRES_USER="+CREATOR,"--env","POSTGRES_DB="+DB,
                "--env","POSTGRES_HOST_AUTH_METHOD=scram-sha-256",
                "--env","POSTGRES_INITDB_ARGS=--auth-host=scram-sha-256 --auth-local=trust",
                "--env","POSTGRES_PASSWORD",IMAGE,"postgres","-c","statement_timeout=15000","-c","lock_timeout=5000",
                "-c","idle_in_transaction_session_timeout=15000","-c","deadlock_timeout=1000"],
                limit=30,extra_env={"POSTGRES_PASSWORD":credentials[0]})
            candidate=out.decode().strip();info=inspect(NAME)
            if not owned(info,nonce) or info[0]!=candidate: raise ValueError("created CID mismatch")
            cid=candidate
        except BaseException as exc:
            r["create_exception"]=problem(exc)
            recovery_end=min(END,time.monotonic()+20)
            while cid is None and time.monotonic()<recovery_end:
                info=inspect(NAME)
                if info is not None:
                    if not owned(info,nonce): raise ValueError("uncertain create ownership mismatch")
                    cid=info[0];break
                time.sleep(min(1,max(0,recovery_end-time.monotonic())))
            raise RuntimeError("uncertain/failed create; recovered owned CID is retirement-only")
        save("cid.json",{"cid":cid,"nonce":nonce,"image":IMAGE},exclusive=True)
        ensure_owned(cid,nonce);docker(["start",cid],limit=30)
        ready_end=min(END,time.monotonic()+60);ready=False
        while time.monotonic()<ready_end:
            rc,out,err=docker(["exec",cid,"pg_isready","-h","127.0.0.1","-p","5432","-U",CREATOR,"-d",DB],limit=5,allowed_failure=True)
            if rc==0: ready=True;break
            time.sleep(1)
        if not ready: raise TimeoutError("owned readiness deadline")
        for path in sorted(materialized["migrations"]):
            psql(cid,(WORK/"migrations"/Path(path).name).read_bytes(),limit=30)
        rc,out,err=psql(cid,b"SELECT version||'|'||file_sha256 FROM spine.schema_migrations ORDER BY version;")
        ledger={}
        for line in out.decode().splitlines():
            key,value=line.split("|")
            if key in ledger: raise ValueError("duplicate actual ledger row")
            ledger[key]=value
        expected={Path(path).name[:4]:pin[1] for path,pin in MANIFEST.items() if path.startswith("db/")}
        r["incumbent_ledger"]=ledger
        if len(ledger)!=128 or ledger!=expected: raise ValueError("actual 128-row ledger mismatch")
        rc,out,err=psql(cid,b"SELECT version(); SELECT extname||'|'||extversion FROM pg_extension WHERE extname='pgcrypto';")
        r["server_and_pgcrypto"]=out.decode().splitlines()
        if not any(line.startswith("pgcrypto|") for line in r["server_and_pgcrypto"]): raise ValueError("pgcrypto missing")
        rc,out,err=docker(["exec",cid,"psql","--version"],limit=5);r["psql_version"]=out.decode().strip()
        (WORK/"case_caller.py").write_bytes(checked(SOURCE/"case_caller.py",CALLER_PIN))
        restore_roles=True  # before any child apply/seating, including uncertain child return
        inp={"ordinal":ordinal,"selector":selector,"nonce":nonce,"dispatch":DISPATCH,"host":"127.0.0.1",
             "port":PORT,"database":DB,"creator":CREATOR,"creator_password":credentials[0],
             "app_password":credentials[1],"registrar_password":credentials[2]}
        rc,out,err=command([str(R/"venv/bin/python3"),"-I","-S","-B",str(WORK/"case_caller.py")],
            limit=240,data=json.dumps(inp).encode(),extra_env={"PSYCOPG_IMPL":"binary",
            "SPINE_PAGE_BASE_URL":"https://notice.example.edu","TZ":"UTC"},allowed_failure=True)
        r["child_returncode"]=rc;r["child_stdout"]=out.decode(errors="replace");r["child_stderr"]=err.decode(errors="replace")
        value,pin=read_child(ordinal,selector,nonce);r["child_result"]=value;r["child_result_identity"]=pin
        if rc!=0 or value.get("disposition") not in ("pass","semantic_failure") or value.get("cleanup_errors"):
            raise ValueError("child apparatus failure or incomplete close")
        if value.get("binding")!=binding or value.get("selected_source")!=VARIANTS[binding["variant"]]:
            raise ValueError("child actual finite binding/source receipt mismatch")
        r["contrast_classification"]=value.get("contrast_classification")
        if value["disposition"]=="pass" and r["contrast_classification"] not in (
                "clean_positive","deferred_backstop","targeted_negative","non_discriminating"):
            raise ValueError("unqualified finite classification receipt")
        r["disposition"]=value["disposition"]
    except BaseException as exc:
        r["original_exception"]=problem(exc)
    finally:
        try: r["retirement"]=retire(cid,nonce,attempted,restore_roles)
        except BaseException as exc:
            r["retirement_exception"]=problem(exc);CLEANUP_ERRORS.append(problem(exc))
        # An interrupted child may have written its original partial result while
        # being reaped. Retain it separately; timeout never becomes a success.
        if "child_result" not in r and (WORK/"case-result.json").exists():
            try:
                value,pin=read_child(ordinal,selector,nonce);r["late_child_result"]=value;r["late_child_result_identity"]=pin
            except BaseException as exc: r["late_child_read_exception"]=problem(exc)
        r["cleanup_errors"]=list(CLEANUP_ERRORS)
        r["effective_disposition"]="apparatus_error" if CLEANUP_ERRORS or (attempted and not r.get("retirement",{}).get("retired")) else r["disposition"]
        try:
            r["captures"]=captured_files();save("operation-result.json",r,exclusive=True)
        except BaseException as exc:
            r["persistence_exception"]=problem(exc);r["effective_disposition"]="apparatus_error"
        CLEANING=False;END=OP_END;signal.alarm(max(1,int(max(0,END-time.monotonic()))))
    return r

def run():
    global WORK,END,CLEANING
    r={"scope":"fixture-only-store-finite-contrasts-15","overall":"apparatus_error","cases":[],"unrun":list(SELECTORS)}
    attempt_owned=False
    try:
        r["acquisition"]=acquisition_identity()
        for label,(path,n,h) in INPUTS.items(): checked(P/path,[n,h])
        packet=json.loads(checked(P/INPUTS["contrast_manifest"][0],INPUTS["contrast_manifest"][1:]))
        if packet["matrix"]!=CASES or packet["variants"]!=VARIANTS:
            raise ValueError("exact frozen contrast matrix/source pins mismatch")
        r["matrix"]=CASES;r["variants"]=VARIANTS
        r["inputs"]=INPUTS;r["controller"]=source_identity()
        if PUBLIC.exists(): raise ValueError("public evidence destination collision")
        ATTEMPT.mkdir(mode=0o700);attempt_owned=True;WORK=ATTEMPT
        save("operation-intent.json",{"dispatch":DISPATCH,"controller":r["controller"],"inputs":INPUTS,
            "selectors":SELECTORS,"basis":BASIS,"attempt":str(ATTEMPT),"public":str(PUBLIC)},exclusive=True)
        for ordinal,selector in enumerate(SELECTORS,1):
            remaining(1);case=run_case(ordinal,selector,CASES[ordinal-1])
            r["cases"].append(case);r["unrun"]=SELECTORS[ordinal:]
            if case["effective_disposition"]!="pass": break
        dispositions=[case["effective_disposition"] for case in r["cases"]]
        r["classifications"]={case["selector"]:case.get("contrast_classification","setup_error") for case in r["cases"]}
        r["non_discriminating"]=[name for name,value in r["classifications"].items() if value=="non_discriminating"]
        r["targeted_negatives"]=[name for name,value in r["classifications"].items() if value=="targeted_negative"]
        if len(dispositions)==15 and not r["unrun"] and all(v=="pass" for v in dispositions):
            r["overall"]="all_15_classified"
        elif dispositions and dispositions[-1]=="semantic_failure":
            r["overall"]="positive_control_failed" if CASES[len(dispositions)-1]["expectation"]=="clean_positive" else "unmatched_semantic_failure"
    except BaseException as exc:
        r["original_exception"]=problem(exc)
    finally:
        CLEANING=True;END=time.monotonic()+75;signal.alarm(75)
        if attempt_owned:
            WORK=ATTEMPT
            try: save("RESULT.private.json",r,exclusive=True)
            except BaseException as exc:
                r["private_persistence_exception"]=problem(exc);r["overall"]="apparatus_error"
            try:
                PUBLIC.mkdir(mode=0o700,parents=True)
                with (PUBLIC/"RESULT.json").open("x") as f:
                    json.dump(redacted(r),f,indent=2);f.write("\n");f.flush();os.fsync(f.fileno())
                r["public_complete"]=True
            except BaseException as exc:
                r["publication_exception"]=problem(exc);r["overall"]="apparatus_error"
                try: save("publication-failure.json",r,exclusive=True)
                except BaseException as last:
                    print(json.dumps(redacted({"publication_failure":problem(exc),"persistence_failure":problem(last)})),file=sys.stderr)
        signal.alarm(0)
    return r

def main():
    global END,OP_END
    ap=argparse.ArgumentParser();ap.add_argument("--dispatch",required=True);args=ap.parse_args()
    if args.dispatch!=DISPATCH: ap.error("separate exact root execution dispatch required")
    if Path(__file__).resolve()!=SOURCE/"operate.py": raise ValueError("exact controller source path required")
    for sig in (signal.SIGALRM,signal.SIGINT,signal.SIGTERM): signal.signal(sig,interrupted)
    OP_END=time.monotonic()+7200;END=OP_END;signal.alarm(7200)
    result=run()
    print(json.dumps(redacted({key:result[key] for key in ("overall","unrun","original_exception","publication_exception") if key in result})))
    return 0 if result["overall"]=="all_15_classified" and result.get("public_complete") else 2

if __name__=="__main__":
    sys.exit(main())
