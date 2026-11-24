// Shared pieces for the generator of variant 2. Every sentence of the
// founder's register is read from the brief's words.json, never typed here,
// so that a sentence on a page is his byte for byte.
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import path from 'node:path'

const HERE = path.dirname(fileURLToPath(import.meta.url))
export const ROOT = path.resolve(HERE, '..')
export const BRIEF = path.resolve(ROOT, '..')
const words = JSON.parse(readFileSync(path.join(BRIEF, 'check/words.json'), 'utf8'))
const brief = JSON.parse(readFileSync(path.join(BRIEF, 'check/states.json'), 'utf8'))
export const WORDS = Object.fromEntries(words.entries.map((e) => [e.id, e]))
export const STATES = brief.states
export const SCREENS = brief.screens
export const HIS = Object.fromEntries(brief.his.map((h) => [h.id, h]))

export const MARK_SENT = WORDS['MARK-SENTENCE'].text // DRAFT — not seated
export const MARK_PAGE = WORDS['MARK-PAGE'].text // DRAFT, not locked

// The fictional cast (BRIEF.md, "The fictional cast"): nothing else appears.
export const CAST = {
  place: 'Aspen west entrance',
  noticePlace: 'Aspen Hall, level 2',
  role: 'Doors and access duty desk',
  policy: 'retention/v0:notice-delivery (fictional)',
  campus: 'Meridian Ridge University (synthetic)',
  DEV_MEMBER: 'member-demo@example.edu',
  code: '482913',
  minutes: '10',
  expiry: '22 November 2026 at 18:00',
}

export const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')

// ── the record of what each page carries, for WORDS.md and REGISTER.md ──
export const LOG = { page: null, NEW: {}, REG: {}, PROTO: {} }
export function setPage(id) { LOG.page = id }

// a slot that the cast does not fill is drawn as a slot, never as a value
export const slot = (label) => `<span class="slot">[${esc(label)}]</span>`

// every number dials (M3): 911, 555-01xx (demo); his "campus safety" in S-SAFE
// is made a link to Campus Safety's number without a word added (R-14)
export function telify(html, o = {}) {
  const cls = o.slab ? 'tel slab' : 'tel'
  let out = html.replace(/555-01(\d\d)( \(demo\))?|\b911\b/g, (m, d) => {
    const href = m === '911' ? 'tel:911' : `tel:555-01${d}`
    return `<a class="${cls}" dir="ltr" href="${href}">${m}</a>`
  })
  if (o.campusSafety) out = out.replace('campus safety', '<a class="tel inword" href="tel:555-0199">campus safety</a>')
  // a number never leaves its punctuation alone at the start of a line
  out = out.replace(/(<a class="tel[^"]*"[^>]*>[^<]*<\/a>)([.,;:])/g, '<span class="nb">$1$2</span>')
  return out
}

// fill a sentence's slots: from the cast, or with a drawn slot
export function fillSlots(text, slots = {}) {
  return esc(text).replace(/\{([^{}]+)\}/g, (m, k) => {
    if (k in slots) return slots[k]
    if (k === 'place') return esc(CAST.place)
    if (k === 'owner role') return esc(CAST.role)
    if (k === 'policy') return esc(CAST.policy)
    if (k === 'campus') return esc(CAST.campus)
    if (k === 'DEV_MEMBER') return esc(CAST.DEV_MEMBER)
    if (k === 'code') return esc(CAST.code)
    if (k === 'minutes') return esc(CAST.minutes)
    if (k === 'expiry') return esc(CAST.expiry)
    throw new Error('no value for slot ' + m)
  })
}

// one sentence of his register, whole, in one element
export function w(id, o = {}) {
  const e = WORDS[id]
  if (!e) throw new Error('no such sentence ' + id)
  let inner = o.inner ?? telify(fillSlots(e.text, o.slots), o)
  if (o.post) inner = o.post(inner)
  const tag = o.tag || 'span'
  const attrs = [`data-w="${id}"`]
  if (o.id) attrs.push(`id="${o.id}"`)
  if (o.cls) attrs.push(`class="${o.cls}"`)
  if (o.attrs) attrs.push(o.attrs)
  return `<${tag} ${attrs.join(' ')}>${inner}</${tag}>`
}
// plain text of a sentence, slots filled (for titles)
export function txt(id, slots = {}) {
  return WORDS[id].text.replace(/\{([^{}]+)\}/g, (m, k) => (k in slots ? slots[k] : ({ place: CAST.place, 'owner role': CAST.role, policy: CAST.policy, campus: CAST.campus, DEV_MEMBER: CAST.DEV_MEMBER, expiry: CAST.expiry }[k] ?? m)))
}
export const MARK = `<small class="mark">${MARK_SENT}</small>`
// a drafted sentence the product shows under its sentence mark
export const dp = (id, o = {}) => `<p${o.cls ? ` class="${o.cls}"` : ''}>${w(id, o)} ${MARK}</p>`
// a sentence with no sentence mark (seated, or shown under the page's one mark)
export const sp = (id, o = {}) => `<p${o.cls ? ` class="${o.cls}"` : ''}>${w(id, o)}</p>`

// HIS TO WRITE: the placeholder exactly as the brief gives it
export function his(id, o = {}) {
  const h = HIS[id]
  if (!h) throw new Error('no such placeholder ' + id)
  const text = (h.if_he_wants_one ? '[his sentence, if he wants one: ' : '[his sentence: ') + h.kind + ']'
  const tag = o.tag || 'p'
  return `<${tag} class="his${o.cls ? ' ' + o.cls : ''}" data-his="${id}"${o.id ? ` id="${o.id}"` : ''}${o.attrs ? ' ' + o.attrs : ''}>${esc(text)}</${tag}>`
}

// BUILDER'S words this variant wrote: listed in WORDS.md
export function nw(text, o = {}) {
  ;(LOG.NEW[LOG.page] = LOG.NEW[LOG.page] || []).push(text)
  const tag = o.tag || 'span'
  return `<${tag} data-w="NEW"${o.id ? ` id="${o.id}"` : ''}${o.cls ? ` class="${o.cls}"` : ''}${o.attrs ? ' ' + o.attrs : ''}>${esc(text)}</${tag}>`
}
// prototype scaffolding: not a member's word, listed apart in WORDS.md
export function pw(text, o = {}) {
  ;(LOG.PROTO[LOG.page] = LOG.PROTO[LOG.page] || []).push(text)
  const tag = o.tag || 'span'
  return `<${tag} data-w="NEW"${o.cls ? ` class="${o.cls}"` : ''}>${esc(text)}</${tag}>`
}

// FOR THE FOUNDER'S REGISTER, in place
export function reg(id, line) {
  if (!line) throw new Error('register note without its line: ' + id)
  ;(LOG.REG[id] = LOG.REG[id] || { lines: new Set(), pages: new Set() })
  LOG.REG[id].lines.add(line); LOG.REG[id].pages.add(LOG.page)
  return `<p class="reg" data-register="${id}">FOR THE FOUNDER'S REGISTER · ${id} · ${esc(line)}</p>`
}
