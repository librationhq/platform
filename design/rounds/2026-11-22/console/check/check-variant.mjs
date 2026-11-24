// check-variant.mjs — one shared check for the three variants of the round
// "the console's missing screens". It applies the checks BRIEF.md marks `M`
// (parts 3.A and 3.C) and prints the lists a judge needs for the checks
// marked `R`.
//
// RUN (the repository is read only; this writes nothing):
//   cd [home]
//   node <this file> <absolute path to a variant folder or .html file> [BRIEF.md]
// It must be run from `web/` so that jsdom and axe-core resolve from the
// repository's own node_modules.
//
// WHAT IT CANNOT DO. jsdom has no layout engine. Contrast, target size, focus
// visibility and reflow are NOT measured here; the script lists the CSS a
// judge must reason from. Every run ends with that sentence.

import fs from 'node:fs'
import path from 'node:path'
import { createRequire } from 'node:module'
import { fileURLToPath } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const REPO = '[home]'
const target = process.argv[2]
const BRIEF = process.argv[3] || path.join(HERE, '..', 'BRIEF.md')
if (!target) { console.error('usage: node check-variant.mjs <variant folder or .html> [BRIEF.md]'); process.exit(2) }

const require = createRequire(path.join(process.cwd(), 'noop.js'))
let JSDOM, VirtualConsole, axeSource
try {
  ({ JSDOM, VirtualConsole } = require('jsdom'))
  axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8')
} catch (e) {
  console.error('jsdom / axe-core did not resolve. Run from ' + REPO + '/web. (' + e.message + ')')
  process.exit(2)
}

// ───────────────────────── the brief: frames, sentences, register ──────────
const brief = fs.readFileSync(BRIEF, 'utf8')
const flat = (s) => s.replace(/&amp;/g, '&').replace(/ /g, ' ').replace(/[*`]/g, '').replace(/\s+/g, ' ').trim()
const frames = JSON.parse(/<!-- FRAMES:BEGIN -->\s*```json\s*([\s\S]*?)```/.exec(brief)[1]).items
const required = new Map()
for (const [item, spec] of Object.entries(frames)) for (const st of spec.states) required.set(`${item}/${st}`, spec)
const references = Object.entries(frames).filter(([, s]) => s.reference).map(([k]) => k)
const sentences = new Map()
for (const m of brief.matchAll(/^\|\s*((?:S|D)-\d+[a-z]?)\s*\|\s*«([\s\S]*?)»\s*\[/gm)) sentences.set(m[1], flat(m[2]))
for (const m of brief.matchAll(/^\|\s*(H-\d+)\s*\|\s*(\[his sentence: [^\]]+\])/gm)) sentences.set(m[1], flat(m[2]))
const registerPoints = new Set([...brief.matchAll(/^\|\s*(R-\d+)\s*\|/gm)].map((m) => m[1]))
const MARK = sentences.get('D-15')

function matcher(key) {
  const text = sentences.get(key)
  if (key.startsWith('H-')) return (t) => t === text || t.startsWith(text + ' ')
  if (/^\{.*\}$/.test(text)) {                      // a code expression: its quoted values
    const allowed = [...text.matchAll(/'([^']*)'/g)].map((m) => m[1])
    return (t) => allowed.includes(t)
  }
  const esc = text.replace(/^“|”$/g, '').replace(/[.*+?^$()|[\]\\]/g, '\\$&')
    .replace(/\\\$\{[^}]*\}|\{[^}]*\}/g, '.+?')
  const re = new RegExp('^[“"]?' + esc + '[”"]?$')
  return (t) => re.test(t)
}

// ───────────────────────── the sealed sheets ───────────────────────────────
const tokenSheet = fs.readFileSync(path.join(REPO, 'web/src/console/console-tokens.css'), 'utf8')
const shellSheet = fs.readFileSync(path.join(REPO, 'web/src/console/console-shell.css'), 'utf8')
const noComments = (css) => css.replace(/\/\*[\s\S]*?\*\//g, '')
function lightPart(css) {                          // the body of the light media block
  const i = css.search(/@media[^{]*prefers-color-scheme:\s*light[^{]*\{/)
  if (i < 0) return ['', css]
  let depth = 0, j = css.indexOf('{', i)
  for (let k = j; k < css.length; k++) {
    if (css[k] === '{') depth++
    else if (css[k] === '}' && --depth === 0) return [css.slice(j + 1, k), css.slice(0, i) + css.slice(k + 1)]
  }
  return ['', css]
}
const decls = (css) => new Map([...css.matchAll(/(--[\w-]+)\s*:\s*([^;}]+)[;}]/g)].map((m) => [m[1], m[2].replace(/\s+/g, ' ').replace(/\s*,\s*/g, ',').replace(/\(\s+/g, '(').trim().toLowerCase()]))
const [sealedLightCss, sealedDarkCss] = lightPart(noComments(tokenSheet))
const sealedDark = decls(sealedDarkCss), sealedLight = decls(sealedLightCss)
const COLOUR = /#[0-9a-f]{3,8}\b|\b(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color|color-mix|light-dark)\(/gi
const sealedLooseLiterals = new Set((noComments(tokenSheet).replace(/--[\w-]+\s*:[^;}]+[;}]/g, '').match(/(?:rgba?|hsla?)\([^)]*\)|#[0-9a-f]{3,8}\b/gi) || []).map((s) => s.replace(/\s+/g, '').toLowerCase()))
const rungs = new Set([...sealedDark].filter(([k]) => k.startsWith('--fs-')).map(([, v]) => v))
const sealedClasses = new Set((noComments(tokenSheet + shellSheet).match(/\.[a-zA-Z][\w-]*/g) || []))
const SPACING = new Set(['.06em', '.08em', '.14em', '.2em', '.34em', '0.06em', '0.08em', '0.14em', '0.2em', '0.34em', '0', 'normal', 'inherit'])
const WEIGHTS = new Set(['400', 'normal', '500', '600', '700', 'inherit'])

// ───────────────────────── read the variant ────────────────────────────────
const files = fs.statSync(target).isDirectory()
  ? fs.readdirSync(target).filter((f) => f.endsWith('.html')).sort().map((f) => path.join(target, f))
  : [target]
if (!files.length) { console.error('no .html file in ' + target); process.exit(2) }

const out = { fail: [], list: [], pass: [] }
const fail = (id, msg) => out.fail.push(`${id}  ${msg}`)
const list = (id, msg) => out.list.push(`${id}  ${msg}`)
const seen = new Map()
let axeViolations = 0
const axeIncomplete = new Set()

for (const file of files) {
  const name = path.basename(file)
  const html = fs.readFileSync(file, 'utf8')
  // a silent virtual console: jsdom's own "not implemented" notes (canvas) are not findings
  const dom = new JSDOM(html, { runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: new VirtualConsole() })
  const { document } = dom.window
  const frameOf = (el) => el.closest('[data-inv]')?.getAttribute('data-inv') || `${name} (outside any frame)`
  const text = (el) => flat(el.textContent || '')

  // F-1 · frames
  for (const sec of document.querySelectorAll('[data-inv]')) {
    const id = sec.getAttribute('data-inv')
    if (!required.has(id)) fail('F-1', `${name}: frame ${id} is not in appendix A`)
    else if (seen.has(id)) fail('F-1', `frame ${id} appears twice (${seen.get(id)} and ${name})`)
    else seen.set(id, name)
    if (sec.tagName !== 'SECTION') fail('F-1', `${id}: a frame is a <section>`)
    // F-2 · inheritance
    const spec = required.get(id)
    if (spec?.inherits && !references.includes(sec.getAttribute('data-inherits') || '')) fail('F-2', `${id}: no data-inherits naming one of ${references.join(', ')}`)
    // F-5 · the mark (a loading frame renders nothing; an absent frame adds nothing)
    const st = id.split('/')[1] || ''
    if (!/^(loading|absent)$/.test(st) && !text(sec).includes(MARK)) fail('F-5', `${id}: the mark "${MARK}" is not in the frame as text`)
    // A-7 · results are announced or focus is placed
    if (/^(done|refused|flat-miss|session-ended|outcome-unknown|unreadable|failed|result-not-confirmed|second|noseat-read|norecord)/.test(st)) {
      const after = sec.getAttribute('data-focus-after')
      const live = sec.querySelector('[role="status"],[role="alert"],[aria-live]')
      if (!live && !(after && document.getElementById(after))) fail('A-7', `${id}: no live region and no data-focus-after naming an element that exists`)
      if (/^done/.test(st) && !(after && document.getElementById(after))) fail('A-7', `${id}: a done frame names where focus goes (data-focus-after)`)
    }
  }

  // F-3 · the sentences
  const marked = new Set()
  for (const el of document.querySelectorAll('[data-words]')) {
    const key = el.getAttribute('data-words')
    marked.add(el)
    if (!sentences.has(key)) { fail('F-3', `${frameOf(el)}: data-words="${key}" is no key of the brief`); continue }
    if (!matcher(key)(text(el))) fail('F-3', `${frameOf(el)}: ${key} is not verbatim. Has: "${text(el).slice(0, 110)}"`)
  }
  // F-4 · five words in a row of a seated or draft sentence, unmarked
  const shingles = []
  for (const [key, s] of sentences) {
    if (key.startsWith('H-')) continue
    const w = s.toLowerCase().replace(/\{[^}]*\}/g, ' ').split(/[^a-z0-9’']+/).filter(Boolean)
    for (let i = 0; i + 5 <= w.length; i++) shingles.push([w.slice(i, i + 5).join(' '), key])
  }
  const walker = document.createTreeWalker(document.body, dom.window.NodeFilter.SHOW_TEXT)
  const reworded = new Map()
  for (let n = walker.nextNode(); n; n = walker.nextNode()) {
    const host = n.parentElement
    if (!host || host.closest('[data-words]') || host.closest('script,style')) continue
    const t = ' ' + flat(n.textContent).toLowerCase().split(/[^a-z0-9’']+/).filter(Boolean).join(' ') + ' '
    for (const [sh, key] of shingles) {
      const at = `${frameOf(host)}|${key}`
      if (t.includes(' ' + sh + ' ') && !reworded.has(at)) reworded.set(at, sh)
    }
  }
  for (const [at, sh] of reworded) list('F-4', `${at.split('|')[0]}: unmarked text shares "${sh}" with ${at.split('|')[1]}`)

  // F-6 · the register and the wire
  for (const el of document.querySelectorAll('[data-register]')) {
    const r = el.getAttribute('data-register')
    if (!registerPoints.has(r)) fail('F-6', `${frameOf(el)}: ${r} is no point of part 6`)
    if (!/^FOR THE FOUNDER[’']S REGISTER/.test(text(el))) fail('F-6', `${frameOf(el)}: a ${r} element does not begin with the words FOR THE FOUNDER'S REGISTER`)
  }
  for (const el of document.querySelectorAll('[data-wire="none"]')) {
    if (!el.closest('[data-register]')) fail('F-6', `${frameOf(el)}: a datum marked not on the wire stands outside any register mark: "${text(el).slice(0, 60)}"`)
  }

  // F-9 · the hold
  for (const b of document.querySelectorAll('[data-ceremony="hold"]')) {
    const where = frameOf(b)
    if (b.tagName !== 'BUTTON' || b.getAttribute('type') !== 'button') fail('F-9', `${where}: a hold is <button type="button">`)
    if (b.closest('form')) fail('F-9', `${where}: a hold stands inside a <form> (Enter would submit)`)
    if (!b.querySelector('small')) fail('F-9', `${where}: a hold has no accountability line (<small>)`)
    if (!b.querySelector('[data-safety-motion]')) fail('F-9', `${where}: a hold has no ring marked data-safety-motion`)
    const ids = (b.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean)
    if (!ids.length || ids.some((i) => !document.getElementById(i))) fail('F-9', `${where}: a hold's aria-describedby names no element that exists`)
    // A-6 · the unarmed hold says why
    if ((b.disabled || b.getAttribute('aria-disabled') === 'true') && !ids.some((i) => flat(document.getElementById(i)?.textContent || '').length > 0)) fail('A-6', `${where}: an unarmed hold is not explained in text`)
  }

  // A-1 · native controls, no positive tabindex
  for (const el of document.querySelectorAll('[onclick],[role="button"],[role="link"],[role="checkbox"],[role="radio"],[role="textbox"]')) {
    if (!/^(BUTTON|A|INPUT|SELECT|TEXTAREA|SUMMARY)$/.test(el.tagName)) fail('A-1', `${frameOf(el)}: <${el.tagName.toLowerCase()}> is made a control; use the native element`)
  }
  for (const el of document.querySelectorAll('[tabindex]')) if (+el.getAttribute('tabindex') > 0) fail('A-1', `${frameOf(el)}: positive tabindex`)
  for (const a of document.querySelectorAll('a:not([href])')) if (a.closest('[data-inv]')) fail('A-1', `${frameOf(a)}: an <a> with no href is not reachable by keyboard`)

  // A-5 · labels
  for (const f of document.querySelectorAll('input:not([type="hidden"]),select,textarea')) {
    if (!f.closest('[data-inv]')) continue
    const lab = f.id && document.querySelector(`label[for="${f.id}"]`)
    if (!lab || !flat(lab.textContent)) fail('A-5', `${frameOf(f)}: a field has no visible <label for>` + (f.getAttribute('placeholder') ? ' (a placeholder is not a label)' : ''))
  }
  // A-13 · a refusal tied to its field
  for (const f of document.querySelectorAll('[aria-invalid="true"]')) {
    const ids = (f.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean)
    if (!ids.length || ids.some((i) => !document.getElementById(i))) fail('A-13', `${frameOf(f)}: an invalid field names no message`)
  }
  // A-15 · sign-in fields
  for (const f of document.querySelectorAll('input[type="password"]')) if (!f.getAttribute('autocomplete')) fail('A-15', `${frameOf(f)}: a password field has no autocomplete`)

  // A-17 · language and lane names
  if (document.documentElement.getAttribute('lang') !== 'en') fail('A-17', `${name}: <html> has no lang="en"`)
  // F-7 / §12 · no style attribute
  for (const el of document.querySelectorAll('[style]')) fail('F-7', `${frameOf(el)}: a style attribute`)
  // F-10 · nothing fetched
  for (const el of document.querySelectorAll('[src],link[href]')) {
    const u = el.getAttribute('src') || el.getAttribute('href') || ''
    if (/^(https?:)?\/\//.test(u)) fail('F-10', `${name}: fetches ${u}`)
  }
  // T-16 · fictional data
  const body = document.body.textContent || ''
  for (const m of body.matchAll(/[\w.+-]+@([\w-]+(?:\.[\w-]+)+)/g)) if (m[1].toLowerCase() !== 'example.edu') fail('T-16', `${name}: an address outside @example.edu: ${m[0]}`)
  for (const m of body.matchAll(/\b\d{3}[-.]\d{4}\b/g)) if (!/^555[-.]01\d\d$/.test(m[0])) fail('T-16', `${name}: a number outside 555-01xx: ${m[0]}`)
  for (const m of body.matchAll(/\+\d{7,}/g)) if (!/^\+1555\d*01\d\d$/.test(m[0])) fail('T-16', `${name}: a number outside 555-01xx: ${m[0]}`)

  // ── the stylesheet
  const css = noComments([...document.querySelectorAll('style')].map((s) => s.textContent).join('\n'))
  if (/@import|url\(\s*['"]?(https?:)?\/\//.test(css)) fail('F-10', `${name}: the stylesheet fetches something`)
  const [lightCss, darkCss] = lightPart(css)
  const dark = decls(darkCss), light = decls(lightCss)
  for (const [k, v] of sealedDark) {
    if (!dark.has(k)) fail('F-7', `${name}: token ${k} is missing`)
    else if (dark.get(k) !== v) fail('F-7', `${name}: token ${k} is "${dark.get(k)}", sealed "${v}"`)
  }
  for (const [k, v] of sealedLight) {
    if (!light.has(k)) fail('F-7', `${name}: light token ${k} is missing`)
    else if (light.get(k) !== v) fail('F-7', `${name}: light token ${k} is "${light.get(k)}", sealed "${v}"`)
  }
  for (const k of new Set([...dark.keys(), ...light.keys()])) if (!sealedDark.has(k)) fail('F-7', `${name}: token ${k} is not in the sealed sheet`)
  const loose = css.replace(/--[\w-]+\s*:[^;}]+[;}]/g, '')
  for (const m of loose.match(/(?:rgba?|hsla?|hwb|lab|lch|oklab|oklch|color|color-mix|light-dark)\([^)]*\)|#[0-9a-f]{3,8}\b/gi) || []) {
    if (!sealedLooseLiterals.has(m.replace(/\s+/g, '').toLowerCase())) fail('F-7', `${name}: a colour literal outside the token block: ${m}`)
  }
  for (const m of loose.matchAll(/font-size\s*:\s*([^;}]+)/g)) if (!/^var\(--fs-[\w-]+\)$/.test(m[1].trim()) && !rungs.has(m[1].trim()) && m[1].trim() !== 'inherit') fail('F-7', `${name}: font-size ${m[1].trim()} is not a rung`)
  for (const m of loose.matchAll(/font\s*:\s*([^;}]+)/g)) {
    const v = m[1].trim()
    for (const px of v.match(/[\d.]+px/g) || []) if (!rungs.has(px)) fail('F-7', `${name}: font shorthand size ${px} is not a rung`)
    if (!/var\(--(ui|mono)\)$/.test(v) && v !== 'inherit') fail('F-7', `${name}: font shorthand does not end in one of the two voices: ${v}`)
    const w = /^(\d{3}|normal|bold)\b/.exec(v)
    if (w && !WEIGHTS.has(w[1])) fail('F-7', `${name}: weight ${w[1]} is outside the closed set`)
  }
  for (const m of loose.matchAll(/font-family\s*:\s*([^;}]+)/g)) if (!/^(var\(--(ui|mono)\)|inherit)$/.test(m[1].trim())) fail('F-7', `${name}: font-family ${m[1].trim()} is not one of the two voices`)
  for (const m of loose.matchAll(/font-weight\s*:\s*([^;}]+)/g)) if (!WEIGHTS.has(m[1].trim())) fail('F-7', `${name}: weight ${m[1].trim()} is outside the closed set`)
  for (const m of loose.matchAll(/letter-spacing\s*:\s*([^;}]+)/g)) if (!SPACING.has(m[1].trim())) fail('F-7', `${name}: letter-spacing ${m[1].trim()} is outside the closed set`)
  // A-8 · focus
  if (!/:focus-visible\s*\{[^}]*outline\s*:\s*2px\s+solid\s+var\(--ink\)[^}]*outline-offset\s*:\s*2px/.test(css)) fail('A-8', `${name}: the ink ring on :focus-visible (2px, offset 2px) is not in the stylesheet`)
  for (const m of css.matchAll(/([^{}]+)\{[^}]*outline\s*:\s*(?:none|0)\b/g)) fail('A-8', `${name}: an outline is removed in "${m[1].trim().slice(0, 60)}"`)
  for (const m of css.matchAll(/([^{}]+)\{[^}]*position\s*:\s*(fixed|sticky)/g)) list('A-8', `${name}: "${m[1].trim().slice(0, 60)}" is ${m[2]}: can it cover a focused control? (2.4.11)`)
  // A-18 · motion
  const rm = /@media[^{]*prefers-reduced-motion[^{]*\{([\s\S]*?\})\s*\}/.exec(css)
  if (!rm) fail('A-18', `${name}: no prefers-reduced-motion block`)
  else if (!/:not\(\[data-safety-motion\]\)/.test(rm[1])) fail('A-18', `${name}: the reduced-motion block does not exclude [data-safety-motion]`)
  if (/animation[^;}]*infinite/.test(css)) fail('A-18', `${name}: an animation that never ends (a spinner?)`)
  for (const m of css.matchAll(/([^{}]+)\{[^}]*content\s*:\s*["']([^"']*[A-Za-z]{3,}[^"']*)["']/g)) list('A-20', `${name}: generated content carries words in "${m[1].trim().slice(0, 50)}": "${m[2]}"`)
  // A-9, A-10 · what a judge reasons from
  for (const m of css.matchAll(/([^{}]+)\{[^}]*?\b(min-width|width|height)\s*:\s*(\d+)px/g)) if (+m[3] > 320 || m[2] === 'height') list('A-10', `${name}: "${m[1].trim().slice(0, 50)}" sets ${m[2]}: ${m[3]}px`)
  // F-8 · classes this variant styles that the sealed sheets do not
  const own = [...new Set(css.match(/\.[a-zA-Z][\w-]*/g) || [])].filter((c) => !sealedClasses.has(c))
  if (own.length) list('F-8', `${name}: styles ${own.length} class(es) the sealed sheets do not: ${own.join(' ')}`)

  // A-4 · axe-core, every frame shown
  for (const sec of document.querySelectorAll('[data-inv][hidden]')) sec.removeAttribute('hidden')
  dom.window.eval(axeSource)
  try {
    const res = await dom.window.axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } })
    for (const v of res.violations) {
      axeViolations += v.nodes.length
      const where = [...new Set(v.nodes.map((n) => { try { return frameOf(document.querySelector(n.target[0])) } catch { return name } }))].slice(0, 6)
      fail('A-4', `axe ${v.id} (${v.impact}) × ${v.nodes.length}: ${v.help}. In: ${where.join(', ')}`)
    }
    for (const v of res.incomplete) axeIncomplete.add(v.id)
  } catch (e) { fail('A-4', `${name}: axe-core did not run: ${e.message}`) }
  dom.window.close()
}

for (const id of required.keys()) if (!seen.has(id)) fail('F-1', `frame ${id} is missing`)

// ───────────────────────── the report ──────────────────────────────────────
const byId = (rows) => rows.sort((a, b) => a.localeCompare(b, 'en', { numeric: true }))
console.log(`VARIANT  ${target}`)
console.log(`FILES    ${files.map((f) => path.basename(f)).join(', ')}`)
console.log(`FRAMES   ${seen.size} of ${required.size} present`)
console.log(`AXE      ${axeViolations} violating node(s); incomplete, NOT passes: ${[...axeIncomplete].sort().join(', ') || 'none'}`)
console.log('')
console.log(`FAILURES (${out.fail.length})`)
for (const f of byId(out.fail)) console.log('  ' + f)
console.log('')
console.log(`FOR THE JUDGE TO REASON FROM (${out.list.length})`)
for (const f of byId(out.list)) console.log('  ' + f)
console.log('')
console.log('NOT MACHINE-CHECKED, the judge applies them by reading: A-1 (order), A-2 (behaviour), A-3, A-9, A-10, A-11 (pairs), A-12, A-14, A-16, A-19, every T check, and the rubric.')
console.log('NOT CHECKED IN A REAL BROWSER (contrast, target size, focus visibility and reflow are reasoned from the CSS, not measured).')
process.exit(out.fail.length ? 1 : 0)
