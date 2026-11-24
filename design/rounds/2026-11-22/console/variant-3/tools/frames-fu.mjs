// frames-fu.mjs — (c) taking a follow-up for an unreached person: FU-1 to FU-3.
// The last inch is a ruled surface: every built sentence stays as built; what
// this round adds wears the DRAFT mark and the R-18 mark.
import { W, H, M, DRAFT, REG, NW, SEAT, esc, back, brief, doors, refused, result, SERVER401, signin, NEEDS, LI, liRow, liCard, takeAct, hold } from './parts.mjs'

const F = []
const add = (id, desc, o) => F.push({ id, desc, ...o })
const P = (ref) => LI.find((p) => p.ref === ref)
const why = (p) => `${p.ref} · notice N-3301 · waiting ${p.wait} · composed from the last inch read · a claim until you act`
const fuFocus = (p, row, o = {}) => back + brief(NEEDS.followup, why(p), { loud: !!p.high }) + liCard(row, '12', true) + (o.below || '') + doors(o.d)
const r05 = P('loop-res-05')

add('FU-1/untaken', 'Nobody has taken it: the built row, plus that fact.', { html: fuFocus(r05, liRow(r05, { takeOpts: { next: 'FU-2--sending.html' } })) })
add('FU-1/untaken-high-need', 'As built, loud in amber; it already pages the on-call; taking is still offered.', { html: fuFocus(P('loop-wren'), liRow(P('loop-wren'), { takeOpts: { next: 'FU-2--sending.html' } })) })
const r06 = { ...P('loop-res-06') }
add('FU-1/taken-by-me', 'This seat has it, since a time shown as elapsed age; the close act stands as built.', { html: fuFocus(r06, liRow(r06, { taken: ['dean-rivera', '3m'] })) })
add('FU-1/taken-by-other', 'A colleague has it — handle and since when; whether this seat may still take or close it is his question.', {
  html: fuFocus(P('loop-okafor'), liRow(P('loop-okafor'), { extra: REG('R-18', 'may another seat close or take what a colleague has taken, and is the colleague told? Today any seat may close; this frame keeps the built close and asks', '') })),
})
add('FU-1/taken-holder-left', 'The seat that took it has left the directory: the row stops saying a person has it as if they were there; taking is offered again.', {
  html: fuFocus(P('loop-tam'), liRow(P('loop-tam'), {
    takenHtml: REG('R-18', 'who has a follow-up, and that the taker has left, are not on the wire', NW(`<p class="escmeta">${H('H-69')} · ${M('loop-night')} · since ${M('30m')} · ${M('left the directory')} — nobody present has this follow-up</p>`, 'div')),
    take: true, taken: null, takeOpts: { next: 'FU-2--sending.html' },
  })),
})
add('FU-1/untaken-past-time', 'Untaken past the campus’s time: one stale signal for the notice, not one per person; not amber, because no mark is served.', {
  html: fuFocus(P('loop-res-07'), liRow(P('loop-res-07'), { takenHtml: REG('R-18', 'the campus’s time for taking, and its mark, are not served', NW(`<p class="escmeta">${H('H-72')} · ${M('stale signal: once, for notice N-3301')}</p>`, 'div')) })),
})
// the many: twelve rows, each a row; a list at the top lets a keyboard reach any row without passing every act before it
const ordered = [...LI].sort((a, b) => (b.high ? 1 : 0) - (a.high ? 1 : 0))
const rowNav = REG('R-24', 'a list of the rows at the top of a ruled card, so a keyboard reaches any person without passing through every act before them',
  `<nav aria-label="People on this card"><ul class="doors">${ordered.map((p) => `<li><a href="#h-${p.task}">${p.ref}</a>${p.high ? ' · high need' : ''}${p.taken ? ` · has: ${p.taken[0]}` : ''}</li>`).join('')}</ul></nav>`)
add('FU-1/many', 'Twelve on one notice: the count line is his; nothing collapses a person into a number; every row stays a row and is reachable directly.', {
  html: back + brief(NEEDS.followup, '12 people on notice N-3301 · the high-need person first, as the read orders them · a claim until you act', { loud: true })
    + liCard(rowNav + ordered.map((p) => liRow(p, p.ref === 'loop-tam' ? { takenHtml: REG('R-18', 'the taker has left the directory', NW(`<p class="escmeta">${H('H-69')} · ${M('loop-night')} · since ${M('30m')} · ${M('left the directory')}</p>`, 'div')), taken: null } : {})).join(''), '12') + doors(),
})

// ── FU-2 · the take act (reference ceremony) ───────────────────────────────
const take = (o) => fuFocus(r05, liRow(r05, { takeOpts: o }))
add('FU-2/noseat', 'Nobody signed in: the built sentence already stands for the close; the take adds no second one.', { seat: 'out', html: fuFocus(r05, liRow(r05, { seat: 'out', take: false }), { below: signin('FU-2--rest.html'), d: { out: true } }) })
add('FU-2/rest', 'Offered on an untaken row: before the act, a named human has it — and nobody has been reached by this.', { html: take({ next: 'FU-2--sending.html' }) })
add('FU-2/holding', 'Space is held; the ring fills.', { html: take({ holding: true }) })
add('FU-2/released-early', 'Released early: nothing sent.', { html: take({ next: 'FU-2--sending.html' }) })
add('FU-2/sending', 'Sent, no reply.', { focusAfter: 'take-t-905-m', html: take({ locked: true }) })
add('FU-2/done', 'The re-read shows this seat has it, and since when.', {
  focusAfter: 'result',
  html: fuFocus(r05, liRow(r05, { taken: ['dean-rivera', '0m'], extra: REG('R-18', 'the take is not on the wire', NW(result(`Taken: you have ${M('loop-res-05')}’s follow-up. Nobody has been reached by this; the close below is still yours to walk.`), 'div')) })),
})
add('FU-2/refused-already-taken', 'A colleague took it first: the refusal names the operator, never the person.', {
  focusAfter: 'result',
  html: fuFocus(r05, liRow(r05, { taken: ['ops-lead', '1m'], extra: REG('R-18', 'the take is not on the wire', NW(refused(`<b>Not taken.</b> ${M('ops-lead')} took this follow-up first. Nothing changed for you.`), 'div')) })),
})
add('FU-2/session-ended', 'A 401: nothing recorded; the sign-in offered.', {
  seat: 'out', focusAfter: 'result',
  html: fuFocus(r05, liRow(r05, { seat: 'out', takeOpts: { locked: true }, extra: refused(esc(SERVER401)) }), { below: signin('SE-1--signed-in-again.html'), d: { out: true } }),
})
add('FU-2/outcome-unknown', 'No reply: the screen does not say taken or not; it reads the last inch again before offering the take a second time.', {
  focusAfter: 'result',
  html: fuFocus(r05, liRow(r05, { takeOpts: { locked: true, note: 'No reply came.' }, extra: refused('<b>No reply came, so this screen does not know whether you took this follow-up.</b> It reads the last inch again before it offers the take a second time.') + '<p><button type="button" class="quiet" data-go="FU-2--done.html">Read the last inch again</button></p>' })),
})
add('FU-2/second', 'Pressed again by the same seat: nothing changes; the row already says it.', { focusAfter: 'result', html: fuFocus(r05, liRow(r05, { taken: ['dean-rivera', '2m'], extra: REG('R-18', 'the take is not on the wire', NW(result(`Already yours since ${M('2m')}. Nothing changed.`), 'div')) })) })

// ── FU-3 · closing a follow-up someone has taken ───────────────────────────
add('FU-3/close-by-taker', 'The seat that has it closes it with the built ceremony, unchanged.', { inherits: 'FU-2', html: fuFocus(r06, liRow(r06, { taken: ['dean-rivera', '3m'], closeValue: 'Knocked at Cadwell Commons room 214 at 02:05; told them about the water and the Hargrove taps.' })) })
add('FU-3/close-by-other', 'Another seat closes what a colleague took: whether that is allowed, and what the taker is told, is his — the frame shows the question.', {
  inherits: 'FU-2', html: fuFocus(P('loop-okafor'), liRow(P('loop-okafor'), { extra: REG('R-18', 'may this seat close a follow-up ops-lead has taken, and is ops-lead told? Not decided; the built close stands below as it does today', '') })),
})
export default F
