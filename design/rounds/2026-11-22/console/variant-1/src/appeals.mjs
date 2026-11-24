// (a) The appeal answer — the card (AP-1, AP-2, AP-6) and the room (AP-3, AP-4, AP-5).
import { frame, page, mast, R30, SERVER_401 } from './common.mjs'
import {
  APPEALS, ORDER, appealRow, appealsCard, herWords, R3, R22, room, entry, entries, ledger, actOf, bySys, grave,
  signin, actcard, herPage, R8, esc, W, H, MARK, mono, reg, nowire, SEAT, hold, field, choices, refused,
} from './parts.mjs'

const surface = (fid, inner, o = {}) => `<div class="surface">${mast(fid, o)}${inner}</div>`
const id = (inv) => inv.replace('/', '--').replace(/[^\w-]/g, '-')

// ═════════════════════════ appeals.html · the card ══════════════════════════
export function appealsPage() {
  const F = []
  const AP1 = (st, title, why, body, o = {}) => F.push(frame({ inv: `AP-1/${st}`, title, why, body, ...o }))
  const AP2 = (st, title, why, body, o = {}) => F.push(frame({ inv: `AP-2/${st}`, title, why, body, ...o }))
  const AP6 = (st, title, why, body, o = {}) => F.push(frame({ inv: `AP-6/${st}`, title, why, body, ...o }))

  // AP-1 · the read
  AP1('loading', 'The appeals card, before its read lands', 'The shell is painted and the lane renders nothing: loading is nothing (his ruling of 29 August). No spinner, no skeleton.',
    surface('ap1l', `<section class="appeals" aria-label="Appeals card, not yet read"></section>`))
  AP1('calm', 'No appeal is open on this campus', 'The read answered with an empty list. One sentence, near dark; no card, no zero.',
    surface('ap1c', `<section class="appeals" aria-labelledby="ap1c-apname">${H(1, { tag: 'p', cls: 'lanename', attrs: 'id="ap1c-apname"' })}${H(2, { tag: 'p', cls: 'esccalm' })}${MARK()}</section>`))
  AP1('rows', 'Six appeals, in the read’s order', 'One card, a count line with its basis, rows as the read orders them: the live emergency hold first, then oldest first. Each row says what is owed and opens the case’s room; no answer is taken on a row.',
    surface('ap1r', appealsCard('ap1r', { r3: true }) + R22() + reg('R-28', 'the DRAFT mark wears the ledger’s quiet-note face, as text, once per new card and once per changed row; every new card and act panel in this variant carries it once.')))
  AP1('unreadable', 'The appeals could not be read', 'The read failed (a 503 here). An amber admission, never the calm line.',
    surface('ap1u', `<section class="appeals" aria-labelledby="ap1u-apname">${H(1, { tag: 'p', cls: 'lanename', attrs: 'id="ap1u-apname"' })}<p class="escrefused" role="status"><b>the appeals could not be read from this seat</b> — ${W('S-26', { fill: { 'r.status': '503' } })}</p>${MARK()}</section>`))
  AP1('noseat', 'Nobody is signed in', 'The read answered 401. The admission names what to do; it never shows the calm line.',
    surface('ap1n', `<section class="appeals" aria-labelledby="ap1n-apname">${H(1, { tag: 'p', cls: 'lanename', attrs: 'id="ap1n-apname"' })}<p class="escrefused" role="status"><b>the appeals could not be read from this seat</b> — no operator is signed in — the appeals read answers only to a witnessed seat</p>${MARK()}</section>`, { seat: false }))
  AP1('norecord', 'The read answered in no known shape', 'A 200 whose body is not the contract’s shape. Admitted in amber, never rendered as calm.',
    surface('ap1o', `<section class="appeals" aria-labelledby="ap1o-apname">${H(1, { tag: 'p', cls: 'lanename', attrs: 'id="ap1o-apname"' })}<p class="escrefused" role="status"><b>the appeals could not be read from this seat</b> — ${W('S-27')}</p>${MARK()}</section>`))

  // AP-2 · one row
  const one = (fid, k, opt = {}) => appealsCard(fid, { inner: `<div class="card esccard"><div class="escwhat">6 · ${H(3)}</div>${appealRow(fid, k, opt)}${MARK()}</div>` })
  AP2('row-handling-mine', 'A contest of how her report was handled, held by this seat', 'concerns.report_id is present and held_by is this seat. The answer (AP-4) is taken in the room this row opens. Shown alone; the card’s other rows are in AP-1/rows.',
    surface('ap2a', one('ap2a', 'a1')))
  AP2('row-coverage-mine', 'The coverage question, held by this seat', 'concerns.uncovered_claim is present: her words, where and when. Its card was born by the appeal and holds no report, so the room it opens is thin, and says so.',
    surface('ap2b', one('ap2b', 'a2')))
  AP2('row-held-by-other', 'Held by another seat', 'held_by is r-okafor. No answer here; the take-over is offered in the room, by this seat’s own recorded act (AP-5).',
    surface('ap2c', one('ap2c', 'a3', {
      doorHref: 'appeal-room.html#AP-5--offered',
      after: reg('R-5', 'the decided behaviour: only the seat that holds an appeal answers it; another seat takes it over only by its own recorded act with a reason. No route records a take-over today, and today any seat’s answer is accepted.'),
    })))
  AP2('row-held-by-nobody', 'Held by nobody', 'state is opened and held_by is null. Her page says only D-02. The row says no seat holds it.',
    surface('ap2d', one('ap2d', 'a4', {
      after: `${herPage('ap2d', [{ html: W('D-02'), draft: true }], { label: 'Her page reads today:' })}${R8()}`,
    })))
  AP2('row-contested-seat-is-me', 'The act she contests is this seat’s own', 'Decided: this seat does not answer it. Not on the wire: the route lets any signed-in seat answer, and no read says which seat she contests.',
    surface('ap2e', one('ap2e', 'a6', {
      kick: H(4),
      door: true,
      after: reg('R-5', 'the record does not say which seat’s act an appeal contests; this row shows the decided reading with that datum marked not on the wire, and the room it opens offers no answer act.',
        `<p class="escwhy">${H(7)}</p><p class="escmeta">${nowire(`contested act · ${mono('report.dispositioned')} marked fixed · act of ${mono('dean-rivera')}`)}</p>`),
    })))
  AP2('row-live-emergency', 'Her words tripped the emergency wire', 'overlay is engaged: the row leads the list, in amber, on that served fact. The hold’s own act is in the card’s holds, not here; it does not answer her appeal. The answer still stands in the room.',
    surface('ap2f', one('ap2f', 'a5', {
      extraKick: `<div class="esckick">${H(30)}</div>`,
      after: `<p class="escmeta">the emergency hold’s act stands in this card’s holds: ${mono('crd-4462')} · ${mono('overlay: engaged')}</p>`,
    })))
  AP2('row-past-clock', 'Past the campus’s clock', 'Decided: past it the appeal is an open escalation. Not on the wire: no clock, mark or deadline is served, so the row shows only the elapsed age and is not amber.',
    surface('ap2g', one('ap2g', 'a4', {
      after: reg('R-6', 'the appeal clock is decided and not served. Until the wire serves an escalation mark, this row shows only the elapsed age and stays quiet; what it will say is his.',
        `<p class="escwhy">${H(28)}</p><p class="escmeta">${nowire(`escalation · ${mono('open')} · past the campus clock`)}</p>`),
    })))
  AP2('row-long-words', 'Her words run to several lines, and name a third person', 'Nothing is truncated and nothing is summarised. Her words appear on this gated read and in the room of her own card, and in no other frame.',
    surface('ap2h', one('ap2h', 'a2', {
      after: reg('R-7', 'her words stand whole, in the well that holds text the operator did not write, under his lead that says whose words they are. They may name another person; they are shown only on this gated read and in the room of her own card, never in a refusal, an announcement or the ledger.'),
    })))

  // AP-6 · the clock
  AP6('within', 'Unanswered, inside its clock', 'The row shows the elapsed age only. A time left is shown only if a deadline is served, and none is.',
    surface('ap6a', one('ap6a', 'a2')))
  AP6('past-escalated', 'Past its clock, escalated, held', 'Amber only when the wire serves the mark. Shown inside the register: what the row would carry once it does.',
    surface('ap6b', reg('R-6', 'once a seat-scoped read serves the escalation mark, the row turns amber on that fact and says so in his words; the open escalation is also listed at /stale and paged to the on-call. None of it is served today.',
      appealsCard('ap6b', { inner: `<div class="card esccard"><div class="escwhat">6 · ${H(3)}</div>${nowire(appealRow('ap6b', 'a2', { high: true, extraKick: `<div class="esckick">${H(28)}</div>`, meta: `held by ${mono('dean-rivera')} · escalation ${mono('open')} ${W('S-22')} ${mono('4d')}` }), 'div')}${MARK()}</div>` }))))
  AP6('past-unheld', 'Past its clock, and nobody holds it', 'Her page still says only D-02; it never says a human holds it.',
    surface('ap6c', reg('R-6', 'past its clock with no seat holding it: the escalation opens all the same and is listed as held by nobody. Not served today.',
      appealsCard('ap6c', { inner: `<div class="card esccard"><div class="escwhat">6 · ${H(3)}</div>${nowire(appealRow('ap6c', 'a4', { high: true, extraKick: `<div class="esckick">${H(29)}</div>`, after: herPage('ap6c', [{ html: W('D-02'), draft: true }], { label: 'Her page still reads:' }) }), 'div')}${MARK()}</div>` }))
      + R8()))
  AP6('answered-closes', 'Answered: the escalation closes with the answer', 'An authorized seat answers; the escalation closes under that seat’s name and the row leaves. Focus goes to the card’s count line.',
    surface('ap6d', appealsCard('ap6d', { inner: `<div class="card esccard"><div class="escwhat" id="ap6d-count" tabindex="-1">5 · ${H(3)}</div><p class="result" role="status">Answered by ${esc(SEAT.name)}. ${mono('apl-0602')} is no longer in the appeals read.</p>`
      + reg('R-6', 'the answer ends the clock, and only the answer: this line would add that the appeal’s escalation closed under the same name.', `<p class="escmeta">${nowire(`escalation · ${mono('closed')} · act of ${mono('dean-rivera')}`)}</p>`)
      + appealRow('ap6d', 'a3') + MARK() + `</div>` }) + reg('R-31', 'when a row leaves after an act, focus goes to the card’s count line, a named and stable element, and never to the body; the console’s one static page title does not change.')), { focusAfter: 'ap6d-count' })
  AP6('clock-missing', 'The campus has no clock setting', 'The sweep refuses to guess, loudly; the card does not show a clock it does not have. Said in the machine voice, in the shape of S-44.',
    surface('ap6e', one('ap6e', 'a2', { after: reg('R-6', 'what shows when the campus has no appeal-clock row.', `<p class="termsmeta">${nowire('appeal clock · no setting on this campus — the sweep refuses to guess · not on the wire')}</p>`) })))

  page('appeals.html', {
    title: 'Appeals card — variant 1, the room',
    h1: 'The appeals card',
    intro: `<p>A card in the Escalations grammar. Each row says what is owed and opens the case’s room by the drawn door; the answer is taken in the room, under the case it binds (<a href="appeal-room.html">the appeal rooms</a>). Every state: <a href="states.html">states.html</a>.</p>`,
    frames: F,
  })
  return F.length
}

// ═════════════════════════ appeal-room.html · the answer ════════════════════
const OUT = [
  { value: 'covered', n: 9, d: 'D-04', why: 'D-08' },
  { value: 'should_have_been', n: 10, d: 'D-05', why: 'D-09' },
  { value: 'correctly_not_covered', n: 11, d: 'D-06', why: 'D-10' },
  { value: 'record_expired', n: 12, d: 'D-07', why: 'D-11' },
]
export const NOSEAT = 'Not armed: no operator is signed in. Sign in below; your words stay here.'
export const REASON = 'The Friday lift notice went to level 2 by text only, and her number was not in its audience. She should have been told.'
const POLICY = 'incident-records-180d'

export function coverageRoomParts(fid) {
  const a = APPEALS.a2
  return [
    entries('What this card holds', [
      entry('This card holds no report and no notice.', `born by the appeal · ${mono(a.id)} · nothing else is filed on it`),
      entry('Who asked is withheld from this seat.', 'the appeals read never serves who asked', 'withheld'),
    ]),
    `<div class="card panel" role="group" aria-labelledby="${fid}-apl"><h4 id="${fid}-apl">${esc(a.id)} · uncovered_claim · routed</h4>${herWords(a)}<div class="escmeta">held by ${mono(a.held)} ${W('S-22')} ${mono(a.age)}</div></div>`,
    ledger(fid, [{ at: 'Sat 02:06', head: 'appeal.routed', who: bySys(), ev: 'e-81c2' }]),
    reg('R-7', 'this room shows her words and the routing of her appeal; the ledger’s appeal.opened entry is left out here, because its actor would tell the seat who asked.'),
  ]
}
export const coverageHead = (fid, parts) => room(fid, { card: 'crd-4460', title: `Case ${mono('crd-4460')}`, sub: `born by ${mono('apl-0602')} · the coverage question · held by ${mono('dean-rivera')}`, parts })

/** The answer act card (AP-3): kicker → title → outcome → what she will read → reason → terms → hold. */
export function answerCard(fid, { outcome = null, reason = '', policy = '', armed = false, state = '', next = '#AP-3--sending', after = '', policyInvalid = '', twoStep = false, disabled = false, missing: missingOverride = '' }) {
  const o = OUT.find((x) => x.value === outcome)
  const opts = OUT.map((x) => ({ value: x.value, label: `${H(x.n)} ${mono(x.value)}` }))
  const her = o ? herPage(fid, [
    { html: W('D-01'), draft: true },
    { html: W('D-03', { html: `Answered: ${W(o.d, { fill: { policy: policy || '{policy}' } })}.` }), draft: true },
    { html: W(o.why), draft: true },
  ]) + R8(fid.startsWith('ap3oc')) : ''
  const pol = outcome === 'record_expired'
    ? field(fid, 'policy', H(23), { value: policy, monoIn: true, invalid: policyInvalid, disabled }) + reg('R-16', 'no read lists the campus’s retention policies, so the name is typed and the store checks it.', `<p class="termsmeta">${nowire('retention policies · withheld from this read — not yet on the wire')}</p>`)
    : ''
  const missing = !outcome && !reason ? 'Not armed: no outcome is chosen and no reason is typed.'
    : !outcome ? 'Not armed: no outcome is chosen.'
      : outcome === 'record_expired' && !policy ? (reason ? 'Not armed: no retention policy is typed.' : 'Not armed: no retention policy is typed and no reason is typed.')
        : !reason ? 'Not armed: no reason is typed.' : missingOverride
  const needs = [`${fid}-outcome`, `${fid}-reason`].concat(outcome === 'record_expired' ? [`${fid}-policy`] : [])
  const body = choices(fid, 'outcome', `Outcome ${mono('outcome')}`, opts, { checked: outcome, disabled })
    + her + pol
    + field(fid, 'reason', H(18), { value: reason, area: true, disabled })
    + `<p class="terms">${H(19)}</p><p class="terms">${H(20)}</p>`
    + hold(fid, {
      label: H(24), small: `${H(25)} · ${esc(SEAT.name)}`,
      consequence: H(21, { tag: 'b' }), wmeta: 'appeal.answered · staged now, folded into the chain later · not a correction',
      needs, armed, next, missing, state,
    })
    + (!armed && missing ? R30() : '')
    + (twoStep ? R29(fid) : '')
    + after
  return actcard(fid, { kicker: H(4), title: 'Answer', body })
}
/** R-29: one equally deliberate route for an operator who cannot sustain a press. */
function R29(fid) {
  return reg('R-29', 'for an operator who cannot hold a key or a pointer for 900ms (a switch, speech input, a screen reader’s browse mode, which sends a click and never a held key): two separate presses with the consequence read between them. The first press opens the second step; the second step repeats what is sealed, under whose name, and that it cannot be amended, and its button stands after that text so focus passes through it. The hold is not removed and not shortened; this is offered beside it on this one act only, for his word.',
      `<button type="button" class="quiet" aria-expanded="false" aria-controls="${fid}-two" data-reveal="${fid}-two">Sign in two presses instead of holding</button>`
      + `<div id="${fid}-two" hidden role="group" aria-labelledby="${fid}-two-h" class="stack"><p class="reasonlabel" id="${fid}-two-h" tabindex="-1">Second press — read before you sign</p>`
      + `<p class="terms">${H(20)}</p><p class="terms"><b>${H(21)}</b></p>`
      + `<button type="button" class="fill" data-ceremony="two-press" data-go="#AP-3--sending">${H(24)}<small>${H(25)} · ${esc(SEAT.name)}</small></button></div>`)
}

export function appealRoomPage() {
  const F = []
  const AP3 = (st, title, why, card, o = {}) => F.push(frame({ inv: `AP-3/${st}`, title, why, body: `<div class="surface">${mast('ap3' + st, { seat: o.seat !== false })}${coverageHead('ap3' + st, [...coverageRoomParts('ap3' + st), card])}</div>`, ...o }))
  const f = (st) => 'ap3' + st.replace(/-/g, '')

  AP3('noseat', 'Nobody is signed in: the room reads, and offers no answer', 'No act is offered and no disabled button stands in for one. The ruled class: his lead clause, then one imperative naming the act withheld (his, H-31).',
    actcard(f('noseat'), { kicker: H(4), title: 'Answer', body: W('D-17', { tag: 'p', cls: 'unsigned', html: `Asking is free; acting signs your name. Sign in to ${H(31)}.` }) }), { seat: false })
  AP3('rest', 'The room, and the answer at rest', 'The case stands above the act: what the card holds, her words, the ledger. Nothing is chosen and nothing typed; the hold is not armed and says what is missing.',
    answerCard(f('rest'), {}))
  AP3('outcome-chosen', 'An outcome chosen: what her page will say', 'The frame shows, before anything is sealed, the sentences her page will carry for this outcome, each as her page shows it. The reason is blank, so the hold is unarmed and says so.',
    answerCard('ap3oc', { outcome: 'covered' }), { nav: [['type a reason and hold: done', '#AP-3--done']] })
  AP3('expired-needs-policy', 'Record expired: a policy is required', 'The policy field appears, labelled and required. No read lists the policies, so it is typed and checked by the store.',
    answerCard(f('expired-needs-policy'), { outcome: 'record_expired' }))
  AP3('ready', 'Ready: everything it seals is on screen', 'Outcome and reason present. Before the hold: what is sealed and that it cannot be amended (H-20), where the reason goes (H-19), under whose name (the session’s), and what she will read.',
    answerCard(f('ready'), { outcome: 'should_have_been', reason: REASON, armed: true, next: '#AP-3--sending', twoStep: true }),
    { nav: [['hold to the end: sending', '#AP-3--sending'], ['let go early', '#AP-3--released-early']] })
  AP3('holding', 'Holding: the ink ring fills over 900ms', 'Space or pointer is down. Nothing is sent until the ring completes; progress is not announced as it fills.',
    answerCard(f('holding'), { outcome: 'should_have_been', reason: REASON, armed: true, state: 'holding' }))
  AP3('released-early', 'Released early: nothing was sent', 'The press ended before 900ms. The ring is gone; the typed words remain; nothing else changes.',
    answerCard(f('released-early'), { outcome: 'should_have_been', reason: REASON, armed: true }))
  AP3('sending', 'Sending: the request left, no answer yet', 'The fields are disabled. No spinner; one plain status line. A slow network keeps this state.',
    answerCard(f('sending'), { outcome: 'should_have_been', reason: REASON, armed: true, state: 'sending', disabled: true }),
    { nav: [['200', '#AP-3--done-should-have-been'], ['409', '#AP-3--refused-already-answered'], ['422', '#AP-3--refused-list'], ['404', '#AP-3--flat-miss'], ['401', '#AP-3--session-ended'], ['no answer', '#AP-3--outcome-unknown']] })

  const result = (fid, outcome, extra = '') => actcard(fid, {
    kicker: `${mono('appeal.answered')} · staged`,
    title: 'Answer',
    body: `<p class="result" role="status" id="${fid}-result" tabindex="-1">The route answered: outcome ${mono(outcome)}, answered by ${mono('dean-rivera')}. Read again: ${mono('apl-0602')} is no longer in the appeals read.</p>${extra}`,
  })
  AP3('done', 'Done: the route answered', 'It says what the route returned and what the re-read shows. It does not say sealed with an event id, that her page has changed, or that she has been told. Focus goes to the result.',
    result(f('done'), 'covered', reg('R-9', 'the ruled accountability lines end “· sealed”, and they are kept; the done frame shows no seal chip and no event id, because the answer is staged and folded into the chain later. R-31: focus goes to this result line, a stable element of the room, and the page title does not change.')), { focusAfter: `${f('done')}-result` })
  AP3('done-should-have-been', 'Done: “should have been” — and what this seat now owes', 'The correction is this seat’s next act and has not happened. Said in his words (H-22), with the machine’s plain line that nothing has been corrected yet.',
    result(f('done-should-have-been'), 'should_have_been', `<p class="terms"><b>${H(22)}</b></p><p class="termsmeta">correction · not begun on any card · the notice that missed her is not linked from this card</p>`
      + reg('R-16', 'no read links a coverage question to the notice that may have missed her; the room of that notice, where the correction would be taken (OA-9, then OA-10), is reached by its own ?card=.')),
    { focusAfter: `${f('done-should-have-been')}-result` })

  const refusedCard = (fid, msg, o = {}) => answerCard(fid, { outcome: o.outcome || 'should_have_been', reason: REASON, policy: o.policy || '', armed: o.armed ?? true, policyInvalid: o.policyInvalid || '', after: msg, missing: o.missing || '' })
  AP3('refused-already-answered', 'Refused: answered already', 'SERVER 409 carries a migration number, so the screen says it plainly, in his words (H-32). The store does not name who answered; neither does the screen. The row stays as it was.',
    refusedCard(f('refused-already-answered'), refused(H(32), 'ap3raa-msg')))
  AP3('refused-policy', 'Refused: no retention policy by that name', 'SERVER 409, a plain sentence, shown whole beside the field. The typed name is kept for correction.',
    answerCard('ap3rp', { outcome: 'record_expired', reason: 'The lift log for Friday evening is no longer kept.', policy: 'routine-90d', armed: true, policyInvalid: 'ap3rp-msg', after: refused('this campus runs no retention policy by that name, so no record expired under it', 'ap3rp-msg') }))
  AP3('refused-list', 'Refused with a list', 'A model validation (422 list). The fallback class, in the shape of S-30. The screen prevents it where it can: the hold arms only on visible characters.',
    refusedCard(f('refused-list'), refused('the answer was refused (422)')))
  AP3('flat-miss', 'Flat miss', 'SERVER 404, shown whole: absent or another campus’s, and it does not say which.',
    refusedCard(f('flat-miss'), refused('no appeal is readable for that id from this seat — it may not exist or may belong to another campus. This refusal does not say which, deliberately.')))
  AP3('session-ended', 'The session ended during the act', 'SERVER 401. Nothing was recorded. The typed words are kept on screen; the sign-in card is offered in place; after signing in the room re-reads (SE-1).',
    refusedCard(f('session-ended'), refused(SERVER_401, 'ap3se-msg') + signin('ap3se'), { armed: false, missing: NOSEAT }), { seat: false, focusAfter: 'ap3se-msg' })
  AP3('outcome-unknown', 'No answer came back', 'The request left and no answer came. The screen claims neither outcome and offers no blind second send: it reads again, and the read decides.',
    actcard(f('outcome-unknown'), { kicker: H(4), title: 'Answer', body:
      choices(f('outcome-unknown'), 'outcome', `Outcome ${mono('outcome')}`, OUT.map((x) => ({ value: x.value, label: `${H(x.n)} ${mono(x.value)}` })), { checked: 'should_have_been', disabled: true })
      + field(f('outcome-unknown'), 'reason', H(18), { value: REASON, area: true, disabled: true })
      + `<p class="refused" role="status" id="ap3ou-msg" tabindex="-1">No answer came back. Your answer may or may not have been recorded, and this screen does not know which. It will not send it again; read the appeals again to see what the record holds.</p>`
      + `<div class="actrow"><button type="button" class="quiet" data-go="#AP-3--done-should-have-been">Read again</button><span class="escmeta">still listed → not answered · gone → answered by someone</span></div>` }),
    { focusAfter: 'ap3ou-msg' })
  AP3('second', 'Pressed again after the answer landed', 'The same seat tries again: refused-already-answered. Her page keeps the first answer.',
    refusedCard(f('second'), refused(H(32)) + `<p class="escmeta">Nothing changed: the first answer stands.</p>`))

  // AP-4 · a contested handling (a1 · crd-4402, a not-campus verdict by ops-lead)
  const handlingRoom = (fid, card) => {
    const a = APPEALS.a1
    return room(fid, { card: a.card, title: `Case ${mono(a.card)}`, sub: `${mono('closed_not_campus')} · report ${mono(a.report)} · appeal ${mono(a.id)} held by ${mono('dean-rivera')}`, parts: [
      entries('The report', [
        entry('“The north entrance door of Aspen Hall is locked and the ramp cannot be used.”', `report · ${mono('member_web')} · unverified · received Thu`),
        entry('Reporter identities withheld from this seat.', 'you act on the incident, not the person · the sealed record binds for everyone', 'withheld'),
      ]),
      ledger(fid, [
        { at: 'Thu 18:20', head: 'Case opened', mapped: true, who: bySys('intake'), ev: 'e-7f10' },
        { at: 'Thu 18:41', head: 'report.dispositioned', who: actOf('ops-lead'), ev: 'e-7f19', extra: reg('R-16', 'the verdict’s typed reason is a payload value, and the ledger withholds every payload value; the seat answering the contest cannot read why it was turned away.', `<p class="termsmeta">${nowire('verdict reason · withheld from this read — not yet on the wire')}</p>`) },
        { at: '23:07', head: 'appeal.routed', who: bySys(), ev: 'e-8a03' },
      ]),
      `<div class="card panel" role="group" aria-labelledby="${fid}-apl"><h4 id="${fid}-apl">${esc(a.id)} · report_id ${esc(a.report)} · routed</h4>${herWords(a)}<div class="escmeta">held by ${mono(a.held)} ${W('S-22')} ${mono(a.age)}</div></div>`,
      card,
      grave(fid, [{ key: 'reopen', summary: '▸ Reopen for correction — the closed case opens again under your name', inner: '<p>Taken from this fold on a closed card (OA-9, shown in full on the Cedar Library card).</p>' }]),
    ] })
  }
  const HANDLING = [
    { value: 'stands', n: 13, her: 'H-16' },
    { value: 'wrong', n: 14, her: 'H-17' },
    { value: 'expired', n: 15 },
  ]
  const handlingCard = (fid, { choice = null, reason = '', armed = false } = {}) => {
    const c = HANDLING.find((x) => x.value === choice)
    const her = !c ? '' : herPage(fid, c.value === 'expired'
      ? [{ html: W('D-01'), draft: true }, { html: W('D-03', { html: `Answered: ${W('D-07', { fill: { policy: POLICY } })}.` }), draft: true }, { html: W('D-11'), draft: true }]
      : [{ html: W('D-01'), draft: true }, { html: H(c.her === 'H-16' ? 16 : 17), draft: false }]) + R8()
    const missing = !c && !reason ? 'Not armed: no answer is chosen and no reason is typed.' : !reason ? 'Not armed: no reason is typed.' : ''
    const body = reg('R-4', 'a contested handling gets its own three answers, decided in substance on 22 November; the route admits only the four coverage outcomes today, so these choices, their labels and two of her three sentences are not on the wire and are his to word.',
      nowire(choices(fid, 'answer', 'Answer to the contested handling', HANDLING.map((x) => ({ value: x.value, label: H(x.n) })), { checked: choice }), 'div') + her)
      + (choice === 'expired' ? field(fid, 'policy', H(23), { value: POLICY, monoIn: true }) : '')
      + field(fid, 'reason', H(18), { value: reason, area: true })
      + `<p class="terms">${H(19)}</p><p class="terms">${H(20)}</p>`
      + hold(fid, { label: H(24), small: `${H(25)} · ${esc(SEAT.name)}`, consequence: H(21, { tag: 'b' }), wmeta: 'appeal.answered · staged now, folded into the chain later · not a correction', needs: [`${fid}-answer`, `${fid}-reason`], armed, next: '#AP-4--done-wrong', missing })
    return actcard(fid, { kicker: H(4), title: 'Answer', body })
  }
  const AP4 = (st, title, why, card, o = {}) => F.push(frame({ inv: `AP-4/${st}`, title, why, body: `<div class="surface">${mast('ap4' + st)}${handlingRoom('ap4' + st.replace(/-/g, ''), card)}</div>`, ...o }))
  AP4('rest', 'A contested handling: the room, and three answers', 'She contests a not-campus verdict. The verdict, its author and her words stand above the act; the three answers are placeholders inside the register mark. Every refusal and failure frame of AP-3 applies unchanged.',
    handlingCard('ap4rest'))
  AP4('ready', 'Ready: “the first decision was wrong”', 'One chosen, reason typed. The seat is shown what she will read (H-17), where the reason goes (H-19) and that the answer cannot be amended (H-20).',
    handlingCard('ap4ready', { choice: 'wrong', reason: 'The north entrance is campus property; the verdict was given on the wrong building record.', armed: true }),
    { nav: [['hold: done-wrong', '#AP-4--done-wrong']] })
  const done4 = (fid, word, extra = '') => actcard(fid, { kicker: `${mono('appeal.answered')} · staged`, title: 'Answer', body: reg('R-4', 'the answer word below is not on the wire today.', `<p class="result" role="status" id="${fid}-result" tabindex="-1">The route answered: ${nowire(`answer ${mono(word)}`)}, answered by ${mono('dean-rivera')}. Read again: ${mono('apl-0601')} is no longer in the appeals read.</p>`) + extra })
  AP4('done-stands', 'Done: the first decision stands', 'Nothing further is owed by this seat. Said as what the route returned.',
    done4('ap4donestands', 'stands', '<p class="escmeta">Nothing further is owed on this card by this answer.</p>' + herPage('ap4donestands', [{ html: W('D-01'), draft: true }, { html: H(16) }], { label: 'Her page will read:' })), { focusAfter: 'ap4donestands-result' })
  AP4('done-wrong', 'Done: it was wrong — the correction is owed, and its act is right below', 'The correction has not happened. For a wrong not-campus verdict the card returns to triage by the reopen, and her page then says D-14. The reopen fold stands in this same room, directly below.',
    done4('ap4donewrong', 'wrong', `<p class="terms"><b>${H(22)}</b></p><p class="termsmeta">correction · not begun · next act on this card: reopen for correction (the fold below)</p>`
      + herPage('ap4donewrong', [{ html: W('D-14'), draft: true }], { label: 'Once the card is reopened and back with the campus, her page will read:' })), { focusAfter: 'ap4donewrong-result' })
  AP4('done-expired', 'Done: the record has expired', 'Answered, citing a policy.',
    done4('ap4doneexpired', 'expired', `<p class="escmeta">cited policy ${mono(POLICY)}</p>`), { focusAfter: 'ap4doneexpired-result' })

  // AP-5 · taking over an appeal another seat holds (a3 · crd-4371, held by r-okafor)
  const cedarRoom = (fid, card) => {
    const a = APPEALS.a3
    return room(fid, { card: a.card, title: `Case ${mono(a.card)}`, sub: `${mono('resolved')} · report ${mono(a.report)} · appeal ${mono(a.id)} held by ${mono('r-okafor')}`, parts: [
      entries('The report', [
        entry('“The stair light on the east stairs of Cedar Library is out.”', `report · ${mono('member_web')} · received Tue`),
        entry('Reporter identities withheld from this seat.', 'you act on the incident, not the person · the sealed record binds for everyone', 'withheld'),
      ]),
      ledger(fid, [
        { at: 'Wed 09:12', head: 'workorder.closed', who: actOf('r-okafor'), ev: 'e-7c44' },
        { at: 'Thu 10:02', head: 'verification.confirmed', who: actOf('r-okafor'), ev: 'e-7c51' },
        { at: '21:14', head: 'appeal.routed', who: bySys(), ev: 'e-8a01' },
      ]),
      `<div class="card panel" role="group" aria-labelledby="${fid}-apl"><h4 id="${fid}-apl">${esc(a.id)} · report_id ${esc(a.report)} · routed</h4>${herWords(a)}<div class="escmeta">held by ${mono(a.held)} ${W('S-22')} ${mono(a.age)}</div></div>`,
      card,
    ] })
  }
  const R5 = (more = '') => 'no route records a take-over, and today any seat’s answer is accepted. This act, and every datum it would write, is the decided reading and not on the wire.' + more
  const takeCard = (fid, { reason = '', armed = false, after = '' } = {}) => actcard(fid, {
    kicker: H(5), title: H(26),
    body: reg('R-5', R5(), nowire(field(fid, 'reason', H(26), { value: reason, area: true })
      + (armed ? herPage(fid, [{ html: W('D-01'), draft: true }], { label: 'Her page names no seat; after a take-over it still reads:' }) : '')
      + hold(fid, { label: H(26), small: `${H(26)} · ${esc(SEAT.name)}`, consequence: H(27, { tag: 'b' }), wmeta: `holder ${'r-okafor'} → ${'dean-rivera'} · no answer is given by this`, needs: [`${fid}-reason`], armed, next: '#AP-5--done', missing: armed ? '' : 'Not armed: no reason is typed.' }), 'div') + after),
  })
  const AP5 = (st, title, why, body, o = {}) => F.push(frame({ inv: `AP-5/${st}`, title, why, body, inherits: 'AP-3', ...o }))
  AP5('offered', 'Offered: the row shows who holds it now', 'On a row held by another seat (or by nobody), the row names the holder and opens the room, where the take-over is the seat’s own recorded act.',
    surface('ap5o', appealsCard('ap5o', { inner: `<div class="card esccard"><div class="escwhat">6 · ${H(3)}</div>${appealRow('ap5o', 'a3', { doorHref: '#AP-5--rest', after: reg('R-5', R5(' In the room the take-over stands under the case; the row offers only the door.')) })}${MARK()}</div>` })))
  AP5('rest', 'The take-over at rest, in the room', 'A reason is required. The case, the holder and her words stand above the act.',
    `<div class="surface">${mast('ap5r')}${cedarRoom('ap5r', takeCard('ap5r'))}</div>`)
  AP5('ready', 'Ready: what changes for the holder and for her page', 'Before the hold: what changes for the seat that held it (H-27) and for her page, which names no seat today (D-01 unchanged).',
    `<div class="surface">${mast('ap5y')}${cedarRoom('ap5y', takeCard('ap5y', { reason: 'R. Okafor is off shift until Monday and her contest has waited five hours.', armed: true }))}</div>`)
  AP5('done', 'Done: the row shows the new holder and since when', 'Not on the wire: the appeals read would serve the new holder and when. Focus goes to the row.',
    surface('ap5d', appealsCard('ap5d', { inner: `<div class="card esccard"><div class="escwhat">6 · ${H(3)}</div>`
      + reg('R-5', R5(), nowire(appealRow('ap5d', 'a3', { kick: H(4), meta: `held by ${mono('dean-rivera')} · since ${mono('0m')} · from ${mono('r-okafor')} ${W('S-22')} ${mono('5h')}` }), 'div')
        + `<p class="result" role="status" id="ap5d-msg" tabindex="-1">You hold ${mono('apl-0603')} now.</p>`) + MARK() + `</div>` })), { focusAfter: 'ap5d-msg' })
  AP5('refused-contested-seat', 'Refused: the taking seat is the one she contests', 'Decided: the seat whose act she contests never answers and never takes it over. Said in his words (H-7).',
    `<div class="surface">${mast('ap5c')}${cedarRoom('ap5c', takeCard('ap5c', { reason: 'Taking it to answer quickly.', armed: true, after: reg('R-5', R5(), refused(H(7), 'ap5c-msg')) }))}</div>`, { focusAfter: 'ap5c-msg' })
  AP5('refused-answered-meanwhile', 'Refused: answered while this seat was typing', 'The holder answered first. On re-read the appeal is gone; the typed reason was not sent. The screen names no person.',
    `<div class="surface">${mast('ap5m')}${cedarRoom('ap5m', takeCard('ap5m', { reason: 'R. Okafor is off shift until Monday and her contest has waited five hours.', armed: true, after: reg('R-5', R5(), refused(`This appeal was answered while you were typing, so there is nothing to take over. Your reason was not sent. Read again: ${mono('apl-0603')} is no longer in the appeals read.`, 'ap5m-msg')) }))}</div>`, { focusAfter: 'ap5m-msg' })

  page('appeal-room.html', {
    title: 'Appeal rooms — variant 1, the room',
    h1: 'The appeal, answered in its room',
    intro: `<p>Thesis 1: the answer is taken where the case is on screen. Each frame shows the room of the appeal’s card, its evidence above, the act under it. Back to <a href="appeals.html">the appeals card</a> · <a href="states.html">every state</a>.</p>`,
    frames: F,
  })
  return F.length
}
