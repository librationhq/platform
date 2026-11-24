// (d) Sign-out and the session's end; the room with the new cards in it.
import { frame, page, mast, REGISTRY, FRAMES, SERVER_401, signin } from './common.mjs'
import { appealsCard, esc, W, H, MARK, mono, reg, nowire, SEAT, refused, R22 } from './parts.mjs'
import { handoffsCard } from './lanes.mjs'
import { lastInch } from './lanes.mjs'
import { coverageRoomParts, coverageHead, answerCard, REASON, NOSEAT } from './appeals.mjs'

const R2 = () => reg('R-2', 'the order of the room with the new cards in it: the emergency handoffs first, then the last inch, then the appeals; the destroyed records, the work queue and the dispatcher lane after them, in their ruled order. A person who may be in danger now comes before a person a notice did not reach, who comes before a person waiting for an answer about what was already done; records and work come after people.')
const rail = (seat = true) => `<aside class="rail" aria-label="This seat"><div class="card railcard"><h4>This seat</h4><div class="kv"><span class="k">Keeper</span><span class="v">${seat ? esc(SEAT.name) : 'no operator signed in'}</span></div><div class="kv"><span class="k">Sends</span><span class="v seal">open</span></div></div></aside>`
const quarantine = (calm = true) => `<section class="quarantine" aria-label="Destroyed — what the machine could not process"><p class="esccalm">The machine has destroyed nothing that is still unreconciled.</p></section>`
const dispatch = () => `<section class="dispatch" aria-label="Dispatch — pages and assignments"><p class="esccalm">Nothing waits on this lane — every page answered, every assignment acknowledged.</p></section>`
const storm = (rows = true) => !rows
  ? `<section class="storm" aria-label="The queue — Screen 2, storm"><p class="esccalm">no cards waiting</p></section>`
  : `<section class="storm" aria-label="The queue — Screen 2, storm"><p class="stormbrief"><span class="needs">3 cards waiting for a person</span>.</p>`
    + [['crd-4410', 'triage_review · abstained', '“The automatic door at the north entrance of Aspen Hall will not open. I use a wheelchair and cannot get in.”', 'urgent', '22m', 'triage-room.html#OA-1--rest'],
      ['crd-4412', 'routing_exception · classified', '“The north entrance door of Aspen Hall will not open.”', 'urgent', '3h', 'triage-room.html#OA-2--rest'],
      ['crd-4415', 'triage_review · classified', '“The bus shelter on Ridge Road has no light.”', 'routine', '40m', 'triage-room.html#OA-3--rest']]
      .map(([c, who, why, pr, age, href]) => `<div class="card esccard"><div class="esc"><div class="esckick">${pr}</div><div class="escwho">${who}</div><div class="escwhy">${why}</div><div class="escmeta">${mono('member_web')} · ${mono(age)}</div><div class="rowdoor"><a class="quiet" href="${href}">Open the case-room</a><span class="escmeta">${mono('?card=' + c)}</span></div></div></div>`).join('')
    + reg('R-13', 'the storm queue stays as locked, its rows offering no acts; each row gains only the drawn door into its room, where the triage acts stand.') + `</section>`

export function indexPage(stateCount) {
  const F = []
  F.push(frame({ inv: 'RM-1/storm-all', title: 'The room, with every lane holding rows', why: 'What an operator meets first: the person who may be in danger, then the people a notice did not reach, then the people waiting for an answer. Each card says what is owed and how long it has waited; acts whose evidence is the row (a claim, a take, a close) stand on the row; acts that seal a judgment open the case’s room.',
    body: `<div class="surface">${mast('rm1s', { signout: true, signoutReg: true })}${R2()}<div class="room"><div>`
      + handoffsCard('rm1s-h', { rows: [{ ep: 'ep-0094', card: 'crd-4473', status: 'unassigned', phase: 'manual_required', origin: '1h', originAt: '01:04', due: '01:14', missed: '12m', missedAt: '01:58', page: 'unconfigured_contact', attempts: [['failed', '01:05', 'c-1'], ['failed', '01:33', 'c-2']] }, { ep: 'ep-0093', card: 'crd-4472', status: 'disabled', owner: 'loop-night', phase: 'owner_engaged', origin: '50m', originAt: '01:20', due: '01:30', attempts: [['observed', '01:22', 'c-1']] }, { ep: 'ep-0092', card: 'crd-4471', status: 'active', owner: 'r-okafor', phase: 'owner_engaged', origin: '31m', originAt: '01:39', due: '01:49', attempts: [['observed', '01:40', 'c-1']] }, { ep: 'ep-0091', card: 'crd-4470', status: 'unassigned', phase: 'awaiting_human', origin: '6m', originAt: '02:04', due: '02:14', attempts: [['queued', '02:04', 'c-1']] }] })
      + lastInch('rm1s-f', { index: true })
      + appealsCard('rm1s-a', { r3: true }) + R22()
      + quarantine() + storm() + dispatch()
      + `</div>${rail()}</div>`
      + reg('R-32', 'the strips above stand first, in the built order (the member’s safety line, then the sandbox strip); their dark member palette under a light console is not this round’s to cure, and this file carries only the console’s tokens.')
      + reg('R-33', 'his choice asks for variants checked in a real browser. This variant was run in Chrome Headless Shell 159 (one process) at 1280, 640 and 320 CSS pixels, dark and light: browser.log. WebKit was not checked.')
      + reg('R-34', 'built, these frames would add new screen files and change pins that are his to approve: ACT_PANELS, the unruled-surfaces docket, the pinned reader sites, the ruled-surface count of the last inch, and the journey test’s no-screen list. NOTES.md lists them.')
      + `</div>` }))
  F.push(frame({ inv: 'RM-1/calm-all', title: 'The room at rest: near dark', why: 'Every seat-scoped lane answered and is empty: one calm sentence per lane, no cards, no counts of zero. The new cards’ calm lines are his to write.',
    body: `<div class="surface">${mast('rm1c', { signout: true, signoutReg: true })}<div class="room"><div>`
      + `<section class="handoffs" aria-labelledby="rm1c-hname">${H(57, { tag: 'p', cls: 'lanename', attrs: 'id="rm1c-hname"' })}${H(58, { tag: 'p', cls: 'esccalm' })}</section>`
      + `<section class="escalations" aria-label="Unreached — the last inch">${W('S-29', { tag: 'p', cls: 'esccalm' })}</section>`
      + `<section class="appeals" aria-labelledby="rm1c-aname">${H(1, { tag: 'p', cls: 'lanename', attrs: 'id="rm1c-aname"' })}${H(2, { tag: 'p', cls: 'esccalm' })}</section>`
      + quarantine() + storm(false) + dispatch() + MARK()
      + `</div>${rail()}</div></div>` }))

  page('index.html', {
    title: 'The room — console variant 1',
    h1: 'Variant 1 · “The room”: the act stands beside the whole case',
    intro: `<p>A prototype of the console’s missing screens, on the fictional campus Meridian Ridge. The seat-scoped cards say what is owed and open the case’s room by the drawn door; an act that seals a judgment (an answer to an appeal, a verdict, a ratification, a correction, an apology) is taken in that room, under the report, the notice and the ledger it binds, with the grave acts folded lowest. An act whose whole evidence is the row the read serves (claiming a handoff, taking or closing a follow-up) stands on the row.</p>
<p>Every one of the ${stateCount} states of the brief is reachable from <a href="states.html">states.html</a>. Holds work: Space-hold or pointer-hold for 900ms on an armed hold moves to the next state; Enter does nothing; an early release sends nothing. Each frame’s grey label and heading are prototype scaffolding the product would not show.</p>
<ul>
<li>Walk 1 · She contested: <a href="#RM-1--storm-all">the room</a> → <a href="appeals.html#AP-2--row-handling-mine">her row</a> → <a href="appeal-room.html#AP-4--rest">its room</a> → <a href="appeal-room.html#AP-4--ready">ready</a> → <a href="appeal-room.html#AP-4--done-wrong">answered: it was wrong</a> → <a href="work-room.html#OA-9--rest">reopen for correction</a>.</li>
<li>Walk 2 · Someone may be in danger: <a href="handoffs.html#OA-12--rows">the handoffs</a> → <a href="handoffs.html#OA-12--ready">claim, ready</a> → <a href="handoffs.html#OA-12--sending">sending</a> → <a href="handoffs.html#OA-12--result-not-confirmed">reply lost</a> → <a href="handoffs.html#OA-12--second">replayed</a>.</li>
<li>Walk 3 · Twelve were not reached: <a href="lastinch.html#FU-1--many">the twelve</a> → <a href="lastinch.html#FU-1--taken-by-other">who has which</a> → <a href="lastinch.html#FU-2--rest">take one</a> → <a href="lastinch.html#FU-2--done">taken</a> → <a href="lastinch.html#FU-3--close-by-taker">close it</a>.</li>
</ul>`,
    frames: F,
  })
  return F.length
}

export function shellPage() {
  const F = []
  const S = (st, title, why, body, o = {}) => F.push(frame({ inv: `SO-1/${st}`, title, why, body, ...o }))
  const admissions = (fid) => `<section class="escalations" aria-label="Unreached — the last inch"><p class="escrefused" role="status">${W('S-24', { tag: 'b' })} — ${W('S-25')}</p></section>`
    + `<section class="appeals" aria-labelledby="${fid}-an">${H(1, { tag: 'p', cls: 'lanename', attrs: `id="${fid}-an"` })}<p class="escrefused"><b>the appeals could not be read from this seat</b> — no operator is signed in — the appeals read answers only to a witnessed seat</p></section>`
  const lanesIn = () => `<section class="escalations" aria-label="Unreached — the last inch">${W('S-29', { tag: 'p', cls: 'esccalm' })}</section>`
  const R21 = () => reg('R-21', 'what signing out is said to do is his (H-73); the route clears this browser’s cookie and nothing more, so the screen says only that this browser is signed out, never that the session ended everywhere.')
  const R27 = () => reg('R-27', 'the drawn .ghost has no padding (its target is its 14px line); this variant adds 6px above and below and a 24px minimum height, the one rule it adds to a drawn atom.')
  S('rest', 'Sign out: reachable from the seat’s name', 'Signed in; the control stands right after the seat string in the masthead, reachable by keyboard from it. Its label matches the member door’s seated “Sign out”.',
    `<div class="surface">${mast('so1r', { signout: true, signoutReg: true })}${R27()}${lanesIn('so1r')}${MARK()}</div>`, { nav: [['press: sending', '#SO-1--sending'], ['press with a reason typed somewhere', '#SO-1--unsent-text']] })
  S('sending', 'Signing out', 'The request left. The control’s own label takes the present participle, as the sign-in does; nothing else claims anything yet.',
    `<div class="surface">${mast('so1s', { signout: true, sending: true, signoutReg: true })}<p class="unarmed" role="status">Signing out of this browser.</p>${MARK()}</div>`,
    { nav: [['200', '#SO-1--done'], ['error', '#SO-1--failed'], ['offline', '#SO-1--offline']] })
  S('done', 'Signed out', 'whoami now answers 401. The masthead says nobody is signed in; the sign-in card stands; every gated lane shows its own admission, never its calm line. Focus goes to the sign-in card’s heading.',
    `<div class="surface">${mast('so1d', { seat: false })}<p class="result" role="status">This browser is signed out.</p><p class="terms">${H(73)}</p>${R21()}<div class="room"><div>${signin('so1d', { focus: true })}${admissions('so1d')}</div></div>${MARK()}</div>`, { focusAfter: 'so1d-signin' })
  S('failed', 'Sign-out failed', 'The request could not be completed. The cookie may still be live, so the screen does not say signed out, and the seat stays in the masthead.',
    `<div class="surface">${mast('so1f', { signout: true, signoutReg: true })}${refused('This browser could not be signed out: the server did not confirm it. You may still be signed in here. Try again.', 'so1f-msg')}${MARK()}</div>`, { focusAfter: 'so1f-msg' })
  S('second', 'Pressed when already signed out', 'Another tab signed out first. The route still answers signed_out: true; the outcome is as done.',
    `<div class="surface">${mast('so1x', { seat: false })}<p class="result" role="status">This browser is signed out.</p><p class="terms">${H(73)}</p>${R21()}<div class="room"><div>${signin('so1x', { focus: true })}${admissions('so1x')}</div></div>${MARK()}</div>`, { focusAfter: 'so1x-signin' })
  S('unsent-text', 'A reason is typed and not sent', 'Signing out drops it: the gated lanes remount when the seat changes. The operator is told before it is lost, and chooses.',
    `<div class="surface">${mast('so1u', { signout: true, signoutReg: true })}<div class="card theact" role="group" aria-labelledby="so1u-q"><p class="result" id="so1u-q" tabindex="-1">A reason is typed in the answer to ${mono('apl-0602')} and has not been sent. Signing out clears it from this screen, and nothing of it is recorded.</p><div class="actrow"><button type="button" class="quiet" data-go="#SO-1--sending">Sign out and clear it</button><button type="button" class="ghost" data-go="appeal-room.html#AP-3--ready">Keep working</button></div></div>${reg('R-21', 'what happens to words typed and not sent when the operator signs out: this variant asks first, in the builder’s words, and keeps nothing.')}${MARK()}</div>`,
    { focusAfter: 'so1u-q' })
  S('offline', 'Offline', 'No network: the sign-out never reached the server and the cookie is still in this browser. The screen does not say signed out.',
    `<div class="surface">${mast('so1o', { signout: true, signoutReg: true })}${refused('This browser is offline, so the sign-out did not reach the server. You are still signed in here; sign out again when the network returns.', 'so1o-msg')}${MARK()}</div>`, { focusAfter: 'so1o-msg' })

  const R20 = () => reg('R-20', 'the session ends after twelve hours with no warning and no way to extend it. As built, the shell notices only on reload and remounts every gated lane when the seat is read again, so typed words are lost; both frames below are what the decided acceptance asks for, and need a build. No warning or extend control is drawn.')
  F.push(frame({ inv: 'SE-1/room-after-expiry', title: 'The session ended while the console was open', why: 'The masthead says nobody is signed in. Gated lanes show their admissions, never their calm lines. Words typed before the 401 stay on screen in the room where the act was refused.',
    body: `<div class="surface">${mast('se1a', { seat: false })}${R20()}<div class="room"><div>${admissions('se1a')}${signin('se1a')}`
      + coverageHead('se1a', [...coverageRoomParts('se1a'), answerCard('se1a', { outcome: 'should_have_been', reason: REASON, armed: false, missing: NOSEAT, after: refused(SERVER_401, 'se1a-msg') })])
      + `</div></div>${MARK()}</div>`, focusAfter: 'se1a-msg' }))
  F.push(frame({ inv: 'SE-1/signed-in-again', title: 'The same operator signs in again', why: 'The lanes re-read. The refused act is shown as the record now holds it: not done, with the typed words kept, so they are not asked for twice. A different operator would find the field empty: one person’s words are never shown under another’s name.',
    body: `<div class="surface">${mast('se1b', { signout: true, signoutReg: true })}${R20()}`
      + coverageHead('se1b', [...coverageRoomParts('se1b'), answerCard('se1b', { outcome: 'should_have_been', reason: REASON, armed: true, after: `<p class="result" role="status" id="se1b-msg" tabindex="-1">Signed in again as ${esc(SEAT.name)}. Read again: ${mono('apl-0602')} is still open, and nothing was recorded from before. Your words were kept on this screen.</p>` })])
      + `${MARK()}</div>`, focusAfter: 'se1b-msg' }))

  page('shell.html', { title: 'Sign-out and the session — variant 1, the room', h1: 'Sign-out, and a session that ends', intro: `<p><a href="states.html">Every state</a> · <a href="index.html">the room</a>.</p>`, frames: F })
  return F.length
}

export function statesPage() {
  const groups = new Map()
  for (const r of REGISTRY) {
    const item = r.inv.split('/')[0]
    if (!groups.has(item)) groups.set(item, [])
    groups.get(item).push(r)
  }
  const NAMES = { 'SO-1': 'Sign out', 'SE-1': 'A session that ends while the console is open', 'RM-1': 'The room with the new cards in it', 'AP-1': 'The appeals card (the read)', 'AP-2': 'One appeal (the row)', 'AP-3': 'Answering the coverage question · reference ceremony', 'AP-4': 'Answering a contested handling', 'AP-5': 'Taking over an appeal another seat holds', 'AP-6': 'The clock on an unanswered appeal', 'OA-1': 'Ratify a card that waits for a person’s judgment', 'OA-2': 'Route a card by hand', 'OA-3': 'Say a report is not the campus’s', 'OA-4': 'Type the one instruction line a notice carries', 'OA-5': 'Withdraw an approved notice before it is sent', 'OA-6': 'Close a work order with its typed cause', 'OA-7': 'Attest that the fix held', 'OA-8': 'Approve the question to the reporter', 'OA-9': 'Reopen a closed card for correction', 'OA-10': 'Say our guidance harmed people · reference ceremony', 'OA-11': 'Authorize the apology and set its clock', 'OA-12': 'The open emergency handoffs, and taking one · reference ceremony', 'FU-1': 'The follow-up row, with taking', 'FU-2': 'The take act · reference ceremony', 'FU-3': 'Closing a follow-up that someone has taken' }
  const order = Object.keys(FRAMES)
  const total = REGISTRY.length
  const body = `<div class="statelist">` + order.map((item) => {
    const list = groups.get(item) || []
    const byState = new Map(list.map((r) => [r.inv.split('/')[1], r]))
    return `<h2 id="list-${item}">${item} · ${NAMES[item] || ''}</h2><ol>` + FRAMES[item].states.map((st) => {
      const r = byState.get(st)
      return r ? `<li><a href="${r.file}#${r.id}">${esc(r.inv)}</a> — ${r.title}</li>` : `<li>${esc(item + '/' + st)} — MISSING</li>`
    }).join('') + `</ol>`
  }).join('') + `</div>`
  page('states.html', {
    title: 'Every state — console variant 1',
    h1: `Every state of the brief: ${total} frames`,
    intro: `<p>Each link opens one frame alone (the page shows only the frame its address names). Back to <a href="index.html">the room</a>. The frames are grouped by the brief’s inventory, in appendix A’s order.</p>`,
    extra: body,
  })
  return total
}
