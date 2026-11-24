// frames-oa.mjs — (b) eleven of the twelve acts with a route and no screen
// (the twelfth, the emergency handoffs, is frames-ho.mjs).
import {
  W, H, M, DRAFT, D16, REG, NW, SEAT, esc, back, brief, doors, hold, input, select, refused, result, SERVER401, signin, NEEDS,
} from './parts.mjs'

const F = []
const add = (id, desc, o) => F.push({ id, desc, ...o })
const N = SEAT.name

/** one act, in focus: the brief, then one card in the Escalations grammar holding the record and the act */
function focus({ needs, why, what, row, act = '', after = '', loud = false, below = '', d = {} }) {
  return back + brief(needs, why, { loud })
    + `<div class="card esccard"><div class="escwhat" id="count" tabindex="-1">${what}</div><div class="esc${loud ? ' high' : ''}">${row}${act}${after}</div>${DRAFT}</div>`
    + below + doors(d)
}
const actBox = (inner, locked = false) => `<div class="escact" data-act data-state="${locked ? 'locked' : 'open'}">${inner}</div>`
const why = (card, extra) => `${card} · ${extra} · composed from the queue read · a claim until you act`

// ── the triage card C-2230 (appendix C, OA-1/OA-2) ─────────────────────────
const WORDS_2230 = 'The automatic door at the north entrance of Aspen Hall will not open. I use a wheelchair and cannot get in.'
function triageRow({ base = 'triage_review', assist = 'abstained', withheld = false, card = 'C-2230', words = WORDS_2230, extra = '' } = {}) {
  return `<div class="esckick">${M('routine')}</div>
<h2 class="escwho" id="h-row">${card} · ${base} · ${assist}</h2>
<div class="escwhy">${withheld ? 'content withheld — elevated shield' : esc(words)}</div>
<div class="escmeta">${M('member_web')} · ${M('unverified')} · ${M('22m')}</div>${extra}`
}
const presumed = REG('R-14', 'the machine’s own reading beside the fields — no read is shown to serve it to this screen',
  NW(`<div class="well">${[['door or entrance unusable', 'issue_class'], ['bldg-aspen · north entrance', 'entity_ref'], ['urgent', 'urgency']]
    .map(([t, k]) => `<div class="entry presumed"><span class="said">${esc(t)}</span><span class="prov"><b>presumed</b> · model reading of ${esc(k)} · <b>no human has confirmed it</b></span></div>`).join('')}</div>`, 'div'))

function ratifyAct(st = {}) {
  const v = st.full ? { c: 'door or entrance unusable', e: 'bldg-aspen', u: 'urgent', s: 'true', r: 'She cannot get into Aspen Hall: the only step-free door is shut.' } : {}
  const missing = st.full ? '' : 'what this is, where it is, how urgent, whether it is safety-adjacent, a reason'
  return actBox(`${input({ id: 'rat-c', label: `What this is · ${M('issue_class')}`, need: 'what this is', value: v.c })}
${input({ id: 'rat-e', label: `Where it is · ${M('entity_ref')}`, need: 'where it is', value: v.e })}
${select({ id: 'rat-u', label: `How urgent · ${M('urgency')}`, need: 'how urgent', value: v.u, preview: false, echo: false, options: ['routine', 'elevated', 'urgent', 'critical'].map((x) => ({ v: x, t: x })) })}
${select({ id: 'rat-s', label: H('H-33'), need: 'whether it is safety-adjacent', value: v.s, preview: false, echo: false, options: [{ v: 'true', t: 'true' }, { v: 'false', t: 'false' }] })}
<p class="termsmeta">${M('safety_adjacent')} · no default — never derived from urgency</p>
${input({ id: 'rat-r', label: 'Why these claims, in your words', need: 'a reason', value: v.r })}
${st.pre || ''}
${hold({ id: 'rat', label: 'Hold to ratify', small: `ratified by ${N} · reason required · sealed`, b: 'A named human now owns these three claims.', wmeta: 'the machine routes next — and may still find no seat', armed: !missing, missing, next: 'OA-1--done.html' })}
${st.after || ''}`)
}
const r13 = (html) => REG('R-13', 'the triage acts open from the queue’s door into their own focus; the queue’s rows offer no acts today', html)
add('OA-1/absent', 'The card is not waiting for a person’s judgment: no control.', { inherits: 'AP-3', html: back + brief(NEEDS.triage, why('C-2230', 'base routed')) + `<div class="card esccard"><div class="esc">${triageRow({ base: 'routed', assist: 'classified' })}</div></div>` + doors() })
add('OA-1/rest', 'Five fields, all empty, nothing preselected; the safety-adjacent question has no default.', { inherits: 'AP-3', html: focus({ needs: NEEDS.triage, why: why('C-2230', 'triage_review · received 22m ago'), what: 'queue · C-2230 · one of 2 cards waiting for a person', row: triageRow() + presumed, act: r13(ratifyAct()) }) })
add('OA-1/ready', 'All five present: a named human owns three claims; the machine routes next and may still find no seat.', { inherits: 'AP-3', html: focus({ needs: NEEDS.triage, why: why('C-2230', 'triage_review'), what: 'queue · C-2230 · one of 2 cards waiting for a person', row: triageRow() + presumed, act: r13(ratifyAct({ full: true })) }) })
add('OA-1/done', '{ratified: true}: the card is triaged — not yet routed, and the frame does not say it is.', {
  inherits: 'AP-3', focusAfter: 'result',
  html: back + brief(NEEDS.room, 'the brief re-read after the act · a claim until you act') + `<div class="card esccard"><div class="esc">${triageRow({ base: 'triaged', assist: 'abstained' })}${result(`Ratified: ${M('ratified true')} · ${M('card_id C-2230')}. The card is triaged; it is not yet routed.`)}</div>${DRAFT}</div>` + doors({ cards: 1 }),
})
add('OA-1/re-ratify', 'The ledger already holds a ratification by a named seat: before the hold, whose verdict will be replaced.', {
  inherits: 'AP-3', html: focus({ needs: NEEDS.triage, why: why('C-2230', 'triaged · ratified 9m ago'), what: 'queue · C-2230', row: triageRow({ base: 'triaged' }),
    act: r13(ratifyAct({ full: true, pre: `<p class="escmeta">${H('H-34')} · ${M('claim.ratified')} by ${M('ops-lead')} · ${M('9m ago')}</p>` })) }),
})
add('OA-1/content-withheld', 'The report’s words are withheld from this seat; whether a seat may ratify what it cannot read is asked, not answered.', {
  inherits: 'AP-3', html: focus({ needs: NEEDS.triage, why: why('C-2230', 'content_withheld'), what: 'queue · C-2230', row: triageRow({ withheld: true }),
    act: REG('R-13', 'may a seat ratify a report whose words are withheld from it? This frame offers no act until he answers', '<p class="unsigned">The ratify act is not offered on this card while its words are withheld from this seat.</p>') }),
})
add('OA-1/refused-state', 'The store refused: its sentence, shown whole.', {
  inherits: 'AP-3', focusAfter: 'result', html: focus({ needs: NEEDS.triage, why: why('C-2230', 'triage_review'), what: 'queue · C-2230', row: triageRow(),
    act: r13(ratifyAct({ full: true, after: refused('the store refused this act — the card is not in a state where it is lawful. Nothing was written.') })) }),
})

// ── OA-2 · route by hand ───────────────────────────────────────────────────
const herNow2 = REG('R-8', 'her page, quoted to the seat', `<div class="well draftwell"><p class="termsmeta">her page now</p><p>${W('D-20')} ${D16}</p></div>`)
const notServed2 = `<p class="termsmeta">why routing found no seat · withheld from this read — the ledger lists ${M('route.exception')} and withholds its payload</p><p class="termsmeta">duty seats · not listed by any read — typed, as the dispatcher lane types a seat</p>`
function routeAct(st = {}) {
  const missing = [!st.owner && 'a duty seat', !st.reason && 'a reason'].filter(Boolean).join(', ')
  return actBox(`${input({ id: 'rt-o', label: `Duty seat · ${M('owner_ref')}`, need: 'a duty seat', value: st.owner || '' })}
${input({ id: 'rt-r', label: 'Why this seat, in your words', need: 'a reason', value: st.reason || '' })}
${hold({ id: 'rt', label: 'Hold to route', small: `routed by ${N} · reason required · sealed`, b: 'This overrides the routing graph on your word; the override is recorded with its reason.', wmeta: 'names a duty seat, never a person', armed: !missing, missing, next: 'OA-2--done.html' })}${st.after || ''}`)
}
const rtFocus = (act, base = 'routing_exception') => focus({ needs: NEEDS.triage, why: why('C-2230', base), what: 'queue · C-2230 · routing found no seat', row: triageRow({ base }) + herNow2 + notServed2, act: r13(act) })
add('OA-2/absent', 'The card is not at routing_exception: no control.', { inherits: 'AP-3', html: back + brief(NEEDS.triage, why('C-2230', 'base routed')) + `<div class="card esccard"><div class="esc">${triageRow({ base: 'routed', assist: 'classified' })}</div></div>` + doors() })
add('OA-2/rest', 'Two fields; the reason routing found no seat is not served, and the screen says so.', { inherits: 'AP-3', html: rtFocus(routeAct()) })
add('OA-2/ready', 'Before the hold: this overrides the routing graph by this seat’s word, recorded with its reason.', { inherits: 'AP-3', html: rtFocus(routeAct({ owner: 'seat-loop-desk', reason: 'Loop Facilities holds the Aspen Hall doors at night.' })) })
add('OA-2/done', 'The route returned the owner; her page will say S-48 once the card is routed.', {
  inherits: 'AP-3', focusAfter: 'result',
  html: back + brief(NEEDS.room, 'the brief re-read after the act · a claim until you act') + `<div class="card esccard"><div class="esc">${triageRow({ base: 'routed', assist: 'abstained' })}${result(`Routed by hand: ${M('routed manual')} · ${M('owner_ref seat-loop-desk')}.`)}${REG('R-8', 'her page once the card is routed', `<div class="well draftwell"><p>${W('S-48', 'Your report about Aspen Hall has been given to Loop Facilities.')}</p></div>`)}</div>${DRAFT}</div>` + doors({ cards: 1 }),
})
add('OA-2/no-seat-answers', 'The desk named has nobody answering either: the screen says so and offers what is left — naming another desk.', {
  inherits: 'AP-3', focusAfter: 'result',
  html: rtFocus(routeAct({ reason: 'Loop Facilities holds the Aspen Hall doors at night.', after: refused(`Routed to ${M('seat-loop-desk')}, and routing again found no seat answering that desk’s window: the card is back at ${M('routing_exception')}. Nobody is holding it. Name another duty seat.`) })),
})
add('OA-2/refused-state', 'The store refused: its sentence, shown whole.', { inherits: 'AP-3', focusAfter: 'result', html: rtFocus(routeAct({ owner: 'seat-loop-desk', reason: 'Loop Facilities holds the Aspen Hall doors at night.', after: refused('the store refused this act — the card is not in a state where it is lawful. Nothing was written.') })) })

// ── OA-3 · not the campus's ────────────────────────────────────────────────
const SHELTER = 'The bus shelter on Ridge Road has no light.'
const herAfter3 = REG('R-8', 'her page after this verdict, quoted before the hold', `<div class="well draftwell"><p class="termsmeta">her page after this verdict</p><p>${W('S-47')}</p><p>${W('D-12')} ${D16}</p></div>`)
function ncAct(st = {}) {
  const missing = st.reason ? '' : 'a reason'
  return actBox(`<p class="escmeta">${H('H-35')}</p>
${input({ id: 'nc-r', label: H('H-37'), need: 'a reason', value: st.reason || '' })}
<p class="escmeta">${H('H-36')}</p>${herAfter3}
${hold({ id: 'nc', label: `Hold to ${H_('H-35')}`, small: `decided by ${N} · reason required · sealed`, b: H('H-36'), wmeta: 'closes as closed_not_campus · can be reopened for correction', armed: !missing, missing, next: 'OA-3--done.html' })}${st.after || ''}`)
}
function H_(k) { return H(k) }
const ncRow = triageRow({ card: 'C-2234', words: SHELTER })
const ncFocus = (act) => focus({ needs: NEEDS.triage, why: why('C-2234', 'triage_review'), what: 'queue · C-2234 · one of 2 cards waiting for a person', row: ncRow, act: r13(act) })
add('OA-3/absent', 'The card’s base is not one the store allows this from; the screen reads base and does not restate the rule.', { inherits: 'AP-3', html: back + brief(NEEDS.triage, why('C-2234', 'base routed')) + `<div class="card esccard"><div class="esc">${triageRow({ card: 'C-2234', words: SHELTER, base: 'routed', assist: 'classified' })}</div></div>` + doors() })
add('OA-3/rest', 'The verdict is named (his), a reason asked (his question).', { inherits: 'AP-3', html: ncFocus(ncAct()) })
add('OA-3/ready', 'Before the hold: the case closes, she is told, she may contest it; what her page will say, quoted.', { inherits: 'AP-3', html: ncFocus(ncAct({ reason: 'Ridge Road is a city street; the shelter belongs to the city transit authority.' })) })
add('OA-3/done', '{disposed: not_campus}.', { inherits: 'AP-3', focusAfter: 'result', html: back + brief(NEEDS.room, 'the brief re-read after the act · a claim until you act') + `<div class="card esccard"><div class="esc">${triageRow({ card: 'C-2234', words: SHELTER, base: 'closed_not_campus', assist: 'abstained' })}${result(`Recorded: ${M('disposed not_campus')} · ${M('card_id C-2234')}. She can contest it from her page; the card can be reopened for correction.`)}</div>${DRAFT}</div>` + doors({ cards: 1 }) })
add('OA-3/refused-hold-live', 'A hold refuses the verdict: the screen says in plain words which one and where its act is — never the constraint’s name.', {
  inherits: 'AP-3', focusAfter: 'result',
  html: ncFocus(ncAct({ reason: 'Ridge Road is a city street.', after: refused('<b>Not closed.</b> This card has an open escalation: the clock noticed silence, and a named human must answer it before the card can close. Its act is in the card’s holds.') + `<a class="quiet" href="OA-8--second-no-escalated.html">Open the card’s holds</a>` })),
})
add('OA-3/on-bare-appeal-card', 'The card was born by a coverage question and holds no report; this act is its only exit and its name does not fit.', {
  inherits: 'AP-3', html: focus({ needs: NEEDS.triage, why: why('C-2219', 'opened by appeal ap-0c74'), what: 'card C-2219 · opened by an appeal · no report',
    row: `<div class="esckick">${M('appeal_born')}</div><h2 class="escwho" id="h-row">C-2219 · triage_review</h2><p class="termsmeta">this card holds no report and no notice</p>`,
    act: REG('R-25', 'on a card born of a coverage question the not-campus act is the only exit, and its name is wrong for such a matter; the name is not settled here', `<p class="escmeta">${H('H-35')}</p>`) }),
})

// ── OA-4 · the one instruction line (the sign panel as built, plus the field) ──
const BODY = 'Water service to Cadwell Commons is interrupted while a main is repaired. Kitchens close at 21:00 tonight; breakfast moves to Hargrove Hall. Updates follow here. — Meridian Ridge Facilities'
const LINE = 'Fill bottles at the Hargrove Hall taps before 21:00.'
const BODY_WITH = BODY.replace('Updates follow here.', 'Updates follow here. ' + LINE)
function signPanel(st = {}) {
  const state = st.state || 'draft'
  const kick = state === 'approved' ? W('S-34') : W('S-36')
  const body = st.inBody ? BODY_WITH : BODY
  let field = ''
  if (st.field !== false) {
    const v = st.value != null ? st.value : ''
    const saveLabel = st.saving ? 'Saving the line…' : 'Save the line'
    field = REG('R-19', 'the line’s field stands with the draft well; saving it is not a send and takes no hold — the signature signs it',
      `<div data-act data-state="${st.saving ? 'locked' : 'open'}">${input({ id: 'ins', label: H('H-38'), need: 'the line', value: v, optional: true, invalid: st.invalid ? 'result' : null, locked: st.saving })}
<p><button type="button" class="quiet" data-go="OA-4--saving.html"${st.saving ? ' disabled' : ''}>${saveLabel}</button> <button type="button" class="ghost" data-go="OA-4--cleared.html"${st.saving ? ' disabled' : ''}>Clear the line</button></p>
${st.note || ''}${st.after || ''}</div>`)
  }
  const sign = st.seat === 'out'
    ? '<p class="unsigned">Asking is free; acting signs your name. Sign in to approve this notice.</p>'
    : state === 'approved' ? '' : actBox(`<label class="reasonlabel" for="sig-r">${W('S-43')} (required)</label><input id="sig-r" class="reasonin" data-req data-need="a reason" autocomplete="off">
${hold({ id: 'sig', label: 'Hold to sign', small: `signs ${N} · reason required · sealed`, b: '143 phones will ring.', wmeta: 'a to-be-reached count — the audience this signature binds, never a delivery', missing: 'a reason' })}`)
  return `<div class="kicker notekick attn">${kick} · ${M('urgent')}</div>
<h2 class="escwho" id="h-row">${W('S-42')}</h2>
<p class="termsmeta">notice ${M('N-3301')} · card ${M('C-2240')} · desk ${M('seat-loop-desk')}</p>
<div class="well draftwell">“${esc(body)}”</div>
${st.wellNote || ''}
<p class="terms"><b>143</b> people in the bound audience · no expiry set yet</p>
<p class="termsmeta">${W('S-44')}</p>
${field}${sign}`
}
const nFocus = (row, d = {}) => focus({ needs: NEEDS.notice, why: 'N-3301 · drafted, unsigned · composed from the notices read · a claim until you act', what: 'notices · N-3301 · the sign panel', row, ...d })
add('OA-4/noseat', 'Nobody signed in: no field; the class sentence says what is withheld.', { seat: 'out', html: nFocus(signPanel({ seat: 'out', field: false }) + '<p class="unsigned">Asking is free; acting signs your name. Sign in to type this notice’s instruction line.</p>', { below: signin('OA-4--empty.html'), d: { out: true } }) })
add('OA-4/absent', 'The notice is signed; its words cannot move: the line stands inside the signed body, and there is no field.', { html: nFocus(signPanel({ state: 'approved', inBody: true, field: false }) + `<p class="escmeta">${H('H-40')}</p>`) })
add('OA-4/empty', 'No line saved: the well shows the body without one; the field is labelled with his words.', { html: nFocus(signPanel({})) })
add('OA-4/typed-unsaved', 'Typed, not saved: the well still shows the saved body.', { html: nFocus(signPanel({ value: LINE, note: '<p class="exportnote">Not saved — the well above shows the saved words, not what is typed here.</p>' })) })
add('OA-4/saving', 'Sent, no answer: the field and its buttons wait.', { html: nFocus(signPanel({ value: LINE, saving: true, note: '<p class="exportnote" role="status">Saving — no reply yet.</p>' })) })
add('OA-4/saved-in-body', 'The re-read body contains the line; typed_by is the handle the server returned.', { focusAfter: 'result', html: nFocus(signPanel({ inBody: true, value: LINE, after: result(`Saved. The well now shows the line where people will read it · ${M('typed_by dean-rivera')}.`) })) })
add('OA-4/saved-not-in-body', 'The line is saved and this notice’s words have no place for it: nobody will receive it, and the well says so.', {
  focusAfter: 'result',
  html: nFocus(signPanel({ value: LINE, wellNote: `<p class="refused">${H('H-39')}</p><p class="termsmeta">${M('words.instruction')} holds the line · ${M('words.body')} does not · ${M('notice-templates/v1')}</p>`, after: result(`Saved · ${M('typed_by dean-rivera')} · not in the words above.`) })),
})
add('OA-4/cleared', 'null was sent: the body reads as before any line.', { focusAfter: 'result', html: nFocus(signPanel({ after: result('The line was cleared. The words read as they did before any line.') })) })
add('OA-4/refused-blank', 'A line with nothing visible: the server’s last words are a program’s instruction, so the screen says it plainly.', { focusAfter: 'result', html: nFocus(signPanel({ value: '   ', invalid: true, after: refused('<b>Not saved.</b> A line with nothing visible in it would be signed for and read by nobody. Type the sentence people should act on, or clear the line.') })) })
add('OA-4/refused-person-data', 'A 422 naming the kind of person-data and never the value; the typed text stays to be fixed.', { focusAfter: 'result', html: nFocus(signPanel({ value: 'Write to warden@example.edu for spare bottles.', invalid: true, after: refused('non-fictional person-data (email) in the operator’s typed line of a member-facing notice; this is a fictional-only system (@example.edu / 555-01xx only) and a real person’s contact details must never be sent to a campus as campus news') })) })
add('OA-4/refused-signed', 'The notice was signed while the operator typed: the store’s sentence carries internal names, so it is said plainly.', { focusAfter: 'result', html: nFocus(signPanel({ state: 'approved', value: LINE, invalid: true, after: refused('<b>Not saved.</b> This notice was signed while you were typing, and signed words cannot change. To change them it must go back to awaiting signature and be signed again.') })) })
add('OA-4/refused-unwordable', 'With this line the notice’s words no longer render: nothing was written.', { focusAfter: 'result', html: nFocus(signPanel({ value: 'Bring {bottle} to Hargrove.', invalid: true, after: refused('<b>Not saved.</b> With this line the notice’s words would no longer render, so nothing was written. A brace is not a word the notice can carry.') })) })
add('OA-4/flat-miss', 'A 404: the server’s flat miss, shown whole.', { focusAfter: 'result', html: nFocus(signPanel({ value: LINE, after: refused('no notice record is readable for that card from this seat — it may not exist, may belong to another campus, or may carry no notice yet. This refusal does not say which, deliberately.') })) })
add('OA-4/session-ended', 'A 401 while saving: the server’s sentence; the typed line kept; the sign-in offered.', { seat: 'out', focusAfter: 'result', html: nFocus(signPanel({ value: LINE, seat: 'out', after: refused(esc(SERVER401)) }), { below: signin('OA-4--typed-unsaved.html'), d: { out: true } }) })
add('OA-4/outcome-unknown', 'No reply: the screen says it does not know and re-reads the notice.', { focusAfter: 'result', html: nFocus(signPanel({ value: LINE, after: refused('<b>No reply came, so this screen does not know whether the line was saved.</b> Reading the notice again shows what the well holds; nothing is sent twice blind.') + '<p><button type="button" class="quiet" data-go="OA-4--saved-in-body.html">Read the notice again</button></p>' })) })

// ── a grave fold (DESIGN.md §5.6, candidate L404-413): the acts that inherit OA-10 ──
export function fold(summary, inner, open = false, id = '') {
  return `<div class="card grave"><details${open ? ' open' : ''}${id ? ` id="${id}"` : ''}><summary>${summary}</summary><div class="inner">${inner}</div></details></div>`
}

// ── OA-5 · withdraw a signed notice ────────────────────────────────────────
function wdAct(st = {}) {
  const missing = st.reason ? '' : 'a reason'
  return actBox(`${input({ id: 'wd-r', label: 'Why withdraw it, in your words', need: 'a reason', value: st.reason || '' })}
${hold({ id: 'wd', label: 'Hold to withdraw', small: `withdrawn by ${N} · reason required · sealed`, b: H('H-41'), wmeta: '143 in the bound audience — the recipient_count of the signed snapshot · nobody is told anything', armed: !missing, missing, next: 'OA-5--done.html' })}${st.after || ''}`)
}
const wdRow = (kick = W('S-34')) => `<div class="kicker notekick attn">${kick} · ${M('urgent')}</div><h2 class="escwho" id="h-row">N-3301 · signed by ${M('dean-rivera')} · ${M('6m ago')}</h2><div class="well draftwell">“${esc(BODY_WITH)}”</div><p class="terms"><b>143</b> people in the bound audience</p>`
const wdFocus = (act, open = true) => nFocus(wdRow(), { act: fold('▸ Withdraw this signed notice before it is sent', act, open) })
add('OA-5/absent', 'The notice is not signed-and-unsent: no control.', { inherits: 'OA-10', html: nFocus(`<div class="kicker notekick">live · ${M('notice_active')}</div><h2 class="escwho" id="h-row">N-3301</h2><div class="well draftwell">“${esc(BODY_WITH)}”</div>`) })
add('OA-5/rest', 'Folded open; a reason asked; what withdrawing does is his sentence.', { inherits: 'OA-10', html: wdFocus(wdAct()) })
add('OA-5/ready', 'Before the hold: nobody is reached, it cannot be sent afterwards, and the count it would have reached, with its basis.', { inherits: 'OA-10', html: wdFocus(wdAct({ reason: 'Hargrove Hall taps are also off; the line would send people to dry taps.' })) })
add('OA-5/done', 'The re-read shows the notice withdrawn before it flew; the ledger headline is his.', { inherits: 'OA-10', focusAfter: 'result', html: nFocus(wdRow(W('S-35')) + result(`The re-read shows ${W('S-35')}. The ledger’s new headline: ${W('S-38', undefined, 'b')}.`)) })
add('OA-5/refused-already-flew', 'The worker sent it first: not withdrawn; the screen shows the state the re-read returns and never says nobody was reached.', { inherits: 'OA-10', focusAfter: 'result', html: nFocus(`<div class="kicker notekick attn">going out now · ${M('dispatching')}</div><h2 class="escwho" id="h-row">N-3301</h2>` + refused('<b>Not withdrawn.</b> The notice left “signed, not yet sent” before the hold landed. The re-read shows it is going out now.')) })

// ── OA-6 · close a work order ──────────────────────────────────────────────
const woFacts = (state = 'linked') => `<div class="esckick">${M('late disposition')}</div><h2 class="escwho" id="h-row">wo-7731 · card C-2212</h2>
<div class="kv"><span class="k">${M('state')}</span><span class="v mono">${state}</span></div><div class="kv"><span class="k">${M('created_at')}</span><span class="v mono">2d ago</span></div><div class="kv"><span class="k">${M('local_close_causes')}</span><span class="v mono">none</span></div><div class="kv"><span class="k">${M('abandoned')}</span><span class="v mono">false</span></div>
<p class="termsmeta">Foreign cancellation is unknown; local closure is not a vendor receipt.</p>`
function woAct(cause = '', after = '') {
  const b = cause === 'done' ? 'The case moves to work done. Nothing is verified by this.' : cause ? 'The lease is released. The case does not move.' : 'Choose a cause: what this close does depends on it.'
  const her = cause === 'done' ? REG('R-8', 'her page after a done close', `<div class="well draftwell"><p>${W('S-49', 'The work you reported at Aspen Hall has been recorded as done.')}</p></div>`) : ''
  return actBox(`${select({ id: 'wo-c', label: `Cause · ${M('cause')}`, need: 'a cause', value: cause, options: ['done', 'released', 'cancelled'].map((x) => ({ v: x, t: x })) })}
${input({ id: 'wo-n', label: 'A note', optional: true })}${her}
${hold({ id: 'wo', label: 'Hold to close the work order', small: `closed by ${N} · sealed`, b, wmeta: cause === 'done' ? 'walks the resolve track to work_done and nothing past it' : 'releases the lease · moves no track', armed: !!cause, missing: 'a cause', next: 'OA-6--done.html' })}${after}`)
}
const woFocus = (act, state) => focus({ needs: NEEDS.workorder, why: 'wo-7731 · linked 2d ago · composed from the card’s late-disposition read · a claim until you act', what: 'card C-2212 · its work order', row: woFacts(state), act })
add('OA-6/absent', 'The work order is already closed: no control.', { inherits: 'AP-3', html: back + brief(NEEDS.workorder, 'wo-7731 · closed') + `<div class="card esccard"><div class="esc">${woFacts('closed')}</div></div>` + doors() })
add('OA-6/rest', 'No cause chosen, nothing preselected.', { inherits: 'AP-3', html: woFocus(woAct()) })
add('OA-6/ready-done', 'Cause done: the case moves to work done; nothing is verified; her page will say S-49.', { inherits: 'AP-3', html: woFocus(woAct('done')) })
add('OA-6/ready-released', 'Cause released: the lease is released; the case does not move.', { inherits: 'AP-3', html: woFocus(woAct('released')) })
add('OA-6/ready-cancelled', 'Cause cancelled: as released.', { inherits: 'AP-3', html: woFocus(woAct('cancelled')) })
add('OA-6/done', 'The route returned the cause and closed_by.', { inherits: 'AP-3', focusAfter: 'result', html: woFocus(result(`Closed: ${M('wo_id wo-7731')} · ${M('state closed')} · ${M('cause done')} · ${M('closed_by dean-rivera')}. This is a local close, not the vendor’s word.`), 'closed') })
add('OA-6/refused-already-closed', 'The store answers with a state tuple: the screen says plainly it is already closed.', { inherits: 'AP-3', focusAfter: 'result', html: woFocus(woAct('done', refused('<b>Not closed by you.</b> The re-read shows this work order is already closed.'))) })

// ── OA-7 · attest that the fix held ────────────────────────────────────────
const CODES = ['no_affected_person_identified', 'affected_people_unreachable', 'contact_would_create_safety_or_privacy_risk', 'effect_requires_instrumented_or_regulated_test', 'pre_service_no_person_yet', 'reporter_declined_and_no_sample_population']
const H44 = '[his sentence: the name of this lawful reason for attesting, as a seat reads it]'
function atAct(st = {}) {
  const v = st.full ? { c: 'effect_requires_instrumented_or_regulated_test', e: 'Opened the north door 20 times from the push plate and the ramp side; it opened in under 3 seconds each time.' } : {}
  const over = st.weak ? `${input({ id: 'at-o', label: `Override reason · ${M('override_reason')}`, need: 'an override reason', value: st.overV || '' })}<p class="escmeta">${H('H-42')}</p>` : ''
  const missing = [!v.c && 'a lawful reason', !v.e && 'the evidence', st.weak && !st.overV && 'an override reason'].filter(Boolean).join(', ')
  return actBox(`${select({ id: 'at-c', label: `Lawful reason · ${M('reason_code')}`, need: 'a lawful reason', value: v.c || '', options: CODES.map((c) => ({ v: c, key: 'H-44', t: `${H44} ${c}` })) })}
${input({ id: 'at-e', label: 'What was tested, how, and what was observed, in your words', need: 'the evidence', value: v.e || '' })}
<p class="termsmeta">whether this card needs an override reason · not served — the store says so if it does</p>
${over}
${REG('R-8', 'her page, and the ledger’s headline, after the attestation', `<div class="well draftwell"><p>${W('S-50', 'Your report about Aspen Hall is closed. The fix held.')}</p></div><p class="termsmeta">ledger headline, seated and not yet wired · ${W('S-59', 'Verified: the fix held, attested by dean-rivera.')}</p>`)}
${hold({ id: 'at', label: 'Hold to attest', small: `attested by ${N} · evidence required · sealed`, b: H('H-43'), wmeta: 'verified_resolved on this seat’s word — the floor, never the default where a person can be asked', armed: !missing, missing, next: 'OA-7--done.html' })}${st.after || ''}`)
}
const atRow = (resolve = 'work_done') => `<div class="esckick">${M(resolve)}</div><h2 class="escwho" id="h-row">C-2212 · Aspen Hall north entrance door</h2><p class="escmeta">${M('wo-7731 closed · cause done')}</p>`
const atFocus = (act, resolve) => focus({ needs: NEEDS.verify, why: 'C-2212 · work_done · composed from the card’s reads · a claim until you act', what: 'card C-2212 · verification', row: atRow(resolve), act })
add('OA-7/absent', 'The card is not at work done: no control.', { inherits: 'AP-3', html: back + brief(NEEDS.verify, 'C-2212 · routed') + `<div class="card esccard"><div class="esc">${atRow('routed')}</div></div>` + doors() })
add('OA-7/rest', 'No reason chosen, no evidence: each lawful reason is his sentence beside the raw code.', { inherits: 'AP-3', html: atFocus(atAct()) })
add('OA-7/ready', 'Code and evidence present: the case closes as verified on this seat’s word.', { inherits: 'AP-3', html: atFocus(atAct({ full: true })) })
add('OA-7/weakening', 'The store requires an override reason: a person-facing check is weakened to an operator’s word, and the weakening is recorded.', { inherits: 'AP-3', html: atFocus(atAct({ full: true, weak: true })) })
add('OA-7/done', 'verified_resolved.', { inherits: 'AP-3', focusAfter: 'result', html: atFocus(result(`Attested: ${M('resolve verified_resolved')} · ${M('by dean-rivera')}.`), 'verified_resolved') })
add('OA-7/refused-ask-stands', 'Refused because the reporter can still be asked: the lever is the ask, and the frame leads there.', { inherits: 'AP-3', focusAfter: 'result', html: atFocus(atAct({ full: true, after: refused('<b>Not attested.</b> The person who reported this can still be asked whether the fix held, and has not been. Attesting is the floor for when nobody can be asked.') + '<a class="quiet" href="OA-8--no-ask-askable.html">Open the ask</a>' })) })
add('OA-7/refused-not-work-done', 'The card moved while the operator typed.', { inherits: 'AP-3', focusAfter: 'result', html: atFocus(atAct({ full: true, after: refused('<b>Not attested.</b> The card is no longer at work done — it moved while you were typing. Nothing was written.') })) })

// ── OA-8 · ask the reporter whether the fix held ───────────────────────────
const askWords = REG('R-16', 'the words she is sent are bound at approval; no read serves them with the place filled, so the slot shows where it goes',
  `<div class="well draftwell"><p class="termsmeta">the text she receives</p><p>${W('S-53', 'If this is an emergency, call 911 or campus safety now. Campus follow-up about ⟨place, filled at approval⟩: the work you reported has been recorded as done. Open the link in this message to tell us whether it held. Reply STOP to opt out of routine texts.')}</p>
<p class="termsmeta">the page it opens</p><p>${W('S-54', 'You told us about ⟨place, filled at approval⟩. The work has been recorded as done. One question, from where you are:')}</p><p>${W('S-55')}</p><p>${W('S-56')}</p></div>`)
function askAct(st = {}) {
  const missing = st.reason ? '' : 'a reason'
  return actBox(`${input({ id: 'rb-r', label: H('H-45'), need: 'a reason', value: st.reason || '' })}${askWords}
${hold({ id: 'rb', label: H('H-45'), small: `approved by ${N} · reason required · sealed`, b: H('H-46'), wmeta: 'approved is not sent, and sent is not answered', armed: !missing, missing, next: 'OA-8--done.html' })}${st.after || ''}`)
}
const rbRow = (line = '') => `${atRow('work_done')}<p class="termsmeta">${M('ride_back')} · from the card’s holds read</p>${line}`
const rbFocus = (line, act = '') => focus({ needs: NEEDS.verify, why: 'C-2212 · work_done · composed from the card’s holds read · a claim until you act', what: 'card C-2212 · the ask', row: rbRow(line), act })
const askState = (state, extra = '', live = false) => `<p class="escmeta"${live ? ' role="status"' : ''}>${H('H-48', `state: ${state}`)}${extra}</p>`
add('OA-8/no-ask-askable', 'Work done, no ask yet, and she can be asked: the act is offered.', { inherits: 'AP-3', html: rbFocus(`<p class="escmeta">${H('H-45')}</p>`, '<a class="quiet" href="OA-8--rest.html">Open the ask</a>') })
add('OA-8/not-askable', 'One of five terms holds: no act; each term is his sentence beside the raw word.', {
  inherits: 'AP-3', html: rbFocus(`<p class="escmeta">this card · ${H('H-47', 'number_unmatched')}</p><p class="termsmeta">the five terms the store can answer</p><ul>${['not_fictional', 'not_work_done', 'number_unmatched', 'lapsed', 'ride_back_negatives'].map((t) => `<li class="escmeta">${H('H-47', t)}</li>`).join('')}</ul>`),
})
add('OA-8/ask-approved-unsent', 'Approved; nobody has been asked yet.', { inherits: 'AP-3', html: rbFocus(askState('approved', ` · ${M('unsent_until 07:00')}`)) })
add('OA-8/ask-sent-window-open', 'Sent — at most accepted by the gateway — and the window open.', { inherits: 'AP-3', html: rbFocus(askState('sent', ` · ${M('sent 3h ago')} · ${M('window_ends_at in 21h')}`) + `<p class="termsmeta">${W('S-10')}</p>`) })
add('OA-8/answered-yes', 'She said the fix held.', { inherits: 'AP-3', html: rbFocus(askState('answered', ` · ${M('answer yes')}`)) })
add('OA-8/answered-no', 'She said it did not: the work reopens.', { inherits: 'AP-3', html: rbFocus(askState('answered', ` · ${M('answer no')}`)) })
add('OA-8/answered-cant-tell', 'She chose the third answer: nothing is sealed; the window runs on.', { inherits: 'AP-3', html: rbFocus(askState('answered', ` · ${M('answer cant_tell')} · ${M('window_ends_at in 21h')}`)) })
add('OA-8/lapsed', 'The window ended unanswered: a new ask is refused, and so is attestation; what ends this card is not this screen’s act.', { inherits: 'AP-3', html: rbFocus(askState('lapsed')) })
add('OA-8/second-no-escalated', 'A second No; an escalation waits for a named human.', { inherits: 'AP-3', focusAfter: 'count', html: rbFocus(askState('answered', ` · ${M('answer no')} · ${M('second negative')} · ${M('escalation open')}`, true)) })
add('OA-8/rest', 'A reason is asked; the words she would be sent are shown with the place unfilled.', { inherits: 'AP-3', html: rbFocus('', askAct()) })
add('OA-8/ready', 'Before the hold: one person asked once, by text; the words shown are the words sent.', { inherits: 'AP-3', html: rbFocus('', askAct({ reason: 'She reported the door herself and uses it every day.' })) })
add('OA-8/done', 'The ask is approved, by this seat; the worker sends it.', { inherits: 'AP-3', focusAfter: 'result', html: rbFocus(result(`Approved: ${M('ask_id rb-118')} · ${M('approval_id apv-5521')} · ${M('state approved')} · ${M('approved_by dean-rivera')}. It is not sent yet.`)) })
add('OA-8/refused-open-ask', 'An ask is already open: the constraint’s name is not shown; the sentence is plain.', { inherits: 'AP-3', focusAfter: 'result', html: rbFocus('', askAct({ reason: 'She reported the door herself.', after: refused('<b>Not approved.</b> An ask is already open on this card. One ask at a time; nothing was approved.') })) })

// ── OA-9 · reopen a closed card ────────────────────────────────────────────
function roAct(st = {}) {
  const missing = st.reason ? '' : 'a reason'
  return actBox(`${input({ id: 'ro-r', label: 'What was found after it closed, in your words', need: 'a reason', value: st.reason || '' })}
${REG('R-8', 'her page after a reopen', `<div class="well draftwell"><p>${W('D-13')} ${D16}</p></div>`)}
${hold({ id: 'ro', label: 'Hold to reopen', small: `reopened by ${N} · reason required · sealed`, b: 'The closed case opens again under your name. Nothing is corrected by this alone.', wmeta: 'reopened_for_correction · writes card.reopened', armed: !missing, missing, next: 'OA-9--done.html' })}${st.after || ''}`)
}
const roRow = (base = 'resolved') => `<div class="esckick">${M(base)}</div><h2 class="escwho" id="h-row">C-2188 · Cedar Library stair light</h2><p class="escmeta">reached by its address, ${M('?card=C-2188')} · a closed card is on no list</p>`
const roFocus = (act, base) => focus({ needs: NEEDS.correct, why: 'C-2188 · resolved · composed from the card’s reads · a claim until you act', what: 'card C-2188', row: roRow(base), act })
add('OA-9/absent', 'The card is not closed: no control.', { inherits: 'OA-10', html: back + brief(NEEDS.correct, 'C-2188 · routed') + `<div class="card esccard"><div class="esc">${roRow('routed')}</div></div>` + doors() })
add('OA-9/rest', 'The fold open; a reason asked; her page after a reopen, quoted.', { inherits: 'OA-10', html: roFocus(fold('▸ Reopen this closed case for correction', roAct(), true)) })
add('OA-9/ready', 'Before the hold: the case opens again under this seat’s name; nothing is corrected by this alone.', { inherits: 'OA-10', html: roFocus(fold('▸ Reopen this closed case for correction', roAct({ reason: 'An appeal says the stair light is still out; the close recorded a fix that did not hold.' }), true)) })
add('OA-9/done', 'reopened_for_correction.', { inherits: 'OA-10', focusAfter: 'result', html: roFocus(result(`Reopened: ${M('base reopened_for_correction')} · by ${M('dean-rivera')}. Nothing is corrected yet; the correction is its own act.`) + '<a class="quiet" href="OA-10--rest.html">Open the correction</a>', 'reopened_for_correction') })
add('OA-9/refused-state', 'The store refused.', { inherits: 'OA-10', focusAfter: 'result', html: roFocus(fold('▸ Reopen this closed case for correction', roAct({ reason: 'The fix did not hold.', after: refused('the store refused this act — the card is not in a state where it is lawful. Nothing was written.') }), true)) })

export default F
