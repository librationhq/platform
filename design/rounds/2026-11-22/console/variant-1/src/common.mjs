// Variant 1 · "The room" — shared helpers for the generator.
// Reads the repository (read only) for the sealed sheets and the brief for the
// sentences, so no seated word and no token is retyped by hand.
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

export const HERE = path.dirname(fileURLToPath(import.meta.url))
export const OUT = path.join(HERE, '..')
const REPO = '[home]'
const BRIEF = path.join(OUT, '..', 'BRIEF.md')

// ───────────────────────── the sentences, from the brief ─────────────────────
const brief = fs.readFileSync(BRIEF, 'utf8')
const flat = (s) => s.replace(/&amp;/g, '&').replace(/ /g, ' ').replace(/[*`]/g, '').replace(/\s+/g, ' ').trim()
export const SENT = new Map()
for (const m of brief.matchAll(/^\|\s*((?:S|D)-\d+[a-z]?)\s*\|\s*«([\s\S]*?)»\s*\[/gm)) SENT.set(m[1], flat(m[2]))
for (const m of brief.matchAll(/^\|\s*(H-\d+)\s*\|\s*(\[his sentence: [^\]]+\])/gm)) SENT.set(m[1], flat(m[2]))
export const FRAMES = JSON.parse(/<!-- FRAMES:BEGIN -->\s*```json\s*([\s\S]*?)```/.exec(brief)[1]).items

export const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')

/** The sentence `key`, with its {slots} filled from `fill` (escaped). */
export function text(key, fill = {}) {
  let t = SENT.get(key)
  if (t === undefined) throw new Error('no sentence ' + key)
  for (const [k, v] of Object.entries(fill)) t = t.split('${' + k + '}').join(v).split('{' + k + '}').join(v)
  return t
}
/** An element whose whole text is sentence `key` (data-words). */
export function W(key, { tag = 'span', cls = '', fill = {}, attrs = '', html = null } = {}) {
  const body = html ?? esc(text(key, fill))
  return `<${tag} data-words="${key}"${cls ? ` class="${cls}"` : ''}${attrs ? ' ' + attrs : ''}>${body}</${tag}>`
}
export const H = (n, opt = {}) => W('H-' + n, opt)
export const MARK = () => `<p class="exportnote" data-words="D-15">${esc(text('D-15'))}</p>`
export const HERMARK = () => `<small data-words="D-16">${esc(text('D-16'))}</small>`
export const mono = (s) => `<span class="mono">${esc(s)}</span>`

/** A point for his register, met in place. Its text begins with the words. */
export function reg(r, reading, inner = '') {
  return `<div class="regbox" data-register="${r}"><p class="regnote"><span class="reglead">FOR THE FOUNDER’S REGISTER · ${r}</span> — ${reading}</p>${inner}</div>`
}
export const nowire = (html, tag = 'span') => `<${tag} data-wire="none">${html}</${tag}>`

// ───────────────────────── the session ───────────────────────────────────────
export const SEAT = { handle: 'dean-rivera', name: 'Dean Rivera', campus: 'Meridian Ridge University (synthetic)' }
export const SIGNOUT_REG = 'the sign-out control stands in the masthead, directly after the seat it ends, in the drawn .ghost face (the gentlest act); the masthead as drawn carries one seat string and no control. Its label matches the member door’s seated “Sign out”.'

/** The masthead (§6): wordmark left, mono meta right — campus · the named seat. */
export function mast(fid, { seat = true, signout = false, sending = false, signoutReg = false } = {}) {
  const meta = seat ? `${SEAT.campus} · ${SEAT.name}` : 'no operator signed in'
  const ctl = seat && signout
    ? ` <button type="button" class="ghost" id="${fid}-signout" data-go="${sending ? '' : '#SO-1--sending'}"${sending ? ' aria-disabled="true"' : ''}>${sending ? 'Signing out…' : 'Sign out'}</button>`
    : ''
  return `<header class="mast"><span class="wordmark">LIBRATION</span><span class="seatline"><span class="meta">${esc(meta)}</span>${ctl}</span></header>`
    + (signoutReg && seat && signout ? reg('R-1', SIGNOUT_REG) : '')
}

// ───────────────────────── the hold (§7.5, 1.A.8) ────────────────────────────
/**
 * The sealed ceremony: <button type="button" class="fill signhold"> with its
 * label, a <small> accountability line and the ring; Space-hold or
 * pointer-hold for 900ms; Enter swallowed. `needs` lists the ids that must
 * hold a visible character before it arms; `missing` is the text that says
 * what is missing while it is not armed (R-30).
 */
export function hold(fid, { label, small, consequence, wmeta, needs = [], armed = false, next = '', missing = '', state = '' }) {
  const id = `${fid}-hold`
  const wid = `${fid}-weight`
  const mid = `${fid}-missing`
  const describedby = [wid, !armed && missing ? mid : ''].filter(Boolean).join(' ')
  const cls = `fill signhold${state === 'holding' ? ' holding' : ''}`
  const dis = !armed || state === 'sending' ? ' aria-disabled="true"' : ' aria-disabled="false"'
  return `<div class="actrow"><button type="button" class="${cls}" id="${id}" data-ceremony="hold"${dis} aria-describedby="${describedby}"${needs.length ? ` data-needs="${needs.join(' ')}"` : ''}${next ? ` data-next="${next}"` : ''} data-missing="${mid}">${label}<small>${small}</small><span class="holdring" data-safety-motion aria-hidden="true"></span></button>`
    + `<p class="wnote" id="${wid}">${consequence} ${W('S-05b')}<span class="wmeta">${wmeta}</span></p></div>`
    + (!armed && missing ? `<p class="unarmed" id="${mid}">${missing}</p>` : '')
    + (state === 'sending' ? `<p class="unarmed" role="status">Sent. Nothing more is shown until the route answers.</p>` : '')
}
export const R30 = () => reg('R-30', 'the unarmed hold says in text what is missing, tied to the button by aria-describedby; it stays focusable (aria-disabled) so a keyboard or screen-reader user can reach it and hear why, where the built hold is disabled and explained by opacity alone.')

// ───────────────────────── fields ────────────────────────────────────────────
export function field(fid, name, labelHtml, { value = '', area = false, required = true, invalid = '', disabled = false, monoIn = false, type = 'text', described = '' } = {}) {
  const id = `${fid}-${name}`
  const req = required ? ' <span class="req">(required)</span>' : ' <span class="req">(optional)</span>'
  const desc = [invalid, described].filter(Boolean).join(' ')
  const a = `id="${id}" class="reasonin${monoIn ? ' mono' : ''}"${invalid ? ' aria-invalid="true"' : ''}${desc ? ` aria-describedby="${desc}"` : ''}${disabled ? ' disabled' : ''}${required ? ' aria-required="true"' : ''}`
  const ctl = area ? `<textarea ${a} rows="3">${esc(value)}</textarea>` : `<input ${a} type="${type}" value="${esc(value)}" autocomplete="off">`
  return `<label class="reasonlabel" for="${id}">${labelHtml}${req}</label>${ctl}`
}
/** A group of native radios; nothing is preselected unless the frame says so. */
export function choices(fid, name, legendHtml, opts, { checked = null, disabled = false, invalid = '' } = {}) {
  const gid = `${fid}-${name}`
  return `<fieldset id="${gid}"${invalid ? ` aria-describedby="${invalid}"` : ''}><legend>${legendHtml} <span class="req">(required)</span></legend>`
    + opts.map((o, i) => `<div class="choice"><input type="radio" id="${gid}-${i}" name="${gid}" value="${esc(o.value)}"${o.value === checked ? ' checked' : ''}${disabled ? ' disabled' : ''}><label for="${gid}-${i}">${o.label}</label></div>`).join('')
    + `</fieldset>`
}

// ───────────────────────── fixed pieces ──────────────────────────────────────
export const refused = (html, id = '') => `<p class="refused" role="status"${id ? ` id="${id}" tabindex="-1"` : ''}>${html}</p>`
export const SERVER_401 = 'this seat has no witnessed session — an operator must sign in. This refusal does not say whether a session was absent, expired, or forged, deliberately.'

export function signin(fid, { focus = false } = {}) {
  return `<section class="card signin" aria-label="Operator sign-in"><h3 id="${fid}-signin"${focus ? ' tabindex="-1"' : ''}>Sign in to the console</h3>`
    + `<form action="#" data-signin="#SE-1--signed-in-again"><label for="${fid}-h">Operator handle</label><input id="${fid}-h" autocomplete="username" value="">`
    + `<label for="${fid}-p">Password</label><input id="${fid}-p" type="password" autocomplete="current-password" value="">`
    + `<button type="submit" class="fill">Sign in</button></form></section>`
}

export const REGISTRY = []
/** A frame: one appendix-A state, under a scaffold heading the product never shows. */
export function frame({ inv, title, why, body, focusAfter = '', inherits = '', nav = [] }) {
  const id = inv.replace('/', '--')
  REGISTRY.push({ inv, id, title, file: null })
  const spec = FRAMES[inv.split('/')[0]]
  const inh = inherits || (spec.inherits ?? '')
  return `<article class="framebox" id="${id}" aria-labelledby="${id}-h">`
    + `<p class="framelabel">${esc(inv)}${spec.reference ? ' · reference ceremony' : ''}${inh ? ' · inherits ' + esc(inh) : ''}</p>`
    + `<h2 id="${id}-h" tabindex="-1">${title}</h2><p class="framewhy">${why}</p>`
    + `<section data-inv="${inv}"${inh ? ` data-inherits="${inh}"` : ''}${focusAfter ? ` data-focus-after="${focusAfter}"` : ''} aria-labelledby="${id}-h">${body}</section>`
    + (nav.length ? `<nav class="framenav" aria-label="Prototype: where ${esc(inv)} leads">Prototype · ${nav.map(([l, h]) => `<a href="${h}">${l}</a>`).join('')}</nav>` : '')
    + `</article>`
}

// ───────────────────────── the stylesheet ────────────────────────────────────
const noComments = (css) => css.replace(/\/\*[\s\S]*?\*\//g, '')
const TOKENS = noComments(fs.readFileSync(path.join(REPO, 'web/src/console/console-tokens.css'), 'utf8'))
const SHELL = noComments(fs.readFileSync(path.join(REPO, 'web/src/console/console-shell.css'), 'utf8'))

// The candidate's own rules this variant composes, spelled in tokens and rungs
// (cr-head L150-153, entries L156, panel L165-167, grave L174-180, theact L94).
const CANDIDATE = `
.console .card.theact { padding: 20px 22px; max-width: 600px; }
.console .cr-head { display: flex; justify-content: space-between; align-items: flex-end; gap: 14px; flex-wrap: wrap; margin-bottom: 16px; }
.console .cr-head h3 { font: 600 var(--fs-brief) / 1.3 var(--ui); }
.console .cr-head .sub { font-size: var(--fs-meta); color: var(--ink-muted); margin-top: 3px; }
.console .entries { padding: 6px 18px; margin-bottom: 16px; }
.console .panel { padding: 16px 18px; margin-bottom: 14px; }
.console .panel h4 { font: 600 var(--fs-kicker) / 1.3 var(--mono); letter-spacing: .06em; text-transform: uppercase; color: var(--struct-text); margin-bottom: 10px; }
.console .grave { margin-top: 16px; }
.console .grave details + details { border-top: 1px solid var(--hair2); }
.console .grave summary { cursor: pointer; list-style: none; padding: 12px 18px; font-size: var(--fs-meta); color: var(--ink-muted); display: flex; gap: 10px; align-items: center; min-height: 44px; }
.console .grave summary::-webkit-details-marker { display: none; }
.console .grave .inner { padding: 2px 18px 18px; font-size: var(--fs-note); color: var(--ink-soft); }
`

// What this variant adds. Product rules first, each named by the register
// point that explains it; then the prototype's own scaffolding.
const OWN = `
html.console { min-height: 100%; }
.console body { margin: 0; background: var(--field); }
.console h1, .console h2, .console h3, .console h4, .console h5, .console p, .console ul, .console ol, .console dl, .console dd, .console fieldset, .console legend, .console figure { margin: 0; }
.console a { color: var(--ink-soft); text-underline-offset: 4px; }
.console .mono { overflow-wrap: anywhere; }
.console .safety a { color: var(--ink); }
.console b, .console strong { font-weight: 600; }
.console .safety strong { color: var(--ink-soft); }

/* R-3 · R-17 — the two new seat-scoped cards take the lanes' shared rule */
.console .appeals, .console .handoffs { max-width: 760px; margin-bottom: 16px; }
.console .appeals .esccard, .console .handoffs .esccard, .console .escalations .esccard { margin-bottom: 10px; }
.console .lanename { font: 500 var(--fs-kicker) / 1.6 var(--mono); letter-spacing: .06em; color: var(--ink-muted); margin: 0 0 6px; }
.console .rowdoor { margin-top: 10px; display: flex; gap: 14px; align-items: center; flex-wrap: wrap; }
.console a.quiet { display: inline-block; text-decoration: none; }
.console .reasonlabel .req, .console legend .req { color: var(--ink-muted); }

/* R-1 · R-27 — sign-out in the masthead, and the .ghost given a 24px target */
.console .seatline { display: inline-flex; gap: 14px; align-items: baseline; flex-wrap: wrap; }
.console .ghost { padding: 6px 0; min-height: 24px; cursor: pointer; }
.console .quiet { cursor: pointer; min-height: 24px; }

/* R-30 — the unarmed hold says why, in text */
.console .fill[aria-disabled="true"] { opacity: .55; cursor: not-allowed; }
.console .unarmed { font-size: var(--fs-caption); color: var(--ink-muted); margin: 8px 0 0; max-width: 420px; }

/* fields the built acts did not need: a radio group, a select, a text area */
.console fieldset { border: none; padding: 0; margin: 0 0 14px; min-width: 0; }
.console legend { font-size: var(--fs-meta); color: var(--ink-muted); margin-bottom: 4px; padding: 0; }
.console .choice { display: flex; gap: 10px; align-items: center; padding: 4px 0; font-size: var(--fs-note); color: var(--ink); cursor: pointer; }
.console .choice input { width: 24px; height: 24px; margin: 0; flex: none; accent-color: var(--ink); }
.console .choice .mono { color: var(--ink-muted); }
.console .choice label { cursor: pointer; flex: 1; min-width: 0; }
.console textarea.reasonin { resize: vertical; min-height: 72px; line-height: 1.5; }
.console select.reasonin { appearance: auto; }
.console .reasonin[aria-invalid="true"] { border-color: var(--warn-text); }
.console .reasonin:disabled { color: var(--ink-soft); }
/* a date-time field takes focus in its own parts; its ring is the ink ring all the same */
.console input[type="datetime-local"]:focus-within { outline: 2px solid var(--ink); outline-offset: 2px; }

/* R-8 — what her page will say, quoted to the seat before the hold */
.console .herpage p { margin: 0; }
.console .herpage p + p { margin-top: 8px; }
.console .herpage small { display: block; font-size: var(--fs-seal); color: var(--ink-muted); margin-top: 1px; }
.console .result { font-size: var(--fs-note); color: var(--ink); margin: 0 0 10px; }
.console .stack > * + * { margin-top: 10px; }

/* R-23 — rows with fields and a hold at 320 pixels: the hold stays full width and heavy */
@media (max-width: 640px) {
  .console .surface { padding: 20px 14px 28px; border-radius: var(--r-lg); }
  .console .actrow .fill { width: 100%; }
  .console .wnote { max-width: none; }
  .console .card.theact, .console .entries, .console .panel, .console .esccard { padding-left: 14px; padding-right: 14px; }
  .console .grave summary, .console .grave .inner { padding-left: 14px; padding-right: 14px; }
  .console .lentry { grid-template-columns: 48px 1fr; gap: 10px; }
  .console .cr-head h3 { font-size: var(--fs-act); }
  .console .kv { flex-wrap: wrap; gap: 0 12px; }
}
.console .lentry h5 { font: 600 var(--fs-entry-l) / 1.4 var(--ui); }
.console .lentry h5.mono { font-family: var(--mono); }
.console .kv .v { text-align: right; overflow-wrap: anywhere; min-width: 0; }

/* ── PROTOTYPE SCAFFOLDING — not product; the build would carry none of it ── */
.console .page { max-width: 1040px; margin: 0 auto; padding: 0 16px 72px; }
.console .protohead { padding: 28px 0 0; max-width: 760px; }
.console .protohead h1 { font: 600 var(--fs-brief) / 1.3 var(--ui); }
.console .protohead p { color: var(--ink-soft); font-size: var(--fs-link); margin-top: 8px; }
.console .protohead ul { color: var(--ink-soft); font-size: var(--fs-link); margin-top: 8px; padding-left: 20px; }
.console .protohead li { padding: 3px 0; }
.console .framebox { margin: 56px 0 0; }
.console .framelabel { font: 500 var(--fs-kicker) / 1.6 var(--mono); letter-spacing: .14em; text-transform: uppercase; color: var(--ink-muted); }
.console .framebox h2 { font: 600 var(--fs-act) / 1.35 var(--ui); margin: 2px 0 4px; }
.console .framewhy { font-size: var(--fs-note); color: var(--ink-muted); max-width: 700px; margin: 0 0 14px; }
.console .framenav { margin: 12px 0 0; font-size: var(--fs-note); color: var(--ink-muted); }
.console .framenav a { display: inline-block; padding: 4px 2px; min-width: 24px; text-align: center; margin-left: 12px; }
.console .regbox { border: 1px dashed var(--hair-strong); border-radius: var(--r-md); padding: 10px 12px; margin: 12px 0; }
.console .regnote { font-size: var(--fs-caption); color: var(--ink-muted); line-height: 1.55; }
.console .reglead { font: 600 var(--fs-seal) / 1.8 var(--mono); letter-spacing: .06em; color: var(--ink-soft); }
.console .regbox > .regnote + * { margin-top: 10px; }
.console .statelist { max-width: 760px; margin-top: 24px; }
.console .statelist h2 { font: 600 var(--fs-act) / 1.35 var(--ui); margin: 28px 0 6px; }
.console .statelist ol { padding-left: 0; list-style: none; }
.console .statelist li { padding: 5px 0; border-bottom: 1px solid var(--hair2); font-size: var(--fs-note); color: var(--ink-muted); }
.console .statelist li a { color: var(--ink); font-family: var(--mono); font-size: var(--fs-meta); }
body:has(.framebox:target) .framebox:not(:target) { display: none; }
body:has(.framebox:target) .protohead { display: none; }
`

export const CSS = TOKENS + '\n' + SHELL + '\n' + CANDIDATE + '\n' + OWN

// ───────────────────────── the prototype's behaviour ─────────────────────────
// The hold as built: Space-hold or pointer-hold for HOLD_MS; Enter swallowed;
// release, leave, cancel or blur stops it; an early release commits nothing.
export const SCRIPT = `
(function () {
  var HOLD_MS = 900;
  function go(to) { if (!to) return; if (to.charAt(0) === '#') { location.hash = to; } else { location.href = to; } }
  function visible(s) { return /[^\\s\\u200b\\u200c\\u200d\\u2060\\ufeff]/.test(s || ''); }
  function armed(btn) {
    var ids = (btn.getAttribute('data-needs') || '').split(/\\s+/).filter(Boolean);
    if (!ids.length) return;
    var ok = ids.every(function (id) {
      var el = document.getElementById(id); if (!el) return false;
      if (el.tagName === 'FIELDSET') return !!el.querySelector('input:checked');
      return visible(el.value);
    });
    btn.setAttribute('aria-disabled', ok ? 'false' : 'true');
    var note = document.getElementById(btn.getAttribute('data-missing'));
    if (note) note.textContent = ok ? '' : note.getAttribute('data-text') || note.textContent;
  }
  document.querySelectorAll('[data-ceremony="hold"]').forEach(function (btn) {
    var t = null;
    var note = document.getElementById(btn.getAttribute('data-missing'));
    if (note) note.setAttribute('data-text', note.textContent);
    function stop() { if (t) { clearTimeout(t); t = null; } btn.classList.remove('holding'); }
    function start() {
      if (btn.getAttribute('aria-disabled') === 'true' || t) return;
      btn.classList.add('holding');
      t = setTimeout(function () { t = null; btn.classList.remove('holding'); go(btn.getAttribute('data-next')); }, HOLD_MS);
    }
    btn.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') e.preventDefault();
      if (e.key === ' ' && !e.repeat) { e.preventDefault(); start(); }
    });
    btn.addEventListener('keyup', function (e) { if (e.key === ' ') stop(); });
    btn.addEventListener('pointerdown', start);
    ['pointerup', 'pointerleave', 'pointercancel', 'blur'].forEach(function (ev) { btn.addEventListener(ev, stop); });
    btn.addEventListener('click', function (e) { e.preventDefault(); });
    var ids = (btn.getAttribute('data-needs') || '').split(/\\s+/).filter(Boolean);
    ids.forEach(function (id) {
      var el = document.getElementById(id); if (!el) return;
      el.addEventListener('input', function () { armed(btn); });
      el.addEventListener('change', function () { armed(btn); });
    });
  });
  document.querySelectorAll('button[data-go]').forEach(function (b) {
    b.addEventListener('click', function () { if (b.getAttribute('aria-disabled') !== 'true') go(b.getAttribute('data-go')); });
  });
  document.querySelectorAll('button[data-reveal]').forEach(function (b) {
    b.addEventListener('click', function () {
      var r = document.getElementById(b.getAttribute('data-reveal')); if (!r) return;
      r.hidden = false; b.setAttribute('aria-expanded', 'true');
      var f = r.querySelector('[tabindex="-1"]'); if (f) f.focus();
    });
  });
  document.querySelectorAll('form[data-signin]').forEach(function (f) {
    f.addEventListener('submit', function (e) { e.preventDefault(); go(f.getAttribute('data-signin')); });
  });
  function place() {
    var id = decodeURIComponent(location.hash.slice(1)); if (!id) return;
    var box = document.getElementById(id); if (!box || !box.classList.contains('framebox')) return;
    var sec = box.querySelector('[data-inv]');
    var f = sec && sec.getAttribute('data-focus-after');
    var el = (f && document.getElementById(f)) || box.querySelector('h2');
    if (el) el.focus();
  }
  window.addEventListener('hashchange', place);
  place();
})();
`

// ───────────────────────── the page ──────────────────────────────────────────
export function page(file, { title, h1, intro = '', frames = [], extra = '' }) {
  const html = `<!doctype html>
<html lang="en" class="console">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<style>
${CSS}
</style>
</head>
<body>
<header id="strips">
<div class="safety" role="note" aria-label="Emergency guidance"><strong>Emergency?</strong> Call <strong><a href="tel:911">911</a></strong> now, or Campus Safety at <strong><a href="tel:555-0199">555-0199 (demo)</a></strong>. This page never waits on AI for an emergency. <a href="#strip-note">Is this an emergency?</a></div>
<div class="sandbox" data-words="S-01"><b>SANDBOX</b> — non-production · every person and place is fictional · nothing here can reach a phone</div>
</header>
<main class="page">
<div class="protohead">
<h1>${h1}</h1>
${intro}
</div>
${frames.join('\n')}
${extra}
<p class="framewhy" id="strip-note">Prototype note: the safety line above is the member surface’s line as the console renders it today, in the built order (it stands above the sandbox strip, R-32). Its member palette is not carried here, because this file may hold no colour but the console’s sealed tokens; its words and links are as built. Its “Is this an emergency?” link opens the member’s emergency guidance in the product and is not part of this prototype.</p>
</main>
<script>${SCRIPT}</script>
</body>
</html>
`
  for (const r of REGISTRY) if (!r.file) r.file = file
  fs.writeFileSync(path.join(OUT, file), html)
  return html
}
