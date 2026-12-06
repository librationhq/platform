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

# Rulings of the sitting of 2 December 2026 (given in Buildout's session by the question dialog; recorded on issue 1277)

**The threat rule: may it land · 2026-12-02 UTC · issue 1277**

Asked: the records do not hold the question's words as shown; they name this part "May the rule land?".

He selected: **"L1: lands as built (Recommended)"**: "Gain: the threats are held as soon as it lands; on the measured sets main lets go 13,859 of 14,599 threat sentences and the rule holds them all. Cost: the on-call bears the kinds of false alarm measured (289 on the benign sets), the senders of those routine texts get an emergency reply, and an earlier false alarm can sort ahead of a later real emergency. It approves, as drafts for your strike, the choices the rule was built with ("my" counts as the sender, the extra acts, the look-alike words as built). It ratifies no word of a class that rulings 9 and 23 return to you, and it is not the native review issue 535 owes. Buildout and Consolidation: first choice."

Not selected: the records do not name the options he did not select.

Note on the question as shown: by Buildout's records on issue 1277, Buildout wrote the dialog's wording itself, and its option texts were its own condensations, not copies of the checked threat-rule text he held (version 10); one caveat that text attaches to L1's gain was missing from it: "These sets are generated sentences. They say what each rule reads, not how often such texts arrive." At about 08:10 UTC he was shown that sentence whole, told that the option texts were Buildout's shortened wording and not copies, that the reviewer session had caught both, and that the rule would merge in about fifteen minutes, and was asked whether his answer "L1, 3, class words: drafts now" stands, with two options, "It stands: land it (Recommended)" and "Hold the landing"; he selected "It stands: land it (Recommended)".

OWED: no test yet.

**The threat rule: English words spelled like Spanish acts · 2026-12-02 UTC · issue 1277**

Asked: the records do not hold the question's words as shown; they name this part "The English words spelled like Spanish acts".

He selected: **"3: English-word stop (Recommended)"**: "A short declared list of English words closes the Spanish reading between "me" and the act (and, anyone, if, know, my, room, substance, talk, the, they, to, when). If the rule lands as built, this is built as its own change after the rule lands and comes back to you measured before it lands, because it lets go texts the rule holds. Buildout and Consolidation: first choice. Buildout would recommend it land only if the measurement shows that no text of any held set is let go."

Not selected: the records do not name the options he did not select.

Note on the question as shown: by Buildout's records on issue 1277, Buildout wrote the dialog's wording itself, and its option texts were its own condensations, not copies of the checked threat-rule text he held (version 10); one caveat that text attaches to L1's gain was missing from it: "These sets are generated sentences. They say what each rule reads, not how often such texts arrive." At about 08:10 UTC he was shown that sentence whole, told that the option texts were Buildout's shortened wording and not copies, that the reviewer session had caught both, and that the rule would merge in about fifteen minutes, and was asked whether his answer "L1, 3, class words: drafts now" stands, with two options, "It stands: land it (Recommended)" and "Hold the landing"; he selected "It stands: land it (Recommended)".

OWED: no test yet.

**The threat rule: the six class words · 2026-12-02 UTC · issue 1277**

Asked: the records do not hold the question's words as shown; they name this part "The six class words ("violar", "rape", "abusar", "abuse", "assault", "maltratar")".

He selected: **"Drafts now (Recommended)"**: "Yes: words that rulings 9 and 23 return to you to ratify are then live on fictional campuses before you have ratified them, as drafts you may strike. Your ratification of the surviving entries in one sitting before any real use stays as it is. Buildout and Consolidation: first choice. To keep only some out, name them under Other (for example "drafts now except rape and violar"); a word kept out is taken out first and the new head is attacked again before anything lands."

Not selected: the records do not name the options he did not select.

Note on the question as shown: by Buildout's records on issue 1277, Buildout wrote the dialog's wording itself, and its option texts were its own condensations, not copies of the checked threat-rule text he held (version 10); one caveat that text attaches to L1's gain was missing from it: "These sets are generated sentences. They say what each rule reads, not how often such texts arrive." At about 08:10 UTC he was shown that sentence whole, told that the option texts were Buildout's shortened wording and not copies, that the reviewer session had caught both, and that the rule would merge in about fifteen minutes, and was asked whether his answer "L1, 3, class words: drafts now" stands, with two options, "It stands: land it (Recommended)" and "Hold the landing"; he selected "It stands: land it (Recommended)".

OWED: no test yet.

**Her same words after a human's release · 2026-12-02 UTC · issue 1277**

Asked: "Q1 of eight decisions that hold the cures of five life-safety defects. Today, after a named staff member releases a reporter's emergency hold, if she sends the same alarm words less than a minute after she last sent them, she is told to call 911, but nothing new is held and nobody is paged. Each repeat of the same words restarts that minute, so a frightened person who keeps sending them less than a minute apart is never paged. The fix makes her same words, after a human's release, a new emergency, paged once for each release. It trades one protected person against another, so under your answer 5 it is yours. After a named human has released her hold, are her same words a new emergency, paged once per release? What it releases: the whole of cure678 (life-safety mark 40); on no, mark 40 cannot be cured as charged."

He selected: **"A: New emergency each release (Recommended)"**: "After a named human releases her hold, her same words open a new emergency, held on its own card linked to her report, and the on-call is paged once. Her further repeats join that hold until a human releases it. Cost: the on-call may get one more page per release, possibly about the emergency just closed. A staff member also gets one more contest to answer, and its own clock pages the on-call after hours if nobody answers it in time. Each extra page needs a human's release first, so it cannot become a flood. Buildout: first. Consolidation: first. Consolidation's Claude reviewer session: no choice (it takes no position on the options)."

Not selected: "B: Keep one emergency, one page".

To be built under issue 678.

OWED: no test yet.

**Paging high-need people at a notice's end · 2026-12-02 UTC · issue 1277**

Asked: "Q2 of eight. Today a notice may end while a high-need person's text may or may not have arrived, and her email, waiting behind it, is withdrawn by that end. Nobody is then asked to reach her, and the on-call is never paged. The fix for issue 872 opens a named person's follow-up for her at the end, as your ruling 131 asks; because she is high-need, the on-call is then paged at once, at any hour, as already happens in three other cases. A correction at its head: the 11 August words in the code say "at timeout"; nothing found extends the paging to a notice's end, so it must not be presented as already ruled. Should these high-need people be paged? Your "A" includes Consolidation's addition unless you say "without the addition" (write it in Other). What it releases: with Q3, the start of cure872 (life-safety marks 48 to 51)."

He selected: **"A: Page, as elsewhere (Recommended)"**: "A high-need person whose email is still inside its hour when the notice ends is paged at the end instead of when the hour runs out. The cost to the on-call is one page per such person. If a texting provider fails during a large notice that a staff member then ends, many pages arrive at once, because ruling 202's storm hold is not built yet. If her email arrives later, the follow-up and the page stand until someone closes them. The on-call is paged at once for each such person, exactly as for every other high-need person with an open follow-up, whatever ended the notice. The gravest class gets a human at once. Cost: more pages for the on-call, possibly many at once until the storm hold is built, and some for people later found reached. **Buildout:** recommends the same option, for the reasons the question's own text gives; and accepts Consolidation's addition: the storm hold is built before any real campus is authorised. Buildout: first, and accepts Consolidation's addition. Consolidation: first, adding that the storm hold of ruling 202 is built before any real campus. Consolidation's Claude reviewer session: no choice (it takes no position on the options)."

Not selected: "B: Follow up, no page yet"; "C: Hold the whole fix".

Includes the addition both sessions accept: "the storm hold is built before any real campus is authorised"

To be built under issue 872.

OWED: no test yet.

**Which word these follow-ups carry · 2026-12-02 UTC · issue 1277**

Asked: "Q3 of eight. At a notice's end today, three kinds of person are followed up under the seated sentence “their endpoint is suppressed, and they are still owed this notice on another handle — the obligation survives the suppression.”: an ordinary person whose text may or may not have arrived and who has no email on file; a high-need person in the same position; a woman who once texted STOP. The fix for issue 872 switches them to ruling 131's unknown-outcome word; until a sentence for it is seated, the reader sees the bare machine word 'outcome_unknown'. For the STOP woman, the suppression sentence is today the only hint on her row that one of her contacts must not be used. They do not say which contact, or that she said STOP. On a notice still in force, the same woman already reads the bare word once her email's one resend also comes back unknown. Correction at its head: the seating fixes the words; nothing found says which rows may carry that reason. Which word should these follow-ups carry? What it releases: with Q2, the start of cure872 (life-safety marks 48 to 51)."

He selected: **"A: Keep suppression sentence now (Recommended)"**: "Under every option below, the same switch happens for a high-need person whose email is still inside its hour when the notice ends. She is followed up earlier, by whatever remained of that hour. The bare word replaces the sentence “the channel window ran out and the machine could not confirm reaching them”, which would not yet be true at the end. The three keep the suppression sentence for now. Everyone newly followed up gets the unknown-outcome word, and a later change shows both facts on one row. Of the people followed up today, only the high-need person beside a live email reads something different: the bare word, earlier, as under every option. The woman who texted STOP keeps her only hint. The cost is one extra rule in lines that a sibling fix (issue 904) also changes. For a while, the same person may also read a different word depending on how her notice ended. Buildout: first. Consolidation: first, with seating the drafted sentence in the same answer. Consolidation's Claude reviewer session: no choice (it takes no position on the options)."

Not selected: "B: Unknown-outcome word for all"; "C: Split: STOP keeps sentence".

To be built under issue 872.

OWED: no test yet.

**The sentence for the unknown-outcome word · 2026-12-02 UTC · issue 1277**

Asked: "Q3, its second part, asked in the page's "How to answer": "on Q3 please still say whether you seat the drafted sentence, or give your own words for it." Under every Q3 option, A included, a high-need person whose email is still inside its hour when the notice ends changes to the unknown-outcome word, and until a sentence is seated the person following up reads the bare machine word 'outcome_unknown'. The drafted sentence that waits for your seating: “nobody can say whether the message reached them, and the machine will not try again — the last inch is a human's to walk.” Do you seat it? To give your own words for it instead, choose Other and write them."

He selected: **"S: Seat the drafted sentence (Recommended)"**: "A sentence is drafted and waits for your seating: “nobody can say whether the message reached them, and the machine will not try again — the last inch is a human's to walk.” **A separate reason to seat the sentence** (it is in the text above, and Consolidation's reviewer session pointed to it): under every option, A included, the high-need person whose email is still inside its hour when the notice ends changes to the unknown-outcome word, and until a sentence is seated the person following up reads the bare machine word. Buildout: first (table line 15: "seat the drafted sentence in the same answer"). Consolidation: first ("A + seat the drafted sentence"). Consolidation's Claude reviewer session: no choice (it takes no position on the options)."

Not selected: "N: Not now".

To be built under issue 872.

OWED: no test yet.

**Who is texted next · 2026-12-02 UTC · issue 1277**

Asked: "R1 of eight. Today, in each round of the worker, newly approved notices are texted first; the people an older notice has not yet reached are texted only with whatever sending time is left. Under a steady stream of new approvals they can wait until their notice's own end (seven days after it started sending, a value you have not ratified), and nobody is asked to reach them meanwhile. The fix puts everyone in one queue; under every option, people who declared they depend on help go first (tell Buildout if you want otherwise). Every option below texts someone later than today. After the people who declared they depend on help, who is texted next? Your "A" includes Consolidation's addition unless you say "without the addition" (write it in Other). What it releases: with R2 and R3, the start of the cure for the life-safety defect (issue 945); once it lands, the cures of issues 891 and 619 can land."

He selected: **"A: Urgent first, capped wait (Recommended)"**: "On 26 November you selected “Keep her owed, in order (Recommended)” for an ordinary resident still waiting for her text after ten minutes under a slow provider. Buildout's record says the cost you were shown was that in a long slow spell she can wait past ten minutes. As Buildout reads it, that answer did not decide whether an urgent notice may go ahead of people who have waited longer (the question as shown to you that day is in Buildout's record, not in the written record of your rulings). Any new number follows your ruling 209 (1 October): “Every number is registered with its reason in one file and binds the fictional campus only.” Every option below texts someone later than today. Urgent, critical, elevated and safety notices go ahead of routine ones, but no routine person waits behind urgent work longer than one set number of minutes, and nobody waits without limit. A correction to people our guidance harmed is always at least urgent, so it goes with the urgent notices (the next question but one asks whether it goes first of all). This is the order Buildout recorded on 25 November, before your 26 November answer. Why first: the person in an urgent notice is the one a delay can hurt most, and the cap stops the starvation coming back for routine residents. Cost: one new provisional number, registered with its reason under your ruling 209; compared with today, the people of a newly approved notice wait behind the declared people of older notices, and those of a routine one also behind older urgent work, up to that number longer than under a strict waiting order; a somewhat larger change, built after your answer. **In plain words, Consolidation's addition:** the cap is kept by promotion: once a routine person has waited the set number of minutes, urgent notices no longer go ahead of her. Buildout: first, and accepts Consolidation's addition. Consolidation: first, adding that the cap is kept by promotion. Consolidation's Claude reviewer session: no choice (it takes no position on the options)."

Not selected: "B: Strictly by waiting time"; "C: Urgent always first".

Includes the addition both sessions accept: "the cap is kept by promotion: once a routine person has waited the set number of minutes, urgent notices no longer go ahead of her."

To be built under issue 945.

OWED: no test yet.

**Queueing approved notices; the clean withdraw · 2026-12-02 UTC · issue 1277**

Asked: "R2 of eight. Today, once a round's sending time is spent, a newly approved notice waits as 'approved'. While it waits, nobody on it is under any clock, not even someone with no phone on file, and a named staff member can still withdraw it cleanly, as never sent. The fix puts every approved notice into the queue at the next round. An ordinary resident who waits only for sending time still gets no human while she waits, as Buildout reads your answer of 26 November. Correction at its head: F-P05, an undated forks-book summary marked as yours, names withdraw-from-approved among items that must close "before a single real message or real datum"; it says the withdrawal must exist, not how long it must stay open. Should every approved notice be queued at the next round, and what happens to the clean withdraw? Your "A" includes Consolidation's addition unless you say "without the addition" (write it in Other). What it releases: with R1 and R3, the start of the cure for issue 945; option A adds one later change, option C one provisional number."

He selected: **"A: Queue now, keep recall (Recommended)"**: "Options A and B both shorten the time in which a clean withdrawal is possible under a slow provider (under A, until the follow-up change lands). The cost: from that round on, the clean withdraw is refused, because the notice is no longer 'approved'. A wrong notice must then be stopped before its texts go by resolving it (which records the incident as over), by a freeze, or by lowering its cap. That is already so today whenever the provider keeps up. Your answer 7 of this morning adds a fourth way, not built yet: a signed-in seat may end a notice that is still being sent, with a typed reason; its unsent texts are withdrawn as never sent, and everyone not proven reached is owed a named human's follow-up. In a very large burst of approvals, the round's later clocks also start a few seconds later (not measured). Every approval is queued at the next round, with no cap. A following change keeps today's clean recall for a queued notice none of whose messages has gone out: a named staff member withdraws it as never sent, with no follow-ups, as an approved notice is recalled today. Why first: everyone on it comes under the clocks, and a wrong approval stays recallable until it flies. Cost: one more change afterwards (the notice's states and the console); for a notice nobody has yet been texted it makes an exception to your answer 7, which owes a follow-up to everyone not proven reached when a notice is ended while being sent. Until it lands, under a slow provider the clean withdraw closes at the next round, as it does today whenever the provider keeps up; staff must use resolve, a freeze or a lowered cap (or answer 7's end, once built). **Buildout:** recommends the same option, for the reasons the question's own text gives; and accepts Consolidation's addition: the change that keeps the recall is tracked as a gate before any real message. Buildout: first, and accepts Consolidation's addition. Consolidation: first, adding that the change that keeps the recall is a gate before any real message. Consolidation's Claude reviewer session: no choice (it takes no position on the options)."

Not selected: "B: Queue now, withdraw unchanged"; "C: Queue a set number".

Includes the addition both sessions accept: "the change that keeps the recall is tracked as a gate before any real message"

To be built under issue 945.

OWED: no test yet.

**Where the people a correction is for stand · 2026-12-02 UTC · issue 1277**

Asked: "R3 of eight. When guidance we sent harmed someone, a correction (an apology telling her what was wrong) goes to the people it harmed. Today a newly approved correction is texted first in its round, as every newly approved notice is. Under the send-order fix (R1), people who declared they depend on help go first, and a correction is always at least 'urgent', so under R1's option A it already goes ahead of routine notices. This question is whether the people a correction is for also go ahead of other urgent notices, beside the people who declared a dependence. No ruling says where harmed people stand in the sending queue, and the code refuses to decide it alone. Your answer 5 keeps as yours anything that “trades one protected person against another”. Where do the people a correction is for stand in the sending queue? What it releases: with R1 and R2, the start of the cure for issue 945."

He selected: **"A: First, with high-need (Recommended)"**: "They go in the first group with the people who declared a dependence, in the order they became due. Why first: the correction may be what stops her acting on wrong guidance, and your ruling 202 names harmed people beside high-need people in the storm hold. Cost: residents of other notices, urgent ones included, wait longer while a correction is in the queue, by as long as its texts take; a correction goes only to the people it names as harmed (how many is not measured). Buildout: first. Consolidation: first. Consolidation's Claude reviewer session: no choice (it takes no position on the options)."

Not selected: "B: Right after high-need"; "C: With other urgent notices".

To be built under issue 945.

OWED: no test yet.

**The on-call's pages when the provider is down · 2026-12-02 UTC · issue 1277**

Asked: "When the texting provider is down, the worker spends its time trying the on-call's pages. With four pages owed, the first resident's safety text of the round starts 20 seconds late (80 seconds in the silent case), and the steps that move an unanswered page to the backup run later. The fix: once one page try spends at least a quarter second inside the provider and gets neither a yes nor a no, no other page is tried for the rest of that round; those pages stay owed. Escalation to the backup and the by-hand list keeps its own clocks. Nothing is deployed and there is no real provider yet; the answer sets how the platform behaves when there is one. What should the worker do with the on-call's pages when the provider is down? Your "A" includes Consolidation's addition unless you say "without the addition" (write it in Other). What it releases: the whole cure for the life-safety defect (issue 946); then the contest-page code of issue 730 can land."

He selected: **"A: Bound per round (Recommended)"**: "The cost falls on the on-call and on the person each page is about. Where today some pages still go out in the same round, with the fix they wait for the next one, about 30 seconds more, in four cases: the provider recovers mid-round; it answers slowly with an error or a 'too many requests'; it delivers while never answering; or the worker is stopped (then they wait for its restart). If the provider keeps answering some pages slowly with an error or a 'too many requests', pages go out each round only until the first such answer, so with many pages owed the last can wait several rounds, not one. This trades the on-call's page timing in those rounds for the residents' texts and the human clocks in every outage round. One finding per round: a page try that spends at least a quarter second inside the provider and gets neither a yes nor a no (silence, or a slow error, throttle or unclear answer) stops further page tries until the next round, and a stop is heard before each page. Why first: an outage is when the residents' texts and the clocks that hand an unanswered page to a person matter most, and a provider answering with slow errors is failing those pages too; waiting a round keeps each page's tries owed until it recovers. Cost: in a round where the provider recovers or answers one page badly, the on-call gets owed pages, and any page written later that round, up to one round later (several rounds for the last of many pages while slow errors or throttling go on), and so do the people they are about; after a stop, owed pages wait for the restart. **In plain words, Consolidation's clarification:** a definite refusal for one recipient, such as an invalid number, counts as a "no" and does not stop the round's other pages, even when it is slow; silence, a timeout, a network failure, a server error, a "too many requests" or an unclear answer of a quarter second or more does. Consolidation reads this as inside A ("neither a yes nor a no"); option A's own words list "a slow error" as neither, so this changes A for a slow refusal of one number. Buildout: first, and accepts Consolidation's clarification, which changes A in one case. Consolidation: first, with its clarification that a definite refusal for one recipient is a "no". Consolidation's Claude reviewer session: no choice (it takes no position on the options)."

Not selected: "B: Per round, silence only"; "C: Bound per half-round"; "D: No bound, as today".

Includes the addition both sessions accept: "a definite refusal for one recipient, such as an invalid number, counts as a "no" and does not stop the round's other pages, even when it is slow; silence, a timeout, a network failure, a server error, a "too many requests" or an unclear answer of a quarter second or more does."

To be built under issue 946.

OWED: no test yet.

**An apology past its clock: ruling 130's case · 2026-12-02 UTC · issue 1277**

Asked: "An apology is the message sent to people our guidance harmed, after a named human has sealed a correction saying who was harmed. Its clock is when it stops being in effect. The first case: the clock passes while the apology still waits, before any sending starts. R16-0: An apology whose clock has passed is refused at every pass, forever, and the machine does not count those refusals, as it does not count a freeze's: is it a case of your ruling 130 (a send "refused again and again"), so that rulings 130 and 154 already apply to it? yes / no. Answer R16-0 first. Nothing has a default: a part you leave out stays open and is asked again. What your answer releases: under yes, the first case is built to rulings 130 and 154 whatever the R16 letter, and R16's letter is read only for what they leave open; under no, R16 as written."

He selected: **"yes: It is ruling 130's case (Recommended)"**: "Cost: for the on-call, in the first case, one page per apology that a new correction is needed, and a page at any hour for each harmed person with high needs, where today nobody is paged; for the staff, a follow-up to carry for each harmed person in the first case; for the harmed people, they are reached by a person, and once the apology is ended its own words reach them only if a named human seals a new correction (today, in the first case, a human may still withdraw it and post it again for the same correction). Engineering: ruling 130's end, which is not built for any notice today, built at least for an apology past its clock, with ruling 154's page and its words for you to seat; and, because such a refusal is not counted today, either the claim's check taught to count a refusal because the clock passed (unlike a refusal at a freeze or a cap), or the end reached by the apology's age past its clock alone; neither is designed. This is owed whatever letter you give R16. Life-safety: the answer decides whether rulings 130 and 154 reach the first case. Under no, B and C leave the high-need harmed people of the first case with nobody, which by Buildout's reading goes against ruling 183's "whatever the record says". Under yes, the on-call takes a page per such apology and any-hour pages for the high-need among them, whatever the R16 letter. More pages for the on-call to protect the harmed people: this is a trade and stays yours. In doubt whether no narrows a ruled protection, it is yours. And if you answer R16-0 yes, the count of refusals and the minimum age after which ruling 130's end comes are set by the sessions as provisional settings under ruling 72 as amended by ruling 209 (the reading of ruling 130 names ruling 72); under B or C they decide how long the first case's harmed people wait for a human. R16's letter then decides only what the rulings leave open: the instant (which today is not refused again and again: it is recorded as sending and ended by the sweeper; once A, B, D or E closes it, it stays outside rulings 130 and 154 only if the refused move to sending ends the apology in that same step, and not by leaving it in "approved" to be refused at its next pass, which would make it the first case; no design exists), and whether the first case ends sooner, at its next pass. Each letter keeps something under yes, so none is dropped (section 5 says what each keeps). *What the rulings leave unsaid under yes, besides:* the state the ended apology is recorded in (ruling 130 says "dead-lettered, shown", which names the rail item, not the notice's state), and its console word, which is yours to seat. For ruling 154's "a new apology needs a new correction" to hold after that end, the end must be one a human's recall cannot leave: if it left the apology in "approved", today's guard would let a human recall it and apologise again for the same correction (the independent checker's point, comment [number left out]). It reads your ruling 130's "refused again and again at re-validation" as including a refusal because the clock passed, which neither ruling's words nor the reading of 130 name, and which the machine makes the same way as the refusals at a freeze or a cap that you were told "write nothing and are not counted". Ruling 154's page and its "a new apology needs a new correction" then hold for the first case by your rulings' own words, not by Buildout's reading. It adds no ruling; it says how far two of yours reach. Your answer 16 of 1 December was about the instant, which these rulings do not reach. What your answer releases: under yes, the first case is built to rulings 130 and 154 whatever the R16 letter, and R16's letter is read only for what they leave open (below); under no, R16 as written. Buildout: first. In its words: "My letters are the same and my reason is new, and I hold it less firmly than before." "So as the machine is built today, ruling 130's count would never be reached for the first case, and "yes" asks you to say that ruling 130 reaches a refusal the machine does not count." "Why I still put yes first: by my reading, a freeze's refusals are left uncounted because a freeze can lift and the send can still go, and a passed clock never reopens (the code's own words: "A passed clock does not re-open"), so that reason does not hold for it; an apology that can never be sent is the plainest case of what ruling 130 was asked about." ""No" is a fair reading of what you were told." Consolidation: first. In its words: "We still put `yes` first because freezes and caps are temporary and liftable — counting them would wrongly kill an approved send that can still fly — whereas a passed clock never re-opens, leaving an apology permanently wedged with no end, no page, and no human follow-up: the exact silent limbo rulings 130 and 154 forbid." "`no` is an entirely fair textual reading of what you were told in ruling 130" The text says of that reason: "Its reason why a freeze's refusals are not counted, and its "the exact silent limbo rulings 130 and 154 forbid", are its readings: the record does not say why a freeze's refusals are not counted, and whether those rulings reach the first case is what R16-0 asks." Consolidation's Claude reviewer session: no choice."

Not selected: "no: It is not ruling 130's case".

OWED: no test yet.

**An apology whose clock passes before it is sent · 2026-12-02 UTC · issue 1277**

Asked: "An apology is the message sent to people our guidance harmed; its clock is when it stops being in effect. The first case: the clock passes while the apology still waits, before any sending starts. The instant: the clock passes in the moment between the last check and the start of sending. R16: When an apology's clock passes before any of it was sent, what happens? This part has five options in two groups (here A, B, C; the other D, E); exactly one real option is chosen across both. Under "yes" to R16-0, the letter decides only what your rulings leave open. If you give a letter for R16 and leave R16-0 open, both are asked again. Nothing has a default: a part you leave out stays open and is asked again. What your answer releases: the cure of the second half of issue 1100; and, under R16-0 yes, the build of ruling 130's end for the first case."

He selected: **"A: End it on its clock; a human goes (Recommended)"**: "State it ends in, and a new apology for the same correction afterwards (as written, which is how each letter reads if R16-0 is no): A, D: a new end set by the machine, recorded as never sent (its name and console word are not designed), in both cases. It counts as used: a new apology needs a named human to seal a new correction first. If R16-0 is yes, what your rulings leave open is the instant (provided closing it ends the apology in the same step: section 4), and how soon after its clock the first case ends (ruling 130 says after "a provisional count of counted refusals over a provisional minimum age"; such refusals are not counted today, so under yes that end must first be built to count them or to come by age: R16-0's cost). The letters then give: A: as written: the first case ended at its next pass, with the page; the instant closed, with the page. Cost: for the on-call, one new page per apology that ends on its clock, and in the first case a page at any hour for each harmed person with high needs, where today nobody is paged; for the staff, a follow-up to carry for each harmed person in the first case; for the harmed people, they are reached by a person, and the apology's own words reach them only if a named human seals a new correction (today, in the first case, a human may still withdraw the apology and post it again for the same correction). Engineering: close the instant; a new ending set by the machine; the follow-up read from the list of people the apology was signed for; a new page kind; the correction's hold taught to read the new ending if it does not seal `notice.expired`; at least one migration; three sets of words for you to seat (the page's words, the follow-up's reason, and the console's word for the new ending if it is a new state). The same build under either answer to R16-0. Life-safety: every option touches harmed people, some declared high-need. If R16-0 is no: A, D and E add a person for each harmed person in the first case and any-hour pages for the high-need among them; B and C leave those people with nobody, as today. If R16-0 is yes, every letter gives them that, and under B and C it comes later, after ruling 130's count and minimum age. If R16-0 is no, A adds a page to the on-call per apology in both cases, and B in the instant; if R16-0 is yes, every letter adds that page in the first case, and A and B in the instant too. A and D close, once the machine has ended an apology, today's route to post the same apology again; if R16-0 is yes, every letter closes it in the first case once the apology is ended. More pages for the on-call to protect the harmed people: this is a trade and stays yours. The page "a new correction is needed" (A, and B in the instant) also needs a new page kind: the page kinds the migrations admit are seven (the reviser's kept count), and this is not one of them. Whether it would come at any hour or after hours only is not designed (section 2). A new apology needs a named human to seal a new correction first (the console's correction act, `console_api.py:2711`; the fact-finder found nothing in it that refuses a second correction of the same event); that human then signs the new apology. Before the machine ends it, a named human may still recall it; whether that recall uses up the correction is R16-bis. *Who is reached and told:* each harmed person gets a follow-up so that a person reaches them; a high-need person's follow-up pages the on-call at any hour, where an on-call contact is set up. It replaces your answer 16 of 1 December; in the instant it gives the people what that answer's option text gives, and adds the page. If R16-0 is no, it applies the words you selected in ruling 154 to an apology ended by its clock, which is Buildout's reading, not the ruling's words. If R16-0 is yes, those words already apply to the first case, and A gives no less than rulings 130 and 154 order there: it ends the send at its next pass, which can come sooner than ruling 130's count and minimum age. It lets the machine end an apology a human signed before any sending starts, on a clock the posting seat chose; under yes, ruling 130 already lets the machine end "a send a human approved — visibly, never silently". What your answer releases: the cure of the second half of issue 1100 (the record DD-023 says none is briefed "until he has answered R16"); and, under R16-0 yes, the build of ruling 130's end for the first case. Buildout: first. In its words: "R16: first A, second D, under either answer to R16-0." Consolidation: first. In its words: "R16: first `A`, second `D`, under either answer to `R16-0`." Consolidation's Claude reviewer session: no choice."

Not selected: "B: Only the instant"; "C: Leave it as it is"; "D: As A, without the page for each apology"; "E: As D, and the same correction may be apologised for again".

Note on the question as shown: by Buildout's record on issue 1277, in the dialog he first selected a real option in each of R16's two groups, "A: End it on its clock; a human goes (Recommended)" in the first and "D: As A, without the page for each apology" in the second, where the part asks for exactly one across both. Neither was read as his answer, and he was asked at once which one it is, in a part of its own whose two options were those two labels with the same descriptions he had just been shown, unchanged, and whose question paragraph (Buildout's, stating only the two selections and the rule of the part) said that R16 stays open if he leaves it out. He selected "A: End it on its clock; a human goes (Recommended)". That clarifying part was not compared before it was shown; its option texts are the compared bytes.

To be built under issue 1100.

OWED: no test yet.

**An apology recalled before it was sent · 2026-12-02 UTC · issue 1277**

Asked: "An apology is the message sent to people our guidance harmed, after a named human has sealed a correction saying who was harmed. R16-bis: For an apology a named human recalls before any of it was sent, which holds: the same correction may be apologised for again, as the code allows since a change that reached main on 14 November (22:44 UTC) and that a search found recorded in no ruling of yours, or a new correction is needed first, as the words you selected in ruling 154 expected? The recall itself rests on a ruling the code cites as yours of 12 August ("safety fork #1"). No record of it was found in the record of your rulings: a search for "2026-08-12", "safety fork", "recallable" and "12 August" found no line. The recall stays under both options. Nothing has a default: a part you leave out stays open and is asked again. What your answer releases: a line in the record of your rulings either way; under B, the change to the guard and the design that lets the case close again; and the shape of ruling 130's end for an apology, when it is built."

He selected: **"A: Keep the change: it may be apologised for again (Recommended)"**: "Cost: it departs from the words you selected in ruling 154 ("The law as it stands refuses re-confessing the same correction, so a new apology needs a new correction") for an apology a human recalled; a recall opens no follow-up for the harmed people, and the fact-finder found no step that asks anyone to post the apology again. Engineering: none; a line in the record of your rulings, which changes only with your approval. Life-safety: neither option adds or removes a page or a follow-up. B can delay the apology's own words to the harmed people, some of whom may be high-need (a new correction first): this is a trade and stays yours. Both concern words you selected. For an apology a named human recalled before it was sent, it gives the outcome of the option you did not select in ruling 154 ("the same correction may be confessed again with a fresh approval"); here the fresh approval is the posting seat's, recorded in the name of the human who sealed the correction, with no new act by that human. Ruling 154 was asked about a send ended after repeated refusals, not a recall. What your answer releases: a line in the record of your rulings either way; under B, the change to the guard and the design that lets the case close again; and the shape of ruling 130's end for an apology, when it is built. Buildout: first. In its words: "R16-bis: first A, second B. A recall exists so that a wrong approval can be undone before it flies. The correction that says who was harmed still stands, and those people are still owed the apology." Consolidation: first. In its words: "R16-bis: first `A`, second `B`." "Option `A` allows a corrected apology to follow without stranding the case in `awaiting_confession` behind an unbuilt redesign (which `B` re-introduces)." Consolidation's Claude reviewer session: no choice."

Not selected: "B: Return: a new correction first".

OWED: no test yet.

**Telling the sealing seat after a recall · 2026-12-02 UTC · issue 1277**

Asked: "An apology is the message sent to people our guidance harmed, after a named human has sealed a correction saying who was harmed. A named human may recall an apology before any of it is sent. A follow-up sends a named human to a person; addition 1's "follow-up in the console" is a new kind, which tells a seat something and sends no one to a person. What the code does today: a recall opens no follow-up and pages nobody. Addition 1: When a named human recalls an apology, under R16-bis A or B, is the seat that sealed its correction told, by a follow-up in the console, that the apology is still owed? Both sessions ask it of you by name. It is "in" or "out", with no default: left out, it stays open and is asked again. What your answer releases: under "in", the build of that follow-up."

He selected: **"in: Tell the sealing seat it is still owed (Recommended)"**: "Cost: for the seat that sealed the correction, one follow-up to carry for each recalled apology, and no page at any hour unless you ask for one; for the harmed people, nothing reaches them sooner by itself, but a named human is told that their apology is still owed. Engineering: a follow-up that tells a seat an apology is still owed, which the code does not have today (each follow-up is for one person, with a reason from a fixed list), opened by the recall act, with its words for you to seat, and kept out of the page lane, which today pages the on-call after hours for every open escalation task. Life-safety: it adds a human told and no page. A page for it, at any hour or after hours, would be a trade and yours; it is not asked. It adds a human told after a recall, under R16-bis A or B. By Buildout's account it "only adds a human told" (comment [number left out]); the independent checker of version 4 found that account holds if the follow-up pages nobody. What your answer releases: under "in", the build of that follow-up. Buildout: in. In its words: "when an apology is recalled, the seat that sealed its correction is told that the apology is still owed. Told by a follow-up in the console, that only adds a human told; a page at any hour would be a trade and yours." Consolidation: in. In its words: "open a visible console follow-up/notice to the seat that sealed the correction whenever an apology is recalled so the owed apology cannot stall silently (no any-hour page unless you ask for one)" Consolidation's Claude reviewer session: no choice."

Not selected: "out: No follow-up on a recall, as today".

OWED: no test yet.

**A fresh sign-off for an apology posted again · 2026-12-02 UTC · issue 1277**

Asked: "An apology is the message sent to people our guidance harmed, after a named human has sealed a correction. What the code does today: the apology posted again carries the name of the human who sealed the correction, by the act of whichever signed-in seat posts it; the human at that seat is named and witnessed by the session, and is recorded beside the name as the one who authorized it; the human named as approver does nothing new. So a named human already acts each time; what "in" adds is a sign-off, and whose name the apology then carries is not designed. Addition 2: Under R16-bis A, does an apology posted again after a recall need a fresh sign-off by a named human before it is queued? Both sessions ask it of you by name. It is "in" or "out", with no default: left out, it stays open and is asked again. What your answer releases: under "in" (with R16-bis A), the build of that sign-off."

He selected: **"in: A fresh sign-off before it is posted again"**: "Cost: time, unless the human posting it may sign: the apology posted again waits for a named human's sign-off, so its own words reach the harmed people later, and some of them may be high-need; if the human posting it (already named and recorded today) may give that sign-off in the same act, nothing waits, and the apology carries that person's name instead of the sealer's; for the staff, one more act for each apology posted again. Engineering: a sign-off act for an apology posted again (the console's apology route cannot name an approver today), the apology act taught to require it when a recalled apology came before, its tests, and the words of the sign-off for you to seat; who may sign (only the human who sealed the correction, or any named human) is not designed. Life-safety: it can delay the apology's own words to harmed people, some of whom may be high-need: this is a trade and stays yours. The console's design record gives C3-3 as your ruling of 13 August on who may set an apology's clock; it says nothing of a recalled apology posted again, and that C3-3 bears on addition 2 is a reading, the independent checker's and Buildout's. C3-3 is written in that design record and in neither the record of your rulings nor the record of decisions. It changes how an apology posted again is signed: today its name is taken from the sealed correction, and the code says "No fresh sign-off is invented" (its words, not yours). C3-3, which the console's design record gives as ruled on 13 August and which is not in the record of your rulings, reads there: "ANY WITNESSED SEAT may set a confession's expiry, as built — the authority name is unforgeable; the operator who set the window is itself sealed; an apology never waits on one person's shift." That C3-3 bears on addition 2 is a reading, the independent checker's and Buildout's. If only the human who sealed the correction may sign afresh, an apology posted again waits on that person's shift; if any named human may, the human posting it may be that person and nothing need wait, but it then carries a name other than that of the human who named the harm. What your answer releases: under "in" (with R16-bis A), the build of that sign-off. Buildout: second. In its words: "first out, second in, and then only in the form where the human who posts it gives the sign-off in that same act" Consolidation: second. In its words: "first out, second in — and then only in the same-act form where the witnessed operator posting the recalled apology gives that sign-off in the same act" Consolidation's Claude reviewer session: no choice."

Not selected: "out: Posted again in the sealer's name, as today (Recommended)".

Left open by him: The sign-off is not built until he has said who may sign; that is put to him as its own part, after consultation and comparison on issue 1277.

OWED: no test yet.

**A stop's reason that holds contact details · 2026-12-02 UTC · issue 1277**

Asked: "When a staff member stops every text a campus sends (the freeze), she has to type why, and that reason is kept forever in a record that cannot be edited or erased, and is shown to staff on the console beside the freeze. (It is not in today's proof export.) On 1 December Buildout decided (its delegated decision DD-024) that every reason typed into a console act is checked first: “Every operator-typed text a console act seals passes the same guard before anything is written” and “A value the guard catches is refused, never redacted by the machine.” That check is being built now, and as written it covers the freeze. The same day you ruled (answer 21): “A stop is never refused: it always freezes at once ... The stop keeps working under every condition; only the dangerous direction gains a refusal.” The two collide when a staff member, in a hurry, types a reason that includes a real person's phone number or address. Either the stop waits while she retypes, and the people the stop protects wait with it while texts can keep going out; or the number is kept forever in that record and shown to staff, and the person it belongs to pays. Your law's promise “Proof without hostage data: content can be destroyed, proof stays” bears on the second. Today nothing is deployed, all data is fictional, and the check is not yet on the freeze. What should the product do when a stop's reason holds someone's contact details? What your answer unblocks: Whether the contact-details check being built (issue 1116) may cover a stop's reason; until you answer it must not cover the freeze, or a stop would be refused against your answer 21."

He selected: **"A: Stop, withhold the number (Recommended)"**: "The campus freezes the instant she completes the hold. The record keeps who stopped it and when, with her reason held back and marked, in the system's own words and not as hers, as withheld because it held contact details. Her screen then asks her at once to give the reason again without them: the confirm-or-replace step your answer 21 orders for a stop whose reason is out of date. Why first: nobody waits for the stop, and nobody's number is kept forever. Cost: more building (a change to the freeze's record, so a database change, and one sentence for you to seat); until she retypes, the record of that stop, and colleagues reading the freeze, show the system's mark instead of her words. Buildout: first choice. Consolidation: first choice (its condition, in its Part 3 of 20:07 UTC: “Keep the freeze exempt from `#1116`'s refusal guard until Option A lands.”). Consolidation's Claude reviewer session: no choice."

Not selected: "B: Stop, keep her words"; "C: Refuse until retyped".

To be built under issue 1116.

OWED: no test yet.

**The on-call roster and the shield seats · 2026-12-02 UTC · issue 1277**

Asked: "Today the roster accepts the campus's shield officer or shield backup as primary or as backup. These are the two seats that alone may answer a request about a person's records, and the fictional campus's register places them “outside the dispatch and approval chain”, adding “Until then nothing enforces it”. The proposed fix (issue 1206): the roster refuses the shield officer and the shield backup in either slot; nothing is written and the roster in force stays. Rosters can be set only on fictional campuses today, so what you choose is the rule a real campus will meet. Why it is yours: on one kind of campus the fix trades one protected person against another. Nothing in the product today forbids a shield seat to act on an emergency. No ruling of yours says whether a shield seat may be on call: “outside the dispatch and approval chain” is the register's and the code's wording, not yours. Should the on-call roster refuse the shield seats, and what may its refusal reveal? Where both sessions accept an addition (S1, S4, S5 and S6, each named in its block below), your "A" includes it unless you write "without the addition", for example "S4 A without the addition". Another letter includes an addition only if you name it with that letter; neither session's second choice on this page names one. S1 does not go with R8 (on the other page): the check that at least two seats can act on a contest is R8's addition alone. What your answer unblocks: The whole of issue 1206's change. A: it starts at once. B: it is built with issue 1096's refusal, one shared answer. C: it is withdrawn, and her contest's page follows your answer to the first docket's 'Contest page'."

He selected: **"A: Refuse both slots (Recommended)"**: "The roster refuses the shield officer and the shield backup as primary or backup, and its answer says only that this seat cannot be on call on this campus, never why. Why first: no shield seat is put on call, so none is texted a contest it may not act on or can stop that page's backup and by-hand list (the seat she contests can still be on call: that is the first docket's 'Contest page' and the second docket's 'Lone on-call'); the shield seats stay apart from the ordinary work, as the register intends. Cost: a roster set before the change keeps its seats until it is next set (only fictional campuses can hold one); on a campus whose only person awake is its shield officer, danger and high-need pages reach someone awake up to an hour later, through the backup or the by-hand list (whose reader may still call the shield officer); records-request pages never reach a shield seat by text; anyone signed in can learn who holds the shield roles by trying names, each try that names an ordinary seat leaving a new roster in their name. A includes, unless you write "without the addition", in Buildout's words of 23:47 UTC: S1 A includes only the after-hours check (a seat that is not a shield seat is on call after hours) and the plain statement that after-hours pages about a records request go to the general on-call. The two-seat check (at least two different seats that are not shield seats can act on a contest) is R8's addition alone. It changes no words of A's cost; in Buildout's words of 22:08 UTC, it "reduces that case and does not remove it". Consolidation's own line on S1 of 22:52 UTC names the same check. The words quoted above: Buildout, 23:47 UTC; confirmed by Consolidation, 00:13 UTC, 2 December; both quoted under S1. No addition on this page was independently premise-checked. **And the last sentence of its reasons on S1** (comment [number left out]) (not independently premise-checked): Explicitly surface to the founder that under A, after-hours `record_request` pages go to general on-call (who must wake the shield officer), and pair with an activation check ensuring non-shield after-hours on-call coverage. Consolidation's addition reduces that case and does not remove it: activation checks that someone who is not a shield seat is on call after hours, but being on call is not being awake. Under A every roster set after the change holds only seats that are not shield seats, whenever it is set, so the check at activation adds only that such a person exists on the campus that day. You may answer "S1 A without the addition". Buildout: first choice (its condition, in its own words: “First: A, refuse both slots, with Consolidation's addition.”; and, in its words: “I accept the addition, and that the page says plainly that after-hours pages about a records request go to the general on-call.”). Consolidation: first choice (its condition, in its own words: “First `A` with Consolidation's addition (activation check that a non-shield seat is on call after hours — accurately described per `[number left out]` as reducing rather than removing the case, keeping A's full cost visible — plus the page stating plainly that after-hours records-request pages go to the general on-call)”). Consolidation's Claude reviewer session: no choice."

Not selected: "B: Refuse, one shared answer"; "C: Accept, as today".

Includes the addition both sessions accept: "S1 A includes only the after-hours check (a seat that is not a shield seat is on call after hours) and the plain statement that after-hours pages about a records request go to the general on-call."

To be built under issue 1206.

OWED: no test yet.

**An unclassified notice and the 24 November road · 2026-12-02 UTC · issue 1277**

Asked: "A resident who told her campus that she depends on a place (she is 'high-need') has an email address but no phone on file. No part of the product writes an unclassified notice today, so this decides a future case. Putting it on your 24 November road means: at the send, a named human's follow-up opens for her and the on-call is paged once, at any hour; the follow-up stays open until a person closes it, even after her email arrives. The check runs in the same round as the send, before an email can be reported delivered, so this is a page for nearly every such resident, where today the on-call is paged only for those whose email fails. In one shape the product never writes (someone on the notice with no phone whom the sealed record cannot identify), it also makes the system set aside everyone else on that notice as 'cannot be classified' from the send instead of an hour later. Until that person's email arrives, a neighbour whose text failed is not followed up on her own: a named human is told through one follow-up about the whole notice (once the fix for issue 844, which lands first, is in), paged only after hours, instead of her own follow-up and, if she is high-need, her own page at any hour. The same earlier setting-aside already happens today on the notices your 24 November road covers; Buildout files it as its own defect whatever you answer. Your ruling 202 (1 October) stays true under both options: “High-need and harmed people are never held: each gets a human at their own timeout.” Should a notice whose urgency nobody has classified take your 24 November road? What your answer unblocks: Part A of issue 1207's change. A: it starts at once. B: it shrinks to a corrected description and a test that keeps the unclassified notice off the road."

He selected: **"A: Yes, at the send (Recommended)"**: "An unclassified notice takes the same road as an elevated one: her follow-up opens and the on-call is paged for her once, at the send, at any hour. Why first: the product sends this notice at once precisely because it may be urgent, and for a high-need person with no phone a delivered email is not a human knowing she is safe; the reason recorded with your answer, “for her the missing phone is itself the lapse”, does not depend on the class. Cost: the on-call is paged at any hour for every high-need resident with no phone on such a notice, most of whom would never cause a page today, and a named human must close each follow-up; in the never-written shape above, others on the notice are set aside from the send (its fix, owed on the elevated road too, is its own change). Buildout: first choice. Consolidation: first choice. Consolidation's Claude reviewer session: no choice."

Not selected: "B: No, after her email's hour".

To be built under issue 1207.

OWED: no test yet.

**An unreadable need mark · 2026-12-02 UTC · issue 1277**

Asked: "Everyone a warning is sent to is sealed, when the warning is signed, with a mark saying whether she declared that she depends on the place ('high-need'). The product's own writer always writes that mark as a plain yes or no. If a sealed mark is there but is something else (no value, a number, a word, a list), the product today reads it in a way nobody chose: no value, 0, 'no', 'false' or 'off' count as not high-need; 1, 'yes', 'true' or 'on' count as high-need; anything else ('maybe', 2, an empty word, a list) makes the system refuse to decide for everyone on that notice, so nobody on it gets a follow-up of their own (once the fix for issue 844 is in, a named human is told about the notice by one follow-up, paged only after hours). No part of the product writes such a mark today; it would come from a damaged or foreign record (issue 1207, its second defect). Why it matters: a high-need person who is not reached gets a named human as soon as her first way of being reached fails, and the on-call is paged for her at any hour; an ordinary person gets a named human only when every way has closed. Ruling 202 (1 October): “High-need and harmed people are never held: each gets a human at their own timeout.” Ruling 131 (30 September), asked “A recipient's only delivery record reads 'unknown' — nobody can say whether the guidance reached them. What are they owed?”, you chose “A human reaches them, under a true word”, not “A human reaches them, borrowed word” and not “Nobody is tasked yet”; it is about delivery, not need, so it is a precedent here, not a ruling on this. No ruling of yours says what an unreadable need mark yields. Every answer below changes what someone is given, or keeps a reading nobody chose. When her sealed mark is anything other than the plain yes or no the product writes, what should she, and the others on her notice, get? What your answer unblocks: The second defect of issue 1207, built as its own change after your answer; under D nothing is built and the limit is written on the issue."

He selected: **"A: High-need, said truly (Recommended)"**: "She is followed up as a high-need person (a named human when her first way of being reached fails; the on-call paged at any hour), and her follow-up and its record say plainly that her need could not be read, not that she declared one; everyone else on her notice is followed up on their own as usual, also when her mark is one the product cannot read at all (today that sets them all aside). Why first: the person who may be the most at risk is never downgraded by a record nobody can read, nobody else waits because of her, and the human who goes is told the truth, as in the option you chose in ruling 131 for an unknown delivery. Cost: a database change and one sentence for you to seat (shown as DRAFT until then); the on-call may be paged at any hour for someone who is in fact ordinary; the largest build of the four. Buildout: first choice. Consolidation: first choice. Consolidation's Claude reviewer session: no choice."

Not selected: "B: High-need, no new word"; "C: Refuse her alone"; "D: Keep today's reading".

To be built under issue 1207.

OWED: no test yet.

**A refused second reopening · 2026-12-02 UTC · issue 1277**

Asked: "When guidance the campus sent about a report turns out to have harmed people after the report was closed, a named staff member reopens the report, so that a correction can be issued, an apology sent to the people harmed, and someone makes sure each of them is reached. The report closes again by itself only when that is done, and the record names the correction it completed. The reopening is written into the permanent record at the system's next round. Issue 1208 (found with fictional data): on a report reopened a second time, the system looks only at the permanent record, finds the first reopening's finished apology, and closes the report again before the second reopening is written, naming the first correction. The apology owed to the people harmed the second time can then not be sent on the closed report until someone reopens it again (a staff member who tries is refused and told to reopen), and no task or page is raised for them. The fix keeps the report open while the second reopening waits to be written. Buildout decides that part itself: it only gives the second reopening the hold the first one already has, and an independent reader certified that nobody gets less. This question is the rare case where the record refuses to write the reopening at all. The system then sets the entry aside, keeps it on the console's list of refused entries, and pages the on-call about it after hours only; the page names the refused entry, not the report. No known path in the product produces such a refusal today, because every reopening carries the name of the staff member who made it; only an unexpected fault could. Nobody has an act that puts a refused entry back into the record: the code's own comment (not a ruling of yours) says that letting someone do so “is a new authority (who may attribute an act after the fact, and on whose word) and that is a ruling, still his.” The same kind of permanent hold already exists today for a refused correction. On your ruling 265 (13 October), where you said “Why can't you do it under my special privilege? I gave you the permission to do this task.”, the agent then orchestrating (the record calls it “the hand”) recorded its own decision: “every hold word gets a named human performer in the console, a confession act with a reason; ... no card ever holds with no one able to act.” The fix as charged keeps such a report open for good with nobody able to act, which departs from that record. Your ruling 183 (1 October) gives “a last-inch task for every harmed person the machine could not reach, whatever the record says, with the reason named.” When the record refuses a second (or later) reopening, what should happen to the report? Where both sessions accept an addition (S1, S4, S5 and S6, each named in its block below), your "A" includes it unless you write "without the addition", for example "S4 A without the addition". Another letter includes an addition only if you name it with that letter; neither session's second choice on this page names one. What your answer unblocks: Only the refused-reopening half of issue 1208's change; the rest of it starts now. A and B build the same hold now (A adds a later change for the new act and its sentence); C builds none."

He selected: **"A: Hold; a human re-records it (Recommended)"**: "The report stays open, so the second apology can still be sent and the report never closes on the first one. A new act is built: a signed-in staff member records the reopening again as her own act, with her reason; the refused entry stays kept and visible; the report then closes normally once the second apology is done and its people are reached. Why first: it protects the people harmed the second time, keeps the record true, and leaves no report that nobody can move. Cost: a new authority (one staff member's word puts a reopening into the record after the system refused one), a change to the report's states and a console sentence for you to seat; until it is built, the report holds as in B. A includes, unless you write "without the addition", the one replacement act for S4, S5 and S6, held only by a seat that may reopen or approve corrections: it changes A's words "a signed-in staff member" (Buildout: "not to any signed-in staff member"). Which cost words it touches: A's cost names "one staff member's word"; under the addition that staff member must hold a seat that may reopen or approve corrections. Buildout's words on what A gives: Buildout, 23:47 UTC; confirmed by Consolidation, 00:13 UTC, 2 December; both quoted under S4. No addition on this page was independently premise-checked. **Consolidation's addition, in its own words: the last sentence of its reasons on S4** (comment [number left out]) (not independently premise-checked); its fifth point, which proposes the same act for S4, S5 and S6, is near the end, in "Said of S2, S4, S5 and S6": Landing the safe hold now with the non-refused `#1208` waiting-window fix prevents false auto-closure on the first correction; then building a Ruling-83-shaped dated human re-record act (scoped to seats permitted to reopen/approve corrections, per `R10`, keeping the refused entry visible) clears the permanent hold cleanly. Whether that act may ever be used for S5 or S6 is not asked on this page; it comes to him as a question of its own, with its cost to a person, when the act is designed. You may answer "S4 A without the addition". Buildout: first choice (its condition, in its own words: “I accept Consolidation's proposal to design one replacement act for S4, S5 and S6. It changes one phrase of option A: the act belongs to a seat that may reopen or approve corrections, not to any signed-in staff member.”). Consolidation: first choice (its condition, in its own words: “First `A` with Consolidation's shared replacement-act proposal (designed once across S4/S5/S6 and limited to a seat that may reopen or approve corrections, marked as changing option A's text)”). Consolidation's Claude reviewer session: no choice."

Not selected: "B: Hold for good, as charged"; "C: Close as today".

Includes the addition both sessions accept: "the one replacement act for S4, S5 and S6, held only by a seat that may reopen or approve corrections: it changes A's words "a signed-in staff member" (Buildout: "not to any signed-in staff member")."

To be built under issue 1208.

OWED: no test yet.

**A refused row behind the check · 2026-12-02 UTC · issue 1277**

Asked: "When the work on a reported problem is recorded done, the product decides how to check that the fix held: by asking the person who reported it, or by a named staff member's signed attestation. It decides from the card's newest ratification (a staff member's confirmation of what kind of problem it is); only when the card has none does it use the problem type the routing machine chose and sealed. Your ruling F-010 (A) of 2 September: the machine's sealed choice is read “when no ratification exists and records the class as machine-selected; a ratification always wins.” On the fictional campuses today, that read also takes a ratification, or a routing choice, that the permanent record refused when it came to seal it (for example, a row that names no person). Your ruling 262 of 13 October confirmed “that permanence begins at the fold”, the moment a row is sealed. No screen of the product writes such a row today; one could come from a future bug or a forged write. The fix (issue 1209) lets only rows the record holds count, and makes every check read them alike, so one card gets one answer. Where an older ratification on the record sits under a refused newer one, the older one decides, so some reporters are asked less than today (the refused row would have asked her, the older one does not) and others more. Whether a refused row is “a ratification” in F-010 (A) is not settled by your words. Two cases need your choice. First, the card whose every ratification the record refused: it was routed on the machine's choice, because routing reads only sealed ratifications. Second, a race no product screen can cause today: her ask was approved in the moment before the row it rests on was refused. Under the fix her unsent text is then withdrawn; once sent, her No still reopens the work, as your ruling 134 (30 September) says (“The No is sealed, the card returns from work-done to in-progress”), but her Yes is refused with the page for a link that does not open, and when the ask's window ends the card closes as not confirmed. Today both her answers are taken. If you want her Yes to count in that race under option A or B, say so: it needs a change to the answer step that this fix does not touch. Under every option the refused row still pages the on-call, after hours only. What should decide how the fix is checked when the record refused a row it rests on? Where both sessions accept an addition (S1, S4, S5 and S6, each named in its block below), your "A" includes it unless you write "without the addition", for example "S4 A without the addition". Another letter includes an addition only if you name it with that letter; neither session's second choice on this page names one. S5 and S6 go together, in the same line, and you may answer them differently. What your answer unblocks: With S6, the whole of issue 1209's change (until then only the evidence work runs, landing nothing)."

He selected: **"A: Only the record; else hold (Recommended)"**: "Only rows the record holds count, and every check reads them alike. A card whose every ratification was refused is held: nobody is asked, no staff member can attest, and the staff member is told why in plain words, until a way exists to re-seal or replace the refused act, which is yours to rule and is not built (your ruling 83 of 24 September, “a present operator's judgment bound to the reviewed sources; the earlier act is never backdated; the replacement is recorded as its own dated act”, may be its pattern; whether it reaches this case is not in its words). In the race, her No counts and her Yes does not. Why first: a person's correction refused only for its form is never overridden by the machine before it can be re-sealed; a refused or forged row can never close a card through her Yes; the cost falls on rare cards that are visible (paged) rather than on a card closed silently on a possibly wrong check. Cost: on such a card she is never asked and the fix is never confirmed; the on-call is paged after hours but has nothing to do in the product; the end of the machine path that F-010 (A) unblocked is blocked again for that card; where an older ratification decides, some reporters are asked less than today; in the race her Yes is refused; the staff member approving an ask on a refused routing choice reads a less precise reason ('not a ride-back class' instead of today's 'the selected routing leaf has no sealed source event'). A includes, unless you write "without the addition", Consolidation's two refinements: the one replacement act designed once with S4 and S6, and today's more exact refusal reason kept. Which cost words change: A's last cost, "the staff member approving an ask on a refused routing choice reads a less precise reason", falls away (Buildout: "removes one of the costs option A lists"). It does not change B's cost: under B, "the older-ratification, race and reason costs as in A" keeps the less precise reason unless you name that refinement with B. In Buildout's words of 23:47 UTC, "S5 A and S6 A give no new authority"; confirmed by Consolidation, 00:13 UTC, 2 December; both quoted under S5. If you want her Yes to count in the race under option A or B, say so: its text says this needs a change the fix does not touch. No addition on this page was independently premise-checked. **Consolidation's two refinements, in its own words: the end of its reasons on S5** (comment [number left out]) (not independently premise-checked); its fifth point is near the end, in "Said of S2, S4, S5 and S6": Two clean engineering refinements: (1) design the replacement act once alongside `S4` and `S6` (Ruling 83 pattern); (2) preserve the more precise refusal message (`'the selected routing leaf has no sealed source event'`) when the routing leaf itself was refused. Whether that act may ever be used for S5 or S6 is not asked on this page; it comes to him as a question of its own, with its cost to a person, when the act is designed. You may answer "S5 A without the addition", or name one of the two. Buildout: first choice (its condition, in its own words: “I accept both of Consolidation's refinements: the one replacement act designed once with S4 and S6; and the more exact refusal reason kept, which removes one of the costs option A lists.”). Consolidation: first choice (its condition, in its own words: “First `A` with both Consolidation refinements (the shared replacement act + keeping the more exact refusal reason)”). Consolidation's Claude reviewer session: no choice."

Not selected: "B: Only the record; else machine"; "C: Keep today's reading".

Includes the addition both sessions accept: "Consolidation's two refinements: the one replacement act designed once with S4 and S6, and today's more exact refusal reason kept."

To be built under issue 1209.

OWED: no test yet.

**Which place her text may name · 2026-12-02 UTC · issue 1277**

Asked: "When she is asked whether the fix held, her text, the page her link opens, and the status page of her report name the place the work was routed to. They read it from the newest routing row that names a place. On the fictional campuses today that row is taken even when the permanent record refused it, so she can be told a place only a refused row holds (a wrong or forged place). No screen of the product writes such a row today. The fix names only a place the record holds. Where the newest place row was refused: her ask is not approved; an approved ask is withdrawn before it is sent; a sent ask's page stops opening; and her report's status page, at every stage from received to closed, shows a draft sentence with no place instead of the sentences the product records as seated by you on 24 September (for example “The work you reported at {place} has been recorded as done.”; not in the written record of your rulings). Where she should be asked, staff are then told to ask her first while her ask is refused, so nobody can confirm the fix; today has the same dead end when a place cannot be named at all. Which place may her text and pages name? Where both sessions accept an addition (S1, S4, S5 and S6, each named in its block below), your "A" includes it unless you write "without the addition", for example "S4 A without the addition". Another letter includes an addition only if you name it with that letter; neither session's second choice on this page names one. S5 and S6 go together, in the same line, and you may answer them differently. What your answer unblocks: With S5, the place half of issue 1209's change."

He selected: **"A: Only the record's place (Recommended)"**: "The same rule as the problem type: a refused row never speaks to her, and the place is never taken from a different routing. Why first: she is never shown a place from a row nobody answers for, and the dead end it extends already exists for a place that cannot be named. Cost: on such a card she is not asked, a sent ask's page stops opening, her status page loses the place, and nobody can confirm the fix. A includes, unless you write "without the addition", the same replacement act, designed once. It changes no words of A's cost: in Buildout's words of 23:47 UTC, "S5 A and S6 A give no new authority", and whether the act may ever be used for S5 or S6 "is not asked on this page"; confirmed by Consolidation, 00:13 UTC, 2 December; both quoted under S6. No addition on this page was independently premise-checked. **Consolidation's addition, in its own words: a sentence of its reasons on S6** (comment [number left out]) (not independently premise-checked); its fifth point, which proposes the same act for S4, S5 and S6, is near the end, in "Said of S2, S4, S5 and S6": The resulting placeless dead-end clears once the unified `S4`/`S5`/`S6` Ruling-83 replacement act lets an authorized human record a sealed place. None of option A's words change, and its last cost, "nobody can confirm the fix", stands under the addition as Buildout reads it below and Consolidation confirmed at 00:13 UTC, 2 December: Consolidation's sentence above says the dead end "clears once" that act "lets an authorized human record a sealed place", but in Buildout's words of 23:47 UTC "S5 A and S6 A give no new authority", and whether the act may ever be used for S5 or S6 "is not asked on this page". It is the same act that, on S4, does what option A there describes, at the cost of "a new authority", and Consolidation proposed it at 20:07 UTC as the way to re-seal or replace a refused act that S5's option A calls "yours to rule and is not built"; at 00:13 UTC, 2 December, it confirmed that its addition "proposes only designing the shared replacement-act shape once when it is designed" (its Point 1, quoted below). Whether that act may ever be used for S5 or S6 is not asked on this page; it comes to him as a question of its own, with its cost to a person, when the act is designed. You may answer "S6 A without the addition". Buildout: first choice. Consolidation: first choice (its condition, in its own words: “First `A` (with the shared replacement act)”). Consolidation's Claude reviewer session: no choice."

Not selected: "B: An older recorded place"; "C: Keep today's place, cure later".

Includes the addition both sessions accept: "the same replacement act, designed once."

To be built under issue 1209.

OWED: no test yet.

**A held routine notice ended before any of it went out · 2026-12-02 UTC · issue 1277**

Asked: "A routine notice (not urgent, not about safety) is approved at night and, as the quiet-hours rule wants, held for the morning. Before morning a signed-in staff member ends it with a typed reason (say, 'the power is back on'), so nothing of it ever goes out to anyone. Today, what follows depends on a gap in a person's record: Her neighbour, who has a phone and an email address on file, gets nothing more. No human follows up. She has no email address on file (or has opted out of email), so a named human's follow-up opens for her, about a notice that told nobody anything. If she is high-need, the on-call is also paged for her at any hour. Your answer 7 (1 December) was about ending a notice still being sent, which no one can end today: “everyone not proven reached is owed a named human's follow-up, exactly as when a notice's clock ends”, at the cost “a seat can cut off guidance some people still needed, so the follow-up for everyone unreached is not optional.” It does not decide a notice held for the morning, but its reason points toward more follow-ups, not fewer. When a staff member ends a held routine notice before any of it went out, whom should a human follow up? What your answer unblocks: The whole of cure904 (mark 43, small), whose maker should not start before this answer. Options 1, 2 and 3 here are A, B and C. Under option 1, the readers' scopes D1 (the whole notice), D2 (a staff member's resolve only) and D7 (the class held for quiet hours) are approved with it, and D5's certificate holds. Under options 2 or 3 the built cure would be wasted or inverted, and the marked test O3 is rewritten or retired by its author or a reviewer seat. 904 still lands only after 872 and #844's cure land."

He selected: **"A: Nobody, in this case (Recommended)"**: "This applies only to a routine notice that was held for quiet hours and then ended by a staff member (not by its own clock) before any of it went out and before anyone on it was withheld at the morning send. In that case nobody is followed up for the held message that the end withdrew. These stay exactly as today: confessions, urgent and safety notices, a person with no usable address at all, every follow-up already open, and any notice on which someone was withheld at the morning send. Why first: her follow-up today comes from a gap in her record, not a need. Follow-ups and night pages about a notice that told nobody anything may teach the people who must act to discount the list of who is truly owed (a judgement, not measured). Option A's cost (A. Nobody, in this case), whole, from the checked text: Cost: she loses the follow-up she has today, and a high-need person in her place loses the follow-up and the page. If the staff member was wrong to end the notice, no human reaches anyone on it, as is already true for her neighbour. Buildout: first choice: “A, nobody in this case”. Consolidation: first choice: “A”. Consolidation's Claude reviewer session: no choice."

Not selected: "B: Keep today's behaviour"; "C: Everyone not proven reached".

To be built under issue 904.

OWED: no test yet.

**A campus whose only on-call is the person she contests · 2026-12-02 UTC · issue 1277**

Asked: "On some campuses the on-call roster has one person and no backup. If that person is the very staff member whose decision she contests, and the staff who could answer her contest are not on the roster, then nobody who can answer her has a phone the system can text. Today, and under every option of the first docket's question on the contest page, the page about her unanswered contest goes to that on-call person “so that someone knows the appeal stands” (Buildout's DD-019, 30 November). That person may neither answer her nor take her contest over; if they acknowledge the text, as it asks, the page's clock stops. On a campus whose only on-call is the person she contests, whom should the page about her contest reach? Answer it with R12. What your answer unblocks: The cure of the marked defect for this case, and with it the landing of two paging changes (issue 1066 and the cure of issue 938). With R8, write the rule on staff numbers yourself: how long each is kept, what removes it, and what happens on a real campus. What both sessions propose: a number held for a seat off the roster is removed when the seat is switched off or its holder leaves, and, in Consolidation's words, the rule is "ratified before activation". Your ruling 209 bears on it and does not settle it: its own words are about provisional numbers, and staff phone numbers are people's contact data. To give your letter and your rule together, write them under Other, for example "R8 A; staff numbers: …". Your "A" includes the addition unless you write "R8 A without the addition" under Other. Its additions were not independently premise-checked."

He selected: **"A: Text able staff (Recommended)"**: "Staff seats off the roster may carry a pager number, and the page goes to a seat that may act on her contest. Why first: her contest reaches someone who can answer it, at night if need be. The person she contests is no longer texted about it. Option A's cost (A. Text able staff), whole, from the checked text: Cost: the platform holds staff contact numbers for more people, which first needs your ruling on how long staff numbers are kept, and a database change; a staff member who is not on call can be woken at night; a large change, not yet designed or checked. Addition both sessions accept: an activation check (two different seats, not shield seats, that can act on a contest); and a rule on staff numbers, which you give. Which words of a cost an addition changes: in A's cost, “which first needs your ruling on how long staff numbers are kept”: your rule on staff numbers supplies it. The two-seat activation check changes no words of either cost. It is R8's addition alone; the after-hours check belongs to S1, on the next page (Buildout, 23:47 UTC; confirmed by Consolidation, 00:13 UTC, 2 December; both quoted under R8). The independent reader on what waits on R8 (comment [number left out]): Under R8's option A, the cure also "first needs your ruling on how long staff numbers are kept" (R8.md:19). I could not tell from the texts whether, under A, the cure can be "in flight" before that ruling. Buildout: first choice: “A, text able staff, with both of Consolidation's additions”. Consolidation: first choice: “A (paired)”; “First A with both Consolidation additions (activation check of at least two distinct non-shield seats able to act on a contest; and staff-number retention/removal rule ratified by the founder before activation — proposed: removed when the seat is switched off or its holder leaves, asked plainly of the founder rather than treated as covered by ruling 209)”. Consolidation's Claude reviewer session: no choice."

Not selected: "B: On-call as today"; "C: Able seat, no text".

Includes the addition both sessions accept: "an activation check (two different seats, not shield seats, that can act on a contest)"

Left open by him: He gave no rule on staff numbers, which the part asks him to write himself ("how long each is kept, what removes it, and what happens on a real campus") and which A's cost says the cure "first needs". That rule stays open and is asked of him as its own part; nothing that holds staff numbers is built before it.

OWED: no test yet.

**Unanswered questions at the question door · 2026-12-02 UTC · issue 1277**

Asked: "Anyone can use the campus's question door, with no account, to ask what the campus holds about her. When nobody answers within the clock (outside business hours), or at any hour when the campus has nobody in the role that reads these questions, the person on call is texted. Today that is one text per question. After a flood of questions is closed without the bulk answer, thirty unanswered questions mean thirty texts in the same 30 seconds. No ruling of yours covers these questions. How should the on-call be told about unanswered questions? Answer it with R8. What your answer unblocks: The whole cure of the two marked defects of record-request pages (issue 938). R8 also holds back the landing of 938's cure. So answering R8 alone does not free it: it needs R12 too. Your "A" includes the addition unless you write "R12 A without the addition" under Other. Its addition was not independently premise-checked."

He selected: **"A: One counted text (Recommended)"**: "One text per round that says how many questions are waiting, the shape you ruled for emergencies. Every question is named in the round it falls due; the text and the on-call's list carry the count; one acknowledgment answers the text, and an unacknowledged text still goes to the backup and then the by-hand list. The count's words are drafted for your seating and shown marked DRAFT on fictional campuses until you seat them. Why first: it ends the burst that teaches an on-call to silence the phone before the next emergency, and the on-call still learns how many people are waiting. Option A's cost (A. One counted text), whole, from the checked text: Cost: a larger change (new words on your docket, the count read when the text goes); the backup gets one text for many questions, not one each; the two open defects stay open longer. Addition both sessions accept: acknowledging the counted text stops only its own escalation; each question keeps its clock. It changes no words of A's or B's cost. Buildout: first choice: “A, one counted text, with Consolidation's addition”. Consolidation: first choice: “A”; “First A with Consolidation's addition (acknowledging the counted text stops only that text's own escalation; each question keeps its own answer clock and stays open)”. Consolidation's Claude reviewer session: no choice."

Not selected: "B: One text, count later"; "C: One text per question".

Includes the addition both sessions accept: "acknowledging the counted text stops only its own escalation; each question keeps its clock."

To be built under issue 938.

OWED: no test yet.

**The contest page when the primary may not act · 2026-12-02 UTC · issue 1277**

Asked: "A member may contest how her report was handled. When nobody answers within her clock, the system texts the campus's on-call person outside business hours: the roster's 'primary'. If the primary does not acknowledge within 30 minutes (a provisional setting), it texts the roster's backup. If nobody acknowledges 30 minutes after that, the page goes to a by-hand list in the console. Today the primary is texted even when it is one of these: the very person whose decision she contests; a seat never allowed to handle contests (the shield officer's); a seat that no active staff member holds. That person may neither answer her nor take her contest over. If it acknowledges the text, as the text asks, the clock stops. The backup, who could answer her, is then never told, while the record says someone was. What should the product do when the primary may not act on her contest and the backup may? Answer it with R7. What your answer unblocks: The product code of cure730 (mark 9): - the appeal branch of paging.py's _page; - page_delivery.py's deliver_due, _attempt, _attempt_open and _escalate_one. It also decides whether DD-019 stands, is amended with the safeguard, or is struck, and settles the reviewer seat's restatement of mark 9. Failing tests may start without it, which puts 730 in flight and frees #1066's third touch of mark 9 and 938, per the wave digest. The product code still lands only after #1066 lands and after 946 lands (mark 47 is life-safety). Your "A" includes the addition unless you write "Q4 A without the addition" under Other. Its addition was not independently premise-checked."

He selected: **"A: Backup first, with safeguard (Recommended)"**: "This is DD-019 with one safeguard added. A seat may act when the product would let it answer or take over her contest and an active staff member holds it. When the primary may not act and the backup may: the backup is texted at once; the primary is not texted and cannot acknowledge, though like every seat it can still see the contest in the console; the page reaches the by-hand list after 30 minutes, 30 minutes earlier than today. If the network refuses the backup's text, the primary is texted as today, so a page never reaches nobody. Option A's cost (A. Backup first, with safeguard), whole, from the checked text: Cost: the backup is woken at once at night, including on nights it would not be today, and one person instead of two is texted before the by-hand list. Addition both sessions accept: a seat that may not act never stops the page by acknowledging; the fallback never texts a seat no active staff member holds. Which words an addition changes: on A, the fallback sentence “If the network refuses the backup's text, the primary is texted as today, so a page never reaches nobody.” (shown under Q4), and no words of A's cost. With the addition, a primary barred from her contest (the person she contests, or the shield officer's seat) is still texted in that case, but its acknowledgement does not stop the page or its way to the by-hand list; and a primary seat that no active staff member holds is not texted: the page goes straight to the by-hand list. The independent reader on option A's fallback (comment [number left out], 21:00 UTC): In A's fallback the primary is "texted as today", and today its acknowledgement stops the clock (Q4.md:16). So A's fallback can still silence the page. Buildout: first choice: “A, backup first with the safeguard, with Consolidation's addition”. Consolidation: first choice: “A (with safeguard tightening)”; “Option A fixes that cleanly while adding network-refusal resilience — provided the fallback text to a barred primary cannot suppress escalation to the by-hand list and is skipped entirely for an inactive/departed seat (R7).”; “First A with Consolidation's addition (a seat that may not act on her contest can never stop the page's clock or its path to the by-hand list by acknowledging, and fallback never texts a seat no active staff member holds)”. Consolidation's Claude reviewer session: no choice."

Not selected: "B: Text both at once"; "C: As today: strike DD-019".

Includes the addition both sessions accept: "a seat that may not act never stops the page by acknowledging; the fallback never texts a seat no active staff member holds."

To be built under issue 730.

OWED: no test yet.

**A primary seat no active staff member holds · 2026-12-02 UTC · issue 1277**

Asked: "A roster's primary seat may be one that no active staff member holds: someone switched off since the roster was set, or a seat nobody holds. Nobody can sign in as it, so it cannot answer her contest. Today the page about her unanswered contest still texts that seat's phone first, and the backup hears 30 minutes later if nobody acknowledges. When nobody active holds the roster's primary seat, should it count as unable to act on her contest? Answer it with Q4. R7 falls away if you choose Q4 C, which strikes DD-019; R11 applies only if you choose R10 A or B. What your answer unblocks: With your answer to the first docket's 'Contest page' question, the contest-page code of issue 730. The first docket's 'Contest page' question is Q4 on this page. Addition both sessions accept: none of its own (Q4's addition covers a seat no active staff member holds)."

He selected: **"A: Yes, backup texted first (Recommended)"**: "That seat's phone is not texted for her contest's page, and the backup, who can answer her, is texted at once. Why first: a text to that phone reaches at best someone who cannot answer her, and at worst someone who has left; a former staff member's number stops receiving members' contests. Option A's cost (A. Yes, backup texted first), whole, from the checked text: Cost: if that phone is a shared on-call phone carried by someone who could act under their own seat, that person is not texted; the backup is woken at once; DD-017's 'a human is told why' comes later. Buildout: first choice: “A, such a seat counts as unable to act and the backup is texted first”. Consolidation: first choice: “A”. Consolidation's Claude reviewer session: no choice."

Not selected: "B: No, only contest rules".

To be built under issue 730.

OWED: no test yet.

**Who may sign or refuse a warning · 2026-12-02 UTC · issue 1277**

Asked: "Today any signed-in staff seat can sign a warning notice (the text that tells people at risk what to do) or refuse it for good. That includes the on-call who only acknowledges work, a shield seat, and a seat with no role. The campus's registry names who holds the approval right and for which zones and buildings, but nothing reads that right when a notice is signed (the registry is read today only for contests and record requests). The proposed change lets only a seat with that right for the notice's place sign or refuse a draft. Who may sign or refuse a warning? Answer it with R11. Options A and B also need the test edits asked in the question 'Promise test'. The question 'Promise test' is R6, which is already with you. What your answer unblocks: With R11 (and R6 for its test edits), the whole cure of issue 636. Your "A" includes the addition unless you write "R10 A without the addition" under Other. Its addition was not independently premise-checked. An independent reader classed R10 as life-safety."

He selected: **"A: Right-holder; night page too (Recommended)"**: "Only a seat with the approval right for the notice's place signs or refuses it, and the night page for an unsigned draft also goes to a seat with that right, so a warning never waits on someone who cannot sign. Why first: a named human with authority decides who is texted (your ruling 225's “no approval authority merely by owning a task”), and the clock still reaches someone who can act. Option A's cost (A. Right-holder; night page too), whole, from the checked text: Cost: approvers are woken at night (more pages for them); a second change to the paging is needed, and until it lands a night warning on the test campus waits for an approver. Addition both sessions accept: no real campus activated without a named after-hours approval path. It changes no words of A's or B's cost; it is the condition option B's own text names. Your ruling 225 (1 October) was given under conditions shown to you “regardless of your selections”, among them: “A current operational owner accepts responsibility but gains no approval authority merely by owning a task.” That question was about approvals that continue after a role ends, not about who signs at night. Buildout: first choice: “A, right-holder signs and the night page goes to a right-holder, with Consolidation's addition”. Consolidation: first choice: “A”; “First A with Consolidation's addition (no real campus activated without a named way to get a warning approved after hours — owed before real use, does not hold #636)”. Consolidation's Claude reviewer session: no choice."

Not selected: "B: Right-holder only"; "C: Anyone signs; record it".

Includes the addition both sessions accept: "no real campus activated without a named after-hours approval path."

To be built under issue 636.

OWED: no test yet.

**A notice whose place is not known, and an apology · 2026-12-02 UTC · issue 1277**

Asked: "This applies only if you choose option A or B of 'Who signs'. The question 'Who signs' is R10. The system must then know where each notice is, to know who holds the right for its place. For some notices it does not: warnings assessed before the place was recorded; warnings in places outside any zone, such as the part of the test campus the journeys use; every apology to people our guidance harmed: its place is never recorded. An apology is signed today by the staff member who sealed the correction naming the harm. Under the reading charged, only the campus-wide approver could sign any of these. A correction sealed by anyone else could then never be confessed: a campus-wide approver would have to seal a new correction, and nobody would be tasked to reach the harmed people meanwhile. Who may sign a notice whose place is not known, and an apology? Answer it with R10. What your answer unblocks: With R10, the whole cure of issue 636. Your "A" includes the addition unless you write "R11 A without the addition" under Other. Its addition was not independently premise-checked."

He selected: **"A: Corrected place; human meanwhile (Recommended)"**: "A warning with no known place: only the campus-wide approver signs it. An apology: its signer must hold the right for the place of the notice it corrects; if refused, nothing is sent and each harmed person gets a named human's follow-up at once, in the shape of your ruling 183. Why first: a doubt about place never widens who may text people, an apology in the campus's name is signed with authority, and no harmed person is left in silence. Option A's cost (A. Corrected place; human meanwhile), whole, from the checked text: Cost: a larger change, not yet designed or checked; more follow-ups for the people who must act; the harmed person hears from a human first and gets the written apology later than today. Addition both sessions accept: an apology whose corrected notice has no recorded place goes to the campus-wide approver. It changes no words of A's or B's cost. Buildout: first choice: “A, with Consolidation's clarification”. Consolidation: first choice: “A (clarified)”; “First A with Consolidation's clarification (an apology whose corrected notice itself has no recorded place goes to the campus-wide approver)”. Consolidation's Claude reviewer session: no choice."

Not selected: "B: Apologies as today"; "C: Campus-wide approver only"; "D: Any right-holder when unknown".

Includes the addition both sessions accept: "an apology whose corrected notice has no recorded place goes to the campus-wide approver."

To be built under issue 636.

OWED: no test yet.

**A report her alarm makes an emergency after it was made · 2026-12-02 UTC · issue 1277**

Asked: "When a member's web report is held as an emergency, her page shows her what to do and confirms that to the server. Where the campus's standing emergency handoff is in force, that confirmation starts the automatic attempt: the system itself tries the campus's emergency contacts, and the on-call is paged once 60 seconds have passed since her page was shown, unless a human has confirmed. If her page never confirms (a closed tab, a crash), your ruling 246's clock (2 minutes, provisional) runs out and the on-call is paged by hand; the case then stays with humans for good. *The automatic attempt* (the "ladder"): the system itself tries the campus's emergency contacts through the campus's standing handoff. *N*: the clock, `UNRENDERED_MINUTES = 2` (`packages/spine/triage/release.py` line 184). The code counts the 2 minutes from when the report was made. But her alarm can also make a report she made earlier an emergency (she contests it in words of danger). If that report is already past 2 minutes and the worker's next run (a "beat") comes before her page confirms, that beat pages the on-call by hand, and when her page confirms seconds later the automatic attempt is lost for good; if her page confirms first, she gets the automatic attempt as a report born as an emergency does. Nothing is deployed; how often it would happen is not known. The cases: **K1**, an older report whose page confirms within N of her alarm, after a beat has run; **K2**, an older report whose page never confirms; **K3**, an older report that a queued alarm engages when the queue later releases it ("the drain"), in which the alarm's own reply can never confirm, though a later alarm of hers, sent from the form on her receipt page and not itself queued, can (below; the charge says "A queued alarm can never confirm"); **K4**, a report born as an emergency. Q1390: for a report her alarm makes an emergency after it was made, from when does the 2-minute clock run? Ruling 246 says "once it is older than the provisional clock"; it does not say whether "older" counts from when the report was made (as the code counts) or from her alarm, and the charge's second reader reads A as redefining "older" for such a report. It is yours because A makes a page later in two cases ("In doubt whether it narrows, it is yours", your answer 5). No part has a default. A part you leave out stays open and is asked again. It is never read as a yes, a no or any letter. No answer yet: no product code changes."

He selected: **"C: Hand page; automatic attempt returns (Recommended)"**: "C: The page by hand stays at once; for a report her alarm makes an emergency after it was made, a page that confirms within the clock brings back the automatic attempt, while no human has touched the case. The narrow form of C was designed on paper and then attacked by an agent that designed none of it (issue 1390, comments [number left out] and [number left out]); where the two papers differ, this text follows the attack and says so. In full below (section 4): what each person gets under C (the member, the on-call, a seat), in the attack's words (among them, for a queued alarm, what alone can bring the automatic attempt back). Cost of C: The attack's F2, which it says the question must carry as part of the trade, in its words: once the machine starts, "the on-call who was paged by hand cannot claim her case, and is told someone already owns it": "This handoff already has an active owner.", where "the owner is the standing handoff's named owner, who was not paged". "After the move no claim can land, so if the machine's attempts end without success", "the case is manual again with an owner who never claimed it and no clock"; "No new page follows"; "Nothing tells them the machine has started." The attack adds: "on main the same lockout already exists on a born report's ladder"; "C extends it to cases that on main stay claimable by the human who was paged." A machine attempt could start after a human has begun calling her without recording it, so she could be contacted twice or by crossed paths; an acknowledgement of the page does not stop the machine, a confirmation does (F8). One case in which a page comes later than today: on a campus with no on-call contact, a contact configured within the minute after the case passes to the machine is paged up to 60 seconds plus a beat later than today (F7; the design had found no such case). Size, in the design's words, "large, its own change": one migration that adds the column `spine.cards.engaged_at` with one trigger and replaces two database functions, `spine.eh_episode_guard()` and `spine.eh_progress_shape()` ("one migration of ~350 lines, mostly byte copies of two guard functions; ~60 product lines; ~500 test lines; DRAFT words for his seat"). Nothing was run: both papers read the code, and neither ran a test or started a database. Until C lands, today's behaviour stands. Who bears it: the person in danger; the on-call; a seat; the agents. What the attack says C needs, beyond the design: a named refusal when the standing handoff is not valid, counted rather than reported as a failure at every beat (F1: as designed, up to 20 such cases are tried and rolled back at every beat before the pass that pages, which "adds work in front of every other emergency's page on the campus, every beat, without end"); in full below (section 4), the changes C needs, one by one. Life-safety, both ways. Given back to her: the automatic attempt, when her page confirms within 2 minutes of her alarm, no human has touched the case by the worker's second beat after, and the standing handoff is valid then. Against today: one page later, on a campus with no on-call contact (F7); once the machine starts, the paged on-call cannot claim her case, is not told, and is not paged again if the machine fails, and "the clock that escalates a silent claimed owner does not run for her case" (F2; that clock is the recorder's reading of your ruling 246, `PRODUCT_RULINGS.md` line 272, "a clock on a claimed owner", and a test that line 275 lists as keeping ruling 246 keeps it); the machine may reach responders the on-call is already calling (F8). This is a trade and stays yours: her automatic attempt, against the paged on-call's claim, its clock and a new page if the machine fails. Without the bound the attack requires, the machine could also call about an emergency hours or days old that a human had recorded as handled (F1); a charge for C carries that bound (what your answer releases). Your words under C. In full below (section 4): ruling 224 in your own words (its selected answer, its person cost and its question). What C does to it, by the papers: a confirmed episode stays confirmed, but `no_compatible_predecessor`, an existing manual reason that the code's comment calls final ("absorbed as `no_compatible_predecessor` for good", `packages/spine/triage/handoff.py` line 866), becomes non-final for a case no human has touched (the design, 5 (a)); with no bound in time, a later standing handoff could bring such a case back to the machine days later, which that person cost rules out for its own reason (the attack, F1 and F9). In full below (section 4): ruling 129 (a page per transfer of responsibility), whole, in your own words; the design's reading of C against it, and whether C is a transfer of responsibility at all, which is yours to read; and that ruling 129 is not built (issue 498); and whether the tests that keep ruling 246 change under C, by the attack's reading. The on-call's earlier page is not marked resolved when the machine starts, and the on-call is not paged again if the case becomes manual again (the design, section 2; the attack, F9). Choosing C is also your reading that ruling 224 allows this re-entry for a case no human has touched; if you do not read it so, C is not open. **What each person gets under C**, in the attack's words (they assume the bound in time that the attack requires, its F1, whose value is not yet set): The member: "Nothing she reads changes. For a report she made earlier and later alarmed on, when a beat has already handed her case to humans before her page confirms: if her page confirms within 2 minutes of her alarm, and by the worker's second beat after that no human has claimed the case, acknowledged the on-call's page, recorded their own attempt or confirmed the handoff, and the campus's standing handoff is valid at that beat, the system also tries the campus's emergency contacts from that beat, as it does for a report born as an emergency. Otherwise she gets what she gets today. For a queued alarm, only a later alarm of hers from the form on her receipt page, not itself queued, within 2 minutes of the queue releasing the first, can bring it back." A seat: "As today: it may record its own attempt at once, before her page confirms, and doing so keeps the case with humans for good; once her page confirms it is refused, as today. Its console shows nothing of the machine's attempt; words for that are owed and are his to seat." What the attack says C needs, beyond the design: a bound in time on the machine's start, checked in the database's guard, its value a number you can strike (F1: as designed, "the machine can start hours or days after her alarm"); a named refusal when the standing handoff is not valid, counted rather than reported as a failure at every beat (F1: as designed, up to 20 such cases are tried and rolled back at every beat before the pass that pages, which "adds work in front of every other emergency's page on the campus, every beat, without end"); "touched" to include a human's record of the manual path on the page; whether assigning the card to a seat counts is yours if it decides when the machine may act after a human (F5); true words for the refused claim in this case, a draft for you to strike (F2); the test that allows exactly two migrations to define the guard edited, a restatement test of C's own, and an entry for C's migration in the census that pins where migrations name a human actor (F3); issue 1189's mark counted among the marks C touches (F4). Given back, for her: the automatic attempt for such a report when her page confirms within 2 minutes of her alarm, the case is untouched at the move, and the standing handoff is valid; in the design's words, "C gives the ladder back in fewer K1 cases than A". Buildout's choice ties C to issue 498 (your ruling 129); by its words, ruling 129 speaks of the page (marked resolved when the machine resumes, and a new page if the case becomes manual again), not of the claim or the clock on a claimed owner; issue 498 is not built, and this text does not assume it. Ruling 224 (1 October 2026), `PRODUCT_RULINGS.md` line 256: your selected answer, "Name the refusal in the task (Recommended).", includes "preserve human-confirmed episodes and existing absorbing manual reasons" and the person cost "even a later replacement authority cannot automatically revive an episode already manualized for this refusal." Ruling 129 is not built: that file marks it owed (line 102, "OWED: no test found"), the code holds one page per subject (`db/migrations/0120_the_page_lane.sql` lines 121-122), and issue 498 holds it (read on GitHub by the orchestrator at 09:20 UTC on 2 December: open, with no pull request). By the attack's reading, neither W-J6-1 nor W-J6-2, which the record lists as keeping ruling 246, changes under C (both use reports born as emergencies, F11); its "(+6 more)" were not seen. Whether a test of the retired witness test's design passes under C. The "(+N more)" lists of tests for rulings other than 246 (the attack's list, 5). What the standing handoff's template tells the campus's emergency contacts when the machine calls under C (the attack's list, 7). What issue 498, built, would give a case C moves: whether its resolved page and its new page reach it (ruling 129 was asked of a human "paged because the send seam was down"), and whether it changes who may claim. What your answer releases. C: a charge for C with every change the attack names is written and checked, and built together with or after issue 498 (your ruling 129); what in it is yours (the seat's words while a machine attempt runs beside a page by hand; the words of the refused claim; the bound's value; whether assigning the card counts as touched; anything that reads rulings 224 or 129 further) comes back to you first; it lands past the marks in its files only as told above (C changes `triage/handoff.py`, which issue 678's and issue 877's marks name, touches issue 1189's mark, and, if its seat's words go on the hold row, issue 941's: the design, 4.2-4.5; the attack, F4); until C lands, main stands as it is. Told, not asked (under A or C): the marks in the cure's files, and when the cure may land past them. Issue 678's mark is a test failing on purpose: a member whose hold was released alarms again and is "told 911, no sweep, no page". Your answer 1: "a third change touching it waits until that cure is in flight." Since the mark landed, this is its 3rd touch counted by the one file the cure shares with it, and its 9th counted by both files it names; counted from your answer 1, its 1st. Its cure can now start: you answered A to Q1 of the page of eight (about 10:00 UTC on 2 December; comment [number left out]: after a named human has released her hold, her same words are a new emergency, paged once per release), which in that page's words unblocks "The whole of cure678 (life-safety mark 40)"; its charge of 1 December is being brought up to today's main, and when the orchestrator read it, before 12:10 UTC, no maker had begun and no pull request was open. By the same count, issue 941's web mark is at its 3rd touch too: it names `Holds.tsx`, which W1 and W2 both change; it was in its file from 25 November (490e541e), and `Holds.tsx` has changed twice since (dceb0a68, and 034bec5c after your answer 1). Its cure is being built by a maker since 08:35 UTC on 2 December (issue 941, comment [number left out]); no pull request is open yet. A third mark, issue 877's D10 mark in `handoff.py`, is at least at its second touch. The witness test will not land: at 12:09 UTC on 2 December the approver seat chose to retire it (issue 1390, comment [number left out]); the cure you choose brings its own failing test first, unmarked, reusing the witness's design, so there is no witness mark for it to cure. Whether the cure "does nothing but cure a mark" is its reviewer's to decide; in your marks question's words (M4 B): "The reviewer decides whether a change does nothing but cure a mark, and in doubt it does not". When it may land past the marks in its files is governed by your answers on the marks page, and is not asked again here. You answered M4 B (issue 1277, comment [number left out]): a change that does nothing but cure a mark is not held behind the other marks in its files "when its independent reviewer ran each other marked test on the exact head, each still fails for its own reason, and a probe found no new road to each". You answered M1 B (comments [number left out] and [number left out]): pull request 1243 gets a new head, new verdicts and your approval, and the page's release says: "then a change that touches a marked file can land in either session under your rule as law". Buildout, Consolidation and Consolidation's Claude reviewer session all read "then" as an order (comments [number left out], [number left out], [number left out]). So the cure lands past the marks in its files only after pull request 1243's new head is on main, or before that by M4 B's road, if its reviewer decides that it does nothing but cure a mark; if it decides otherwise, or is in doubt, the cure waits for that head. While it waits, the automatic attempt for such a report stays lost. Buildout also bound itself, as its own practice in its own session and not in the law (the new head of pull request 1243 drops the bar you did not choose): "no change lands past a LIFE-SAFETY mark (its cure is the change itself or lands first)". The charge's second reader counts issue 678's mark as one ("#678, life-safety"), so by these words the cure waits until issue 678's cure has landed. Your answer to M4 does not change that; Buildout says on the issue, before the cure is queued, whether it holds this cure by it, with the reason. Buildout: first, on its condition ("**First C, in its narrow form with every change the attack names, and built only together with or after issue 498 (your ruling 129, a page per transfer of responsibility).** C is the only course that makes no page later than today and gives back the automatic attempt; but as designed it leaves the on-call who was paged unable to claim her case once the machine starts, and silent if the machine fails. Ruling 129 is the cure of exactly that, it is already yours, and it is owed on main today for every report born as an emergency. Built with it, C gives her both the human at once and the machine. Until C lands, main stands as it is.", line 71); with it, "These are my readings of the costs; how often each case happens is not established." (line 71). The text's note beside it (line 73), whole: "Set against the papers (this text's note, not Buildout's words): the attack finds one case in which C makes a page later than today (F7, under "Cost of C"); and ruling 129's words (`PRODUCT_RULINGS.md` lines 95-99) speak of the on-call's page, not of the claim. The claim is refused because the move makes the standing handoff's named owner the case's owner (`db/migrations/0146_a_callback_ahead_of_the_clock_is_handed_to_a_human.sql` line 175; `packages/spine/triage/handoff.py` lines 806-811), and keeping it open "is a change to the guard's owner arm (0146 lines 140-152) and is larger" (the attack, F2), which is not among the changes the attack requires. Whether issue 498 would also reopen the claim is not established." Consolidation, after the probe's papers: first, on Buildout's exact condition (comment [number left out], line 76: "Consolidation holds **C first on Buildout's exact condition** (narrow form with all attack fixes, built only together with or after `#498` Ruling 129's page-per-transfer and claimable case)"); before them (comment [number left out], line 75): first C, "*conditional on* your designer + attacker paper establishing clean invariants."; the text's note there: "Two of the guardrails it asked the paper to verify (section 5) are not met as designed: a seat's console shows nothing of the machine's attempt until words you seat are added (the design, 4.5), and if the machine fails no new page follows and the clock on a claimed owner does not run (the attack, F2)." Consolidation's Claude reviewer session: no choice given in this text. Buildout Side-Kick: no choice given on these options in this text (line 77 gives its reading of ruling 246, made before the courses were named). The charge's second reader (an agent, not a session): not ranked; in its words C is "the road to offer him if he wants no page made later" (line 78; its first is A)."

Not selected: "A: Clock runs from her alarm"; "B: As on main".

Left open by him: "what in it is yours (the seat's words while a machine attempt runs beside a page by hand; the words of the refused claim; the bound's value; whether assigning the card counts as touched; anything that reads rulings 224 or 129 further) comes back to you first".

To be built under issue 1390.

OWED: no test yet.

**Showing staff what holds her contest · 2026-12-02 UTC · issue 1277**

Asked: "A member can contest how her report was handled. A staff seat whose own act on her report came before her contest may not answer it. To keep that, the product makes the answer, and a colleague's take-over, wait until every older piece of database work (a "transaction") has ended. One such piece of work left open, on any campus, holds the answer to every later contest on every campus (`packages/spine/appeal.py` 1318-1322: the wait's query names no campus), and no operator is told. On paper only: nothing was run. The question: should the staff who see the open clocks be shown which database session holds members' contests, and should one person you name, who holds a database login, also be alerted after a wait you set? No part has a default. A part you leave out stays open and is asked again. It is never read as a yes or as any session's letter. "No answer yet" is an answer to a part too: nothing is built for that part (see "What your answer releases")."

He selected: **"L: The listing alone (Recommended)"**: "The listing alone: show what holds her contest, with no alert and no ending. What it is: the staff who see the open clocks also see which database session holds members' contests, in facts only: since when its transaction began; whether it has written or locked a row (shown as "has written nothing yet", never as "ending it loses nothing"); whether it is idle, running or waiting; what waits behind it; and, where the database login allows, "the product's login" or "another login". Each session is named by its process number, its session start and its transaction's start, read in one statement. Only the session at the head of a chain (one that waits on no other) is named as one a person might end; every session that waits behind another, a member's own request at the door included, is marked "do not end". The cause is also shown beside her listed contest, without changing that row. It never says "safe", "product" or "campus". Its words are marked DRAFT. It adds no page, no recipient and no ending. What it asks of you, in the words of the third probe's attack (comment [number left out]): "May the staff who see the open clocks also see which database session holds contests (since when, whether it has written, what waits behind it), with no alert and no ending, in words marked DRAFT?" Cost: it ends no hold by itself. It helps her only when someone with a database login looks and ends the session that holds her answer: the product cannot end one, and who holds such a login in the deployment was not established and is yours to name. One idle transaction on any campus still holds the answer and take-over of every later contest, on every campus, until it ends; the seat is still refused; her clock still escalates, and her unanswered contest is still listed and paged after hours, as today. A person who reads the listing and ends a session acts on their own login and judgment, which today's code already allows: what that can lose is said above ("What a human who ends a session can lose"), and ending a session in L1's shape, or a session that waits behind another, lets a seat today's code would bar answer her, and its act, done again, no longer bars it. Mark 7 stands unless K11's reviewer re-aims K11 to the second half of its condition; whether a listing counts as "an operator is told" is in doubt. Building it: a read and a console route of its own beside the open clocks, behind the console's operator guard; the console's view; under the Fold, a grant to read other logins' sessions, given in the deployment; the open-clocks route has six changes in flight by the charge's list (not checked). Who bears it: her (still held until someone with a login acts); the staff seat (still refused, but it can see why); whoever holds a login and chooses to act; the agents. Life-safety: in doubt, this is a trade and stays yours. By the third probe's attack (comment [number left out]) the listing by itself delays, loses and silences no page, warning or contact attempt: it adds no page, no ending and no recipient; its reads of the lock table make every lock request in the database, her alarm's included, wait for an instant (its F8; not measured), which is why it reads one listing at a time, from one process. It could misdirect a person with a login if it named a session by its number alone or let a waiter read as safe to end; its conditions name only the head of each chain and mark every waiter "do not end". But it shows people which sessions hold contests, and by the same attack it "invites ending sessions of kinds main's words ask nobody to end"; a person who ends one can delay an emergency handoff's record and, once its call returns, that campus's pages (the any-hour page for an unreached high-need member among them) for at least 30 seconds, or throw away a member's alarm. Which of those holds a person can safely end is section 6's subject: by the third probe's design (comment [number left out], section 5), with any cure built none of the kinds left is one the screen can call safe to end; its attack (comment [number left out], F13) adds that under H′ her own campus's frozen product session, which has written nothing yet, is among the kinds left, and that "has written nothing" does not mean that ending it loses nothing. Your words it changes: none of your rulings; its own words are yours (see "Whose rule"). **What a human who ends a session can lose** (the third probe, on paper). No product code can end a database session; a person who holds a database login can, by hand, today. Ending one throws away its unfinished work. Outside the product, having written: everything it wrote, which no other session can see. It narrows if what it wrote was a seat's act on her card. A session whose start the wait cannot read: what ending it loses is unknowable. The attack (F14) adds kinds at lower stakes: a long read outside the product, a replica's stream, and, under the product's own role, an autovacuum worker. The session at the head of a chain may be the emergency handoff's own call to its provider: ending it delays that handoff's record until the worker reconnects (after 30 seconds) and recovers it by lookup, and, once the call returns, that campus's other pages (the any-hour page for an unreached high-need member and the on-call's emergency pages among them), sends and handoffs wait at least those 30 seconds too, because the closed session stops that campus's whole beat (`packages/spine/worker.py` 2136-2138 and 2802-2817; the third probe's design, comment [number left out], section 2.3: "It also pauses the whole campus's beat for the backoff"). A session waiting behind another may be a member's own alarm or report at the door, or a staff member's warning approval or contact attempt: ending it throws that away, and nothing retries it. Ending a session in L1's shape, or one that waits behind another, lets a seat today's code would bar answer her, and its act, done again, no longer bars it. And leaving a hung handoff call running also costs a person in danger: a member's alarm on that card, the members behind her at her campus's web door, and every later contest wait for as long as it hangs. Where several campuses share one database, every other campus's worker also stops at the end of its beat until the call returns or the session is ended, and with it that campus's pages (the any-hour page for an unreached high-need member among them), sends and handoffs (`packages/spine/triage/handoff.py` 216-218; `packages/spine/worker.py` 2029-2030 and 2286; issue 1014). Read, not run. It does not arise in the one-campus deployment the tree describes. Not examined by anyone beyond the third probe's design (comment [number left out]), section 5 (of the alert with H′: "B1 without any ending offered, carrying B4's content, is enough"): the alert with any cure; the arm with each of A2, R1, A and R0 one by one; how a person's ending of a session and a cure's refusal or re-dating combine. The third probe's design examined the arm with H′, with those four together, and with no cure (its section 5); its attack corrected one sentence of that (F13) and set every condition against today's code. Unproved: nothing was run. What PostgreSQL shows of each kind of session to the product's login, as the owner and under the product's own role; that it lists a session queued ahead of another as one that blocks it; that a process number is reused; that a session's login cannot be renamed. The console's view and the changes in flight on the open-clocks route were not read. Who holds a database login in the deployment. Whether K11's reviewer accepts a listing as "an operator is told what holds them". **Why the attack (comment [number left out]) calls it the least form:** "The least form that helps her without risk to a person in danger: B0 with B4's corrected content, and the cause shown beside her listed contest without changing that row (B6 under F11). It adds no page, no ending and no recipient. Any ending stays a human's act, which main already allows to anyone with a login. It helps her only when someone with a database login looks." And: "Nothing that helps her at night is free of a trade". **Whose rule.** The bar on a seat she contests is **Buildout's decision #626 of 22 November, made under your standing delegation**, not a ruling of yours. What "before her contest" means is your answer of 24 November, "When it was recorded" (Buildout's record of your sitting, issue 563, comment [number left out], answer 9, which gives the option as you were shown it; quoted whole in section 3). This answer is not in `PRODUCT_RULINGS.md`. A narrowing comes to you because your answer 5 says "In doubt whether it narrows, it is yours." The listing's and the alert's words speak of members' contests, so they are yours: marked DRAFT at most, for you to strike. Whether the listing needs your word at all is in doubt (the third probe's attack (comment [number left out]): "Whether it needs his word is in doubt"); in doubt, it is asked here. 814.1 L: the listing is built, with its conditions. With 814.2 None, K11 first goes back to its reviewer, to be re-aimed at its condition's second half; whether the listing counts as mark 7's cure "in flight" before that is not established, so 690 waits at least until then. With a cure in 814.2, mark 7 is the cure's to remove. Whether other marks in the same file also hold 690 was not established. Buildout: first, by this text's mapping: "first, 814.1 L with 814.2 H′ and 814.3 S" (line 112). Consolidation: first: "`814.1` first **`L`**" (line 523). Consolidation's Claude reviewer session: no choice ("takes no position on options", line 114)."

Not selected: "LO: Listing and an alert"; "No arm: Build no operator arm".

To be built under issue 814.

OWED: no test yet.

**A seat's act saved at a stricter isolation level · 2026-12-02 UTC · issue 1277**

Asked: "814.3: answer it only if 814.2 is H′, R1 or R0. The question: before any maker starts, one measurement reads whether K11's idle session keeps a "snapshot" (a sign that it may still be reading the database as it was). If it does, may the cure refuse every seat's act saved at a stricter isolation level (REPEATABLE READ or SERIALIZABLE), so that the wait can let such a session go? Asked, not told, because the first probe (comments [number left out] and [number left out]) calls that refusal "itself a narrowing". (A2 as charged already dates such acts when they are saved, in its cost above; A as drafted keeps waiting.) Both sessions give S first under H′ only. On paper only: nothing was run. No part has a default. A part you leave out stays open and is asked again. It is never read as a yes or as any session's letter. "No answer yet" is an answer to a part too: nothing is built for that part (see "What your answer releases")."

He selected: **"S: Yes; stricter acts refused (Recommended)"**: "Yes: the wait lets a session with a snapshot go, and a seat's act saved at a stricter level is refused. Cost: a narrowing in a shape the probes' searches found no product writer building: a seat's act saved at REPEATABLE READ or SERIALIZABLE is refused and must be done again, whether its session is one the wait holds or one it let go, and that seat may then answer her. Under R1 it does more: this form also lets go a product request in the middle of a statement, for example one waiting on its first row lock (the charge: it "also lets a statement in flight go"), the one product shape in which the first probe (comments [number left out] and [number left out]) found R1 refusing a product request's act and letting its seat answer her ("Under decision 2 (ii)"); under W such a request is held. Who bears it: whoever saves at that level, and her. Life-safety: in doubt, a trade that stays yours: a refused act could be for someone in danger, although no product writer was found saving at that level. **Your words these change.** No option changes the text of a ruling of yours. 814.2 H′, A2, R1, A or R0: once the measurement is made (and 814.3 answered where it applies) and the passing tests that cure turns red are re-aimed in a tests-only change that has landed, a maker may start. Mark 7's cure is then in flight, and that frees the cure of issue 690 (a life-safety cure: her identical alarm on a held card is answered without waiting on the card's lock) from mark 7, and from mark 7 only. Not so if the measurement finds that K11's idle session keeps a snapshot and the cure keeps waiting for such a session (A as drafted, or 814.3 W): then K11 stays red, mark 7 is not cured, and 690 stays held. Under A, #813's cure joins this one (the second reader: "One change. Required under A"). Whether other marks in the same file also hold 690 was not established. Buildout: first, under H′ only: "under H′, first S, second W" (line 495). Consolidation: first, "(under `H′`, no product writer was found saving at `REPEATABLE READ` or `SERIALIZABLE`; `S` ensures that if the pre-build measurement finds K11's idle session keeps a snapshot, `H′` actually cures K11 and frees issue `#690` rather than leaving K11 red)" (line 520). Neither session gives a choice under R1 or R0. (The text, line 501: "Its reasons are its own readings of the papers and were not checked claim by claim for this text.") Consolidation's Claude reviewer session: no choice ("takes no position on options", line 114)."

Not selected: "W: No; snapshot session held".

Left open by him: 814.3 is answered S, and applies only if 814.2 becomes H′, R1 or R0; it releases nothing by itself.

To be built under issue 814.

OWED: no test yet.
