// frames-ho.mjs — OA-12: the open emergency handoffs, and the claim (a reference ceremony).
import { W, H, M, DRAFT, REG, NW, SEAT, esc, back, brief, doors, hold, input, refused, result, SERVER401, signin, NEEDS, HO, HO_ORDER, hoRow, hoCard, rail, room } from './parts.mjs'

const F = []
const add = (id, desc, o) => F.push({ id, desc, ...o })
const N = SEAT.name
const RQ = 'rq-7c1e-0385-a'
export const REASON = 'Campus Safety’s page to on-call never went out — no contact configured; I will call the hall’s duty phone now.'

const laneTop = back + REG('R-2', 'behind its door the handoffs card stands alone; the brief names a handoff first whenever one lacks a living owner',
  `<h1 class="stormbrief" id="lane">${H('H-57', null, 'span', 'class="needs"')}</h1>`)
const lane = (inner, count) => `<section aria-labelledby="lane">${hoCard(inner, count)}</section>`
const allRows = (o = {}) => HO_ORDER.map((n) => hoRow(n, { door: n === 398 ? false : (n === 385 ? 'OA-12--rest.html' : n === 412 ? 'OA-12--row-unowned.html' : 'OA-12--row-owner-left.html'), ...(o[n] || {}) })).join('')
const COUNT = () => H('H-59', '4')

add('OA-12/loading', 'Nothing: the shell is painted and the card renders nothing until the read lands.', { html: laneTop })
add('OA-12/calm', 'The read answered with no open handoff.', { html: laneTop + `<section aria-labelledby="lane">${H('H-58', null, 'p', 'class="esccalm"')}${DRAFT}</section>` + doors({ handoffs: 0, unowned: 0 }).replace(/0 open on this page · 0 without an active owner/, 'the read answered with none open') })
add('OA-12/rows', 'A count line with its basis; rows oldest first, as the read orders them; each row opens its one act.', { html: laneTop + lane(allRows(), COUNT()) + doors() })
add('OA-12/unreadable', 'The read failed: an amber admission, never calm.', { focusAfter: 'result', html: laneTop + `<section aria-labelledby="lane">${refused(`<b>the emergency handoffs could not be read from this seat</b> — ${W('S-26', 'the read failed (502)')}`)}${DRAFT}</section>` + doors() })
add('OA-12/noseat-read', '401: said in the card’s own words.', { seat: 'out', focusAfter: 'result', html: laneTop + `<section aria-labelledby="lane">${refused('<b>the emergency handoffs could not be read from this seat</b> — no operator is signed in — this card names people who may be in danger, so it answers only to a witnessed seat')}${DRAFT}</section>` + signin() + doors({ out: true }) })
add('OA-12/more', 'next_cursor is present: the count is this page’s, never a total.', {
  html: laneTop + lane(allRows() + `<p class="escmeta">More open handoffs wait beyond this page · ${M('next_cursor present')} · the count above is of these 4 only</p><a class="quiet" href="OA-12--rows.html">Read the next page</a>`, COUNT()) + doors(),
})
add('OA-12/row-unowned', 'Nobody owns it: the claim is offered.', { html: laneTop + lane(hoRow(412, { door: 'OA-12--rest.html' }), 'emergency_handoffs · ep-0412 · one of 4 on this page') + doors() })
add('OA-12/row-owned-active', 'An active operator owns it; the handle is shown; no claim.', { html: laneTop + lane(hoRow(398, { door: false }), 'emergency_handoffs · ep-0398 · one of 4 on this page') + doors() })
add('OA-12/row-owner-left', 'The owner left the directory: never shown as owned; the claim is offered again.', { html: laneTop + lane(hoRow(391, { door: 'OA-12--rest.html' }), 'emergency_handoffs · ep-0391 · one of 4 on this page') + doors() })
add('OA-12/row-deadline-missed', 'The first deadline was missed: amber, on that recorded fact.', { html: laneTop + lane(hoRow(385, { door: 'OA-12--rest.html' }), 'emergency_handoffs · ep-0385 · one of 4 on this page') + doors() })
add('OA-12/row-recovery-pending', 'A handoff a human had confirmed is open again: the raw words, nothing smoothed.', { html: laneTop + lane(hoRow(377, { door: false, kick: `${M('phase human_confirmed')} · ${M('recovery_pending true')}` }), 'emergency_handoffs · ep-0377') + doors() })
add('OA-12/row-many', 'Four at once: each its own claim and its own clock; the count said once.', { html: laneTop + lane(`<p class="escmeta">${H('H-66')}</p>` + allRows(), COUNT()) + doors() })

// ── the claim, on the one case the brief names first ───────────────────────
export function claimAct(st = {}) {
  const missing = st.reason ? '' : 'a reason'
  return `<div class="escact" data-act data-state="${st.locked ? 'locked' : 'open'}">
${input({ id: 'cl-r', label: H('H-64'), need: 'a reason', value: st.reason || '', locked: st.locked })}
<p class="termsmeta">${M('request_id ' + RQ)} · made by this screen, kept for a retry</p>
${hold({ id: 'cl', label: H('H-64'), small: H('H-64', N), b: H('H-65'), wmeta: 'sets owner_operator_id to this seat · phase, page and attempts unchanged', armed: !missing && !st.locked, missing, next: st.next || 'OA-12--sending.html', holding: st.holding, locked: st.locked, note: st.note })}
${st.after || ''}</div>`
}
export const whyFirst = `first by the record: ${HO[385].id} · first_deadline_missed_at ${HO[385].missed} · page_status unconfigured_contact · composed from the handoffs read at 02:10 · a claim until you act`
/** the room's one case: the brief names it and its act stands under it */
export function handoffCase(act, o = {}) {
  return `<div class="card esccard"><div class="escwhat" id="count" tabindex="-1">emergency_handoffs · ${HO[385].id} · one of 4 on this page</div>${hoRow(385, { door: false, act, kick: o.kick })}${DRAFT}</div>`
}
const claimFocus = (act, o = {}) => back + brief(NEEDS.handoff, whyFirst, { loud: true }) + REG('R-17', 'the handoffs card exists and stands first; none of it ruled', handoffCase(act, o)) + (o.below || '') + doors(o.d)
add('OA-12/noseat', 'No act: his lead clause, then his imperative.', { seat: 'out', html: claimFocus(`<p class="unsigned">Asking is free; acting signs your name. Sign in to ${H('H-67')}</p>`, { below: signin('OA-12--rest.html'), d: { out: true } }) })
add('OA-12/rest', 'A reason asked; the claim is ownership of the follow-through, never a statement that the person is safe.', { html: claimFocus(claimAct()) })
add('OA-12/ready', 'Reason typed: what is owned, under whose name, and what it is not — before the hold.', { html: claimFocus(claimAct({ reason: REASON })) })
add('OA-12/holding', 'Space is held; the ring fills; nothing is sent until it completes.', { html: claimFocus(claimAct({ reason: REASON, holding: true })) })
add('OA-12/released-early', 'Released early: nothing sent; the words remain.', { html: claimFocus(claimAct({ reason: REASON })) })
add('OA-12/sending', 'The request left with its request_id; no reply yet.', { focusAfter: 'cl-m', html: claimFocus(claimAct({ reason: REASON, locked: true })) })
const ownedRow = { 385: {} }
add('OA-12/done', 'The returned episode names this seat as owner.', {
  focusAfter: 'result',
  html: back + brief(NEEDS.room, 'the brief re-read after the claim · first now: the unreached · a claim until you act')
    + `<div class="card esccard"><div class="escwhat">emergency_handoffs · ${HO[385].id}</div>${hoRow(385, { door: false, kick: H('H-61', 'owner_status: active'), extra: result(`Claimed: ${M(HO[385].id)} · ${M('owner_handle dean-rivera')} · ${M('owner_status active')} · ${M('phase manual_required')}. You own its follow-through; the record says nothing more than that.`) })}${DRAFT}</div>` + doors({ unowned: 2 }),
})
add('OA-12/refused-already-owned', 'Another seat claimed it first: the server’s message, and the re-read shows who.', { focusAfter: 'result', html: claimFocus(claimAct({ reason: REASON, after: refused('This handoff already has an active owner.') + `<p class="escmeta">the re-read · owner ${M('r-okafor')} · ${M('owner_status active')}</p>` })) })
add('OA-12/refused-no-open-task', 'Nothing left to claim.', { focusAfter: 'result', html: claimFocus(claimAct({ reason: REASON, after: refused('This handoff no longer has an open task to claim.') })) })
add('OA-12/flat-miss', 'A 404: the server’s message, shown whole.', { focusAfter: 'result', html: claimFocus(claimAct({ reason: REASON, after: refused('No handoff record is available.') })) })
add('OA-12/session-ended', 'A 401: nothing recorded; the typed reason kept; the sign-in offered.', { seat: 'out', focusAfter: 'result', html: claimFocus(claimAct({ reason: REASON, locked: true, note: 'Not sent. Your words are kept here.', after: refused(esc(SERVER401)) }), { below: signin('SE-1--signed-in-again.html'), d: { out: true } }) })
add('OA-12/result-not-confirmed', 'A 503: the result is not confirmed. The same request_id is kept, the read is taken again, and the same request is offered — never a new one for the same press.', {
  focusAfter: 'result',
  html: claimFocus(claimAct({ reason: REASON, next: 'OA-12--second.html', after: refused('<b>The claim may or may not have landed.</b> The server answered: The result is not confirmed. Read or replay this request identifier.') + `<p class="escmeta">this screen keeps ${M(RQ)} · the hold above now replays that same request — it cannot claim twice</p><p><button type="button" class="quiet" data-go="OA-12--second.html">Read the handoff again</button></p>` })),
})
add('OA-12/second', 'The same request replayed: the same episode came back; nothing changed.', {
  focusAfter: 'result',
  html: back + brief(NEEDS.room, 'the brief re-read · a claim until you act')
    + `<div class="card esccard"><div class="escwhat">emergency_handoffs · ${HO[385].id}</div>${hoRow(385, { door: false, kick: H('H-61', 'owner_status: active'), extra: result(`The replay of ${M(RQ)} returned the same episode: owner ${M('dean-rivera')}. Nothing changed. A later claim by another seat would be refused: This handoff already has an active owner.`) })}${DRAFT}</div>` + doors({ unowned: 2 }),
})

export default F
