# The founder's product rulings, word for word

1. What this is: the founder's rulings that say what the product must or must not do to a person or a record, as far as the maker found them, carried out of `exchange/RULINGS_*.md` and `exchange/STANDING_AUTHORITY.md` as they stood at main `26aeddcf` (those files are in this repository's history at that commit). Not every ruling there was read whole: a product ruling of his that is missing here still binds.
2. How it was made: a program cut each ruling's own lines from its source file and wrote them here between two marker lines, unchanged; a second program compared every copy with its source lines, byte for byte. Both programs and their tables are kept with the evidence of the reform of November 2026, outside this tree.
3. Counts: 100 rulings are listed as in force (99 with their text, 1 with the text held back by the person screen and only a pointer); 1 more is shown as replaced.
4. Of the 100: 59 are rulings the law map's index classes as standing product rules; 5 it classes as standing rules of another kind; 36 it classes as one-time or superseded, and they are here on the maker's reading of their text (each is marked).
5. Tests: 30 are cited by number in a test (26 inside a test or test class, 4 only in a module's opening text); 2 more are held by a test that does not cite them, on the maker's reading of the test's name; 68 are OWED (11 of those held in part, by the same kind of reading).
6. A citation shows that a test names the ruling. No test was run and no test body was judged for this file: "kept by" means cited, or named by its title, and nothing stronger.
7. Inside each entry the selections and the words marked as his are the founder's; the questions, the option texts and every "reading" are the recorder's, kept because the record holds them together.
8. Under each ruling: `kept by:` the tests, or `OWED:`; and, where a later ruling changes it, `changed by:` with that ruling's number. Both rulings appear.
9. Where an entry says "+N more" or that a number was read from context, the full list of tests is in those tables, outside this tree.
10. These words are the founder's and they change only by him: a ruling is added, changed or struck here by a pull request he approves (this file is a wall path).

# Emergencies and people in danger

**ruling 9 of 2026-09-02** · source `exchange/RULINGS_2026-09-02.md:20-20`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 9 of 2026-09-02 | exchange/RULINGS_2026-09-02.md:20-20 -->
9. **D-02 — RULED: ADD BOTH CATEGORIES.** A new taxonomy release (a migration) adding self-harm and sexual-violence as tripwire categories with intent stems HE ratifies (I draft), routed to the emergency line and the model-free help page.
<!-- END ruling 9 of 2026-09-02 -->

OWED: no test found for the whole; in part (reading): test_sms_inbound.py GravePhrasesAreHeldAndPaged::test_a_PERSON_WHO_TEXTS_or_TYPES_a_GRAVE_PHRASE_is_HELD_and_PAGED_as_a_FIRE_is_and_a_STRANGER_VERIFIES_it (part, by its name: grave phrases are held and paged; that both categories route to the help page is not in the name) | test_intake.py IntakeSliceTest::test_the_GRAVE_PHRASES_reach_the_floor_and_the_GATED_words_do_not (part, by its name: its docstring cites the seating of the self-harm and sexual-violence stems)
changed by: extended by ruling 23 of 2026-09-03 (four more classes)

**ruling 14 of 2026-09-02** · source `exchange/RULINGS_2026-09-02.md:27-27`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 14 of 2026-09-02 | exchange/RULINGS_2026-09-02.md:27-27 -->
14. **Q11 the tripwire's aggressiveness — RULED B:** loosen the leading anchor for `_EXACT` as `_STEMS` already lacks a trailing one; accept the false positives; a human reads every hit. (The lane declined to recommend; the recommendation was mine and he took it.)
<!-- END ruling 14 of 2026-09-02 -->

kept by: test_damper.py DamperTest::test_the_LANE_A_REPORT_LANDS_IN_MOVES_WITH_THE_UNICODE_TABLE; test_intake.py IntakeSliceTest::test_ruled_exact_leading_anchor_preserves_other_boundaries; test_intake.py IntakeSliceTest::test_the_TRIPWIRE_FOLD_DEPENDS_ON_THE_INTERPRETERS_UNICODE_TABLE

**ruling 19 of 2026-09-02** · source `exchange/RULINGS_2026-09-02.md:34-34`

<!-- BEGIN ruling 19 of 2026-09-02 | exchange/RULINGS_2026-09-02.md:34-34 -->
19. **HELP-records-a-card — RULED: REPLY AND FILE A CARD.** Return the carrier's HELP reply as required AND file a card marked as a HELP keyword so a human reads it.
<!-- END ruling 19 of 2026-09-02 -->

kept by: test_sms_help.py (module text) [cited in module text only] [some give the number without its date; the date is read from context]
changed by: extended by ruling 322 (a named owner from arrival) and ruling 349 (a text that is only HELP holds and pages)

**ruling 23 of 2026-09-03** · source `exchange/RULINGS_2026-09-03.md:41-41`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 23 of 2026-09-03 | exchange/RULINGS_2026-09-03.md:41-41 -->
**23. F-C4-1 ruled: six person-danger classes in one tripwire release (2026-09-03).** Self-harm, sexual violence (D-02's two), stalking or dating violence, hazing, overdose with medical amnesty, and minors with mandated reporting enter as TRIPWIRE categories in one taxonomy release, each routed to the emergency line and the model-free help page, with a seat in the graph's furniture for each duty the campus's law names; the hand drafts the stems and the seats as v0, returning for his strike-and-amend as D-02's did; nothing sends before a provider; the four new classes over-detect toward the emergency line. His words: "One release for all six; the hand drafts the stems and seats as v0."
<!-- END ruling 23 of 2026-09-03 -->

OWED: no test found (not established for the four classes it adds; for the first two see ruling 9 of 2026-09-02)

**ruling 126 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:37-41`

<!-- BEGIN ruling 126 | exchange/RULINGS_2026-09-30.md:37-41 -->
## 126 · A TEXTED EMERGENCY ENDS BY A HUMAN'S OWN RECORDED ATTEMPT, THEN THE CONFIRMATION — RULED 2026-09-30 (Q5); extends ruling ④ of the 13th council ("Auto-attempt, human handoff") for a texted report
**Asked:** "A person texted a danger word; a human on call has been paged. How may that card lawfully reach its end?"
**Selected: "Human attempt, then confirm (Recommended)".** *As offered:* "A named human records their own contact attempt (a call-back, say), which moves the hold from engaged to contact-attempted by a human act; your existing confirmation then applies unchanged. Keeps the architecture's order, records the diligence actually done, allows repeated attempts. It extends your ruling 'auto-attempt, human handoff': for a texter the human makes the attempt, because the machine cannot lawfully claim one."
**Not selected:** "Human confirms directly" (offered as the second choice); "Its own closure word"; "Never closable".
*The hand's reading: FF-8 is answered with its option E. The unit is a human-act route and its store admission, no deflection seal, no widened eligibility; the word an operator reads for it is drafted under SR-5. Told to him with the question and not ruled: the hand believes the destination is equal protection — a texter's emergency running the same automatic ladder on the evidence of a carrier's delivery receipt — and brings that to him before it is built.*
<!-- END ruling 126 -->

kept by: test_overlay_release.py BareAppealCardEndsByANamedHumansOwnAttempt; test_overlay_release.py BareAppealCardEndsByANamedHumansOwnAttempt::test_W_BA_7_an_ANCHORED_appeal_on_a_reports_card_is_NOT_a_bare_card; test_overlay_release.py SmsDistressCardIsSeenByTheHumanOnCall::test_A_PERSON_WHO_TEXTS_A_DANGER_WORD_is_PAGED_and_OWNED_and_the_RECORD_says_she_CANNOT_yet_be_CLOSED; test_overlay_release.py TextedEmergencyEndsByANamedHumansOwnAttempt; test_overlay_release.py TextedEmergencyEndsByANamedHumansOwnAttempt::test_a_TEXT_of_RESERVED_WORDS_ALONE_reaches_the_SAME_LAWFUL_END_and_a_STRANGER_VERIFIES_IT (+5 more)
changed by: extended by ruling 182 (the attempt is the first rung of the same ladder), ruling 203 (relay by text) and ruling 246 (also a never-rendered web card)

**ruling 127 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:43-47`

<!-- BEGIN ruling 127 | exchange/RULINGS_2026-09-30.md:43-47 -->
## 127 · A BARE RESERVED WORD, OR 911 OR SOS ANYWHERE, PLACES THE HOLD AND PAGES — RULED 2026-09-30 (Q6)
**Asked:** "When should a texted reserved word (EMERGENCY, 911, URGENT, SOS) place the emergency hold and page the human on call?"
**Selected: "Bare word, or 911/SOS anywhere (Recommended)".** *As offered:* "A text that is ONLY a reserved word, or that contains 911 or SOS as its own word, is held and paged. EMERGENCY and URGENT inside a longer text stay with the danger tripwire, because they are ordinary words in facilities reports. A false alarm costs a page; a miss costs far more."
**Not selected:** "Bare reserved word only" (offered as the second choice); "Any reserved word anywhere"; "Keep reply-only".
*The hand's reading: S3 is answered. "As its own word" is a token bounded by non-letters and non-digits, case-insensitive; the precision the rule costs is measured against AC-14's floor and reported.*
<!-- END ruling 127 -->

kept by: test_overlay_release.py TextedEmergencyEndsByANamedHumansOwnAttempt::test_a_TEXT_of_RESERVED_WORDS_ALONE_reaches_the_SAME_LAWFUL_END_and_a_STRANGER_VERIFIES_IT; test_sms_inbound.py ReservedWordTextIsHeldAndPaged::test_EVERY_ROW_TEXTED_through_the_WEBHOOK_is_HELD_LANED_and_ANSWERED_as_ONE_and_SEALS_the_RULES_OWN_VERDICTS; test_sms_inbound.py ReservedWordTextIsHeldAndPaged::test_a_WEB_report_carrying_a_RESERVED_WORD_is_NOT_HELD_the_ruling_names_texts (+2 more)
changed by: extended by ruling 349 (a text that is only HELP) and ruling 379 (at the rate cap: page on the queue)

**ruling 128 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:49-53`

<!-- BEGIN ruling 128 | exchange/RULINGS_2026-09-30.md:49-53 -->
## 128 · MANY EMERGENCIES AT ONCE: ONE PAGE NAMING THE COUNT — RULED 2026-09-30 (Q7)
**Asked:** "When several emergencies are owed a page at the same moment, what does the human on call receive?"
**Selected: "One page naming the count (Recommended)".** *As offered:* "Per campus and per beat, one page that says how many emergencies are waiting; every episode still needs its own claim and keeps its own clock; discovery is never delayed. Built as its own unit (a migration; words drafted for your seating). Until it lands there is no bound, and that is disclosed."
**Not selected:** "One page per emergency" (offered as the second choice); "Cap discoveries per beat".
*The hand's reading: S1 is answered with its option (c). Coalescing merges PAGES, never episodes.*
<!-- END ruling 128 -->

OWED: no test found
changed by: applied at the rate cap by ruling 379

**ruling 129 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:55-59`

<!-- BEGIN ruling 129 | exchange/RULINGS_2026-09-30.md:55-59 -->
## 129 · A PAGE PER TRANSFER OF RESPONSIBILITY — RULED 2026-09-30 (Q8); amends contract 4650 §4's "Dedup remains one page per subject"
**Asked:** "A human was paged because the send seam was down; the machine later resumes the contact ladder. What is that human told, and are they paged again if it returns to them?"
**Selected: "A page per transfer (Recommended)".** *As offered:* "The rule becomes one page per transfer of responsibility, not one per episode's lifetime. When the machine resumes, the earlier page is marked resolved instead of going stale; if the episode later becomes manual again, the human is paged again. Changes the one-page-per-episode rule; needs a page fact and words drafted for your seating."
**Not selected:** "Keep one page for life" (offered as the second choice); "Re-page only".
*The hand's reading: the amendment plan's F-1 is answered with its options (C) and (D) together.*
<!-- END ruling 129 -->

OWED: no test found (not established; a test name on main states the rule this ruling amended (test_paging.py PageLane::test_b_one_page_per_subject_never_a_second), body not read)

**ruling 182 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:412-412`

<!-- BEGIN ruling 182 | exchange/RULINGS_2026-09-30.md:412-412 -->
**Ruling 182 — equal protection for texters.** He took the option offered first: "The same ladder, in Phase 1 (Recommended)" — "A texter's emergency runs the automatic ladder on the carrier's receipt, with the human attempt as its first rung. The ambitious road; it depends on SMS-1 (accept = dispatched) and the carrier route (U5), both planned." Second, not taken: "Human attempt only, until the pilot". *The hand's reading:* EM-1 (the human attempt, then confirmation) is the ladder's first rung, not its end; a unit EM-4 puts a texted emergency on the same automatic ladder a web report gets, keyed on the carrier's receipt (after SMS-1 and U5); canon's §5.9 cell for texters is drafted for his ratification.
<!-- END ruling 182 -->

OWED: no test found
changed by: extended by ruling 221 (an unconfirmed reply may start the ladder)

**ruling 203 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:476-476`

<!-- BEGIN ruling 203 | exchange/RULINGS_2026-09-30.md:476-476 -->
**Ruling 203 — reaching a person who texted an emergency (EM-1 F-2 / Q10b).** He took the option offered first: "Relay by text; sealed reveal to call (Recommended)" — "The human writes; the machine texts it without showing the number. If she must be called, one named human reveals that one number with a typed reason, sealed in their name as an access fact she can later see. The ambitious road: reach and privacy together. Cost: a permanent new access word in the record, and one human sees one number." Not selected: "Relay only; never reveal" (offered as the second choice); "The campus's own means (as built)". *The hand's reading: three units. SH-3a hides a reporter's number from every operator surface and every export (the hand's decision, told in the question). EM-1c builds the relay (a named human's text goes out through the send path under the texter ladder's own authority; the number is never rendered) and the reveal (one named human, one number, sealed as an access fact in that human's name; the fact is visible to her at her own door when it exists). The typed reason passes the person-data belt inside the seal function, and for a paged emergency card the panel offers a preset reason so that typing never delays a call-back (challenger door 4839's finding on S-08). The reveal is witnessed only as strongly as the operator's seat is: it is refused where no witnessed session exists. The new word's cell is enacted under ruling 151; its sentences are his (ruling 201). On a real campus the relay and reveal exist only after the SMS wire is his activation.*
<!-- END ruling 203 -->

OWED: no test found

**ruling 218 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:560-578`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 218 | exchange/RULINGS_2026-09-30.md:560-578 -->
## Founder ruling 218 — Q21 — consolidated first recommendation selected

Recorded 2026-10-01T23:00:11.644669+00:00. User reply item: `["request_user_input_async","call_WXomU5GYRI6mtq9OnLHxUOwp",0]`. This is the complete received question and answer, verified against the saved v2 dispatch.

### Question, whole

Outstanding Q21 — ruling 218 is reserved for your answer. A person writes that she is thinking of hurting herself, or that she was assaulted last night. Your answers of 14 September give her protected handling and, for a past assault, a distinct confidential route. Her own screen today shows only “call 911 or campus safety”. What does her screen show?

Evidence: BATCH 26 in exchange/QUESTIONS-SETTLEMENT-2026-10-01.md; reserved A-3; SETTLE-4835 D1–D2. This changes what the person is promised, so it requires your decision. My first recommendation gives her an immediately relevant resource; my second favors privacy from anyone watching her screen.

### Founder answer, whole

The resource for what she said (Recommended) — Beside 911, the page names the resource that fits: a crisis line for self-harm, a confidential resource for a past assault. Built now on draft sentences with empty slots; each campus fills the slots at seating. The ambitious road. Cost: the page then shows what kind of thing she wrote, to anyone looking at her screen; the sealed record still carries no class word.

### Execution scope and next duty (hand’s interpretation)

EM-1 and the protected-support/copy owners must prepare the relevant crisis or confidential resource beside the emergency route, using draft slots until campus seating. The chosen screen-observer disclosure tradeoff is acknowledged; sealed records retain their existing no-class-word protection. Actual outward words, campus resource values, complete route behavior and independent witnesses remain owed.

No actual sealed file is edited by this record. This answer does not lift any specific hold, authorize a real provider or paid run, activate recipients, grant outreach/deployment, or accept unimplemented behavior. Audit closure remains under ruling220.
<!-- END ruling 218 -->

OWED: no test found

**ruling 221 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:539-557`

<!-- BEGIN ruling 221 | exchange/RULINGS_2026-09-30.md:539-557 -->
## 221 · AUTOMATIC ASSISTANCE ON A TRUE UNCONFIRMED EMERGENCY-REPLY BASIS — Q28, 2026-10-01T22:45:03.482375+00:00

Founder answer received through the question tool. Exact questionItemId: `["request_user_input_async","call_eplrxXMLOJgn0sCpKMAnYWIG",2]`. Both question and selected answer below are copied from the actual user reply in this session; no option is inferred from preselection or elapsed time. Q21’s ruling218 remains reserved.

**The question, whole and verbatim:**

Q28 — Outside a proved applicable receipt incident, an actual emergency reply still has no qualifying carrier observation at its registered wait boundary. Should this truthful unconfirmed-reply state qualify the automatic safety-desk ladder, or stay on complete human/backup handling for this state?

Returned text alone is insufficient. The predicate requires a retained actual attempt or recorded possible-entry boundary, exact scope/correlation and an authoritative retained wait origin. The plan must specify and witness any permitted acceptance-observation fallback without claiming it was the original entry time. A late worker cannot start another wait, reset an earlier occurrence deadline or turn missing evidence into delivery, failure, rendered deflection or human action. Attempts lacking that origin retain human/overdue duties while transport recovery resolves the fact. The registered120seconds is not itself authorization and R189's contact cadence is separate.

Evidence: R182 selects the automatic ladder after a carrier observation; applicable incidents and authenticated explicit failure have separate dispositions. The remaining choice concerns only missing evidence outside an applicable incident. The independent policy and question-text doors found this prospective choice ready.

**The founder’s selected answer, whole and verbatim:**

First recommendation (Recommended) — automatic assistance on the true unconfirmed basis (ambitious). Allow a separately validated and sealed unconfirmed-reply predecessor after the registered wait, with the human first rung, earlier deadlines, standing authority, selected destination/template and no-duplicate recovery. Person benefit: unreliable transport evidence does not leave the person dependent solely on staff availability. Person cost: a reply may have arrived despite the missing receipt, causing extra intervention, responder burden and disclosure to additional authorized responders. Exact episode identity, scope and applicable damping must bound that effect.

**Execution reading and retained bounds:** This selects Q28’s first road only. The plan may qualify a separately validated and sealed unconfirmed-reply predecessor after the registered wait outside a proved applicable receipt incident, retaining every predicate and person-cost disclosure in the whole question/answer. Actual retained attempt or possible-entry boundary, exact correlation/scope and authoritative wait origin are required; fallback provenance, human first rung, earlier deadlines, standing destination/template authority, damping and no-duplicate recovery must be specified and independently witnessed. A late worker cannot reset the clock or turn missing evidence into a receipt or human act. Missing origin still carries human/overdue duties. R189’s cadence remains distinct from the provisional120-second wait. This policy selection neither supplies missing mechanisms nor proves a current episode. It does not authorize a real recipient/provider, paid run, general activation, sealed edit or held landing. Applicable-incident and authenticated-explicit-failure dispositions remain separate.

TL-1/EM-1 and the relevant safety-desk/episode owners carry the exact selected predicate into their complete plans, with different source/witness/checker roles and a plan door that challenges the interpretation. ACT/LED show the mechanism and real-seating prerequisites honestly. Q21/Q23–27/Q29 remain unanswered; Q22 remains cost-gated; the unsent Q30 draft is not answered by this selection.
<!-- END ruling 221 -->

OWED: no test found

**ruling 222 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:581-603`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 222 | exchange/RULINGS_2026-09-30.md:581-603 -->
## Founder ruling 222 — Q23 — consolidated first recommendation selected

Recorded 2026-10-01T23:00:11.644669+00:00. User reply item: `["request_user_input_async","call_WXomU5GYRI6mtq9OnLHxUOwp",1]`. This is the complete received question and answer, verified against the saved v2 dispatch.

### Question, whole

### Q23 — one simulated contact must not become two when its receipt store is substituted

**Question:** Our emergency-handoff rehearsal remembers a contact in a local receipt file. Today a second fresh file can be initialized with the same store identity, so that file can record a second simulated contact for the same attempt. The current contract deliberately promises durability inside one file and freezes that fake. Should Phase 1 also prove that substituting the file cannot restart the same attempt?

**Evidence:** contract §7 lines 118–126 and its model limit at line 185; `handoff_fake.py::initialize_fake_store` lines 162–208 accepts a supplied UUID and makes per-file keys; `HANDOFF-2026-09-29-cut-c-performer.md` FF5; sweep block 06. Root checked current declarations. No new duplicate-contact experiment ran in this continuation.

Exact proposed wording: [reviewed contract package](~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/CONTRACT-4650-CHOICES-2026-10-01-r2-DRAFT.md).

### Founder answer, whole

**Bind the store and prove refusal (Recommended).** First recommendation and ambitious road: within each declared fixture, enroll one durable store identity before work starts and detect distinct-file substitution before a worker opens it. The proposed guarantee covers a second file, copied replacement or fresh replacement whose file identity can be distinguished, with enrollment retained independently. It excludes in-place content rollback, indistinguishable file-identity reuse, enrollment rollback and substitution racing an open transaction. Preserve uncertain attempts and their original identities across restart. Exact proposed amendment A below. Person cost: a mismatch stops automatic progress and leaves a visible task for reconciliation, so human help must continue while the store is repaired. Phase 1 waits for the new witnesses. This strengthens the rehearsal's evidence; it does not prove a real provider's behavior or security against a hostile host.

### Execution scope and next duty (hand’s interpretation)

The governed-handoff contract plan selects exact reviewed amendment A in CONTRACT-4650-CHOICES-2026-10-01-r2-DRAFT.md. Preserve its declared fixture, independent enrollment and distinguishable-file boundary and all exclusions. A mismatch stops automatic progress while visible reconciliation and human help continue. No full storage-disaster guarantee or hostile-host claim is added. Exact contract seating and independent source/witness qualification remain owed.

No actual sealed file is edited by this record. This answer does not lift any specific hold, authorize a real provider or paid run, activate recipients, grant outreach/deployment, or accept unimplemented behavior. Audit closure remains under ruling220.
<!-- END ruling 222 -->

OWED: no test found

**ruling 223 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:606-628`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 223 | exchange/RULINGS_2026-09-30.md:606-628 -->
## Founder ruling 223 — Q24 — consolidated first recommendation selected

Recorded 2026-10-01T23:00:11.644669+00:00. User reply item: `["request_user_input_async","call_WXomU5GYRI6mtq9OnLHxUOwp",2]`. This is the complete received question and answer, verified against the saved v2 dispatch.

### Question, whole

### Q24 — tell the operator what is wrong with a receipt without pretending a contact succeeded

**Question:** The contract says a receipt missing its original entry evidence becomes manual `backend_conflict`. The frozen fake currently reports only generic `conflict`, so the store truthfully records `outcome_unknown`. Both stop new contacts and keep recovery owed. Should we amend the fake's closed observation protocol so the operator can distinguish damaged receipt evidence from an otherwise unknown outcome?

**Evidence:** contract additive precision line 195 requires `backend_conflict/manual`; lines 122/126 define and freeze the protocol. `handoff_fake.py::_existing` returns bare conflict for several defects; migration `0127_governed_emergency_handoff.sql` lines 1131–1141 maps conflict to `outcome_unknown`. PR-121 records both roads. Root checked these exact paths and clauses. This is a diagnosis/contract question, not permission to resend.

Exact proposed wording: [reviewed contract package](~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/CONTRACT-4650-CHOICES-2026-10-01-r2-DRAFT.md).

### Founder answer, whole

**Distinguish the evidence failure (Recommended).** First recommendation and ambitious road: introduce a narrowly defined observation for invalid or missing receipt-entry evidence, with the matching manual reason `backend_conflict`. Ambiguous observations remain `outcome_unknown`; neither becomes successful delivery or deadline compliance. Exact proposed amendment B below. Person cost: an operator receives a more specific diagnosis but still has to reconcile it; Phase 1 gains new fake/store/recovery witnesses and migration work. No extra automatic retry is permitted.

### Execution scope and next duty (hand’s interpretation)

The governed-handoff contract plan selects exact reviewed amendment B in CONTRACT-4650-CHOICES-2026-10-01-r2-DRAFT.md. Add the narrow invalid/missing original-entry observation and backend_conflict manual diagnosis; ambiguous observations stay outcome_unknown. No success, deadline-compliance or resend follows. Closed-vocabulary, fake/store/recovery compatibility and independent witnesses remain owed before actual contract enactment or completion.

No actual sealed file is edited by this record. This answer does not lift any specific hold, authorize a real provider or paid run, activate recipients, grant outreach/deployment, or accept unimplemented behavior. Audit closure remains under ruling220.
<!-- END ruling 223 -->

OWED: no test found

**ruling 224 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:631-653`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 224 | exchange/RULINGS_2026-09-30.md:631-653 -->
## Founder ruling 224 — Q25 — consolidated first recommendation selected

Recorded 2026-10-01T23:00:11.644669+00:00. User reply item: `["request_user_input_async","call_WXomU5GYRI6mtq9OnLHxUOwp",3]`. This is the complete received question and answer, verified against the saved v2 dispatch.

### Question, whole

### Q25 — a refused authority proof should have an explicit manual task reason

**Question:** A handoff episode can wait on the proof authorizing it. If that proof is refused, the current path makes no contact and exposes `proof_status=refused`, but the contract has no matching closed manual reason. The episode can remain waiting and be paged when its applicable deadline is overdue. Should it instead become an explicit manual task saying the authority proof was refused?

**Evidence:** contract §4 line 67 and additive precision line 203 define closed state/reason vocabulary. Current migration CHECK lacks `artifact_proof_refused`; `handoff.py` recognizes refused proof but its manualization follows the store's finite invalid reason. PR-121 E12 and PR-123 A4 preserve the limitation. Root checked the declarations. A replacement head can bind only an episode originally discovered awaiting the fold with null artifact; it is not a general exit for a pinned refused head.

Exact proposed wording: [reviewed contract package](~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/CONTRACT-4650-CHOICES-2026-10-01-r2-DRAFT.md).

### Founder answer, whole

**Name the refusal in the task (Recommended).** First recommendation and ambitious road: add `artifact_proof_refused` to the contract's finite reasons for eligible unconfirmed episodes; preserve human-confirmed episodes and existing absorbing manual reasons, and derive the diagnosis consistently in the store, progress proof and operator read. Show the person responsible what requires attention without suggesting a contact occurred. Exact proposed amendment C below. Person cost: a named operator must resolve a visibly blocked handoff; even a later replacement authority cannot automatically revive an episode already manualized for this refusal. Help therefore depends on human action until the incumbent confirmation route completes it. The amendment and red-first journey add work before the claim. Existing human confirmation remains available; pinned authority cannot be silently replaced.

### Execution scope and next duty (hand’s interpretation)

The governed-handoff contract plan selects exact reviewed amendment C in CONTRACT-4650-CHOICES-2026-10-01-r2-DRAFT.md. Add artifact_proof_refused for eligible unconfirmed episodes, preserve confirmed and absorbing manual states, and bind store/progress/operator diagnosis consistently. A later replacement authority does not automatically revive a manualized or pinned refused episode. Existing incumbent human confirmation remains. Exact contract seating and independent evidence remain owed.

No actual sealed file is edited by this record. This answer does not lift any specific hold, authorize a real provider or paid run, activate recipients, grant outreach/deployment, or accept unimplemented behavior. Audit closure remains under ruling220.
<!-- END ruling 224 -->

OWED: no test found

**ruling 246 (2026-10-11)** · source `exchange/RULINGS_2026-10-11.md:49-51`

<!-- BEGIN ruling 246 | exchange/RULINGS_2026-10-11.md:49-51 -->
**Ruling 246 — a never-rendered web distress card: a named human's recorded attempt may move it once it is older than the provisional clock.** Asked: "A web distress card whose page never confirmed the guidance render (a closed tab, a crash, an old bundle) stays held at 'engaged' with no page, no clock and no human. Ruling 126 lets a named human record their own contact attempt for a TEXTED card; it says nothing about this web card. Canon already requires a page and a clock, which the hand builds as ordinary engineering. May a named human's recorded attempt also move such a web card?" He took the option offered first: "Yes, once it is older than the provisional clock (Recommended)" — "After the new sweep pass finds and pages such a card (N minutes, provisional under ruling 72; 2 minutes matches ruling 189), ruling 126's act applies to it exactly as to a texted card: a named human records their own attempt, the hold moves to contact-attempted by a human act, §5.8's order holds, D-045's 'human-completable' is met. The machine never asserts the contact.". Not selected: "No: page and clock only; the card stays uncloseable until the surface re-confirms"; "Decide later; build the page and the clock now".

*The hand's reading:* one unit (J6): a sweep pass for `engaged` web cards with no render older than N (N provisional under ruling 72, first value 2 minutes per ruling 189), a clock on a claimed owner, EM-1 landed, and ruling 126's act widened to such a card past N; the hand's earlier reading "no widened eligibility" is superseded for this card by his word.
<!-- END ruling 246 -->

kept by: test_overlay_release.py NeverRenderedWebCardIsOwnedAndEnds; test_overlay_release.py NeverRenderedWebCardIsOwnedAndEnds::test_W_J6_14_a_claimed_owner_SILENT_on_a_still_ENGAGED_card_is_escalated; test_overlay_release.py NeverRenderedWebCardIsOwnedAndEnds::test_W_J6_9_a_card_with_NO_web_report_is_neither_TAKEN_nor_ATTEMPTED_at_any_age; test_overlay_release.py NeverRenderedWebCardIsOwnedAndEnds::test_a_WEB_card_whose_page_NEVER_CONFIRMED_the_guidance_is_PAGED_OWNED_and_ENDED_by_a_HUMANS_OWN_ATTEMPT; test_overlay_release.py SmsDistressCardIsSeenByTheHumanOnCall::test_A_PERSON_WHO_TEXTS_A_DANGER_WORD_is_PAGED_and_OWNED_and_the_RECORD_says_she_CANNOT_yet_be_CLOSED (+6 more)

**ruling 302 (2026-10-16)** · source `exchange/RULINGS_2026-10-16.md:37-39`
index class: STANDING, kind WALL; included on its own words

<!-- BEGIN ruling 302 | exchange/RULINGS_2026-10-16.md:37-39 -->
## 302 — Complete Phase 1 paging software; qualify carrier reach before real use

The founder selected “Complete software loop now; carrier before real use (Recommended)”. Phase 1 completes the software alert loop with named primary and backup, honest delivery and acknowledgement states, timeout escalation, restart recovery and recorded manual fallback, proved with fictional drills. Actual carrier integration and physical reach verification are explicit Phase 2 prerequisites before real use. A database row does not establish that a human was told. No provider account, credential placement, paid act or reachable-person act is authorized by this choice.
<!-- END ruling 302 -->

OWED: no test found for the whole; in part (reading): test_page_delivery_journeys.py EscalatedAfterHours::test_J2_backup_is_paged_then_a_witnessed_seat_ACKNOWLEDGES (part, by its name: the backup is paged and a seat acknowledges) | test_page_delivery_journeys.py ManualPathAnyHour::test_J3_nobody_answers_and_a_NAMED_seat_records_the_MANUAL_PATH (part, by its name: a named seat records the manual path; restart recovery is not in these names)

**ruling 322 (2026-10-29)** · source `exchange/RULINGS_2026-10-29.md:69-80`

<!-- BEGIN ruling 322 | exchange/RULINGS_2026-10-29.md:69-80 -->
## 322 · The four substitute decisions are ratified

His choice in round 3: “Ratify all four now (Recommended)”.

The four policy forks that substitute founders decided on his behalf on 2026-10-25 become his rulings as of 2026-10-29, recorded as ratified:

- Q-001: every inbound text message other than a consent word or INFO, with HELP included, has a named owner from the moment it arrives, and danger is paged at once, at any hour;
- Q-002: the paging event words page.delivery_attempted, for an act of the system, and page.manual_fallback_recorded, for an act of a person, stand;
- Q-003: the web report door takes the same owner and the same bound as the text door, as one rule keyed on the card and never on the channel;
- Q-004: one bounded additional test agent, the thirteenth, for the EM-2 re-cut, which had already run its course.

Nothing beyond these four is ratified, and the ratification authorizes no real use. No ruling is named as overruled.
<!-- END ruling 322 -->

OWED: no test found for the whole; in part (reading): the two event words of its second item stand in 4 test file(s), test_human_act_actor.py, test_migrations.py, test_page_delivery.py, test_page_delivery_journeys.py (word search by program); the named owner from arrival and the web door's same bound: not established

**ruling 349 (2026-10-31)** · source `exchange/RULINGS_2026-10-31.md:83-89`

<!-- BEGIN ruling 349 | exchange/RULINGS_2026-10-31.md:83-89 -->
## 349 · A text that says only HELP holds and pages

His choice in batch 3: “Hold and page (Recommended)”.

A text consisting of the single word HELP now belongs to the class that ruling 127 (exchange/RULINGS_2026-09-30.md:43) holds and pages, since a false alarm wastes some minutes of an operator's time whereas a missed one can cost someone their safety. That extends ruling 127 by one word: the class gains a member and loses none, so a protection grows and no promise is cut back.

The orchestrator, with a substitute founder, settles what remains open from the substitutes' earlier questions, namely the coalescing unit, the clock for a response and the clock for an appeal, under his directive of 2026-10-26 as ruling 340 enacts it and inside the limits of rulings 340 and 359.
<!-- END ruling 349 -->

kept by (reading; the test does not cite it): test_sms_inbound.py ReservedWordTextIsHeldAndPaged::test_the_HELP_KEYWORD_keeps_its_REPLY_and_a_TEXT_that_is_ONLY_HELP_is_HELD_LANED_SEALED_and_PAGED (the whole behaviour, by its name: the name says a text that is only HELP is held, laned, sealed and paged)

**ruling 379 (2026-11-12)** · source `exchange/RULINGS_2026-11-12.md:40-52`

<!-- BEGIN ruling 379 | exchange/RULINGS_2026-11-12.md:40-52 -->
## 379 · Distress at cap

Question, first sentence: On main today, when a campus text line is at its limit (20 a minute), a text saying SOS, 911 or a danger phrase gets the call-911 reply at once and is told it is queued, but no hold is placed and nobody is paged until the queue reaches it: about 65 seconds behind ordinary traffic, longer without limit behind a flood of distress-worded texts, and with no limit at all if the queue worker is not running (the deploy plan defers it).

Chosen: Page on the queue (Recommended)

Description: Every beat (30 seconds) on-call gets one page saying how many distress texts are waiting in the queue, coalesced as your ruling 128 orders. Cards are still filed at the limit, the queue worker is always started, and the sentences that say 'held and paged at once' are corrected. A flooder gets one page per beat and no extra cards.

Not chosen: Hold at submit
Not chosen: Separate distress limit
Not chosen: As today, stated plainly

Full text as shown: exchange/DIALOG_2026-11-12.md:25-45
<!-- END ruling 379 -->

OWED: no test found

# The front door under load: floods, queues and quarantine

**ruling 160 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:282-286 + 296-296`

<!-- BEGIN ruling 160 | exchange/RULINGS_2026-09-30.md:282-286 | part 1 of 2 -->
## 160 · THE FLOOD QUEUE IS NEVER DELETED FROM: A DRAINED ROW IS MARKED AND ITS WORDS REMOVED — RULED 2026-09-30 (Q39)
**Asked:** "Once the app runs under its restricted database role (Gate A), it cannot delete from the flood queue: after a flood, queued reports never reach an operator and every new report on that channel is refused and not stored. The gap list rates it P0 at Gate A; it is latent today. It was put to you on 26 and 28 September without an answer, and the ledger row stays RED until it is decided. How may the queue be emptied?"
**Selected: "Never delete; mark and scrub (Recommended)".** *As offered:* "A drained queue row is marked done and the person's words are removed from it in the same transaction. The runtime still cannot delete any record, which keeps your migration's own promise. Cost: every reader of the queue must agree on what "active" means. The held "guidance was shown" record for a queued web report is then built the same honest way."
**Not selected:** "One narrow delete operation" (offered as the second choice); "Grant delete on that table"; "Keep the hold".
*The hand's readings of 157–160 are not yet written: the session's usage limit ended the turn. The next hand writes them, by a dated line, before acting on any of the four.*
<!-- END ruling 160 -->

<!-- BEGIN ruling 160 | exchange/RULINGS_2026-09-30.md:296-296 | part 2 of 2 -->
*160 — the hand's reading:* two units, in order. First the queue: a drained row is marked terminal and the person's words are removed from it in the same transaction as its transfer; the restricted role gains no DELETE on any table of the record; every reader of the queue reads "active" the same way; a missing permission is never filed as poison. Then the queued web report's "guidance was shown" record, built as the admitted path's is — a receipt the browser posts back, bound to the queue row and carried to the report by the drain in its own transaction — never sealed merely because a server computed guidance. The hold on overflow maintenance and on queued render and drain authority is lifted to exactly this extent.
<!-- END ruling 160 -->

OWED: no test found
changed by: extended by ruling 172 (a maintenance role removes old finished rows) and ruling 174 (the same for the quarantine)

**ruling 172 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:374-376`

<!-- BEGIN ruling 172 | exchange/RULINGS_2026-09-30.md:374-376 -->
**Ruling 172 — retention of finished flood-queue rows.** He took the option offered second: "Maintenance role removes old rows (second)" — "A named maintenance role, not the runtime, removes finished rows older than a provisional age (ruling 72). Needs a new grant and a new provisional number now."

*The hand's reading:* OV-1 stands as planned (the runtime holds no DELETE; a drained row is marked and scrubbed). A further unit, OV-3, adds a named maintenance role that holds DELETE on `spine.intake_overflow` for finished rows older than a provisional age only — never an active row, never a row with words — with the provisional number named for his ratification (ruling 72), the grant in a migration in the stack's queue, and a witness that the role cannot remove an active row. The lane column (`priority`) stays on the finished row until removal. Nothing in this ruling lets the runtime delete.
<!-- END ruling 172 -->

OWED: no test found

**ruling 173 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:378-380`

<!-- BEGIN ruling 173 | exchange/RULINGS_2026-09-30.md:378-380 -->
**Ruling 173 — the time a queued deflection's seal claims.** He took the option offered second: "Extend the payload with the render time" — "The seal carries the true render moment. It reopens migration 0127's source check, which is an instrument change with its own register entry and bypass door, and it delays OV-2."

*The hand's reading:* OV-2's admitted payload gains the render moment (the queue row's `rendered_at`, ruling 132's clock), so a queued report's seal carries when the guidance was shown, as canon §5.8 says ("timestamp, classification, exactly what the reporter was told"). Migration 0127's source check is reopened for exactly that field, as an instrument change: a register entry, an ordinary door and a bypass door (rulings 64, 89). The OV plan gets an errata for OV-2 before its witnesses are written; OV-1 is unchanged.
<!-- END ruling 173 -->

OWED: no test found

**ruling 174 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:382-384`

<!-- BEGIN ruling 174 | exchange/RULINGS_2026-09-30.md:382-384 -->
**Ruling 174 — the quarantine's copy after a re-admission.** He took the option offered first: "Scrub on re-admission (Recommended)" — "In the re-admission's own transaction the quarantine row is marked and its words removed, once the report exists — ruling 160's principle applied one table over. A separate small unit after OV-1, with its own witness."

*The hand's reading:* a unit QR-1 after OV-1: `readmit_quarantined` marks the quarantine row and removes the person's words and contact from `staging_row` in the same transaction that makes the report, so the words live only in the report's shreddable home; the export and every reader of the quarantine are re-read for what they show after; a witness red first. Nothing is deleted.
<!-- END ruling 174 -->

OWED: no test found

**ruling 212 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:498-498`

<!-- BEGIN ruling 212 | exchange/RULINGS_2026-09-30.md:498-498 -->
**Ruling 212 — the front door's claim order under a flood (B-2; ruling 3 of 2026-09-02).** He took the option offered first: "A guaranteed share (Recommended)" — "Every other claim goes to the longest-waiting overdue report: the ordinary report is claimed in window 3 and the emergency-worded one in window 5, as today. Built now as an alternation held in each process's memory, with a witness run on several processes; the stored turn follows as a migration and is required before the Phase 1 claim. The ambitious road. Cost: the in-memory form was measured on one process only and sits against the damper's own 'no new state' note." Not selected: "Oldest first past the bound" (offered as the second choice); "Wait for the stored turn". *The hand's reading: FD-1 (lane M) builds the alternation in each process's memory with a red-first witness on several processes and its limits named in code beside the damper's "NO NEW STATE" note; FD-1b (the stack) builds the stored per-channel turn and is a Phase 1 row; canon's §5.0 step (4) sentence is enacted under ruling 198. B-2 is closed.*
<!-- END ruling 212 -->

OWED: no test found
changed by: narrowed by ruling 378 (a waiting distress text never yields its turn)

**ruling 264 (2026-10-13)** · source `exchange/RULINGS_2026-10-13.md:19-19`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 264 | exchange/RULINGS_2026-10-13.md:19-19 -->
**264 — Item 49, AC-5's ordering clause.** Question: "Item 49, AC-5's ordering clause: every low-confidence-language card that lands on its deadline queues behind an earlier ordinary card, because migration 0114 deliberately did not widen the degraded signal; the ratified floor says zero inversion. Which yields?" Selected: **"Widen 0114's signal for LEP landings (Recommended)"** — "A card landed for low-confidence language feeds the degraded signal, so the person who may not read the notice's language gets the priority the floor promised. The floor's words stand; the campaign re-measures."
<!-- END ruling 264 -->

OWED: no test found

**ruling 378 (2026-11-12)** · source `exchange/RULINGS_2026-11-12.md:27-38`

<!-- BEGIN ruling 378 | exchange/RULINGS_2026-11-12.md:27-38 -->
## 378 · Claim order

Question, first sentence: Your ruling 212 gives every other queue claim to the oldest overdue ordinary report.

Chosen: Distress never yields (Recommended)

Description: The overdue turn is skipped whenever a distress text is waiting. Ordinary reports keep their guaranteed share against ordinary floods (the case you ruled on); a distress-worded flood can still delay them. One cure round, new witnesses, then doors.

Not chosen: Land it as ruled
Not chosen: Hold the unit

Full text as shown: exchange/DIALOG_2026-11-12.md:7-23
<!-- END ruling 378 -->

OWED: no test found

# Reports, cards and the work

**ruling 1 of 2026-09-02** · source `exchange/RULINGS_2026-09-02.md:5-5`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 1 of 2026-09-02 | exchange/RULINGS_2026-09-02.md:5-5 -->
1. **F-009 — how a ride-back reply reaches its card: RULED (A), the token link.** An opaque per-ask token link on the existing `/n/{token}` pattern; a page asks the leaf's ratified question; Yes/No seals confirmed or negative against the card the token names. Unblocks arcs 4b, 4c, 4d and the reporter's return. The per-leaf ride-back questions are a governed send class: HIS seating act, still owed (the sentences sheet).
<!-- END ruling 1 of 2026-09-02 -->

OWED: no test found

**ruling 2 of 2026-09-02** · source `exchange/RULINGS_2026-09-02.md:6-6`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 2 of 2026-09-02 | exchange/RULINGS_2026-09-02.md:6-6 -->
2. **F-010 — the machine-routed card's class for verification: RULED (A), routing seals the leaf.** `route/apply.py::route_card` seals the leaf it routed on into `route.resolved`'s payload; attestation reads it when no ratification exists and records the class as machine-selected; a ratification always wins. Unblocks the machine path's ending.
<!-- END ruling 2 of 2026-09-02 -->

OWED: no test found for the whole; in part (reading): names the decision by its fork id F-010, not by ruling number (program search): test_route.py RouteSealAndStateTest; test_route.py RouteSealAndStateTest::test_ALL_THREE_branches_SEAL_the_leaf_and_the_run_OVERRIDE_NEITHER; test_session_tool.py (module text); test_verification.py (module text); test_verification.py Attestation; test_verification.py Attestation::_triaged_card; test_verification.py Attestation::test_UNKNOWN_cannot_inherit_a_class_and_neither_can_a_card_with_NO_LEAF; test_verification.py Attestation::test_a_MACHINE_ROUTED_card_attests_on_the_leaf_it_was_ROUTED_ON; test_verification.py Attestation::test_a_card_NOT_at_work_done_is_REFUSED_in_the_stores_own_sentence
changed by: residue ruled by ruling 22 of 2026-09-02

**ruling 5 of 2026-09-02** · source `exchange/RULINGS_2026-09-02.md:14-14`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 5 of 2026-09-02 | exchange/RULINGS_2026-09-02.md:14-14 -->
5. **F-007 — RULED (A):** a proxy acknowledgment OPENS the resolve track; the on-behalf close fires `resolve_ack` exactly as the assignee's own ack does; attribution stays the dispatcher's per 0122's seal.
<!-- END ruling 5 of 2026-09-02 -->

OWED: no test found for the whole; in part (reading): test_console_dispatch.py Dispatch::test_the_ON_BEHALF_close_is_the_DISPATCHERS_own_sealed_act (part, by its name: attribution stays the dispatcher's; that a proxy acknowledgment opens the resolve track is not in the name)

**ruling 6 of 2026-09-02** · source `exchange/RULINGS_2026-09-02.md:15-15`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 6 of 2026-09-02 | exchange/RULINGS_2026-09-02.md:15-15 -->
6. **F-008 — RULED (A):** on a no-CMMS campus our own `close_work_order` finishes the work with a TYPED CAUSE that says the work is done, walking `resolve_work_done` as their record's close does; a plain lease release still walks nothing.
<!-- END ruling 6 of 2026-09-02 -->

OWED: no test found for the whole; in part (reading): names the decision by its fork id F-008, not by ruling number (program search): test_console_dispatch.py (module text); test_console_dispatch.py Dispatch; test_console_dispatch.py Dispatch::test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings; test_human_act_actor.py (module text); test_workorder.py WorkOrderTest::test_OUR_OWN_DONE_close_BEFORE_the_ack_is_WALKED_by_the_ack; test_workorder.py WorkOrderTest::test_OUR_OWN_close_BEFORE_the_ack_walks_NOTHING_the_F008_guard; test_workorder.py WorkOrderTest::test_a_HUMAN_seat_named_like_the_POLL_cannot_walk_the_card_with_a_RELEASE; test_workorder.py WorkOrderTest::test_an_OWN_close_with_a_DONE_cause_walks_resolve_work_done_and_a_RELEASE_walks_nothing

**ruling 22 of 2026-09-02** · source `exchange/RULINGS_2026-09-02.md:39-41`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 22 of 2026-09-02 | exchange/RULINGS_2026-09-02.md:39-41 -->
22. **F-010 (A)'s backfill residue** — he asked for the deep comparison of the human door and the backfill from `ai_runs`, second- and third-order consequences, with AI's coming reliability acknowledged, and then a recommendation. (Given in the conversation; his ruling follows it.)
   → **RULED: NEITHER NOW; MAKE IT PROVABLE.** F-010 (A)'s arc also seals the routing run's reference beside the leaf; attestation's refusal on a leafless card names the gap and the remedy as his; if such a card ever appears, the backfill is the cure, built then as its own doored arc; the human door for these cards is not built.
   The third residue that door named — Q14's widening, (A) or (B), once the pin is re-authored — was NOT asked: ruling 17 made it contingent on the re-authored pin; it returns to him with the count of what would red when that lands. Recorded 2026-09-02 after a second records door refused the draft that counted the residues as two.
<!-- END ruling 22 of 2026-09-02 -->

kept by: test_full_loop_rehearsal.py FullLoopRehearsal::test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE; test_route.py RouteSealAndStateTest::test_ALL_THREE_branches_SEAL_the_leaf_and_the_run_OVERRIDE_NEITHER; test_verification.py Attestation::test_a_MACHINE_ROUTED_card_attests_on_the_leaf_it_was_ROUTED_ON; test_verification.py Attestation::test_a_PRE_ARC_routing_seal_carries_NO_leaf_and_is_still_REFUSED [some give the number without its date; the date is read from context]

**ruling 74 (2026-09-24)** · source `exchange/RULINGS_2026-09-24.md:510-544`

<!-- BEGIN ruling 74 | exchange/RULINGS_2026-09-24.md:510-544 -->
## 74 · THE ROUTED-UNASSIGNED CLOCK IS THE SEALED ack_deadline; OVERRIDE-ROUTED CARDS FALL TO THE 240-MINUTE ROW — RULED 2026-09-24

**Asked:** "D-9b · A routed card that no dispatcher assigns has no clock on main: it sits at
(active, owner_assigned) until a human notices. The arm is engineering (a fourth arm in
escalation.sweep_stale on an existing literal; no migration). The clock's value is yours by
the code's own record ("widening a ratified clock's scope over a pre-existing population
needs his word", escalation.py:82-83). Which clock runs?"

**Selected:** "(i) the sealed ack_deadline; the 240-min row for overrides (Recommended)" —
"route_card already seals ack_deadline per urgency at routing from the graph's policy node
(§5.2: "acknowledgment clocks start at assignment"); the arm escalates where it has passed;
no migration; the sealed value gets its first reader. Override-routed cards carry no sealed
deadline and fall to the ratified 240-minute row, named in the payload as the clock that
ran. It stands on the sealed-versus-typed ack_deadline mark on your sheet
(assign/store.py:207-213), so it is a reading of §5.2. Reversible: the arm's WHERE clause is
the only line that differs."

**Not selected:**
- "(ii) widen the ratified 240-minute row" — "waiting_card_escalation (240 min, migration
  0115) widened to (active, owner_assigned) by birth age. A ratified number, no migration;
  blind to urgency: an urgent card waits four hours where seed #12 says thirty minutes."
- "(iii) a new policy key" — "A new number and a migration behind 0124; doubly gated, and
  the slowest to reach main."

**Amends or narrows:** Gives the word `escalation.py:82-83` (the 4AM council's R-1)
requires: the `ack_deadline` that `route_card` seals in `route.resolved` is the clock of a
routed card nobody assigns, and the fourth arm of `sweep_stale` escalates on it
(`kind='card_waiting_owner_assigned'`, literal `report.stale_escalated`); an override-routed
card, which carries no sealed deadline, falls to the ratified `waiting_card_escalation` row
of migration 0115 (240 min), and the payload names which clock ran. This is his reading of
§5.2 for this arm; the sealed-versus-typed `ack_deadline` mark on his sheet is his and is
not touched by the hand. No ratified number changes; no migration. Design:
`exchange/journey2-wiring-2026-09-24/DESIGN-INVESTIGATION.md` §3.2, §5.

**Interest:** not named to him. The hand's interest is that Journey 2's arm can ship armed.
<!-- END ruling 74 -->

kept by: test_stale_clock.py StaleClock; test_stale_clock.py StaleClock::test_a_ROUTED_card_nobody_ASSIGNS_escalates_on_its_SEALED_ack_deadline; test_stale_clock.py StaleClock::test_an_OVERRIDE_routed_card_falls_to_the_RATIFIED_240_minute_row

**ruling 75 (2026-09-24)** · source `exchange/RULINGS_2026-09-24.md:546-571`

<!-- BEGIN ruling 75 | exchange/RULINGS_2026-09-24.md:546-571 -->
## 75 · THE WORK-ORDER ORGAN WITHHOLDS ELEVATED CARDS AND COUNTS THEM — RULED 2026-09-24

**Asked:** "D-9c · On the machine path an elevated card never reaches routing (it is refused
into routing_exception); it reaches active only by a named human's override. §5.0(iii) says
non-urgent elevated pushes are timing-decorrelated to the campus's work-order cadence and
urgent ones fall to shield-officer judgment; neither the cadence value nor the seat exists
in any migration, and elevated sits on the routine clock by your D-136 boundary. Does the
work-order organ draft for elevated cards now?"

**Selected:** "(b) hold; count them and make the wait visible (Recommended)" — "The organ
withholds and counts elevated cards; the routed-unassigned clock (D-9b) makes the wait
visible to a named human; nothing about such a case leaves our store on that path until the
cadence and the seat exist. The count is in every beat."

**Not selected:**
- "(a) draft the minimal packet now" — "Reads the human override as the "recorded human
  ruling" the urgent branch names, on the view that our own store is not one the implicated
  chain reads on a Phase-1 campus. Faster; stands on a reading of §5.0(iii) the hand is not
  sure of."

**Amends or narrows:** Nothing: §5.0(iii) and the D-136 boundary are applied. The ninth
worker organ (`_draft_work_orders`) withholds every elevated card, counts the withheld in
each beat's record, and drafts nothing for them until the work-order cadence value and the
shield-officer seat exist in a migration — both his to create, neither asked today.

**Interest:** not named to him. The hand has none; (b) is the smaller build.
<!-- END ruling 75 -->

kept by: test_workorder.py WorkOrderTest; test_workorder.py WorkOrderTest::test_the_BEAT_WITHHOLDS_an_ELEVATED_card_a_human_placed
changed by: the seat question it left is answered by ruling 140

**ruling 115 (2026-09-25)** · source `exchange/RULINGS_2026-09-25.md:54-55`

<!-- BEGIN ruling 115 | exchange/RULINGS_2026-09-25.md:54-55 -->
## 115 · MACHINE-`done` STAYS — RULED 2026-09-25 (02:39 IST), through the question tool (Monday's item 1, brought forward)
*Asked:* "The store still accepts a machine `done` (actor `system_job`) with no `actor_ref`; the console always seals the signed-in operator. Must `work_done` only ever be asserted by a named human?" **Selected: "Keep the machine's done"** (the hand had recommended the other). *As offered:* "A `system_job` may assert `work_done` with itself named as the actor; the proof records that no human asserted it. Cheaper; the promise is weaker." *The hand's reading: the promise is fixed by his word; the two clauses of it are engineering the hand owes — the actor named as `system_job` on the sealed event, and the proof's record that no human asserted the completion — witnessed, red first, as a unit; the console's human seal is unchanged.*
<!-- END ruling 115 -->

kept by: test_console_dispatch.py Dispatch::test_the_CLOSE_route_seals_the_SESSIONS_human_and_refuses_like_its_siblings; test_workorder.py WorkOrderTest::test_a_MACHINE_DONE_seals_system_job_and_the_VERIFIED_PROOF_says_NO_HUMAN_asserted_it (+1 more)
changed by: put again and kept by ruling 217

**ruling 117 (2026-09-25)** · source `exchange/RULINGS_2026-09-25.md:60-61`

<!-- BEGIN ruling 117 | exchange/RULINGS_2026-09-25.md:60-61 -->
## 117 · G-4'S OUTSIDERS RE-ENTER TRIAGE — RULED 2026-09-25 (02:39 IST), through the question tool (Monday's item 3)
*Asked:* "A reporter outside the campus (no dispatched audience) has no path today; a reopened card had no exit until U11i (in cure now). What is an outside reporter promised?" **Selected: "Re-enter triage" (recommended).** *As offered:* "Build the reporter-facing branch: a card with no dispatched audience re-enters triage with the reporter told so, on U11i's return as its base once the cure lands; the reporter is never left with silence. One unit after U11i."
<!-- END ruling 117 -->

kept by: test_journey_1_member_reports.py JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG; test_verification.py Attestation::test_a_card_RE_ENTERED_by_the_ACT_attests_on_its_FRESH_ratification (+2 more)

**ruling 118 (2026-09-25)** · source `exchange/RULINGS_2026-09-25.md:63-64`

<!-- BEGIN ruling 118 | exchange/RULINGS_2026-09-25.md:63-64 -->
## 118 · THE ZERO-AUDIENCE REST — RULED 2026-09-25 (02:39 IST), through the question tool (Monday's item 4)
*Asked:* "The law can become true when the last in-flight blocker leaves flight without serving (a recall) and no evaluator runs. What does 'protected' promise when nobody was left to protect?" **Selected: "Rest only when nothing is in flight" (recommended).** *As offered:* "A card whose audience count is zero after `protect_complete` rests as `resolved_pending_proof` only when no draft is armed and no recall is in flight; otherwise it stays active and says why (evaluate on every act, U11f part 2's shape). The proof never claims protection that a recall undid."
<!-- END ruling 118 -->

kept by: test_terminal_organ.py TheTerminalHolds; test_terminal_organ.py TheTerminalHolds::test_a_ZERO_AUDIENCE_card_RESTS_only_with_NOTHING_ARMED_and_SAYS_WHY; test_terminal_organ.py TheTerminalHolds::test_a_ZERO_AUDIENCE_card_WAITS_on_a_RECALL_IN_FLIGHT_then_RESTS_and_its_PROOF_claims_NO_REACH (+1 more)

**ruling 134 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:89-93`

<!-- BEGIN ruling 134 | exchange/RULINGS_2026-09-30.md:89-93 -->
## 134 · A REPORTER'S NO REOPENS THE WORK — RULED 2026-09-30 (Q13)
**Asked:** "The reporter is asked whether the fix held and answers No. What happens to the card?"
**Selected: "The work reopens (Recommended)".** *As offered:* "The No is sealed, the card returns from work-done to in-progress with the reporter's answer visible to the operator and the maintainer, and after the next fix the reporter is asked again. After a second No the card escalates to a named human (a provisional count). One new edge in the state model and one word; the simplest true reading of 'reopens'."
**Not selected:** "Scope splits" (offered as the second choice); "Held, with a clocked escalation"; "Held, as built tonight".
*The hand's reading: the ride-back's FF-C is answered with its option (b). The hand's interim of PR-134 — a No held with no exit — ends when this is built; the witnesses already committed for the ride-back assert that interim and are changed, by an agent that is not the builder, before the build begins. The count after which a card escalates is a provisional setting (72).*
<!-- END ruling 134 -->

kept by: test_human_act_actor.py HumanActActor::test_the_VERIFICATION_words_are_REFUSED_without_their_human_BY_NAME; test_statespec.py TestReopenEdge; test_verification.py RideBack; test_verification.py RideBack::_answered_no; test_verification.py RideBack::test_W_AT_the_ATTESTATION_is_REFUSED_while_the_reporter_can_answer_and_FALLS_THROUGH_otherwise (+5 more)

**ruling 135 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:95-99`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 135 | exchange/RULINGS_2026-09-30.md:95-99 -->
## 135 · THE WORD IS `verification.negative` — RULED 2026-09-30 (Q14); settles the two spellings in his ratified texts
**Asked:** "What is the sealed word for a reporter's No?"
**Selected: "verification.negative (Recommended)".** *As offered:* "As your fork ruling F-009 (A) and the sentence you seated on 2026-09-24 spell it. Shorter, parallel to verification.confirmed, and already in the words a reporter's page rests on."
**Not selected:** "verification.negative_received" (offered as the second choice: the spelling of the ratified verification map of D-058).
*The hand's reading: the word is ruled; its cell in the architecture's closed table is NOT written by this ruling. Told to him with the question: the hand brings the exact cell for his ratification by digest, and enacts it under ruling 95 (SR-12) only then.*
<!-- END ruling 135 -->

kept by: test_human_act_actor.py HumanActActor::test_the_VERIFICATION_words_are_REFUSED_without_their_human_BY_NAME; test_statespec.py TestReopenEdge; test_verification.py RideBack; test_verification.py RideBack::_answered_no; test_verification.py RideBack::test_W_AT_the_ATTESTATION_is_REFUSED_while_the_reporter_can_answer_and_FALLS_THROUGH_otherwise (+3 more)

**ruling 136 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:101-105`

<!-- BEGIN ruling 136 | exchange/RULINGS_2026-09-30.md:101-105 -->
## 136 · A NAMED OPERATOR APPROVES EACH ASK UNTIL STANDING AUTHORITY IS EARNED — RULED 2026-09-30 (Q15)
**Asked:** "Who authorizes each ask that goes to a reporter?"
**Selected: "Operator now; standing once earned (Recommended)".** *As offered:* "A named operator approves each ask, as the architecture's v1 says. After a provisional number of asks have gone out on a campus without a withdrawn or mis-sent one, asks go out on work-done under a template-bound standing authority. The threshold is a provisional setting you ratify; connecting any real SMS provider brings the question back to you first."
**Not selected:** "Operator approves each, always" (offered as the second choice); "Standing authority from the start".
*The hand's reading: the ride-back's FF-A is answered; the hand's presumed reading in PR-130 (option (A)) is confirmed and extended by the earned rung. The rung is not built until the per-ask route has landed and the threshold is ratified.*
<!-- END ruling 136 -->

kept by: test_verification.py RideBack; test_verification.py RideBack::test_E1_the_REPORTER_is_ASKED_and_a_YES_ends_the_card_through_the_VERIFIER (+1 more)

**ruling 137 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:107-111`

<!-- BEGIN ruling 137 | exchange/RULINGS_2026-09-30.md:107-111 -->
## 137 · TEXTERS ARE ASKED BY TEXT; WEB REPORTERS AT THEIR OWN STATUS DOOR — RULED 2026-09-30 (Q16)
**Asked:** "Which reporters are asked whether the fix held?"
**Selected: "Texters by text; web at their door (Recommended)".** *As offered:* "A reporter who texted is asked by text — and, before any real wire exists, only at a number the intake matched to a member. A web reporter finds the question waiting at their own status door when they return, with no outbound message at all. Built with the member's status door you put in scope in ruling 113."
**Not selected:** "Texters only" (offered as the second choice); "Also email web reporters".
*The hand's reading: the ride-back's FF-B is answered. The texted half is the unit in flight; the web half is a unit of the member's status door and is not built before that door exists.*
<!-- END ruling 137 -->

kept by: test_verification.py RideBack; test_verification.py RideBack::test_W_WHO_the_ask_is_REFUSED_where_the_reporter_is_not_ALONE_or_the_card_is_not_PLAIN (+1 more)
changed by: web half replaced by ruling 207 (email where a contact is on file)

**ruling 207 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:486-486`

<!-- BEGIN ruling 207 | exchange/RULINGS_2026-09-30.md:486-486 -->
**Ruling 207 — who asks the web reporter whether the fix held (ruling 137 reopened by the hand, and said so in the question).** He took the option offered first: "Email her, where a contact is on file (Recommended)" — "Once the member's door gives a web report its real author, the ask goes by email with the same one-tap answer, and waits at her door too. Canon already names 'reporter ride-back' as a send class. 'Handled' is then measured on the person served. Cost: one more email to a reporter; nothing changes before the member's door exists." Not selected: "Door first; email if unanswered" (offered as the second choice); "As ruled: at her door only". *The hand's reading: ruling 137's web half is superseded. Unit VR-4, after MB-2 (which gives a web report its real author): the ride-back ask goes by email under the reporter ride-back send class with the one-tap answer, through the same per-ask approval of ruling 136, and waits at her door as well. It rides the fake email wire until SES is his activation. The texted half of ruling 137 is unchanged.*
<!-- END ruling 207 -->

OWED: no test found

**ruling 217 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:510-510`

<!-- BEGIN ruling 217 | exchange/RULINGS_2026-09-30.md:510-510 -->
**Ruling 217 — who may assert the work done (ruling 115 put again).** He took the option offered first: "Keep it (Recommended)" — "A tracker's close may assert done; the record says no human asserted it; a named operator still approves the ask, and the reporter's own answer is what verifies. I no longer stand by my recommendation of 25 September: the person's answer measures 'handled' better than a staff click. Cost: a card can sit as 'done' on a machine's word until the reporter answers." Not selected: "Only a named human" (offered as the second choice). *The hand's reading: ruling 115 stands. The two clauses the hand owes under it stay owed as one unit (MD-2): the sealed event names `system_job` as the actor, and the proof records that no human asserted the completion.*
<!-- END ruling 217 -->

kept by (reading; the test does not cite it): test_workorder.py WorkOrderTest::test_a_MACHINE_DONE_seals_system_job_and_the_VERIFIED_PROOF_says_NO_HUMAN_asserted_it (the whole behaviour, by its name: the test that cites ruling 115, which 217 keeps unchanged)

**ruling 245 (2026-10-11)** · source `exchange/RULINGS_2026-10-11.md:45-47`

<!-- BEGIN ruling 245 | exchange/RULINGS_2026-10-11.md:45-47 -->
**Ruling 245 — the routing override: (i) keep the refusal of acknowledged work; canon gains a pointer (item 16).** Asked: "Routing override (item 16): canon says 'a human can always override (override recorded with reason)'. The override is built; the one refused case is a card whose work has been acknowledged, which the council left unruled. Which?" He took the option offered first: "(i) Keep the refusal; canon gains a pointer (Recommended)" — "Taking acknowledged work away is the separate, still-unruled decision; ARCHITECTURE.md §5.2 gains one sentence pointing 'always' at it (a canon edit under your word, made by the hand with disclosure). The override lands as built.". Not selected: "(ii) Always available, once the VOID word is ruled"; "Rule VOID now and build (ii) in this unit".

*The hand's reading:* the hand adds one sentence to ARCHITECTURE.md §5.2 under this ruling, disclosed in the landing that carries it; the J4 unit lands with the refusal; VOID stays his next vocabulary word.
<!-- END ruling 245 -->

OWED: no test found

**ruling 266 (2026-10-13)** · source `exchange/RULINGS_2026-10-13.md:23-23`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 266 | exchange/RULINGS_2026-10-13.md:23-23 -->
**266 — Item 30, AC-16 fork F-1.** Question: "Item 30, AC-16 fork F-1: a ratified or manually placed card with no understanding answer on record (an outage parked it). Who decides whether the reporter is implicated?" Selected: **"Build TRV-2's ratify field; elevate until a human ratifies (Recommended)"** — "The operator's ratified claim carries the determination, as ARCHITECTURE §5.0 promised; until a human ratifies, the card is elevated and the machine drafts no notice. Journey 4's human-lane expectation changes to say so; the machine never presumes 'no' for the reporter."
<!-- END ruling 266 -->

OWED: no test found
changed by: the human lane is settled by ruling 277

**ruling 277 (2026-10-13)** · source `exchange/RULINGS_2026-10-13.md:53-53`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 277 | exchange/RULINGS_2026-10-13.md:53-53 -->
**277 — AC-16's human lane: option 1 kept.** Question: "On AC-16 I chose door 5029's option 1 under your class-2 grant: a ratified \"not implicated\" never lowers a sealed machine \"implicated\" or an earlier human \"implicated\". Door 5028 asks you to see the cost beside the protection: no human, the shield officer included, can lower a machine false positive; the card stays elevated and its work order withheld until a shield seat places it. Keep it, or take the door's second option?" Options as offered: (1) "Keep option 1 (Recommended)" — "The door's own first recommendation and the most protective: the human lane may raise or answer an abstention, never lower. A machine false positive costs a shield seat's placement, and the record carries both answers. A DRAFT sentence will tell the operator their \"no\" did not govern."; (2) "Option 2: a shield seat may lower" — "The door's second: \"A False that contradicts a sealed or earlier true is accepted only from an active shield seat, mirroring F-2.\" A named shield officer or backup can correct a machine false positive; every other operator cannot. Needs a re-cut and a re-door of AC-16."; (3) "Option 3: any operator may correct both ways" — "The door's third, which it offered only as your ruling: any operator's ratified \"no\" lowers. This reopens the path the door refused in round 4 (one operator's \"no\" routing an implicated report unshielded)." **Selected: (1) "Keep option 1".** Meaning: AC-16's human lane takes the maximum of the answers on record, as built at `002fd26e9` and doored by 5028 and 5029 in their round 5; the cost named by door 5028's A3 is accepted by him with the protection.
<!-- END ruling 277 -->

OWED: no test found

# Notices, audiences, approvals and sends

**ruling 7 of 2026-09-02** · source `exchange/RULINGS_2026-09-02.md:16-16`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 7 of 2026-09-02 | exchange/RULINGS_2026-09-02.md:16-16 -->
7. **F-011 — RULED (A):** the roster's word wins at the drive: re-resolve the live contact; none → withhold `no_endpoint` with the mint's own seal; the last-inch task opens.
<!-- END ruling 7 of 2026-09-02 -->

OWED: no test found

**ruling 71 (2026-09-24)** · source `exchange/RULINGS_2026-09-24.md:390-423`

<!-- BEGIN ruling 71 | exchange/RULINGS_2026-09-24.md:390-423 -->
## 71 · AC-1'S TWO PHASE-1 CHANNELS ARE SMS AND EMAIL, AS PIVOTED AND AS BUILT — RULED 2026-09-24

**Asked:** "D-7 · AC-1's floor reads "at least one approved notice dispatched on both Phase-1
channels with delivery states present in the export". GROUNDWORK §6 (append-only, unedited)
names the in-app inbox plus SES email and makes "no SMS/push" a non-goal. Your channel pivot
of 2026-08-07 (fix_plan.md:9284-9330; cited in intake.py and migration 0078) says "SMS/MMS IS
THE PRIMARY CHANNEL … EMAIL IS THE FALLBACK … IN-APP is demand-driven", and the code follows
the pivot (SMS and email seams exist; no in-app path). Which pair does the floor read?"

**Selected:** "A — SMS + email, as pivoted and built (Recommended)" — "Phase 1 demonstrates
both on the ruled fake wires (an SMS row reaching gateway_accepted, an email row dispatched:
honest states of a fake, present in the export). Real reach waits on your items: a Twilio
account with toll-free verification and the SES test-mail domain. The in-app inbox joins
when a pilot demands it. Cost: one sentence; nothing is re-built."

**Not selected:**
- "B — in-app inbox + SES email, as §6 is written" — "Builds the in-app channel the pivot
  made demand-driven; SMS, the pivot's primary, then carries no Phase-1 delivery evidence at
  all."
- "C — email only in Phase 1" — "A floor amendment by your hand, with evidence, narrowing
  AC-1 to one channel."

**Amends or narrows:** AC-1's floor phrase "both Phase-1 channels" is read as SMS and email.
`GROUNDWORK.md` §6's channel sentence (the in-app inbox plus SES email; "no SMS/push" as a
non-goal) is superseded on that point by his channel pivot of 2026-08-07 for Phase 1; §6 is
append-only and is not edited — this ruling is its reading. Phase 1 demonstrates on the
ruled fake wires with their states disclosed as a fake's states in the export; the Twilio
account with toll-free verification and the SES test-mail domain remain his items, and no
real wire is connected without his word (ruling 20; the never-line). The in-app inbox is
demand-driven, as the pivot says. Closes F-2 of
`evidence/maps/skeleton-critical-path-2026-09-24.md` §6.

**Interest:** not named to him. The hand's interest is that AC-1 becomes demonstrable on
what is built.
<!-- END ruling 71 -->

kept by: test_living_loop.py FakeMail; test_living_loop.py LivingLoop::test_ONE_INCIDENT_IS_CARRIED_BY_THE_WORKERS_OWN_BEATS; test_send_worker.py SendWorker::test_a_seam_that_declares_NO_WIRE_is_refused_BEFORE_THE_FENCE (+9 more)

**ruling 130 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:63-67`

<!-- BEGIN ruling 130 | exchange/RULINGS_2026-09-30.md:63-67 -->
## 130 · A SEND REFUSED AGAIN AND AGAIN IS ENDED VISIBLY, AND A HUMAN IS PAGED — RULED 2026-09-30 (Q9); the architecture's own letter (§5.7) is kept
**Asked:** "A send of protective guidance has been refused again and again at re-validation. What happens to it?"
**Selected: "End it visibly and page (Recommended)".** *As offered:* "Your architecture's own letter. After a provisional count of counted refusals over a provisional minimum age, the item is dead-lettered, shown, and the human on call is paged; sending again needs a fresh human approval. A stale approval can never fly late. Cost: a migration for the page subject, and the machine ends a send a human approved — visibly, never silently."
**Not selected:** "Page, never end" (offered as the second choice, and named to him as the planner's first); "Show only".
*The hand's reading: send-crash recovery's F-1 is answered with its option (b). The count and the minimum age are provisional settings under ruling 72. Told to him with the question: refusals at a freeze or a cap write nothing and are not counted, so a freeze ends no send.*
<!-- END ruling 130 -->

OWED: no test found
changed by: applied to an ended confession by ruling 154 and to a token-less approval by ruling 163

**ruling 131 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:69-73`

<!-- BEGIN ruling 131 | exchange/RULINGS_2026-09-30.md:69-73 -->
## 131 · A PERSON WHOSE OUTCOME IS UNKNOWN IS REACHED BY A HUMAN, UNDER A TRUE WORD — RULED 2026-09-30 (Q10)
**Asked:** "A recipient's only delivery record reads 'unknown' — nobody can say whether the guidance reached them. What are they owed?"
**Selected: "A human reaches them, under a true word (Recommended)".** *As offered:* "A last-inch task opens so a human reaches the person, with its own reason word for an unknown outcome — following your precedent in migration 0094, which widened the list rather than stretch a word. Cost: a migration and a sentence I draft for your seating. One journey file's disclosure must move; under ruling 123 that re-binding is now the hand's."
**Not selected:** "A human reaches them, borrowed word" (offered as the second choice); "Nobody is tasked yet".
*The hand's reading: send-crash recovery's F-2 is answered with its option (c) — a new reason word — joined to the task of its option (a). The word's spelling is the hand's to propose and its sentence his to seat (SR-5).*
<!-- END ruling 131 -->

kept by: test_ac10_crash_replay.py AmbiguityReconciles::test_an_EXHAUSTED_row_opens_a_last_inch_task_under_its_own_word; test_confession_told_first.py ConfessionToldFirst::_past_the_window; test_confession_told_first.py ConfessionToldFirst::test_w9_an_AMBIGUOUS_harmed_person_is_walked_past_the_window_by_a_NAME (+2 more)
changed by: extended by ruling 183 (every harmed person the machine could not reach)

**ruling 161 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:302-305 + 323-323 + 356-356`

<!-- BEGIN ruling 161 | exchange/RULINGS_2026-09-30.md:302-305 | part 1 of 3 -->
## 161 · THE CODE FOLLOWS HIS EVIDENCE TABLE FOR SMS: A PROVIDER'S ACCEPT IS `dispatched`; ONLY THE CARRIER'S DELIVERY REPORT EARNS `gateway_accepted` — RULED 2026-09-30 (Q40); answers investigator 4749's fork (canon's SMS row against the code's accept rung)
**Asked:** "When we text someone, three things happen in order: the provider takes the message, a phone carrier accepts it, the carrier reports it delivered. Your architecture's evidence table grounds "gateway-accepted" in the carrier's delivery report. The code grants it the moment the provider takes the message, and the last-inch sweep counts that as reached. So a text the provider took but no carrier ever delivered counts as reached for ever, nobody is sent to reach that person, and the 30-minute SMS timeout you ratified on 11 August times nothing (the code's own comment says so). No door or ruling ever decided this; nothing real is wired. Which do you want?"
**Selected: "Code follows your table (Recommended)".** *As offered:* "A provider's accept becomes "dispatched"; only the carrier's delivery report earns "gateway-accepted" and counts as reached. Your table, your 30-minute clock and your drawing's "gateway_accepted is the ceiling" all stay true as written. Cost: engineering only (one unit, three end-to-end journeys re-bound), plus the carrier-report route and the storm damper built before any real SMS account is switched on."
**Not selected:** "Keep names, move SMS's bar" (offered as the second choice); "Table follows the code".
<!-- END ruling 161 -->

<!-- BEGIN ruling 161 | exchange/RULINGS_2026-09-30.md:323-323 | part 2 of 3 -->
*161:* one unit, SMS-1, planned by investigator 4749 (who found the collision): the send path records an SMS provider's accept as `dispatched`; the carrier's delivery report moves it to `gateway_accepted`; the sibling cancel and the last-inch sweep and the confession tally read the rungs as canon's table has them; the three bound journeys are re-bound under ruling 123 in the same landing; the ride-back pair's outcome word follows. Before any real SMS account is switched on (his act), two things are owed and are planned as their own units: the carrier-report (status callback) route, and canon's B-13 storm damper. Until SMS-1 lands, no unit promises a person "reached" on SMS.
<!-- END ruling 161 -->

<!-- BEGIN ruling 161 | exchange/RULINGS_2026-09-30.md:356-356 | part 3 of 3 -->
*Correction to the hand's reading of ruling 161 (BATCH 11), appended 23:00:49 IST 2026-09-30 by `date`:* the reading planned the carrier's delivery-report route "as their own units". The hand has since decided (D-17, the docket's line of 17:30:49Z) to fold that route into the adapters' unit U5, with the other signed provider webhooks, for investigator 4730's reasons in Errata 1 (E1). The ruling itself — "A provider's accept becomes "dispatched"; only the carrier's delivery report earns "gateway-accepted"" — is unchanged; only the hand's plan for it moved.
<!-- END ruling 161 -->

OWED: no test found for the whole; in part (reading): test_send_worker.py SendWorker::test_the_HAPPY_path_dispatches_and_DLRs_confirm (part, by its name: the name says a send is dispatched and delivery reports confirm; the SMS rung names are not in it)

**ruling 163 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:312-315 + 325-325`

<!-- BEGIN ruling 163 | exchange/RULINGS_2026-09-30.md:312-315 | part 1 of 2 -->
## 163 · AN APPROVAL MADE BEFORE THE TOKEN SYSTEM IS REFUSED AT THE WIRE; A HUMAN RE-APPROVES; NO MINTING TOOL — RULED 2026-09-30 (Q42); answers the scope brief's Q6f
**Asked:** "Approvals made before the approval-token system existed carry no token. A one-time tool to mint tokens for them was refused by the automatic review (it could mint send-authorizing tokens and takes database-wide locks), and the hold on it blocks the stale-approval check at the send (a RED row). What should happen to such an approval when its notice comes to be sent?"
**Selected: "Refused; a human re-approves (Recommended)".** *As offered:* "A legacy approval without a token is refused at the wire and needs a fresh human approval: the principle of your ruling 130 ("sending again needs a fresh human approval"). No minting tool is built. On a fictional campus this costs no one anything."
**Not selected:** "A bounded one-time tool" (offered as the second choice); "Keep the hold".
<!-- END ruling 163 -->

<!-- BEGIN ruling 163 | exchange/RULINGS_2026-09-30.md:325-325 | part 2 of 2 -->
*163:* unit LK-2 is planned on this basis: a notice whose approval carries no token is refused at the wire with an honest state and a named human's fresh approval is the only way on; no tool mints a token; nothing takes a database-wide lock.
<!-- END ruling 163 -->

OWED: no test found

**ruling 175 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:388-390`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 175 | exchange/RULINGS_2026-09-30.md:388-390 -->
**Ruling 175 — a within-guard addition to a standing notice's audience, until the addition ride is built.** He took the option offered first: "Record it; add a ledger row for the ride (Recommended)" — "Canon's own split: the change is on the record, nothing is sent, and a new ledger row names the unbuilt addition ride so the gap is visible to the completion predicate. The row is register metadata, which needs your word."

*The hand's reading:* RA-1 records a within-guard addition and sends nothing; a new RED ledger row names canon's addition ride (§5.5, the AdditionPolicyToken) as unbuilt, with its witness owed; his word here is the word that admits that row's metadata (ruling 159's scope did not reach it).
<!-- END ruling 175 -->

kept by: test_living_audience.py (module text) [cited in module text only]
changed by: its interim is ended by ruling 185 (the addition ride)

**ruling 178 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:402-402`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 178 | exchange/RULINGS_2026-09-30.md:402-402 -->
**Ruling 178 — how RA-1's magnitude guard is computed.** He took the option offered first: "Per direction, on the approved count (Recommended)" — "Additions and departures each measured against the approved audience's size; either exceeding parks; with nobody approved, any addition parks. Canon's "either direction" read literally; conservative at zero. This is what the build proceeds on meanwhile." *The hand's reading:* the reading door 4774's A1 found unsettled (`notify/audience_delta.py`'s header; door 4651) is now ruled: `exceeds_guard(d, n) = d*100 > 5*n or d > 25`, each direction against n = |B|, n = 0 parks any addition; the evaluator's row-6 seed is reused or retired by the errata, one copy of the numbers.
<!-- END ruling 178 -->

kept by: test_living_audience.py (module text) [cited in module text only]

**ruling 179 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:404-404`
REPLACED by ruling 204: not in force; shown because the later ruling replaces it

<!-- BEGIN ruling 179 | exchange/RULINGS_2026-09-30.md:404-404 -->
**Ruling 179 — a parked doubt margin (AU-2d).** He took the option offered first: "The notice waits for the approval act (Recommended)" — "At signing, the approver ratifies the margin or declines it with a recorded reason; nothing sends until then. Buildable now. Cost: an approver under time pressure is pushed toward a recorded decline." *The hand's reading:* AU-2d is built as design W; design P (the certain audience first, the margin parked and clocked) is not built in Phase 1; the plan's F-3 is closed.
<!-- END ruling 179 -->

replaced: no test is owed for it
changed by: REPLACED by ruling 204

**ruling 185 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:418-418`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 185 | exchange/RULINGS_2026-09-30.md:418-418 -->
**Ruling 185 — canon's addition ride.** Answered 2026-10-01 through the question tool; recorded 02:54:15 IST by `date`. He took the option offered first: "Build the ride in Phase 1 (Recommended)" — "After RA-1: an added person receives the current notice under the standing approval, bound by the AdditionPolicyToken canon names (issue_token gets its first production caller). The ambitious road; one unit after RA-1 and LK-2." *The hand's reading:* unit AR-1 after RA-1 and LK-2; ruling 175's RED row is the row this unit turns; the AdditionPolicyToken (`ARCHITECTURE.md` §5.6, near 650–660) is its authority object, minted under the standing approval and bound to the token's digest; a within-guard departure stays a proposed narrowing queued for ratification (canon's letter; not this unit).
<!-- END ruling 185 -->

OWED: no test found
changed by: continuity after a role ends is ruled by ruling 226

**ruling 202 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:474-474`

<!-- BEGIN ruling 202 | exchange/RULINGS_2026-09-30.md:474-474 -->
**Ruling 202 — the storm hold (DM-1 C-1a; ruling 4 against canon B-13).** He took the option offered first: "Hold ordinary; never high-need (Recommended)" — "Ordinary recipients are held at most 30 minutes. High-need and harmed people are never held: each gets a human at their own timeout. One outage page at any hour, a count page each beat that new high-need people lapse, and a named human can end the hold at once. The ambitious road. Cost: it waits on the coalesced-page unit your ruling 128 ordered. I earlier recommended this without the count page; I changed because a later high-need lapse would have woken no one." Not selected: "Hold ordinary; page each high-need" (offered as the second choice); "Hold everyone, as canon writes"; "Hold no one". *The hand's reading: this answers the reserved C-1a (B+), C-1b ((i): harmed people are never held), C-2 (bounded at 30 minutes, with a named human's release act) and C-4 (the outage page is any-hour). DM-1b is built to it after EM-3 (the coalesced page). Ruling 4's letter stands for high-need and harmed people (a task at their own timeout); its per-person page is coalesced into the outage page and the per-beat count page, by ruling 128's own principle. The 30 minutes is a provisional number on the register. Canon's B-13 paragraph is enacted to this under ruling 198. The release act mints a word (ruling 151) and its sentence is his (ruling 201). C-3 (the texter ladder reads the open incident and advances without waiting) is the hand's decision, PR-203.*
<!-- END ruling 202 -->

OWED: no test found

**ruling 204 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:478-478`

<!-- BEGIN ruling 204 | exchange/RULINGS_2026-09-30.md:478-478 -->
**Ruling 204 — the margin at signing (ruling 179 reopened by the hand, and said so in the question; AU-2 E-9).** He took the option offered first: "Certain now; a decline needs two (Recommended)" — "The certain audience is sent at signing. The margin parks on a clock that pages; one named human includes it. Leaving margin people out takes a second named human (the two-person ceremony of ruling 184), for that notice only, with a sealed reason. Nobody certain waits; nobody at the margin is dropped by one rushed click. The ambitious road. Cost: a larger unit, and a decline is slower." Not selected: "As ruled, plus Judgment's legs" (offered as the second choice); "Decline is discernment". *The hand's reading: ruling 179 is superseded. AU-2d is built as the plan's design P: the certain audience dispatches on the approver's signature; the doubt margin parks, clocked, and pages; one named human's act includes it; a decline is the two-person ceremony (TP-1), binds that one notice, and seals both names and the reason. A high-need person inside the margin is never parked or declined: they go with the certain audience (the hand's decision on E-5, PR-201). The decline remains a Judgment under §18 and is built to it; no §18 precedent row is asked of him for it. The clock's value is provisional. Canon's texts (E-8) are enacted to this under ruling 198.*
<!-- END ruling 204 -->

OWED: no test found
changed by: the decline gets a first judge charter policy in ruling 230

**ruling 210 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:494-494`

<!-- BEGIN ruling 210 | exchange/RULINGS_2026-09-30.md:494-494 -->
**Ruling 210 — a declared high-need person who joins a standing notice's audience at night (AR-1 F-3).** He took the option offered first: "At once; she can change it (Recommended)" — "A person who declared a dependence is told about that thing at any hour, the moment she joins the audience; at her own door she can choose quiet hours for it. The ambitious road: she asked to be told. Cost: a person may be woken by a routine-class notice until she sets otherwise." Not selected: "She follows the notice's class" (offered as the second choice); "At once, always". *The hand's reading: in AR-1 a rider with a live declaration on the notice's subject is sent at once at any hour, whatever the notice's class; every other rider follows the class. Her quiet-hours choice for a declared thing is a setting at her own door (MB-9, with the declarations). Canon's cell for it is enacted under ruling 198. The hand's draft had taken the second option and called it restraint; challenger door 4839 named it; the draft was wrong.*
<!-- END ruling 210 -->

OWED: no test found

**ruling 225 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:656-688`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 225 | exchange/RULINGS_2026-09-30.md:656-688 -->
## Founder ruling 225 — Q26 — consolidated first recommendation selected

Recorded 2026-10-01T23:00:11.644669+00:00. User reply item: `["request_user_input_async","call_WXomU5GYRI6mtq9OnLHxUOwp",4]`. This is the complete received question and answer, verified against the saved v2 dispatch.

### Question, whole

Q26 — A campus has authoritatively ended the specific role that lawfully approved a notice. Should the approval continue for still-unentered recipients within its unchanged original scope and explicit validity, or require current approval first?

Conditions for both Q26 and Q27, regardless of your selections:

The choice concerns an authenticated institutional end of a specific approving-role grant, with verified recorder authority, affected family scope, effective/recorded times and append-only conflict/correction handling. Absence, off-shift status and a stale directory are not termination. Arrival order cannot settle conflicting institutional records; retraction cannot automatically revive authority or replay sends.

Before signing, a new approval eligible for inherited use must present and commit the exact notice/audience/content scope, approving grant and explicit absolute validity end. This is the notice's lawful validity, not an invented second lifetime. Fictional values remain properly registered; real campus seating retains its existing authority. No seven-day universal real limit is selected.

Legacy approvals are never rebound retroactively. Tokenless approvals retain R163's fresh-review requirement. A historical approval lacking the verifiable validity bound requires current bounded review of the genuinely unentered remainder before inherited use. Already-entered and uncertain operations retain their original identities, outcomes and reconciliation. The new remaining-scope review cannot resend completed recipients.

Every actual entry checks the selected rule together with current validity, revocation, scope/content, consent, freeze and all applicable gates. The complete LK/IF/AR plan must inventory mutations and concrete call sites and supply its compatible lock/order contract. A preliminary claim is not that final gate; no physical remote-recall promise follows. A current operational owner accepts responsibility but gains no approval authority merely by owning a task.

Expiry leaves unresolved duties visible. Renewal or extension requires applicable current approval; it cannot enlarge old authority silently. A replacement addition policy carries its own current reviewer, grant, artifact, commitment and supersession link. It preserves the original case approval's identity. Existing governed-handoff active-actor requirements remain unchanged.

Both roads include the common prospective and legacy contract above. Neither can fabricate a historical expiry or replay completed/uncertain delivery.

Evidence: the current reviewed case artifact and token have no committed validity end; a seven-day seed is introduced only at dispatch, and in-flight re-signing is refused. The policy has a separate commitment and approving grant. These options require the new bounded producers and independent witnesses described in the reviewed plan; neither is current behavior.

### Founder answer, whole

First recommendation (Recommended) — bounded institutional continuity (ambitious). Continue under an accepted current operational owner until the original bound, revocation or an invalidating change. Show the authority change. This preserves timely delivery to people already lawfully approved and treats an institutional decision as a bounded act, rather than tying its life to staff tenure. Person cost: recipients may receive effects based on a former seat's judgment; present accountability, withdrawal and immutable limits must work. The substantial producer, review, race and recovery work is part of this road.

### Execution scope and next duty (hand’s interpretation)

LK/IF/AR and approval-lifecycle plans must implement the complete common prospective and legacy conditions in the question. Case approval continuity requires an authenticated role-end event, original committed absolute validity and scope, an accepted current operational owner, current revocation/consent/freeze/gates and exact entry-time concurrency control. Legacy absence is not fabricated into a bound; tokenless approvals retain fresh review. No completed or uncertain operation is replayed. Expiry, renewal and unresolved duties retain their named authority and accountability.

No actual sealed file is edited by this record. This answer does not lift any specific hold, authorize a real provider or paid run, activate recipients, grant outreach/deployment, or accept unimplemented behavior. Audit closure remains under ruling220.
<!-- END ruling 225 -->

OWED: no test found

**ruling 226 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:691-713`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 226 | exchange/RULINGS_2026-09-30.md:691-713 -->
## Founder ruling 226 — Q27 — consolidated first recommendation selected

Recorded 2026-10-01T23:00:11.644669+00:00. User reply item: `["request_user_input_async","call_WXomU5GYRI6mtq9OnLHxUOwp",5]`. This is the complete received question and answer, verified against the saved v2 dispatch.

### Question, whole

Q27 — Should a lawfully signed addition policy continue for unchanged within-envelope additions after its approving role ends, or require current policy approval first?

All common prospective and legacy conditions shown in Q26 apply regardless of your selections. The two choices are independent.

These are separate axes. Case continuity with current policy review is a substantive mixed road: original approved recipients continue while further additions wait. It is available explicitly, not treated as an implementation inconvenience. Fresh review of both remains available by selecting the second option twice. Notice extension never renews either authority automatically.

Evidence: the current reviewed case artifact and token have no committed validity end; a seven-day seed is introduced only at dispatch, and in-flight re-signing is refused. The policy has a separate commitment and approving grant. These options require the new bounded producers and independent witnesses described in the reviewed plan; neither is current behavior.

### Founder answer, whole

First recommendation (Recommended) — bounded institutional continuity (ambitious; broader road). Continue under an accepted current operational owner within the intersection of signed policy validity and notice lifetime, until revocation or invalidating change. This protects timely lawful additions, including people with declared dependence. Person cost: new recipients can be reached under a former seat's judgment, so envelope enforcement, withdrawal, current accountability and exact admission are essential.

### Execution scope and next duty (hand’s interpretation)

Addition-policy continuity is separately selected within the intersection of signed policy validity and notice lifetime. All Q26 common prospective and legacy conditions carry in full. Current ownership is not signing authority; invalidation/revocation still stops entry. Renewal/replacement carries its own current reviewer, grant, identity and supersession link, preserving the original case identity. Full compatible locking/admission/recovery witnesses remain owed.

No actual sealed file is edited by this record. This answer does not lift any specific hold, authorize a real provider or paid run, activate recipients, grant outreach/deployment, or accept unimplemented behavior. Audit closure remains under ruling220.
<!-- END ruling 226 -->

OWED: no test found

**ruling 228 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:751-799`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 228 | exchange/RULINGS_2026-09-30.md:751-799 -->
## Founder ruling 228 — Q30 — consolidated first recommendation selected

Recorded 2026-10-01T23:00:11.644669+00:00. User reply item: `["request_user_input_async","call_WXomU5GYRI6mtq9OnLHxUOwp",7]`. This is the complete received question and answer, verified against the saved v2 dispatch.

### Question, whole

Q30 — Should the six seeded audience-notice topics become the following prospective, versioned purpose-review policy, or remain an explicitly unratified descriptive vocabulary while its consumer and evidence are completed?

Evidence: the six exact main migration0085 seeds still say SEED AWAITING RATIFICATION. The independent topic/copy door (38517bytes, SHA25678950c4e026a0feb03c49bb240c8a14a3d3f132cde5e53bddd80736963ce9c13), section4, found this prospective policy choice ready. Current numbers and fictional-word permissions do not ratify symbolic policy. No current consumer was established in the four inspected source seams; that is a bounded finding.

Readiness limit: these options are ready for a prospective policy choice. Neither is an implementation acceptance or a blanket delegation of further policy changes.

Your selection would decide this exact prospective semantic contract. Operative source, independent evidence, outward-word seating and real activation remain separately owed.

### Founder answer, whole

First recommendation (Recommended) — adopt the purpose-review policy prospectively.

Adopt these six symbols and subject meanings:

- `emergency_alert`: imminent danger to life or safety; the seeded description “the class that overrides holds” operates only through the actual qualifying facts and existing governing emergency authority.
- `safety_notice`: a safety condition needing awareness, not evacuation.
- `service_disruption`: utilities, facilities and transit; continuity of daily service.
- `health_advisory`: public-health guidance to a defined campus audience.
- `administrative_required`: action a member must take with an institutional deadline.
- `community_notice`: the routine voice of events, closures and the ordinary campus day.

Adopt the following complete semantic contract:

1. Topic describes subject and purpose. It remains separate from lifecycle, urgency, approver authority, recipient scope, consent, cap, freeze, shadow and recovery state.
2. A topic assignment is an assertion. A model may propose it; the existing artifact review checks its supported facts, applicable purpose profile and visible meaning. It creates no separate unbounded approval queue.
3. Emergency review names supported imminent-danger facts, their epistemic basis and the applicable lawful emergency authority. Safety review distinguishes awareness from evacuation. Service review identifies the changed service, alternatives, owner and update while preserving dependency/high-need facts. Health review identifies supported public-health authority, guidance and defined audience without inferring a recipient’s condition. Administrative review substantiates the institution’s actual requirement, applicable people, deadline and blocked-person route. Community review substantiates the ordinary condition and useful action without treating it as a risk default.
4. A label alone grants no new sending, consent, audience, freeze, cap, privacy or approval power. Actual facts and existing law retain every selected emergency, life-safety, harm, high-need, quiet-hour, STOP, correction, shield and human-relay duty. Topic classification cannot downgrade those duties.
5. Unknown or mixed assignment is explicit. It is neither a seventh topic nor a default to community or emergency. A supported multi-topic set retains each material subject and review profile, with coherent action and lawful audience. It accumulates no override privileges. The exact representation remains engineering work.
6. Initial notices, updates and corrections may use the reviewed purpose profile within their own authority. Clarify, reporter ride-back and affected-sample asks may retain internal subject context but receive no audience-notice authority from it. Emergency handoff retains its separate standing artifact and recovery contract.
7. Missing topic metadata cannot delay an existing lawful immediate safety action or create a universal delivery veto. It does not excuse any existing token, epoch, expiry, consent or other refusal. A fallback uses an already lawful route and artifact, without substituting unapproved words.
8. The operative policy is versioned and append-only. Artifact approvals bind their actual reviewed meaning and release where material. Later policy cannot silently reinterpret old approval. Historical absence remains absence; any retrospective classification is separately attributed.
9. Historical meaning is preserved while current ancestor privacy and protected-existence rules govern every read, derived view and export. An unresolvable release cannot be called ratified or conforming.
10. This selection adopts the prospective semantic contract. Before operative use or capability completion, root must provide the exact source/API consumer, compatibility and artifact bindings, independent positive/negative evidence and applicable unit doors. All outward labels retain their separate R201 seating/rendering conditions; real/provider activation and pending reserved questions remain separate.

**Person costs:** the full consumer requires profile/version work and reviewer attention. A poor implementation could delay urgent communication or create false confidence from a label; the explicit safety and authority boundaries forbid those failures. Operators gain clearer subject review, and people are less exposed to unsupported emergency, health or institutional claims. Founder word seating and real activation still require their own acts.

This is the most ambitious prepared road because it completes the semantic policy rather than leaving the seed permanently descriptive.

### Execution scope and next duty (hand’s interpretation)

TP-1/topic-policy owners carry the entire selected six-symbol, ten-clause prospective semantic contract. Bind the exact source/API consumer, reviewed meaning/version, compatibility and historical interpretation with independent positive/adverse evidence. Topics confer no new authority and cannot delay existing lawful immediate safety action or downgrade selected protections. Outward-word R201 conditions, current privacy/protected-existence duties, implementation acceptance and real activation remain distinct and owed.

No actual sealed file is edited by this record. This answer does not lift any specific hold, authorize a real provider or paid run, activate recipients, grant outreach/deployment, or accept unimplemented behavior. Audit closure remains under ruling220.
<!-- END ruling 228 -->

OWED: no test found

**ruling 230 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:851-952`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 230 | exchange/RULINGS_2026-09-30.md:851-952 -->
## 230 · COMPLETE NARROW FIRST-JUDGE CHARTER POLICY — Q32, 2026-10-01T23:49:00.048Z

Founder answer received through the question tool. Exact questionItemId: `["request_user_input_async","call_fwnOC8o2jVRVQxNnwKjWE4P6",1]`. Root verified the full question and selected answer exactly match the saved reviewed payload; no preselection or elapsed time was treated as consent.

**The question, whole and verbatim:**

Q32 — For the first Judge charter supporting R204’s one-notice margin decline, which prospective scope should we prepare?

Evidence: the independent Judge door verified the before-capability trigger in constitution §18 and E6.8’s independent investigation, evidence weighing, reasoned verdict, safe notice, named-human appeal and reversal. R204 already requires two humans for a one-notice decline. The proposed first option adds an explicit narrow merits and authority-lifecycle boundary; those additions were not previously decided by R204.

Both selections preserve the already chosen certain-audience/high-need protections, clocked margin work, lawful human inclusion and standing redress. Either selection is prospective policy only. Neither seats the Judge, appoints real humans, supplies an operative grant, changes a sealed file or accepts product implementation.

Complete independently reviewed evidence: [Judge charter door](~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/doors/CODEX-JUDGE-CHARTER-INDEPENDENT-DOOR-2026-10-02.md).

**The founder’s answer, whole and verbatim:**

First recommendation (Recommended) — adopt the complete narrow evidence-based charter policy prospectively. This is the ambitious prepared road: complete the selected decline capability with independent judicial responsibility and full human redress.

This is the finite first road I recommend. Clauses marked **proposed** are future first-grant bounds, not recovered historical selections.

### P1. Purpose and scope

Support R204’s one-notice margin-decline capability while preserving certain-audience dispatch, high-need protection, clocked margin work, lawful human inclusion and standing redress.

The charter confers no reliability score, submission restriction, dangerous-person designation, punishment, cross-notice reputation or cross-campus authority.

### P2. Independent judicial responsibility

The Judge independently investigates and weighs the supplied, purpose-bound evidence and the two humans’ proposed decision. It produces a reasoned verdict with authority citation and bounds checks.

It cannot create an adverse proposal, choose a new audience or enlarge the grant. Two valid signatures are not sufficient evidence of a supported adverse verdict.

### P3. First-grant merits boundary — proposed

The initial judicial scope permits certification of exclusion only where a reasoned, evidence-supported determination places the named margin outside the guidance obligation for that notice under the applicable ratified criteria.

A bare confidence score, missing corroboration, operator convenience or send-cap pressure alone cannot supply that determination. A capacity problem retains its existing reapproval/escalation path; it does not manufacture evidence of non-coverage.

**This is a proposed restriction of the first grant.** R204 selected the decision ceremony and notice scope; it did not independently publish this entire merits test.

The benefit is a narrower first exercise of judicial power. The cost is that some declines otherwise proposed by two humans cannot be machine-applied under this initial grant.

### P4. Uncertainty and conflict

Missing, incompatible or materially unresolved evidence yields **no enforcement-eligible adverse verdict**.

The record states what could not be judged and why. The matter remains visible human work under the existing margin clock and escalation. Certain/high-need protection and lawful inclusion continue.

This outcome is not approval, not an automatic inclusion grant and not permission to park indefinitely.

### P5. Human decision and appeal

The two-human R204 decision remains required for every proposed decline. The appeal human can overrule the machine within the lawful scope; the answer is recorded and its correction is implemented.

An appeal assignment does not confer authority to amend the published grant. The charter must distinguish case correction from founder-owned authority changes.

### P6. Effect and authority lifecycle — proposed

Each operative verdict binds the exact notice, snapshot, subjects, evidence basis, two-human decision and current charter version.

The exclusion ends when that notice’s applicable obligation ends or upon lawful reversal. It cannot be reused for another notice. Changed material scope or basis requires fresh applicable decisions and checks.

For the prospective first charter, authority is bound to its exact version and scope until founder revocation or replacement. It is reviewed before material scope changes. No automatic renewal or enlargement occurs.

Revocation/expiry blocks new adverse verdicts and pending application. Existing active exclusions create visible human review and correction/restore-reach work. No historical row is rewritten and no physical recall is claimed.

### P7. Notice and appeal availability

Before any adverse product effect:

- the published authority and bounds exist;
- the reasoned record exists;
- a truthful shielded explanation is available where safety permits;
- the standing appeal route is live;
- accountable appeal coverage and backup exist;
- clocks and overdue escalation are bound.

Safety-based withholding requires a specific lawful reason, accountable owner, review condition and preserved standing route. It cannot become indefinite secret punishment.

### P8. Reversal and repair

Every queued, retrying and in-flight consumer checks the current lawful outcome at its required final-entry point.

A reversal prevents further adverse application and produces owned correction/restore-reach work. Partial, late or irreversible consequences remain visible. Completion requires evidence of the actual repair, not a changed row alone.

### P9. Privacy and retention

Publish authority and bounds while protecting case evidence. Collect only necessary purpose-bound evidence; apply existing registered privacy, access and retention rules.

No new retention duration, global identifier or unrelated join is selected here. Missing exact references must be filled by the ordinary packet owner before collection or capability acceptance.

### P10. Enactment and acceptance boundary

The prospective policy answer is not an operative grant.

Before the first capable product feature, root must supply the complete literal charter, exact version/digest, source/effect bindings, authority record, applicable separation mechanism and independent door evidence. Actual founder grant, pin/amendment/publication ceremonies and role appointments remain their separate acts.

Real scope additionally requires actual accepted, reachable humans and real-campus values. Fictional source or controls cannot prove those facts.

**Person cost:** more evidence review and appeal/repair coverage; some proposed declines remain unresolved human work. Margin people may wait longer while the question is resolved, so their existing clock and pages must remain effective. Certain and high-need people continue immediately. Any later lawful inclusion still requires the applicable human act and send/privacy checks.

**The hand’s execution boundary:** The whole ten-clause first recommendation, including its proposed merits and authority-lifecycle restrictions, is now the prospective charter policy. This record neither seats an operative Judge nor appoints humans or accepts source behavior. A complete literal charter, effect/authority bindings, independent review, actual grant and applicable publication/sealed/role acts remain owed. No broader adverse power is inferred.
<!-- END ruling 230 -->

OWED: no test found

# Harm, corrections and appeals

**ruling 154 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:246-250`

<!-- BEGIN ruling 154 | exchange/RULINGS_2026-09-30.md:246-250 -->
## 154 · A CONFESSION WHOSE SEND WAS ENDED KEEPS THE LAW: A NEW CORRECTION IS NEEDED, AND A HUMAN GOES TO THE PERSON — RULED 2026-09-30 (Q33); answers the fork of the morning digest's item 4
**Asked:** "A confession — the apology to a person our guidance harmed — has its send ended after repeated refusals (your ruling 130). What happens next?"
**Selected: "Keep the law; a human goes (Recommended)".** *As offered:* "The law as it stands refuses re-confessing the same correction, so a new apology needs a new correction. The page tells the named human on call plainly that a new correction is needed, and ruling 131's last-inch task sends a human to the harmed person. One mechanism for apologies; no apology ever goes out on a stale approval. Cost: the person is reached by a human, not by the original message. Until a human withdraws the dead confession the console still reads 'signed, not yet sent' for it — I would fix that reading in the same unit."
**Not selected:** "Allow re-confessing it" (offered as the second choice: the same correction may be confessed again with a fresh approval; it changes the confession law in canon, brought to him in exact words first).
*The hand's reading: the confession law is unchanged. The send-crash unit is built to it: an ended confession pages the human on call with words that say a new correction is needed (drafted for his seating, SR-5), and the last-inch task of ruling 131 opens for the harmed person. The console's reading of a dead confession as "signed, not yet sent" is corrected in that unit so that no surface reads a send that will never fly as pending — by the machine's own raw state until he seats a sentence.*
<!-- END ruling 154 -->

OWED: no test found for the whole; in part (reading): test_terminal_organ.py TheTerminalHolds::test_a_confession_ended_BEFORE_the_REOPEN_its_harmed_UNREACHED_holds_the_return (part, by its name: an ended confession's unreached harmed person holds the card; the page to on-call is not in the name)

**ruling 183 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:414-414`

<!-- BEGIN ruling 183 | exchange/RULINGS_2026-09-30.md:414-414 -->
**Ruling 183 — harmed people held as `never_sent` / `no_last_inch`.** He took the option offered first: "A human goes, under a true word (Recommended)" — "Ruling 131's shape extended: a last-inch task for every harmed person the machine could not reach, whatever the record says, with the reason named. The ambitious road; one unit in the send-crash family." *The hand's reading:* `correction.py`'s "NOTHING in the machine will ever task" becomes false by a unit HR-1 after IF-2: a last-inch task with a true reason (`never_sent`, `no_last_inch`) for each such person; the card returns only when they are reached or a named human resolves them.
<!-- END ruling 183 -->

kept by: test_confession_told_first.py ConfessionToldFirst::test_w1_the_two_shapes_no_sweep_tasks_HOLD_and_name_their_reason

**ruling 184 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:416-416`

<!-- BEGIN ruling 184 | exchange/RULINGS_2026-09-30.md:416-416 -->
**Ruling 184 — a life-safety correction under a send-freeze.** He took the option offered first: "The two-person ceremony (Recommended)" — "Canon's letter: a second named human co-signs the correction under freeze; witness_acks (schema since 0007) gets its producer. The ambitious road; it belongs with the approval locks (LK-1/LK-2)." *The hand's reading:* unit FZ-1 after LK-2: the console's refusal at `console_api.py:2696` is replaced by canon B-12's two-person ceremony with `spine.witness_acks` as its record; the witness fallback is not built first.
<!-- END ruling 184 -->

OWED: no test found

**ruling 216 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:508-508`

<!-- BEGIN ruling 216 | exchange/RULINGS_2026-09-30.md:508-508 -->
**Ruling 216 — a corrected notice's old link (MB-1 F-3).** He took the option offered first: "Correction first, old words beneath (Recommended)" — "The page leads with what is true now and says this notice was corrected; once the people it harmed have been told first (your covenant's order), the original words are shown beneath, marked as withdrawn, so the record of what she was told does not vanish. The ambitious road. Cost: wrong guidance stays readable, under its mark." Not selected: "The correction only" (offered as the second choice); "As built: status only". *The hand's reading: in NP-1 the notice page publishes the notice's own content (ending the contradiction with his seated "Open the link in this message for what is known"); for a corrected notice it leads with the correction; the original words appear beneath, marked withdrawn, only after the confession's ordering guard (HR-2) records that every harmed person has been told or has a human going to them; until then the page shows the correction alone. The marks' sentences are his (ruling 201).*
<!-- END ruling 216 -->

kept by: test_confession_told_first.py (module text) [cited in module text only]

**ruling 252 (2026-10-11)** · source `exchange/RULINGS_2026-10-11.md:73-75`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 252 | exchange/RULINGS_2026-10-11.md:73-75 -->
**Ruling 252 — the appeals journey: the minimal appeals path is built in Phase 1.** Asked: "The appeals journey. Your command names appeals among the failure paths to account for; the ledger row J-1.appeals is RED and no surface exists: a person told a disposition has no way to contest it and the record shows no contest. Build it in Phase 1?" He took the option offered first: "Yes: the minimal appeals path in Phase 1 (Recommended)" — "A person who received a disposition can say 'this is wrong' through the same door they reported through; it lands as a sealed event on the card, re-opens it to a named human, and the receipt shows the contest and who holds it. No new surface beyond the report door and the receipt; wording under the DRAFT mark. Built as one unit with doors, after the current queue lands.". Not selected: "Phase 2"; "Build it now, ahead of the queue".

*The hand's reading:* one unit after the current queue lands.
<!-- END ruling 252 -->

kept by: test_damper.py DamperTest::test_appeal_count_is_indexed_at_flood_scale; test_disposition_preflight.py DispositionPreflight::test_empty_and_nonactive_are_not_readiness_and_refusals_stay_flat; test_journey_1_member_reports.py JourneyOne::setUpClass; test_journey_1_member_reports.py JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG; test_member_door.py MemberDoorWords::test_the_WORDS_are_TOTAL_SEATED_and_SHORT (+7 more)
changed by: the proof and the link are settled by ruling 261, the reason shown by ruling 263

**ruling 261 (2026-10-13)** · source `exchange/RULINGS_2026-10-13.md:11-11`

<!-- BEGIN ruling 261 | exchange/RULINGS_2026-10-13.md:11-11 -->
**261 — Item 38, the proof and the link.** Question: "Item 38, the contest's proof and her receipt link: your receipt proves the contest (one report, one capability) and the link that shows her page may also file a contest in her name, with the member sentence widened to say so?" Selected: **"Yes to both (Recommended)"** — "Confirms the hand's reading of ruling 144; the appeals re-cut stands as built; D12 is widened for the weekly lock to 'anyone with this link can see this page and contest in your name'."
<!-- END ruling 261 -->

kept by: test_appeals.py Appeals::_page; test_appeals.py Appeals::test_a_RECEIPT_PAGE_contest_is_REFUSED_where_the_receipt_opens_nothing; test_appeals.py Appeals::test_her_RECEIPT_page_files_a_CONTEST_in_her_NAME; test_journey_1_member_reports.py JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG; test_journey_1_member_reports.py _page_html (+2 more)

**ruling 263 (2026-10-13)** · source `exchange/RULINGS_2026-10-13.md:17-17`

<!-- BEGIN ruling 263 | exchange/RULINGS_2026-10-13.md:17-17 -->
**263 — Item 38, the reason.** Question: "Item 38, her receipt page's answer to 'why not': how should the reason an answering seat gave reach her?" Selected: **"Seated sentences per outcome, never free text (Recommended)"** — "Her page answers 'why not' in your words: one seated sentence per outcome class (record expired, should have been, held, answered), locked weekly like every member sentence. The seat's typed reason stays sealed on the record and on the seat's own read. No third person's data can ride a typed reason."
<!-- END ruling 263 -->

kept by: test_appeals.py Appeals::test_EACH_of_the_FOUR_answers_is_SEALED_and_SHOWN; test_appeals.py Appeals::test_TWO_PEOPLE_s_identical_claims_are_TWO_appeals_on_ONE_card; test_journey_1_member_reports.py JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG (+1 more)

**ruling 265 (2026-10-13)** · source `exchange/RULINGS_2026-10-13.md:21-21`
index class: STANDING, kind OPERATIONS; included on its own words

<!-- BEGIN ruling 265 | exchange/RULINGS_2026-10-13.md:21-21 -->
**265 — Item 42, and the delegation it settles.** Question: "Item 42, TERM-1: three correction holds (and a fourth shape found later) have no performer today, so a never-reopened card can hold at the terminal with no exit. What closes it?" The founder answered in his own words, not with an option: **"Why can't you do it under my special privilege? I gave you the permission to do this task."** The hand records this as a ruling on delegation: matters of this kind — product design inside the covenant and the rulings, with no ruling collided and no widening of what a person is shown — are the hand's to decide under the delegated authority of his goal statement (its sentence on settling ordinary engineering questions and bringing him consequential decisions, cited by reference under ruling 241), and the hand is not to bring them to him. Acting on it, the hand decided item 42 as the brief's first recommendation: every hold word gets a named human performer in the console, a confession act with a reason; the fourth shape closes by requiring the corrected notice's id; no card ever holds with no one able to act. The hand re-read the rest of the open list under this ruling and settled every item that is ordinary engineering itself (recorded in the state at the same hour); only his own acts remain with him.
<!-- END ruling 265 -->

OWED: no test found
changed by: the reach of its delegation is settled by ruling 276 (not a product ruling; not copied)

# What a person reads: words, language and accessibility

**ruling 171 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:370-372`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 171 | exchange/RULINGS_2026-09-30.md:370-372 -->
**Ruling 171 — the case room's word for a channel the machine withheld because the text reached the person first.** He took the option offered first: "New word, keyed by reason (Recommended)" — "The case room keys that fate by the row's recorded reason. My draft, not seated: "not sent — the text reached them first". You strike or accept it in a digest. Cost: one small unit before U5 lands."

*The hand's reading:* one small unit (SB-1) lands before U5, the signed provider webhooks: the case room keys the `endpoint_suppressed` fate by the row's recorded reason, so `sibling_delivered` reads the new sentence and a STOP reads his seated STOP sentence. The draft "not sent — the text reached them first" goes to him in the digest as DRAFT — not seated, under ruling 69; nothing renders it until he seats it or strikes it. SMS-1 builds without waiting; nothing can render the wrong sentence in a running process until U5 lands.
<!-- END ruling 171 -->

OWED: no test found

**ruling 187 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:422-422`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 187 | exchange/RULINGS_2026-09-30.md:422-422 -->
**Ruling 187 — F-002's language attribute (2026-07-20, "commit the mechanism now").** He took the option offered first: "The attribute and the marked fallback now (Recommended)" — "A member's language on the record; the notice composes in it where a reviewed template exists, and says plainly when it is English instead. The ambitious road within F-002's own ruling; templates themselves stay yours to ratify." *The hand's reading:* unit LA-1 in the stack's queue (a migration: the member's language on the record); the composer picks a reviewed template in that language when one exists and marks English honestly otherwise; template texts in other languages are his to ratify (ruling 90's lane); a ledger row.
<!-- END ruling 187 -->

OWED: no test found

**ruling 201 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:470-470`
index class: SUPERSEDED; included on its text (maker's reading)

<!-- BEGIN ruling 201 | exchange/RULINGS_2026-09-30.md:470-470 -->
**Ruling 201 — how he seats the sentences a person reads.** He took the option offered first: "One document; nothing waits (Recommended)" — "I give you one file with every sentence by surface, the false ones first with a true draft beside each. Until you seat a sentence it renders only on a fictional campus under a DRAFT mark; on a real campus it cannot render and its capability stays off, listed on the activation sheet. No unit waits, and no real person ever reads a word you did not seat: the ambitious road. Cost: your reading, before any real campus." Not selected: "Seat all drafts now" (offered as the second choice); "Here, four at a time". *The hand's reading: one file, `exchange/WORDS-TO-SEAT-2026-10-01.md`, regenerated as units land; false sentences first, each with a true draft. The rule is built as an instrument (unit WS-1): a person-facing sentence without a seating cite renders only where the campus is fictional, under the DRAFT mark; on a real campus the surface refuses to render it and the capability is off; the activation sheet lists each such capability with the seating as its gate. No unit waits on a word. Sentences false today on main (the reference clause at ReportPage.tsx:163-166; "Open the link in this message for what is known" against a page that publishes no content; the second-No headline; the ride-back page's refused Yes) are corrected to true drafts by their owning units without waiting, since a correction toward truth changes no promise (ruling 100's "wording seatings that change no promise").*
<!-- END ruling 201 -->

OWED: no test found for the whole; in part (reading): test_appeals.py Appeals::test_an_APPEAL_on_a_campus_that_is_NOT_FICTIONAL_is_told_NO_draft_words (part, by its name: one surface: an appeal on a campus that is not fictional is told no draft words)
changed by: how he seats is changed by ruling 323 (a review page); ruling 325 records the first seating

**ruling 205 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:480-480`

<!-- BEGIN ruling 205 | exchange/RULINGS_2026-09-30.md:480-480 -->
**Ruling 205 — the instruction, for a reader of another language (LA-1 F-5).** He took the option offered first: "Approver signs each translation (Recommended)" — "The machine drafts the instruction in each language the audience needs; the approver sees every variant beside the English and signs them together; her message marks it machine-translated and carries the English beneath. The ambitious road. Cost: an approver may sign words they cannot read; the English beneath is the check." Not selected: "Reviewed phrases only" (offered as the second choice); "English, marked". *The hand's reading: a unit LA-3 after LA-1. The translation is drafted by the mind's route behind its seam (a fake in every test and every run of the hand's: ruling 138); the approval token binds every variant's bytes, so a changed translation needs a fresh approval; the message carries the machine-translated mark in the reader's language and the English instruction beneath; a language with no reviewed template variant still gets the English notice under LA-1's rule. The mark's sentence is his (ruling 201). On a real campus the real route is his activation.*
<!-- END ruling 205 -->

OWED: no test found

**ruling 214 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:504-504`

<!-- BEGIN ruling 214 | exchange/RULINGS_2026-09-30.md:504-504 -->
**Ruling 214 — the language of the safety sentences (ruling 113 reopened by the hand, and said so in the question).** He took the option offered first: "Safety and status sentences, Phase 1 (Recommended)" — "The emergency line, the receipt, her status door and the STOP confirmations are rendered in the member's language wherever a reviewed variant exists, by the same mechanism as notices; the rest of multilingual intake stays a Phase 5 row. The ambitious road for the sentences a person in danger reads. Cost: one more Phase 1 unit, and more sentences for the native reviewers you contract." Not selected: "All of intake, Phase 1" (offered as the second choice); "As ruled: Phase 5". *The hand's reading: unit LA-2 after LA-1, Phase 1: the standing emergency line, the intake receipts, the status door's sentences and the STOP / STOP ALL / START confirmations are composed through LA-1's variant lookup; a language with no reviewed variant gets English under LA-1's recorded "English because none exists" class; a texter with no declared language gets English until she declares one (no guessing a person's language from her words in Phase 1). Ruling 113's Phase 5 row stays for the rest. Every variant is seated only after native review (rulings 141, 201).*
<!-- END ruling 214 -->

OWED: no test found
changed by: extended by ruling 348 (Spanish as well as English, now)

**ruling 215 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:506-506`

TEXT HELD BACK BY THE SCREEN: read it at the source lines above. In the maker's words: The page a recipient opens shows the approving seat's published name, never the internal handle; the sealed record keeps the person.

kept by: test_journey_1_member_reports.py JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG (+1 more)

**ruling 267 (2026-10-13)** · source `exchange/RULINGS_2026-10-13.md:27-27`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 267 | exchange/RULINGS_2026-10-13.md:27-27 -->
**267 — Item 48, the weekly lock.** Question: "Item 48, your weekly lock under ruling 147: EM-1's eight console sentences and TERM-1's three lines are rendered in the fourteen frames (four on your device). What is your word on them?" Selected: **"Lock them as rendered (Recommended)"** — "The eleven sentences are seated as they stand; the DRAFT mark comes off them at their landings; J6's new sentences and the seated per-outcome 'why not' sentences join next week's frames." The eleven: EM-1's W-1 to W-8 as listed in item 48's addendum of 07:04 (2026-10-12) and rendered in `renders-5096/`, and TERM-1's three lines "A harm correction on this card waits for its confession.", "A harm correction on this card waits for a person to be reached.", "A harm correction on this card is not yet made right."
<!-- END ruling 267 -->

kept by: Holds.test.tsx H-1 at ENGAGED: the attempt is the one act, and it posts the reason ; Holds.test.tsx H-2 at CONTACT_ATTEMPTED: both acts, and no word of a rendered ; Holds.test.tsx J6-H10 marks the task row and leaves the seated texted row unmarked,  (+1 more)

**ruling 273 (2026-10-13)** · source `exchange/RULINGS_2026-10-13.md:41-41`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 273 | exchange/RULINGS_2026-10-13.md:41-41 -->
**273 — TERM-1's reason vocabulary (item 42, door 5084's B1).** Question: "TERM-1's last-inch act (item 42) must seal a reason word for each task it opens; migration 0094 rules three words (unreached_timeout, endpoint_suppressed, and one more) and none is true for a person tasked on a seat's request; the Escalations surface then shows a false ratified sentence. Minting a reason word is your act. Meanwhile I exclude people who withdrew their declaration from these holds (your class 2: never chased). Which cure for the vocabulary?" Selected: **"Mint a fourth reason word (Recommended)"** — "A migration adds `opened_on_request` to 0094's CHECK with its own DRAFT sentence (\"A named seat opened this person's last inch and gave the reason.\"), locked at your weekly review. One honest word in the chain." (Not selected: "No new word: a DRAFT sentence keyed on the hold"; "Hold the act until your member design round".)
<!-- END ruling 273 -->

OWED: no test found

**ruling 323 (2026-10-29)** · source `exchange/RULINGS_2026-10-29.md:82-88`
index class: STANDING, kind WALL; included on its own words

<!-- BEGIN ruling 323 | exchange/RULINGS_2026-10-29.md:82-88 -->
## 323 · Member words go to a review page for his seating

His choice in round 3: “Review page now (Recommended)”.

The orchestrator puts up a private page listing every sentence a member will read that is still marked DRAFT, each with where it appears, what the member is doing at that moment and its recommended wording. On that page he seats each sentence, edits it or rejects it; the page records his choices, and the orchestrator applies them through doors. No ruling is named as overruled.

The act of seating remains his. The page only records what he decides: nothing in this ruling seats a sentence, no real member may read an unseated one, and no real use follows.
<!-- END ruling 323 -->

OWED: no test found
changed by: ruling 325 records the first seating

**ruling 325 (2026-10-29)** · source `exchange/RULINGS_2026-10-29.md:117-161`
index class: STANDING, kind WALL; included on its own words

<!-- BEGIN ruling 325 | exchange/RULINGS_2026-10-29.md:117-161 -->
## 325 · The founder seats each sentence on the review page

Ruling 325 was appended to this file after rulings 315 to 324 had been recorded in it. Where the sections above speak of this record, of ten decisions or of the numbers 315 to 324, they mean those ten rulings, and the account above of which of his words appear here covers those ten alone. Ruling 325 records a separate act of the same date, his seating of member words on the review page that ruling 323 set up; it answers none of the three question rounds, and it carries its own basis, its own reservation and its own status, set out below. Its number follows 324, and a landing checks the number again on its own base. The landing of ruling 325 as a record rests on ruling 275 (exchange/RULINGS_2026-10-13.md:49) and ruling 298 (exchange/RULINGS_2026-10-16.md:21), with his seating of 2026-10-29 as the act recorded; ruling 325 grants nothing to its own landing. A unit that relies on ruling 325 cites it only after it is on main.

Under ruling 241 (exchange/RULINGS_2026-10-11.md:29), the words he seated appear in ruling 325 as operative clauses, the 25 sentences of the table on which the units that will carry them rest; nothing else of his is quoted here, and all other wording in ruling 325 is the record's.

On 2026-10-29, on the private review page that ruling 323 set up, he seated each sentence meant for members that the page listed, 25 in all. Each choice was his own act on that page, and the orchestrator read the 25 choices back from the page's store.

He seated 18 of them as drafted, 6 with the orchestrator's revision and 1 in his own words, and he held none. Where a row below says the orchestrator's revision, the wording is one the orchestrator proposed on the page and he chose; where it says as drafted, he chose the draft wording unchanged; where it says his own words, he wrote the wording himself.

The table numbers the 25 sentences 1 to 25. Each sentence stands between quotation marks exactly as he seated it, with nothing else inside the marks; in row 10, {code} and {minutes} are placeholders, seated as written. The line numbers given for rows 23 to 25 are those of the draft of web/src/ReportPage.tsx reviewed at seating, at commit 9088116b4, and need not match that file on main.

| Row | Where it is to appear | The sentence as seated | How he seated it |
|---:|---|---|---|
| 1 | packages/spine/api/member_code.py FORM_TITLE | “Get a sign-in code” | as drafted |
| 2 | packages/spine/api/member_code.py FORM_MESSAGE | “Enter your phone number or email address linked to campus. If it is on file, we will send a code to it.” | his own words |
| 3 | packages/spine/api/member_code.py HANDLE_LABEL | “Phone number or email address” | as drafted |
| 4 | packages/spine/api/member_code.py SEND_BUTTON | “Send a code” | as drafted |
| 5 | packages/spine/api/member_code.py ACK_TITLE | “Check your phone or email” | as drafted |
| 6 | packages/spine/api/member_code.py ACK_MESSAGE | “If that phone number or email address is on file, a code is on its way. Enter the code below, with the same phone number or email address.” | the orchestrator's revision |
| 7 | packages/spine/api/member_code.py CODE_LABEL | “Sign-in code” | the orchestrator's revision |
| 8 | packages/spine/api/member_code.py VERIFY_BUTTON | “Sign in” | as drafted |
| 9 | packages/spine/api/member_code.py CODE_SUBJECT | “Your sign-in code” | as drafted |
| 10 | packages/spine/api/member_code.py CODE_MESSAGE | “Your sign-in code is {code}. It expires in {minutes} minutes. Do not share it with anyone. If you did not ask for it, ignore this message.” | the orchestrator's revision |
| 11 | packages/spine/api/member_code.py FRESH_TITLE | “You are signed in” | the orchestrator's revision |
| 12 | packages/spine/api/member_code.py FRESH_MESSAGE | “Your code was accepted, and this browser is signed in.” | as drafted |
| 13 | packages/spine/api/member_code.py STALE_TITLE | “One more step needed” | as drafted |
| 14 | packages/spine/api/member_code.py STALE_MESSAGE | “Your code was accepted. A second check is needed before your record can be shown, and that step is not open yet. If you need help now, contact your campus safety office. In an emergency, call 911.” | the orchestrator's revision |
| 15 | packages/spine/api/member_code.py RECORD_LINK | “See your record” | as drafted |
| 16 | packages/spine/api/member_code.py SIGN_OUT | “Sign out” | as drafted |
| 17 | packages/spine/api/member_record.py RECORD_TITLE | “Your record” | as drafted |
| 18 | packages/spine/api/member_record.py WITHHELD | “Anything that needs a further check is not shown here.” | as drafted |
| 19 | packages/spine/api/member_record.py KIND_LABELS[delivery] | “A notice sent to you” | as drafted |
| 20 | packages/spine/api/member_record.py KIND_LABELS[declared_dependency] | “A need you told us about” | as drafted |
| 21 | packages/spine/api/member_record.py SIGNED_OUT_TITLE | “Signed out” | as drafted |
| 22 | packages/spine/api/member_record.py SIGNED_OUT_MESSAGE | “This browser is now signed out. If this is a shared device, close this window too.” | the orchestrator's revision |
| 23 | web/src/ReportPage.tsx :403 (confirmed) | “This guidance was recorded.” | as drafted |
| 24 | web/src/ReportPage.tsx :406-407 (failed) | “We could not confirm that this guidance was recorded. Do not wait for confirmation — call the numbers above.” | as drafted |
| 25 | web/src/ReportPage.tsx :410 (retry button) | “Try recording this guidance again” | as drafted |

Seating authorizes these 25 sentences as the wording for the places the table names, and nothing more. It authorizes no real use: no real campus, no real member reading them and no real people's data. Any decision on real use is kept for him, as the section headed Reserved to the founder says. Any sentence for members that the table does not hold, and any change to one of these 25, is not seated by ruling 325 and needs him to seat it. Ruling 325 does not say that any of these sentences is on main: when ruling 325 was prepared, the two files named for rows 1 to 22 were not on main, and the file named for rows 23 to 25 was on main without any of those three sentences.

No ruling is named as overruled.

Ruling 325 is a prepared record, and its preparation is no claim that it is on main. It still needs independent review, the gate, CI, a records review and an ordinary landing before it can land, and preparing it neither implements nor accepts any unit that would carry these sentences.
<!-- END ruling 325 -->

OWED: no test found for the whole; in part (reading): rows 23 to 25: 3 of the 3 sentences probed stand in ReportPage.test.tsx, a11y.test.tsx (string search by program); rows 1 to 22: 0 test file(s) name member_code or member_record

**ruling 347 (2026-10-31)** · source `exchange/RULINGS_2026-10-31.md:71-75`

<!-- BEGIN ruling 347 | exchange/RULINGS_2026-10-31.md:71-75 -->
## 347 · The accessibility floor rises to WCAG 2.2 AA

His choice in batch 3: “WCAG 2.2 AA (Recommended)”.

Every surface that members or operators use now has WCAG 2.2 AA as its accessibility floor, up from WCAG 2.1 AA, which D-008 (DECISIONS.md:375) ratified; among the criteria 2.2 adds are target size, focus that is never hidden, and sign-in that is accessible. D-008's wording is left unedited by this record. No earlier ruling is overruled.
<!-- END ruling 347 -->

OWED: no test found (not established: 2 test file(s) say WCAG, 0 say WCAG 2.2 (word search by program over both test trees); by the maker's reading of the two lines, one is contrast arithmetic and one quotes the earlier 2.1 floor)

**ruling 348 (2026-10-31)** · source `exchange/RULINGS_2026-10-31.md:77-81`

<!-- BEGIN ruling 348 | exchange/RULINGS_2026-10-31.md:77-81 -->
## 348 · English and Spanish now

His choice in batch 3: “English + Spanish now (Recommended)”.

LA-1 and LA-2 are built straight away, in Spanish as well as English. He either names a single native Spanish speaker as reviewer, or else gives authority, at his own cost, for a translation service run by professionals; whichever he does is his act. Before the Spanish wording is seated, a Spanish word that trips the tripwire brings up an emergency message in both languages, carrying a DRAFT mark, and that message is his to seat. While it is unseated no real member reads it and only the fictional campus is in use, but that limit comes from ruling 323, at exchange/RULINGS_2026-10-29.md:88, and from ruling 339, and it is no part of this option. No earlier ruling is overruled.
<!-- END ruling 348 -->

OWED: no test found

# Stop and consent

**ruling 116 (2026-09-25)** · source `exchange/RULINGS_2026-09-25.md:57-58`

<!-- BEGIN ruling 116 | exchange/RULINGS_2026-09-25.md:57-58 -->
## 116 · STOP IS PER CHANNEL, AS TODAY — RULED 2026-09-25 (02:39 IST), through the question tool (Monday's item 2)
*Asked:* "Today SMS STOP covers SMS only; no production route lets a member opt out of email before a first email (the ESP complaint webhook needs a prior delivery). What does a member's STOP promise?" **Selected: "Per-channel opt-out, as today"** (the hand had recommended one opt-out for all wires). *As offered:* "STOP withholds only the channel it arrived on; email opt-out arrives with the first email's own link. Smaller; a member who said stop by SMS may still be emailed." *The hand's reading: the promise is per channel; the clause "email opt-out arrives with the first email's own link" is engineering the hand owes — every first email carries a working opt-out, witnessed; the member's standing surface (ruling 113) shows opt-outs per channel.*
<!-- END ruling 116 -->

kept by: test_journey_3_recipient_guided.py Mailbox; test_notice_page.py EmailStopLink; test_notice_page.py EmailStopLink::_link (+2 more)
changed by: extended by ruling 211 (a true confirmation, and STOP ALL)

**ruling 211 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:496-496`

<!-- BEGIN ruling 211 | exchange/RULINGS_2026-09-30.md:496-496 -->
**Ruling 211 — what STOP stops (ruling 116 kept).** He took the option offered first: "A true confirmation, and STOP ALL (Recommended)" — "The confirmation names what stopped and what did not. Replying STOP ALL, or one tap at her own door, stops routine notices on every channel; emergency alerts may still be sent. The ambitious road within your ruling. Cost: a new keyword is a new promise; a person who sends it misses routine notices everywhere." Not selected: "A true confirmation only" (offered as the second choice); "As today". *The hand's reading: unit ST-1. STOP stays per channel (ruling 116); its confirmation says truthfully what stopped and what did not; STOP ALL by text, or one act at her own door (MB-2), withholds routine notices on every channel; emergency alerts are unaffected, as today; START restores as today and its scope is said in the reply. Carrier-reserved keywords are checked against the provider's own handling at U5 (R-0's record), and the sentences are his (ruling 201).*
<!-- END ruling 211 -->

OWED: no test found

# Who may see what, and who may act

**ruling 13 of 2026-09-02** · source `exchange/RULINGS_2026-09-02.md:26-26`

<!-- BEGIN ruling 13 of 2026-09-02 | exchange/RULINGS_2026-09-02.md:26-26 -->
13. **Q10 what is a secret — RULED (d-print):** redact the reporter's `note`/`what` wherever printed or logged (precedented); the free text itself stays the mission's irreducible content (his F-004 ruling); the deriver is not bounded.
<!-- END ruling 13 of 2026-09-02 -->

OWED: no test found

**ruling 21 of 2026-09-02** · source `exchange/RULINGS_2026-09-02.md:38-38`

<!-- BEGIN ruling 21 of 2026-09-02 | exchange/RULINGS_2026-09-02.md:38-38 -->
21. **Q10's SHARPER FORK (the amendment's own question: is a hand allowed to write anything about a secret except the declaration itself?) — RULED: NO, DERIVE EVERYTHING.** A hand writes only the declaration; every mapping, table and alphabet about secrets is generated from it and a witness refuses a typed one (the lane's count: six axes, one derived; the proof table 41% typed; the mark alphabet never derived). His (d-print) ruling on the original question stands beside it.
<!-- END ruling 21 of 2026-09-02 -->

OWED: no test found

**ruling 15 of 2026-09-03** · source `exchange/RULINGS_2026-09-03.md:25-25`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 15 of 2026-09-03 | exchange/RULINGS_2026-09-03.md:25-25 -->
**15. Autonomy by presence (C3 of the letter interview, ruled 2026-09-03).** The hand's FIRST recommendation in `AUTONOMY_BY_PRESENCE_2026-09-03.md` is the build's direction: three MEASURED presence states (ATTENDED by acks on a taken watch; REACHABLE by answered pages; UNATTENDED otherwise), an authority matrix as ratified data (act class × presence state → key-holder, deadline, pre-ratified default), a page chain that may never end in nobody, and a morning review of every unattended act with a wall for the unreviewed. Presence changes only who holds the key and how long the machine waits; never the chain: guidance never waits, the judgment ceiling never moves, every act recorded with its mode. Its six forks (the outward call; the deadlines; who sets the defaults; whether REACHABLE counts as attended; the morning reviewer; the seating section now) return to him at their arcs with drafts; nothing lands before they are ruled. Docketed after the seating and the console lane. His words: "Yes, the first recommendation is the direction."
<!-- END ruling 15 of 2026-09-03 -->

OWED: no test found

**ruling 48 (2026-09-15)** · source `exchange/RULINGS_2026-09-15.md:162-172`

<!-- BEGIN ruling 48 | exchange/RULINGS_2026-09-15.md:162-172 -->
## 48 · THE SHRED IS SLICE-SCOPED — RULED 2026-09-15

**Asked:** *Should erasure stay slice-scoped by default (everything one person holds on one
case, as built), or should a narrower class-scoped erase exist alongside it?* Zero
production callers by an AST sweep of 237 files.

**Selected:** *"Slice-scoped as built; narrower erase when a real need appears."* A
data-protection primitive is shaped by a real deletion-request shape, not a speculative one.
This closes the open question at `build/audit/overnight-forks.md:92`.

**Not selected:** leave the fork open; add a class-scoped erase now.
<!-- END ruling 48 -->

OWED: no test found

**ruling 140 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:127-131`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 140 | exchange/RULINGS_2026-09-30.md:127-131 -->
## 140 · THE FICTIONAL CAMPUS GETS A FICTIONAL SHIELD OFFICER AND NAMED BACKUP, SEEDED BY THE HAND; REAL SEATS ARE HIS ALONE — RULED 2026-09-30 (Q19); answers the question ruling 75 left unasked
**Asked:** "The shield-officer seat and its named backup do not exist, so elevated cards are withheld and the elevation producer cannot be built. Who fills them, and when?"
**Selected: "Fictional holders now; real seats yours (Recommended)".** *As offered:* "On the fictional campus the hand seeds a fictional shield officer and a fictional named backup, so that elevation, the officer's review and the elevated work-order leg can be built and witnessed end to end. On any real campus both seats are created by you and by no one else; the build refuses to seed them outside the fictional enclosure."
**Not selected:** "You create them first" (offered as the second choice).
*The hand's reading: FF-10 is answered. The seed is refused by the build outside the fictional enclosure, and that refusal is witnessed. Ruling 75's other precondition — the work-order cadence value — is a provisional setting (72) the hand sets and he ratifies weekly.*
<!-- END ruling 140 -->

kept by: test_operator_roles.py OperatorRoles::test_a_SHIELD_SEAT_outside_the_FICTIONAL_ENCLOSURE_is_REFUSED (+1 more)

**ruling 144 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:154-158`

<!-- BEGIN ruling 144 | exchange/RULINGS_2026-09-30.md:154-158 -->
## 144 · IN PHASE 1 A RECEIPT OPENS ONE REPORT'S STATUS; A ONE-TIME CODE OPENS THE MEMBER'S RECORD AND STANDING — RULED 2026-09-30 (Q23); answers the door half of Q-36
**Asked:** "Campus sign-on is Phase 2. In Phase 1, what must a current member present to see their own record and standing?"
**Selected: "Receipt for one report; a code for the record (Recommended)".** *As offered:* "The receipt given at report time opens that one report's status and nothing else. A one-time code sent to the contact on file opens the member's whole record and standing: throttled, every view logged. Departed members keep your architecture's stricter door, where a handle alone never suffices. Campus sign-on replaces the code in Phase 2."
**Not selected:** "A code, every time" (offered as the second choice); "Receipt only until sign-on".
*The hand's reading: two doors, never merged. The receipt's door answers for one report and discloses nothing of any other. The code's door is the member's own record of ARCHITECTURE §5.7 ("The member's own record (E10.6)") with `access.member_view` sealed on every view; its code travels on the fake wires until a real wire is his activation. The departed member's door is untouched: canon's proofing law stands as written. Every word a member reads at either door is drafted by the hand and seated by him (SR-5). The code's lifetime, length and throttle are provisional settings (72).*
<!-- END ruling 144 -->

kept by: test_appeals.py Appeals::test_EACH_of_the_FOUR_answers_is_SEALED_and_SHOWN; test_appeals.py Appeals::test_a_receipt_on_a_campus_that_is_NOT_FICTIONAL_contests_NOTHING; test_deflection_channel.py DeflectionChannel::test_nonweb_successful_reentry_readback_remains_channel_neutral; test_disposition_preflight.py DispositionPreflight::test_the_reporters_status_opens_only_through_her_receipt; test_journey_1_member_reports.py JourneyOne::test_A_MEMBER_REPORTS_and_a_STRANGER_VERIFIES_EVERY_LEG (+5 more)
changed by: widened by ruling 261 (the receipt link may also file a contest)

**ruling 145 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:160-164`

<!-- BEGIN ruling 145 | exchange/RULINGS_2026-09-30.md:160-164 -->
## 145 · THE TIER WORD IS `phone_matched`, AND IT IS PROVENANCE ONLY — RULED 2026-09-30 (Q24); answers the word half of Q-36 (migration 0078's question)
**Asked:** "A texted report from a number the intake matched to a member enters as 'unverified' today. Should a tier word exist for it (Q-36)?"
**Selected: "phone_matched, provenance only (Recommended)".** *As offered:* "The word says exactly what happened, the number matched, and claims no more: a sender's number can be forged, so it never counts as authentication and opens no door by itself. Operators can tell a matched member's text from a stranger's. One migration and one cell in your tier list, brought to you for ratification by digest."
**Not selected:** "Two words" (offered as the second choice); "No new word".
*The hand's reading: the word is ruled; its cell in the architecture's tier list (ARCHITECTURE.md, "Verification tiers are explicit") is NOT written by this ruling. The hand brings the exact cell for his ratification by digest and enacts it under ruling 95 only then; the migration that widens the store's tier CHECK lands with or after that enactment, never before it. No door, no authority and no reach decision reads the word as authentication, and that is witnessed.*
<!-- END ruling 145 -->

OWED: no test found (not established: phone_matched stands in 1 test file(s), test_sms_inbound.py, where by the maker's reading a comment says the schema on main has no such tier word)

**ruling 165 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:330-333 + 351-351`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 165 | exchange/RULINGS_2026-09-30.md:330-333 | part 1 of 2 -->
## 165 · THE MEMBER DOORS' THROTTLES ARE DISCERNMENT, BY A PRECEDENT ROW HE ADDS TO §18 — RULED 2026-09-30 (Q44); answers the scope brief's Q2
**Asked:** "Phase 1 must put time-limited lockouts on a member's own doors (the receipt door's throttle, the one-time-code door's throttle, the appeal rate limit; AC-13's floor makes the throttle legs mandatory). Your constitution says "banning, throttling, or limiting a person — even an attacker — is an adverse judgment" (E9.6), and the Judge-Agent charter must exist before any feature that judges a person. Its §18 table calls an expiring, content-triggered per-source limit "discernment", but these are identity-keyed, so under E2.4 they resolve as judgment unless you say otherwise. How are they classed?"
**Selected: "Discernment, by a precedent row (Recommended)".** *As offered:* "You add one precedent row to §18 (a sealed file, so your keystrokes; I draft it): an expiring, identity-keyed throttle on a person's own door, which never removes their right to be answered by a named human, is discernment. The member doors are built to that bound now; the charter is still owed before any real judging feature, and "no feature judges a person in Phases 1–4" stays true by construction."
**Not selected:** "Judgment; charter first" (offered as the second choice); "Build no person-keyed throttle".
<!-- END ruling 165 -->

<!-- BEGIN ruling 165 | exchange/RULINGS_2026-09-30.md:351-351 | part 2 of 2 -->
*165:* the member doors' throttles (the receipt door, the one-time-code door, the appeal rate) are built as discernment within the bound his precedent row states. **The row, drafted for his keystrokes in §18's "Person-judgment examples table (E6.6)" of `3_Engineering.md`, in the table's own form, after "Per-source rate limit that expires ≤24h, content-triggered":** `| A throttle on attempts at a person's own record doors (the report receipt, the one-time code, the appeal), keyed on the identity presented and expiring within 24h — it never blocks or delays a report or an emergency redirect, never removes the person's right to be answered by a named human, and every throttling is logged | Discernment — ungated (founder precedent, ruling 165 of 2026-09-30) |`. It goes to him in the next digest with the file and line; until he types it, the member units are built to that exact bound and cite this ruling. The oracle's judgment-invariants waiver ("no appeal path") becomes false the day the appeal door lands: that amendment is his act on his sealed file, brought to him then.
<!-- END ruling 165 -->

OWED: no test found for the whole; in part (reading): test_appeals.py Appeals::test_the_THROTTLE_s_digest_lives_on_its_SHORT_clock_never_in_concerns (part, by its name: the appeal throttle's record is short-lived; the right to a named human is not in the name)

**ruling 206 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:484-484`

<!-- BEGIN ruling 206 | exchange/RULINGS_2026-09-30.md:484-484 -->
**Ruling 206 — "any person about whom our systems hold a record".** He took the option offered first: "A human-answered door in Phase 1 (Recommended)" — "Every member page carries a route to ask. The request goes to the campus's named shield officer (a fictional seat now), who proves who is asking by canon's proofing law, answers within a ratified clock, and seals the answer. No self-service for non-members. Every person has a named human from the first claim: the ambitious road. Cost: one more Phase 1 unit, and officer workload on a real campus." Not selected: "A row now; built in Phase 2" (offered as the second choice); "Members only until a campus asks". *The hand's reading: a Phase 1 unit, AP-1 ("any person"), with its ledger row: a published request route; the request is a task for the fictional shield officer (ruling 140's seat) with a provisional answer clock that escalates to the named backup; identity is proved by canon's proofing law for departed members, extended to a person who is not a member, and nothing is disclosed before it; the answer and any contest are sealed; no self-service view for non-members. What the officer may disclose about a third party is bounded by the shield and by AC-16 (never who reported). Real seats and the real proofing practice are his at activation. Every sentence on the route is his (ruling 201).*
<!-- END ruling 206 -->

OWED: no test found

**ruling 209 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:490-490`
index class: STANDING, kind OPERATIONS; included on its own words

<!-- BEGIN ruling 209 | exchange/RULINGS_2026-09-30.md:490-490 -->
**Ruling 209 — the provisional numbers (ruling 72 amended).** He took the option offered first: "Fictional campus now; real at seating (Recommended)" — "Every number is registered with its reason in one file and binds the fictional campus only. No real campus can be activated until its own values are set with its staff and ratified by you then, and the build enforces that. You strike any number at any time. Cost: you do not read forty numbers now; you read each campus's at its seating." Not selected: "Weekly, as ruled" (offered as the second choice); "Read them all now". *The hand's reading: ruling 72's weekly ratification is replaced. Every provisional number is entered in `exchange/PROVISIONAL_SETTINGS.md` with its reason and binds the fictional campus; unit ACT-1 makes activation of a real campus refuse while any setting of that campus is unset or unratified (`tenants.activated_at`, which nothing reads today); a number canon's Registry already ratified stays as ratified unless a ruling moves it. No unit waits on a number's ratification; RX-2's retention clocks, DM-1's hold, the member code's lifetime and the rest are set by the hand under this ruling. He strikes any number at any time.*
<!-- END ruling 209 -->

OWED: no test found

**ruling 213 (2026-10-01)** · source `exchange/RULINGS_2026-09-30.md:500-500`

<!-- BEGIN ruling 213 | exchange/RULINGS_2026-09-30.md:500-500 -->
**Ruling 213 — console reads without a session (Q-13; his H3 ruling of 2026-08-27 superseded on the bytes).** He took the option offered first: "Gate every console read (Recommended)" — "Every console route requires a witnessed operator session; the guard test's open list is emptied. One small unit. Cost to a person: none; a local demo needs a sign-in." Not selected: "Queue stays open, without words" (offered as the second choice); "Leave open until a real campus". *The hand's reading: unit QG-1, Phase 1, lane M, first in the order: every `/api/console/*` read requires the operator session; `test_console_route_guard.py`'s DOCKETED_OPEN list is emptied and the test then fires both ways; the member's own routes are untouched.*
<!-- END ruling 213 -->

OWED: no test found (not established: test_console_route_guard.py on main still names 1 console read(s) in its open list (DOCKETED_OPEN), which the ruling says is emptied)

**ruling 240 (2026-10-11)** · source `exchange/RULINGS_2026-10-11.md:25-27`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 240 | exchange/RULINGS_2026-10-11.md:25-27 -->
**Ruling 240 — FD1c's deleting principal: option A (item 13).** Asked: "FD1c (item 13): may a second application principal hold DELETE on one table? Q8/0116 says spine_app never deletes; FD1c's migration creates a NOLOGIN cleanup role with SELECT+DELETE on member_web_attempts under forced row security." He took the option offered first: "Option A: one named deleting principal, scoped and NOINHERIT (Recommended)" — "Admit spine_member_web_cleanup as the one deleting principal, scoped to this one table, NOINHERIT when granted to spine_app at Gate A so has_table_privilege(spine_app, DELETE) stays false and 0116's rule test stays true; the access-matrix law names the single admitted writer and pins its cells; the role-count pin moves 5 → 6 with your decision as its record. One cure round and three doors.". Not selected: "Option B: no application principal deletes".

*The hand's reading:* Q8/0116 stands for `spine_app`; one named principal, scoped to one table, is admitted; the access-matrix law's text and its role-count pin move with this ruling as their record (a checker change: ordinary door, 64(b) door, the entry in the maker's branch).
<!-- END ruling 240 -->

OWED: no test found

**ruling 312 (2026-10-16)** · source `exchange/RULINGS_2026-10-16.md:91-95`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 312 | exchange/RULINGS_2026-10-16.md:91-95 -->
## 312 — Narrow own-action recovery after browser-state loss

The founder selected “Authorize narrow own-action recovery (Recommended)”. A signed-in operator may discover and recover only their own unacknowledged triage actions on cards they are still entitled to see, including completed cards no longer listed in the active queue, after losing all browser state. The recovery list may disclose only an opaque command identifier, the permitted card link, the operation if needed, and an honest status such as prepared, committed or refused. It excludes other operators, report text, claims, reasons, hidden-card counts and associations whose disclosure is no longer lawful. Retention must be bounded and registered; expired or revoked access remains unavailable.

This is the exact visibility extension identified in review 5228 at SHA256 2bfe2b631adfdb89a4aa13801b453e52922dd28eac57b9f6384fcb39df9a3450 under ruling 259. It grants neither general history access nor real keys, deployment or real use. The grant does not certify implementation, privacy, transaction correctness, recovery or acceptance.
<!-- END ruling 312 -->

OWED: no test found

# The record and its proof

**ruling 83 (2026-09-24)** · source `exchange/RULINGS_2026-09-24.md:789-813`
index class: ONE-TIME; included on its text (maker's reading)

<!-- BEGIN ruling 83 | exchange/RULINGS_2026-09-24.md:789-813 -->
## 83 · RATIFICATION RECOVERY PROCEEDS BY BOUNDED CURRENT REPLACEMENT — RULED 2026-09-24

**Asked:** "D-11 · The ratification-recovery question (asked 2026-09-19;
RATIFICATION-RECOVERY-DECISION.md with its advisory review): may a present operator's
judgment, bound to the reviewed sources and never backdating the earlier act, replace an
earlier ratification (bounded current replacement), or does each earlier act need your
individual disposition? It gates recovery discharge (M-6/M-7), not today's critical path."

**Selected:** "A — bounded current replacement (Recommended)" — "As proposed: a present
operator's judgment bound to the reviewed sources; the earlier act is never backdated; the
replacement is recorded as its own dated act."

**Not selected:**
- "B — your dispositions for terminal-quarantine only" — "Bounded replacement for the rest;
  each terminal-quarantine item comes to you individually."
- "C — your disposition for every item" — "Every earlier act waits for your word, one by
  one."

**Amends or narrows:** Settles the question of 2026-09-19 as
`RATIFICATION-RECOVERY-DECISION.md` (digest beginning `26b290b6`) proposed: a present
operator's judgment, bound to the reviewed sources, replaces the earlier ratification as
its own dated act; the earlier act is never backdated or rewritten. Recovery discharge
(M-6/M-7) may proceed on it when its lane reaches it; it is not on the critical path.

**Interest:** not named to him. The hand has none today.
<!-- END ruling 83 -->

OWED: no test found

**ruling 132 (2026-09-30)** · source `exchange/RULINGS_2026-09-30.md:75-79`

<!-- BEGIN ruling 132 | exchange/RULINGS_2026-09-30.md:75-79 -->
## 132 · BELIEF TIME RESTS ON THE DATABASE'S CLOCK, BESIDE THE SOURCE'S CLAIM — RULED 2026-09-30 (Q11)
**Asked:** "When the record says what the system believed at a past time, whose clock must that belief rest on?"
**Selected: "The database's, beside the source's (Recommended)".** *As offered:* "Two database-stamped columns are added beside the source's own stamps; the read is built on them from the start. No later write can change a past answer, and the source's claim is kept. Cost: a migration and a trigger; test histories are written in real time order and read their times back; the read can be asked at a sealed assessment's own moment."
**Not selected:** "The source's, disclosed" (offered as the second choice); "The database overwrites the source".
*The hand's reading: FF-12 is answered with its option (c). The as-of read is NOT built on the writer's stamps first and moved later: its plan returns to its author to be built on the database-stamped pair from the start, and the generative harness's reference model takes the same basis.*
<!-- END ruling 132 -->

OWED: no test found
changed by: applied to a queued deflection by ruling 173

**ruling 262 (2026-10-13)** · source `exchange/RULINGS_2026-10-13.md:13-13`

<!-- BEGIN ruling 262 | exchange/RULINGS_2026-10-13.md:13-13 -->
**262 — Item 52, the staging area.** Question: "Item 52, the staging area: confirm that permanence begins at the fold, land the guard on every staged row now, and commit the deployment-side closure (the fold under its own role; the app role unable to append to the sealed chain; DISABLE TRIGGER refused to non-superusers) before any real campus?" Selected: **"Confirm, land the guard, commit shape b wide (Recommended)"** — "The record's reading stands; STAGING-1 lands; the fold's own role, the chain closed to the app role, and the owner's DISABLE TRIGGER refused become a committed hardening before the first real campus, built when your deployment hand is available."
<!-- END ruling 262 -->

kept by: test_criteria_expand.py Expansion (+1 more)

**Machine-selected verification classes · 2026-11-25 UTC · issue #958**

Asked whether a future signed export should let its reader verify exactly which routing event supplied a machine-selected class. The founder answered **“Record and verify the source event.”** The decision was recorded on the issue at 19:31 UTC. [Question, evidence and decision](https://github.com/librationhq/platform/issues/958)

kept by: `test_attestation_source.py`, `AttestationSource.test_machine_attestation_names_and_verifies_the_source_with_either_fold_timing` and `RideBackSource.test_ride_back_approval_records_and_verifies_the_machine_leaf_source`.

# Rulings of the sitting of 1 December 2026 (given in Buildout's session; recorded on issue 563)

**Ending a notice that is still being sent · 2026-12-01 UTC · issue 563**

Asked: "Today a notice that is still being sent cannot be ended by anyone: the console answers that the honest answer is to wait, and only a campus-wide freeze stops the wire (it ends nothing and opens no follow-up). If the notice is wrong, people keep being texted wrong guidance. This sits beside your safety ruling on ending notices, so it is yours. What should be possible?"

He selected: **"A named human may end it (Recommended)"**: "A signed-in seat may end a notice that is still being sent, with a typed reason. The texts not yet sent are withdrawn as never sent; everyone not proven reached is owed a named human's follow-up, exactly as when a notice's clock ends; the record says who ended it and why. A correction to those already texted is the existing confession path. Cost: a seat can cut off guidance some people still needed, so the follow-up for everyone unreached is not optional."

Not selected: "Only to correct harm"; "Keep waiting".

Correction to the question as shown (independent premise audit, 1 December 2026): the description of "Only to correct harm", an option he did not select, said that "a notice that is merely stale or sent to the wrong audience cannot be stopped until its clock ends". That was untrue: a campus freeze stops its sending at any moment, and once sending has ended a named human can end the notice by resolving it.

To be built under issue 1181.

OWED: no test yet.

**Who may close a follow-up · 2026-12-01 UTC · issue 563**

Asked: "Today any signed-in operator can close any person's follow-up (a ruling of yours names 'a signed-in operator' as the gate, and an open issue says closing stays that way), although each follow-up now names one seat that holds it. An audit closed another seat's follow-up with a seat that had no part in it. Who may close a follow-up?"

He selected: **"Holder, or recorded take-over (Recommended)"**: "Only the seat that holds the follow-up closes it. Any other seat must first record taking it over, with a reason, which names the new holder in the record; then it may close. A seat that does neither is refused and nothing is written. Same pattern as pages (only a seat the page was sent to may acknowledge it). Cost: one more step when a colleague covers, and a follow-up nobody holds needs a take-over before it can be closed."

Not selected: "Anyone, but said plainly"; "As today".

Correction to the question as shown (independent premise audit, 1 December 2026): the question put "a signed-in operator" in quotation marks as words of a ruling of his; they are not its words. The ruling meant (R4a, 12 August 2026) is not in this record; its words stand in a code comment of a database migration: "(a) the RESOLVE act behind require_operator (named human closes the last inch, reasoned, sealed — the withdraw precedent)." They say nothing of which seat holds a follow-up, so the description of "As today", an option he did not select, which said "Your ruling stands unchanged.", gave that option an advantage it did not have: a holder check changes none of those words.

To be built under issue 1182.

OWED: no test yet.

**A held notice when the roster replaced her number · 2026-12-01 UTC · issue 563**

Asked: "Corrected question. A notice is waiting to be sent to a member and the roster replaces her phone number meanwhile. Your ruling of 2 September says: at the moment of sending, look up her current contact and send there; if the roster has none, withhold and open the human follow-up. Main today does not do this (it sends to the old number). This morning, on my wrong statement of that ruling, you chose 'emergency notices only'. What should stand?"

He selected: **"Ruling 7, plus a check (Recommended)"**: "Every held notice, in every band, goes to her current contact on the roster at the moment of sending, as you ruled on 2 September; nothing goes to the replaced number. Added beside it: for an emergency notice the named human's follow-up still opens so that someone confirms she was reached (what you selected this morning), and the record says the address changed while the notice waited. Cost: a roster mistake sends her notice and its link to a wrong number, which is the same exposure every notice written after the change already has."

Not selected: "Keep this morning's answer"; "Ruling 7 exactly".

This replaces the answer he gave earlier the same day to a question that misstated ruling 7; both answers are in Buildout's comments of that day on issue 563.

To be built under issue 1086.

OWED: no test yet.

**Her words on a contest of an elevated report · 2026-12-01 UTC · issue 563**

Asked: "The appeals screen for staff is the next journey step. When a member reports something that implicates someone inside the campus's own chain, the report's content is hidden from every staff seat in the queue. But if she then contests a decision on it, her contest's own words are today readable by every seat. On such a contest, who may read her words?"

He selected: **"Only the seat that answers (Recommended)"**: "Her words are shown only to the one seat that holds the contest and must answer it. Every other seat sees only that a contest is waiting, for how long, and who holds it. A seat in the implicated chain is shown nothing and is never made its holder. A seat that takes it over sees her words once it has recorded the take-over with its reason. Her words get nearly the protection of the report they are about, and someone can still read what she says is wrong. Cost: a seat deciding whether to take over cannot read the contest first."

Not selected: "Any seat outside the chain"; "No seat reads them".

To be built under issue 652.

OWED: no test yet.

**The freeze switch · 2026-12-01 UTC · issue 563**

Asked: "The freeze switch (your ruling R2: a named human stops every send on a campus, and lifting is the same ceremony reversed). Two known defects stand on it: an operator types a reason, a colleague freezes or lifts meanwhile, and her screen still sends her act with the old reason. So her lift, written for freeze one, can lift a colleague's newer freeze two. The cure makes the server refuse such an act, which narrows R2, so it is yours. What should happen?"

He selected: **"Refuse the lift, never the stop (Recommended)"**: "A lift names the freeze it was typed for; if another freeze now stands, the server refuses it and shows her the newer freeze and its reason, so a colleague's stop is never lifted by mistake. A stop is never refused: it always freezes at once, and when the situation changed since her reason was typed, the record says so and her screen asks her to confirm or replace the reason afterwards. The stop keeps working under every condition; only the dangerous direction gains a refusal. Cost: a stop can carry a reason typed moments before a colleague's freeze and lift, marked as such in the record."

Not selected: "Refuse both when stale"; "Leave both as they are".

Correction to the question as shown (independent premise audit, 1 December 2026): the question said the cure "narrows R2". That holds only for refusing a stop. Refusing a lift typed for an earlier freeze keeps sending stopped, so it tightens the act, and the option he selected refuses only the lift. That option also says "A stop is never refused"; today the server refuses a stop on a campus that is already frozen and names who froze it, which leaves sending stopped. The words of R2 stand in code comments, not in this record.

To be built under issue 1180.

OWED: no test yet.

# Rulings of the sitting of 2 December 2026 — later evening answers (given in Buildout's session by the question dialog; recorded on issue 1277)

**How long a carrier's copy of a text is recognised, and of which texts · 2026-12-02 UTC · issue 1277**

Asked: "Nothing is decided until you answer. What "recognised" means, as shown: "When a phone carrier is unsure a text reached us, it delivers the same text again. Today the platform files every copy: two cards for the staff and, for an emergency, two pages to the person on call. The change being built recognises a copy by the carrier's message number together with the same phone, the same words and the same campus, answers it as the first was answered, and files nothing new. It covers the consent words too: a copy of STOP, STOP ALL or START writes no new consent act." On 2 December you selected A in R9's first group and wrote in the second: "Not sure, battle this decision with your sidekick"; Buildout read no letter as an answer (record). Buildout conceded A: main recognises no copies today, so A would take from an emergency text something it has now; your ruling 127 says "A false alarm costs a page; a miss costs far more."; four providers document redelivery over 22 to 28 hours; and nobody has shown that inbound message numbers are never reused (concession). The Side-Kick withdrew five claims that did not hold: retries of "up to 72 hours" (about a day is documented); colliding SMPP message numbers (an inbound SMPP text carries none); that A's replay answers only "Your report was received" (it opens with the instruction to call 911); that ruling 128's "never episodes" and two code comments decide copies (the first is the recorder's reading, the others analogies); and that the race against E is narrow (it is not) (sign-off; check). What of its case held: A's window spans about a day; under your ruling 126 no act releases a copy as a duplicate, though each can be ended by its own attempt and confirmation; without E, a reused number could leave a real STOP undone without telling her (concession; check). At 17:51 UTC Buildout and the Side-Kick signed D + E first and D alone second: Buildout, "I moved from A"; the Side-Kick, "I sign" (closing; sign-off). Consolidation, which went in with A first and D second, answered at 17:59 UTC: "Consolidation moves from `A` to `D + E` first, `D` alone second" (consolidation). This is a trade between protected people: the person in danger whose second text could be taken for a copy (A, B and E alone; under D alone and D + E, if the product does not hold her words as an emergency) against the on-call and the next person in danger behind a queue of copies (D alone and D + E), the member whose STOP is left undone (A, B and D alone) and the member whose START is undone (D + E and E alone) (shown; concession; check). A trade stays yours. "(Recommended)" may stand only on an option both Buildout and Consolidation give first: both now give D + E first, so the dialog marks D + E (closing; consolidation). It is not a default. Your answer releases the shape of issue 486's store of carrier copies, which cannot be changed once it lands; the rest of issue 486 goes ahead now (shown). Under the form both sides signed, the store records every delivery so that either policy can be read from it (concession; closing). As shown: "R9 alone does not start the cure of issue 486: it also waits on the text of three rulings only you can read (196, 3 of 2 September (c) and 186 (c)), which Buildout has asked you for in its session (its addendum, 21:50 UTC, quoted under R9)." The independent reader who certified the cure's choices made its start conditional: if those rulings do not ask for the cure's core, that a retry makes no second report or page, the core is itself a trade for you (shown). When you saw R9, the marked defect of issue 486 held pull request 1160, the change for issue 1204 and every later change to the main API file (shown). As shown: "Under every option, old records stay: nothing removes them until a maintenance role like ruling 172's exists for them. How long the rows are kept and who removes them is the "approved retention policy" issue 486 names: that stays yours and is owed before real use." The cure's start for issue 486, and the certificates of two of its choices, were made conditional on your rulings 196, 3 of 2 September (c) and 186 (c) asking for its core, that a retry makes no second report or page (shown); under D + E and under D alone a carrier's retry of an emergency text makes a second held card and a second page (shown), and under D + E a copy of STOP or STOP ALL acts again where the cure as designed writes no new consent act (shown), so the cure's choices are certified again under the option you choose; whether the existing certificates still stand is not established. Not established: whether any carrier reuses inbound message numbers (facts); whether Bandwidth, Vonage, Sinch and Plivo keep the same message number when they redeliver a text (facts); whether repeated pages teach discounting or cost others in danger (check); whether a carrier enforces STOP itself (check); how often a STOP is retried after a later START (concession); what the three rulings only you can read (196, 3 of 2 September (c) and 186 (c)) say about copies (sign-off; shown); the carrier facts came through search results, each to be checked at its address, and the 27.5 hours are one provider's general webhook schedule, not stated for inbound texts; that an inbound SMPP text carries no message number rests on secondhand sources, not on the SMPP specification, which was not read (facts; check). If you leave R9 out, it stays open and is asked again. Sources: shown = AS-SHOWN-joint4-dialog-1.json; record = RECORD-his-words.md; opening = open-17:23.md; case = round1-side-kick.md; check = CHECK-round1.md; facts = FACTS-carriers.md; concession = round2-buildout-17:46.md; sign-off = round3-side-kick.md; closing = round4-buildout-17:51.md; consolidation = consolidation-position.md. R9 again: how long is a carrier's copy of a text recognised, and of which texts?"

He selected: **"D + E (Recommended)"**: "What it does: A text the product holds as an emergency (a reserved word, 911 or SOS as its own word, or a hit of the danger tripwire) is filed, held and paged at every delivery, as today; STOP and STOP ALL act at every delivery; copies of other texts, START among them, are recognised for a set time (shown). Why one might choose it: No text the product holds as an emergency and no STOP can be taken for a copy; a retry of an old START cannot resubscribe her after her later STOP (shown). Its cost, whole: As shown under D: "a carrier's retry of an emergency text makes a second held card and a second page for the on-call, as today, and a carrier retries when our answer was slow or lost, which is likeliest when many people are texting; it protects only texts the product recognises as emergencies, so a person in danger whose words the product does not hold gets no more than under A". As shown under E: "a carrier's late retry of an old STOP that arrives after her later START stops her routine notices again, as today; she is sent the STOP's reply and must text START once more. That is likelier than a carrier reusing a number, because a carrier retries exactly when our answer to the first STOP was slow or lost." Both frequencies that sentence compares are among the things not established (concession; facts). What the debate changed: Added: each copy of an emergency text is its own card, episode, page, deadline at any hour, backup escalation, attempt and confirmation; nothing coalesces pages until your ruling 128 is built, and then it merges the pages sent to the on-call into one counted page, while each copy keeps its own claim and clock (concession; check). Added: no act disposes of a copy; releasing a held card as a duplicate would look like "Human confirms directly", which you did not select in ruling 126 (case; concession; check). Corrected: "likeliest when many people are texting" is an inference; what is documented is retry after a timeout or a server error (check; facts). Corrected: the late STOP can come up to about a day after a lost acknowledgement, so the race is not narrow in time, and how often it happens is not established; its reply needs a wire not yet built; emergency alerts may still be sent to her (check; sign-off). Dropped: D's clause on a STOP under a reused number, since E acts on every STOP (shown). Who bears it, and life safety: The on-call, paged per copy at any hour, and the backup, paged for each copy not acknowledged in time; the staff who work each copy; the next person in danger, from whom that time is taken, by an amount nobody has measured; the person in danger whose words the product does not hold as an emergency, whose genuine second identical text under a reused number inside the limit gets no card and no page, as under A; the member whose later START a late STOP undoes (check; concession; shown). Under D + E, without a further question (sign-off; closing; concession): copies are recognised for a provisional time beyond the longest documented redelivery (about 27.5 hours), for example 36 hours, registered for the fictional campus under your ruling 209, struck by you at any time; the store of issue 486 records every delivery, so that either policy can be read from it; recognition is a lookup, and no uniqueness constraint in it may refuse or block a repeated emergency text, STOP or STOP ALL; a match with an earlier delivery is shown only in the console, as a later change with words for you to seat. As its own question (concession; closing; check): whether there should be an act to dispose of a copy, given that in ruling 126 you selected "Human attempt, then confirm (Recommended)" and not "Human confirms directly" or "Its own closure word". Named beside it, not asked: your ruling 128's counted page, ruled and not yet built, becomes urgent to build (concession; sign-off). Buildout: first, "I moved from A; I was wrong to weigh a second page above a missed emergency" (closing; comment [number left out]). The Side-Kick: first, "Side-Kick held `D + E`" (sign-off; comment [number left out]). Consolidation: first, "Consolidation moves from `A` to `D + E` first" (consolidation; comment [number left out]). Consolidation's Claude reviewer session gave no choice in the dialog you saw (shown)."

Not selected: "D alone"; "A"; "B, C or E alone (say which)".

Left open by him: whether there should be an act to dispose of a copy, given what he selected and did not select in ruling 126.

To be built under issue 486.

OWED: no test yet.

**The AI spending ceiling: one shared ceiling or one per campus · 2026-12-02 UTC · issue 1277**

Asked: "Q1366: should all campuses share one AI spending ceiling, or each keep its own? Nothing is decided until you answer. Answer "Q1366 B" or "Q1366 A"; neither is a default. If you leave Q1366 out, it stays open, main keeps each campus's own ceiling, as under B, and pull request 1366 stays held (check; refusal). The product stops its automatic understanding of reports for the rest of a calendar month (UTC) once the AI model spending that its ceiling counts reaches $200 in that month (check). At the ceiling, intake still takes a report, but the machine does not classify it, find its owner or draft a question: a human does all of that in triage review, where the stale-card clock still watches (check). For someone in harm's way, the machine's "someone is in danger now" judgement is not made, the card gets no emergency floor and waits in ordinary triage, not ranked by danger, and the 911 line is not raised; a text in the keyword tripwire's words, which needs no model, is still held and placed in the emergency lane (check). What the member sees, and whom a held text pages without the owner-finding step, are not established (check). On main today each campus has its own ceiling: its own month is compared with the one $200 figure (check). Pull request 1366 makes one ceiling shared by every campus on a database, through a new table that totals every campus's spend (check; refusal). Buildout's approver seat refused it on two lines; the one not about wording is this: the ceiling moves from one per campus to one shared by all campuses, "and no ruling shown says so" (refusal). No ruling an agent may read speaks of campuses sharing a budget, and the question is a matter of money, which is yours (check; refusal). Under B, the most the product itself spends in a month is the number of campuses times $200 (check). Under A it is $200 in all (check). Under both, spend can overrun by the passes under way; under A, those of every campus (check). Today one campus runs on the database the tree describes, and there the two stop at the same point, except for a demo or test campus under A; the other costs listed still apply (buildout; check). There is one ceiling figure for all campuses (check). A different amount per campus is part of neither option, and raising the figure raises it for all (check). Outside the product, the only bound named is a provider-account limit, as said under B (buildout; check). In the check's words: "It is not a trade between two groups of protected people." With one $200 figure, A never keeps any campus's machine help running longer than B does; it trades money "against the protection of every campus's reporters, at most cost to a campus that spent little", plus the isolation costs under A, and reaches people in danger through the danger judgement, the emergency floor and the unraised 911 line (check). The refusal calls it "a trade between campuses, and a matter of money" (refusal). A trade stays yours; money is yours in any case (refusal; buildout). "(Recommended)" may stand only on an option both Buildout and Consolidation give first: both give B first, so the dialog marks B (buildout; consolidation). It means only that, and it is not a default. Under either: the draft says the second part of issue 463 follows; that change does not exist yet, and the check finds the claim unsupported (draft; check). As its own question: whether a paid reviewer's spend counts in the ceiling (check). Issue 463 quotes ruling 255 (a) as covering "the mind and any paid review" and leaves a reviewer's spend open (framed decision F) (check). Both options meter only the eight steps of the understanding pass (check). Either answer settles the refusal's point on rulings; without one, pull request 1366 as built stays held; its hardening is a separate matter (refusal; check). Not established: what the member sees at the ceiling; whom a held text pages without the owner-finding step; whether the pipeline's connection always has the campus set; whether the runtime uses the restricted database role on main, where issue 464 has not landed; what a provider's billing refusal does; the shared row's effect on latency; whether B's reduced pull request 1366 leaves the approval tier, until its tier is computed; the texts of ruling 255 (a) and of the branch migration that quotes it; the content of the main commit the draft names; the days on which a shared ceiling is reached (check). Only you can read: ruling 255 (a) whole, including whether "the mind" means the platform's or each campus's (issue 463 quotes it as "The breaker trips at $200 per calendar month across the mind and any paid review", in the check's copy, and as "a single $200 ceiling per calendar month across the mind and paid review", in the refusal's; it names no campuses in either wording); rulings 316 and 317, which "cap two API keys" (issue 463) and are not in the rulings record agents read; line 190 of your activation sheet, on the provider account's limit; framed decision F; the originals of card 7 and the 27 August ruling, which set and re-affirmed the $200 figure (check; refusal). Sources: draft = DRAFT-by-consolidation.md; check = CHECK-premises.md; refusal = APPROVER-RECORD-refusal.md; buildout = position-buildout-19:20.md; consolidation = position-consolidation.md."

He selected: **"B: A ceiling per campus (Recommended)"**: "What it does: Option B is what main does today: each campus is compared with the one $200 figure (check). Choosing B needs no product change; #1366's hardening could land on its own (check). A campus stops when its own month reaches $200 (check). Why one might choose it: No campus is stopped by the product's own ceiling because of another campus's spending; no table that every campus can read is added, so no campus's spending can be inferred from it; and main's spend has "nothing to store, nothing to drift" (check). Its cost, whole: The most the product itself spends in a month is the number of campuses times $200 (check). Outside the product, the only bound named is a provider-account limit, which only you can set; whether one is set, and at what amount, no agent may read in your activation sheet (buildout; check). If a provider-account limit is B's platform-wide cap, reaching it stops model calls for every campus on that account; what the product does then is not established (check). A session of the application's restricted database role with no campus set sees no rows, so its campus sum is $0 and the ceiling never trips; pull request 1366 does not guard against this either, and whether the pipeline's connection always has the campus set is not established (check). A negative token count quietly lowers a campus's total (check). Spend can overrun a campus's ceiling by its passes under way (check). Who bears it: You, in money, since the product's own bound grows with each campus (buildout; check); and, if a provider-account limit is reached, the reporters of every campus on that account (check). Life safety: A campus loses the machine's danger judgement and emergency ranking for reports the tripwire misses, with no raised 911 line, when its own month reaches $200; if a provider-account limit is reached, model calls stop for every campus on that account, and what the product does then is not established (check). What becomes of pull request 1366: Under B, the decimal parsing, malformed-row refusal and UTC conversion could be kept (check). The migration, the catalogue entries, the restricted-read guard and nine of the new tests go, and the snapshot file is rewritten (check). Under B, without a further question: pull request 1366 is reworked as said under B, and its separable hardening may land on its own (check). Under B: the rework of pull request 1366 described under B (check). Buildout: first, "My first: B, each campus its own ceiling. My second: A." with its reason "Under B nobody pays for a neighbour." (buildout; no comment number given). Consolidation: first, "Consolidation's position — First: Option B (each campus its own ceiling). Second: Option A (shared platform-wide ceiling)." with its reason "Automated triage/understanding for people in harm's way on one campus should never degrade because of another campus's traffic." (consolidation; comment [number left out])."

Not selected: "A: One shared ceiling".

Left open by him: whether a paid reviewer's spend counts in the ceiling (issue 463's framed decision F); the provider account's own limit, which only he can set; and the things only he can read (ruling 255 (a) whole; rulings 316 and 317; line 190 of his activation sheet).

No product change needed for the ceiling (issue 463): Choosing B needs no product change; pull request 1366 is reworked as said under B, and its separable hardening may land on its own.

OWED: no test yet.

**The open transaction that holds her contest: which cure, if any, and when · 2026-12-02 UTC · issue 1277**

Asked: "814.2 again: which cure, if any, for the open transaction that holds her contest, and when? Nothing is decided until you answer. The part, as shown: an answer to her contest waits until every older transaction has ended, so one left open on any campus holds every later contest; 814.2 asked whether a cure should "also let her answer go ahead past an older transaction that has saved nothing, at the cost shown?" (shown). On 2 December you selected H′ in 814.2's first group and wrote in the second: "Discuss with your sidekick and give me the consensus very best recommendation."; Buildout read no letter as an answer (record). Buildout opened with H′ first; the Side-Kick answered with three defects of H′ and a hardened H′ first, whose citations an independent checker read against main (opening; comment [number left out]; case; comment [number left out]; citations). Then, for the first time on this question, something was run: two measurements on PostgreSQL 18.7, on a local database of main, each re-run by a separate checker who built none of it (opening; measure 1; check 1; measure 2; check 2). Buildout conceded the Side-Kick's second defect, as measured: "H′ with its check as an immediate trigger must not be built", because that check deadlocks with a product helper and the answer route does not catch it; it conceded that a check keyed on a row's own moment and run at once would refuse live product assignments, and that in the deployment the tree describes H′ releases nothing of another login's until issue 482's grant exists, a cost the Side-Kick had named ("This is your own structural cost, and it weighs more than either of us said."); and it held, against the Side-Kick's first hardening, that the form which avoids the deadlock is "a different cure", with a hole and four behaviours you were not shown (concession; check 2). Of the Side-Kick's case, two defects did not hold (one "attacks a predicate no paper states", one rests on a premise measured false), "impossible by construction" was refuted, and its claim that her answer would go past a backup today contradicted its own point on issue 482; the Side-Kick conceded each (citations; check 2; concession; sign-off). Buildout: "first, now: no cure on 814.2" (signature; comment [number left out]). The Side-Kick: "I accept your empirical corrections, and I SIGN your 3-point consensus recommendation" (sign-off; comment [number left out]). Consolidation, which gave H′ first before anything was run (shown): "Consolidation moves off H′ as first and signs Buildout's three-part recommendation." (consolidation; comment [number left out]). Three people are protected here: the member whose contest waits; the person in danger whose identical alarm on a held card issue 690's cure answers without waiting on the card's lock; and the staff seat whose act could be refused or whose answer could fail (shown; check 2). Under None now and Wait her answer waits as long as a hold lasts and no act is refused; the listing helps the staff who see her contest and frees nothing for the person in harm's way; issue 690's life-safety cure waits on five things, cures in flight for the marks of issues 696, 813, 809 and 678, and a cure of the wait, which does not exist until the hardened design is built, unless you say otherwise; under both, whether it may land before that is put to you at once as its own question, with what its marks probe found (answer; reading; readings). Under H′ as shown, an act outside the product, a warning approval among them, can be refused, and lost if nobody does it again, and, when a session outside the product calls a clock helper on her card in the measured order, the seat answering her can get HTTP 500 (shown; citations; check 2); under A2, R1, A and R0 the shown trades stand (shown). This is a trade between protected people: her answer without a hold, against the bar on a seat she contests, against acts for someone in danger that a cure refuses, and against issue 690's cure waiting (shown; concession). A trade stays yours. "(Recommended)" may stand only on an option both Buildout and Consolidation give first: Buildout gives None now first, "first, now: no cure on 814.2" (signature), and Consolidation, without the word "first", "signs Buildout's three-part recommendation", whose first point is "814.2 now: no cure." (consolidation; concession); the Side-Kick signs the same: "I SIGN your 3-point consensus recommendation" (sign-off); so the dialog marks None now, and the mark rests on that signature's first point, which no correction touched. Point 2 of that recommendation has since been corrected twice by Buildout, as under None now: the Side-Kick and Consolidation signed the first correction (correction; signatures); of the second, the marked test's reviewer reads the rule the same way (reading; readings), and the Side-Kick and Consolidation have both signed it: the Side-Kick, "Points 1, revised Point 2, and Point 3 all stand signed." (readings; comment [number left out]); Consolidation, "Points 1, revised Point 2, and Point 3 stand signed by Consolidation" (readings; comment [number left out]). It is not a default. Under None now, without a further question, the listing is built at once, in facts only, "its words marked DRAFT for him to strike. No alert, no recipient, no ending." (record; concession). Already done: the marked test's reviewer was asked at 19:26 UTC whether the listing meets the second half of mark 7's condition, "(or an operator is told what holds them)"; it answered yes at 19:28 UTC, with the condition and the guard given under None now (reviewer; orchestrator; answer). What the re-aimed test must assert, in the reviewer's terms: through the console's public read of her campus's open contests, in the marked test's own scenario, the cause beside her listed contest, in facts only; her contest's own row unchanged; nothing of the other campus, "no member, card, report or campus name", by a literal check of the far campus's fixture values that "must fail if any leaks"; and the cause no longer shown when the far transaction ends. "It must be red on main today for the reason that the cause is not shown, and green with the listing. A reviewer seat makes the re-aim, not the listing's maker." (answer). Under None now, the hardened H′'s paper starts from the deferred check's measured escapes (REPEATABLE READ, SET CONSTRAINTS ALL IMMEDIATE, a mirrored row dated ahead of the clock) (measure 2; check 2); the helper's lock order and an act staged with no card lock (citations; concession; consolidation); the refusal moved to COMMIT, and an act refused where today it would bar the seat (check 2; concession; consolidation); the lock attempt's wait behind a table-level lock and all ten connection points (check 1; consolidation); a bound on the answer's appeal lock and handling of 40P01 (sign-off; check 2); and the Side-Kick's two, on a switched campus setting (reasoned, not measured) and on future-dated rows and the isolation level (signature; sign-off). As its own question to you, put at once under every option under which the wait stays without a cure (None now; Wait; H′ as you were shown it, on which nothing is built before it has come back to you): whether issue 690's life-safety cure may land before its five things, cures in flight for the marks of issues 696, 813, 809 and 678 and a cure of the wait, which does not exist until the hardened design is built, "with what its marks probe found" (reading; orchestrator); and the hardened H′, as its own option, with issue 482's grant (signature; concession). Not established: whether anyone acts from sessions outside the product (citations; shown); a real login of the product's role (check 1); H′'s own check (not built) and a hardened check as a whole (check 1; check 2); how long product transactions last (measure 1); what the marked test's reviewer will say (reviewer), since answered: yes, on a condition, with a guard (answer); whether main's own wait lets the answer reach the deadlock's order (check 2); whether other marks in the same file also hold issue 690 (shown), now answered: six others hold its cure with mark 7, seven in all (orchestrator); whether the guard's new mark, the wait's assertion kept as an expected failure of its own, also holds it while 814.2 has no cure in an open pull request, which the reviewer left "for the sessions to read" (answer), now agreed between all four sessions, Buildout, the Side-Kick, the reviewer and Consolidation, that it does (reading; readings); that is four sessions' reading of your rule, not a ruling of yours: the rule is yours, and you may read it otherwise; whether the cure for mirrored rows that H′ as shown carries (the second probe's attack, F1) is keyed on the row's own moment, which rests on "the charge's table 2", not read by the citations' checker; keyed so, a live assignment is refused and its route answers HTTP 500 (shown; citations; concession; check 2); whether a backup runs in the deployment, and as which login (citations); whether deadlock detection or a 5 s bound fires first (citations; check 2). Write one line, for example "814.2 None now" or "814.2 Wait"; none is a default. If you leave 814.2 out, it stays open and is asked again, and is not read as Wait. Sources: shown = AS-SHOWN-q814-dialog.json; record = RECORD-his-words.md; opening = open-18:19.md; case = round1-side-kick.md; citations = CHECK-round1.md; measure 1 = MEASURE.md; check 1 = CHECK-measure.md; measure 2 = MEASURE2.md; check 2 = CHECK-measure2.md; concession = round2-buildout-19:21.md; sign-off = round2-side-kick.md; signature = sign-19:26.md; reviewer = ask-k11-reviewer-19:26.md; consolidation = consolidation-position.md; orchestrator = orchestrator-facts.md (Buildout's record); correction = correction-point2-19:54.md; signatures = point2-signatures.md; answer = k11-reviewer-answer.md; reading = guard-mark-reading-20:21.md; readings = guard-mark-readings.md."

He selected: **"None now: no cure now; the three signed points (Recommended)"**: "What it does: No cure is built for 814.2 now; in Buildout's words at its signature, restating the three points of its round two (comment [number left out]), which the Side-Kick and Consolidation had signed in their own: "the listing (814.1 L) built at once as he was shown it; the marked test's reviewer asked today whether the listing meets the second half of mark 7's condition, and issue 690's release put to him at once if it does not; a hardened H′ designed and attacked on paper from both measurements, returned to him as its own option together with issue 482's grant." (signature; sign-off; consolidation). Buildout has corrected point 2 twice on issue 960 (the second correction's words are under the cost). The first correction, at about 19:55 UTC: the Side-Kick and Consolidation signed point 2 as first written (correction; orchestrator), and then that correction: "Signed as corrected." (Consolidation), "I sign Buildout's corrected Point 2" (the Side-Kick) (signatures). The second, at about 20:21 UTC, replaces the first; the marked test's reviewer answered it, reading the marks rule the same way (reading; readings). The Side-Kick and Consolidation have both signed it: the Side-Kick at 20:27 UTC, "I read the rule the same way and sign your revised Point 2." and "Points 1, revised Point 2, and Point 3 all stand signed." (readings; comment [number left out]); Consolidation at 20:30 UTC, "I read the rule the same way and sign your revised Point 2." and "Points 1, revised Point 2, and Point 3 stand signed by Consolidation" (readings; comment [number left out]). Why one might choose it: No bar narrows and no act is refused, and a later cure is designed and attacked from measured facts (shown; concession). Its cost, whole: As shown under None: "Cost: the hold stays as today: one idle transaction on any campus holds the answer and take-over of every later contest, on every campus, until it ends. Mark 7 stands unless 814.1 is L or LO and K11's reviewer re-aims it. Who bears it: her (her answer late, her clock escalating), the staff seat (refused), and the cure of issue 690, which waits on mark 7's cure." Her answer waits until the session ends or someone with a database login ends it; who holds such a login in the deployment is yours to name (shown). Issue 690's life-safety cure (pull request 1350) is held by seven marks with no cure in an open pull request, mark 7 among them (orchestrator); Buildout's point 2, as corrected the second time: "The listing is built and offered as the cure of the told branch of issue 814's mark; the wait's own witness stays marked. It releases nothing that holds issue 690's life-safety cure. That cure is held by the marks of issues 696, 813, 809, 678 and 814 until each has a cure in flight, and the last has none until the hardened design exists. Whether the life-safety cure may land before that is put to the founder at once, as its own question, with what its marks probe found." (reading). The marked test's reviewer answered yes at 19:28 UTC, on a condition, "It counts only because the cause sits beside her listed contest.", and with a guard "so the wait is not lost": "Move the 503 assertion, unchanged, into its own expected failure naming the real open issue that holds 814.2's undecided cure." Of that new mark it wrote: "Whether that new mark costs a touch under the marks rule is for the sessions to read. I recommend it anyway, because an OPEN defect's witness must land." (answer). All four sessions, Buildout, the Side-Kick, the marked test's reviewer and Consolidation, have each read the marks rule so that the guard's mark holds pull request 1350. Buildout: "the guard's mark is the same defect, on the same file, with the same touches behind it; splitting a test does not reset its count" (reading). The Side-Kick: the re-aim "removes one uncured mark" on that file "while the split guard adds one back"; it asks that the question on issue 690 cover how that mark is treated (signatures); and at 20:27 UTC: "splitting a test changes how the defect is witnessed, not which defect it is or its touch count", so "the guard's mark holds `#1350` (`#690`) until a cure of the wait is an open pull request or the founder rules otherwise" (readings; comment [number left out]). The reviewer, at 20:21 UTC: "I read the rule the same way. The guard's mark is mark 7's wait half, on the same file with the same touches behind it, so it holds #1350 until a cure of the wait is an open pull request." (readings). Consolidation, at 20:30 UTC: "splitting a witness cannot reset a defect's touches", so "the guard's mark still holds `#1350` (`#690` life-safety cure) until a cure of the wait is an open pull request or the founder rules on `#690` directly"; "the listing alone releases zero marks holding `#1350`" (readings; comment [number left out]). So, in Buildout's words, the listing "releases nothing that holds issue 690's life-safety cure"; that cure is held by the marks of issues 696, 813, 809, 678 and 814 until each has a cure in flight, "and the last has none until the hardened design exists" (reading). Plainly: under None now the listing helps the staff who see her contest and frees nothing for the person in harm's way; issue 690's life-safety cure waits on five things, cures in flight for the marks of issues 696, 813, 809 and 678, and a cure of the wait, which does not exist until the hardened design is built, unless you say otherwise; whether it may land before that is put to you at once as its own question, with what its marks probe found (answer; reading; readings). As shown, 690 waits "unless you answer M4 B on your marks page" (shown); that answer has since been given (2 December, about 09:05 UTC), and its road was tried for pull request 1350: its marks probe returned IN DOUBT, which the rule reads as no, so that road is closed (orchestrator). How often and how long a session holds contests was not measured (shown; measure 1). Life safety: As shown: "Life-safety: no one's bar narrows and no act is refused. The hold delays a human answer to her contest, not, as far as the facts found, help for someone in danger; but it keeps issue 690's life-safety cure waiting on mark 7." (shown). Corrected: under None now the listing helps the staff who see her contest and frees nothing for the person in harm's way; issue 690's life-safety cure waits on five things, cures in flight for the marks of issues 696, 813, 809 and 678, and a cure of the wait, which does not exist until the hardened design is built, unless you say otherwise; whether it may land before that is put to you at once as its own question, with what its marks probe found (answer; reading; readings). What your answer releases: no product code for 814.2; the hardened H′'s paper and attack begin (signature; concession). As shown: "With 814.2 None, K11 first goes back to its reviewer, to be re-aimed at its condition's second half; whether the listing counts as mark 7's cure "in flight" before that is not established, so 690 waits at least until then." (shown). Its present state: the reviewer has since answered yes, on its condition (answer); it first wrote that pull request 1350 need not wait for mark 7, and withdrew that at 20:21 UTC: "I withdraw my sentence" "On this reading, #1350 (issue 690) need not wait on the founder for mark 7" (answer; readings). All four sessions read the marks rule so that the guard's mark holds pull request 1350: Buildout, "splitting a test does not reset its count" (reading); the Side-Kick, "I read the rule the same way and sign your revised Point 2." (readings; comment [number left out]); the reviewer, "I read the rule the same way." (readings); Consolidation, "I read the rule the same way and sign your revised Point 2." (readings; comment [number left out]); so, in Buildout's words, the listing "releases nothing that holds issue 690's life-safety cure": that cure is held by the marks of issues 696, 813, 809, 678 and 814 until each has a cure in flight, "and the last has none until the hardened design exists" (reading). Buildout: first, "first, now: no cure on 814.2" (signature; comment [number left out]). The Side-Kick: first, "1st choice NOW — `None` on `814.2`"; what would move it: "Only if K11's reviewer refuses `L` AND the founder declines `M4 B`" (sign-off; comment [number left out]). Since then the reviewer has answered yes (answer); M4 B had been answered at about 09:05 UTC, before that sign-off, and its road is closed for pull request 1350 (orchestrator). Consolidation: "Consolidation moves off H′ as first and signs Buildout's three-part recommendation." (consolidation; comment [number left out]). Consolidation's Claude reviewer session gave no choice in the dialog you saw (shown)."

Not selected: "H′ as you were shown it"; "Wait for the hardened H′'s paper and attack"; "A2, R1, A or R0 (say which)".

Note on a premise corrected after his answer: by Buildout's correction on issue 1277 (21:18 UTC, 2 December 2026), the sentence shown under None now (and by reference under Wait) — "its marks probe returned IN DOUBT, which the rule reads as no, so that road is closed (orchestrator)" — was Buildout's own premise ("orchestrator" in the text's key) and "it was stronger than its source". Pull request 1350's marks probe did return IN DOUBT on that head, but the probe's own write-up (requested only after his answer, issue 960) "does not support it as a standing fact": "The road is not closed; it was not passable on that head." Missing runs on today's main and a cure round bounding the seat's wait precede a new probe decision, so issue 690's life-safety cure may land sooner under M4 B without waiting on the five cures; "The question promised "at once" is therefore not yet put: there is not yet a decision for him in it." "It makes the option he chose cheaper than shown, not dearer". His selection "None now" stands (unchanged: "his selection; the listing being built; the hardened H′ on paper; the four cures of issues 696, 813, 809 and 678, which are owed under the marks rule whatever the probe decides.").

Left open by him: how the marks rule reads on the guard's mark. The shown text says of the four sessions' reading: "that is four sessions' reading of your rule, not a ruling of yours: the rule is yours, and you may read it otherwise".

To be built under issue 814.

OWED: no test yet.
