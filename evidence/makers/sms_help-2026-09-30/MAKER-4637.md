*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 11 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4637 — R-S1.sms-help

## Pre-code decision and failure modes — 2026-09-27T22:14Z

Role: bounded maker preparation under standing rulings 19/89/99/100, independent review and landing owed. T1 off-cliff, fictional intake only. Base ac26388c7d8173a6d0942dbbfb351a58ace913b3 in assigned platform-landing worktree. Pins measured: CARD_SHA256 e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a; Vision sha256 512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21. The laws bind; no vault/private material read. Parent owns remote state and independent checker; no session status, gates, push, PR or merge by maker.

Source fault: app.py:745-746 returns HELP/INFO before submit_report. Ruling 19 of 2026-09-02: reply AND file a marked HELP card. Read SMS handler, damper submit/drain, intake_report, console queue reader and read route before code. INFO remains its existing help reply without intake. HELP follows the ordinary damped intake, retains raw body and unverified relay provenance plus server-derived sms_keyword='HELP'. Raw HELP is already visible to the human through console.queue content_text; this is the visible keyword while the explicit provenance marker records the server's interpretation. Parent agreed this combination meets the marking approach without widening a projection or migration.

Failure modes/witnesses defined before code:
1. HELP replies but files nothing (present fault). Public POST with matched/unmatched fictional senders and case/whitespace HELP must store card/report, unchanged raw content, unverified tier, relay chain, match fact, sms_keyword marker, report.received staging; public console queue must return that card and the unchanged HELP content. Reply exact, same response field shape for both match states, actual admitted disposition.
2. HELP is queued but lost, admitted prematurely, or marker dropped during drain. Fill real structural window using existing report intake, then POST HELP; assert exact HELP reply and queued disposition, overflow payload marker/raw/provenance, no immediate report/card, human backlog visible. Release fixture headroom through temporary test configuration and call real standing drain; assert eventual normal console-visible HELP card and durable marker.
3. INFO or consent semantics accidentally become intake. INFO normalized input remains disposition help with same reply and no report/overflow growth. Existing test_sms_inbound witnesses STOP/START, malformed inputs and safety line; no old-test edits.
4. Storage unavailable still returns a success HELP reply. Inject a database connection failure (failure only, never fake success) at route connection; assert 500 rather than 200 HELP.

Minimal engineering choice: separate INFO early return from HELP; conditionally add marker to existing provenance; after successful submit select existing admitted/queued disposition and return unchanged SMS_HELP_REPLY for HELP. No errors swallowed. Existing damper rules unchanged. Queued HELP is retained intent pending normal drain; no promise of immediate card admission. All product edits limited to app.py; one new test module. No UI/reply changes.

Doctrine: route-to-storage/own-reader witnesses qualify by §2's shape but are NOT automatically admitted to E*. Original source supplies the red control for missing intake. KEEP as bounded new regression witnesses; no formal SIGNAL/REDUNDANT claim absent whole E* sabotage runs, no deletion. Existing original HELP omission is the named fault; additional specific safeguards cover its minimal cure.

## Final maker result — 2026-09-27T22:19Z / 2026-09-28 IST

Prepared, not landed. Branch `codex/sms-help-card`, assigned worktree `~/.codex/worktrees/platform-landing/Libration AI Platform`. Independent non-builder review and full gate remain owed to the parent.

Source history (genuine Codex author and committer on both):
- Base: `ac26388c7d8173a6d0942dbbfb351a58ace913b3`.
- Red-first witness: `135bb251bb4976bee029180a64b95d7dd4baca6a` (2026-09-28 03:46:07 +0530). Only new test module.
- Cure: `df88ac684f6e6de9f862e7069f24577d1b846d5d` (2026-09-28 03:48:18 +0530). Handler and generated map.

Exact combined numstat (`git -C <worktree> diff --numstat <base>..HEAD`):
```
2       1       ARCHITECTURE_MAP.md
13      4       packages/spine/api/app.py
163     0       packages/spine/tests/test_sms_help.py
```
Three paths, 178 added and 5 removed lines; no old tests modified. `git status --short` printed nothing after commits. `git diff --check` clean. The generated map was necessary: new test module changed its file count/list; regenerated with the existing tool, never hand edited.

### Behavior and compatibility

- HELP is parsed with the existing strip/upper normalization, goes through `submit_report`, records unchanged raw content plus server provenance `sms_keyword: HELP`, and returns unchanged `SMS_HELP_REPLY` only after durable intake/overflow storage. No exception is swallowed.
- Response change explicitly disclosed: HELP `disposition` previously always `help`; now `admitted` or `queued` as the real intake result. Existing `SmsInboundOut` already permits both, no new field/type added. Bounded source search found no in-repo consumer requiring HELP disposition `help`. Matched/unmatched responses retain identical three-field shape and exact reply text. INFO stays `help`, reply-only; STOP/START code untouched.
- Human access: normal console queue exposes the original HELP body, whose normalized value is HELP. The explicit provenance marker remains durable in report and report.received staging and survives overflow drain. No new UI badge, projection column, migration or reply wording; no schema widening.
- New four-method regression module: immediate matched/unmatched route→PostgreSQL→human queue; INFO no intake; connection failure refuses success; real cap overflow→standing drain→human queue. Both storage and reader paths are real. Failure injection mocks only a failing connection; the drain witness changes only the fixture window duration to 0 to release capacity rather than sleeping or rewriting report history.
- Compatibility run: `test_sms_inbound`, `test_intake`, `test_intake_interstitial`: 33 tests pass. Includes existing STOP/START, malformed-input fixed replies, ordinary inbound provenance, tripwire and safety replies.

### Red/green history and exact outputs

Commands run from the assigned worktree, always `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4637` for DB tests. Initial red run was 4 methods, 4 failures in 17.333s. Before committing any tests or changing product source, reordered the immediate-admission witness to assert missing storage before disposition; re-ran original source, still 4 failures across three methods (two matched/unmatched subtest failures + outage + queued disposition), INFO passes. This tightened red is the committed test bytes; green uses the same tests unchanged.

Red run: `python3 -m unittest packages.spine.tests.test_sms_help -v`, original product source:
```text
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_HELP_files_a_marked_card_visible_to_human_intake (packages.spine.tests.test_sms_help.SmsHelp.test_HELP_files_a_marked_card_visible_to_human_intake) ... 
  test_HELP_files_a_marked_card_visible_to_human_intake (packages.spine.tests.test_sms_help.SmsHelp.test_HELP_files_a_marked_card_visible_to_human_intake) (matched=True) ... FAIL
  test_HELP_files_a_marked_card_visible_to_human_intake (packages.spine.tests.test_sms_help.SmsHelp.test_HELP_files_a_marked_card_visible_to_human_intake) (matched=False) ... FAIL
test_INFO_remains_reply_only (packages.spine.tests.test_sms_help.SmsHelp.test_INFO_remains_reply_only) ... ok
test_a_database_failure_is_not_a_successful_HELP_reply (packages.spine.tests.test_sms_help.SmsHelp.test_a_database_failure_is_not_a_successful_HELP_reply) ... FAIL
test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it (packages.spine.tests.test_sms_help.SmsHelp.test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it) ... FAIL

======================================================================
FAIL: test_HELP_files_a_marked_card_visible_to_human_intake (packages.spine.tests.test_sms_help.SmsHelp.test_HELP_files_a_marked_card_visible_to_human_intake) (matched=True)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_sms_help.py", line 98, in test_HELP_files_a_marked_card_visible_to_human_intake
    self._assert_card(sender, body, matched)
    ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_sms_help.py", line 64, in _assert_card
    self.assertEqual(len(rows), 1, "HELP did not file exactly one report")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 0 != 1 : HELP did not file exactly one report

======================================================================
FAIL: test_HELP_files_a_marked_card_visible_to_human_intake (packages.spine.tests.test_sms_help.SmsHelp.test_HELP_files_a_marked_card_visible_to_human_intake) (matched=False)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_sms_help.py", line 98, in test_HELP_files_a_marked_card_visible_to_human_intake
    self._assert_card(sender, body, matched)
    ~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_sms_help.py", line 64, in _assert_card
    self.assertEqual(len(rows), 1, "HELP did not file exactly one report")
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 0 != 1 : HELP did not file exactly one report

======================================================================
FAIL: test_a_database_failure_is_not_a_successful_HELP_reply (packages.spine.tests.test_sms_help.SmsHelp.test_a_database_failure_is_not_a_successful_HELP_reply)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_sms_help.py", line 123, in test_a_database_failure_is_not_a_successful_HELP_reply
    self.assertEqual(response.status_code, 500)
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: 200 != 500

======================================================================
FAIL: test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it (packages.spine.tests.test_sms_help.SmsHelp.test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it)
----------------------------------------------------------------------
Traceback (most recent call last):
  File "~/.codex/worktrees/platform-landing/Libration AI Platform/packages/spine/tests/test_sms_help.py", line 136, in test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it
    self.assertEqual(response.json(), {
    ~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^
        "reply": SMS_HELP_REPLY, "disposition": "queued",
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
        "emergency_redirect": False})
        ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: {'rep[162 chars]essage.', 'disposition': 'help', 'emergency_redirect': False} != {'rep[162 chars]essage.', 'disposition': 'queued', 'emergency_redirect': False}
- {'disposition': 'help',
?                  ^ ^^

+ {'disposition': 'queued',
?                  ^^ ^^^

   'emergency_redirect': False,
   'reply': 'If this is an emergency, call 911 or campus safety now. Campus '
            'notices: reply STOP to opt out, START to opt in. To report a campus '
            'issue, describe it in a message.'}

----------------------------------------------------------------------
Ran 4 tests in 15.454s

FAILED (failures=4)
```

Green run: same command, cure source:
```text
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_HELP_files_a_marked_card_visible_to_human_intake (packages.spine.tests.test_sms_help.SmsHelp.test_HELP_files_a_marked_card_visible_to_human_intake) ... ok
test_INFO_remains_reply_only (packages.spine.tests.test_sms_help.SmsHelp.test_INFO_remains_reply_only) ... ok
test_a_database_failure_is_not_a_successful_HELP_reply (packages.spine.tests.test_sms_help.SmsHelp.test_a_database_failure_is_not_a_successful_HELP_reply) ... ok
test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it (packages.spine.tests.test_sms_help.SmsHelp.test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it) ... ok

----------------------------------------------------------------------
Ran 4 tests in 15.610s

OK
```

Compatibility: `python3 -m unittest packages.spine.tests.test_sms_inbound packages.spine.tests.test_intake packages.spine.tests.test_intake_interstitial -v`:
```text
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_EVERY_validation_refusal_is_the_fixed_400_under_a_root_path_too (packages.spine.tests.test_sms_inbound.SmsInbound.test_EVERY_validation_refusal_is_the_fixed_400_under_a_root_path_too)
U2f (doors 4447 A6, 4455 A1/A2/A8). The handler matched this route ... ok
test_START_re_enables_by_the_same_two_step (packages.spine.tests.test_sms_inbound.SmsInbound.test_START_re_enables_by_the_same_two_step) ... ok
test_STOP_supersedes_THEN_inserts_and_the_index_refuses_reversal (packages.spine.tests.test_sms_inbound.SmsInbound.test_STOP_supersedes_THEN_inserts_and_the_index_refuses_reversal)
Both orders, as the law demands. The flow's order works; the ... ok
test_a_LONE_SURROGATE_is_REFUSED_400_nothing_echoed_nothing_written (packages.spine.tests.test_sms_inbound.SmsInbound.test_a_LONE_SURROGATE_is_REFUSED_400_nothing_echoed_nothing_written)
Invalid UTF-8 on the wire (a surrogate's 3-byte form, which JSON ... ok
test_a_NUL_is_REFUSED_400_and_a_well_formed_STOP_still_opts_out (packages.spine.tests.test_sms_inbound.SmsInbound.test_a_NUL_is_REFUSED_400_and_a_well_formed_STOP_still_opts_out)
A NUL in `body` died at the report INSERT; in `from_number` it ... ok
test_a_TRIPWIRE_body_gets_the_emergency_redirect_in_the_reply (packages.spine.tests.test_sms_inbound.SmsInbound.test_a_TRIPWIRE_body_gets_the_emergency_redirect_in_the_reply) ... ok
test_a_repeated_STOP_is_IDEMPOTENT_no_undeletable_churn (packages.spine.tests.test_sms_inbound.SmsInbound.test_a_repeated_STOP_is_IDEMPOTENT_no_undeletable_churn)
The door's P1-6: member_contacts is append-only and ... ok
test_a_reserved_EMERGENCY_word_still_ENTERS_intake (packages.spine.tests.test_sms_inbound.SmsInbound.test_a_reserved_EMERGENCY_word_still_ENTERS_intake)
The door's P1-3/P0-2: §5.1a's affirmative control, SMS-native. ... ok
test_an_UNMATCHED_sender_still_enters_as_a_low_reliability_signal (packages.spine.tests.test_sms_inbound.SmsInbound.test_an_UNMATCHED_sender_still_enters_as_a_low_reliability_signal) ... ok
test_an_inbound_report_walks_the_SAME_damped_path (packages.spine.tests.test_sms_inbound.SmsInbound.test_an_inbound_report_walks_the_SAME_damped_path) ... ok
test_the_SAFETY_LINE_LEADS_every_reply_shape (packages.spine.tests.test_sms_inbound.SmsInbound.test_the_SAFETY_LINE_LEADS_every_reply_shape)
The door's P2-12: the headline claim is the line rides EVERY ... ok
test_the_STOP_reply_is_an_ANTI_ORACLE (packages.spine.tests.test_sms_inbound.SmsInbound.test_the_STOP_reply_is_an_ANTI_ORACLE)
A confirmation that varies by match is a member-directory ... ok
test_the_consent_replies_are_TRUTHFUL_and_CONDITIONAL (packages.spine.tests.test_sms_inbound.SmsInbound.test_the_consent_replies_are_TRUTHFUL_and_CONDITIONAL)
The door's P1-4: an unmatched or unnormalized number writes ... ok
test_content_commitment_is_salted_door_f2 (packages.spine.tests.test_intake.IntakeSliceTest.test_content_commitment_is_salted_door_f2) ... ok
test_fold_actor_mapping_door_f7 (packages.spine.tests.test_intake.IntakeSliceTest.test_fold_actor_mapping_door_f7) ... ok
test_fold_quarantines_poison_and_keeps_going (packages.spine.tests.test_intake.IntakeSliceTest.test_fold_quarantines_poison_and_keeps_going) ... ok
test_intake_is_one_transaction (packages.spine.tests.test_intake.IntakeSliceTest.test_intake_is_one_transaction) ... ok
test_provenance_seals_with_its_law_shape (packages.spine.tests.test_intake.IntakeSliceTest.test_provenance_seals_with_its_law_shape) ... ok
test_quarantine_preserves_the_actor_door_f4 (packages.spine.tests.test_intake.IntakeSliceTest.test_quarantine_preserves_the_actor_door_f4) ... ok
test_report_lands_atomically (packages.spine.tests.test_intake.IntakeSliceTest.test_report_lands_atomically) ... ok
test_shred_erases_when_reporter_is_literally_anonymous (packages.spine.tests.test_intake.IntakeSliceTest.test_shred_erases_when_reporter_is_literally_anonymous) ... ok
test_shred_kills_the_commitment_door_f2 (packages.spine.tests.test_intake.IntakeSliceTest.test_shred_kills_the_commitment_door_f2) ... ok
test_shred_refuses_when_it_erases_nothing (packages.spine.tests.test_intake.IntakeSliceTest.test_shred_refuses_when_it_erases_nothing) ... ok
test_the_TRIPWIRE_FOLD_DEPENDS_ON_THE_INTERPRETERS_UNICODE_TABLE (packages.spine.tests.test_intake.IntakeSliceTest.test_the_TRIPWIRE_FOLD_DEPENDS_ON_THE_INTERPRETERS_UNICODE_TABLE)
**PINS AN OPEN HOLE IN THE EMERGENCY LANE. GREEN BECAUSE THE ... ok
test_tripwire_fires_overlay_english (packages.spine.tests.test_intake.IntakeSliceTest.test_tripwire_fires_overlay_english) ... ok
test_tripwire_is_multilingual (packages.spine.tests.test_intake.IntakeSliceTest.test_tripwire_is_multilingual) ... ok
test_tripwire_reaches_bystander_shooting_phrasings_door_f11 (packages.spine.tests.test_intake.IntakeSliceTest.test_tripwire_reaches_bystander_shooting_phrasings_door_f11) ... ok
test_tripwire_reaches_the_gravest_english (packages.spine.tests.test_intake.IntakeSliceTest.test_tripwire_reaches_the_gravest_english) ... ok
test_tripwire_recall_bias_door_f1 (packages.spine.tests.test_intake.IntakeSliceTest.test_tripwire_recall_bias_door_f1) ... ok
test_EVERY_production_breaker_construction_uses_THE_ONE_KEY (packages.spine.tests.test_intake_interstitial.Interstitial.test_EVERY_production_breaker_construction_uses_THE_ONE_KEY)
The piece-2 door's P1, closed as a LAW rather than a fix. ... ok
test_a_closed_breaker_does_NOT_elevate (packages.spine.tests.test_intake_interstitial.Interstitial.test_a_closed_breaker_does_NOT_elevate) ... ok
test_an_UNREADABLE_breaker_ELEVATES_fail_toward_open (packages.spine.tests.test_intake_interstitial.Interstitial.test_an_UNREADABLE_breaker_ELEVATES_fail_toward_open) ... ok
test_an_open_breaker_ELEVATES_the_safety_line (packages.spine.tests.test_intake_interstitial.Interstitial.test_an_open_breaker_ELEVATES_the_safety_line) ... ok

----------------------------------------------------------------------
Ran 33 tests in 45.316s

OK
```

Post-commit map check: `python3 tools/archmap.py --check`:
```text
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```

Post-commit deterministic check: `python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head HEAD`:
```text
check_landing: base ac26388c7d81  head HEAD  2 commit(s)  3 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 2 commit(s), parsed by `git interpret-trailers --parse`
  · df88ac6 declares: unattended · rulings 19 89 99 100 · maker preparation; independent rev
  · 135bb25 declares: unattended · rulings 19 89 99 100 · maker preparation; independent rev
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 178 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

### Doctrine disposition and limits

Clarification of the pre-code shorthand KEEP: retain these new bounded regression witnesses for independent review; no formal SIGNAL/REDUNDANT classification is claimed. Original omission is the observed red control; whole E* was not run on sabotages. No test deletion or checker change is proposed. These tests satisfy the public entry→stored record/own reader shape but are NOT admitted to E* by this report. No capability row is declared GREEN.

Scope limits remain exact:
- Test database connects as the existing fixture superuser; the normal human queue read itself reduces to `spine_console_reader`. This does not establish restricted writer-role safety.
- Separate `R-S1.overflow-delete` remains RED and unchanged: migration 0116 denies `spine_app` DELETE on spine tables while overflow drain deletes there; the access-matrix test pins that denial. HELP's queue/drain witness proves retention in the existing fixture, not that role swap. No grant/migration edit made or claimed.
- Existing structural/content damping applies to HELP. Overflow retains HELP intent for a later card; this is not immediate admission, priority escalation, guaranteed response time, or proof a person actually read it.
- No wire send, provider request, signature/auth change, real sender/person data, or production runtime exercised. Reply-only sandbox limitations survive.
- Existing SMS_HELP_REPLY byte text preserved, including its current menu; no new queued-specific reply words. Queued state is truthful in the existing disposition field and human backlog.
- No web changes/tests commissioned or made, no gates run, no independent review claimed, no ledger/canon/private/sealed edits, no source push/PR/merge/deployment. `spine-intake-test-pg-4637` alone was cleaned with the fixture stop helper.

### Proposed ledger delta — not applied

Retain all existing R-S1.sms-help description/evidence as historical red evidence; append the red-first and cure commits above, the four named `SmsHelp` methods and their route→storage→human read boundary, actual HELP disposition change, original reply and INFO compatibility, and the fixture-only overflow limitation. State maker-prepared pending independent review, gate, landing, and explicit E* admission; do not replace the old evidence or invent GREEN. Keep R-S1.overflow-delete separate and unchanged. Parent should decide the lawful grade/admission only after the owed ceremony.

### Clocks, cost and next action

Observed clock in this run: 2026-09-27T22:12:44Z during orientation; source committed 22:18:18Z; report finalized approximately 22:19Z. This observed interval is not a claimed complete task duration (no initial clock was captured). Test harness times: initial red 17.333s; tightened red 15.454s; green 15.610s; compatibility 45.316s. Sum of those reported run durations = 93.713s, not agent wall-time. Token usage and monetary cost unavailable, not zero. Python 3.14 fixture emitted an existing Starlette/httpx deprecation warning; no dependency change made.

Explicit maker stop: implementation preparation complete. Parent's next action is independent non-builder review of this bounded unit, then its authorized landing ceremony if accepted; no maker action is armed beyond reporting. The original brief remains the unit's scope.

## Pre-edit fixture follow-up — parent instruction, 2026-09-28 IST

T1/off-cliff scope remains fictional fixture preparation. Failure mode: unittest does not call tearDownClass if setUpClass fails, so a database start/migration failure or a later acquisition/seed failure could leave this worker's container, environment patch, client or connection behind. Cure only the new SmsHelp fixture: register stop_db via addClassCleanup before start_db, then register each acquired resource's cleanup immediately; unittest unwinds connection, client, environment, database in LIFO order, including setup failures. Remove the now-redundant tearDownClass. Every test method and product byte remains unchanged. No prior commit rewritten; focused module plus map/deterministic checks only.

## Fixture follow-up completed — 2026-09-27T22:22:29Z

New additive commit: `4aca85397f849981dc145c7d04ffad0ab2aa355d`, authored and committed by `Codex <[an address-shaped token the person-data guard refuses, redacted]>` at `2026-09-28T03:52:20+05:30`. Prior commits retained. Commit numstat: `4 7 packages/spine/tests/test_sms_help.py`; only fixture lifecycle changed. Full unit relative to original base now: map 2/1, app.py 13/4, new test module 160/0 (175 additions / 5 deletions across three paths).

Registered database cleanup before start, environment cleanup immediately after activation, client cleanup immediately after construction, connection cleanup immediately after acquisition. Removed tearDownClass so class cleanups cover both normal completion and setup exceptions. LIFO: connection → client → environment → database. No test method or product byte changed: compared all four method source segments against `df88ac68` with Python AST, exact equality. No new product concern arose, so the previous 33-test compatibility result stands; no broad rerun.

Focused run command: `PYTHONDONTWRITEBYTECODE=1 SPINE_TEST_WORKER=4637 python3 -m unittest packages.spine.tests.test_sms_help -v`:
```text
~/Library/Python/3.14/lib/python/site-packages/fastapi/testclient.py:1: StarletteDeprecationWarning: Using `httpx` with `starlette.testclient` is deprecated; install `httpx2` instead.
  from starlette.testclient import TestClient as TestClient  # noqa
test_HELP_files_a_marked_card_visible_to_human_intake (packages.spine.tests.test_sms_help.SmsHelp.test_HELP_files_a_marked_card_visible_to_human_intake) ... ok
test_INFO_remains_reply_only (packages.spine.tests.test_sms_help.SmsHelp.test_INFO_remains_reply_only) ... ok
test_a_database_failure_is_not_a_successful_HELP_reply (packages.spine.tests.test_sms_help.SmsHelp.test_a_database_failure_is_not_a_successful_HELP_reply) ... ok
test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it (packages.spine.tests.test_sms_help.SmsHelp.test_queued_HELP_keeps_its_intent_until_the_real_drain_files_it) ... ok

----------------------------------------------------------------------
Ran 4 tests in 15.789s

OK
```

Post-commit map check:
```text
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
```

Post-commit deterministic check over original base through new HEAD:
```text
check_landing: base ac26388c7d81  head HEAD  3 commit(s)  3 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 3 commit(s), parsed by `git interpret-trailers --parse`
  · 4aca853 declares: unattended · rulings 19 89 99 100 · maker preparation; independent rev
  · df88ac6 declares: unattended · rulings 19 89 99 100 · maker preparation; independent rev
  · 135bb25 declares: unattended · rulings 19 89 99 100 · maker preparation; independent rev
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 175 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

`git status --short` printed nothing. Exact-name container query `docker ps -a --filter name=^/spine-intake-test-pg-4637$ --format {{.Names}}` printed nothing; cleanup completed and no other container touched. No setup-failure injection run was added; the lifecycle fix uses unittest's class cleanup mechanism, while the focused real-DB suite verifies normal completion. Follow-up test duration 15.789s, token usage/cost unavailable, not zero. Limits and pending E*/independent-review/landing obligations above remain unchanged. Maker stops here; parent's independent door is next.
