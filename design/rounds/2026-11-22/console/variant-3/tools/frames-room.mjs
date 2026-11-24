// frames-room.mjs — the room (RM-1), sign-out (SO-1) and the session that ends (SE-1).
import { W, H, M, DRAFT, REG, NW, SEAT, esc, back, brief, doors, refused, result, SERVER401, signin, NEEDS, rail, room } from './parts.mjs'
import { claimAct, handoffCase, whyFirst, REASON } from './frames-ho.mjs'

const F = []
const add = (id, desc, o) => F.push({ id, desc, ...o })
const ORDER_NOTE = 'the order the brief proposes: first a person whose promised contact time has already passed, by the record’s own mark; then anyone in danger with no living owner; then people not reached; then people who say we were wrong; then reports still to be understood. The rest waits behind the doors, each with its count'
const storm = (act = claimAct(), extra = '') => room(brief(NEEDS.room, whyFirst, { loud: true, note: ORDER_NOTE }) + extra
  + REG('R-17', 'the handoffs card exists and its row stands as the room’s one case; none of it ruled', handoffCase(act)) + doors())

add('RM-1/storm-all', 'Every lane holds rows. The brief names one thing — the handoff whose first deadline was missed — and its claim stands under it; everything else waits behind four doors with counts.', { html: storm() })
add('RM-1/calm-all', 'Every lane answered and is empty: near dark, one calm sentence per lane, no cards, no counts of zero.', {
  html: room(brief(NEEDS.calm, 'composed from four reads at 02:10, each answered empty · a claim until you act', { note: 'at rest the brief is his sentence and each lane says its own calm line behind its door' })
    + `<nav class="whisper" aria-label="Each lane, at rest"><ul class="doors">
<li><a href="OA-12--calm.html">${H('H-58')}</a></li>
<li><a href="FU-1--many.html">${W('S-29')}</a></li>
<li><a href="AP-1--calm.html">${H('H-2')}</a></li>
<li><a href="OA-1--absent.html">no cards waiting</a></li></ul></nav>${DRAFT}`),
})

// ── SO-1 · sign out ────────────────────────────────────────────────────────
add('SO-1/rest', 'Signed in; the control stands by the seat’s name, reachable by keyboard; what signing out ends is his sentence.', { mast: { h73: true }, focusAfter: 'signout', html: storm() })
add('SO-1/sending', 'The request left; the control says so; nothing else changes yet.', { mast: { signing: true }, focusAfter: 'result', html: storm(claimAct(), `<p class="escmeta" role="status" id="result" tabindex="-1">Signing out — no reply yet. This browser is still signed in.</p>`) })
const out = (msg) => room(REG('R-2', 'with nobody signed in the brief may read nothing; the room’s one act is signing in', '')
  + msg + signin('SE-1--signed-in-again.html', true) + doors({ out: true }))
add('SO-1/done', 'whoami now answers 401: the masthead says nobody is signed in; the sign-in card stands; every gated door shows its admission; focus goes to the sign-in heading.', {
  seat: 'out', focusAfter: 'si-h',
  html: out(`${result('Signed out: this browser is signed out.')}${H('H-73', null, 'p', 'class="escmeta"')}${DRAFT}`),
})
add('SO-1/failed', 'The request could not be sent or the server erred: the cookie may still be live, and the screen does not say signed out.', {
  mast: { h73: true }, focusAfter: 'result',
  html: storm(claimAct(), refused(`<b>The sign-out did not go through.</b> This browser may still be signed in as ${esc(SEAT.name)}. Try again.`) + DRAFT),
})
add('SO-1/second', 'Pressed when already signed out in another tab: the route still answers signed_out — the same outcome as done.', {
  seat: 'out', focusAfter: 'si-h',
  html: out(`${result('Signed out: this browser is signed out. It had already been signed out in another tab.')}${H('H-73', null, 'p', 'class="escmeta"')}${DRAFT}`),
})
add('SO-1/unsent-text', 'Words are typed in an act and not sent: the operator is told before they are lost, and chooses.', {
  focusAfter: 'so-confirm',
  html: storm(claimAct({ reason: REASON }), `<div class="card esccard" role="group" aria-labelledby="so-confirm"><p class="refused" id="so-confirm" tabindex="-1"><b>You have typed words that are not sent.</b> The reason in the claim for ${M('ep-0385')} below will be dropped if you sign out now.</p>
<p><button type="button" class="ghost" data-go="index.html">Stay signed in</button> <button type="button" class="quiet" data-go="SO-1--sending.html">Sign out and drop the typed words</button></p>${DRAFT}</div>`),
})
add('SO-1/offline', 'No network: as failed — the cookie is still in the browser.', {
  mast: { h73: true }, focusAfter: 'result',
  html: storm(claimAct(), refused(`<b>No network: the sign-out was not sent.</b> This browser is still signed in as ${esc(SEAT.name)}.`) + DRAFT),
})

// ── SE-1 · a session that ends while the console is open ───────────────────
add('SE-1/room-after-expiry', 'The twelve hours ran out mid-act: the masthead says nobody is signed in; gated doors show admissions, never calm lines; the typed words stay where the act was refused.', {
  seat: 'out', focusAfter: 'result',
  html: room(signin('SE-1--signed-in-again.html', true) + REG('R-20', 'no warning came before the twelve hours ran out, and the console has no way to extend them', '')
    + REG('R-17', 'the handoff the act was taken on, as the screen last held it', handoffCase(claimAct({ reason: REASON, locked: true, note: 'Not sent. Your words are kept here.', after: refused(esc(SERVER401)) })))
    + doors({ out: true })),
})
add('SE-1/signed-in-again', 'The same operator signs in: the lanes re-read; the refused act shows what the record holds — not done — with the typed words kept, so they are not asked for twice.', {
  focusAfter: 'result',
  html: room(brief(NEEDS.room, whyFirst, { loud: true, note: ORDER_NOTE })
    + result(`Signed in again as ${esc(SEAT.name)}. The handoffs were read again: ${M('ep-0385')} has no owner, so the claim was not recorded. Your typed reason is kept below. Had a different operator signed in, it would have been cleared: one person’s words are never shown under another’s name.`)
    + REG('R-17', 'the handoffs card’s row as the room’s one case', handoffCase(claimAct({ reason: REASON }))) + doors()),
})
export default F
