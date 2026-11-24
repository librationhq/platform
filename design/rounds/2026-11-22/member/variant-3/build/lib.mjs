// Shared helpers for the generator. Every sentence of his, and every sentence the product shows,
// is read out of the brief's own register (../../check/words.json) by id and never retyped here.
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

export const HERE = path.dirname(fileURLToPath(import.meta.url))
export const ROOT = path.resolve(HERE, '..')
export const CHECKDIR = path.resolve(ROOT, '..', 'check')
const wordsJson = JSON.parse(fs.readFileSync(path.join(CHECKDIR, 'words.json'), 'utf8'))
export const WORDS = Object.fromEntries(wordsJson.entries.map((e) => [e.id, e]))
export const BRIEF = JSON.parse(fs.readFileSync(path.join(CHECKDIR, 'states.json'), 'utf8'))
export const HIS = Object.fromEntries(BRIEF.his.map((h) => [h.id, h]))
export const STATE_LINE = Object.fromEntries(BRIEF.states.map((s) => [s.id, s]))
export const SENT_MARK = WORDS['MARK-SENTENCE'].text

// ── the fictional cast (BRIEF.md, "The fictional cast") ───────────────────
export const CAST = {
  campus: 'Meridian Ridge University (synthetic)',
  place: 'Aspen west entrance',
  place2: 'Cedar Library',
  place3: 'Aspen Hall lobby',
  owner: 'Doors and access duty desk',
  policy: 'retention/v0:notice-delivery (fictional)',
  dev: 'member-demo@example.edu',
  contact: 'loop-nadia@example.edu',
  code: '480215',
  minutes: '10',
}
export const HER_WORDS = 'The west entrance door of Aspen Hall will not open from outside. The push button does nothing, so people using wheelchairs are going all the way round to the lobby.'
export const HER_DANGER_WORDS = 'There is smoke coming out of a ceiling vent in the Aspen Hall lobby and someone near it is coughing.'
export const HER_CONTEST = 'The door still does not open from outside. Nobody came, but my report says it is closed.'

export const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')

// every number a phone can dial is a tel: link (M3); it stays left to right on a mirrored page
export function dial(escaped, opt = {}) {
  let t = escaped.replace(/911|555-01\d\d(?: \(demo\))?/g, (m) => {
    const d = m.match(/^[\d-]+/)[0]
    return `<a class="tel" dir="ltr" href="tel:${d}">${m}</a>`
  })
  if (opt.campusSafety) t = t.replace('campus safety', '<a class="tel words" href="tel:555-0199">campus safety</a>')
  if (opt.strongFirst) t = t.replace(/^([^ ]+)/, '<strong>$1</strong>')
  return t
}

export const slot = (what) => ({ html: `<span class="slot">⟨${esc(what)}⟩</span>` })

// the words, by id, with their slots filled only from the cast or drawn as a slot
export function text(id, slots = {}, opt = {}) {
  const e = WORDS[id]
  if (!e) throw new Error('no such word id: ' + id)
  let out = ''
  for (const part of e.text.split(/(\{[^{}]+\})/)) {
    const m = part.match(/^\{([^{}]+)\}$/)
    if (!m) { out += dial(esc(part), opt); continue }
    if (!(m[1] in slots)) throw new Error(`slot {${m[1]}} not given for ${id}`)
    const v = slots[m[1]]
    out += typeof v === 'object' && v ? v.html : dial(esc(v), opt)
  }
  return out
}

export const needsMark = (id) => WORDS[id].status === 'DRAFT' && WORDS[id].mark === 'sentence'
export const mark = () => `<small class="mark">${esc(SENT_MARK)}</small>`

// one sentence in its element
export function W(id, slots = {}, o = {}) {
  const tag = o.tag || 'span'
  const attrs = o.attrs ? ' ' + o.attrs : ''
  const cls = o.cls ? ` class="${o.cls}"` : ''
  return `<${tag} data-w="${id}"${cls}${attrs}>${text(id, slots, o)}</${tag}>`
}
// a paragraph of one or more sentences, carrying one sentence mark if any of them is a marked draft
export function P(items, o = {}) {
  const list = Array.isArray(items) ? items : [items]
  let marked = false
  const inner = list.map((it) => {
    if (typeof it === 'string' && WORDS[it]) { if (needsMark(it)) marked = true; return W(it, o.slots || {}, o) }
    if (it && it.id) { if (needsMark(it.id)) marked = true; return W(it.id, it.slots || {}, { ...o, ...it }) }
    return it
  }).join(' ')
  const cls = o.pcls ? ` class="${o.pcls}"` : ''
  const attrs = o.pattrs ? ' ' + o.pattrs : ''
  return `<p${cls}${attrs}>${inner}${marked && o.mark !== false ? ' ' + mark() : ''}</p>`
}

// a placeholder for a sentence that is his to write, exactly as the brief gives it
export function H(id, o = {}) {
  const h = HIS[id]
  if (!h) throw new Error('no such placeholder: ' + id)
  const words = (h.if_he_wants_one ? '[his sentence, if he wants one: ' : '[his sentence: ') + h.kind + ']'
  const tag = o.tag || 'p'
  const attrs = o.attrs ? ' ' + o.attrs : ''
  return `<${tag} class="his${o.cls ? ' ' + o.cls : ''}" data-his="${id}"${attrs}>${esc(words)}</${tag}>`
}

// a note for the founder's register, in place
export const REGISTER_USE = new Map() // id -> Set(page)
export const V_POINTS = {}
let currentPage = ''
export const setPage = (id) => { currentPage = id }
export function R(id, line) {
  if (!REGISTER_USE.has(id)) REGISTER_USE.set(id, new Map())
  REGISTER_USE.get(id).set(currentPage, line)
  return `<p class="reg" data-register="${id}">FOR THE FOUNDER'S REGISTER · ${id} · ${esc(line)}</p>`
}
export function V(id, line, full) {
  V_POINTS[id] = V_POINTS[id] || full || line
  return R(id, line)
}

// a word of the builder's own: listed for WORDS.md, and marked NEW for the floor tool
export const NEW_WORDS = new Map() // text -> Set(page)
export function N(words, o = {}) {
  if (!NEW_WORDS.has(words)) NEW_WORDS.set(words, new Set())
  NEW_WORDS.get(words).add(currentPage)
  const tag = o.tag || 'span'
  const attrs = o.attrs ? ' ' + o.attrs : ''
  const cls = o.cls ? ` class="${o.cls}"` : ''
  return `<${tag} data-w="NEW"${cls}${attrs}>${esc(words)}</${tag}>`
}

// a builder's word that a script shows later (it is listed, and carries no markup here)
export function NW(words) {
  if (!NEW_WORDS.has(words)) NEW_WORDS.set(words, new Set())
  NEW_WORDS.get(words).add(currentPage)
  return words
}
