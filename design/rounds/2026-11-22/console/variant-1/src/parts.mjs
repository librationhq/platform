// The fictional case of appendix C, and the parts every frame composes.
import { esc, W, H, MARK, HERMARK, mono, reg, nowire, SEAT, hold, field, choices, refused, text } from './common.mjs'

// ───────────────────────── appendix C · the appeals ──────────────────────────
// The read's order: live emergency holds lead, then oldest first.
export const APPEALS = {
  a5: { id: 'apl-0605', card: 'crd-4462', kind: 'coverage', held: 'dean-rivera', age: '4m', overlay: 'engaged', state: 'routed',
    words: 'There is a smell of gas on level 2 of Aspen Hall and no one has warned us.', where: 'Aspen Hall, level 2', when: 'tonight' },
  a4: { id: 'apl-0604', card: 'crd-4461', kind: 'coverage', held: null, age: '2d', state: 'opened',
    words: 'I was not warned that Loop Hall was closed.', where: 'Loop Hall', when: 'Wednesday' },
  a2: { id: 'apl-0602', card: 'crd-4460', kind: 'coverage', held: 'dean-rivera', age: '1d', state: 'routed',
    words: 'I live on level 2 of Aspen Hall. The lift was out on Friday evening and nobody told me. Tam on my floor got a text. I did not, and I waited at the lift for an hour.', where: 'Aspen Hall, level 2', when: 'Friday evening' },
  a3: { id: 'apl-0603', card: 'crd-4371', kind: 'handling', report: 'rpt-8702', held: 'r-okafor', age: '5h', state: 'routed',
    words: 'Your page says the fix held. The stair light in Cedar Library is still out.' },
  a1: { id: 'apl-0601', card: 'crd-4402', kind: 'handling', report: 'rpt-8810', held: 'dean-rivera', age: '3h', state: 'routed',
    words: 'The north entrance of Aspen Hall is on campus. I use that ramp every day and the door has been locked since Thursday. Saying this is not the campus\'s to fix is wrong.' },
  a6: { id: 'apl-0606', card: 'crd-4405', kind: 'handling', report: 'rpt-8790', held: 'dean-rivera', age: '2h', state: 'routed',
    words: 'The door was marked fixed and it is not.' },
}
export const ORDER = ['a5', 'a4', 'a2', 'a3', 'a1', 'a6']

/** Her words: whole, in the well for text the operator did not write, under his lead (H-8). */
export function herWords(a) {
  return `${H(8, { tag: 'p', cls: 'reasonlabel' })}<div class="well draftwell">“${esc(a.words)}”</div>`
    + (a.kind === 'coverage'
      ? `<div class="kv"><span class="k mono">where</span><span class="v">${esc(a.where)}</span></div><div class="kv"><span class="k mono">when</span><span class="v">${esc(a.when)}</span></div>`
      : '')
}
const kindWord = (a) => a.kind === 'coverage' ? 'uncovered_claim' : `report_id ${a.report}`

/**
 * One appeal row (AP-2). Thesis 1: the row says what is owed and opens the
 * room; the answer is taken in the room, under the case it binds.
 */
export function appealRow(fid, k, { kick = null, extraKick = '', door = true, doorHref = '', meta = null, after = '', high = null } = {}) {
  const a = APPEALS[k]
  const mine = a.held === SEAT.handle
  const kicker = kick ?? (a.held === null ? H(6) : mine ? H(4) : H(5))
  const loud = high ?? (a.overlay === 'engaged' || a.overlay === 'contact_attempted')
  const metaHtml = meta ?? (`${a.held ? `held by ${mono(a.held)}` : `held by ${mono('null')} — no seat holds it`}`
    + (a.overlay ? ` · ${mono('overlay: ' + a.overlay)}` : '')
    + ` ${W('S-22')} ${mono(a.age)}`)
  return `<div class="esc${loud ? ' high' : ''}" id="${fid}-${k}">`
    + `<div class="esckick">${kicker}</div>${extraKick}`
    + `<div class="escwho">${esc(a.id)} · ${esc(kindWord(a))} · ${esc(a.state)}</div>`
    + herWords(a)
    + `<div class="escmeta">${metaHtml}</div>`
    + after
    + (door ? `<div class="rowdoor"><a class="quiet" href="${doorHref || roomHref(k)}">Open the case-room</a><span class="escmeta">${mono('?card=' + a.card)}</span></div>` : '')
    + `</div>`
}
export function roomHref(k) {
  return { a1: 'appeal-room.html#AP-4--rest', a2: 'appeal-room.html#AP-3--rest', a3: 'appeal-room.html#AP-5--offered', a4: 'appeal-room.html#AP-5--rest', a5: 'appeal-room.html#AP-3--rest', a6: 'appeals.html#AP-2--row-contested-seat-is-me' }[k]
}
export const R3 = () => reg('R-3', 'the answering seat has a console card at all: decided on 22 November under his delegation, beyond ruling 252, for the seat only. It is a card in the Escalations grammar under the DRAFT mark; its name, calm line and count line are his.')
export const R22 = () => reg('R-22', 'the door from a row into its case is the drawn .quiet “Open the case-room”, and the room is addressed by ?card= as the ledger is today; no picker, tab or search is invented. In this variant every act that seals an answer, a verdict or a correction is taken in the room, under the case it binds.')

/** The appeals card (AP-1): a card in the Escalations grammar. */
export function appealsCard(fid, { rows = ORDER, count = 6, inner = null, r3 = false } = {}) {
  const body = inner ?? (`<div class="card esccard"><div class="escwhat">${count} · ${H(3)}</div>`
    + rows.map((k) => appealRow(fid, k)).join('') + `${MARK()}</div>`)
  return `<section class="appeals" aria-labelledby="${fid}-apname">${H(1, { tag: 'p', cls: 'lanename', attrs: `id="${fid}-apname"` })}${r3 ? R3() : ''}${body}</section>`
}

// ───────────────────────── appendix C · the follow-ups ───────────────────────
export const FOLLOWUPS = [
  { ref: 'loop-wren', task: 'rr-1101', reason: 'channel_failed', high: true },
  { ref: 'loop-okafor', task: 'rr-1102', reason: 'unreached_timeout', taken: ['ops-lead', '25m'] },
  { ref: 'loop-nadia', task: 'rr-1103', reason: 'endpoint_suppressed' },
  { ref: 'loop-tam', task: 'rr-1104', reason: 'unreached_timeout', taken: ['loop-night', '30m'], left: true },
  ...[5, 6, 7, 8, 9, 10, 11, 12].map((n) => ({ ref: `loop-res-${String(n).padStart(2, '0')}`, task: `rr-11${String(n).padStart(2, '0')}`, reason: 'unreached_timeout' })),
]
export const WHY = { channel_failed: 'S-33', endpoint_suppressed: 'S-32', unreached_timeout: 'S-31' }

// ───────────────────────── appendix C · the handoffs ─────────────────────────
export const HANDOFFS = [
  { ep: 'ep-0091', card: 'crd-4470', status: 'unassigned', phase: 'awaiting_human', origin: '6m', originAt: '02:04', due: '02:14', attempts: [['queued', '02:04', 'c-1']] },
  { ep: 'ep-0092', card: 'crd-4471', status: 'active', owner: 'r-okafor', phase: 'owner_engaged', origin: '31m', originAt: '01:39', due: '01:49', attempts: [['observed', '01:40', 'c-1']] },
  { ep: 'ep-0093', card: 'crd-4472', status: 'disabled', owner: 'loop-night', phase: 'owner_engaged', origin: '50m', originAt: '01:20', due: '01:30', attempts: [['observed', '01:22', 'c-1']] },
  { ep: 'ep-0094', card: 'crd-4473', status: 'unassigned', phase: 'manual_required', origin: '1h', originAt: '01:04', due: '01:14', missed: '12m', missedAt: '01:58', page: 'unconfigured_contact', attempts: [['failed', '01:05', 'c-1'], ['failed', '01:33', 'c-2']] },
]

// ───────────────────────── the room (thesis 1) ───────────────────────────────
/** The case-room: the head, the evidence, then the act under it; grave acts fold lowest. */
export function room(fid, { card, title, sub, parts = [] }) {
  return `<section class="caseroom" aria-labelledby="${fid}-room">`
    + `<div class="cr-head"><div><h3 id="${fid}-room">${title}</h3><div class="sub">${sub}</div></div><span class="sealchip">every entry sealed as it lands</span></div>`
    + parts.join('') + `</section>`
}
/** An evidence entry (§5.6): .said over .prov. */
export const entry = (said, prov, cls = '') => `<div class="entry${cls ? ' ' + cls : ''}"><span class="said">${said}</span><span class="prov">${prov}</span></div>`
export const entries = (label, list) => `<div class="card entries" role="group" aria-label="${esc(label)}">${list.join('')}</div>`
/** A presumed entry: all three signals (italic, dotted, and the amber words). */
export const presumed = (said, from) => entry(said, `<b>presumed</b> · ${from} · <b>no human has confirmed it</b>`, 'presumed')

/** The ledger as built: time is the spine; his sentence where he gave one, the raw word in mono where he has not. */
export function ledger(fid, rows, { title = 'The ledger', chain = '' } = {}) {
  return `<div class="card panel" role="group" aria-labelledby="${fid}-led"><div class="lhead"><h4 id="${fid}-led">${title}</h4>${chain ? `<span class="verify"><span class="sealchip">${chain}</span></span>` : ''}</div>`
    + rows.map((r) => `<article class="lentry"><time class="when">${r.at}</time><div><h5 class="${r.mapped ? '' : 'mono'}">${esc(r.head)}</h5>`
      + `<div class="who">${r.who}</div>${r.extra || ''}<span class="sealchip">${esc(r.ev)} · sealed ${r.at}</span></div></article>`).join('')
    + `</div>`
}
export const actOf = (h) => `act of <b>${esc(h)}</b>`
export const bySys = (s = 'a system job') => `by <b class="mono">system</b> · ${s}`

/** The grave stack (§5.6): folded <details>, lowest in the room. `open` names the fold shown open. */
export function grave(fid, folds) {
  return `<div class="card grave" role="group" aria-label="Grave acts on this card">` + folds.map((f) =>
    `<details${f.open ? ' open' : ''} id="${fid}-${f.key}"><summary>${f.summary}</summary><div class="inner">${f.inner || ''}</div></details>`).join('') + `</div>`
}

/** The sign-in card offered in place, after a 401 (2.0 session-ended). */
export { signin } from './common.mjs'

/** An act card in §5.3's order: kicker → title → well → terms → action row. */
export function actcard(fid, { kicker, title, body, id = '' }) {
  return `<div class="card theact" role="group" aria-labelledby="${fid}-acttitle"${id ? ` id="${id}"` : ''}><div class="kicker notekick">${kicker}</div><h4 id="${fid}-acttitle">${title}</h4>${body}${MARK()}</div>`
}

/** What her page will say (R-8): his and the product's sentences, verbatim, each unseated one with her page's mark. */
export function herPage(fid, lines, { label = 'Her page, after this act, will read:', key = 'herpage' } = {}) {
  return `<p class="reasonlabel" id="${fid}-${key}">${label}</p><div class="well draftwell herpage" role="group" aria-labelledby="${fid}-${key}">`
    + lines.map((l) => `<p>${l.html}${l.draft ? HERMARK() : ''}</p>`).join('') + `</div>`
}
export const R8 = (first = false) => reg('R-8', first
  ? 'the seat is shown, before it seals, the sentences the member will read, each quoted verbatim and each unseated one carrying her page’s own mark; no built console surface quotes a member page today. The seat’s typed reason never appears in it.'
  : 'her page quoted before the act, as in AP-3/outcome-chosen.')

export { esc, W, H, MARK, HERMARK, mono, reg, nowire, SEAT, hold, field, choices, refused, text }
