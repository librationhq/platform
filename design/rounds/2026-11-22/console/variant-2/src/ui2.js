/* ui2.js — variant 2, the second half of the components: the triage acts on
   the queue's rows (OA-1 to OA-3), the acts that belong to one card (OA-4 to
   OA-11), and the room. Same law as ui.js: SENT verbatim, H placeholders,
   BUILDER'S words only for routine labels, confirmations and errors. */
(function (G) {
  'use strict'
  const U = G.UI
  const { esc, mono, raw, W, H, MARK, SEAL_D16, REG, REGBLOCK, NOWIRE, hold, status, refusal, sessionEnded, unknownOutcome, field, radios, visible, ME } = U

  // ───────────────────────── the queue, as built, with its triage acts ─────────────────────────
  const QUEUE = [
    { card: 'c-aspen-north', base: 'triage_review', assist: 'assist_incomplete', prio: 'standard', overlay: 'none', source: 'member_web', tier: 'unverified', age: '22m',
      words: 'The automatic door at the north entrance of Aspen Hall will not open. I use a wheelchair and cannot get in.' },
    { card: 'c-ridge-shelter', base: 'triage_review', assist: 'classified', prio: 'standard', overlay: 'none', source: 'member_web', tier: 'unverified', age: '14m',
      words: 'The bus shelter on Ridge Road has no light.' },
    { card: 'c-aspen-0917', base: 'routing_exception', assist: 'classified', prio: 'standard', overlay: 'none', source: 'member_web', tier: 'unverified', age: '9m',
      words: 'The automatic door at the north entrance of Aspen Hall will not open. I use a wheelchair and cannot get in.' },
  ]
  function queueRow(r, o) {
    const words = r.withheld ? 'content withheld — elevated shield' : r.words
    return `<div class="card esccard" id="${o.p}"><div class="esc"><div class="esckick">${esc(r.prio)}${r.overlay !== 'none' ? ' · overlay: ' + esc(r.overlay) : ''}</div><div class="escwho" id="${o.p}-who">${esc(r.base)} · ${esc(r.assist)}</div><div class="escwhy">${esc(words)}</div><div class="escmeta">${mono(r.source)} · ${mono(r.age)} · ${mono(r.card)}</div>${o.acts || ''}</div></div>`
  }
  function queue(o) {
    const rows = o.rows || []
    const brief = `<p class="stormbrief" id="${o.p}-brief" tabindex="-1"><span class="needs">${rows.length} card${rows.length === 1 ? '' : 's'} waiting for a person</span>.</p>`
    const regs = o.regs === false ? '' : MARK() + REG(13, 'the queue is locked as a screen and its rows offer no acts; this variant puts the triage acts on the row that waits for them, each behind a lateral door')
    return `<section class="storm" aria-label="The queue — Screen 2, storm" id="${o.p}">${regs}${o.result || ''}${o.calm ? '<p class="esccalm">no cards waiting</p>' : brief + rows.join('')}</section>`
  }
  const door = (p, open, labelHtml, panel) => `<p><button type="button" class="quiet" aria-expanded="${open ? 'true' : 'false'}" aria-controls="${p}-panel" data-disclose="${p}">${labelHtml}</button></p>${open ? `<div id="${p}-panel">${panel}</div>` : `<div id="${p}-panel" hidden></div>`}`

  // OA-1 · ratify
  function ratifyAct(r, st) {
    const p = st.p, v = st.values || {}, ph = st.phase
    if (ph === 'noseat') return `<div class="escact">${W('D-17', ['ratify this card'], 'p', 'class="unsigned"')}</div>`
    if (ph === 'offered') return `<div class="escact">${door(p, false, 'Ratify the claims')}</div>`
    const dis = ph === 'sending'
    let f = field(p, { name: 'issue_class', label: `Issue class ${mono('issue_class')}`, value: v.issue_class, max: 200, disabled: dis })
    f += field(p, { name: 'entity_ref', label: `Place ${mono('entity_ref')}`, value: v.entity_ref, max: 200, monoIn: true, disabled: dis })
    f += field(p, { name: 'urgency', type: 'select', label: `Urgency ${mono('urgency')}`, empty: 'Choose one — none is preset', options: ['routine', 'elevated', 'urgent', 'critical'], value: v.urgency, disabled: dis })
    f += radios(p, 'safety', `${H(33)} (required — nothing is chosen for you)`, [{ v: 'true', label: `Yes ${mono('true')}` }, { v: 'false', label: `No ${mono('false')}` }], v.safety, dis)
    f += REG(14, mono('the machine’s proposed class · place · urgency — not served to this act; nothing here is prefilled from it'))
    if (st.rerat) f += `<p class="terms">${H(34)} ${mono('claim.ratified')} by ${mono('ops-lead')}, ${mono('9m')} ago, from this card’s ledger.</p>`
    f += field(p, { name: 'reason', label: 'Why these claims, in your words', value: v.reason, max: 512, disabled: dis })
    const need = []
    if (!visible(v.issue_class)) need.push('the issue class')
    if (!visible(v.entity_ref)) need.push('the place')
    if (!v.urgency) need.push('the urgency')
    if (!v.safety) need.push('an answer to the safety question')
    if (!visible(v.reason)) need.push('the reason')
    const missing = need.length ? 'still needs ' + need.join(', ') : null
    if (!missing) f += `<p class="terms">Seals ${mono('claim.ratified')} under ${esc(ME.display_name)}. It stays on the record; a later ratification by a named seat would stand beside it, not erase it. Nothing is sent to the reporter by this act.</p>`
    f += hold({ p, whoId: `${o_(st)}-who`, label: 'Hold to ratify these claims', small: `ratified by ${esc(ME.display_name)} · reason required · sealed`,
      cons: 'You become the named owner of the class, the place and the urgency.', wmeta: 'the machine routes next and may still find no seat — this is not a route',
      armed: !missing, missing, holding: ph === 'holding', sending: dis, latchOffer: false })
    if (ph === 'sending') f += status(p, 'Sending the ratification. No reply yet.')
    if (ph === 'refused-state') f += refusal(p, esc('the store refused this act — the card is not in a state where it is lawful. Nothing was written.'))
    return `<div class="escact" data-act-root="${p}" data-act="ratify">${door(p, true, 'Ratify the claims', f)}</div>`
  }
  const o_ = (st) => st.rowP

  // OA-2 · route by hand
  function routeAct(r, st) {
    const p = st.p, v = st.values || {}, ph = st.phase
    if (ph === 'offered') return `<div class="escact">${door(p, false, 'Route by hand')}</div>`
    let f = `<p class="terms">${mono('route.exception')} · an owning desk was reached and no seat in its chain answers the window.</p>`
    f += REG(16, mono('why routing found no seat · the duty seats this card could go to — withheld from this read, not yet on the wire'))
    f += field(p, { name: 'owner_ref', label: `Duty seat ${mono('owner_ref')}`, value: v.owner_ref, max: 200, monoIn: true, after: '<p class="escmeta">A desk, never a person. Typed, as the dispatcher lane types a seat.</p>' })
    if (ph === 'no-seat-answers') f += `<p class="refused" role="status" id="${p}-res" tabindex="-1">Routing by hand names a desk; it does not make anyone present at it. Whether a seat of ${mono(v.owner_ref || 'seat-loop-desk')} answers is not served to this screen. If you know it has nobody, name another desk.</p>`
    f += field(p, { name: 'reason', label: 'Why this desk, in your words', value: v.reason, max: 512 })
    const missing = !visible(v.owner_ref) ? (visible(v.reason) ? 'type the duty seat' : 'type the duty seat and the reason') : !visible(v.reason) ? 'type the reason' : null
    if (!missing) f += REGBLOCK(8, 'what her page says once the card is routed, slots filled by the route', `<div class="well herpage"><p>${W('S-48', [raw(mono('{place}')), raw(mono('{owner role}'))])}</p></div>`)
    f += hold({ p, whoId: `${st.rowP}-who`, label: 'Hold to route by hand', small: `routed by ${esc(ME.display_name)} · reason required · sealed`, cons: 'This overrides the routing graph by your word.', wmeta: 'route.manual · the override is recorded with its reason',
      armed: !missing, missing, holding: ph === 'holding' })
    if (ph === 'refused-state') f += refusal(p, esc('the store refused this act — the card is not in a state where it is lawful. Nothing was written.'))
    return `<div class="escact" data-act-root="${p}" data-act="route">${door(p, true, 'Route by hand', f)}</div>`
  }

  // OA-3 · not the campus's
  function notCampusAct(r, st) {
    const p = st.p, v = st.values || {}, ph = st.phase
    if (ph === 'offered') return `<div class="escact">${door(p, false, H(35))}</div>`
    let f = field(p, { name: 'reason', label: H(37), value: v.reason, max: 512 })
    const missing = visible(v.reason) ? null : 'type the reason'
    if (!missing) f += REGBLOCK(8, 'what her page will say, quoted as she reads it; your typed reason never appears there', `<div class="well herpage"><p>${W('S-47')}</p><p>${W('D-12')}${SEAL_D16()}</p></div>`)
    f += hold({ p, whoId: `${st.rowP}-who`, label: `Hold to ${H(35)}`, small: `decided by ${esc(ME.display_name)} · reason required · sealed`, cons: H(36), wmeta: `${mono('report.dispositioned · not_campus')} · can be reopened for correction`,
      armed: !missing, missing, holding: ph === 'holding' })
    if (ph === 'refused-hold-live') f += refusal(p, 'Refused. An open escalation holds this card: the clock noticed silence, and its task must be answered before the card can close. Its act is in the holds on this card.')
    return `<div class="escact" data-act-root="${p}" data-act="notcampus">${door(p, true, H(35), f)}</div>`
  }

  // ───────────────────────── the case-room's notice: OA-4 and OA-5 ─────────────────────────
  const BODY = 'Water service to Cadwell Commons is interrupted while a main is repaired. Kitchens close at 21:00 tonight; breakfast moves to Hargrove Hall. Updates follow here. — Meridian Ridge Facilities'
  const LINE = 'Fill bottles at the Hargrove Hall taps before 21:00.'
  function signPanel(st) {
    // where the instruction line stands: with the draft well (S-68), above the terms
    const p = st.p, ph = st.phase, v = st.values || {}
    const state = st.signed ? 'S-34' : 'S-37'
    const inBody = st.saved && st.inBody
    const body = inBody ? BODY.replace(' Updates follow here.', ' ' + st.saved + ' Updates follow here.') : BODY
    let html = `<div class="kicker notekick attn">${W(state)} · urgent</div>${W('S-42', [], 'h4')}<div class="well draftwell" id="${p}-well">“${esc(body)}”</div>`
    let line = ''
    if (ph === 'noseat') line = W('D-17', ['save the instruction line'], 'p', 'class="unsigned"')
    else if (st.signed) line = `<p class="terms">${H(40)}</p>`
    else {
      const inv = /^refused-(blank|person-data|unwordable)$/.test(ph) ? `${p}-res` : null
      line = `<label class="reasonlabel" for="${p}-line">${H(38)} (optional · one line · up to 512 characters)</label><input class="reasonin" id="${p}-line" data-field="line" maxlength="512" autocomplete="off" value="${esc(v.line || '')}"${inv ? ` aria-invalid="true" aria-describedby="${inv}"` : ''}${ph === 'saving' ? ' disabled' : ''}>`
      line += `<p class="terms">${H(40)}</p>`
      line += `<p class="actrow"><button type="button" class="quiet" data-saveline="${p}"${ph === 'saving' ? ' aria-disabled="true"' : ''}>${ph === 'saving' ? 'Saving the line…' : 'Save the line'}</button>${st.saved ? ` <button type="button" class="ghost" data-clearline="${p}">Clear the saved line</button>` : ''}</p>`
      if (ph === 'typed-unsaved') line += `<p class="escmeta">Typed, not saved. The well above still shows the words as saved.</p>`
      if (ph === 'saving') line += status(p, 'Saving the line. No reply yet; the well shows the words as last saved.')
      if (ph === 'saved-in-body') line += status(p, `Line saved by ${mono('dean-rivera')}. The well shows it in the body, exactly as it will be sent.`)
      if (ph === 'saved-not-in-body') line += `${status(p, `Line saved by ${mono('dean-rivera')}, and it is not in the body above.`)}<p class="terms">${H(39)} ${mono('notice-templates/v1')}</p>`
      if (ph === 'cleared') line += status(p, 'Line cleared. The well reads as it did before any line.')
      if (ph === 'refused-blank') line += refusal(p, 'A line with nothing visible in it would be signed for and read by nobody, so it was not saved. Type the line, or clear it to have none.')
      if (ph === 'refused-person-data') line += refusal(p, esc("non-fictional person-data (phone) in the operator's typed line of a member-facing notice; this is a fictional-only system (@example.edu / 555-01xx only) and a real person's contact details must never be sent to a campus as campus news"))
      if (ph === 'refused-signed') line += refusal(p, 'The notice was signed while you typed, so its words can no longer change. The line was not saved; the signed words are in the well above.')
      if (ph === 'refused-unwordable') line += refusal(p, 'With this line in it, the notice’s words no longer render, so nothing was written. Your line is still in the field.')
      if (ph === 'flat-miss') line += refusal(p, esc('no notice record is readable for that card from this seat — it may not exist, may belong to another campus, or may carry no notice yet. This refusal does not say which, deliberately.'))
      if (ph === 'session-ended') line += sessionEnded(p)
      if (ph === 'unknown') line += unknownOutcome(p, 'The line', 'Read the notice again')
    }
    html += REGBLOCK(19, 'the instruction line stands with the draft well, saving it is a plain act with no hold (it is not a send), and the sign act below signs it', `<p class="escmeta">The law of this act, as the route quotes it: ${W('S-68')}</p>` + line)
    html += `<p class="terms"><b>143</b> people in the bound audience · no expiry set yet</p>${W('S-44', [], 'p', 'class="termsmeta"')}`
    if (!st.signed && ph !== 'noseat') {
      html += `<label class="reasonlabel" for="${p}-why">${W('S-43')}</label><input id="${p}-why" class="reasonin" data-field="why" autocomplete="off" value="${esc(v.why || '')}">`
      const lineOpen = ph === 'saving' || ph === 'unknown' || ph === 'session-ended'
      html += hold({ p: p + '-sign', label: 'Hold to sign', small: `signs ${esc(ME.display_name)} · reason required · sealed`, cons: '143 phones will ring.', wmeta: 'a to-be-reached count — the audience this signature binds, never a delivery',
        armed: visible(v.why) && !lineOpen, missing: lineOpen ? 'the instruction line’s save has no answer yet, so what would be signed is not known; the notice is read again first' : 'type why this notice' })
    }
    return `<div class="card casenote theact" id="${p}" data-act-root="${p}">${MARK()}${html}</div>`
  }

  // a folded grave act (the drawn grave stack's shape, L404-413)
  const fold = (p, open, summaryHtml, inner) => `<details class="card esccard" id="${p}-fold" data-act-root="${p}"${open ? ' open' : ''}><summary>${summaryHtml}</summary><div class="escact">${inner}</div></details>`

  function withdrawAct(st) {
    const p = st.p, ph = st.phase, v = st.values || {}
    let f = field(p, { name: 'reason', label: 'Why withdraw it, in your words', value: v.reason, max: 2000 })
    f += `<p class="terms"><b>143</b> people would have been reached · ${mono('recipient_count')} from the notice read · signed by ${mono('dean-rivera')} ${mono('6m')} ago</p>`
    const missing = visible(v.reason) ? null : 'type the reason'
    f += hold({ p, label: 'Hold to withdraw this notice', small: `withdrawn by ${esc(ME.display_name)} · reason required · sealed`, cons: H(41), wmeta: 'notice.withdrawn · it cannot be sent afterwards · not a correction', armed: !missing, missing, holding: ph === 'holding' })
    if (ph === 'refused-already-flew') f += refusal(p, `Not withdrawn. The notice left ${W('S-34')} before the hold landed, so it was sent. The re-read shows it as ${mono('going out now')}.`)
    return fold(p, ph !== 'folded', '▸ Withdraw this notice before it is sent', f)
  }

  // ───────────────────────── the holds lane: what still holds this card open ─────────────────────────
  function holdsLane(o) {
    return `<section class="holds" aria-labelledby="${o.p}-name" id="${o.p}"><h3 id="${o.p}-name" tabindex="-1">What holds this card open · ${mono(o.card)}</h3>${MARK()}${REG(2, 'the acts this card still owes stand as rows here, beside the holds the read already serves, each with its own ceremony')}${o.result || ''}${o.rows.join('')}</section>`
  }
  const holdRow = (p, kickHtml, whoHtml, whyHtml, metaHtml, act, loud) => `<div class="card esccard" id="${p}" tabindex="-1"><div class="esc${loud ? ' high' : ''}"><div class="esckick">${kickHtml}</div><div class="escwho" id="${p}-who">${whoHtml}</div>${whyHtml ? `<div class="escwhy">${whyHtml}</div>` : ''}<div class="escmeta">${metaHtml}</div>${act || ''}</div></div>`

  // OA-8 · the question to the reporter
  const ASK_WORDS = () => REGBLOCK(8, 'what she will receive if this is approved: his seated words, the place filled at approval (the rendered words are not served before it)',
    `<div class="well herpage"><p>${W('S-53', [raw(mono('{place}'))])}</p><p>${W('S-54', [raw(mono('{place}'))])}</p><p>${W('S-55')}</p><p>${W('S-56')}</p></div>`)
  function rideBackRow(st) {
    const p = st.p, ph = st.phase, v = st.values || {}
    const STATES = {
      'ask-approved-unsent': ['approved', `${mono('unsent_until')} ${mono('02:40')} · nobody has been asked yet`],
      'ask-sent-window-open': ['sent', `sent ${mono('3h')} ago · ${mono('window_ends_at')} ${mono('23:10')} · ${W('S-10')}`],
      'answered-yes': ['answered · answer: yes', `${mono('answer: yes')}`],
      'answered-no': ['answered · answer: no', `${mono('answer: no')} · the work reopens (ruling 134)`],
      'answered-cant-tell': ['answered · answer: cant_tell', `${mono('answer: cant_tell')} · nothing is sealed; the window runs on to ${mono('23:10')}`],
      'lapsed': ['lapsed', `the window ended unanswered · a new ask is refused with ${mono('lapsed')}; attesting is refused too`],
      'second-no-escalated': ['answered · answer: no · escalation open', `a second ${mono('no')} · an escalation waits for a named human`],
    }
    if (STATES[ph]) {
      const [stw, meta] = STATES[ph]
      return holdRow(p, H(48, mono(stw)), `ride_back ${esc('ask-3307')} · ${esc('c-aspen-north')}`, '', meta, '', ph === 'second-no-escalated')
    }
    if (ph === 'not-askable') {
      const terms = ['not_fictional', 'not_work_done', 'number_unmatched', 'lapsed', 'ride_back_negatives']
      return holdRow(p, H(47, mono('number_unmatched')), 'ride_back · c-aspen-north', `${W('S-70')}. This reporter cannot be asked on this card:`, `${REGBLOCK(15, 'the five terms the store refuses an ask with, each his to word', `<ul>${terms.map((t) => `<li>${H(47, mono(t))}</li>`).join('')}</ul>`)}`, `<p class="escmeta">No ask can be approved. Attesting below is the floor.</p>`)
    }
    if (ph === 'done') return holdRow(p, H(48, mono('approved')), 'ride_back ask-3307 · c-aspen-north', '', `approved by ${mono('dean-rivera')} · ${mono('approval apv-5520')}`, status(p, `Approved by ${mono('dean-rivera')}. Approved is not sent: the worker sends it, and sent is not answered.`))
    // no-ask-askable, rest, ready, refused-open-ask
    let act = ''
    if (ph === 'no-ask-askable') act = `<div class="escact">${door(p, false, H(45, mono('act')))}</div>`
    else {
      let f = field(p, { name: 'reason', label: H(45, mono('reason question')), value: v.reason, max: 2000 })
      const missing = visible(v.reason) ? null : 'type the reason'
      f += ASK_WORDS()
      f += hold({ p, whoId: `${p}-who`, label: `Hold to ${H(45, mono('hold'))}`, small: `approved by ${esc(ME.display_name)} · reason required · sealed`, cons: H(46), wmeta: 'the words shown are the words sent · approved is not sent, and sent is not answered', armed: !missing, missing })
      if (ph === 'refused-open-ask') f += refusal(p, 'Refused: an ask is already open on this card, so a second one was not approved. The open ask is the row above.')
      act = `<div class="escact" data-act-root="${p}" data-act="rideback">${door(p, true, H(45, mono('act')), f)}</div>`
    }
    return holdRow(p, `${W('S-70')}`, 'ride_back · c-aspen-north · no ask yet', '', `the card is at ${mono('work_done')} · the reporter can be asked`, act)
  }

  // OA-7 · attest that the fix held (the floor)
  const CODES = ['no_affected_person_identified', 'affected_people_unreachable', 'contact_would_create_safety_or_privacy_risk', 'effect_requires_instrumented_or_regulated_test', 'pre_service_no_person_yet', 'reporter_declined_and_no_sample_population']
  function attestRow(st) {
    const p = st.p, ph = st.phase, v = st.values || {}
    if (ph === 'done') return holdRow(p, mono('verified_resolved'), 'c-aspen-north', '', `attested by ${mono('dean-rivera')}`, status(p, `Attested. The card reads ${mono('resolve: verified_resolved')}.`) + REGBLOCK(8, 'what her page now says', `<div class="well herpage"><p>${W('S-50', [raw(mono('{place}'))])}</p></div>`))
    let f = REGBLOCK(16, 'the six lawful reasons come from the store’s own check; no read serves them or their names', NOWIRE(radios(p, 'code', `${mono('reason_code')} (required — nothing is chosen for you)`, CODES.map((c) => ({ v: c, label: H(44, mono(c)) })), v.code), 'div'))
    f += field(p, { name: 'evidence', label: 'What was tested, how, and what was observed', value: v.evidence, max: 2000 })
    if (ph === 'weakening') {
      f += `<p class="terms">${H(42)}</p>`
      f += field(p, { name: 'override', label: `Override reason ${mono('override_reason')}`, value: v.override, max: 2000 })
    } else f += REG(16, mono('whether this card needs an override reason · not served before the act — the store says so if it does'))
    const need = []
    if (!v.code) need.push('a reason code')
    if (!visible(v.evidence)) need.push('the evidence')
    if (ph === 'weakening' && !visible(v.override)) need.push('the override reason')
    const missing = need.length ? 'still needs ' + need.join(', ') : null
    if (!missing) f += REGBLOCK(8, 'what her page will say', `<div class="well herpage"><p>${W('S-50', [raw(mono('{place}'))])}</p></div>`)
    f += hold({ p, whoId: `${p}-who`, label: 'Hold to attest that the fix held', small: `attested by ${esc(ME.display_name)} · reason required · sealed`, cons: H(43), wmeta: 'verification.confirmed on an operator’s word · the floor, never the default where a person can be asked', armed: !missing, missing })
    if (ph === 'refused-ask-stands') f += refusal(p, 'Refused: the reporter can still be asked, or her ask is still open, so this card cannot be attested on your word. The question to the reporter is the row above.')
    if (ph === 'refused-not-work-done') f += refusal(p, `Refused: the card moved and is no longer at work done. The re-read shows it at ${mono('reopened_for_correction')}.`)
    const act = `<div class="escact" data-act-root="${p}" data-act="attest">${door(p, ph !== 'offered', 'Attest that the fix held', f)}</div>`
    return holdRow(p, mono('verification · the floor'), 'c-aspen-north · at work_done', 'When nobody affected can be asked, a named operator may attest.', `${mono('resolve: work_done')}`, act)
  }

  // OA-11 · the apology and its clock
  function apologyRow(st) {
    const p = st.p, ph = st.phase, v = st.values || {}
    const reasonWord = mono('reason: awaiting_confession')
    const line = `${W('S-60')} ${reasonWord}`
    if (ph === 'waiting-fold') return holdRow(p, mono('correction staged'), 'correction cx-0610 · c-aspen-route', `${H(51)}`, `staged by ${mono('ops-lead')} ${mono('1m')} ago · it cannot be authorized until the next beat folds it`, '')
    const names = (after) => REGBLOCK(26, 'two names: the apology goes out under the correction’s human; this seat sets only how long it stands',
      `<p class="terms">${H(55)}</p><div class="kv"><span class="k">Correction, and the apology’s approver</span><span class="v mono">ops-lead</span></div><div class="kv"><span class="k">${after ? 'End time set by' : 'End time to be set by'}</span><span class="v mono">dean-rivera</span></div>`)
    const meta = `${mono('people: 2')} · ${mono('correction_event_id e-7c19')} · ${mono('notice n-aspen-0388')}`
    if (ph === 'done') return holdRow(p, W('S-34'), 'apology n-aspen-0411 · c-aspen-route', line, meta, status(p, `Authorized. Notice ${mono('n-aspen-0411')} is ${mono('approved')}: approved is not sent.`) + names(true))
    let f = names(false)
    f += field(p, { name: 'expiry', type: 'datetime-local', label: `${H(54)} · campus time`, value: v.expiry, invalid: ph === 'refused-expiry-past' ? `${p}-res` : null })
    f += `<p class="terms"><b>2</b> people named as harmed in the correction · ${H(56)}</p>`
    f += REG(16, mono('the apology’s words · made by this act, not readable before it'))
    const missing = v.expiry ? null : 'set the end time; it has no default'
    f += hold({ p, whoId: `${p}-who`, label: `Hold to ${H(53)}`, small: `authorized by ${esc(ME.display_name)} · end time required · sealed`, cons: H(56), wmeta: 'a notice in state approved · the approver is the correction’s human, not this seat', armed: !missing, missing })
    if (ph === 'refused-already-confessed') f += refusal(p, 'This correction already has its apology, so nothing new was authorized.')
    if (ph === 'refused-freeze') f += refusal(p, 'Sends are frozen on this campus, so the apology was not authorized. The rail’s Sends row says who froze them and why.')
    if (ph === 'refused-card-closed') f += refusal(p, 'Refused: this case is closed. Reopen it for correction first, in the folded acts at the foot of the case-room, then authorize the apology.')
    if (ph === 'refused-expiry-past') f += refusal(p, 'That end time has already passed. An apology’s end time is in the future; choose a later time.')
    const act = `<div class="escact" data-act-root="${p}" data-act="apology">${door(p, ph !== 'offered', `${H(53)}`, f)}</div>`
    return holdRow(p, mono('correction_holds'), 'correction cx-0610 · c-aspen-route', `${line}${REG(15, 'which of S-60, S-61 and S-62 goes with which reason is read from ruling 267’s renders at the landing; this frame shows S-60 beside the raw reason')}`, meta, act)
  }

  // OA-6 · close a work order (where it already is: the late-disposition facts)
  function workOrder(st) {
    const p = st.p, ph = st.phase, v = st.values || {}
    let act = ''
    if (ph === 'absent') act = ''
    else if (ph === 'done') act = status(p, `Closed: ${mono('wo-8812')} · cause ${mono(v.cause || 'done')} · closed by ${mono('dean-rivera')}.`)
    else {
      let f = radios(p, 'cause', `${mono('cause')} (required — nothing is chosen for you)`, [{ v: 'done', label: mono('done') }, { v: 'released', label: mono('released') }, { v: 'cancelled', label: mono('cancelled') }], v.cause)
      f += REG(15, 'the three causes are wire words outside the lexicon; shown raw')
      f += field(p, { name: 'note', label: `Note ${mono('note')}`, value: v.note, max: 2000, required: false })
      let cons = 'Choose a cause to see what it does.'
      if (v.cause === 'done') { cons = 'The case moves to work done. Nothing is verified by this.'; f += REGBLOCK(8, 'what her page will say', `<div class="well herpage"><p>${W('S-49', [raw(mono('{place}'))])}</p></div>`) }
      if (v.cause === 'released' || v.cause === 'cancelled') cons = 'The card’s lease is released. The case does not move.'
      const missing = v.cause ? null : 'choose a cause'
      f += hold({ p, label: 'Hold to close this work order', small: `closed by ${esc(ME.display_name)} · sealed`, cons, wmeta: 'workorder.closed · a local close · local closure is not a vendor receipt', armed: !missing, missing })
      if (ph === 'refused-already-closed') f += refusal(p, `Refused: this work order is already closed. The re-read shows ${mono('wo-8812 · closed')}.`)
      act = `<div class="escact" data-act-root="${p}" data-act="wo">${f}</div>`
    }
    const state = ph === 'absent' || ph === 'done' ? 'closed' : 'linked'
    return `<section class="holds" aria-label="Late disposition facts" id="${p}-sec"><div class="card esccard">${ph === 'absent' ? '' : MARK()}<h3>Work-order history</h3><ul><li><span class="mono">wo-8812 · ${state}</span> · created <span class="mono">2d</span> ago. Local close causes: <span class="mono">${ph === 'absent' ? 'done' : 'not recorded'}</span>. Foreign cancellation is unknown; local closure is not a vendor receipt.</li></ul>${act}</div></section>`
  }

  // OA-9 · reopen and OA-10 · the correction: the grave stack at the case-room's foot
  function reopenAct(st) {
    const p = st.p, ph = st.phase, v = st.values || {}
    if (ph === 'done') return fold(p, true, '▸ Reopen this closed case for correction', status(p, `Reopened. ${mono('c-cedar-stair')} is ${mono('reopened_for_correction')}. Nothing is corrected yet; the correction is the next act.`))
    let f = field(p, { name: 'reason', label: 'What was found after it closed, in your words', value: v.reason, max: 2000 })
    const missing = visible(v.reason) ? null : 'type what was found'
    if (!missing) f += REGBLOCK(8, 'what her page will say', `<div class="well herpage"><p>${W('D-13')}${SEAL_D16()}</p></div>`)
    f += hold({ p, label: 'Hold to reopen for correction', small: `reopened by ${esc(ME.display_name)} · reason required · sealed`, cons: 'The closed case opens again under your name. Nothing is corrected by this alone.', wmeta: `${mono('card.reopened')} · the first step, not the correction`, armed: !missing, missing })
    if (ph === 'refused-state') f += refusal(p, `Refused by the store: the card is not closed now. The re-read shows ${mono('base: reopened_for_correction')}.`)
    return fold(p, true, '▸ Reopen this closed case for correction', f)
  }
  const EVENTS = [['e-7b02', 'notice.dispatched'], ['e-7a95', 'notice.approved'], ['e-7a40', 'claim.ratified']]
  function correctionAct(st) {
    const p = st.p, ph = st.phase, v = st.values || {}
    const summary = W('S-06')
    if (ph === 'folded-shut') return fold(p, false, summary, '')
    if (ph === 'noseat') return fold(p, true, summary, W('D-17', ['issue a correction'], 'p', 'class="unsigned"'))
    if (ph === 'done-staged' || ph === 'second') {
      const s = ph === 'second'
        ? `${status(p, `You staged a correction ${mono('1m')} ago (${mono('staged: true · harm_correction: true · issued_by dean-rivera')}). Staging another is a second correction, not a retry; it starts empty.`)}<p><button type="button" class="quiet" data-disclose="${p}-again" aria-expanded="false" aria-controls="${p}-again-panel">Draft another correction</button></p><div id="${p}-again-panel" hidden></div>`
        : status(p, `Staged: ${mono('staged: true · harm_correction: true · issued_by dean-rivera')}. It is not sealed yet.`)
      return fold(p, true, summary, `${s}<p class="terms">${H(51)}</p><p class="escmeta">The ledger shows it once the next beat folds it, under the headline ${W('S-39')}.</p>`)
    }
    const dis = ph === 'sending'
    let f = REGBLOCK(11, 'his drawn sentence, kept where he drew it; the built act names the harmed people and sends nothing through a live STOP', W('S-07', [], 'p', 'class="terms"'))
    f += REGBLOCK(10, 'the drawn commit is the quiet “Draft correction”; the round decided every grave act keeps the hold. This reading keeps both: the quiet button opens the draft, the hold commits it. No chooser for the corrected event is drawn; this one lists the card’s ledger entries',
      field(p, { name: 'event', type: 'select', label: `The event this corrects ${mono('corrects_event_id')}`, options: EVENTS.map(([id, w]) => `${id} · ${w}`), value: v.event, disabled: dis }) +
      field(p, { name: 'notice', type: 'select', label: `The notice it concerns ${mono('corrects_notice_id')}`, options: ['n-aspen-0388'], value: v.notice, required: false, disabled: dis }))
    f += field(p, { name: 'harmed', label: H(49), value: v.harmed, monoIn: true, disabled: dis, required: false, invalid: ph === 'refused-list' ? `${p}-res` : null, after: '<p class="escmeta">Member refs, separated by spaces. The machine never proposes them.</p>' })
    const refs = (v.harmed || '').split(/\s+/).filter(Boolean)
    const bad = refs.filter((r) => !/^[\x21-\x7e]{1,64}$/.test(r))
    if (refs.length) f += `<p class="terms">${mono('harm_correction: true')} · ${mono(`harmed_recipients: ${refs.length}`)}</p>`
    else f += `<p class="terms">${mono('harm_correction: false')} · a routine correction: nobody is named as harmed.</p>`
    f += REGBLOCK(12, 'his drawn placeholder is used as the visible label, so the field is not labelled by a placeholder alone',
      `<label class="reasonlabel" for="${p}-reason">${W('S-08')}</label><input class="reasonin" id="${p}-reason" data-field="reason" value="${esc(v.reason || '')}" autocomplete="off" maxlength="2000"${dis ? ' disabled' : ''}>`)
    const need = []
    if (!v.event) need.push('the event it corrects')
    if (!visible(v.reason)) need.push('what changed')
    if (bad.length) need.push('a member ref of the right shape')
    const missing = need.length ? 'still needs ' + need.join(', ') : null
    const drafted = ph !== 'rest' && ph !== 'harmed-named' && ph !== 'nobody-harmed'
    f += `<p><button type="button" class="quiet" data-draft="${p}" aria-expanded="${drafted ? 'true' : 'false'}">${W('S-09')}</button></p>`
    if (drafted && ph !== 'unknown') {
      f += hold({ p, label: H(52, mono('hold label')), small: H(52, mono('accountability line')), cons: refs.length ? `${mono(`${refs.length} named`)} ${H(50)}` : `${mono('0 named')} ${H(50)}`, wmeta: 'correction.staged · folded into the chain on the next beat',
        armed: !missing, missing, holding: ph === 'holding', sending: dis })
    }
    if (ph === 'sending') f += status(p, 'Sending the correction. No reply yet.')
    if (ph === 'refused-list') f += refusal(p, 'the correction was refused (422)')
    if (ph === 'flat-miss') f += refusal(p, esc('no sealed correction is readable for that id on that card from this seat — it may not exist, may belong to another campus, may not be a correction, or may still be staged and unfolded. This refusal does not say which, deliberately.'))
    if (ph === 'session-ended') f += sessionEnded(p)
    if (ph === 'unknown') f += unknownOutcome(p, 'The correction', 'Read this card again')
    return fold(p, true, summary, f)
  }

  const rail = (extra) => `<aside class="rail" aria-label="This seat"><div class="card railcard"><h4>This seat</h4><div class="kv"><span class="k">Sends</span><span class="v seal">open</span></div><div class="kv"><span class="k">Last beat</span><span class="v mono">1m ago</span></div></div>${extra || ''}</aside>`
  const quarantineCalm = (p) => `<section class="quarantine" aria-label="Destroyed — what the machine could not process" id="${p}"><p class="esccalm">The machine has destroyed nothing that is still unreconciled.</p></section>`
  const dispatchCalm = (p) => `<section class="dispatch" aria-label="Dispatch — pages and assignments" id="${p}"><p class="esccalm">Nothing waits on this lane — every page answered, every assignment acknowledged.</p></section>`
  const room = (inner, extra) => `<div class="room"><div>${inner}</div>${rail(extra)}</div>`
  const ORDER = (s) => REGBLOCK(2, 'the order of the room: emergency handoffs, then the last inch, then the appeals, then the built quarantine, queue and dispatcher lane', `<p class="escmeta" id="${s}-order">A person who may be in danger now comes first; then a person a notice did not reach; then a person waiting for an answer about what already happened; then the work that waits on a judgment. Each lane has a visible name, so a screen reader can move lane to lane by heading.</p>`)
  Object.assign(U, { rail, quarantineCalm, dispatchCalm, room, ORDER })
  U.QUEUE = QUEUE
  Object.assign(U, { queue, queueRow, ratifyAct, routeAct, notCampusAct, signPanel, withdrawAct, holdsLane, holdRow, rideBackRow, attestRow, apologyRow, workOrder, reopenAct, correctionAct, fold, door, BODY, LINE })
})(typeof window !== 'undefined' ? window : globalThis)
