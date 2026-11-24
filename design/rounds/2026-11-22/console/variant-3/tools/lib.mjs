// lib.mjs — the shared pieces of variant 3 ("the brief and one act").
// Everything here composes the sealed grammar; every sentence key is read
// from the round's BRIEF.md so a seated sentence is copied, never retyped.
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
export const OUT = path.resolve(HERE, '..')
export const BRIEF = path.resolve(OUT, '..', 'BRIEF.md')
const REPO = '[home]'

// ── the sentences, read from the brief exactly as its own check reads them ──
const brief = fs.readFileSync(BRIEF, 'utf8')
const flat = (s) => s.replace(/&amp;/g, '&').replace(/ /g, ' ').replace(/[*`]/g, '').replace(/\s+/g, ' ').trim()
export const SENT = new Map()
for (const m of brief.matchAll(/^\|\s*((?:S|D)-\d+[a-z]?)\s*\|\s*«([\s\S]*?)»\s*\[/gm)) SENT.set(m[1], flat(m[2]))
for (const m of brief.matchAll(/^\|\s*(H-\d+)\s*\|\s*(\[his sentence: [^\]]+\])/gm)) SENT.set(m[1], flat(m[2]))
export const FRAMES = JSON.parse(/<!-- FRAMES:BEGIN -->\s*```json\s*([\s\S]*?)```/.exec(brief)[1]).items

export const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
const s = (k) => { if (!SENT.has(k)) throw new Error('no sentence ' + k); return SENT.get(k) }

/** a seated or draft sentence, verbatim (slots filled by the caller) */
export const W = (k, text = s(k), tag = 'span', attrs = '') => `<${tag} data-words="${k}"${attrs ? ' ' + attrs : ''}>${esc(text)}</${tag}>`
/** his placeholder, exactly as part 1.D gives it, optionally followed by the raw wire word */
export const H = (k, raw = null, tag = 'span', attrs = '') =>
  `<${tag} data-words="${k}"${attrs ? ' ' + attrs : ''}>${esc(s(k))}${raw != null ? ` <span class="mono">${esc(raw)}</span>` : ''}</${tag}>`
export const Htext = (k, raw = null) => s(k) + (raw != null ? ' ' + raw : '')
export const M = (raw) => `<span class="mono">${esc(raw)}</span>`
export const DRAFT = `<p class="exportnote" data-words="D-15">DRAFT, not locked</p>`
export const D16 = `<small data-words="D-16">DRAFT — not seated</small>`
/** a point of part 6 met in place: the caption comes first, so the element's text begins with the words */
export const REG = (r, note, inner = '', tag = 'div', attrs = '') =>
  `<${tag} data-register="${r}"${attrs ? ' ' + attrs : ''}><p class="regmark">FOR THE FOUNDER’S REGISTER · ${r} · ${note}</p>${inner}</${tag}>`
/** a datum no route serves */
export const NW = (html, tag = 'span') => `<${tag} data-wire="none">${html}</${tag}>`

export const SEAT = { handle: 'dean-rivera', name: 'Dean Rivera', mast: 'Meridian Ridge · Dean Rivera' }

// ── the needs clauses the brief would speak: his, every one (thesis 3's own risk) ──
export const NEEDS = {
  room: '[his sentence: the brief’s needs clause, naming the one thing that needs this seat first]',
  calm: '[his sentence: the brief when nothing on this seat needs a human]',
  appeal: '[his sentence: the brief’s needs clause when an appeal is the one thing in focus]',
  handoff: '[his sentence: the brief’s needs clause when an emergency handoff is the one thing in focus]',
  followup: '[his sentence: the brief’s needs clause when an unreached person’s follow-up is the one thing in focus]',
  triage: '[his sentence: the brief’s needs clause when a report waiting for a person’s judgment is the one thing in focus]',
  notice: '[his sentence: the brief’s needs clause when a notice is the one thing in focus]',
  workorder: '[his sentence: the brief’s needs clause when a work order waits for its cause]',
  verify: '[his sentence: the brief’s needs clause when a fix waits to be shown as held]',
  correct: '[his sentence: the brief’s needs clause when this campus must say it was wrong]',
  session: '[his sentence: the brief’s needs clause when this seat’s session is the thing in focus]',
}

// ── the stylesheet: the sealed sheets verbatim, then the candidate's drawn
//    classes this variant composes, then the few rules it adds (NOTES.md) ──
const tokens = fs.readFileSync(path.join(REPO, 'web/src/console/console-tokens.css'), 'utf8')
const shell = fs.readFileSync(path.join(REPO, 'web/src/console/console-shell.css'), 'utf8')
const added = `
/* ════════ VARIANT 3 · what this prototype adds to the two sealed sheets ════════
   Every class below is either DRAWN in the locked candidate (line cited) and
   not yet in a sealed sheet, or added by this variant and named in NOTES.md
   with its register point. No colour literal, no size off the ladder. */
body.console { margin: 0; min-height: 100vh; }
.console :where(h1, h2, h3, p, ul, ol, fieldset, figure) { margin: 0; }
.console :where(ul, ol) { padding: 0; list-style: none; }
.console a { color: var(--ink-soft); text-decoration: underline; text-underline-offset: 4px; }
.console .safety small { display: block; font-size: var(--fs-fine); }
/* candidate L89-93: the brief, the needs clause, the rest, its attribution */
.console .brief { font-size: var(--fs-brief); line-height: 1.62; }
.console .brief .needs { font-weight: 600; border-bottom: 1px solid var(--acc-line); }
.console .brief .rest { color: var(--ink-soft); }
.console .briefattr { color: var(--ink-muted); margin: 6px 0 22px; }
/* candidate L103-106: the whisper row and its doors */
.console .whisper { margin-top: 36px; padding-top: 14px; border-top: 1px solid var(--hair2); }
.console .doors { font-size: var(--fs-link); }
.console .doors li { padding: 2px 0; }
/* R-27: a door and a ghost are pointer targets of at least 24px by padding */
.console .doors a { display: inline-block; padding: 5px 0; color: var(--ink-soft); }
.console .ghost { padding: 5px 2px; min-height: 24px; }
.console a.quiet { display: inline-block; text-decoration: none; margin-top: 10px; }
/* candidate L174-180: the grave fold */
.console .grave { margin-top: 16px; }
.console .grave summary { cursor: pointer; padding: 12px 18px; font-size: var(--fs-meta); color: var(--ink-muted); min-height: 44px; }
.console .grave summary { list-style: none; }
.console .grave summary::-webkit-details-marker { display: none; }
.console .grave .inner { padding: 2px 18px 16px; font-size: var(--fs-note); color: var(--ink-soft); }
/* the built headings, one level up so a page's outline has no hole (as Ledger.tsx did) */
.console h1.stormbrief { margin: 0 0 4px; }
.console h1.brief { font-weight: 400; margin: 0 0 4px; }
.console h2.escwho { margin: 0; }
.console .signin h2 { font: 600 var(--fs-case) / 1.35 var(--ui); margin: 0 0 14px; }
.console .railcard h2 { font: 600 var(--fs-kicker) / 1 var(--mono); letter-spacing: .06em; text-transform: uppercase; color: var(--struct-text); margin-bottom: 9px; }
.console .room > div { min-width: 0; }
/* the unarmed hold (R-30): the reason is in text, the opacity is the built one */
.console .signhold[aria-disabled="true"] { opacity: .55; }
.console select.reasonin { appearance: auto; }
/* a date-time field holds its focus in an inner segment: the ink ring is drawn on the field itself */
.console input[type="datetime-local"]:focus-within { outline: 2px solid var(--ink); outline-offset: 2px; }
.console .esc .well { margin: 8px 0 6px; }
.console .escact .reasonin { max-width: 420px; }
.console .escact fieldset { border: 0; padding: 0; }
.console .refused b { font-weight: 600; }
/* long machine ids wrap rather than push the page sideways (A-10) */
.console .escwho, .console .mono, .console .escmeta, .console .kicker, .console .termsmeta, .console .wmeta { overflow-wrap: anywhere; }
/* the masthead keeps one line: the seat's name, then the R-1 mark and the control */
.console .mast > div { display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; }
.console .mast .regmark { margin: 0; }
.console .draftwell p + .termsmeta { margin-top: 12px; }
.console .draftwell p + p { margin-top: 4px; }
/* the register mark and the prototype's own navigation: scaffolding for his eye, never built */
.console .regmark { font-size: var(--fs-fine); color: var(--ink-muted); border-left: 2px solid var(--hair-strong); padding: 1px 0 1px 8px; margin: 10px 0 6px; max-width: 640px; }
.console .protonav { max-width: 1040px; margin: 28px auto 0; padding: 14px 24px 48px; border-top: 1px solid var(--hair2); font-size: var(--fs-fine); color: var(--ink-muted); }
.console .protonav a { display: inline-block; padding: 5px 0; margin-right: 14px; }
.console .protonav p { margin: 0 0 6px; }
/* R-23: at a phone's width the act stays full-width and heavy; structure goes, honesty stays */
@media (max-width: 640px) {
  .console .surface { padding: 22px 16px 32px; border-radius: var(--r-lg); }
  .console .actrow .fill, .console .signin .fill { width: 100%; }
  .console .wnote { max-width: none; }
  .console .esccard { padding: 14px 15px; }
  .console .mast { margin-bottom: 26px; }
  .console .protonav { padding: 14px 16px 40px; }
}
`
export const CSS = tokens + '\n' + shell + '\n' + added

// ── the behaviour: the hold, the arming, the previews, the sign-out door ──
export const SCRIPT = `
(function () {
  var HOLD_MS = 900
  var ARMED = 'Armed — every required field holds words. Hold Space, or press and hold, until the ring closes. Enter does nothing.'
  function go(href) { if (!href) return; location.href = href + (href.indexOf('?') < 0 ? '?' : '&') + 'from=act' }
  function filled(f) {
    if (f.disabled) return true
    if (f.closest('[hidden]')) return true
    if (f.tagName === 'SELECT') return !!f.value
    if (!/\\S/.test(f.value)) return false
    if (f.dataset.shape) {
      var lines = f.value.split(/\\n/).map(function (l) { return l.trim() }).filter(Boolean)
      var re = new RegExp(f.dataset.shape)
      return lines.every(function (l) { return re.test(l) })
    }
    return true
  }
  function arm(act) {
    if (act.dataset.state === 'locked') return
    var hold = act.querySelector('[data-ceremony="hold"]'); if (!hold) return
    var need = []
    act.querySelectorAll('[data-req]').forEach(function (f) { if (!filled(f)) need.push(f.dataset.need) })
    hold.setAttribute('aria-disabled', need.length ? 'true' : 'false')
    var m = document.getElementById(hold.id + '-m')
    if (m) m.textContent = need.length ? 'Not armed — still needed: ' + need.join(', ') + '.' : ARMED
  }
  function preview(sel) {
    var act = sel.closest('[data-act]'); var v = sel.value
    act.querySelectorAll('[data-show-for]').forEach(function (el) {
      el.hidden = el.dataset.showFor.split(' ').indexOf(v || '-') < 0
    })
    act.querySelectorAll('[data-echo="' + sel.id + '"]').forEach(function (el) { el.textContent = v || 'none chosen' })
  }
  document.querySelectorAll('[data-act]').forEach(function (act) {
    act.querySelectorAll('select[data-preview]').forEach(function (sel) { sel.addEventListener('change', function () { preview(sel); arm(act) }) })
    act.addEventListener('input', function () { arm(act) })
  })
  document.querySelectorAll('[data-ceremony="hold"]').forEach(function (b) {
    var t = null
    function stop() { if (t) clearTimeout(t); t = null; b.classList.remove('holding') }
    function commit() {
      t = null
      var next = b.getAttribute('data-next')
      if (next) { go(next); return }
      var m = document.getElementById(b.id + '-m'); if (m) m.textContent = 'The hold completed. In this prototype this act leads to no further frame; see the list of states.'
      b.classList.remove('holding')
    }
    function start() {
      if (b.getAttribute('aria-disabled') === 'true') {
        var m = document.getElementById(b.id + '-m'); if (m) { var x = m.textContent; m.textContent = ''; setTimeout(function () { m.textContent = x }, 30) }
        return
      }
      if (t) return
      b.classList.add('holding'); t = setTimeout(commit, HOLD_MS)
    }
    b.addEventListener('pointerdown', function (e) { if (e.button === 0) start() })
    b.addEventListener('pointerup', stop); b.addEventListener('pointerleave', stop); b.addEventListener('pointercancel', stop)
    b.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') e.preventDefault()
      if (e.key === ' ') { e.preventDefault(); if (!e.repeat) start() }
    })
    b.addEventListener('keyup', function (e) { if (e.key === ' ') stop() })
    b.addEventListener('blur', stop)
    b.addEventListener('click', function (e) { e.preventDefault() })
  })
  // R-29: one press starts the same 900ms; a second, separate press seals.
  document.querySelectorAll('[data-latch]').forEach(function (l) {
    var hold = document.getElementById(l.getAttribute('data-latch'))
    var confirm = document.getElementById(l.getAttribute('data-confirm'))
    var t = null
    function cancel() { if (t) clearTimeout(t); t = null; hold.classList.remove('holding'); confirm.hidden = true; l.setAttribute('aria-pressed', 'false') }
    l.addEventListener('click', function () {
      if (hold.getAttribute('aria-disabled') === 'true') return
      if (t || !confirm.hidden) { cancel(); return }
      l.setAttribute('aria-pressed', 'true'); hold.classList.add('holding')
      t = setTimeout(function () { t = null; confirm.hidden = false; confirm.focus() }, HOLD_MS)
    })
    confirm.addEventListener('click', function () { go(hold.getAttribute('data-next')) })
    confirm.addEventListener('keydown', function (e) { if (e.key === 'Escape') { cancel(); l.focus() } })
  })
  document.querySelectorAll('[data-reveal]').forEach(function (b) { b.addEventListener('click', function () {
    var el = document.getElementById(b.getAttribute('data-reveal')); if (!el) return
    el.hidden = false; var f = el.querySelector('button, input, select, textarea'); if (f) f.focus()
  }) })
  document.querySelectorAll('[data-go]').forEach(function (b) { b.addEventListener('click', function () { location.href = b.getAttribute('data-go') }) })
  document.querySelectorAll('form[data-signin]').forEach(function (f) {
    f.addEventListener('submit', function (e) { e.preventDefault(); location.href = f.getAttribute('data-signin') })
  })
  var so = document.getElementById('signout')
  if (so) so.addEventListener('click', function () {
    var dirty = [].some.call(document.querySelectorAll('.reasonin'), function (f) { return f.tagName !== 'SELECT' && /\\S/.test(f.value) && !f.disabled })
    location.href = dirty ? 'SO-1--unsent-text.html' : 'SO-1--sending.html'
  })
  var frame = document.querySelector('[data-inv][data-focus-after]')
  if (frame && /[?&]from=act/.test(location.search)) {
    var el = document.getElementById(frame.getAttribute('data-focus-after'))
    if (el) { if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '-1'); el.focus() }
  }
})()
`
