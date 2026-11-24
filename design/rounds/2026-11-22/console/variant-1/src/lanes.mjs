// (b·12) The emergency handoffs card, and (c) the last inch with taking.
// Both acts stand ON THE ROW in this variant, and that is the thesis applied,
// not an exception to it: the act stands where its evidence is on screen, and
// for a claim or a take the whole evidence is the row the read serves.
import { frame, page, mast, R30, SERVER_401, signin } from './common.mjs'
import { HANDOFFS, FOLLOWUPS, WHY, esc, W, H, MARK, mono, reg, nowire, SEAT, hold, field, refused } from './parts.mjs'

const surface = (fid, inner, o = {}) => `<div class="surface">${mast(fid, o)}${inner}</div>`

// ═════════════════════════ OA-12 · emergency handoffs ═══════════════════════
export const R17 = () => reg('R-17', 'the emergency-handoffs card exists, in the Escalations grammar, and stands first in the room (R-2). A row is amber only on first_deadline_missed_at, a recorded fact. A refusal arrives as {code, message}; this card shows the message, and the build needs a reader for that object. Each claim stands on its row, under the handoff’s own record (its attempts and deadlines), with the door to the card’s room beside it.')
const KICK = { unassigned: 60, active: 61, disabled: 62 }
const RQ = (h) => `rq-${h.ep.slice(3)}-7c2e`

function claimAct(fid, h, { seat = true, reason = '', armed = false, state = '', after = '', next = '#OA-12--sending', disabled = false, missing = 'Not armed: no reason is typed.' } = {}) {
  if (!seat) return `<div class="escact">${W('D-17', { tag: 'p', cls: 'unsigned', html: `Asking is free; acting signs your name. Sign in to ${H(67)}.` })}</div>`
  return `<div class="escact">${field(fid, 'reason', H(64), { value: reason, disabled })}`
    + `<p class="termsmeta">request_id ${esc(RQ(h))} · made by this screen · kept for a retry</p>`
    + hold(fid, { label: H(64), small: `${H(64)} · ${esc(SEAT.name)}`, consequence: H(65, { tag: 'b' }), wmeta: 'ownership of the follow-through · never a reach, never a person safe', needs: [`${fid}-reason`], armed, state, next, missing: armed ? '' : missing })
    + after + `</div>`
}
/** One handoff row: kicker (his) + the raw words, the machine identity, the record, the claim. */
export function handoffRow(fid, h, { act = null, kickN = null, extra = '', door = true } = {}) {
  const n = kickN ?? (h.missed ? 63 : KICK[h.status])
  const loud = !!h.missed
  return `<div class="esc${loud ? ' high' : ''}" id="${fid}-row">`
    + `<div class="esckick">${H(n)} ${mono(n === 63 ? 'first_deadline_missed_at' : h.status)}</div>`
    + `<div class="escwho">${esc(h.ep)} · ${esc(h.card)}</div>`
    + `<div class="escwhy">${mono('phase: ' + h.phase)}${h.page ? ' · ' + mono('page_status: ' + h.page) : ''}</div>`
    + `<div class="escmeta">origin ${mono(h.originAt)} · ${mono(h.origin)} ago · first due ${mono(h.due)}`
    + (h.missed ? ` · first deadline missed ${mono(h.missedAt)}` : '')
    + ` · owner ${mono(h.owner ? `${h.owner} (${h.status})` : 'none')}</div>`
    + `<ul class="escmeta">${h.attempts.map(([st, at, c], i) => `<li>attempt ${i + 1} · ${mono(st)} · ${mono(c)} · ${mono(at)}</li>`).join('')}</ul>`
    + extra
    + (act ?? '')
    + (door ? `<div class="rowdoor"><a class="quiet" href="#OA-12--rows">Open the case-room</a><span class="escmeta">${mono('?card=' + h.card)}</span></div>` : '')
    + `</div>`
}
function handoffsCard(fid, { rows = HANDOFFS, acts = {}, count = null, inner = null, r17 = true, extraTop = '' } = {}) {
  const head = count ?? `${rows.length} · ${H(59)}`
  const body = inner ?? `<div class="card esccard"><div class="escwhat" id="${fid}-count" tabindex="-1">${head}</div>${extraTop}`
    + rows.map((h, i) => handoffRow(`${fid}-${i}`, h, { act: acts[h.ep] ?? (h.status !== 'active' ? claimAct(`${fid}-${i}`, h) : '') })).join('') + MARK() + `</div>`
  return `<section class="handoffs" aria-labelledby="${fid}-hname">${H(57, { tag: 'p', cls: 'lanename', attrs: `id="${fid}-hname"` })}${r17 ? R17() : ''}${body}</section>`
}
export { handoffsCard }

export function handoffsPage() {
  const F = []
  const O = (st, title, why, body, o = {}) => F.push(frame({ inv: `OA-12/${st}`, title, why, body, ...o }))
  const h1 = HANDOFFS[0]
  const one = (fid, act, o = {}) => handoffsCard(fid, { rows: [h1], count: `4 · ${H(59)}`, acts: { [h1.ep]: act }, ...o })
  const REASON = 'On duty at the Campus Safety desk; I will call the contact on the card now.'

  O('loading', 'Before the read lands', 'Nothing renders. No spinner.', surface('o12l', `<section class="handoffs" aria-label="Emergency handoffs, not yet read"></section>`))
  O('calm', 'No emergency handoff is open', 'One sentence in the calm voice, his to write (H-58).', surface('o12c', `<section class="handoffs" aria-labelledby="o12c-hname">${H(57, { tag: 'p', cls: 'lanename', attrs: 'id="o12c-hname"' })}${H(58, { tag: 'p', cls: 'esccalm' })}${MARK()}</section>`))
  O('rows', 'Four open handoffs, oldest first', 'A count line with its basis; rows in the read’s order. Each row carries its own record and its own claim; the one whose first deadline was missed is amber on that recorded fact.',
    surface('o12r', handoffsCard('o12r', { rows: [HANDOFFS[3], HANDOFFS[2], HANDOFFS[1], HANDOFFS[0]] })))
  O('unreadable', 'The handoffs could not be read', 'An amber admission, never calm.', surface('o12u', `<section class="handoffs" aria-labelledby="o12u-hname">${H(57, { tag: 'p', cls: 'lanename', attrs: 'id="o12u-hname"' })}<p class="escrefused" role="status"><b>the emergency handoffs could not be read from this seat</b> — ${W('S-26', { fill: { 'r.status': '502' } })}</p>${MARK()}</section>`))
  O('noseat-read', 'Nobody is signed in: the read answered 401', 'Said as the last inch says it, in its shape (S-25).', surface('o12n', `<section class="handoffs" aria-labelledby="o12n-hname">${H(57, { tag: 'p', cls: 'lanename', attrs: 'id="o12n-hname"' })}<p class="escrefused" role="status"><b>the emergency handoffs could not be read from this seat</b> — no operator is signed in — this read answers only to a witnessed seat</p>${MARK()}</section>`, { seat: false }))
  O('more', 'More than this page holds', 'next_cursor is present. The count line says what this page holds and that more exist; it does not claim a total.',
    surface('o12m', handoffsCard('o12m', { rows: [HANDOFFS[0]], count: `first 50 on this page · ${H(59)} · the read holds more beyond this page`, extraTop: `<div class="rowdoor"><button type="button" class="quiet" data-go="#OA-12--rows">Read the next page</button><span class="escmeta">${mono('next_cursor')} present</span></div>` })))
  O('row-unowned', 'Nobody has claimed it', 'owner_status is unassigned. The claim is offered on the row, under its record.', surface('o12a', one('o12a', claimAct('o12a', h1))))
  O('row-owned-active', 'A named seat owns it', 'An active operator owns it; the handle is shown. No claim.',
    surface('o12b', handoffsCard('o12b', { rows: [HANDOFFS[1]], count: `4 · ${H(59)}` })))
  O('row-owner-left', 'Its owner left the directory', 'owner_status is disabled: the row does not read as owned by someone present, and the claim is offered again.',
    surface('o12d', handoffsCard('o12d', { rows: [HANDOFFS[2]], count: `4 · ${H(59)}`, acts: { [HANDOFFS[2].ep]: claimAct('o12d-0', HANDOFFS[2]) } })))
  O('row-deadline-missed', 'Its first deadline was missed', 'first_deadline_missed_at holds a time: amber, on that recorded fact, with the word that says why. page_status is shown raw.',
    surface('o12e', handoffsCard('o12e', { rows: [HANDOFFS[3]], count: `4 · ${H(59)}` })))
  const rec = { ep: 'ep-0088', card: 'crd-4466', status: 'unassigned', phase: 'human_confirmed', origin: '2h', originAt: '00:02', due: '00:12', attempts: [['observed', '00:03', 'c-1']] }
  O('row-recovery-pending', 'Open again: a human had confirmed it', 'recovery_pending is true on a handoff a human had confirmed. Raw words; nothing composed.',
    surface('o12p', handoffsCard('o12p', { rows: [rec], count: `5 · ${H(59)}`, acts: { [rec.ep]: claimAct('o12p-0', rec) } }).replace(`<div class="escwhy">${mono('phase: human_confirmed')}</div>`, `<div class="escwhy">${mono('phase: human_confirmed')} · ${mono('recovery_pending: true')} · open again</div>`)))
  O('row-many', 'Several at once', 'Four at once: the count is said once, his line for it stands above (H-66), and each episode keeps its own claim and its own clock.',
    surface('o12y', handoffsCard('o12y', { rows: [HANDOFFS[3], HANDOFFS[2], HANDOFFS[1], HANDOFFS[0]], extraTop: H(66, { tag: 'p', cls: 'escwhy' }) })))
  O('noseat', 'Nobody is signed in: no claim', 'No act, and no disabled button in its place: his lead clause, then his imperative (H-67).', surface('o12s', one('o12s', claimAct('o12s', h1, { seat: false })), { seat: false }))
  O('rest', 'The claim at rest', 'A reason is asked. The hold is not armed and says what is missing.', surface('o12t', one('o12t', claimAct('o12t', h1) + R30())))
  O('ready', 'Ready: ownership, and what it is not', 'Before the hold: this seat owns the follow-through (H-65); the line under it says it is never a reach and never a person safe; the name is the session’s.',
    surface('o12y2', one('o12y2', claimAct('o12y2', h1, { reason: REASON, armed: true }))), { nav: [['hold: sending', '#OA-12--sending'], ['let go early', '#OA-12--released-early']] })
  O('holding', 'Holding', 'The ink ring fills over 900ms; nothing is sent until it completes.', surface('o12h', one('o12h', claimAct('o12h', h1, { reason: REASON, armed: true, state: 'holding' }))))
  O('released-early', 'Released early', 'Nothing was sent; the reason stays typed.', surface('o12x', one('o12x', claimAct('o12x', h1, { reason: REASON, armed: true }))))
  O('sending', 'Sending', 'The request left with its request_id; the field is disabled; one status line.', surface('o12g', one('o12g', claimAct('o12g', h1, { reason: REASON, armed: true, state: 'sending', disabled: true }))),
    { nav: [['200', '#OA-12--done'], ['409 owned', '#OA-12--refused-already-owned'], ['409 no task', '#OA-12--refused-no-open-task'], ['404', '#OA-12--flat-miss'], ['401', '#OA-12--session-ended'], ['503 not confirmed', '#OA-12--result-not-confirmed']] })
  const mine = { ...h1, status: 'active', owner: 'dean-rivera' }
  O('done', 'Done: the returned episode names this seat', 'The row re-reads: owned by this seat, active. It says nothing about the person’s safety. Focus goes to the result on the row.',
    surface('o12o', handoffsCard('o12o', { rows: [mine], count: `4 · ${H(59)}`, acts: { [mine.ep]: `<p class="result" role="status" id="o12o-msg" tabindex="-1">The claim landed: the route returned ${mono('ep-0091')} with owner ${mono('dean-rivera')}, ${mono('active')}.</p>` } })), { focusAfter: 'o12o-msg' })
  O('refused-already-owned', 'Refused: it already has an active owner', 'SERVER 409, its message shown whole. The re-read shows who: r-okafor claimed it first.',
    surface('o12q', handoffsCard('o12q', { rows: [{ ...h1, status: 'active', owner: 'r-okafor' }], count: `4 · ${H(59)}`, acts: { [h1.ep]: refused('This handoff already has an active owner.', 'o12q-msg') } })), { focusAfter: 'o12q-msg' })
  O('refused-no-open-task', 'Refused: no open task to claim', 'SERVER 409, message shown whole. The row stays as the re-read shows it.',
    surface('o12w', one('o12w', claimAct('o12w', h1, { reason: REASON, armed: true, after: refused('This handoff no longer has an open task to claim.', 'o12w-msg') }))), { focusAfter: 'o12w-msg' })
  O('flat-miss', 'Flat miss', 'SERVER 404, message shown whole.', surface('o12f', one('o12f', claimAct('o12f', h1, { reason: REASON, armed: true, after: refused('No handoff record is available.', 'o12f-msg') }))), { focusAfter: 'o12f-msg' })
  O('session-ended', 'The session ended during the claim', 'SERVER 401. Nothing was recorded; the reason is kept; the sign-in card is offered. The same request_id survives for the replay after sign-in.',
    surface('o12z', one('o12z', claimAct('o12z', h1, { reason: REASON, armed: false, missing: 'Not armed: no operator is signed in. Sign in below; your reason and this request stay here.', after: refused(SERVER_401, 'o12z-msg') + signin('o12z') })), { seat: false }), { focusAfter: 'o12z-msg' })
  O('result-not-confirmed', 'The result is not confirmed', 'SERVER 503. The screen re-reads, keeps the same request_id and offers the same request again, through the same hold; it never mints a new one for the same press.',
    surface('o12k', one('o12k', claimAct('o12k', h1, { reason: REASON, armed: true, next: '#OA-12--second', after: refused(`The claim’s result is not confirmed. The handoffs were read again and this one still shows no owner. Hold again to replay the same request, ${mono(RQ(h1))}; a replay changes nothing if the first one landed.`, 'o12k-msg') }))), { focusAfter: 'o12k-msg' })
  O('second', 'The same request, replayed', 'The same episode comes back and nothing changes. A different seat’s later claim would be refused-already-owned.',
    surface('o12v', handoffsCard('o12v', { rows: [mine], count: `4 · ${H(59)}`, acts: { [mine.ep]: `<p class="result" role="status" id="o12v-msg" tabindex="-1">Replayed ${mono(RQ(h1))}: the same episode came back, owner ${mono('dean-rivera')}. Nothing changed.</p>` } })), { focusAfter: 'o12v-msg' })

  page('handoffs.html', {
    title: 'Emergency handoffs — variant 1, the room',
    h1: 'The emergency handoffs card',
    intro: `<p>The nearest thing in this round to the person in harm’s way. The claim stands on the row, under the handoff’s own record; the door opens the card’s room for everything else. <a href="states.html">Every state</a>.</p>`,
    frames: F,
  })
  return F.length
}

// ═════════════════════════ FU · the last inch, with taking ══════════════════
export const R18 = (extra = '', inner = '') => reg('R-18', 'taking a follow-up, as this variant reads the decision: one recorded act by a signed-in seat, a hold with no reason (the built precedent for an act with no reason is the hold alone); the row then shows who has it and since when, on its own line, apart from the notice’s desk. None of it is on the wire: the record learns who closed a follow-up, never who has it.' + extra, inner)

/** The built close (R4a), byte for byte in its words. */
function closeAct(fid, { seat = true, reason = '', armed = false, state = '', next = '#FU-3--close-by-taker' } = {}) {
  if (!seat) return `<div class="escact">${W('S-12', { tag: 'p', cls: 'unsigned' })}</div>`
  return `<div class="escact"><label class="reasonlabel" for="${fid}-walk">${W('S-13')}</label><input id="${fid}-walk" class="reasonin" value="${esc(reason)}" autocomplete="off">`
    + hold(`${fid}-c`, { label: W('S-14'), small: W('S-15', { fill: { 'seat.display_name': SEAT.name } }), consequence: W('S-16', { tag: 'b' }), wmeta: W('S-17'), needs: [`${fid}-walk`], armed, state, next, missing: armed ? '' : 'Not armed: no reason is typed.' })
    + `</div>`
}
/** The take (FU-2): the hold alone, no reason. */
function takeAct(fid, { state = '', after = '', next = '#FU-2--sending', armed = true, missing = '' } = {}) {
  return nowire(`<div class="escact">` + hold(`${fid}-t`, { label: H(70), small: `taken by ${esc(SEAT.name)}`, consequence: H(71, { tag: 'b' }), wmeta: 'a name on the task · the task stays open · never a reach', armed, state, next, missing }) + after + `</div>`, 'div')
}
/** One follow-up row: as built, plus who has it (or that nobody does), on its own line. */
export function fuRow(fid, f, { seat = true, taken = f.taken, left = f.left, take = 'offer', close = {}, extra = '', pastTime = false } = {}) {
  const tk = taken
    ? `<div class="escmeta">${nowire(`${H(69)} ${mono(taken[0])} · since ${mono(taken[1])}${left ? ` · ${mono('owner_status: disabled')} — left the directory` : ''}`)}</div>`
    : `<div class="escmeta">${nowire(pastTime ? `${H(72)} · ${mono('stale · once for ntc-3907-a')}` : H(68))}</div>`
  const showTake = seat && take === 'offer' && (!taken || left)
  return `<div class="esc${f.high ? ' high' : ''}" id="${fid}">`
    + `<div class="esckick">${W('S-18', { html: f.high ? 'high need · unreached' : 'unreached' })}</div>`
    + `<div class="escwho">${esc(f.ref)}</div>`
    + `<div class="escwhy">${W(WHY[f.reason])}</div>`
    + `<div class="escmeta">${W('S-19')} ${mono('seat-loop-desk')} · ${mono('urgent')} ${W('S-22')} ${mono('40m')}</div>`
    + tk + extra
    + (showTake ? takeAct(fid) : (typeof take === 'string' && take !== 'offer' && take !== 'none' ? take : ''))
    + closeAct(fid, { seat, ...close })
    + `</div>`
}
export function lastInch(fid, { rows = FOLLOWUPS, rowOpts = {}, count = null, seat = true, index = false, inner = null, r18 = true } = {}) {
  const body = inner ?? (`<div class="card esccard"><div class="escwhat" id="${fid}-count" tabindex="-1">${count ?? rows.length} ${W('S-23')}</div>`
    + (index ? `<nav aria-label="Jump to a follow-up" class="escmeta">Jump to: ${rows.map((f, i) => `<a href="#${fid}-r${i}">${esc(f.ref)}</a>`).join(' · ')}</nav>` : '')
    + rows.map((f, i) => fuRow(`${fid}-r${i}`, f, { seat, ...(rowOpts[f.ref] || {}) })).join('') + MARK() + `</div>`)
  return `<section class="escalations" aria-label="${esc(W('S-28').replace(/<[^>]+>/g, ''))}">`
    + (r18 ? R18(index ? ' In a storm the card opens with a list of links to each row, so a keyboard user reaches any person without passing through every act before it.' : '', body) : body)
    + `</section>`
}

export function lastInchPage() {
  const F = []
  const U = (item, st, title, why, body, o = {}) => F.push(frame({ inv: `${item}/${st}`, title, why, body, ...o }))
  const [wren, okafor, nadia, tam, r5] = [FOLLOWUPS[0], FOLLOWUPS[1], FOLLOWUPS[2], FOLLOWUPS[3], FOLLOWUPS[4]]
  const card = (fid, f, opts = {}, o = {}) => lastInch(fid, { rows: [f], count: 12, rowOpts: { [f.ref]: opts }, ...o })
  const WALK = 'Called her at the Hargrove desk number and she has the update.'

  U('FU-1', 'untaken', 'Nobody has taken it', 'The row as built, plus that fact, on its own line under the notice’s desk. The take stands above the built close.', surface('fu1a', card('fu1a', r5)))
  U('FU-1', 'untaken-high-need', 'High need, untaken', 'As built: the loud kicker, amber on the wire’s high_need. Her follow-up already pages the on-call; taking is still offered.', surface('fu1b', card('fu1b', wren)))
  U('FU-1', 'taken-by-me', 'This seat has it', 'Since a time shown as an elapsed age. No take; the built close stands.', surface('fu1c', card('fu1c', r5, { taken: ['dean-rivera', '4m'] })))
  U('FU-1', 'taken-by-other', 'A colleague has it', 'The handle in mono and since when. This variant does not offer the take; the close stays offered, so a person never waits on a colleague’s absence. That is R-18’s question, read here.', surface('fu1d', card('fu1d', okafor, { take: 'none' })))
  U('FU-1', 'taken-holder-left', 'The seat that took it has left', 'The row does not go on saying a person has it as if they were there: it says the holder left, and offers the take again.', surface('fu1e', card('fu1e', tam)))
  U('FU-1', 'untaken-past-time', 'Untaken past the campus’s time', 'The stale signal fires once for the notice, not once per person. Not amber: no mark is served.', surface('fu1f', card('fu1f', r5, { pastTime: true })))
  U('FU-1', 'many', 'Twelve at once, on one notice', 'The count line is the seated S-23. Every person stays a row. A jump list lets a keyboard user reach any row without walking every act before it.',
    surface('fu1g', lastInch('fu1g', { index: true })))

  const R = (fid, o = {}) => card(fid, r5, o)
  U('FU-2', 'noseat', 'Nobody is signed in', 'S-12 already stands for the close; the take adds no second sentence and is not offered.', surface('fu2a', R('fu2a', { seat: false }), { seat: false }))
  U('FU-2', 'rest', 'The take, offered', 'A hold alone. Before the act: a named human has it, and nobody has been reached by this (H-71).', surface('fu2b', R('fu2b')), { nav: [['hold: sending', '#FU-2--sending'], ['let go early', '#FU-2--released-early']] })
  U('FU-2', 'holding', 'Holding', 'The ring fills over 900ms.', surface('fu2c', R('fu2c', { take: takeAct('fu2c-r0', { state: 'holding' }) , taken: null })))
  U('FU-2', 'released-early', 'Released early', 'Nothing was sent.', surface('fu2d', R('fu2d')))
  U('FU-2', 'sending', 'Sending', 'One status line; no spinner.', surface('fu2e', R('fu2e', { take: takeAct('fu2e-r0', { state: 'sending' }) })),
    { nav: [['200', '#FU-2--done'], ['409', '#FU-2--refused-already-taken'], ['401', '#FU-2--session-ended'], ['no answer', '#FU-2--outcome-unknown']] })
  U('FU-2', 'done', 'Done: the row shows this seat has it', 'The re-read shows who and since when. It says nothing about reaching her. Focus goes to the row’s new line.',
    surface('fu2f', R('fu2f', { taken: ['dean-rivera', '0m'], extra: `<p class="result" role="status" id="fu2f-msg" tabindex="-1">${nowire(`You have ${mono('loop-res-05')}’s follow-up now.`)}</p>` })), { focusAfter: 'fu2f-msg' })
  U('FU-2', 'refused-already-taken', 'Refused: a colleague took it first', 'The refusal names the operator, never the person. The row re-reads to show who has it.',
    surface('fu2g', R('fu2g', { taken: ['ops-lead', '0m'], take: 'none', extra: nowire(refused(`${mono('ops-lead')} took this follow-up first. Nothing was recorded for you.`, 'fu2g-msg'), 'div') })), { focusAfter: 'fu2g-msg' })
  U('FU-2', 'session-ended', 'The session ended during the take', 'SERVER 401; nothing recorded; the sign-in card offered in place.',
    surface('fu2h', R('fu2h', { seat: false, take: takeAct('fu2h-r0', { armed: false, missing: 'Not armed: no operator is signed in. Sign in below.', after: refused(SERVER_401, 'fu2h-msg') + signin('fu2h') }) }), { seat: false }), { focusAfter: 'fu2h-msg' })
  U('FU-2', 'outcome-unknown', 'No answer came back', 'The screen claims neither outcome and offers no blind second take; it reads again and shows what the record holds.',
    surface('fu2i', R('fu2i', { take: nowire(`<div class="escact">${refused('No answer came back. The take may or may not have been recorded, and this screen does not know which. It will not send it again.', 'fu2i-msg')}<div class="actrow"><button type="button" class="quiet" data-go="#FU-2--done">Read again</button></div></div>`, 'div') })), { focusAfter: 'fu2i-msg' })
  U('FU-2', 'second', 'Pressed again by the same seat', 'Nothing changes; the row already says this seat has it, and no take is offered.', surface('fu2j', R('fu2j', { taken: ['dean-rivera', '1m'], extra: `<p class="result" role="status" id="fu2j-msg" tabindex="-1">${nowire('Nothing changed: this follow-up is already yours.')}</p>` })), { focusAfter: 'fu2j-msg' })

  U('FU-3', 'close-by-taker', 'The seat that has it closes it', 'The built ceremony, unchanged: S-13, S-14, S-15, S-16, S-17.',
    surface('fu3a', card('fu3a', r5, { taken: ['dean-rivera', '12m'], close: { reason: WALK, armed: true } })))
  U('FU-3', 'close-by-other', 'Another seat closes what a colleague has', 'Whether that is allowed, and what the taker is told, is R-18. The frame shows the question, not an answer: the built close stands as built.',
    surface('fu3b', card('fu3b', okafor, { take: 'none', extra: reg('R-18', 'may a seat close a follow-up that ops-lead has taken, and is ops-lead told? Today the close route accepts any signed-in seat and records who closed it; nothing here changes that.') })))

  page('lastinch.html', {
    title: 'The last inch — variant 1, the room',
    h1: 'The last inch, with taking',
    intro: `<p>The ruled surface, unchanged in every seated word; new lines on each row say who has the follow-up, apart from the notice’s desk. <a href="states.html">Every state</a>.</p>`,
    frames: F,
  })
  return F.length
}
