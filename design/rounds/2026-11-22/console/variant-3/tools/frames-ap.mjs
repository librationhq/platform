// frames-ap.mjs — (a) the appeal answer: AP-1 to AP-6.
import {
  W, H, M, DRAFT, D16, REG, NW, SEAT, esc, back, brief, doors, hold, input, select, refused, result, SERVER401,
  signin, AP, READ_ORDER, apRow, apCard, rowState, NEEDS,
} from './parts.mjs'

const F = []
const add = (id, desc, o) => F.push({ id, desc, ...o })

const why = (n) => `${AP[n].id} · held by ${AP[n].held || 'nobody'} · waiting ${AP[n].wait} · composed from the appeals read · a claim until you act`
const focusTop = (n, loud = !!AP[n].overlay) => back + brief(NEEDS.appeal, why(n), { loud })

// ── what she will read: her page's sentences, quoted with her page's mark (R-8) ──
function herPage(kind, { held = true, policy = '', showFor = true } = {}) {
  const now = held ? W('D-01') : W('D-02')
  const blk = (v, inner) => `<div${showFor ? ` data-show-for="${v}"` : ''}>${inner}</div>`
  const ans = (d, outcome) => `<p>${W('D-03', `Answered: ${outcome}.`, 'span').replace(esc(outcome), W(d, outcome))} ${D16}</p>`
  let parts
  if (kind === 'coverage') {
    parts = [
      blk('covered', `${ans('D-04', 'you were covered')}<p>${W('D-08')} ${D16}</p>`),
      blk('should_have_been', `${ans('D-05', 'you should have been covered, and a correction follows')}<p>${W('D-09')} ${D16}</p>`),
      blk('correctly_not_covered', `${ans('D-06', 'you were correctly not covered')}<p>${W('D-10')} ${D16}</p>`),
      blk('record_expired', `${ans('D-07', `the record has expired under ${policy || '⟨the policy typed above⟩'}`)}<p>${W('D-11')} ${D16}</p>`),
    ]
  } else {
    parts = [
      blk('stands', `<p>${NW(H('H-16'))}</p>`),
      blk('wrong', `<p>${NW(H('H-17'))}</p>`),
      blk('expired', `${ans('D-07', `the record has expired under ${policy || '⟨the policy typed above⟩'}`)}<p>${W('D-11')} ${D16}</p>`),
    ]
  }
  return { now: `<p>${now} ${D16}</p>`, parts }
}

/** the answer act. kind: coverage (AP-3, on the wire) or handling (AP-4, decided in substance only) */
function answerAct(n, kind, st = {}) {
  const a = AP[n]
  const id = `ans-${a.id}`
  const opts = kind === 'coverage'
    ? [{ v: 'covered', key: 'H-9', t: 'covered' }, { v: 'should_have_been', key: 'H-10', t: 'should_have_been' }, { v: 'correctly_not_covered', key: 'H-11', t: 'correctly_not_covered' }, { v: 'record_expired', key: 'H-12', t: 'record_expired' }]
    : [{ v: 'stands', key: 'H-13', t: 'stands' }, { v: 'wrong', key: 'H-14', t: 'wrong' }, { v: 'expired', key: 'H-15', t: 'record_expired' }]
  const options = opts.map((o) => ({ v: o.v, key: o.key, t: `${H_(o.key)} ${o.t}` }))
  const expiredV = kind === 'coverage' ? 'record_expired' : 'expired'
  const outSel = select({ id: `${id}-o`, label: kind === 'coverage' ? M('outcome') : M('answer'), need: 'an answer', options, value: st.outcome || '', locked: st.locked })
  const policyShown = st.outcome === expiredV
  const policy = `<div data-show-for="${expiredV}"${policyShown ? '' : ' hidden'}>
${input({ id: `${id}-p`, label: H('H-23'), need: 'the retention policy', value: st.policy || '', locked: st.locked, invalid: st.policyInvalid ? 'result' : null })}
<p class="termsmeta">retention policies · no read lists them — typed here, checked by the store</p></div>`
  const reason = input({ id: `${id}-r`, label: H('H-18'), need: 'a reason', value: st.reason || '', locked: st.locked })
  const pg = herPage(kind, { held: a.held != null, policy: st.policy })
  const partsHtml = pg.parts.map((p) => {
    const v = /data-show-for="([^"]+)"/.exec(p)[1]
    return v === st.outcome ? p : p.replace('<div data-show-for', '<div hidden data-show-for')
  }).join('')
  const preview = REG('R-8', 'her page, quoted to the seat before the hold — no console surface has quoted a member page before',
    `<div class="well draftwell" aria-live="polite"><p class="termsmeta">her page now</p>${pg.now}
<p class="termsmeta">her page after this answer</p>${partsHtml}<p data-show-for="-"${st.outcome ? ' hidden' : ''}>${esc('— no answer chosen yet; her page changes only when one is sealed —')}</p></div>`)
  const missing = [!st.outcome && 'an answer', policyShown && !st.policy && 'the retention policy', !st.reason && 'a reason'].filter(Boolean).join(', ')
  const armed = !missing
  const holdHtml = hold({
    id, label: H('H-24'), small: H('H-25', SEAT.name), b: H('H-21'),
    wmeta: 'writes appeal.answered · staged now, folded into the chain later', armed, missing,
    next: st.next || 'AP-3--sending.html', holding: st.holding, locked: st.locked, note: st.note,
  })
  const latch = st.latch ? REG('R-29', 'for an operator who cannot keep a key or a press down: one press starts the same 900ms ring, and a second, separate press seals; nothing is sent by the first',
    `<p><button type="button" class="quiet" data-latch="${id}" data-confirm="${id}-c" aria-pressed="false" aria-describedby="${id}-ln">Start the hold without keeping a key down</button></p>
<p class="exportnote" id="${id}-ln">The ring fills for 900ms on its own. When it is full, a second button appears beneath this note: pressing it seals the answer. Escape, or pressing this button again, cancels. Nothing is sent by this press.</p>
<p><button type="button" class="fill" id="${id}-c" hidden>${H('H-24')}<small>${esc(SEAT.name)} · second press</small></button></p>`) : ''
  const fields = `${outSel}${policy}${reason}
<p class="escmeta">${H('H-19')}</p>
<p class="escmeta">${H('H-20')}</p>
${preview}
${holdHtml}${latch}${st.after || ''}`
  const body = `<div class="escact" data-act data-state="${st.locked ? 'locked' : 'open'}">${fields}</div>`
  if (kind === 'handling') return REG('R-4', 'the three answers to a contested handling are decided in substance only; the route admits the four coverage outcomes and no other', NW(body, 'div'))
  return body
}
const H_ = (k) => {
  // the placeholder text alone (for <option>, which holds no element)
  return { 'H-9': '[his sentence: the answer "covered", as the answering seat reads it]', 'H-10': '[his sentence: the answer "should have been covered", as the answering seat reads it]', 'H-11': '[his sentence: the answer "correctly not covered", as the answering seat reads it]', 'H-12': '[his sentence: the answer "the record has expired", as the answering seat reads it]', 'H-13': '[his sentence: the answer to a contested handling that the first decision stands]', 'H-14': '[his sentence: the answer to a contested handling that the first decision was wrong and a correction follows]', 'H-15': '[his sentence: the answer to a contested handling that the record has expired]' }[k]
}

const apFocus = (n, actHtml, o = {}) => focusTop(n, o.loud) + apCard(apRow(n, { door: false, act: actHtml, extra: o.extra }), `appeals · ${AP[n].id} · one of 6 in the read`) + (o.below || '') + doors(o.doors)
const REASON2 = 'Tam and she live on the same floor; the lift notice went to the floor list, and she was not on it because her room moved in October.'
const REASON1 = 'The north entrance and its ramp are campus property on the facilities map; the not-campus verdict on C-2207 read the address as the street.'

// ── AP-1 · the appeals card (the read) ─────────────────────────────────────
const laneTop = back + REG('R-2', 'behind its door, the appeals card stands alone; the brief names it only when it holds the first thing',
  `<h1 class="brief" id="lane">${H('H-1')}</h1>`)
const allRows = () => READ_ORDER.map((n) => apRow(n)).join('')
add('AP-1/loading', 'The shell is painted; the lane renders nothing until the read lands.', { html: laneTop })
add('AP-1/calm', 'The read answered with an empty list: one calm sentence, near dark.', { html: laneTop + `<section aria-label="${esc(Htext1())}">${H('H-2', null, 'p', 'class="esccalm"')}${DRAFT}</section>` + doors({ appeals: 0 }) })
function Htext1() { return '[his sentence: the name of the appeals card, as a screen reader announces it]' }
const lane = (inner, count) => `<section aria-labelledby="lane">${apCard(inner, count)}</section>`
add('AP-1/rows', 'Six appeals in the read’s order: the live emergency hold first, then oldest first. Each row opens its one act.', { html: laneTop + lane(allRows(), H('H-3', '6')) + doors() })
add('AP-1/unreadable', 'The read failed: an amber admission, never the calm line.', { focusAfter: 'result', html: laneTop + `<section aria-labelledby="lane">${refused(`<b>the appeals could not be read from this seat</b> — ${W('S-26', 'the read failed (503)')}`)}${DRAFT}</section>` + doors() })
add('AP-1/noseat', 'No operator is signed in: the read answers 401, said in the card’s own words.', { seat: 'out', focusAfter: 'result', html: laneTop + `<section aria-labelledby="lane">${refused('<b>the appeals could not be read from this seat</b> — no operator is signed in — this card holds what members contested, so it answers only to a witnessed seat')}${DRAFT}</section>` + signin() + doors({ out: true }) })
add('AP-1/norecord', 'A 200 whose body is not the contract’s shape.', { focusAfter: 'result', html: laneTop + `<section aria-labelledby="lane">${refused(`<b>the appeals could not be read from this seat</b> — ${W('S-27')}`)}${DRAFT}</section>` + doors() })

// ── AP-2 · one appeal (the row, opened) ────────────────────────────────────
add('AP-2/row-handling-mine', 'A contest of how her report was handled; this seat holds it. The answer act AP-4 stands on it.', {
  html: apFocus(1, answerAct(1, 'handling', { next: 'AP-4--done-wrong.html' }), {
    extra: REG('R-5', 'which seat’s act she contests is not served by the appeals read', NW(`<p class="escmeta">the act she contests: ${M('ops-lead')} · not-campus verdict on ${M('C-2207')}</p>`, 'div')),
  }),
})
add('AP-2/row-coverage-mine', 'The coverage question asked with no object; its card was born by the appeal and holds no report. AP-3 stands on it.', {
  html: apFocus(2, answerAct(2, 'coverage'), { extra: `<p class="termsmeta">card ${M('C-2219')} was opened by this appeal · it holds no report and no notice</p>` }),
})
add('AP-2/row-held-by-other', 'Another seat holds it: no answer act here; taking it over (AP-5) is offered and marked.', {
  html: apFocus(3, REG('R-5', 'taking an appeal over is decided as its own recorded act with a reason; no route records it',
    NW(`<p class="escmeta">${H('H-26')}</p><a class="quiet" href="AP-5--rest.html">Open the take-over</a>`, 'div'))),
})
add('AP-2/row-held-by-nobody', 'Nobody holds it; her page says only that she contested.', {
  html: apFocus(4, REG('R-8', 'her page, quoted to the seat', `<div class="well draftwell"><p class="termsmeta">her page now</p><p>${W('D-02')} ${D16}</p></div>`)
    + REG('R-5', 'taking an appeal nobody holds is its own recorded act; no route records it', NW(`<a class="quiet" href="AP-5--offered.html">Open the take-over</a>`, 'div'))),
})
add('AP-2/row-contested-seat-is-me', 'Her contest is of this seat’s own act, so this seat does not answer, and says why.', {
  html: apFocus(6, REG('R-5', 'the record does not say which seat’s act an appeal contests; the decided rule is shown as it would read',
    NW(`<p class="escmeta">the act she contests: ${M('dean-rivera')} · marked fixed on ${M('C-2195')}</p>${H('H-7', null, 'p', 'class="unsigned"')}`, 'div')), { kick: null }),
})
add('AP-2/row-live-emergency', 'Her words tripped the emergency wire and the hold is live: the row leads, amber; the hold’s acts stay in the card’s holds; the answer still stands.', {
  html: apFocus(5, `<p class="escmeta">the emergency hold on ${M('C-2221')} has its own acts in that card’s holds · <a href="OA-12--row-unowned.html">its handoff, ${M('ep-0412')}</a></p>` + answerAct(5, 'coverage'), { loud: true }),
})
add('AP-2/row-past-clock', 'Past the campus clock the appeal is an open escalation — no clock is served, so the row shows elapsed age only; the decided reading sits inside the mark.', {
  html: apFocus(4, REG('R-6', 'no clock, mark or deadline is served for an appeal; this is what the row would add once one is',
    NW(`<p class="escmeta">${H('H-28')} · ${M('escalation open')}</p>`, 'div'))),
})
add('AP-2/row-long-words', 'Her words run to several lines and name a third person: whole, never cut, never summarised.', {
  html: apFocus(2, `<a class="quiet" href="AP-3--rest.html">Open the act</a>`),
})

// ── AP-3 · answering the coverage question (reference ceremony) ────────────
const ap3 = (st, o = {}) => apFocus(2, answerAct(2, 'coverage', st), o)
add('AP-3/noseat', 'Nobody is signed in: no act, no disabled button; the sign-in is the one offer.', {
  seat: 'out', html: apFocus(2, `<p class="unsigned">Asking is free; acting signs your name. Sign in to ${H('H-31')}</p>`, { below: signin('AP-3--rest.html'), doors: { out: true } }),
})
add('AP-3/rest', 'Signed in; nothing chosen, nothing typed; the hold says what it waits for.', { html: ap3({}) })
add('AP-3/outcome-chosen', 'An answer is chosen and her page for it is shown; the reason is blank, so the hold is unarmed and says so.', { html: ap3({ outcome: 'should_have_been' }) })
add('AP-3/expired-needs-policy', 'record_expired is chosen: a labelled, required policy field appears.', { html: ap3({ outcome: 'record_expired' }) })
add('AP-3/ready', 'Answer and reason present: what is sealed, under whose name, that it cannot be amended, and what she reads — all before the hold. One route for an operator who cannot sustain a press.', { html: ap3({ outcome: 'should_have_been', reason: REASON2, latch: true }) })
add('AP-3/holding', 'Space is held; the ink ring fills over 900ms; nothing is sent until it completes.', { html: ap3({ outcome: 'should_have_been', reason: REASON2, holding: true }) })
add('AP-3/released-early', 'The press ended before 900ms: nothing was sent; the ring is gone; the words remain.', { html: ap3({ outcome: 'should_have_been', reason: REASON2 }) })
add('AP-3/sending', 'The request left; no reply yet; the fields are locked; no spinner.', { focusAfter: 'ans-ap-0c74-m',
  html: ap3({ outcome: 'should_have_been', reason: REASON2, locked: true }),
})
const answered = (outcome, extra = '') => back + brief(NEEDS.room, 'the brief re-read after the answer · first now: ep-0385 · a claim until you act')
  + apCard(result(`The answer was recorded: ${M('appeal_id ap-0c74')} · ${M('outcome ' + outcome)} · ${M('answered_by dean-rivera')}. The appeals read no longer lists it. This screen does not say her page has changed, or that she has been told.`) + extra, `appeals · 5 in the read`) + doors({ appeals: 5 })
add('AP-3/done', 'The route returned the outcome and answered_by; the re-read no longer lists the appeal; focus goes to the result.', { focusAfter: 'result', html: answered('covered') })
add('AP-3/done-should-have-been', 'As done, for should_have_been: the correction is this seat’s next act and has not happened.', {
  focusAfter: 'result', html: answered('should_have_been', `<p class="escmeta">${H('H-22')}</p><a class="quiet" href="OA-9--rest.html">Open the reopen act</a>`),
})
const ap3r = (msg, st = {}, o = {}) => apFocus(2, answerAct(2, 'coverage', { outcome: 'should_have_been', reason: REASON2, ...st, after: msg }), o)
add('AP-3/refused-already-answered', 'The store says this appeal is answered already; the screen says it plainly and names nobody.', { focusAfter: 'result', html: ap3r(refused(H('H-32'))) })
add('AP-3/refused-policy', 'The store knows no policy by that name: its sentence is shown whole; the typed name is kept, tied to the refusal.', {
  focusAfter: 'result', html: ap3r(refused('this campus runs no retention policy by that name, so no record expired under it'), { outcome: 'record_expired', policy: 'retention-90-days', policyInvalid: true }),
})
add('AP-3/refused-list', 'A 422 with a list: the fallback class; the screen had checked the shape before arming.', { focusAfter: 'result', html: ap3r(refused('the answer was refused (422)')) })
add('AP-3/flat-miss', 'A 404: the server’s flat miss, shown whole.', { focusAfter: 'result', html: ap3r(refused('no appeal is readable for that id from this seat — it may not exist or may belong to another campus. This refusal does not say which, deliberately.')) })
add('AP-3/session-ended', 'A 401 mid-act: the server’s sentence; nothing recorded; the typed words kept; the sign-in offered.', {
  seat: 'out', focusAfter: 'result', html: apFocus(2, answerAct(2, 'coverage', { outcome: 'should_have_been', reason: REASON2, locked: true, after: refused(esc(SERVER401)) }), { below: signin('SE-1--signed-in-again.html'), doors: { out: true } }),
})
add('AP-3/outcome-unknown', 'No reply came: the screen claims neither outcome, offers no blind second send, and re-reads.', {
  focusAfter: 'result',
  html: apFocus(2, answerAct(2, 'coverage', { outcome: 'should_have_been', reason: REASON2, locked: true, note: 'No reply came. The fields stay as you left them.',
    after: refused('<b>No reply came, so this screen does not know whether the answer was recorded.</b> It will not send it again blind. Reading the appeals again decides it: if this appeal is still listed, it was not answered; if it is gone, someone answered it.')
      + `<p><button type="button" class="quiet" data-go="AP-3--done.html">Read the appeals again</button></p>` })),
})
add('AP-3/second', 'The same seat presses again after its answer landed: the store refuses; her page keeps the first answer.', { focusAfter: 'result', html: ap3r(refused(H('H-32'))) })

// ── AP-4 · answering a contested handling (inherits AP-3) ──────────────────
const ap4 = (st) => apFocus(1, answerAct(1, 'handling', { next: 'AP-4--done-wrong.html', ...st }))
add('AP-4/rest', 'Three answers, decided in substance, none on the wire: placeholders inside the mark.', { inherits: 'AP-3', html: ap4({}) })
add('AP-4/ready', 'The first decision was wrong, the reason typed: the seat is shown what she will read.', { inherits: 'AP-3', html: ap4({ outcome: 'wrong', reason: REASON1 }) })
const ap4done = (what, extra = '') => back + brief(NEEDS.room, 'the brief re-read after the answer · a claim until you act')
  + apCard(REG('R-4', 'no route answers a contested handling today; the result below is how it would read', NW(result(`The answer was recorded: ${M('appeal_id ap-0c71')} · ${M('answer ' + what)} · ${M('answered_by dean-rivera')}. The appeals read no longer lists it.`), 'div')) + extra, 'appeals · 5 in the read') + doors({ appeals: 5 })
add('AP-4/done-stands', 'Answered: the first decision stands. Nothing further is owed by this seat.', { inherits: 'AP-3', focusAfter: 'result', html: ap4done('stands', '<p class="escmeta">Nothing further is owed by this seat on this appeal.</p>') })
add('AP-4/done-wrong', 'Answered: it was wrong. The correction is owed and has not happened; for a wrong not-campus verdict the card returns to triage and her page then says D-14.', {
  inherits: 'AP-3', focusAfter: 'result',
  html: ap4done('wrong', `<p class="escmeta">${H('H-22')}</p>${REG('R-8', 'her page once the card returns to triage', `<div class="well draftwell"><p>${W('D-14')} ${D16}</p></div>`)}<a class="quiet" href="OA-9--rest.html">Open the reopen act for ${M('C-2207')}</a>`),
})
add('AP-4/done-expired', 'Answered: the record has expired, citing a policy.', { inherits: 'AP-3', focusAfter: 'result', html: ap4done('record_expired', `<p class="escmeta">cites ${M('policy retention-90-days')}</p>`) })

// ── AP-5 · taking over an appeal another seat holds (inherits AP-3) ────────
function takeover(st = {}) {
  const id = 'tko-ap-0c69'
  const missing = st.reason ? '' : 'a reason'
  const body = `<div class="escact" data-act data-state="${st.locked ? 'locked' : 'open'}">
${input({ id: id + '-r', label: H('H-26'), need: 'a reason', value: st.reason || '' })}
<p class="escmeta">held now by ${M('r-okafor')} · her page names no seat today: ${W('D-01')} ${D16}</p>
${hold({ id, label: H('H-26'), small: `taken over by ${SEAT.name} · reason required · recorded`, b: H('H-27'), wmeta: 'writes who holds this appeal · answers nothing', armed: !missing, missing, next: 'AP-5--done.html' })}
${st.after || ''}</div>`
  return REG('R-5', 'taking an appeal over by the taking seat’s own recorded act with a reason is decided; no route records it', NW(body, 'div'))
}
add('AP-5/offered', 'On a row another seat holds: who holds it now is shown, and the take-over is offered.', { inherits: 'AP-3', html: apFocus(3, REG('R-5', 'the take-over is offered as a door to its own act', NW(`<p class="escmeta">${H('H-26')}</p><a class="quiet" href="AP-5--rest.html">Open the take-over</a>`, 'div'))) })
add('AP-5/rest', 'A reason is required before the hold arms.', { inherits: 'AP-3', html: apFocus(3, takeover()) })
add('AP-5/ready', 'Before the hold: what changes for the seat that held it and for her page.', { inherits: 'AP-3', html: apFocus(3, takeover({ reason: 'R. Okafor is off shift at 02:00 and this appeal has waited 5h.' })) })
add('AP-5/done', 'The row shows the new holder and since when (not on the wire).', {
  inherits: 'AP-3', focusAfter: 'result',
  html: apFocus(3, REG('R-5', 'the new holder and since when are not served', NW(result(`Taken over. ${M('ap-0c69')} is held by ${M('dean-rivera')} since ${M('0m')}; ${M('r-okafor')} no longer holds it.`), 'div'))),
})
add('AP-5/refused-contested-seat', 'The taking seat is the one she contests: refused.', { inherits: 'AP-3', focusAfter: 'result', html: apFocus(3, takeover({ reason: 'R. Okafor is off shift.', after: refused(H('H-7')) })) })
add('AP-5/refused-answered-meanwhile', 'The holder answered while this seat typed: the row is gone on re-read.', {
  inherits: 'AP-3', focusAfter: 'result',
  html: back + brief(NEEDS.room, 'the brief re-read · a claim until you act') + apCard(result('This appeal was answered while you were typing. The appeals read no longer lists it, and nothing was taken over.'), 'appeals · 5 in the read') + doors({ appeals: 5 }),
})

// ── AP-6 · the clock on an unanswered appeal ───────────────────────────────
add('AP-6/within', 'Unanswered, inside its clock: elapsed age only; no time left, because no deadline is served.', { html: laneTop + lane(apRow(2, { door: 'AP-3--rest.html' }), H('H-3', '6')) + doors() })
const clockRow = (n, kick, extra) => apRow(n, { loud: true, door: false, kick, extra })
add('AP-6/past-escalated', 'Past its clock, an escalation open, a seat holding it: amber only because the mark here is the decided one, not a served one.', {
  html: laneTop + lane(REG('R-6', 'nothing ages an appeal today; this row is how it would read once a clock and its mark are served', NW(clockRow(2, H('H-28'), `<p class="escmeta">${M('escalation open')} · ${M('on-call paged')}</p>`), 'div')), H('H-3', '6')) + doors(),
})
add('AP-6/past-unheld', 'Past its clock and nobody holds it; her page still says only that she contested.', {
  html: laneTop + lane(REG('R-6', 'the past-clock mark is not served', NW(clockRow(4, H('H-29'), `<div class="well draftwell"><p class="termsmeta">her page now</p><p>${W('D-02')} ${D16}</p></div>`), 'div')), H('H-3', '6')) + doors(),
})
add('AP-6/answered-closes', 'An authorized seat answers: the escalation closes under that seat’s name and the row leaves.', {
  focusAfter: 'result', html: laneTop + lane(REG('R-6', 'the escalation’s close is not served', NW(result(`${M('ap-0c5e')} was answered by ${M('dean-rivera')}. Its escalation closed with the answer, and the row has left the card.`), 'div')), 'appeals · 5 in the read') + doors({ appeals: 5, oldest: '1d' }),
})
add('AP-6/clock-missing', 'The campus has no clock setting: the card shows no clock it does not have.', {
  html: laneTop + lane(`<p class="termsmeta">appeal clock · not set for this campus — no deadline is served, so none is shown</p>` + apRow(4), H('H-3', '6')) + doors(),
})

export default F
