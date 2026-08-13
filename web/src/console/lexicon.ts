// THE LEXICON — the one home for "what a wire word says to a human".
//
// FOUNDER RULING R8, 2026-08-12: **"A20: HIS DRAWN SENTENCES ARE LAW. One
// lexicon map (literal → his sentence, machine-checked TOTAL so no literal
// escapes), sweep all surfaces; raw literals survive only in the mono
// machine-voice where the drawings themselves used them; unmapped literals =
// §11 flags."**
//
// **EVERY SENTENCE BELOW IS THE FOUNDER'S, VERBATIM, WITH THE LINE OF
// `design/console/variants/LOCK-CANDIDATE-the-quiet-cockpit.html` IT CAME
// FROM.** Nothing here is written by this build except the two entries marked
// `BUILD-AUTHORED`, which are disclosed one by one below and again in
// DESIGN.md §11-A35. A literal→sentence map is prose ABOUT sealed events shown
// AS the record — §11-A20's own objection — so the authority for each word has
// to be checkable, not asserted. It is: `test_console_lexicon.py` refuses a
// sentence that carries no drawing cite.
//
// **THE KEY IS `<axis>:<literal>`, AND THE AXIS IS LOAD-BEARING.** One word
// lives in two registries with two different meanings: `endpoint_suppressed`
// is a DELIVERY state (a send the roster honored a STOP on) and a
// RESTORE-REACH reason (a person still owed the notice on another handle).
// A flat map would hand the last-inch queue the delivery's sentence, which
// says the opposite of why that task exists.
//
// **`null` IS NOT A GAP IN THIS FILE — IT IS THE FLAG.** The map is TOTAL
// over every word the six registries admit (108 keys), so a word the drawings
// never gave a sentence is present and explicitly `null`: the surface renders
// the literal raw — the safe direction, honest-ugly rather than fluent-false —
// and the word is on §11-A35's list for his hand. **Ninety-eight of the 108
// are null.** That number is the arc's finding, not its failure: he drew eight
// words — and only FIVE of them change what an operator reads, since `email`
// and `voice` are byte-identical to the wire's own term and `SMS` only moves
// the case. This build refuses to invent the other ninety-eight.
//
// **WHAT IS NOT HERE, AND WHY.** Three words are DELIBERATELY RAW — the
// drawings themselves write the machine's own term and gloss it rather than
// replacing it, so a sentence would be a correction to his hand:
//
//   · `delivery:gateway_accepted` — L302 `sent = gateway_accepted` (the mono
//     terms tail), L400 `gateway_accepted is the most this room will claim —
//     never "read"`, L433 `✓ 138 gateway_accepted — the ceiling claim`.
//     He writes it raw three times, in three registers, on purpose.
//   · `urgency:urgent` — L295 `Awaiting signature · urgent · overrides quiet
//     hours, recorded`, L339 `Urgent · awaiting signature`.
//   · `urgency:critical` — L331 `Critical · tripwire "smell of gas" · needs a
//     decision`, L426 the ledger kicker `critical`, L476.
//
// They are excluded from the map's domain and NAMED in the guard with those
// cites, so "raw" here is a drawn decision and not an unmapped hole.
//
// **THE MONO SLOTS ARE NOT SWEPT, FOR THE SAME REASON.** §5.6's `.prov` line
// is the machine voice and the drawing fills it with machine words
// (`confirmed · three agreeing reports · sealed e-99f2 ⛓`, L378), so the
// delivery ladder's tier line keeps its raw state term; so does the
// escalations row's `.mono` urgency span. The swept slots are the ones the
// drawings fill with a human sentence: the ledger headline (`.lentry h4`,
// whose own CSS rule is `var(--ui)` — his rule has always been the human
// voice, and only `Ledger.tsx`'s refusal made it mono), the notice kicker,
// the fate rows, and the last inch's `why`.

/** `<axis>:<literal>` → the founder's sentence, or `null` where his drawings
 *  give none. TOTAL over the six registries minus the three deliberately-raw
 *  words; `test_console_lexicon.py` re-derives the domain from the migrations
 *  and goes RED on a word that gained a sentence it was never drawn, a word
 *  that lost one, and a word the schema added with no entry at all. */
export const LEXICON: Record<string, string | null> = {
  // ── EVENT LITERALS · `spine.event_literals` (81 words, 0002+0076+0079+
  //    0084+0094+0095) → §5.7's ledger headline. HE DREW THREE.
  'event:access.audience_viewed': null,
  'event:access.door_answered': null,
  'event:access.export_generated': null,
  'event:access.export_superseded': null,
  'event:access.holder_registered': null,
  'event:access.member_view': null,
  'event:anchor.superseded': null,
  'event:appeal.answered': null,
  'event:appeal.opened': null,
  'event:appeal.routed': null,
  'event:assign.acknowledged': null,
  'event:assign.assigned': null,
  'event:assign.stale_escalated': null,
  'event:card.merged': null,
  'event:card.proof_finalized': null,
  'event:card.reopened': null,
  'event:card.reterminalized': null,
  'event:claim.ratified': null,
  'event:correction.issued': 'Correction issued', // L438
  'event:correction.reach_expired': null,
  'event:degrade.entered': null,
  'event:degrade.exited': null,
  'event:delivery.endpoint_suppressed': null,
  'event:delivery.page_fetched': null,
  'event:delivery.post_gap_attested': null,
  'event:delivery.reconciled_send': null,
  'event:delivery.release_refused': null,
  'event:delivery.resent_on_ambiguity': null,
  'event:delivery.state_changed': null,
  'event:delivery.suppressed_shadow': null,
  'event:impact.assessed': null,
  'event:impact.danger_flagged': null,
  'event:impact.expanded': null,
  'event:impact.reassessed': null,
  'event:notice.addition_dispatched': null,
  'event:notice.approved': null,
  'event:notice.clarify_sent': null,
  'event:notice.corrected': null,
  'event:notice.dispatched': null,
  'event:notice.drafted': null,
  'event:notice.expired': null,
  'event:notice.rejected': null,
  // L430's `who` line is `act of D. Rivera · "repair confirmed by facilities"`
  // — a named human ending a live notice with a reason, which is §5.6's grave
  // act `End this notice early` and `notify/lifecycle.py::resolve_notice`.
  // NOT `notice.expired`, whose end is the clock's and carries no act.
  'event:notice.resolved': 'Notice ended', // L430
  'event:notice.stale_escalated': null,
  'event:notice.updated': null,
  'event:notice.withdrawn': null,
  'event:protect.obligation_discharged': null,
  'event:redirect.contact_attempted': null,
  'event:redirect.deflection_sealed': null,
  'event:redirect.handoff_confirmed': null,
  'event:report.dispositioned': null,
  'event:report.media_stored': null,
  // THE ONE ENTRY WHERE HIS HEADLINE AND THE WIRE WORD NAME DIFFERENT NOUNS,
  // said out loud rather than smuggled. L426 reads `Case opened — gas odor,
  // Halvorsen Hall` over `by the intake machine · tripwire matched · held for
  // a human`; the word is about a REPORT arriving. They are the same instant:
  // `intake/intake.py:118-148` INSERTs `spine.cards` and stages
  // `report.received` in ONE transaction, and no `card.opened` literal exists
  // (0002's table has `card.merged`, `card.reopened`, `card.reterminalized`
  // — nothing for the birth). So this is a READING of which word his sentence
  // belongs to, and it is his only candidate. §11-A35 carries it for his eye.
  'event:report.received': 'Case opened', // L426
  'event:report.stale_escalated': null,
  'event:restore.performed': null,
  'event:restore_reach.opened': null,
  'event:restore_reach.resolved': null,
  'event:retention.clock_paused': null,
  'event:retention.clock_resumed': null,
  'event:retention.exit_accounting': null,
  'event:retention.hold_lifted': null,
  'event:retention.hold_placed': null,
  'event:retention.shredded': null,
  'event:route.exception': null,
  'event:route.resolved': null,
  'event:understand.abstained': null,
  'event:understand.pipeline_completed': null,
  'event:understand.pipeline_degraded': null,
  'event:understand.step_completed': null,
  'event:verification.class_selected': null,
  'event:verification.confirmed': null,
  'event:verification.ride_back_sent': null,
  'event:verification.sample_sent': null,
  'event:verification.unobtainable': null,
  'event:workorder.closed': null,
  'event:workorder.conflict_detected': null,
  'event:workorder.drafted': null,
  'event:workorder.linked': null,
  'event:workorder.pushed': null,
  'event:workorder.status_changed': null,
  'event:workorder.sync_degraded': null,

  // ── NOTICE STATE · `spine.notices.state` (0003) → §5.3/§5.4's kicker.
  'notice_state:approved': null,
  'notice_state:dispatching': null,
  'notice_state:draft': null,
  'notice_state:expired': null,
  'notice_state:notice_active': null,
  'notice_state:notice_resolved': null,
  'notice_state:pending_approval': 'awaiting signature', // L295, L339, L465
  'notice_state:rejected': null,
  'notice_state:withdrawn': null,

  // ── URGENCY · `spine.notices.urgency` (0075) → the same kicker, beside
  //    the state. `urgent` and `critical` are DELIBERATELY RAW (below).
  'urgency:elevated': null,
  'urgency:routine': null,

  // ── DELIVERY STATE · `spine.delivery_projections.state` (0006, WIDENED
  //    by 0070 to nine) → §5.7's fate rows. `gateway_accepted` is
  //    DELIBERATELY RAW (below).
  'delivery:carrier_delivered': null,
  'delivery:confirmed_read': null,
  'delivery:dispatched': null,
  // DOCKET — THIS WORD HAS A SECOND DRAWN REGISTER, AND THE AXIS KEY DOES NOT
  // SOLVE IT. L355 is the RAIL's `What did not go` (`they texted STOP —
  // honored ahead of the roster`); L434 is the LEDGER's fates row for the
  // same fate, in different words (`◦ 2 suppressed at mint — endpoints that
  // said STOP`). The axis prefix separates two REGISTRIES; it cannot separate
  // two SURFACES that read the same registry. Only one of the two is built,
  // so one sentence is enough today. **The day §5.7's L433-435 fates block
  // lands, this entry needs a second home keyed by surface, not by axis** —
  // and shipping the rail's words on the ledger would be the quieter wrong.
  'delivery:endpoint_suppressed': 'they texted STOP — honored ahead of the roster', // L355
  'delivery:failed': null,
  'delivery:outcome_ambiguous': null,
  'delivery:queued': null,
  'delivery:sending': null,

  // ── CHANNEL · `spine.delivery_projections.channel` (0006) → the terms
  //    row and the fate rows.
  'channel:email': 'email', // L300, L467
  'channel:in_app': null,
  'channel:push': null,
  'channel:sms': 'SMS', // L300, L393, L467
  'channel:voice': 'voice', // L393

  // ── RESTORE-REACH REASON · `spine.restore_reach_tasks.reason` (0091,
  //    WIDENED by 0094 to three) → the last inch's `why`. HE DREW NONE:
  //    the escalations surface is undrawn (§11-A26).
  'reason:channel_failed': null,
  'reason:endpoint_suppressed': 'their endpoint is suppressed, and they are still owed this '
    + 'notice on another handle — the obligation survives the suppression.',
    // BUILD-AUTHORED §11-A35
  'reason:unreached_timeout': 'the channel window ran out and the machine could not confirm '
    + 'reaching them — the last inch is a human’s to walk.',
    // BUILD-AUTHORED §11-A35
}

/** THE TWO SENTENCES THAT ARE NOT HIS, named so the map's authority claim is
 *  checkable rather than decorative. The last-inch queue is a surface the
 *  candidate never drew (§11-A26), so its two reasons have no drawing to cite
 *  — and DON'T 5 forbids a bare mark on the one surface that exists because a
 *  real person was not reached. They were already live prose in
 *  `Escalations.tsx::why()`; this arc MOVED them rather than re-authoring
 *  them, and marks them. The third reason `channel_failed` (0094) got no
 *  sentence from this build at all: it renders raw and it is §11-A35's
 *  loudest row. */
export const BUILD_AUTHORED: ReadonlySet<string> = new Set([
  'reason:unreached_timeout',
  'reason:endpoint_suppressed',
])

/** The founder's sentence for a wire word, or `null` when he drew none.
 *
 *  `null` is the caller's instruction to render the literal RAW — never a
 *  cue to compose prose at the call site, which is how a lexicon grows a
 *  second home. An unknown key answers `null` for the same reason: the safe
 *  direction for a word nobody has ruled on is the machine's own term. */
export function sentence(key: string): string | null {
  return LEXICON[key] ?? null
}
