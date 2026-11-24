// (b) The operator acts with a route and no screen, each taken in its card's
// room, under the evidence it binds; the grave ones folded lowest.
import { frame, page, mast, R30, SERVER_401, signin } from './common.mjs'
import { room, entry, entries, presumed, ledger, actOf, bySys, grave, actcard, herPage, R8, esc, W, H, MARK, mono, reg, nowire, SEAT, hold, field, choices, refused } from './parts.mjs'

const surface = (fid, inner, o = {}) => `<div class="surface">${mast(fid, o)}${inner}</div>`
const N = SEAT.name
const R24 = () => reg('R-24', 'the reason question, the hold label and the accountability line of this act are new instances of his ruled classes (“…, in your words”; “Hold to …”; the participle-by form), written by the builder under the DRAFT mark; each owes his cite.')
const WITHHELD = () => entry('Reporter identities withheld from this seat.', 'you act on the incident, not the person · the sealed record binds for everyone', 'withheld')

/** A reason-and-hold act in an act card (the common shape of the twelve). */
function act(fid, o) {
  const {
    kicker, title, pre = '', fields = '', needs = [], reasonLabel, reason = '', terms = '', label, small, consequence, wmeta,
    armed = false, state = '', next = '', after = '', missing = null, disabled = false, r30 = true, card = true,
  } = o
  const miss = armed ? '' : (missing ?? 'Not armed: no reason is typed.')
  const body = pre + fields
    + (reasonLabel ? field(fid, 'reason', reasonLabel, { value: reason, area: true, disabled }) : '')
    + terms
    + hold(fid, { label, small, consequence, wmeta, needs: [...needs, ...(reasonLabel ? [`${fid}-reason`] : [])], armed, state, next, missing: miss })
    + (!armed && r30 ? R30() : '') + after
  return card ? actcard(fid, { kicker, title, body }) : body + MARK()
}
const noseat = (fid, kicker, title, imperative) => actcard(fid, { kicker, title, body: W('D-17', { tag: 'p', cls: 'unsigned', html: `Asking is free; acting signs your name. Sign in to ${imperative}.` }) })
const result = (fid, html, extra = '') => `<p class="result" role="status" id="${fid}-msg" tabindex="-1">${html}</p>${extra}`
const doneCard = (fid, kicker, title, html, extra = '') => actcard(fid, { kicker, title, body: result(fid, html, extra) })

// ═════════════════════════ triage-room.html · OA-1, OA-2, OA-3 ═══════════════
export function triagePage() {
  const F = []
  const A = (item, st, title, why, body, o = {}) => F.push(frame({ inv: `${item}/${st}`, title, why, body, ...o }))
  const WORDS = '“The automatic door at the north entrance of Aspen Hall will not open. I use a wheelchair and cannot get in.”'
  const report = (o = {}) => entries('The report', [
    o.withheld ? entry('content withheld — elevated shield', 'the report’s words are not served to this seat · elevated shield', 'withheld') : entry(WORDS, `report ${mono('rpt-8841')} · ${mono('member_web')} · ${mono('unverified')} · received ${mono('01:48')}`),
    WITHHELD(),
  ])
  const machine = () => reg('R-14', 'the machine’s own reading beside the fields of a ratification. Whether any read serves these proposals to this screen is not established; if served, each is a presumed entry with all three signals, and none of them fills a field.',
    nowire(entries('What the machine proposed', [presumed(`class ${mono('access_door_failure')}`, 'model reading of the report'), presumed(`place ${mono('bldg-aspen')}`, 'model reading of the report'), presumed(`urgency ${mono('elevated')}`, 'model reading of the report')]), 'div'))
  const R13 = () => reg('R-13', 'the triage acts stand in the card’s room, under the report and the machine’s reading; the storm queue’s rows stay as built, with no acts, and open the room by the drawn door.')
  const triRoom = (fid, card, { base = 'triage_review', withheld = false, led = [], extra = [] } = {}) => room(fid, { title: `Case ${mono('crd-4410')}`, sub: `${mono(base)} · report ${mono('rpt-8841')} · received ${mono('22m')} ago`, parts: [
    report({ withheld }), machine(),
    ledger(fid, [{ at: '01:48', head: 'Case opened', mapped: true, who: bySys('intake'), ev: 'e-91a0' }, { at: '01:49', head: 'understand.abstained', who: bySys('a model run'), ev: 'e-91a3' }, ...led]),
    ...extra, card, R13(),
  ] })
  const URG = ['routine', 'elevated', 'urgent', 'critical']
  const ratify = (fid, o = {}) => {
    const v = o.v || {}
    const fields = field(fid, 'class', `Issue class ${mono('issue_class')}`, { value: v.cls || '', monoIn: true, disabled: o.disabled })
      + field(fid, 'place', `Place ${mono('entity_ref')}`, { value: v.place || '', monoIn: true, disabled: o.disabled })
      + `<label class="reasonlabel" for="${fid}-urgency">Urgency ${mono('urgency')} <span class="req">(required)</span></label><select id="${fid}-urgency" class="reasonin" aria-required="true"${o.disabled ? ' disabled' : ''}><option value="">Choose one</option>${URG.map((u) => `<option${v.urg === u ? ' selected' : ''}>${u}</option>`).join('')}</select>`
      + choices(fid, 'safety', H(33), [{ value: 'true', label: `Yes ${mono('true')}` }, { value: 'false', label: `No ${mono('false')}` }], { checked: v.safety ?? null, disabled: o.disabled })
      + `<p class="termsmeta">safety_adjacent · not derived from urgency · not defaulted</p>`
    const terms = o.armed ? `<p class="terms"><b>Your name will stand on these three claims.</b> The machine routes next, and it may still find no seat; the card is not routed by this act.</p>` + (o.prev || '') : ''
    return act(fid, {
      kicker: `${mono(o.base || 'triage_review')} · ${mono('understand.abstained')}`, title: 'Ratify the claims',
      fields, needs: [`${fid}-class`, `${fid}-place`, `${fid}-urgency`, `${fid}-safety`],
      reasonLabel: 'Why these claims, in your words', reason: v.reason || '', terms,
      label: 'Hold to ratify', small: `ratified by ${N} · reason required · sealed`,
      consequence: '<b>The report moves to routing on your word.</b>', wmeta: 'claim.ratified · not routed yet · routing may find no seat',
      armed: o.armed, state: o.state, next: '#OA-1--done', missing: 'Not armed: issue class, place, urgency, the safety question and a reason are all required.',
      after: (o.after || '') + R24(), disabled: o.disabled,
    })
  }
  const FULL = { cls: 'access_door_failure', place: 'bldg-aspen', urg: 'urgent', safety: 'true', reason: 'A wheelchair user cannot enter Aspen Hall; the north door is the step-free entrance.' }
  A('OA-1', 'absent', 'Not waiting for a judgment', 'The card’s base is not triage_review or triaged: no control. One line says the record’s state, raw.',
    surface('oa1a', room('oa1a', { title: `Case ${mono('crd-4410')}`, sub: `${mono('routed')} · report ${mono('rpt-8841')}`, parts: [report(), `<p class="escmeta">base ${mono('routed')} · nothing here waits for a ratification</p>`] })))
  A('OA-1', 'rest', 'Ratify: five fields, nothing preselected', 'The report and the machine’s reading stand above the act. The safety question has no default: a machine default would silently un-reach the person the carve-out exists for.',
    surface('oa1r', triRoom('oa1r', ratify('oa1r'))))
  A('OA-1', 'ready', 'Ready: a named human now owns three claims', 'All five present. Before the hold: whose name, that the machine routes next and may find no seat, and that this act does not route.',
    surface('oa1y', triRoom('oa1y', ratify('oa1y', { v: FULL, armed: true, after: reg('R-23', 'a row or card with several fields and a hold at 320 pixels: under 640 pixels this variant lets the surface’s padding drop to 20px 14px, sets every hold in an action row to full width and the weight-note to the column, and stacks the ledger’s time column to 48px. The sign act stays full width and heavy; nothing honest is removed.') }))), { nav: [['hold: done', '#OA-1--done']] })
  A('OA-1', 're-ratify', 'Ratifying again replaces a named human’s verdict', 'The ledger already holds claim.ratified by ops-lead, 9m ago. A second ratification is lawful and seals a supersession; before the hold the frame says whose verdict is replaced (his sentence, H-34) and names that seat from the ledger.',
    surface('oa1x', triRoom('oa1x', ratify('oa1x', { v: FULL, armed: true, base: 'triaged', prev: `<p class="terms">${H(34)} ${mono('ops-lead')} · ${mono('claim.ratified')} · ${mono('9m')}</p>` }), { base: 'triaged', led: [{ at: '02:01', head: 'claim.ratified', who: actOf('ops-lead'), ev: 'e-91b6' }] })))
  A('OA-1', 'done', 'Done: ratified — not yet routed', 'The route returned {ratified: true}. The card is triaged; the frame does not say it is routed. Focus goes to the result.',
    surface('oa1d', triRoom('oa1d', doneCard('oa1d', `${mono('triaged')}`, 'Ratify the claims', `The route answered: ${mono('ratified: true')} for ${mono('crd-4410')}. The card is now ${mono('triaged')}; routing has not happened yet.`), { base: 'triaged', led: [{ at: '02:10', head: 'claim.ratified', who: actOf('dean-rivera'), ev: 'staged — not yet in the chain' }].slice(0, 0) })), { focusAfter: 'oa1d-msg' })
  A('OA-1', 'content-withheld', 'The report’s words are withheld from this seat', 'content_withheld is true: the report is not on this seat, and it says so, never a blank. Whether a seat may ratify what it cannot read is his question; the act is shown as the route permits it, inside the question.',
    surface('oa1w', triRoom('oa1w', reg('R-13', 'may a seat ratify a report whose words are withheld from it? The route does not refuse it today. This frame shows the act as the route permits it, and does not answer the question.', ratify('oa1w')), { withheld: true })))
  A('OA-1', 'refused-state', 'Refused: the card moved', 'SERVER 409, shown whole: it is a plain sentence. The typed fields stay.',
    surface('oa1s', triRoom('oa1s', ratify('oa1s', { v: FULL, armed: true, after: refused('the store refused this act — the card is not in a state where it is lawful. Nothing was written.', 'oa1s-msg') }))), { focusAfter: 'oa1s-msg' })

  // OA-2 · route by hand (crd-4412, routing_exception)
  const rRoom = (fid, card, base = 'routing_exception') => room(fid, { title: `Case ${mono('crd-4412')}`, sub: `${mono(base)} · report ${mono('rpt-8852')} · Aspen Hall north entrance`, parts: [
    entries('The report', [entry(WORDS, `report ${mono('rpt-8852')} · ${mono('member_web')} · received ${mono('Fri 23:10')}`), WITHHELD()]),
    ledger(fid, [{ at: 'Fri 23:11', head: 'claim.ratified', who: actOf('ops-lead'), ev: 'e-8f21' }, { at: 'Fri 23:12', head: 'route.exception', who: bySys(), ev: 'e-8f22', extra: reg('R-16', 'why routing found no seat for this card is withheld: the ledger lists route.exception and withholds its payload.', `<p class="termsmeta">${nowire('why no seat answered · withheld from this read — not yet on the wire')}</p>`) }]),
    herPage(fid, [{ html: W('D-20'), draft: true }], { label: 'Her page reads while no seat holds it:', key: 'herpage-now' }), R8(),
    card,
  ] })
  const route = (fid, o = {}) => act(fid, {
    kicker: mono('routing_exception'), title: 'Route by hand',
    fields: field(fid, 'seat', `Duty seat ${mono('owner_ref')}`, { value: o.seat || '', monoIn: true, invalid: o.invalid || '' })
      + `<p class="escmeta">A duty seat, never a person.</p>` + reg('R-16', 'the duty seats this card could be routed to are not served, so the seat is typed, as the dispatcher lane types one today.'),
    needs: [`${fid}-seat`], reasonLabel: 'Why this seat, in your words', reason: o.reason || '',
    terms: o.armed ? `<p class="terms"><b>This overrides the routing graph on your word,</b> and the override is recorded with its reason.</p>` + herPage(fid, [{ html: W('S-48', { fill: { place: 'Aspen Hall', 'owner role': 'Loop Facilities' } }) }], { label: 'Once routed, her page will read:' }) : '',
    label: 'Hold to route', small: `routed by ${N} · reason required · sealed`, consequence: '<b>One desk is handed this report.</b>', wmeta: 'route.resolved · manual · not an acknowledgment by the desk',
    armed: o.armed, next: '#OA-2--done', missing: 'Not armed: a duty seat and a reason are both required.', after: (o.after || '') + R24(),
  })
  const RF = { seat: 'seat-loop-desk', reason: 'Loop Facilities holds the Aspen Hall doors; their night rota had a gap at 23:10.', armed: true }
  A('OA-2', 'absent', 'Routing did not fail', 'base is not routing_exception: no control.', surface('oa2a', room('oa2a', { title: `Case ${mono('crd-4412')}`, sub: mono('routed'), parts: [`<p class="escmeta">base ${mono('routed')} · owner ${mono('seat-loop-desk')}</p>`] })))
  A('OA-2', 'rest', 'Route by hand: a duty seat and a reason', 'Her page meanwhile says D-20. Why routing found no seat is withheld, and the screen says so rather than leaving a gap.', surface('oa2r', rRoom('oa2r', route('oa2r'))))
  A('OA-2', 'ready', 'Ready: an override, recorded', 'Before the hold: this overrides the routing graph by this seat’s word, with its reason; what her page will say once routed (S-48).', surface('oa2y', rRoom('oa2y', route('oa2y', RF))), { nav: [['hold: done', '#OA-2--done']] })
  A('OA-2', 'done', 'Done: routed by hand', 'The route returned the owner. Focus goes to the result.', surface('oa2d', rRoom('oa2d', doneCard('oa2d', mono('routed'), 'Route by hand', `The route answered: ${mono('routed: manual')}, owner ${mono('seat-loop-desk')}. Her page says S-48 once the card reads as routed; it is not re-read here.`), 'routed')), { focusAfter: 'oa2d-msg' })
  A('OA-2', 'no-seat-answers', 'The desk you would name has nobody answering either', 'The unavailable-staff case. The screen does not pretend a seat is present: routing already found no seat answering, and the reason is withheld, so it says what the operator can still do.',
    surface('oa2n', rRoom('oa2n', route('oa2n', { ...RF, armed: true, after: `<p class="refused" role="status" id="oa2n-msg" tabindex="-1">Routing already found no seat answering for this card, and this read does not say which desk’s window was empty. If ${mono('seat-loop-desk')} is that desk, nobody may answer there either. You can name another duty seat; nothing is routed until you hold.</p>` }))), { focusAfter: 'oa2n-msg' })
  A('OA-2', 'refused-state', 'Refused: the card moved', 'SERVER 409, shown whole.', surface('oa2s', rRoom('oa2s', route('oa2s', { ...RF, after: refused('the store refused this act — the card is not in a state where it is lawful. Nothing was written.', 'oa2s-msg') }))), { focusAfter: 'oa2s-msg' })

  // OA-3 · not the campus's (crd-4415), in the grave stack
  const ncRoom = (fid, fold, { card = 'crd-4415', base = 'triage_review', parts = null } = {}) => room(fid, { title: `Case ${mono(card)}`, sub: `${mono(base)} · report ${mono('rpt-8860')} · received ${mono('40m')} ago`, parts: [
    ...(parts ?? [entries('The report', [entry('“The bus shelter on Ridge Road has no light.”', `report ${mono('rpt-8860')} · ${mono('member_web')} · received ${mono('01:30')}`), WITHHELD()])]),
    grave(fid, [fold]),
  ] })
  const ncInner = (fid, o = {}) => (o.armed ? herPage(fid, [{ html: W('S-47') }, { html: W('D-12'), draft: true }], { label: 'Her page will read, and shows no reason a human typed:' }) + R8() : '')
    + act(fid, { card: false, reasonLabel: H(37), reason: o.reason || '', terms: o.armed ? `<p class="terms"><b>${H(36)}</b></p>` : '',
      label: 'Hold to give this verdict', small: `given by ${N} · reason required · sealed`, consequence: '<b>The case closes as not the campus’s.</b>', wmeta: 'report.dispositioned · not_campus · can be reopened for correction',
      armed: o.armed, next: '#OA-3--done', after: (o.after || '') + R24() })
  const ncFold = (fid, o = {}) => ({ key: 'nc', open: true, summary: `▸ ${H(35)}`, inner: ncInner(fid, o) })
  const NCR = { reason: 'Ridge Road is a city street; its shelters are the city transit authority’s.', armed: true }
  A('OA-3', 'absent', 'Not a state the store allows the verdict from', 'The screen reads base and does not restate the store’s rule: the fold is not rendered.', surface('oa3a', room('oa3a', { title: `Case ${mono('crd-4415')}`, sub: mono('resolved'), parts: [`<p class="escmeta">base ${mono('resolved')}</p>`] })))
  A('OA-3', 'rest', 'The verdict, folded lowest', 'Gravity folds down: the verdict that closes a case sits at the foot of the room, under the report. Its name and its reason question are his.', surface('oa3r', ncRoom('oa3r', ncFold('oa3r'))))
  A('OA-3', 'ready', 'Ready: the case closes, she is told, she may contest it', 'Before the hold: his consequence (H-36), and her page quoted as she reads it (S-47, then D-12 under its mark). No typed reason reaches her.', surface('oa3y', ncRoom('oa3y', ncFold('oa3y', NCR))), { nav: [['hold: done', '#OA-3--done']] })
  A('OA-3', 'done', 'Done: disposed as not the campus’s', 'The route returned {disposed: "not_campus"}. Focus goes to the result.', surface('oa3d', ncRoom('oa3d', { key: 'nc', open: true, summary: `▸ ${H(35)}`, inner: result('oa3d', `The route answered: ${mono('disposed: not_campus')} for ${mono('crd-4415')}.`) + MARK() }, { base: 'closed_not_campus' })), { focusAfter: 'oa3d-msg' })
  A('OA-3', 'refused-hold-live', 'Refused: a hold still stands on this card', 'The server’s sentence carries a constraint’s name, so the screen says in plain words which hold refuses and where its act is.',
    surface('oa3h', ncRoom('oa3h', ncFold('oa3h', { ...NCR, after: refused('Not closed: a clock is still open on this card. Its stale escalation must be answered first; that act is in this card’s holds, above the grave acts.', 'oa3h-msg') }))), { focusAfter: 'oa3h-msg' })
  A('OA-3', 'on-bare-appeal-card', 'The only exit of a card born by a coverage question', 'The card holds no report; this verdict is its only exit, and its name is wrong for such a matter. Marked, not settled.',
    surface('oa3b', ncRoom('oa3b', { key: 'nc', open: false, summary: `▸ ${H(35)}`, inner: ncInner('oa3b') }, { card: 'crd-4461', base: 'opened', parts: [entries('What this card holds', [entry('This card holds no report and no notice.', `born by the appeal ${mono('apl-0604')}`)]), reg('R-25', 'on a card born by a coverage question the not-campus verdict is the only exit, and its name does not fit; the fold below stands as on any card, and its name is left for him.')] })))

  page('triage-room.html', { title: 'Triage rooms — variant 1, the room', h1: 'Ratify, route, and the not-campus verdict', intro: `<p>Each act is taken in the card’s room, under the report it judges. <a href="states.html">Every state</a>.</p>`, frames: F })
  return F.length
}

// ═════════════════════════ notice-room.html · OA-4, OA-5 ════════════════════
export function noticePage() {
  const F = []
  const A = (item, st, title, why, body, o = {}) => F.push(frame({ inv: `${item}/${st}`, title, why, body, ...o }))
  const BODY = 'Water service to Cadwell Commons is interrupted while a main is repaired. Kitchens close at 21:00 tonight; breakfast moves to Hargrove Hall. Updates follow here. — Meridian Ridge Facilities'
  const LINE = 'Fill bottles at the Hargrove Hall taps before 21:00.'
  const WITHLINE = 'Water service to Cadwell Commons is interrupted while a main is repaired. Kitchens close at 21:00 tonight; breakfast moves to Hargrove Hall. Fill bottles at the Hargrove Hall taps before 21:00. Updates follow here. — Meridian Ridge Facilities'
  const kv = (k, v, cls = 'v') => `<div class="kv"><span class="k">${k}</span><span class="${cls}">${v}</span></div>`
  const notice = (fid, { state = 'pending_approval', key = 'S-37', body = BODY, approved = false, panel = '', extra = '' } = {}) =>
    `<article class="card casenote"><div class="kicker notekick attn">${W(key)} · ${mono('urgent')}</div><h3 id="${fid}-nt">Notice</h3>`
    + kv('Owner', mono('seat-loop-desk'), 'v')
    + (approved ? kv('Approved by', 'Dean Rivera') + kv('Reason', 'The main is confirmed broken; residents need tonight’s kitchen change.') + kv('Approved', mono('02:04')) : kv('Approved by', 'not yet — no human has signed this notice', 'v warn'))
    + kv('Expiry', mono('ends on resolution · else Sun 23:59'))
    + `<div class="deliverypanel"><div class="kicker">Delivery honesty</div><p class="nodeliv">Nothing has been dispatched for this notice yet.</p><p class="nodeliv">${W('S-10')}</p></div>`
    + extra + panel + `</article>`
  const nRoom = (fid, art, parts = []) => room(fid, { title: `Case ${mono('crd-3907')}`, sub: `water main · Cadwell Commons · notice ${mono('ntc-3907-a')}`, parts: [
    entries('The case', [entry('“Water main break at the Cadwell Commons service entrance; facilities on site.”', `report ${mono('rpt-8655')} · ${mono('staff_radio')} · received ${mono('Sat 19:58')}`)]),
    art, ...parts] })
  const R19 = () => reg('R-19', 'the instruction line stands in the sign panel’s draft well, directly under the words it joins, above the terms; saving it is a lateral .quiet act with no hold, because saving is not a send and seals nothing; the signature below signs it. The well shows the body exactly as the re-read returns it.')
  /** The sign panel, in §5.3's order, with the instruction line in the well (OA-4). */
  const panel = (fid, o = {}) => {
    const { well = BODY, value = '', saving = false, invalid = '', after = '', seat = true, note = '' } = o
    const line = seat
      ? `<label class="reasonlabel" for="${fid}-line">${H(38)} <span class="req">(optional · one line · 512 characters at most)</span></label><input id="${fid}-line" class="reasonin" value="${esc(value)}" autocomplete="off"${invalid ? ` aria-invalid="true" aria-describedby="${invalid}"` : ''}${saving ? ' disabled' : ''}>`
        + `<div class="actrow"><button type="button" class="quiet"${saving ? ' aria-disabled="true"' : ''} data-go="#OA-4--saving">${saving ? 'Saving…' : 'Save the line'}</button><button type="button" class="ghost" data-go="#OA-4--cleared">Clear the line</button></div>`
        + note + after
      : W('D-17', { tag: 'p', cls: 'unsigned', html: 'Asking is free; acting signs your name. Sign in to type the line this notice carries.' })
    return `<div class="theact"><div class="kicker notekick attn">${W('S-37')} · ${mono('urgent')}</div><h4>${W('S-42')}</h4>`
      + `<div class="well draftwell">“${esc(well)}”</div>${line}${R19()}`
      + `<p class="terms"><b>143</b> people in the bound audience · valid until ${mono('Sun 23:59')}</p><p class="termsmeta">${W('S-44')}</p>`
      + (seat ? `<label class="reasonlabel" for="${fid}-why">${W('S-43')}</label><input id="${fid}-why" class="reasonin" value="" autocomplete="off">`
        + hold(`${fid}-s`, { label: 'Hold to sign', small: `signs ${N} · reason required · sealed`, consequence: '<b>143 phones will ring.</b>', wmeta: 'a to-be-reached count — the audience this signature binds, never a delivery', needs: [`${fid}-why`], missing: 'Not armed: no reason is typed.' }) : '')
      + MARK() + `</div>`
  }
  const P = (fid, o = {}) => surface(fid, nRoom(fid, notice(fid, { panel: panel(fid, o) })), { seat: o.seat !== false })
  A('OA-4', 'noseat', 'Nobody is signed in: no field', 'The well shows the words; the line cannot be typed; the class of D-17 says what to do.', P('oa4n', { seat: false }), {})
  A('OA-4', 'absent', 'The notice is signed: its words cannot move', 'The line is shown inside the signed body or not at all; no field. His sentence says it was signed for at approval (H-40).',
    surface('oa4a', nRoom('oa4a', notice('oa4a', { state: 'approved', key: 'S-34', approved: true, panel: `<div class="theact"><div class="kicker notekick">${W('S-34')} · ${mono('urgent')}</div><div class="well draftwell">“${esc(WITHLINE)}”</div><p class="terms">${H(40)}</p><p class="termsmeta">words.source · signed_artifact · typed_by dean-rivera</p></div>` }))))
  A('OA-4', 'empty', 'No line saved', 'The well shows the body without one. The field is labelled with his words (H-38).', P('oa4e'))
  A('OA-4', 'typed-unsaved', 'Typed, not saved', 'The well still shows the saved body, not the typed text, and says so.', P('oa4t', { value: LINE, note: `<p class="unarmed">Typed, not saved: the well above shows the words as they are saved now.</p>` }))
  A('OA-4', 'saving', 'Saving', 'Sent, no answer. The field and the button wait.', P('oa4s', { value: LINE, saving: true, note: `<p class="unarmed" role="status">Saving the line. The well changes only when the notice is read again.</p>` }),
    { nav: [['200, in the body', '#OA-4--saved-in-body'], ['200, not in the body', '#OA-4--saved-not-in-body'], ['422 blank', '#OA-4--refused-blank'], ['422 person-data', '#OA-4--refused-person-data'], ['409 signed', '#OA-4--refused-signed'], ['422 unwordable', '#OA-4--refused-unwordable'], ['404', '#OA-4--flat-miss'], ['401', '#OA-4--session-ended'], ['no answer', '#OA-4--outcome-unknown']] })
  A('OA-4', 'saved-in-body', 'Saved, and in the words that will be sent', 'The re-read words.body contains the line; typed_by is the handle the server returned.', P('oa4b', { well: WITHLINE, value: LINE, note: `<p class="result" role="status" id="oa4b-msg" tabindex="-1">Saved. The words above are read back with your line in them · typed by ${mono('dean-rivera')}.</p>` }), { focusAfter: 'oa4b-msg' })
  A('OA-4', 'saved-not-in-body', 'Saved, and nobody will receive it', 'words.instruction holds the line and words.body does not: this notice’s template has no place for it. Said before anyone signs (H-39).', P('oa4x', { value: LINE, note: `<p class="result" role="status" id="oa4x-msg" tabindex="-1"><b>${H(39)}</b></p><p class="termsmeta">template notice-templates/v1 · no slot for the line · words.instruction holds it · words.body does not</p>` }), { focusAfter: 'oa4x-msg' })
  A('OA-4', 'cleared', 'Cleared', 'null was sent; the body reads as before any line.', P('oa4c', { note: `<p class="result" role="status" id="oa4c-msg" tabindex="-1">The line was cleared. The words above are read back without one.</p>` }), { focusAfter: 'oa4c-msg' })
  A('OA-4', 'refused-blank', 'Refused: nothing visible in the line', 'The server’s last words are an instruction to a program; the screen says the same in plain words, beside the field.', P('oa4k', { value: '   ', invalid: 'oa4k-msg', after: refused('A line with nothing visible in it cannot be saved. To remove the line, use Clear the line.', 'oa4k-msg') }), { focusAfter: 'oa4k-msg' })
  A('OA-4', 'refused-person-data', 'Refused: person-data in the line', 'SERVER 422 naming the kind and never the value, shown whole. The typed text stays in the field for the operator to fix (this prototype shows a stand-in, not a real-looking number).',
    P('oa4p', { value: 'Fill bottles at the Hargrove Hall taps, or text the desk at [a real-looking number]', invalid: 'oa4p-msg', after: refused('non-fictional person-data (phone) in the operator’s typed line of a member-facing notice; this is a fictional-only system (@example.edu / 555-01xx only) and a real person’s contact details must never be sent to a campus as campus news', 'oa4p-msg') }), { focusAfter: 'oa4p-msg' })
  A('OA-4', 'refused-signed', 'Refused: the notice was signed while you typed', 'The store’s sentence carries a section sign and column names; the screen says it plainly. The typed line is kept.', P('oa4g', { value: LINE, invalid: 'oa4g-msg', after: refused('Not saved: this notice was signed while you were typing, and signed words cannot move. Your line is still in the field.', 'oa4g-msg') }), { focusAfter: 'oa4g-msg' })
  A('OA-4', 'refused-unwordable', 'Refused: the words would no longer render', 'With this line the notice’s words no longer render; nothing was written.', P('oa4u', { value: 'Fill bottles at {Hargrove} taps before 21:00.', invalid: 'oa4u-msg', after: refused('Not saved: with this line the notice’s words would no longer render, so nothing was written. Your line is still in the field.', 'oa4u-msg') }), { focusAfter: 'oa4u-msg' })
  A('OA-4', 'flat-miss', 'Flat miss', 'SERVER 404, shown whole.', P('oa4f', { value: LINE, after: refused('no notice record is readable for that card from this seat — it may not exist, may belong to another campus, or may carry no notice yet. This refusal does not say which, deliberately.', 'oa4f-msg') }), { focusAfter: 'oa4f-msg' })
  A('OA-4', 'session-ended', 'The session ended while saving', 'SERVER 401; the typed line is kept; the sign-in card is offered.', surface('oa4z', nRoom('oa4z', notice('oa4z', { panel: panel('oa4z', { value: LINE, after: refused(SERVER_401, 'oa4z-msg') + signin('oa4z') }) })), { seat: false }), { focusAfter: 'oa4z-msg' })
  A('OA-4', 'outcome-unknown', 'No answer came back', 'The line may or may not be saved. The screen reads the notice again and shows what it holds; the typed line is kept.', P('oa4o', { value: LINE, after: `<p class="refused" role="status" id="oa4o-msg" tabindex="-1">No answer came back. The line may or may not have been saved; the well shows only what the notice holds when read again.</p><div class="actrow"><button type="button" class="quiet" data-go="#OA-4--saved-in-body">Read the notice again</button></div>` }), { focusAfter: 'oa4o-msg' })

  // OA-5 · withdraw an approved notice, folded lowest
  const approvedNotice = (fid, fold, { key = 'S-34', state = 'approved' } = {}) => surface(fid, nRoom(fid, notice(fid, { state, key, approved: true, body: BODY }), [grave(fid, [fold])]))
  const wInner = (fid, o = {}) => act(fid, { card: false, reasonLabel: 'Why it must not be sent, in your words', reason: o.reason || '',
    terms: o.armed ? `<p class="terms"><b>143</b> people in the bound audience would have received it.</p><p class="terms"><b>${H(41)}</b></p><p class="escmeta">The notice ends and cannot be sent afterwards.</p>` : '',
    label: 'Hold to withdraw', small: `withdrawn by ${N} · reason required · sealed`, consequence: '<b>This notice ends before it is sent.</b>', wmeta: 'notice.withdrawn · only from approved · the worker may send first',
    armed: o.armed, next: '#OA-5--done', after: (o.after || '') + R24() })
  const WR = { reason: 'The kitchen time is wrong: Hargrove opens at 06:30, not breakfast at Cadwell.', armed: true }
  A('OA-5', 'absent', 'The notice is not approved', 'No fold: withdrawing is lawful only from approved. The kicker says the state.', surface('oa5a', nRoom('oa5a', notice('oa5a')) ))
  A('OA-5', 'rest', 'Withdraw, folded lowest', 'The signed notice, its triad and its words stand above. A reason is asked.', approvedNotice('oa5r', { key: 'w', open: true, summary: '▸ Withdraw this notice before it is sent', inner: wInner('oa5r') }))
  A('OA-5', 'ready', 'Ready: nobody is reached', 'Before the hold: the count with its basis, his consequence (H-41), and that it cannot be sent afterwards.', approvedNotice('oa5y', { key: 'w', open: true, summary: '▸ Withdraw this notice before it is sent', inner: wInner('oa5y', WR) }), { nav: [['hold: done', '#OA-5--done']] })
  A('OA-5', 'done', 'Done: withdrawn before it flew', 'The re-read shows S-35; the ledger headline will be S-38. Focus goes to the result.',
    surface('oa5d', nRoom('oa5d', `<article class="card casenote"><div class="kicker notekick">${W('S-35')} · ${mono('urgent')}</div><h3>Notice</h3>${result('oa5d', `The route answered: ${mono('ntc-3907-a')} is ${mono('withdrawn')}. Read again, the notice says ${W('S-35')}; its ledger entry will read ${W('S-38')} once it is folded into the chain.`)}${MARK()}</article>`)), { focusAfter: 'oa5d-msg' })
  A('OA-5', 'refused-already-flew', 'Refused: it was sent first', 'The worker sent between the read and the hold. The screen says it was not withdrawn and shows the state the re-read returns; it never says nobody was reached.',
    approvedNotice('oa5f', { key: 'w', open: true, summary: '▸ Withdraw this notice before it is sent', inner: wInner('oa5f', { ...WR, after: refused(`Not withdrawn: the notice left ${mono('approved')} before your hold landed. Read again, it is ${mono('dispatched')}.`, 'oa5f-msg') }) }), { focusAfter: 'oa5f-msg' })

  page('notice-room.html', { title: 'Notice room — variant 1, the room', h1: 'The instruction line, and the withdrawal', intro: `<p>The notice’s own room: the line is typed in the draft well it joins; the withdrawal folds lowest. <a href="states.html">Every state</a>.</p>`, frames: F })
  return F.length
}

// ═════════════════════════ work-room.html · OA-6, OA-7, OA-8, OA-9 ══════════
export function workPage() {
  const F = []
  const A = (item, st, title, why, body, o = {}) => F.push(frame({ inv: `${item}/${st}`, title, why, body, ...o }))
  const report = () => entries('The report', [entry('“The north entrance door of Aspen Hall will not open.”', `report ${mono('rpt-8790')} · ${mono('member_web')} · received ${mono('Thu 17:02')}`), WITHHELD()])
  const wRoom = (fid, base, parts) => room(fid, { title: `Case ${mono('crd-4398')}`, sub: `${mono(base)} · Aspen Hall north entrance · work order ${mono('wo-2207')}`, parts: [report(), ...parts] })

  // OA-6 · close a work order, in the late-disposition facts
  const LD = (inner) => `<section class="holds" aria-label="Late disposition facts"><div class="card esccard"><div class="escwhat">work order</div><p class="escmeta">${mono('wo-2207 · linked')} · created ${mono('Fri 01:58')} · local close causes ${mono('not recorded')} · Foreign cancellation is unknown; local closure is not a vendor receipt.</p>${inner}</div></section>`
  const CAUSES = [{ value: 'done', label: `${mono('done')} — the case moves to work done` }, { value: 'released', label: `${mono('released')} — the lease is released; the case does not move` }, { value: 'cancelled', label: `${mono('cancelled')} — the lease is released; the case does not move` }]
  const closeWO = (fid, o = {}) => act(fid, { card: false,
    fields: choices(fid, 'cause', `Cause ${mono('cause')}`, CAUSES, { checked: o.cause || null }) + reg('R-15', 'the three causes are wire words outside the lexicon’s registries; shown raw, each with what the route does with it.')
      + field(fid, 'note', 'Note', { value: o.note || '', area: true, required: false }),
    needs: [`${fid}-cause`],
    terms: o.cause === 'done' ? `<p class="terms"><b>The case moves to work done; nothing is verified by this.</b></p>` + herPage(fid, [{ html: W('S-49', { fill: { place: 'Aspen Hall' } }) }], { label: 'Her page will read:' }) : o.cause ? `<p class="terms"><b>The lease is released; the case does not move.</b></p>` : '',
    label: 'Hold to close the work order', small: `closed by ${N} · cause required · sealed`, consequence: '<b>One work order closes locally.</b>', wmeta: 'workorder.closed · a local close — not the vendor’s word',
    armed: !!o.cause, next: '#OA-6--done', missing: 'Not armed: no cause is chosen.', after: (o.after || '') + R24() })
  A('OA-6', 'absent', 'Already closed', 'The work order is closed: no control.', surface('oa6a', wRoom('oa6a', 'work_done', [LD(`<p class="escmeta">${mono('wo-2207 · closed')} · cause ${mono('done')}</p>`)])))
  A('OA-6', 'rest', 'Close the work order: no cause chosen', 'The causes do different things, and the frame says what each does.', surface('oa6r', wRoom('oa6r', 'work_in_progress', [LD(closeWO('oa6r'))])))
  A('OA-6', 'ready-done', 'Ready: done', 'The case moves to work done; nothing is verified by this; her page will say S-49.', surface('oa6d', wRoom('oa6d', 'work_in_progress', [LD(closeWO('oa6d', { cause: 'done', note: 'Door closer replaced; tested open and shut ten times.' }))])), { nav: [['hold: done', '#OA-6--done']] })
  A('OA-6', 'ready-released', 'Ready: released', 'The lease is released; the case does not move.', surface('oa6l', wRoom('oa6l', 'work_in_progress', [LD(closeWO('oa6l', { cause: 'released' }))])))
  A('OA-6', 'ready-cancelled', 'Ready: cancelled', 'As released.', surface('oa6c', wRoom('oa6c', 'work_in_progress', [LD(closeWO('oa6c', { cause: 'cancelled' }))])))
  A('OA-6', 'done', 'Done: closed', 'The route returned the cause and closed_by.', surface('oa6o', wRoom('oa6o', 'work_done', [LD(result('oa6o', `The route answered: ${mono('wo-2207')} ${mono('closed')}, cause ${mono('done')}, closed by ${mono('dean-rivera')}.`) + MARK())])), { focusAfter: 'oa6o-msg' })
  A('OA-6', 'refused-already-closed', 'Refused: already closed', 'The server’s sentence is a state tuple; the screen says it plainly, as the re-read shows.', surface('oa6x', wRoom('oa6x', 'work_done', [LD(closeWO('oa6x', { cause: 'done', after: refused(`Not closed again: read again, ${mono('wo-2207')} is already ${mono('closed')}.`, 'oa6x-msg') }))])), { focusAfter: 'oa6x-msg' })

  // OA-8 · the ride-back ask, in the holds; OA-7 · attest, folded lowest under it
  const HOLDS = (inner) => `<section class="holds" aria-label="What holds this card open"><div class="card esccard"><div class="escwhat">the reporter’s question · ${mono('ride_back')}</div>${inner}${MARK()}</div></section>`
  const rbRow = (kickExtra, meta, extra = '', rid = '') => `<div class="esc"${rid ? ` id="${rid}" tabindex="-1"` : ''}><div class="esckick">${H(48)} ${mono(kickExtra)}</div><div class="escmeta">${meta}</div>${extra}</div>`
  const askAct = (fid, o = {}) => act(fid, { card: false,
    pre: `<p class="escwhy">${H(45)}</p>` + herPage(fid, [{ html: W('S-53') }, { html: W('S-54') }, { html: W('S-55') }, { html: W('S-56') }], { label: 'The words she would receive, with the place filled at approval:' })
      + reg('R-16', 'no read serves the rendered words before the approval; they are shown here as seated, with {place} unfilled, and the place is filled and its hash bound when the hold lands.'),
    reasonLabel: H(45), reason: o.reason || '', terms: o.armed ? `<p class="terms"><b>${H(46)}</b></p>` : '',
    label: H(45), small: `approved by ${N} · reason required · sealed`, consequence: `<b>${H(46)}</b>`, wmeta: 'approved is not sent · sent is not answered',
    armed: o.armed, next: '#OA-8--done', after: (o.after || '') })
  const attestFold = (fid, o = {}) => {
    const CODES = ['no_affected_person_identified', 'affected_people_unreachable', 'contact_would_create_safety_or_privacy_risk', 'effect_requires_instrumented_or_regulated_test', 'pre_service_no_person_yet', 'reporter_declined_and_no_sample_population']
    const inner = o.inner ?? act(fid, { card: false,
      fields: choices(fid, 'code', `Lawful reason ${mono('reason_code')}`, CODES.map((c) => ({ value: c, label: `${H(44)} ${mono(c)}` })), { checked: o.code || null })
        + reg('R-16', 'no read serves the six codes or their names, nor whether this card needs an override reason; today the operator learns that from the refusal.')
        + (o.weak ? `<p class="terms"><b>${H(42)}</b></p>` + field(fid, 'override', 'Why a person-facing check is weakened here, in your words', { value: o.override || '', area: true }) : ''),
      needs: [`${fid}-code`, ...(o.weak ? [`${fid}-override`] : [])],
      reasonLabel: 'What you tested, how, and what you saw, in your words', reason: o.evidence || '',
      terms: o.armed ? `<p class="terms"><b>${H(43)}</b></p>` + herPage(fid, [{ html: W('S-50', { fill: { place: 'Aspen Hall' } }) }], { label: 'Her page will read:' }) : '',
      label: 'Hold to attest', small: `attested by ${N} · reason required · sealed`, consequence: `<b>${H(43)}</b>`, wmeta: 'verification.confirmed · on this seat’s word · not the reporter’s',
      armed: o.armed, next: '#OA-7--done', missing: o.weak ? 'Not armed: a code, the evidence and the override reason are all required.' : 'Not armed: a code and the evidence are both required.', after: (o.after || '') + R24() })
    return grave(fid, [{ key: 'attest', open: o.open !== false, summary: '▸ Attest that the fix held — the floor, when nobody affected can be asked', inner }])
  }
  const EV = 'Opened and closed the north door twenty times at 01:40 with the push plate and by hand; it opened fully each time.'
  const askable = (fid, act8 = askAct(fid)) => HOLDS(rbRow('no ask yet', `the reporter can be asked · ${mono('work_done')}`, act8))
  A('OA-7', 'absent', 'Not at work done', 'No fold: the card is not at work done.', surface('oa7a', wRoom('oa7a', 'work_in_progress', [`<p class="escmeta">resolve ${mono('work_in_progress')}</p>`])))
  A('OA-7', 'rest', 'Attest, folded below the ask', 'Attesting is the floor, never the default where a person can be asked: so it folds lowest, under the reporter’s question above it.',
    surface('oa7r', wRoom('oa7r', 'work_done', [HOLDS(rbRow('not askable', `term ${mono('number_unmatched')}`)), attestFold('oa7r')])))
  A('OA-7', 'ready', 'Ready: closes as verified on this seat’s word', 'Code and evidence present. Before the hold: his consequence (H-43) and her page (S-50).',
    surface('oa7y', wRoom('oa7y', 'work_done', [HOLDS(rbRow('not askable', `term ${mono('number_unmatched')}`)), attestFold('oa7y', { code: 'affected_people_unreachable', evidence: EV, armed: true })])), { nav: [['hold: done', '#OA-7--done'], ['409 needs override', '#OA-7--weakening']] })
  A('OA-7', 'weakening', 'A person-facing check is being weakened', 'The store requires an override reason for this card’s kind. Before the hold the frame says a person-facing check is weakened to an operator’s word and that the weakening is recorded (H-42).',
    surface('oa7w', wRoom('oa7w', 'work_done', [HOLDS(rbRow('not askable', `term ${mono('number_unmatched')}`)), attestFold('oa7w', { code: 'affected_people_unreachable', evidence: EV, weak: true, override: '', armed: false, after: refused('This card’s kind is verified by asking a person, so attesting here needs an override reason too. Nothing was written; your code and evidence are kept.', 'oa7w-msg') })])), { focusAfter: 'oa7w-msg' })
  A('OA-7', 'done', 'Done: verified_resolved', 'The route returned the card at verified_resolved. Her page says S-50; the ledger headlines S-58 and S-59 are seated and not yet wired.',
    surface('oa7d', wRoom('oa7d', 'verified_resolved', [attestFold('oa7d', { inner: result('oa7d', `The route answered: ${mono('crd-4398')} is ${mono('verified_resolved')}, attested by ${mono('dean-rivera')}.`) + MARK() })])), { focusAfter: 'oa7d-msg' })
  A('OA-7', 'refused-ask-stands', 'Refused: the reporter can still be asked', 'The lever is the ask above. The frame says so plainly and leads there.',
    surface('oa7s', wRoom('oa7s', 'work_done', [askable('oa7s-ask'), attestFold('oa7s', { code: 'no_affected_person_identified', evidence: EV, armed: true, after: refused('Not attested: the reporter can still be asked whether the fix held. Ask her first: the question is in this card’s holds, above.', 'oa7s-msg') })])), { focusAfter: 'oa7s-msg' })
  A('OA-7', 'refused-not-work-done', 'Refused: the card moved', 'The card is no longer at work done.',
    surface('oa7m', wRoom('oa7m', 'work_done', [attestFold('oa7m', { code: 'affected_people_unreachable', evidence: EV, armed: true, after: refused(`Not attested: read again, the card is ${mono('work_in_progress')}, no longer at work done.`, 'oa7m-msg') })])), { focusAfter: 'oa7m-msg' })

  const RB = 'She reported the door and uses it daily; she is the one who can say whether it opens.'
  const S8 = (st, title, why, rows, o = {}) => A('OA-8', st, title, why, surface('oa8' + st.replace(/-/g, ''), wRoom('oa8' + st.replace(/-/g, ''), 'work_done', [HOLDS(rows)])), o)
  S8('no-ask-askable', 'Work done, no ask yet, she can be asked', 'The ask is offered: his name for the act and its question (H-45).', rbRow('no ask yet', `the reporter can be asked · ${mono('work_done')}`, askAct('oa8noaskaskable')))
  S8('not-askable', 'She cannot be asked', 'One of the five terms holds: no act. His sentence for the term, beside the raw term (H-47).', rbRow('not askable', `${H(47)} ${mono('number_unmatched')}`))
  S8('ask-approved-unsent', 'Approved, not yet sent', 'state approved; unsent_until may hold a time. Nobody has been asked yet.', rbRow('approved', `approved by ${mono('dean-rivera')} · unsent until ${mono('07:00')}`))
  S8('ask-sent-window-open', 'Sent; the window is open', '“Sent” here is at most the gateway’s acceptance (S-10).', rbRow('sent', `sent ${mono('3h')} ago · window ends ${mono('Mon 02:10')} · in ${mono('21h')}`, `<p class="escmeta">${W('S-10')}</p>`))
  S8('answered-yes', 'She said the fix held', 'answer yes.', rbRow('answered', `answer ${mono('yes')} · ${mono('1h')} ago`))
  S8('answered-no', 'She said it did not', 'answer no; the work reopens (ruling 134).', rbRow('answered', `answer ${mono('no')} · the work reopens · resolve ${mono('work_in_progress')}`))
  S8('answered-cant-tell', 'She could not tell from there', 'The third answer of S-56. Nothing is sealed; the window runs on.', rbRow('answered', `answer ${mono('cant_tell')} · window ends ${mono('Mon 02:10')}`))
  S8('lapsed', 'The window ended unanswered', 'A new ask is refused with the term lapsed, and attestation is refused too. What ends such a card is not this screen’s act.', rbRow('lapsed', `window ended ${mono('Sat 23:00')} · a new ask: term ${mono('lapsed')} · attest: refused`))
  S8('second-no-escalated', 'A second No; an escalation waits', 'An escalation waits for a named human.', rbRow('answered', `answer ${mono('no')} · second · escalation ${mono('open')}`, '', 'oa8sne-row'), { focusAfter: 'oa8sne-row' })
  S8('rest', 'The ask at rest', 'A reason is asked: why the reporter is the one to ask.', rbRow('no ask yet', `the reporter can be asked · ${mono('work_done')}`, askAct('oa8rest') + R30()))
  S8('ready', 'Ready: one person is asked once, by text', 'Before the hold: his consequence (H-46); the words shown are the words sent, the place filled at approval.', rbRow('no ask yet', `the reporter can be asked · ${mono('work_done')}`, askAct('oa8ready', { reason: RB, armed: true })), { nav: [['hold: done', '#OA-8--done']] })
  S8('done', 'Done: approved by this seat', 'The ask is approved; the worker sends it. Approved is not sent.', rbRow('approved', `approved by ${mono('dean-rivera')}`, result('oa8done', `The route answered: ask ${mono('rb-0312')} ${mono('approved')} by ${mono('dean-rivera')}. The worker sends it; nobody has been asked yet.`)), { focusAfter: 'oa8done-msg' })
  S8('refused-open-ask', 'Refused: an ask is already open', 'The server’s sentence ends in a constraint’s name; the screen says it plainly.', rbRow('no ask yet', `the reporter can be asked · ${mono('work_done')}`, askAct('oa8refusedopenask', { reason: RB, armed: true, after: refused('Not approved: an ask is already open on this card, so a second one cannot be.', 'oa8roa-msg') })), { focusAfter: 'oa8roa-msg' })

  // OA-9 · reopen a closed card (Cedar Library, crd-4371)
  const cRoom = (fid, base, fold) => room(fid, { title: `Case ${mono('crd-4371')}`, sub: `${mono(base)} · Cedar Library stair light`, parts: [
    entries('The report', [entry('“The stair light on the east stairs of Cedar Library is out.”', `report ${mono('rpt-8702')} · ${mono('member_web')} · received ${mono('Tue')}`), WITHHELD()]),
    ledger(fid, [{ at: 'Wed 09:12', head: 'workorder.closed', who: actOf('r-okafor'), ev: 'e-7c44' }, { at: 'Thu 10:02', head: 'verification.confirmed', who: actOf('r-okafor'), ev: 'e-7c51' }]),
    ...(fold ? [grave(fid, [fold])] : [])] })
  const reInner = (fid, o = {}) => act(fid, { card: false, reasonLabel: 'What was found after it closed, in your words', reason: o.reason || '',
    terms: o.armed ? `<p class="terms"><b>The closed case opens again under your name;</b> nothing is corrected by this alone.</p>` + herPage(fid, [{ html: W('D-13'), draft: true }], { label: 'Her page will read:' }) + R8() : '',
    label: 'Hold to reopen', small: `reopened by ${N} · reason required · sealed`, consequence: '<b>One closed case opens again.</b>', wmeta: 'card.reopened · reopened_for_correction · not a correction',
    armed: o.armed, next: '#OA-9--done', after: (o.after || '') + R24() })
  const reFold = (fid, o = {}) => ({ key: 're', open: true, summary: '▸ Reopen for correction — the closed case opens again under your name', inner: reInner(fid, o) })
  const RR = { reason: 'A member reports the stair light is still out after it was verified.', armed: true }
  A('OA-9', 'absent', 'The card is not closed', 'No fold.', surface('oa9a', cRoom('oa9a', 'work_in_progress', null)))
  A('OA-9', 'rest', 'Reopen, folded lowest', 'The closed case and its record stand above.', surface('oa9r', cRoom('oa9r', 'resolved', reFold('oa9r'))))
  A('OA-9', 'ready', 'Ready: opens again under this seat’s name', 'Before the hold: nothing is corrected by this alone; her page will say D-13, under its mark.', surface('oa9y', cRoom('oa9y', 'resolved', reFold('oa9y', RR))), { nav: [['hold: done', '#OA-9--done']] })
  A('OA-9', 'done', 'Done: reopened for correction', 'The card is reopened_for_correction. Focus goes to the result; the correction fold is the next act in this room.',
    surface('oa9d', cRoom('oa9d', 'reopened_for_correction', { key: 're', open: true, summary: '▸ Reopen for correction — the closed case opens again under your name', inner: result('oa9d', `The route answered: ${mono('crd-4371')} is ${mono('reopened_for_correction')}. Nothing has been corrected yet.`) + MARK() })), { focusAfter: 'oa9d-msg' })
  A('OA-9', 'refused-state', 'Refused: the card is not in a state to reopen', 'The store’s refusal, said plainly.', surface('oa9s', cRoom('oa9s', 'resolved', reFold('oa9s', { ...RR, after: refused('the store refused this act — the card is not in a state where it is lawful. Nothing was written.', 'oa9s-msg') }))), { focusAfter: 'oa9s-msg' })

  page('work-room.html', { title: 'Work rooms — variant 1, the room', h1: 'Work order, the reporter’s question, attestation, reopening', intro: `<p>On the Aspen entrance card the ask stands above and attestation folds below it, because asking her is the default and attesting is the floor. <a href="states.html">Every state</a>.</p>`, frames: F })
  return F.length
}

// ═════════════════════════ correction-room.html · OA-10, OA-11 ═══════════════
export function correctionPage() {
  const F = []
  const A = (item, st, title, why, body, o = {}) => F.push(frame({ inv: `${item}/${st}`, title, why, body, ...o }))
  const NBODY = 'The south entrance of Aspen Hall is closed for repairs tonight. Use the north entrance on Elm Walk. — Meridian Ridge Facilities'
  const LED = [
    { at: 'Sat 18:02', head: 'Notice signed', mapped: true, who: actOf('ops-lead'), ev: 'e-8e10' },
    { at: 'Sat 18:05', head: 'notice.dispatched', who: bySys(), ev: 'e-8e14' },
    { at: 'Sat 21:40', head: 'Case opened', mapped: true, who: bySys('intake'), ev: 'e-8e31' },
  ]
  const cRoom = (fid, parts, base = 'routed') => room(fid, { title: `Case ${mono('crd-4380')}`, sub: `${mono(base)} · Aspen Hall entrances · notice ${mono('ntc-4380-a')}`, parts: [
    `<article class="card casenote"><div class="kicker notekick">${mono('dispatched')} · ${mono('urgent')}</div><h3>Notice</h3><div class="well draftwell">“${esc(NBODY)}”</div><div class="kv"><span class="k">Approved by</span><span class="v">ops-lead</span></div><div class="deliverypanel"><div class="kicker">Delivery honesty</div><p class="fate gone"><b>38</b> ${mono('gateway_accepted')} — the ceiling claim</p><p class="nodeliv">${W('S-10')}</p></div></article>`,
    entries('What was found', [entry('“The north entrance was locked all evening. We were sent to a locked door.”', `report ${mono('rpt-8871')} · ${mono('member_web')} · received ${mono('Sat 21:40')}`), WITHHELD()]),
    ledger(fid, LED), ...parts] })
  const R10 = () => reg('R-10', 'his drawn fold stands with its drawn words. The drawn .quiet “Draft correction” is read as the first, lateral step: it composes the correction and opens the commit, which is the hold, as the twelve acts were decided to keep. The event corrected is chosen from this card’s ledger, as a list of its entries; no chooser was drawn.')
  const R11 = () => reg('R-11', 'his drawn sentence is shown where it is drawn and not edited; it may not be true of the built act, which sends the apology to the harmed people named here and nothing through a live STOP.', W('S-07', { tag: 'p' }))
  const R12 = 'his drawn placeholder words are used as the visible label, because the floor needs a label and a placeholder is never one.'
  const REFS = 'loop-wren\nloop-okafor'
  const corr = (fid, o = {}) => {
    const { ev = null, refs = '', reason = '', step = 'rest', state = '', after = '', disabled = false, seat = true, armed = true, missing = '' } = o
    if (!seat) return W('D-17', { tag: 'p', cls: 'unsigned', html: 'Asking is free; acting signs your name. Sign in to issue a correction.' }) + MARK()
    const evs = choices(fid, 'event', `The entry this corrects ${mono('corrects_event_id')}`, LED.map((l) => ({ value: l.ev, label: `${mono(l.ev)} · ${esc(l.head)} · ${mono(l.at)}` })), { checked: ev, disabled })
    const nts = choices(fid, 'notice', `The notice it concerns ${mono('corrects_notice_id')}`, [{ value: 'ntc-4380-a', label: mono('ntc-4380-a') }, { value: '', label: 'no notice' }], { checked: ev ? 'ntc-4380-a' : null, disabled })
    const harmed = `<label class="reasonlabel" for="${fid}-refs">${H(49)} <span class="req">(one member ref per line · none for a routine correction)</span></label><textarea id="${fid}-refs" class="reasonin mono" rows="3"${disabled ? ' disabled' : ''}>${esc(refs)}</textarea>`
      + (refs ? `<p class="termsmeta">harm_correction · true · ${refs.split('\n').length} named · each ref checked for shape · an apology will be owed</p>` : `<p class="termsmeta">harm_correction · false · a routine correction · no apology follows</p>`)
    const why = `<label class="reasonlabel" for="${fid}-reason">${W('S-08')}</label><textarea id="${fid}-reason" class="reasonin" rows="3" aria-required="true"${disabled ? ' disabled' : ''}>${esc(reason)}</textarea>` + reg('R-12', R12)
    const draft = step === 'rest' ? `<div class="actrow"><button type="button" class="quiet" data-go="#OA-10--ready">${W('S-09')}</button><span class="escmeta">opens the hold below; nothing is staged by this</span></div>` : ''
    const commit = step === 'rest' ? '' : `<p class="terms"><b>${H(50)}</b></p><p class="escmeta">The original entry stays as it is; this one stands next to it · under your name, ${esc(N)}.</p>`
      + hold(fid, { label: H(52), small: `${H(52)} · ${esc(N)}`, consequence: `<b>${refs ? '2 people named as harmed are owed the truth, then an apology.' : 'The record is corrected; nobody is named as harmed.'}</b>`, wmeta: 'correction.issued · staged now, folded into the chain later · not yet the apology',
        needs: [`${fid}-event`, `${fid}-reason`], armed, state, next: '#OA-10--sending', missing })
    return R11() + R10() + evs + nts + harmed + why + draft + commit + after + MARK()
  }
  const fold = (fid, o = {}) => ({ key: 'corr', open: o.open !== false, summary: W('S-06'), inner: corr(fid, o) })
  const room10 = (fid, o = {}, seat = true) => surface(fid, cRoom(fid, [grave(fid, [{ key: 'end', summary: '▸ End this notice early — a recorded act, never an erasure', inner: '<p>The page will say ENDED by name and reason; the original stays sealed.</p>' }, fold(fid, o)])]), { seat })
  const RSN = 'The notice sent people to the north entrance while it was locked; the south entrance was open all evening.'
  const READY = { ev: 'e-8e10', refs: REFS, reason: RSN, step: 'ready' }
  A('OA-10', 'folded-shut', 'The correction, folded shut, lowest in the room', 'His drawn fold, closed, under everything else on the card.', room10('oa10a', { open: false }))
  A('OA-10', 'noseat', 'Nobody is signed in', 'The fold opens to the no-seat sentence.', room10('oa10n', { seat: false }, false))
  A('OA-10', 'rest', 'Opened: what is corrected, who was harmed, what changed', 'The event is chosen from this card’s ledger; the harmed are typed by a human, never proposed by the machine; his drawn label names the reason.', room10('oa10r', {}))
  A('OA-10', 'harmed-named', 'Harmed people named', 'Two refs typed, each checked for shape before the act arms. An apology will be owed; the frame says which kind of correction this is.', room10('oa10h', { ev: 'e-8e10', refs: REFS, reason: RSN }))
  A('OA-10', 'nobody-harmed', 'Nobody named as harmed', 'No ref typed: a routine correction; no apology follows, and the frame says so.', room10('oa10b', { ev: 'e-8e10', refs: '', reason: RSN }))
  A('OA-10', 'ready', 'Ready: beside the original, under this name, which will stand as the apology’s approver', 'Before the act: it stands next to the original and never replaces it; under whose name; that the name will stand as the approver of the apology that follows (H-50).', room10('oa10y', READY), { nav: [['hold: sending', '#OA-10--sending'], ['let go early', '#OA-10--released-early']] })
  A('OA-10', 'holding', 'Holding', 'The ring fills over 900ms.', room10('oa10g', { ...READY, state: 'holding' }))
  A('OA-10', 'released-early', 'Released early', 'Nothing was staged; everything typed remains.', room10('oa10e', READY))
  A('OA-10', 'sending', 'Sending', 'The fields wait; one status line.', room10('oa10s', { ...READY, state: 'sending', disabled: true }),
    { nav: [['200', '#OA-10--done-staged'], ['422 list', '#OA-10--refused-list'], ['404', '#OA-10--flat-miss'], ['401', '#OA-10--session-ended'], ['no answer', '#OA-10--outcome-unknown']] })
  A('OA-10', 'done-staged', 'Staged, not sealed', 'The route returned {staged: true}. The ledger does not show it until the beat folds it; then its headline is S-39. His sentence for a staged correction (H-51).',
    surface('oa10d', cRoom('oa10d', [grave('oa10d', [{ key: 'corr', open: true, summary: W('S-06'), inner: result('oa10d', `The route answered: ${mono('staged: true')}, ${mono('harm_correction: true')}, issued by ${mono('dean-rivera')}.`, `<p class="terms"><b>${H(51)}</b></p><p class="termsmeta">not in the ledger until folded · then it reads ${W('S-39')}</p>`) + MARK() }])])), { focusAfter: 'oa10d-msg' })
  A('OA-10', 'refused-list', 'Refused with a list', 'A ref of the wrong shape reached the server only because the screen failed to check it. The fallback class.', room10('oa10l', { ...READY, after: refused('the correction was refused (422)', 'oa10l-msg') }), { focusAfter: 'oa10l-msg' })
  A('OA-10', 'flat-miss', 'Flat miss', 'SERVER 404, shown whole.', room10('oa10f', { ...READY, after: refused('no sealed correction is readable for that id on that card from this seat — it may not exist, may belong to another campus, may not be a correction, or may still be staged and unfolded. This refusal does not say which, deliberately.', 'oa10f-msg') }), { focusAfter: 'oa10f-msg' })
  A('OA-10', 'session-ended', 'The session ended during the act', 'SERVER 401. The typed refs and reason are kept; the sign-in card is offered.', surface('oa10z', cRoom('oa10z', [grave('oa10z', [fold('oa10z', { ...READY, armed: false, missing: 'Not armed: no operator is signed in. Sign in below; everything typed stays here.', after: refused(SERVER_401, 'oa10z-msg') + signin('oa10z') })])]), { seat: false }), { focusAfter: 'oa10z-msg' })
  A('OA-10', 'outcome-unknown', 'No answer came back', 'Staged or not is unknown; the screen says so and reads again; the typed words are kept.',
    room10('oa10u', { ...READY, step: 'rest', after: `<p class="refused" role="status" id="oa10u-msg" tabindex="-1">No answer came back. The correction may or may not have been staged, and this screen does not know which. It will not send it again; read the card again first.</p><div class="actrow"><button type="button" class="quiet" data-go="#OA-10--done-staged">Read the card again</button></div>` }), { focusAfter: 'oa10u-msg' })
  A('OA-10', 'second', 'Pressed again after staging', 'Whether the store refuses a second identical correction is not established. A second press is made deliberate: the fold says one was staged and asks for the draft step again.',
    room10('oa10x', { ...READY, step: 'rest', after: `<p class="refused" role="status" id="oa10x-msg" tabindex="-1">A correction from you was staged on this card 1m ago (${mono('staged: true')}); it is not in the ledger until it is folded. Pressing Draft correction again would stage a second one beside it.</p>` }), { focusAfter: 'oa10x-msg' })

  // OA-11 · authorize the apology, in the holds
  const HOLDS = (inner) => `<section class="holds" aria-label="What holds this card open"><div class="card esccard"><div class="escwhat">harm correction · ${mono('correction_holds')}</div>${inner}${MARK()}</div></section>`
  const R26 = () => reg('R-26', 'two names on an apology: it goes out under the name of the human who named the harm (the approver), and this seat sets only how long it stands. Both are shown before and after, each with what it did; the posting seat never reads as its signer.')
  const corrRow = (fid, line = 'S-60', act11 = '') => `<div class="esc"><div class="esckick">${mono('correction')} · ${mono('e-8f02')} · reason ${mono('confession_pending')}</div><div class="escwhy">${W(line)}</div>`
    + `<div class="escmeta"><b>2</b> people named as harmed on the correction · named by ${mono('ops-lead')}</div>${act11}</div>`
  const apology = (fid, o = {}) => act(fid, { card: false,
    pre: `<p class="escwhy">${H(53)}</p>` + R26() + `<div class="kv"><span class="k">Goes out under</span><span class="v">${mono('ops-lead')} — named the harm</span></div><div class="kv"><span class="k">Sets how long it stands</span><span class="v">${esc(N)} — this seat</span></div>`
      + reg('R-16', 'the apology’s words are made by this act, so no read can show them before it.'),
    fields: `<label class="reasonlabel" for="${fid}-exp">${H(54)} <span class="req">(required · campus time, UTC−05:00 · no default)</span></label><input id="${fid}-exp" class="reasonin mono" type="datetime-local" value="${o.exp || ''}" aria-required="true"${o.invalid ? ` aria-invalid="true" aria-describedby="${o.invalid}"` : ''}>`,
    needs: [`${fid}-exp`],
    terms: o.armed ? `<p class="terms"><b>${H(55)}</b></p><p class="terms"><b>${H(56)}</b></p><p class="escmeta"><b>2</b> people named as harmed · nobody under a live STOP is sent it; for such a person a follow-up opens for a human.</p>` : '',
    label: H(53), small: `${H(53)} · ${esc(N)}`, consequence: `<b>${H(56)}</b>`, wmeta: 'notice approved — not sent · approver ops-lead · clock set by dean-rivera',
    armed: o.armed, next: '#OA-11--done', missing: 'Not armed: no end time is set.', after: o.after || '' })
  const EXP = '2026-11-29T23:59'
  const P11 = (fid, inner, base) => surface(fid, cRoom(fid, [HOLDS(inner)], base))
  A('OA-11', 'absent', 'No correction with harmed people on this card', 'No row, no act.', surface('oa11a', cRoom('oa11a', [`<p class="escmeta">${mono('correction_holds')} · none on this card</p>`])))
  A('OA-11', 'waiting-fold', 'Staged, not yet folded', 'The apology cannot be authorized yet. His sentence for a staged correction (H-51).', P11('oa11w', `<div class="esc"><div class="esckick">${mono('correction')} · staged</div><p class="escwhy">${H(51)}</p><p class="escmeta">named by ${mono('ops-lead')} · not yet in the ledger</p></div>`))
  A('OA-11', 'rest', 'Folded: the apology waits for its clock', 'The row shows his seated line for the card (S-60), the count with its basis, and the name on the correction from the ledger. The end time has no default.', P11('oa11r', corrRow('oa11r', 'S-60', apology('oa11r') + R30())))
  A('OA-11', 'ready', 'Ready: under whose name, how many, and who is not sent it', 'An end time is set. Before the hold: under whose name it goes (H-55), how many people, that nobody under a live STOP is sent it (H-56).', P11('oa11y', corrRow('oa11y', 'S-60', apology('oa11y', { exp: EXP, armed: true }))), { nav: [['hold: done', '#OA-11--done']] })
  A('OA-11', 'done', 'Done: approved, not sent — both names shown', 'The route returned both names and a notice in state approved (S-34). Approved is not sent.',
    P11('oa11d', corrRow('oa11d', 'S-60', result('oa11d', `The route answered: notice ${mono('ntc-4380-b')} ${W('S-34')}. Approved by ${mono('ops-lead')} (named the harm) · authorized by ${mono('dean-rivera')} (set its clock, until ${mono('Sun 29 Nov 23:59')}).`) + R26())), { focusAfter: 'oa11d-msg' })
  A('OA-11', 'refused-already-confessed', 'Refused: this correction already has its apology', 'Said plainly.', P11('oa11c', corrRow('oa11c', 'S-60', apology('oa11c', { exp: EXP, armed: true, after: refused('Not authorized: this correction already has its apology.', 'oa11c-msg') }))), { focusAfter: 'oa11c-msg' })
  A('OA-11', 'refused-freeze', 'Refused: sends are frozen on this campus', 'Said plainly; the freeze is on the rail.', P11('oa11f', corrRow('oa11f', 'S-60', apology('oa11f', { exp: EXP, armed: true, after: refused('Not authorized: sends are frozen on this campus. The freeze and who threw it are on the rail’s This seat card.', 'oa11f-msg') }))), { focusAfter: 'oa11f-msg' })
  A('OA-11', 'refused-card-closed', 'Refused: the case is closed', 'The server’s sentence names a route path; the screen says the case must be reopened first and leads there.', P11('oa11k', corrRow('oa11k', 'S-60', apology('oa11k', { exp: EXP, armed: true, after: refused('Not authorized: this case is closed. Reopen it for correction first (the reopen act, at the foot of this card’s room).', 'oa11k-msg') }))), { focusAfter: 'oa11k-msg' })
  A('OA-11', 'refused-expiry-past', 'Refused: the end time has passed', 'The server’s sentence carries a section sign; the screen says it plainly, beside the field, which keeps the value.', P11('oa11p', corrRow('oa11p', 'S-60', apology('oa11p', { exp: '2026-11-21T23:59', armed: true, invalid: 'oa11p-msg', after: refused('That end time has already passed. Choose a time in the future.', 'oa11p-msg') }))), { focusAfter: 'oa11p-msg' })

  page('correction-room.html', { title: 'Correction room — variant 1, the room', h1: 'The correction, and the apology', intro: `<p>Written with the notice that harmed people in view. His drawn fold stands lowest; the apology waits in the card’s holds once the correction is folded. <a href="states.html">Every state</a>.</p>`, frames: F })
  return F.length
}
