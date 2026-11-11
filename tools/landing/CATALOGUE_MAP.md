# The landing engine against the windows' catalogue

Every row of the check catalogue in `exchange/session-2026-10-11-claude/INV-LANDING-ENGINE-5141.md` §1 (148 rows, A1–X1), traced to where the engine does it. Each row is one of three dispositions:

- **implemented** — the function that performs the check, and the test in `packages/spine/tests/test_landing_engine.py` that tampers a fixture so the check must refuse (`—` where no hermetic tamper reaches the refusal, said why);
- **generated away** — the window checked a typed text or a typed input that the engine no longer has: the fact is computed from git and the record at the run, so there is nothing typed left to check, and the computed fact is itself compared between the dry run a door read and the real run;
- **dropped** — allowed only for a typed literal of the strict landing queue (G8's class), whose intent survives as the manifest's `[deps]` (ruling 282).

Functions are named `module.function` under `tools/landing/`; tests by method name, without the class (`LandingEngine`). `E2E` is `test_dry_then_run_then_records_lands_the_fixture_staged_and_every_text_generated`; `inputs`, `origin`, `base` name the subTest rows of `test_the_inputs_refuse_each_way_the_windows_did`, `test_the_origin_refuses_each_way_the_windows_did` and `test_the_base_refuses_off_main_and_mid_merge`. **E2E tampers nothing, so a row whose only witness is E2E is counted unwitnessed** (door 5146's B5), and says so with `—`; E2E's gate leg and its records leg are the exceptions: the first tampers the run's message and adds a pushInsteadOf rule, the second moves and re-pins a lane row.

**Counts** (rounds 4, 5 and 14, recounted by a script over the rows of the tables below: each row by its disposition column, and an implemented row's witness counted when its cell names a test that tampers a fixture, a subTest row of one, or "as <row>" for a row that does): implemented 116 · generated away 31 · dropped 1 — 148 rows. Of the 116 implemented, 92 name a tampered-fixture witness and 24 name none, each saying why; 6 of the 24 (B5, H20, I1, I2, I3, I8) are reached only by E2E, which tampers nothing. The engine follow-up recounted these figures with a script over the rows after naming tamper witnesses for H2, H9 and I10, and then for H10, H11, H18, H21, H24, H27, I12, T14, T15, W2, W3, W5, W6 and W7: each of those fourteen rows names a test, or a subTest of one, that tampers the clone's working tree, its index, the tip's register, the merged test_migrations.py, the generated message or the generated banner just before its row's check, and asserts that check's own refusal; each row was measured by a sabotage that stops its check, which turned that row's test red. Round 2's headline said 82 of 117: it counted five E2E-only rows and H20, whose named tamper refuses first at H19 (door 5146's B5), and A11 has since moved to generated away. The maker's round-4 sabotage sweep ran 76 sabotages, every check rounds 3 and 4 changed and every earlier one, each against its named control after a load read: all 76 turned it red, across 44 distinct controls. Three of the id rules first stayed green, each phrase of their witness being reached by two rules; the witness was given a phrase per rule and the three were run again, red. The shared dry run is made lazily, so a sabotage that breaks it turns each test that needs it red by its own assertion, never the class's setUp (door 5146's round-2 A4). Round 5 sampled its own checks: 21 sabotages, each against its named control after a load read; 20 turned it red, and the run's own tip compare stayed green, a moved tip moving the texts' digest first (the gate's tip compare is witnessed by E2E's gate leg). Round 14 moved H2 and H9 to `—` (door 6546's B1): a sabotage that stops either check refusing left the whole module green, so neither row's named test made its check refuse. The ledger form's unit named H32's two tests and recounted by a script over the rows, by the rule above, moving 91 and 25 to these figures; the rounds the parenthesis names recounted earlier figures.

## A. Inputs (21)

| row | check | disposition | where | witness |
|---|---|---|---|---|
| A1 | clone argument | implemented | `__main__.main` (argparse, `--clone` required; usage on stderr, exit 2) | — argparse's own refusal |
| A2 | EXPECT_BASE required | generated away | the base is read from the clone (`checks.base`), checked against the remote (`checks.origin`) and, at `run`, against the dry run's base (`__main__.land`) | `test_main_moving_between_dry_and_run_refuses` |
| A3 | EXPECT_BASE is 9 hex | generated away | as A2 | as A2 |
| A4 | LANDMSG required | generated away | the message is generated (`texts.message`) | E2E |
| A5 | LANDMSG exists | generated away | as A4 | E2E |
| A6 | BANNER_DOOR required | implemented | `__main__.land` ("the real run needs [records].signing_door") | `test_a_real_run_without_its_signing_door_refuses` |
| A7 | BANNER_DOOR path shape | implemented | `checks.inputs` (any `exchange/…/DOOR-*.md`, no `..` segment: door 6333's A2) | inputs A7; `test_a_signing_door_path_with_a_dot_dot_segment_refuses` |
| A8 | BANNER_DOOR exists in H | implemented | `checks.Ctx.hand_file` | inputs A8 |
| A9 | BANNER_DOOR ends SAFE | implemented | `checks.inputs`; again after the carry, `carry.code_lane` | `test_a_missing_SAFE_last_line_on_the_signing_door_refuses` |
| A10 | named as this unit's banner-door report | implemented | `checks.inputs` (`DOOR-<door_tag>-banner[-rN]-NNNN.md`, the tag from `[records].door_tag` or the id) | inputs A10 |
| A11 | basename at most 38 characters | generated away | the banner names a carried file only as a REFUSED report's basename (`texts.banner_text`), and a basename longer than the wrap admits refuses there (`write.wrap_banner`), so it fails closed; the windows' fixed bound is gone | — |
| A12 | input not already named in the banner | implemented | `checks.inputs`: no hand-typed field (`manifest.fields`: the unit's title, rulings and ruling tag; the basis's gloss, the delegation it lands under and its co-author; the cites' words; the substance; the not-carried reasons; the dispositions) may name it; the generated texts name it only where they generate it (the doors list, the records sentence, its README row) | inputs A12; inputs A12 gloss |
| A13 | input is no fixed carried row | implemented | `checks.inputs` | `test_a_fixed_row_passed_as_the_signing_door_refuses` |
| A14 | not door 5126's round 2 (a SAFE report on other bytes) | implemented | generic, `__main__.land`: the signing door's report must quote the dry run's `PACKAGE <digest>`, so a report on any other package refuses | `test_a_signing_door_that_never_read_the_package_refuses` |
| A15 | second run-time report required | implemented | `manifest.load` (`[records].final_maker`) | inputs A15 |
| A16 | second report pinned by name or path | implemented | `checks.inputs` (path, sha256, last line) | inputs A16 |
| A17 | second report exists in H | implemented | `checks.Ctx.hand_file` | inputs B1 (the same function) |
| A18 | second report is no fixed row | implemented | `checks.inputs` | inputs A18 |
| A19 | no ANCHOR input | generated away | no anchor input exists; the literal is measured by the tree's own stripper (`merged.migrations`) | `test_an_anchor_that_is_not_the_measured_count_refuses` |
| A20 | SKIP_LEDGER only in a dry run | generated away | the engine has no dry-only switch: `dry` and `run` read the same inputs | — |
| A21 | H_DRY only in a dry run | generated away | as A20; `--hand` is the one checkout both read | — |

## B. The hand's checkout and pins (9)

| row | check | disposition | where | witness |
|---|---|---|---|---|
| B1 | fixed row present in H | implemented | `checks.inputs` → `Ctx.hand_file` | inputs B1 |
| B2 | fixed row at its pinned sha256 | implemented | `checks.inputs` | `test_a_tampered_carried_file_refuses` |
| B3 | fixed row ends with its pinned last line | implemented | `checks.inputs` (the last line as the carry writes it, the home path redacted, compared where the row pins one; the row's sha256 binds every byte either way) | inputs B3; `test_a_lane_row_without_its_last_line_is_bound_by_its_sha256` |
| B4 | CARRY_FIXED row count | generated away | counts are computed and stated with their splits (`texts.lane_counts`); completeness is checked instead: every report the hand saved under `[records].globs` is carried or named not-carried (`checks.inputs`) | `test_a_report_saved_and_neither_carried_nor_named_refuses` |
| B5 | originals of redacted copies pinned | implemented | `carry.put` (the original re-read at its pinned sha; the carried bytes equal `carry.carried_bytes`), the README's column of the hand's file's sha256 before `<HOME>` (a save's own original, the writer's report, is named apart: its header's sha256, in the row's last column) | — E2E only: `carry.put` re-reads the original at its pinned sha between read and write, and no hermetic tamper reaches between them |
| B6 | package files exist | implemented | `checks.inputs` (a `bespoke` row's pinned file) | inputs B6 |
| B7 | resolver pinned | generated away | there is no resolver: the strategies are engine code, doored once; a `bespoke` resolution's output is sha-pinned (H8) | `test_a_bespoke_resolution_whose_hunks_moved_refuses` |
| B8 | extra package file pinned | generated away | as B7 | as B7 |
| B9 | cited state-file line in H opens as cited | implemented | `checks.cites` (a cite with `at = "hand"`) | inputs B9 |

## C. Base shape (14)

| row | check | disposition | where | witness |
|---|---|---|---|---|
| C1 | on main | implemented | `checks.base` | base (off main) |
| C2 | HEAD equals EXPECT_BASE | implemented | `__main__.land`: `run`'s HEAD equals the dry run's base | `test_main_moving_between_dry_and_run_refuses` |
| C3 | remote main equals the base | implemented | `checks.origin` → `checks.remote_main` | `test_the_remotes_main_elsewhere_refuses` |
| C4 | tree clean | implemented | `checks.base` | `test_a_dirty_tree_refuses` |
| C5 | no MERGE_HEAD | implemented | `checks.base` | base (mid merge) |
| C6 | no open pull request | implemented | `checks.origin` → `checks.open_prs` (real runs; a stand-in origin prints) | `test_an_open_pull_request_refuses_a_real_run` |
| C7 | tip present | implemented | `checks.base` | inputs C7 |
| C8 | branch refs equal the tip | implemented | `checks.base` | inputs C8 |
| C9 | the unit's base is an ancestor of main | implemented | `checks.base` | inputs C9 |
| C10 | tip not already on main | implemented | `checks.base` | `test_the_tip_already_on_main_refuses` |
| C11 | merge base of main and tip is the unit's base | implemented | `checks.base` | `test_a_wrong_base_refuses` |
| C12 | predecessor tip present | implemented | `checks.base` | inputs C12 |
| C13 | predecessor tip in the tip's history | implemented | `checks.base` (and refuses a predecessor that is on main itself: a plain merge then) | inputs C13 |
| C14 | fix_plan and the log untouched | implemented | `checks.base`, by C4's clean-tree check, which covers both files | `test_a_dirty_tree_refuses` |

## D. Remote anchoring (7)

| row | check | disposition | where | witness |
|---|---|---|---|---|
| D1 | configured origin URL is exactly one | implemented | `checks.origin` | origin D1 |
| D2 | configured URL anchored | implemented | `checks.origin` | origin D2 |
| D3 | insteadOf-expanded fetch URL anchored on real runs | implemented | `checks.origin` (a dry run prints the stand-in) | `test_an_insteadOf_rewrite_refuses_a_real_run` |
| D4 | every configured pushurl anchored | implemented | `checks.origin` | origin D4 |
| D5 | no pushInsteadOf rule | implemented | `checks.origin` | `test_a_pushInsteadOf_rule_refuses` |
| D6 | push URL(s) equal the fetch URL | implemented | `checks.origin` | origin D6 |
| D7 | every expanded push URL anchored on real runs | implemented | `checks.origin` | — D3 and D6 refuse first on every shape that reaches it |

## E. Sealed set and §22 (8)

| row | check | disposition | where | witness |
|---|---|---|---|---|
| E1 | no sealed path staged | implemented | `merged.after` (staged ∩ `SEALED`, read by ast, equals `[deps].sealed_moves`), with `checks.deps` refusing earlier on the tip's moves | `test_a_sealed_path_moved_refuses` |
| E2 | SEALED is the twelve | implemented | generic, `merged.after`: the merged `SEALED` is main's unless `tools/session.py` is an admitted move | `test_a_tip_that_rewrites_the_sealed_list_refuses` |
| E3 | main moved no sealed path since the base | implemented | `checks.deps` (when the unit moves one) | `test_a_sealed_path_admitted_by_the_founder_lands_and_main_moving_one_refuses` |
| E4 | the tip moves exactly the declared sealed paths | implemented | `checks.deps` | `test_a_sealed_path_moved_refuses` |
| E5 | staged sealed paths equal the admitted set | implemented | `merged.after`; under founder only (`checks.deps`) | `test_a_sealed_path_admitted_under_unattended_refuses`; the admitted case lands in `test_a_sealed_path_admitted_by_the_founder_lands_and_main_moving_one_refuses` |
| E6 | check_pins.py exits 0 on the merged tree | implemented | `merged.after` (every landing) | `test_the_seal_refusing_the_merged_tree_refuses` |
| E7 | check_pins.py prints the §22 seal intact | implemented | `merged.after` (the `• §22 seal: ✓ intact` line) | `test_a_seal_that_does_not_print_intact_refuses` |
| E8 | the §22 manifest sha and its pin agree | implemented | by `evals/check_pins.py` itself, which prints intact only when its pin and its manifest agree (E7's call) | as E7 |

## F. Rule 36 cites (3)

| row | check | disposition | where | witness |
|---|---|---|---|---|
| F1 | the rulings file on main at its pinned bytes | generated away | the digest is computed and printed in the basis when `[basis].under` is set (`texts.basis_value`); every cited line is checked (F2), and the engine's own rulings (`texts.ENGINE_RULINGS`) and template cites (`texts.TEMPLATE_CITES`) are checked on main (`__main__.prepare`) | `test_a_stale_cite_refuses` |
| F2 | each cite opens as cited | implemented | `checks.cites`: each cite opens as cited (a hand cite by `startswith`, its list marker set aside); every ruling number of `[unit].rulings`, `[unit].ruling_tag`, `[basis].under` and `[basis].ruling` cited by a line on main that heads it (`manifest.HEADING`, the `**N. ` shape included), the basis's number equal to its line's; `[basis].date` equal to the date in the cited rulings file's name; each `[basis].under_cites` line heading a ruling `[basis].under` names, and each ruling it names so headed (rule 36); the template cites in `__main__.prepare` | `test_a_stale_cite_refuses`; `test_rule_36_on_every_ruling_the_texts_carry`; inputs B9 |
| F3 | quoted ruling words in the cited line | implemented | `checks.cites` (a cite's `quote` on its line; a cite's opening exactly its line's heading marker; a decision's `cite` heading a ruling) and `manifest.load` (a founder basis states its ruling in the engine's own words as `[basis].statement`, and a typed `[basis].quote` refuses) | inputs F3 quote, F3 statement, F3 opening, F3 decision cite |

## G. Turn and dependency guards (13)

| row | check | disposition | where | witness |
|---|---|---|---|---|
| G1 | main's last migration is N | implemented | generic, `checks.deps`: the tip's new migrations follow main's last contiguously (unless re-keyed) | `test_the_units_migration_must_follow_mains_last_and_be_new` |
| G2 | the new migration file absent on main | implemented | `checks.deps` | as G1 |
| G3 | no register entry N on main | generated away | N is generated from main's register at the run (`facts.register_number`, ruling 286): one landing per single-parent commit on main's first-parent chain that adds a numbered heading, however many it adds; a merge commit on that chain adding headings refuses | E2E ("lands as entry 5"); `test_one_landing_per_main_commit_and_one_entry_per_unit` |
| G4 | predecessors' register headings stand once on main | implemented | `checks.deps` (`[deps].register_headings_once`, and derived from `[merge].predecessor_tip`) | inputs G4; `test_a_unit_cut_onto_a_predecessor_lands_by_merge_tree_its_predecessors_entry_once_on_main` |
| G5 | the unit's own register lines absent on main | implemented | `checks.deps` | `test_the_units_own_entry_or_evidence_already_on_main_refuses` |
| G6 | a later or held unit's entries or records absent | implemented | `checks.deps` (`[deps].files_absent`) | inputs G6 |
| G7 | the unit's evidence directories absent on main | implemented | `checks.deps` | `test_the_units_own_entry_or_evidence_already_on_main_refuses` |
| G8 | predecessor's banner directly under the Now anchor | dropped | a typed literal of the strict queue (and finding 1's live defect); its intent, the order, survives as `[deps]` under ruling 282 | — |
| G9 | main's state file predates the cited line | generated away | the claim is computed (a hand cite's law-list row says what main's copy holds, `checks.cites` → `texts.law_list`), and no word the hand types may speak of main (`manifest.check_fields` over `manifest.fields`: the title, rulings and ruling tag, the gloss and the delegation, the cites' words, the substance, the reasons, the dispositions) | `test_the_field_rule_refuses_each_typed_channel` (substance main; rulings, words) |
| G10 | provisional settings contiguous | implemented | `checks.deps` (`[deps].settings_contiguous`) | `test_settings_not_contiguous_refuses` |
| G11 | main's ledger the one the rows were drafted on | implemented | generic: a ledger both sides changed must be a declared row (`merged.after`), and `merged.ledger` runs its test (H32) | `test_a_file_both_sides_changed_and_undeclared_refuses` |
| G12 | predecessor's ledger rows on the base | implemented | generic via G4: the predecessor's register addition stands once on main (`checks.deps`) | as G4 |
| G13 | the tip leaves the contract and the ledger alone | generated away | computed and stated (`texts.numbers_sentence`: the contract's bound files touched, the ledger moved or not) | E2E |

## H. The merge and the resolver (32)

| row | check | disposition | where | witness |
|---|---|---|---|---|
| H1 | the merge exits as its conflicts say | implemented | `merge.merge` (exit 1 with conflicts, 0 without) | — exercised by every dry run; git gives no other exit to tamper |
| H2 | merge-tree printed a tree | implemented | `merge.merge` | `test_a_merge_tree_that_prints_no_tree_refuses` (git's merge-tree is handed a merge base that names no object, fails and prints no tree) |
| H3 | conflicted set as expected | implemented | `merge.merge` (the manifest's rows; `clean_ok` admits a clean merge) | `test_a_conflict_the_manifest_does_not_name_refuses` |
| H4 | conflict hunk counts per file | implemented | `merge.merge` (`hunks`) | `test_a_hunk_count_or_a_declared_both_sides_file_that_is_not_refuses` |
| H5 | resolver run, its own refusals | generated away | no resolver: one strategy per row (`merge.register_append` … `merge.bespoke`), each refusing its own shapes | the strategy tests below |
| H6 | archmap --check byte-equal | implemented | `merged.after` (every landing) | `test_a_map_that_is_not_its_regeneration_refuses` |
| H7 | merge quit, no merge state | implemented | `merge.merge` | — git leaves none after `--quit`; nothing to tamper |
| H8 | resolver's written bytes pinned | implemented | `merge.bespoke` (the pinned output sha256) | `test_a_bespoke_resolution_whose_hunks_moved_refuses` |
| H9 | re-keyed old migration gone | implemented | `merge.migration_rekey`, then the staged set (`merged.after`) | `test_a_re_keyed_migration_left_staged_refuses` (the old file put back in the index just before the staged-set compare) |
| H10 | branch-side file is the tip's blob on disk | implemented | `merged.after` | `test_the_merged_state_compares_each_refuse_a_tamper_just_before_them` H10 (a branch-side file edited on disk only, just before the compare) |
| H11 | branch-side file is the tip's blob in the index | implemented | `merged.after` | `test_the_merged_state_compares_each_refuse_a_tamper_just_before_them` H11 (a branch-side file edited and staged, just before the compare) |
| H12 | deletion policy | implemented | `merged.after` (a path deleted at the tip is absent) | — the fixture deletes nothing |
| H13 | a both-sided clean merge carries both patches | implemented | `merged.after` (line multisets, both ways) | — exercised by the fixture's `shared.py`; no clean merge drops a line to tamper |
| H14 | branch-side file count | generated away | computed and stated with its split (`texts.commits_sentence`) | E2E |
| H15 | both-sides file set as expected | implemented | `merged.after` (undeclared both-sided refuses; a declared line-for-line file both sides did not change refuses) | `test_a_file_both_sides_changed_and_undeclared_refuses`; `test_a_hunk_count_or_a_declared_both_sides_file_that_is_not_refuses` |
| H16 | no conflict marker left | implemented | `merged.after` (every branch-side text file, unless main or the tip carries the line) | — every strategy refuses its own leftover marker first |
| H17 | contract, ledger and settings are main's | generated away | computed and stated (`texts.numbers_sentence`) | E2E |
| H18 | contract working tree equals the index | implemented | `merged.after` (the whole working tree equals the index) | `test_the_merged_state_compares_each_refuse_a_tamper_just_before_them` H18 (a main-side file edited on disk, just before the compare) |
| H19 | register base a prefix of the sides | implemented | `merge.register_append`; `manifest.load` resolves the register by no other strategy, so no row skips it (door 6333's B1), refuses a row naming it in another spelling, compared case-folded, and refuses any `[[merge.file]]` path that is not normal (`./`, `..`, a leading, doubled or trailing slash; door 6343's A4) | `test_main_rewriting_its_register_refuses_the_append`; `test_the_register_resolved_by_any_strategy_but_register_append_refuses`; `test_the_register_in_another_spelling_or_a_non_normal_merge_path_refuses` |
| H20 | merged register is HEAD's whole then the addition | implemented | `merge.register_append` (hunk side for side, or the clean merge's bytes) | — H19's tamper refuses first (`merge.register_append`); E2E shows the composed bytes and tampers nothing |
| H21 | named headings stand once | implemented | `merge.register_append` | `test_a_register_heading_the_tip_adds_twice_refuses` (a tip whose register addition carries its entry's heading twice) |
| H22 | migrations contiguous | implemented | `merged.migrations` | — `checks.deps` refuses first |
| H23 | the last migration is the unit's | implemented | `merged.migrations` | — `checks.deps` refuses first |
| H24 | exactly one ALWAYS assertion | implemented | `merged.migrations` | `test_the_migration_anchors_each_refuse_a_tamper_just_before_them` H24 (a second ALWAYS anchor assertion in the merged test_migrations.py) |
| H25 | anchor literal equals the measured count | implemented | `merged.migrations` (ALWAYS and ROW LEVEL SECURITY) | `test_an_anchor_that_is_not_the_measured_count_refuses` |
| H26 | ALLOWED_WEAKENINGS keys | implemented | `merged.migrations` (no duplicate key) | — a duplicate needs a file both sides change; the anchor test covers the module |
| H27 | L6 reads the weakenings with a default | implemented | `merged.migrations` (a new migration without a key needs `ALLOWED_WEAKENINGS.get(version, [])`) | `test_the_migration_anchors_each_refuse_a_tamper_just_before_them` H27 (L6 reads ALLOWED_WEAKENINGS without its default; the unit's new migration has no key) |
| H28 | no migration staged | generated away | the staged set must equal the branch side and the records (`merged.after`), so nothing else is staged | — |
| H29 | check_source passes | implemented | `merged.stranger` via `merged.after` | `test_check_source_refusing_the_merged_tree_refuses` |
| H30 | router POST count | implemented | subsumed by H8: a bespoke resolution's output sha pins every decorator | as H8 |
| H31 | ledger rows as the texts say | generated away | the texts state only computed facts; H32 runs the ledger's test | — |
| H32 | test_capability_ledger green on the merged tree | implemented | `merged.ledger` (a copy of the files the clone's index names, the walls excluded, with a git index of its own for the module's `git ls-files`), whenever the ledger is staged | `test_the_ledger_form_copies_the_tracked_tree_with_an_index_of_its_own_and_writes_nothing_in_the_clone` (a stub in a small clone, then the real module over the checkout); `test_a_red_or_a_testless_ledger_module_refuses_at_the_form` (a stub that fails, a stub with no test) |

## I. The carry (12)

| row | check | disposition | where | witness |
|---|---|---|---|---|
| I1 | carried fixed rows equal the hand's | implemented | `carry.put` (equal to `carried_bytes`: the hand's bytes under the disclosed redaction; a save's header and markers are the hand's bytes, compared as they are) | — E2E only: `carry.put` compares the bytes it wrote with `carry.carried_bytes`, and no hermetic tamper reaches between them |
| I2 | carried signing door equal | implemented | `carry.put` | — E2E only: `carry.put` compares the bytes it wrote with `carry.carried_bytes`, and no hermetic tamper reaches between them |
| I3 | carried second report equal | implemented | `carry.put` | — E2E only: `carry.put` compares the bytes it wrote with `carry.carried_bytes`, and no hermetic tamper reaches between them |
| I4 | carried signing door ends SAFE | implemented | `carry.code_lane` | — `checks.inputs` refuses first |
| I5 | README fill: placeholder once | generated away | the READMEs are generated whole (`carry.readme`) | E2E |
| I6 | README fill: no placeholder left | generated away | as I5; `write.write` refuses a placeholder left on a real run | E2E |
| I7 | README fill maps back to its pin | implemented | generic, `__main__.land`: every text, the READMEs included, generated again at `run` with the signing door as a placeholder, must equal the dry run's | `test_texts_that_moved_since_the_dry_run_refuse` |
| I8 | carried README bytes equal their source | implemented | `carry.put` | — E2E only: `carry.put` compares the bytes it wrote with `carry.carried_bytes`, and no hermetic tamper reaches between them |
| I9 | carried record count and split | generated away | computed and stated (`texts.lane_counts`) | E2E |
| I10 | staged set equals branch side plus records | implemented | `merged.after` | `test_a_stray_staged_path_refuses_at_the_staged_set_compare` |
| I11 | staged added/modified split | generated away | computed and stated (`texts.commits_sentence`); the staged set is checked whole (I10) | E2E |
| I12 | working tree equals the index after staging | implemented | `merged.after` | `test_the_merged_state_compares_each_refuse_a_tamper_just_before_them` I12 (a carried record edited on disk after it was staged) |

## J. Person-data guard (6)

| row | check | disposition | where | witness |
|---|---|---|---|---|
| J1 | `non_fictional_pii` empty for each carried file, the trailer address set aside | implemented | `carry.guard` (the tree's own `packages/spine/pii.py`; the address from `_COMMIT_TRAILER`, read by ast), over the code lane and, before anything is written, the records lane | — the guard's own module tests drive its patterns; a real-looking person-datum is not written into this file |
| J2 | raw result empty for the READMEs | implemented | `carry.guard` | — as J1 |
| J3 | no receipt-shaped 43-character run | implemented | `carry.guard` | `test_the_person_data_guard_refuses_a_receipt_shape_and_a_digest_claim` |
| J4 | no digest-claim line | implemented | `carry.guard` | as J3 |
| J5 | person-data empty for the banner and the entry | implemented | `write.write` | — as J1 |
| J6 | no at-sign | implemented | `write.write` | — the generated banner and entry carry no address |

## T. The texts (15)

| row | check | disposition | where | witness |
|---|---|---|---|---|
| T1 | the banner at its pin | generated away | generated (`texts.banner_text`); compared between dry and run (`__main__.land`) | `test_texts_that_moved_since_the_dry_run_refuse` |
| T2 | the log entry at its pin | generated away | as T1 (`texts.entry`) | as T1 |
| T3 | the doors README at its pin | generated away | as T1 (`carry.readme`) | as T1 |
| T4 | the makers README at its pin | generated away | as T1 | as T1 |
| T5 | no placeholder left | implemented | `write.write` (real runs) | — generated texts carry none |
| T6 | the doors README's placeholders are the two | generated away | no placeholders | — |
| T7 | the message names each fill once | generated away | the fills are generated; dry and run compared (T8) | as T8 |
| T8 | the message equals its pin beyond its fills | implemented | `__main__.land` (placeholder-mode texts, run against dry) | `test_texts_that_moved_since_the_dry_run_refuse` |
| T9 | banner head literal | implemented | `write.write` (`**⟢ <date> · <TITLE> (<ID>).**`) | — generated |
| T10 | banner not already present | implemented | `write.write` | `test_the_banner_already_present_or_two_now_anchors_or_the_entry_already_logged_refuses` |
| T11 | one `__BANNER_DOOR__`, its fill not already in the text | generated away | no fill: the signing door is named by the generator | — |
| T12 | no placeholder after the fill | implemented | `write.write` | — as T5 |
| T13 | wrap and opener rule | implemented | `write.wrap_banner`: a line never opens with a number (spelled in words) or with a marker (glued to the word before, a quotation never altered); a token longer than the wrap refuses | `test_a_banner_line_opening_with_a_digit_is_respelled_or_glued_never_left` |
| T14 | the declared basis parses | implemented | `__main__.basis_reads` (the tree's own `evals/check_landing.py --message`) | `test_the_basis_reading_refuses_a_message_tampered_just_before_it` T14 (the message's Landing-Basis key broken just before the tree's check_landing reads it) |
| T15 | the basis opens as declared | implemented | `__main__.basis_reads` | `test_the_basis_reading_refuses_a_message_tampered_just_before_it` T15 (the message's basis date moved just before the reading) |

## W. The write (7)

| row | check | disposition | where | witness |
|---|---|---|---|---|
| W1 | the Now anchor exactly once | implemented | `write.write` | `test_the_banner_already_present_or_two_now_anchors_or_the_entry_already_logged_refuses` |
| W2 | the banner is an insertion only | implemented | `write.write` | `test_the_write_checks_each_refuse_a_tamper_of_the_clone_just_before_the_write` W2 (the wrapped banner holding the Now anchor) |
| W3 | the entry is six lines after a blank | implemented | `write.write`, `write.append_entry`; `texts.generate` refuses an entry of another shape | `test_the_write_checks_each_refuse_a_tamper_of_the_clone_just_before_the_write` W3 (the log's last newline gone) |
| W4 | the entry not already in the log | implemented | `write.write` | as W1 |
| W5 | the log appended only | implemented | `write.write` | `test_the_write_checks_each_refuse_a_tamper_of_the_clone_just_before_the_write` W5 (a line of the log edited) |
| W6 | no line removed | implemented | `write.write` (numstat deletions of both files) | `test_the_write_checks_each_refuse_a_tamper_of_the_clone_just_before_the_write` W6 (a line of fix_plan.md removed) |
| W7 | the residue is the staged files and the two edits | implemented | `write.write` | `test_the_write_checks_each_refuse_a_tamper_of_the_clone_just_before_the_write` W7 (an untracked file left beside the two edits) |

## X. Anything else (1)

| row | check | disposition | where | witness |
|---|---|---|---|---|
| X1 | an import the gate's oracle needs | implemented | `checks.deps` (`[deps].requires_import`; real runs refuse, dry runs print) | `test_an_import_the_gate_needs_refuses_a_real_run`; inputs X1 |

## The classes with incidents and no window check (catalogue §6)

| class | where | witness |
|---|---|---|
| descriptors | none is generated; `texts.generate` refuses one in the engine's own words (`texts.DESCRIPTOR`, quotations set aside) | `test_a_round_descriptor_in_a_generated_text_refuses` |
| carry sentences | generated (`texts.lane_counts`, `texts.redaction_sentence`, `texts.substitution_sentence` beside it at each of its sites and over the same population, `carry.saves_clause` where a sentence says what a carried file holds, `texts.banner_text`'s marker clause where a quotation it carries holds a marker before its 240-character cut, `carry.SAVES_HEAD` in a README head whose rows hold a save, `texts.not_carried`); the records lane is counted against the other reports the hand saved and the manifest names as of the landing commit, those held back included (`texts.SAVED`), from `texts.record_facts`, which `carry.readme` reads too (precheck 6476's B3) | E2E; `test_a_not_carried_refused_report_is_named_in_the_refusal_sentence`; `test_the_saves_and_their_withheld_spans_are_counted_true_at_every_site_over_every_population`; `test_the_banner_says_what_a_marker_is_exactly_when_a_quotation_it_carries_holds_one` |
| retold refusals | every **B** and **A** heading quoted is pasted from a carried report's own file, or an **A** heading from a file main holds (`carry.report`, `texts.advisories`); a decision whose door's report is held (named under `[records].not_carried`) prints its door, round, ids and disposition and the engine's words that the report is held, and no word of that report; a decision naming a heading the door never wrote, a report neither carried nor held, or a file only the hand's checkout holds refuses; so does a decision whose id is not an advisory id (`texts.ADVISORY_ID`), on every route, before the decision's route reads its report (door 6532's A1) | `test_a_decision_naming_a_heading_the_door_never_wrote_refuses`; `test_a_decision_whose_door_report_is_held_prints_no_word_of_it`; `test_a_decision_id_that_is_not_an_advisory_id_refuses_on_every_route` |
| dates | the clock (`__main__.today`); `run` refuses a date that moved since `dry` | `test_a_changed_date_between_dry_and_run_refuses` |
| counts with splits | generated | E2E |
| the CI door's cap (ruling 290) | `carry.lanes` splits the records lane by each part's whole diff under `[records].split_bytes` (default `carry.SPLIT_DEFAULT`, 400,000 bytes, well under the door's 800,000-byte cap: the door could not judge PR #335 at 761,123 bytes); `carry.diff_bytes` measures by the door's own rule; `carry.size_line` refuses a records split that failed, records ruling 290's remainder for one file over the threshold alone, and refuses a code PR over it, naming what to move to the records lane | `test_an_oversized_records_lane_splits_under_the_threshold_and_a_failed_split_refuses`; `test_a_code_PR_over_the_threshold_refuses_naming_what_to_move` |
| the load hold (the catalogue's class; ruling 284, which it names, rules session pacing and names no load ceiling) | no load, CPU or headroom ceiling: the windows' load hold rested on ruling 284, which names no load ceiling, so the engine does not carry that hold. `gate.hold` holds on two things: another gate's oracle (`gate.oracle_running`: a line of `ps -axo args=` naming `evals/run_evals.py` and whose executable is a Python interpreter by `gate.interpreter`, its first word or a longer leading run of its words that is an existing file, with a basename beginning `python` or `pypy` in any case; a `ps` that fails refuses) and Docker down (doors 6455's A1 and A5, 6456's A1) | `test_no_load_holds_the_gate`; `test_another_gates_oracle_is_seen_by_its_python_executable` (a real whitespace venv path, `python3.13t`, `python3.7m`, `python3.12-dbg`, `pypy3` hold; every admits row names the literal path, a shell naming the real whitespace path and a whitespace path that does not exist among them); E2E's gate leg runs the real hold, only the process table and `docker info` answered |
| the account name (ruling 287) | `carry.redact` at carry, a header line saying so, the original's sha in the README; `carry.guard_name` refuses the name anywhere carried or generated | E2E; `test_the_account_name_left_in_a_record_refuses` |
| a claim about main, a count, a round, a re-cut, a carry, an ordinal door, a retold refusal, in any hand-typed field | `manifest.check_fields` over `manifest.fields` | `test_a_number_in_substance_refuses`; `test_a_round_or_main_in_substance_refuses`; `test_a_quotation_not_in_the_units_files_refuses`; `test_a_ruling_not_on_main_refuses`; `test_the_field_rule_refuses_each_typed_channel` |
| the check-run names | derived from the workflow files (`gate.check_run_names`), never typed | `test_the_check_runs_are_derived_from_the_workflows` |

## Rounds 3 to 6: the checks that are no row of the catalogue

The doors 5146 and 5147 asked for these, and the doors 6332, 6333, 6342, 6343, 6404, 6405, 6455 and 6456 for the rows that name them; each is listed with its function and its witness, by the same definition.

| check | where | witness |
|---|---|---|
| the field rule over every word the hand types (`manifest.fields`: the unit's title, rulings and ruling tag; the basis's gloss, statement, delegation it lands under and co-author; the cites' words; the substance; the not-carried reasons; the dispositions): no run of two or more digits outside a verbatim quotation or a real `path:line`, the ruling numbers rule 36 has read masked; no sha's shape (seven to forty hex characters with a digit) outside a double-quoted span; no round, re-cut, `main`, cut descriptor, ordinal door, retold refusal; no carry asserted by a disposition or a reason; a quotation verbatim in the tip's files or a carried report, and never a bare number. The typed values the rule does not read have shapes or are read from the record: the unit's id (capitals, digits and hyphens), the session (a session URL), the co-author (a name and a version, the rule over it too), a file-named decision's door and round (from the file's own name, `carry.door_of`), an always-anchor join (whitespace only) | `manifest.check_fields`, `manifest.load`, `texts.advisories` | `test_the_field_rule_refuses_each_typed_channel` (twenty-three rows: the channels, the statement, the shapes and the bare-number quotation); `test_the_trailers_the_unit_id_and_the_joins_have_their_shapes`; `test_a_decision_naming_a_file_prints_the_door_and_round_the_file_names` |
| the field rule's ceiling | a single digit passes, a number spelled in words, a hex run under seven characters, and a paraphrased descriptor, retold refusal or carry claim in words the rule does not list; the door reads the rest | — a ceiling, not a check |
| the checker moves said whenever rulings 64 or 89 are cited | `checks.cites` (`[substance].checker_moves` required) | `test_rule_36_on_every_ruling_the_texts_carry` (checker moves) |
| every ruling the texts name carries its line | `texts.law_list` generates the list from the cites and the engine's own rulings; `texts.generate` refuses a named ruling the list does not carry | `test_a_ruling_the_texts_name_without_its_line_refuses` |
| the code lane holds two reports, the final maker's and the signing door's, and the Landing-Basis names the signing door as ruling 13's checker (ruling 279); `[basis].signers` is retired and refuses | `carry.lanes`, `texts.basis_value`, `manifest.load` | `test_the_code_lane_carries_the_signing_door_and_the_final_maker_only` |
| the records lane's basis names no door in advance | `texts.basis_value` (ruling 13's generic form, ruling 279 as the lane's basis); the README says the reading door is recorded at the merge | — E2E only |
| a records part measured after its last write | `__main__.records` (the log entry appended, then `carry.diff_bytes`) | — E2E only (its stated size equals the clone's measured diff) |
| the signing door quotes the package as a line, and names the final maker's report by its file name, so "the claim that door read" is true (door 5147's round-2 A1) | `__main__.land` (`^\W*PACKAGE <digest>\b`, multiline; the basename) | `test_a_signing_door_that_never_read_the_package_refuses`; `test_a_signing_door_that_never_named_the_final_makers_report_refuses` |
| the wrapped banner is in the PACKAGE digest | `__main__.one_pass` | `test_texts_that_moved_since_the_dry_run_refuse` (banner-wrapped.txt) |
| one landing per commit on main's first-parent chain, and one entry per unit: a merge commit on that chain adding headings refuses; a unit whose register addition heads two numbers refuses | `facts.register_number`, `merge.register_append` | `test_one_landing_per_main_commit_and_one_entry_per_unit` |
| every carried report that ends REFUSED, a door's or any other writer's, is retold or quoted where the texts say so: a door's in the message's doors list, and one that is not a door's (an independent review's, an investigator's or a maker's) on its own line after that list, naming its writer's kind, each by its opening heading and its last line, with its **B** headings quoted where it holds any and otherwise the words that it holds no `**B<n>.` or `**B<n> — <words>.` heading; the banner retells each one; the log entry's refusal sentence names each one, as quoted in its writer's own words or as retold by heading and last line, and each not-carried report that ends REFUSED as not quoted; none is refused (investigator 6459's R6, ruling 279; door 7003's B1); the message's and the banner's doors count each say what they count, the door reports carried of those the hand saved and the manifest names as of the commit, name each held report that ends REFUSED as not quoted, and name each carried door report that ends REFUSED with no **B** heading as retold, from one function for the three texts (precheck 6476's B3) | `texts.door_line` (`texts.NO_B`, `texts.WRITER`), `texts.message`, `texts.banner_text`, `texts.refusal_sentence`, `texts.record_facts`, `texts.door_count` | `test_every_carried_refusal_the_texts_name_is_retold_or_quoted_where_they_say_so`; `test_a_refused_report_with_no_B_heading_is_retold_never_refused`; `test_a_not_carried_refused_report_is_named_in_the_refusal_sentence`; `test_a_refused_report_with_B_headings_is_retold_with_them_and_the_sentence_stays` |
| the `--manifest` is the committed manifest of its file name under `tools/landing/manifests/`, digest for digest, the signing door aside (in the tip's tree for a `tip = "self"` manifest, else in main's), at `check`, `dry` and `run`; none committed refuses; a bespoke row's pinned file is the committed one beside it, byte for byte (investigator 6459's item 4(d), door 6333's A1) | `checks.bound`, `checks.committed_manifest`, `manifest.load` | `test_a_manifest_copy_that_differs_from_the_tips_committed_one_refuses_at_check_dry_and_run`; `test_a_typed_tip_manifest_is_bound_to_mains_committed_copy_and_its_bespoke_pins` |
| a typed `[unit].title` holding a control character refuses at load, since the code lane's README interpolates it before the manifest-digest line `records` reads (door 6456's A2) | `manifest.load` | `test_a_title_holding_a_control_character_refuses_at_load` |
| a malformed stranger-source contract refuses | `facts.facts` | `test_a_malformed_contract_refuses` |
| the gate re-reads the run's stamp (base, date, tip, manifest, message, and the tree `land.sh` would commit), refuses a set `FOUNDER_HELD`, and the origin before `land.sh`, and runs main's `check_landing.py` | `gate.gate`, `landing_tree` | E2E's gate leg (the message moved; a pushInsteadOf rule; a line added after the run; a set `FOUNDER_HELD`; and, past every check, the fixture's stub `land.sh`, which says it was reached and pushes nothing) |
| an unforeseen exception is one refusal line | `__main__.main` | `test_an_unforeseen_exception_is_one_refusal_line` |
| an id is glued, never spelled: after ruling, round, door, entry, migration, rule, last or as, or a list of them; a zero-led number; a number a parenthesis follows (door 5146's A4 and A5, door 5147's A2) | `write.wrap_banner` (`write.ID_WORDS`) | `test_ids_are_glued_never_spelled` |
| the evidence directory generated from the unit and the date, never typed: a typed `[unit].evidence_dir` refuses at load, and a records part finds the code lane's directory on main by the final maker's report, once (door 6404's A3) | `manifest.load`, `checks.Ctx`, `checks.base_records` | inputs A13; E2E's records leg (a records manifest that types it) |
| a manifest in the unit's own tree: `[unit].tip = "self"` admits the hand's `--tip <sha>` only when it is the branch's head on origin by ls-remote; the tip is stamped at dry and at run, compared at run and at the gate, and printed as the tip | `__main__.main`, `checks.base` (`checks.remote_head`), the stamps, `gate.gate` | `test_a_manifest_whose_tip_is_self_takes_the_branch_head_by_tip`; `test_a_final_maker_saved_after_the_manifest_is_pinned_at_dry` (the stamp, the printed tip); E2E's gate leg (a stamp's tip moved); the run's own tip compare has no witness of its own, a moved tip moving the texts' digest first |
| a final maker saved after its manifest's commit: `sha256 = "at-dry"`, admitted only with `tip = "self"`, pins the bytes dry reads (DRY-STAMP), and run refuses them changed | `manifest.load`, `checks.inputs`, `__main__.land` | `test_a_final_maker_saved_after_the_manifest_is_pinned_at_dry` |
| ruling 287's one substitution: the home path alone is rewritten; a git remote's user-at-host form is not, so its report is refused by the guard and waits, named not-carried | `carry.redact`, `carry.guard` | `test_a_git_remote_form_is_never_rewritten_and_the_guard_refuses_its_carry` |
| a carried file's line 1 that discloses its own save header was re-cut ("This header was re-cut at …"), said in its README row; a mention of another re-cut reads `—` | `carry.report` (`carry.RECUT`), `carry.readme` | — E2E only |
| a README row copies no report text: it names the file, its bytes and its digests, measured on the carried file, and its verdict cell is SAFE or REFUSED only where the report's last line is exactly that word, otherwise "see its last line"; a save's last two cells, its count of spans withheld and the writer's report's sha256, are read from its header (`carry.SAVES_HEAD` says so in that README's head); the README says so | `carry.table`, `carry.verdict`, `carry.readme` | `test_a_readme_row_copies_no_report_text`; E2E |
| the witnesses the unit adds, per module, by the unit counted (Python's test functions by the parse, so a `def test_` inside a string is none; `it(`/`test(` calls and `.each(` tables apart in TypeScript), and the register's untouched lines | `facts.witnesses`, `facts.py_tests`, `texts.witness_sentence` | — E2E only (its fixture holds a test-shaped string) |
| a both-sides `always-anchor` row in `delta` mode, and a `contract` row in `rebind` mode | `merge.always_anchor`, `merge.contract` | — no fixture reaches them (door 5146's A17) |
| `records` admits a manifest from any path only when its digest (`manifest.digest`, the signing door aside) equals the one the code lane's generated, PACKAGE-bound README carries on main, so a lane row moved or re-pinned after the code landing refuses, passed directly or as a copy main holds, and the run's own manifest passes though no copy on main names its signing door (door 6333's B2; doors 6342's and 6343's B1, 6343's B2) | `manifest.digest`, `carry.readme`, `__main__.records` | E2E's records leg (a moved lane and a re-pinned lane passed directly; the moved lane and the re-pinned lane as main's copy; the run's manifest with no copy on main, and with main's copy lacking its signing door) |
| a `REVIEW-` report whose own heading says it is an independent review that built none of the candidate is a reviewer's: filed under `evidence/reviewers/<dir>/` with its own README, named so in the lane counts and the records message; one whose heading does not refuses (door 6332's B1) | `carry.report`, `carry.group`, `carry.dest`, `carry.readme`, `texts.lane_counts`, `texts.records_message` | `test_an_independent_review_is_classed_filed_and_counted_as_a_review_never_a_maker` |
| the code lane's reversal names only the change classes the unit has: functional always, product and checker when its paths or its checker moves show them (door 6332's A1) | `texts.change_classes` | `test_the_reversal_names_only_the_change_classes_the_unit_has` |
| the engine's own manifest loads and lands the engine's own register entry by its register-append row (door 6332's A3 and A5), and its `what_does_not_change` names the register, the catalogue map and the architecture map, the files the unit changes beyond its package and test module (door 6342's A5); and every network command the engine's own source runs (read by `ast`: `gh`, and git's remote subcommands) is named in its `what_it_does_not_do` (door 6455's B1) | `manifest.load` | `test_the_engines_own_manifest_loads_and_enters_its_register_entry`; `test_every_network_read_the_engine_makes_is_named_in_its_manifest` |
| a final maker's report named `REVIEW-` refuses: it is a maker's claim, filed under makers/ beside the code lane's README, never a review (door 6342's A3) | `checks.inputs` | `test_a_final_maker_named_as_a_review_refuses` |
| a key that begins `_` is the engine's own, set only after the TOML is read (`_path`, `[unit]._tip` from `--tip`, the cites' `_main` and `_ruling`): a typed one, in a table, an array of tables or an inline table, refuses at load, so a typed `[unit]._tip` no longer replaces the typed tip past `--tip`'s rules and the README's digest (door 6405's A1) | `manifest.engine_keys`, `manifest.load` | `test_a_hand_typed_underscore_key_refuses_at_load` |
| `records` refuses a manifest that names no `[records].signing_door`, naming the manifest it needs: the one `run` read, which names its signing door (door 6404's A4) | `__main__.records` | `test_a_self_tip_unit_lands_by_its_own_route_its_signing_door_named_only_before_run` (main's committed copy) |
| the engine's own route, executed end to end: a `tip = "self"` manifest committed on the unit's branch, its final maker `at-dry` and no signing door; dry on that head reads the committed copy; the hand names the signing door in its own copy only before `run`; main receives only what `run` staged, so its copy names no signing door; `records` passes with the hand's copy (door 6404's item 1(b)) | `manifest.digest`, `__main__.land`, `__main__.records` | `test_a_self_tip_unit_lands_by_its_own_route_its_signing_door_named_only_before_run` |
| the records log entry passes the tree's guard, the attribution address set aside, before it is appended (door 7013's A7) | `write.append_entry` (`carry.guard`) | E2E (case "the tree's guard reads the records log entry before it is written"); `test_a_records_entry_the_guard_refuses_is_never_written_to_the_log` |
| a save marking withheld spans (ruling 320) is read strictly: its two header lines matched whole or refused, its count and the writer's original report's sha256 read, its heading taken after the header; a count of 0 or not the markers' number, a marker under no such header, and a marker outside its fixed form (its count in ASCII digits, no leading zero, its noun agreeing) refuse, naming the file only, marker shapes being found after format characters are removed and NFKC is applied (`carry.marker_shapes`), so a look-alike made with format characters or compatibility forms refuses as not the marker's form in a save and as an undisclosed substitution elsewhere; the header's role must be the kind the file name gives and its number the agent, or it refuses naming the file only; the guard refuses inside a save all it refuses elsewhere; a carried save needs ruling 320 on main (rule 36), refused in `carry.lanes` before any text or carry: by its own call, and for a save in a records lane of two reports or more also by the README of the part `carry.lanes` sizes with it, so a save as the code lane's final maker and a records lane whose only report is a save leave the call the one refusal before `carry.code_lane`. A span left unreplaced under a true count is E2's to refuse (root's screen) and the save tool's K2's | `carry.saved_form`, `carry.marker_shapes`, `carry.report`, `carry.lanes` (`texts.ruling_line`) | `test_a_disclosed_substitution_save_is_read_by_its_header_and_carried_through_dry_and_records`; `test_a_save_whose_header_its_markers_or_its_bytes_disagree_refuses_naming_the_file_only`; `test_a_save_whose_header_names_another_writer_than_its_row_refuses_naming_the_file_only`; `test_a_save_carried_on_a_main_that_heads_no_ruling_320_refuses` (its code-lane case, a save as the final maker, which the engine admits today, and its case of a records lane whose only report is a save are the call's witnesses; should root rule a code-lane save out of ruling 320's scope, that case becomes the witness of that refusal) |
| a report named not carried is never carried: a carried row (a lane row or the final maker) named twice, or a not-carried report sharing a carried row's file name in any directory, refuses before any text is generated, naming the file only; the signing door's overlap refuses as A13 | `checks.inputs` | `test_a_report_named_not_carried_and_carried_at_once_refuses_before_any_text` |

## The register entry's generated lines and the text lint

Tests here are named by class and method: `RegisterLinesAndTheTextLint` in `packages/spine/tests/test_landing_engine.py`, `TheUniversalRuleIsScopedToBehaviourAndData` in `packages/spine/tests/test_door_verdict.py`.

| check | where | witness |
|---|---|---|
| the unit's register entry's Commits, Doors, Revert and Digest lines are generated: the unit's commits over the merge base, oldest first; the `DOOR-` reports the manifest's records lane names, each with the first 16 hex of its pinned sha256, read from the lane's rows and from no report's text; the Revert line from `texts.reversal`; one fixed Digest line. They are written into the merged register before the landing note, a hand-typed line byte-equal to one of them not written a second time by the engine, and the package holds them as `register-lines.txt` | `texts.register_lines`, `merge.register_append`, `texts.generate`, `facts.facts` (`shas`) | `RegisterLinesAndTheTextLint.test_G1_G2_G5_the_dry_writes_the_four_lines_into_the_merged_register_the_same_bytes_twice`; `RegisterLinesAndTheTextLint.test_G4_a_hand_typed_doors_or_commits_line_that_disagrees_refuses_and_one_that_agrees_stands_once` (the agreeing line) |
| one reviewed-reversal paragraph serves the landing message's Reversal line and the register's Revert line, with the migration clause when the unit adds or re-keys a migration | `texts.reversal` | `RegisterLinesAndTheTextLint.test_G1_G2_G5_the_dry_writes_the_four_lines_into_the_merged_register_the_same_bytes_twice` (G2) |
| a line of the unit's register addition that `texts.mechanical` reads as a Commits, Doors, Revert or Digest line (in upper or lower case: the word Commits, Door, Doors, Revert or Digest opening a `**` bold after leading spaces and an optional `-` or `*` bullet; or, after leading spaces, any `>` markers, an optional list marker and an optional emphasis marker, the label Commit, Commits, Door, Doors, Doors owed, Revert, Reverts, Reversal or Digest with an optional `The`, followed by a `:` or `.` inside or outside the closing emphasis) refuses unless it is byte-equal to a line `texts.register_lines` writes for the entry; a Revert line that names no reviewed pull request, or names `git revert`, refuses first | `checks.register_entry` (`texts.mechanical`, `texts.REVIEWED`), run by `__main__.prepare` after the register number | `RegisterLinesAndTheTextLint.test_G3_a_hand_typed_revert_line_in_the_plain_revert_form_refuses`; `RegisterLinesAndTheTextLint.test_G4_a_hand_typed_doors_or_commits_line_that_disagrees_refuses_and_one_that_agrees_stands_once`; `RegisterLinesAndTheTextLint.test_G6_a_hand_typed_line_in_each_rendered_shape_refuses_at_its_line`; `RegisterLinesAndTheTextLint.test_G7_a_label_word_in_a_sentence_is_no_mechanical_line_and_typed_generated_lines_stand_once` (the controls) |
| the text lint over the manifest's fields, its committed full-line comments and the unit's register addition other than the lines `texts.mechanical` reads, sentence by sentence with quoted spans set aside (double-quoted ones only, for a sha's shape), finds `manifest.NARRATION` (N1-N9), a sha's shape (S), a ruling no rulings file on main heads (R36), a `path:line` that does not resolve (P) and a universal or absence word (`manifest.UNIVERSAL`) with no witness at the tip, a `test_` name defined there or a resolving `path:line` (U); each finding is one row of path, line, class and rule in the package's `wording-ledger.tsv`, and no finding refuses. For a finding in a manifest field that `manifest.fields` names, `line` is n, the number of the committed manifest's line that holds the field's value whole (that line, read alone as TOML, or as one element of an array, yields the value under its key), or, only where the value spans more than one line, the field's name: `[unit].<key>`, `[basis].<key>`, `[substance].<key>`, `[[basis.cites]][<i>].what`, `[records].not_carried[<i>].why` or `[[decisions]][<i>].disposition`, where `<i>` is the entry's 0-based position in its array. A comment line's or a register line's `line` is its line number. | `checks.lint`, `manifest.NARRATION`, `manifest.UNIVERSAL`, `texts.generate`, run by `__main__.prepare` after `checks.register_entry` | `RegisterLinesAndTheTextLint.test_L1_a_manifest_comment_narrating_a_door_or_a_round_passes_as_a_ledger_row_holding_none_of_its_words`; `RegisterLinesAndTheTextLint.test_L2_a_register_line_naming_a_future_signers_round_passes_as_a_ledger_row`; `RegisterLinesAndTheTextLint.test_L3_L4_L5_a_universal_is_a_ledger_row_unless_it_names_a_witness_at_the_tip_and_never_refuses`; `RegisterLinesAndTheTextLint.test_L6_a_manifest_fields_row_names_the_line_that_holds_its_value_or_its_indexed_name_where_it_spans_lines` |
| the lint's ceiling | an omission; a false sentence that carries a resolving cite or names a test that exists; a comment after a value on its line; prose that steps around the narration patterns | — a ceiling, not a check |
| the CI door's charter asks for a count over the members of a statement of behaviour or stored data, and tests a record of past events at the place it points to; the rest of its system turn is byte-equal to the earlier charter's | `tools/door.py` (`build_brief`'s system turn) | `TheUniversalRuleIsScopedToBehaviourAndData.test_D1_the_system_turn_carries_the_scoped_rule_and_not_the_unscoped_one`; `TheUniversalRuleIsScopedToBehaviourAndData.test_D2_every_other_byte_of_the_system_turn_is_the_earlier_charters` |
| the engine's witnesses of the rows above, G1-G7 and L1-L5, on `LandingEngine`'s fixture and driver | `RegisterLinesAndTheTextLint`, `packages/spine/tests/test_landing_engine.py` | the class itself |
| the CI door's witnesses of its charter rule, D1 and D2, read offline through `build_brief` with no model | `TheUniversalRuleIsScopedToBehaviourAndData`, `packages/spine/tests/test_door_verdict.py` | the class itself |
