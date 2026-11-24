// parts.mjs — the composed pieces: the page, the masthead, the brief, the
// doors, the hold, the fields, and the rows of the four cards.
import { CSS, SCRIPT, W, H, M, DRAFT, D16, REG, NW, SEAT, esc, Htext, NEEDS } from './lib.mjs'

export const file = (id) => id === 'RM-1/storm-all' ? 'index.html' : id.replace('/', '--') + '.html'

// ── the page ────────────────────────────────────────────────────────────────
export function page(f, nav) {
  const attrs = [`data-inv="${f.id}"`]
  if (f.inherits) attrs.push(`data-inherits="${f.inherits}"`)
  if (f.focusAfter) attrs.push(`data-focus-after="${f.focusAfter}"`)
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(f.title || f.id)} · Libration console · variant 3 (fictional)</title>
<style>${CSS}</style>
</head>
<body class="console">
${standing()}
${W('S-01', undefined, 'div', 'class="sandbox"').replace('>SANDBOX', '><b>SANDBOX</b>')}
<section ${attrs.join(' ')}>
<div class="surface">
${mast(f.seat || 'in', f.mast || {})}
<main id="main">
${f.html}
</main>
</div>
</section>
${nav}
<script>${SCRIPT}</script>
</body>
</html>
`
}

// The standing safety line exactly as the member surface serves it today
// (web/index.html:9-16), worn in the console's own `.safety` atom (R-32).
export function standing() {
  return `<header class="safety" id="standing-safety">
<div role="note" aria-label="Emergency guidance"><b>Emergency?</b> Call <b><a href="tel:911" class="mono">911</a></b> now, or Campus Safety at <b><a href="tel:555-0199" class="mono">555-0199 (demo)</a></b>. This page never waits on AI for an emergency. <a href="emergency-help.html">Is this an emergency?</a></div>
<small>DRAFT, not locked</small>
</header>`
}

export function mast(seat = 'in', o = {}) {
  const meta = seat === 'out' ? 'no operator signed in' : SEAT.mast
  let so = ''
  if (seat === 'in') {
    const label = o.signing ? 'Signing out…' : W('S-64', 'Sign out')
    const desc = o.h73 ? ' aria-describedby="h73"' : ''
    so = REG('R-1', 'not drawn',
      `<button type="button" class="ghost" id="signout"${o.signing ? ' disabled' : ''}${desc}>${label}</button>`
      + (o.h73 ? H('H-73', null, 'p', 'id="h73" class="exportnote"') : ''))
  }
  return `<header class="mast"><span class="wordmark">LIBRATION</span><span class="meta">${esc(meta)}</span>${so}</header>`
}

export const back = `<p class="doors"><a href="index.html">← The brief</a></p>`

// ── the brief: his needs clause, then the machine's own line of why ─────────
export function brief(needs, why, { loud = false, calm = false, note } = {}) {
  const cls = loud ? 'stormbrief' : 'brief'
  return REG('R-2', note || 'the brief names one thing and its one act; everything else waits behind the doors below',
    `<h1 class="${cls}" id="brief" tabindex="-1"><span class="needs">${esc(needs)}</span></h1>`)
    + (why ? `<p class="briefattr kicker">${why}</p>` : '')
}

// ── the doors: every lane of this round, with its count and its basis ───────
export function doors(o = {}) {
  const c = { handoffs: 4, unowned: 3, unreached: 12, appeals: 6, oldest: '2d', cards: 2, ...o }
  if (o.out) {
    return `<nav class="whisper" aria-label="What else waits"><ul class="doors">
<li><a href="OA-12--noseat-read.html">${M('emergency_handoffs')} · not readable from this seat — no operator is signed in</a></li>
<li><a href="FU-1--untaken.html">${W('S-25')}</a></li>
<li><a href="AP-1--noseat.html">${M('appeals')} · not readable from this seat — no operator is signed in</a></li>
<li><a href="OA-1--absent.html">${M('queue')} · ${c.cards} cards waiting for a person</a></li>
</ul></nav>`
  }
  return `<nav class="whisper" aria-label="What else waits"><ul class="doors">
<li><a href="OA-12--rows.html">${M('emergency_handoffs')} · ${c.handoffs} open on this page · ${c.unowned} without an active owner</a></li>
<li><a href="FU-1--many.html">${c.unreached} ${W('S-23')}</a></li>
<li><a href="AP-1--rows.html">${M('appeals')} · ${c.appeals ? `${c.appeals} unanswered · the oldest waiting ${c.oldest}` : 'the read answered with none open'}</a></li>
<li><a href="OA-1--rest.html">${M('queue')} · ${c.cards} cards waiting for a person</a></li>
</ul></nav>`
}

// ── the hold: the sealed ceremony, one dialect ──────────────────────────────
export const ARMED = 'Armed — every required field holds words. Hold Space, or press and hold, until the ring closes. Enter does nothing.'
export function hold({ id, label, small, b, wmeta, armed = false, missing, next, holding = false, locked = false, note }) {
  const m = locked ? (note || 'Sending — no reply yet. The fields are locked until it lands.')
    : armed ? ARMED : `Not armed — still needed: ${missing}.`
  return `<div class="actrow">
<button type="button" class="fill signhold${holding ? ' holding' : ''}" data-ceremony="hold" id="${id}"${next ? ` data-next="${next}"` : ''} aria-disabled="${armed && !locked ? 'false' : 'true'}" aria-describedby="${id}-w ${id}-m">${label}<small>${small}</small><span class="holdring" data-safety-motion aria-hidden="true"></span></button>
<p class="wnote" id="${id}-w"><b>${b}</b> ${W('S-05b')}<span class="wmeta">${wmeta}</span></p>
</div>
${REG('R-30', 'the unarmed hold says in words what it waits for', `<p class="exportnote" id="${id}-m" aria-live="polite">${esc(m)}</p>`)}`
}

// ── fields: each a .reasonlabel over a .reasonin, as Dispatch.tsx builds them ──
export function input({ id, label, need, value = '', optional = false, said = false, invalid = null, locked = false, type = 'text', shape = null, area = false }) {
  const req = optional ? '' : ` data-req data-need="${esc(need)}"`
  const inv = invalid ? ` aria-invalid="true" aria-describedby="${invalid}"` : ''
  const lab = `<label class="reasonlabel" for="${id}">${label}${said ? '' : optional ? ' (optional)' : ' (required)'}</label>`
  if (area) return `${lab}<textarea id="${id}" class="reasonin" rows="3"${req}${shape ? ` data-shape="${esc(shape)}"` : ''}${inv}${locked ? ' disabled' : ''}>${esc(value)}</textarea>`
  return `${lab}<input id="${id}" class="reasonin" type="${type}"${value ? ` value="${esc(value)}"` : ''}${req}${inv}${locked ? ' disabled' : ''} autocomplete="off">`
}
export function select({ id, label, need, options, value = '', locked = false, preview = true, echo = true, invalid = null }) {
  const opts = [`<option value=""${value ? '' : ' selected'}>choose one</option>`]
    .concat(options.map((o) => `<option value="${esc(o.v)}"${o.v === value ? ' selected' : ''}${o.key ? ` data-words="${o.key}"` : ''}>${esc(o.t)}</option>`))
  const inv = invalid ? ` aria-invalid="true" aria-describedby="${invalid}"` : ''
  return `<label class="reasonlabel" for="${id}">${label} (required)</label>
<select id="${id}" class="reasonin" data-req data-need="${esc(need)}"${preview ? ' data-preview' : ''}${inv}${locked ? ' disabled' : ''}>${opts.join('')}</select>
${echo ? `<p class="termsmeta">chosen · <span data-echo="${id}">${esc(value || 'none chosen')}</span></p>` : ''}`
}

// ── refusals and results ────────────────────────────────────────────────────
export const refused = (html, id = 'result') => `<p class="refused" role="status" id="${id}" tabindex="-1">${html}</p>`
export const result = (html, id = 'result') => `<p class="escmeta" role="status" id="${id}" tabindex="-1">${html}</p>`
export const SERVER401 = 'this seat has no witnessed session — an operator must sign in. This refusal does not say whether a session was absent, expired, or forged, deliberately.'

export function signin(next = 'SE-1--signed-in-again.html', h1 = false) {
  const t = h1 ? `<h1 class="brief" id="si-h" tabindex="-1">Sign in to the console</h1>` : `<h2 id="si-h" tabindex="-1">Sign in to the console</h2>`
  return `<section class="card signin" aria-labelledby="si-h">${t}
<form data-signin="${next}">
<label for="op-handle">Operator handle</label><input id="op-handle" autocomplete="username">
<label for="op-password">Password</label><input id="op-password" type="password" autocomplete="current-password">
<button type="submit" class="fill">Sign in</button>
</form></section>`
}

export const rail = `<aside class="rail" aria-label="This seat"><div class="card railcard"><h2>This seat</h2>
<div class="kv"><span class="k">Sends</span><span class="v seal">open</span></div></div></aside>`

export function room(main, side = rail) {
  return `<div class="room"><div>${main}</div>${side}</div>`
}

// ── the data of the fictional night (appendix C) ────────────────────────────
export const AP = {
  1: { id: 'ap-0c71', card: 'C-2207', kind: 'report_id', report: 'r-5521', held: 'dean-rivera', wait: '3h', words: 'The north entrance of Aspen Hall is on campus. I use that ramp every day and the door has been locked since Thursday. Saying this is not the campus’s to fix is wrong.' },
  2: { id: 'ap-0c74', card: 'C-2219', kind: 'uncovered_claim', held: 'dean-rivera', wait: '1d', words: 'I live on level 2 of Aspen Hall. The lift was out on Friday evening and nobody told me. Tam on my floor got a text. I did not, and I waited at the lift for an hour.', where: 'Aspen Hall, level 2', when: 'Friday evening' },
  3: { id: 'ap-0c69', card: 'C-2188', kind: 'report_id', report: 'r-5480', held: 'r-okafor', wait: '5h', words: 'Your page says the fix held. The stair light in Cedar Library is still out.' },
  4: { id: 'ap-0c5e', card: 'C-2201', kind: 'uncovered_claim', held: null, wait: '2d', words: 'I was not warned that Loop Hall was closed.', where: 'Loop Hall', when: 'Tuesday' },
  5: { id: 'ap-0c7a', card: 'C-2221', kind: 'uncovered_claim', held: 'dean-rivera', wait: '4m', overlay: 'engaged', words: 'There is a smell of gas on level 2 of Aspen Hall and no one has warned us.', where: 'Aspen Hall, level 2', when: 'now' },
  6: { id: 'ap-0c66', card: 'C-2195', kind: 'report_id', report: 'r-5502', held: 'dean-rivera', wait: '2h', words: 'The door was marked fixed and it is not.' },
}
export const READ_ORDER = [5, 4, 2, 3, 1, 6] // live emergency holds lead, then oldest first

export function apKick(n, o = {}) {
  const a = AP[n]
  if (o.kick) return o.kick
  if (a.overlay) return H('H-30', `overlay: ${a.overlay}`)
  if (a.held === SEAT.handle) return H('H-4')
  if (a.held) return H('H-5')
  return H('H-6')
}
export function apRow(n, o = {}) {
  const a = AP[n]
  const loud = !!a.overlay || o.loud
  const kind = a.kind === 'report_id' ? `concerns ${M('report_id ' + a.report)}` : `concerns ${M('uncovered_claim')}`
  const where = a.where ? `<p class="escmeta">${M('where')} ${esc(a.where)} · ${M('when')} ${esc(a.when)}</p>` : ''
  const door = o.door === false ? '' : `<a class="quiet" href="${o.door || 'AP-2--' + rowState(n) + '.html'}" aria-describedby="h-${a.id}">Open the act</a>`
  return `<div class="esc${loud ? ' high' : ''}" id="row-${a.id}">
<div class="esckick">${apKick(n, o)}</div>
<h2 class="escwho" id="h-${a.id}">${a.id} · card ${a.card}</h2>
${H('H-8', null, 'p', 'class="reasonlabel"')}
<div class="well draftwell">“${esc(a.words)}”</div>
${where}
<p class="escmeta">${kind} · waiting ${M(a.wait)} · held by ${M(a.held || 'null')}${a.overlay ? ` · ${M('overlay ' + a.overlay)}` : ''}</p>
${o.extra || ''}
${door}
${o.act || ''}
</div>`
}
export function rowState(n) {
  return { 1: 'row-handling-mine', 2: 'row-coverage-mine', 3: 'row-held-by-other', 4: 'row-held-by-nobody', 5: 'row-live-emergency', 6: 'row-contested-seat-is-me' }[n]
}
/** the appeals card: R-3 (the screen exists by a decision beyond ruling 252), R-7 (her words) */
export function apCard(inner, countHtml) {
  return REG('R-3', 'the answering seat has a screen by the decision of 22 November, beyond ruling 252; he may strike it',
    `<div class="card esccard">${countHtml ? `<div class="escwhat" id="count" tabindex="-1">${countHtml}</div>` : ''}${REG('R-7', 'her words stand whole in a well, with a lead that says whose they are; no other surface repeats them', inner)}${DRAFT}</div>`)
}

export const HO = {
  391: { id: 'ep-0391', card: 'C-2186', phase: 'awaiting_human', origin: '50m ago', basis: 'tripwire', firstDue: 'passed 35m ago', owner: 'loop-night', status: 'disabled', page: 'delivered', attempts: [['completed', '01:22', 'gateway_accepted']] },
  385: { id: 'ep-0385', card: 'C-2183', phase: 'manual_required', origin: '44m ago', basis: 'tripwire', firstDue: 'missed 12m ago', missed: '12m ago', owner: null, status: 'unassigned', page: 'unconfigured_contact', attempts: [['failed', '01:28', 'unconfigured_contact']] },
  398: { id: 'ep-0398', card: 'C-2190', phase: 'awaiting_human', origin: '31m ago', basis: 'tripwire', firstDue: 'met', owner: 'r-okafor', status: 'active', page: 'delivered', attempts: [['completed', '01:41', 'gateway_accepted']] },
  412: { id: 'ep-0412', card: 'C-2221', phase: 'awaiting_human', origin: '6m ago', basis: 'tripwire', firstDue: 'in 4m', owner: null, status: 'unassigned', page: 'pending', attempts: [] },
  377: { id: 'ep-0377', card: 'C-2179', phase: 'human_confirmed', origin: '1h ago', basis: 'manual', firstDue: 'met', owner: 'r-okafor', status: 'active', page: 'delivered', recovery: true, attempts: [['completed', '01:05', 'gateway_accepted']] },
}
export const HO_ORDER = [391, 385, 398, 412]
export function hoKick(n) {
  const h = HO[n]
  if (h.missed) return H('H-63', `first_deadline_missed_at ${h.missed}`)
  if (h.status === 'disabled') return H('H-62', 'owner_status: disabled')
  if (h.status === 'active') return H('H-61', 'owner_status: active')
  return H('H-60', 'owner_status: unassigned')
}
export function hoRow(n, o = {}) {
  const h = HO[n]
  const loud = !!h.missed
  const att = h.attempts.length
    ? h.attempts.map(([st, at, out]) => `${M('attempt')} ${M(st)} ${M(at)} · ${M('outcome ' + out)}`).join('<br>')
    : `${M('attempts: none yet')}`
  const door = o.door === false ? '' : `<a class="quiet" href="${o.door}" aria-describedby="h-${h.id}">Open the act</a>`
  return `<div class="esc${loud ? ' high' : ''}" id="row-${h.id}">
<div class="esckick">${o.kick || hoKick(n)}</div>
<h2 class="escwho" id="h-${h.id}">${h.id} · card ${h.card}</h2>
<p class="escmeta">${M('phase ' + h.phase)}${h.recovery ? ' · ' + M('recovery_pending: true') : ''} · origin ${M(h.origin)} (${M(h.basis)}) · first due ${M(h.firstDue)}</p>
<p class="escmeta">owner ${M(h.owner || 'null')} · ${M('owner_status ' + h.status)} · page ${M(h.page)}</p>
<p class="escmeta">${att}</p>
${o.extra || ''}
${door}
${o.act || ''}
</div>`
}
export function hoCard(inner, countHtml) {
  return REG('R-17', 'the emergency-handoffs card exists, stands in this order, and is amber only on a recorded missed deadline — none of it ruled',
    `<div class="card esccard">${countHtml ? `<div class="escwhat" id="count" tabindex="-1">${countHtml}</div>` : ''}${inner}${DRAFT}</div>`)
}

// ── the last inch, as built (Escalations.tsx), and what this round adds ─────
export const LI = [
  { ref: 'loop-wren', task: 't-901', reason: 'channel_failed', high: true, wait: '40m' },
  { ref: 'loop-okafor', task: 't-902', reason: 'unreached_timeout', wait: '40m', taken: ['ops-lead', '25m'] },
  { ref: 'loop-nadia', task: 't-903', reason: 'endpoint_suppressed', wait: '40m' },
  { ref: 'loop-tam', task: 't-904', reason: 'unreached_timeout', wait: '40m', taken: ['loop-night', '30m'], left: true },
  ...[5, 6, 7, 8, 9, 10, 11, 12].map((i) => ({ ref: `loop-res-${String(i).padStart(2, '0')}`, task: `t-9${String(i).padStart(2, '0')}`, reason: 'unreached_timeout', wait: '40m' })),
]
const WHY = { unreached_timeout: 'S-31', endpoint_suppressed: 'S-32', channel_failed: 'S-33' }

export function closeAct(p, o = {}) {
  if (o.seat === 'out') return W('S-12', undefined, 'p', 'class="unsigned"')
  const id = `close-${p.task}`
  return `<div class="escact">
<label class="reasonlabel" for="walk-${p.task}">${W('S-13')} (required)</label>
<input id="walk-${p.task}" class="reasonin" data-req data-need="how you reached them" autocomplete="off"${o.value ? ` value="${esc(o.value)}"` : ''}>
${hold({ id, label: W('S-14'), small: W('S-15', `closed by ${SEAT.name} · reason required · sealed`), b: W('S-16'), wmeta: W('S-17'), armed: !!o.value, missing: 'how you reached them' })}
</div>`
}

/** the take act FU-2 adds (no route: R-18). My reading: the hold alone, no reason, as Dispatch.tsx's reasonless acts. */
export function takeAct(p, o = {}) {
  const id = `take-${p.task}`
  return REG('R-18', 'taking: one recorded act, read here as the hold alone with no reason; no route records it today',
    NW(`<div data-act data-state="${o.locked ? 'locked' : 'open'}">${hold({ id, label: H('H-70'), small: `taken by ${SEAT.name} · recorded`, b: H('H-71'), wmeta: 'writes who has this follow-up and since when · reaches nobody', armed: true, next: o.next, holding: o.holding, locked: o.locked })}</div>`, 'div'))
}

export function liRow(p, o = {}) {
  const loud = p.high
  const taken = o.taken !== undefined ? o.taken : p.taken
  let takenLine
  if (o.takenHtml) takenLine = o.takenHtml
  else if (!taken) takenLine = REG('R-18', 'who has a follow-up is not on the wire', NW(`<p class="escmeta">${H('H-68')}</p>`, 'div'))
  else takenLine = REG('R-18', 'who has a follow-up, and since when, is not on the wire', NW(`<p class="escmeta">${H('H-69')} · ${M(taken[0])} · since ${M(taken[1])}</p>`, 'div'))
  const take = o.take === false || taken ? '' : takeAct(p, o.takeOpts || {})
  return `<div class="esc${loud ? ' high' : ''}" id="row-${p.task}">
<div class="esckick">${W('S-18', loud ? 'high need · unreached' : 'unreached')}</div>
<h2 class="escwho" id="h-${p.task}">${p.ref}</h2>
<div class="escwhy">${W(WHY[p.reason])}</div>
<div class="escmeta">${W('S-19')} ${M('seat-loop-desk')} · ${M('urgent')} ${W('S-22')} ${M(p.wait)}</div>
${takenLine}
${o.extra || ''}
${take}
${o.close === false ? '' : closeAct(p, { seat: o.seat, value: o.closeValue })}
</div>`
}
export function liCard(inner, count = '12', focus = false) {
  const head = focus ? `<div class="escwhat" id="count" tabindex="-1">notice ${M('N-3301')} · one of ${count} people this notice did not reach</div>`
    : `<div class="escwhat" id="count" tabindex="-1">${count} ${W('S-23')}</div>`
  return `<section class="escalations" aria-label="${esc('Unreached — the last inch')}"><div class="card esccard">${head}${inner}${DRAFT}</div></section>`
}
export { W, H, M, DRAFT, D16, REG, NW, SEAT, esc, Htext, NEEDS }
