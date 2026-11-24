#!/usr/bin/env node
/* THE FLOOR CHECK for one variant of the member-page round (BRIEF.md, part 3).

   Run from the repository's web folder, so that jsdom and axe-core resolve:
     cd [home]
     node <design/member>/check/floor-check.cjs <variant folder>

   It reads <variant>/pages/*.html (one page per state, named by state id) and
   the CSS each page carries or links locally; words.json and states.json
   beside this file; and the sealed candidate's own values. It writes nothing.

   FAIL = below the floor.  LIST = for the judge's eye.  OK = checked, clean.
   jsdom has no layout: nothing here measures contrast as rendered, target
   size, focus visibility or reflow. */
'use strict'
const fs = require('fs')
const path = require('path')
const req = require('module').createRequire(path.join(process.cwd(), 'package.json'))
const { JSDOM, VirtualConsole } = req('jsdom')
const axe = req('axe-core')

const HERE = __dirname
const variant = path.resolve(process.argv[2] || '')
const SEALED = path.resolve(process.cwd(), '..', 'design/console/variants',
  'LOCK-CANDIDATE-the-quiet-cockpit.html')
if (!process.argv[2] || !fs.existsSync(path.join(variant, 'pages'))) {
  console.error('usage: node floor-check.cjs <variant folder holding pages/>')
  process.exit(2)
}
const words = Object.fromEntries(JSON.parse(fs.readFileSync(
  path.join(HERE, 'words.json'), 'utf8')).entries.map((e) => [e.id, e]))
const brief = JSON.parse(fs.readFileSync(path.join(HERE, 'states.json'), 'utf8'))
const STATES = Object.fromEntries(brief.states.map((s) => [s.id, s]))
const HIS = Object.fromEntries(brief.his.map((h) => [h.id, h]))
const REGISTER = new Set(brief.register)

const PAGE_MARK = words['MARK-PAGE'].text
const SENT_MARK = words['MARK-SENTENCE'].text
const SAFETY = ['P-SAFE-WEB', 'S-SAFE', 'P-NP-911'].map((id) => words[id].text)
const HANDLES = ['dean-rivera', 'ops-lead', 'r-okafor', 'shield-officer',
  'shield-backup', 'loop-oncall', 'seat-loop-desk', 'loop-night', 'loop-nobody']
const MACHINE_WORDS = ['owner_ref', 'approver_ref', 'closed_not_campus',
  'closed_unverified', 'work_done', 'gateway_accepted', 'triage_review',
  'routing_exception', 'resolved_pending_proof', 'reopened_for_correction',
  'owner_assigned', 'in_progress', 'verified_resolved', 'notice_active',
  'notice_resolved', 'pending_approval', 'outcome_ambiguous', 'card_id',
  'report_id', 'appeal_id', 'delivery_id', 'render_token']

// ── the sealed values, read from the candidate itself ───────────────────────
const sealedCss = (fs.readFileSync(SEALED, 'utf8').match(/<style>([\s\S]*?)<\/style>/) || [])[1]
if (!sealedCss) { console.error('the sealed candidate was not found at ' + SEALED); process.exit(2) }
const normColour = (c) => {
  c = c.toLowerCase().replace(/\s+/g, '')
  if (/^#[0-9a-f]{3}$/.test(c)) c = '#' + [...c.slice(1)].map((x) => x + x).join('')
  return c.replace(/(^|[(,])0?\.(\d)/g, '$1.$2').replace(/(\d)\.0+(?=[,)])/g, '$1')
}
const COLOUR = /#[0-9a-fA-F]{3,8}\b|rgba?\([^)]*\)/g
const sealedColours = new Set((sealedCss.match(COLOUR) || []).map(normColour))
// the design law's two cures that the candidate does not hold (DESIGN.md:97, :142)
for (const c of ['rgba(255,255,255,.85)', 'rgba(16,18,20,.72)', 'rgba(255,255,255,.75)']) {
  sealedColours.add(normColour(c))
}
const sealedSizes = new Set()
// the whole file: two rungs (9px, the mobile seal chip) stand only in inline styles
for (const m of fs.readFileSync(SEALED, 'utf8').matchAll(/font-size:\s*([\d.]+)px|font:\s*(?:\d+\s+)?([\d.]+)px/g)) {
  sealedSizes.add(parseFloat(m[1] || m[2]))
}
sealedSizes.delete(22) // .screenhead h2: scaffolding (DESIGN.md:247-250)
const sealedMs = new Set([260, 40, 900, 450, 180, 3000, 200, 320]) // DESIGN.md:689-697
const EASE = 'cubic-bezier(.22,.61,.36,1)'

// ── small helpers ───────────────────────────────────────────────────────────
const out = []
let fails = 0; let lists = 0
const say = (level, page, check, text) => {
  if (level === 'FAIL') fails++
  if (level === 'LIST') lists++
  out.push(`${level.padEnd(4)} ${page.padEnd(10)} ${check.padEnd(6)} ${text}`)
}
const tight = (s) => (s || '').replace(/\s+/g, '')
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
const pattern = (text) => new RegExp('^' + tight(text).split(/\{[^{}]+\}/).map(esc).join('.+?') + '$')
const sentences = (s) => s.split(/(?<=[.?!])\s+/).filter((x) => x.trim())

function visibleText(root, skip) {
  const doc = root.ownerDocument
  const walk = doc.createTreeWalker(root, 4 /* SHOW_TEXT */)
  const parts = []
  for (let n = walk.nextNode(); n; n = walk.nextNode()) {
    const p = n.parentElement
    if (!p || p.closest('script,style,template,[hidden]')) continue
    if (skip && p.closest(skip)) continue
    if (n.nodeValue.trim()) parts.push({ node: n, text: n.nodeValue })
  }
  return parts
}
const textOf = (el, skip) => visibleText(el, skip).map((p) => p.text).join(' ')

// ── CSS, read as text ───────────────────────────────────────────────────────
function luminance([r, g, b]) {
  const f = (v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4 }
  return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)
}
function parseColour(c) {
  c = normColour(c)
  let m = c.match(/^#([0-9a-f]{6})$/)
  if (m) return [parseInt(m[1].slice(0, 2), 16), parseInt(m[1].slice(2, 4), 16), parseInt(m[1].slice(4, 6), 16), 1]
  m = c.match(/^rgba?\(([\d.]+),([\d.]+),([\d.]+)(?:,([\d.]+))?\)$/)
  if (m) return [+m[1], +m[2], +m[3], m[4] === undefined ? 1 : +m[4]]
  return null
}
const over = (fg, bg) => [0, 1, 2].map((i) => fg[i] * fg[3] + bg[i] * (1 - fg[3])).concat(1)
function tokensOf(css) {
  const map = {}
  for (const m of css.matchAll(/(--[\w-]+)\s*:\s*([^;}]+)[;}]/g)) map[m[1]] = m[2].trim()
  return map
}
function splitLight(css) {
  const at = css.search(/@media[^{]*prefers-color-scheme:\s*light[^{]*\{/)
  if (at < 0) return [css, '']
  let depth = 0; let i = css.indexOf('{', at)
  const start = i
  for (; i < css.length; i++) {
    if (css[i] === '{') depth++
    else if (css[i] === '}' && --depth === 0) break
  }
  return [css.slice(0, at) + css.slice(i + 1), css.slice(start + 1, i)]
}

function checkCss(page, rawCss) {
  const directives = [...rawCss.matchAll(/@contrast-(dark|light)\s+(--[\w-]+)\s+on\s+(--[\w-]+)\s*>=\s*([\d.]+)/g)]
  const css = rawCss.replace(/\/\*[\s\S]*?\*\//g, ' ')
  if (!css.trim()) { say('FAIL', page, 'A-06', 'the page carries no CSS'); return }
  // colours: sealed values only, declared once as tokens
  for (const decl of css.matchAll(/([\w-]+)\s*:\s*([^;{}]+)/g)) {
    for (const c of decl[2].match(COLOUR) || []) {
      if (!sealedColours.has(normColour(c))) say('FAIL', page, 'A-06', `colour ${c} is not a sealed value`)
      else if (!decl[1].startsWith('--')) say('FAIL', page, 'A-06', `colour literal ${c} outside the token block (in ${decl[1]})`)
    }
  }
  if (/:root\s*\{[^}]*--[\w-]+\s*:/.test(css)) say('FAIL', page, 'A-06', 'tokens are declared on :root (part 1.3: one scope class, never :root)')
  if (!/prefers-color-scheme/.test(css)) say('FAIL', page, 'A-06', 'no light theme: prefers-color-scheme is not used')
  // the contrast ledger
  const [darkCss, lightCss] = splitLight(css)
  const dark = tokensOf(darkCss); const light = { ...dark, ...tokensOf(lightCss) }
  for (const theme of ['dark', 'light']) {
    const mine = directives.filter((d) => d[1] === theme)
    if (!mine.length) say('FAIL', page, 'A-06', `no @contrast-${theme} ledger line: silence is never a pass`)
    for (const d of mine) {
      const map = theme === 'dark' ? dark : light
      const fg = parseColour(map[d[2]] || ''); let bg = parseColour(map[d[3]] || '')
      if (!fg || !bg) { say('FAIL', page, 'A-06', `ledger names a token with no colour value: ${d[2]} on ${d[3]} (${theme})`); continue }
      if (bg[3] < 1) bg = over(bg, parseColour(map['--field'] || '#000000'))
      const a = luminance(over(fg, bg)); const b = luminance(bg)
      const ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05)
      const need = parseFloat(d[4])
      if (need < 3) say('FAIL', page, 'A-06', `ledger floor below 3: ${d[0]}`)
      say(ratio >= need ? 'OK' : 'FAIL', page, 'A-06', `${theme} ${d[2]} on ${d[3]} = ${ratio.toFixed(2)}:1 (needs ${need})`)
    }
  }
  // type: ladder rungs and the closed weights
  for (const m of css.matchAll(/font(?:-size)?\s*:\s*[^;{}]*?([\d.]+)(px|rem)\b/g)) {
    const px = m[2] === 'rem' ? parseFloat(m[1]) * 16 : parseFloat(m[1])
    if (!sealedSizes.has(px)) say('FAIL', page, 'type', `font size ${m[1]}${m[2]} is not a rung of the ladder`)
  }
  for (const m of css.matchAll(/font-weight\s*:\s*([\w]+)/g)) {
    if (!['400', '500', '600', '700', 'normal', 'inherit'].includes(m[1])) say('FAIL', page, 'type', `font weight ${m[1]} is outside the closed set`)
  }
  for (const m of css.matchAll(/([^{}]+)\{[^{}]*text-transform\s*:\s*uppercase/g)) say('LIST', page, 'type', `uppercase on ${m[1].trim().slice(0, 60)} (mono only)`)
  // focus
  const focus = [...css.matchAll(/:focus-visible[^{]*\{([^}]*)\}/g)].map((m) => m[1]).join(';')
  if (!/outline\s*:[^;]*2px/.test(focus) || !/outline-offset\s*:\s*2px/.test(focus)) say('FAIL', page, 'A-03', 'no :focus-visible rule with a 2px outline and a 2px offset')
  if (/outline\s*:\s*(none|0)\b/.test(css)) say('LIST', page, 'A-03', 'outline: none is used; show what replaces it')
  for (const m of css.matchAll(/position\s*:\s*(sticky|fixed|absolute)/g)) say('LIST', page, m[1] === 'absolute' ? 'A-02' : 'A-03', `position: ${m[1]}`)
  if (/[;{\s]order\s*:\s*-?\d/.test(css)) say('LIST', page, 'A-02', 'CSS order is used: reading order may differ from visual order')
  // reflow
  for (const m of css.matchAll(/(.)\b(min-)?width\s*:\s*(\d+)px/g)) {
    if (m[1] !== '(' && m[1] !== '-' && +m[3] > 320) say('FAIL', page, 'A-05', `${m[2] || ''}width: ${m[3]}px is wider than 320`)
  }
  for (const m of css.matchAll(/([^{}]+)\{[^{}]*overflow(?:-x)?\s*:\s*hidden/g)) {
    say(/(^|[\s,])(html|body)\b/.test(m[1]) ? 'FAIL' : 'LIST', page, 'A-05', `overflow hidden on ${m[1].trim().slice(0, 50)}`)
  }
  for (const m of css.matchAll(/([^{}]+)\{[^{}]*[;{\s]height\s*:\s*\d+px/g)) say('LIST', page, 'A-05', `fixed height on ${m[1].trim().slice(0, 50)}`)
  // direction
  const physical = css.match(/\b(margin|padding|border)-(left|right)\b|[;{\s](left|right)\s*:|text-align\s*:\s*(left|right)|float\s*:/g)
  if (physical) say('LIST', page, 'A-14', `physical properties (${physical.length}): ${[...new Set(physical.map((s) => s.trim()))].slice(0, 6).join(' ')}`)
  // motion
  let moves = false
  for (const m of css.matchAll(/(transition|animation)[\w-]*\s*:\s*([^;{}]+)/g)) {
    moves = true
    for (const t of m[2].matchAll(/([\d.]+)(ms|s)\b/g)) {
      const ms = t[2] === 's' ? parseFloat(t[1]) * 1000 : parseFloat(t[1])
      if (ms !== 0 && !sealedMs.has(ms)) say('FAIL', page, 'A-11', `duration ${t[0]} is not a sealed motion value`)
    }
    for (const b of m[2].match(/cubic-bezier\([^)]*\)/g) || []) {
      if (b.replace(/\s+/g, '').replace(/0\./g, '.') !== EASE) say('FAIL', page, 'A-11', `easing ${b} is not the one easing`)
    }
    if (/\b(ease|ease-in|ease-out|ease-in-out|linear)\b/.test(m[2])) say('LIST', page, 'A-11', `a keyword easing in ${m[1]}`)
  }
  if (moves && !/prefers-reduced-motion/.test(css)) say('FAIL', page, 'A-11', 'something animates and prefers-reduced-motion is not honoured')
  if (/https?:|url\(\s*['"]?\/\//.test(css)) say('FAIL', page, 'TR-12', 'the CSS fetches from another host')
}

// ── one page ────────────────────────────────────────────────────────────────
async function checkPage(file) {
  const page = path.basename(file, '.html')
  const html = fs.readFileSync(file, 'utf8')
  const dom = new JSDOM(html, { runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: new VirtualConsole() })
  const doc = dom.window.document
  const NOTES = '[data-register]'
  if (!STATES[page]) say('LIST', page, 'state', 'this file name is not a state id of part 2')

  // A-01 the machine scan
  dom.window.eval(axe.source)
  const scan = await dom.window.axe.run(doc, {
    runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] },
    resultTypes: ['violations', 'incomplete'],
  })
  for (const v of scan.violations) say('FAIL', page, 'A-01', `axe ${v.id}: ${v.help} (${v.nodes.length})`)
  for (const v of scan.incomplete) say('LIST', page, 'A-01', `axe could not judge ${v.id} (${v.nodes.length}): argue it in CHECK.txt`)

  // A-08 names and structure; A-05/A-17 the viewport; A-10
  const n = (sel) => doc.querySelectorAll(sel).length
  if (n('h1') !== 1) say('FAIL', page, 'A-08', `${n('h1')} h1 elements; one is required`)
  if (n('main') !== 1) say('FAIL', page, 'A-08', `${n('main')} main elements; one is required`)
  if (!doc.title.trim()) say('FAIL', page, 'A-08', 'no title')
  if (!doc.documentElement.getAttribute('lang')) say('FAIL', page, 'A-14', 'no lang on the page')
  const vp = (doc.querySelector('meta[name=viewport]') || { getAttribute: () => '' }).getAttribute('content') || ''
  if (!/width=device-width/.test(vp)) say('FAIL', page, 'A-05', 'no viewport tag with width=device-width')
  if (/user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0+)?\b/.test(vp)) say('FAIL', page, 'A-17', 'the viewport tag blocks zoom')
  if ([...doc.querySelectorAll('meta[http-equiv]')].some((m) => /refresh/i.test(m.getAttribute('http-equiv')))) say('FAIL', page, 'A-10', 'meta refresh')
  let last = 0
  for (const h of doc.querySelectorAll('h1,h2,h3,h4,h5,h6')) {
    const level = +h.tagName[1]
    if (last && level > last + 1) say('LIST', page, 'A-08', `heading level skips from h${last} to h${level}: "${h.textContent.trim().slice(0, 40)}"`)
    last = level
  }
  // A-02, A-09, A-12, A-15
  for (const el of doc.querySelectorAll('[tabindex]')) if (+el.getAttribute('tabindex') > 0) say('FAIL', page, 'A-02', 'a tabindex above 0')
  for (const el of doc.querySelectorAll('[onclick]')) if (!el.matches('a[href],button,input,select,textarea,summary')) say('FAIL', page, 'A-02', `a click handler on <${el.tagName.toLowerCase()}>`)
  for (const el of doc.querySelectorAll('[aria-invalid=true]')) {
    const by = (el.getAttribute('aria-describedby') || '').split(/\s+/).map((id) => doc.getElementById(id)).filter(Boolean)
    if (!by.some((d) => d.textContent.trim())) say('FAIL', page, 'A-09', 'a field in error is tied to no words')
  }
  const codes = doc.querySelectorAll('input[autocomplete="one-time-code"]')
  if (codes.length > 1) say('FAIL', page, 'A-12', 'the code is split across more than one field')
  for (const c of codes) {
    if (c.getAttribute('inputmode') !== 'numeric') say('FAIL', page, 'A-12', 'the code field has no inputmode="numeric"')
    if (c.hasAttribute('onpaste')) say('FAIL', page, 'A-12', 'the code field interferes with paste')
  }
  if (/^M-24\.[bd]$/.test(page) && codes.length !== 1) say('FAIL', page, 'A-12', 'this state takes the code and has no field with autocomplete="one-time-code"')
  for (const f of doc.querySelectorAll('form')) if (!f.getAttribute('method')) say('LIST', page, 'A-15', 'a form with no method: say how it sends with scripts off')
  for (const el of doc.querySelectorAll('button[type=button],a:not([href])')) say('LIST', page, 'A-15', `<${el.tagName.toLowerCase()}> "${el.textContent.trim().slice(0, 30)}" does nothing without a script`)
  if (n('script')) say('LIST', page, 'A-15', `${n('script')} script element(s): the page must be whole without them`)

  // M1 / A-13 the standing line is first
  const all = visibleText(doc.body, NOTES)
  const start = tight(all.map((p) => p.text).join(' '))
  if (!SAFETY.some((s) => start.startsWith(tight(s)))) say('FAIL', page, 'A-13', `the page's first words are not a registered safety sentence: "${all.slice(0, 2).map((p) => p.text.trim()).join(' ').slice(0, 60)}"`)

  // M3 every number dials; TR-11 fictional only; TR-06 nothing of another person
  for (const { node, text } of all) {
    if (node.parentElement.closest('[data-his]')) continue
    for (const m of text.matchAll(/\b911\b|\+?1?\s?555[-\s]?01\d\d/g)) {
      const a = node.parentElement.closest('a[href^="tel:"]')
      if (!a) say('FAIL', page, 'M3', `the number ${m[0].trim()} is not a tel: link ("${text.trim().slice(0, 40)}")`)
      else if (!tight(a.getAttribute('href')).replace(/\D/g, '').endsWith(m[0].replace(/\D/g, '').replace(/^1(?=555)/, ''))) say('FAIL', page, 'M3', `the link ${a.getAttribute('href')} does not dial ${m[0].trim()}`)
    }
    for (const m of text.matchAll(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g)) if (!/@example\.edu$/i.test(m[0])) say('FAIL', page, 'TR-11', `an address outside example.edu: ${m[0]}`)
    for (const m of text.matchAll(/\+?\d[\d\s().-]{6,}\d/g)) {
      const digits = m[0].replace(/\D/g, '')
      if (/^\d{4}-\d{2}-\d{2}/.test(m[0].trim())) continue
      if (!/^(1?55501\d\d)$/.test(digits)) say('FAIL', page, 'TR-11', `a number outside 911 and 555-01xx: ${m[0].trim()}`)
    }
    if (/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i.test(text)) say('FAIL', page, 'TR-06', 'an id in the shape of a UUID in visible text')
    for (const h of HANDLES) if (text.toLowerCase().includes(h)) say('FAIL', page, 'TR-06', `a seat's handle in visible text: ${h}`)
    for (const w of MACHINE_WORDS) if (text.includes(w)) say('FAIL', page, 'TR-06', `a machine's word in visible text: ${w}`)
  }

  // TR-08 the words
  const marks = all.reduce((k, p) => k + p.text.split(PAGE_MARK).length - 1, 0)
  if (marks !== 1) say('FAIL', page, 'TR-08', `the page mark stands ${marks} times; once is required`)
  const seen = new Set()
  const isMark = (el) => el && tight(el.textContent) === tight(SENT_MARK)
  for (const el of doc.querySelectorAll('[data-w]')) {
    const id = el.getAttribute('data-w')
    const got = textOf(el, NOTES).split(SENT_MARK).join(' ')
    if (id === 'NEW') {
      say('LIST', page, 'TR-08', `BUILDER'S words: "${got.trim()}"`)
      for (const s of sentences(got)) if (s.trim().split(/\s+/).length > 20) say('FAIL', page, 'M20', `a sentence over 20 words: "${s.trim().slice(0, 50)}…"`)
      continue
    }
    const e = words[id]
    if (!e) { say('FAIL', page, 'TR-08', `data-w names no sentence of the register: ${id}`); continue }
    seen.add(id)
    if (!pattern(e.text).test(tight(got))) {
      say('FAIL', page, 'TR-08', `${id} is not his words byte for byte.\n       wanted: ${e.text}\n       found:  ${got.trim()}`)
    }
    const block = el.closest('p,li,form,fieldset,section,article,div,header') || el
    const marked = textOf(el).includes(SENT_MARK) || isMark(el.nextElementSibling)
    if (e.status === 'DRAFT' && e.mark === 'sentence') {
      if (!textOf(block).includes(SENT_MARK)) say('FAIL', page, 'TR-08', `${id} is a draft shown without its mark`)
    } else if (marked) {
      say('FAIL', page, 'TR-08', `${id} carries a draft mark the product does not show beside it${e.status === 'SEATED' ? ' (it is seated)' : ''}`)
    }
  }
  for (const el of doc.querySelectorAll('[data-his]')) {
    const id = el.getAttribute('data-his'); const got = textOf(el, NOTES).trim()
    if (!HIS[id]) { say('FAIL', page, 'TR-08', `data-his names no sentence of part 6: ${id}`); continue }
    const want = (HIS[id].if_he_wants_one ? '[his sentence, if he wants one: ' : '[his sentence: ') + HIS[id].kind + ']'
    if (tight(got) !== tight(want)) say('FAIL', page, 'TR-08', `${id} is not the placeholder as given.\n       wanted: ${want}\n       found:  ${got}`)
  }
  const noted = []
  for (const el of doc.querySelectorAll('[data-register]')) {
    const id = el.getAttribute('data-register')
    if (!REGISTER.has(id) && !/^V-\d\d$/.test(id)) say('FAIL', page, 'reg', `a register mark with an unknown number: ${id}`)
    if (!el.textContent.includes("FOR THE FOUNDER'S REGISTER")) say('FAIL', page, 'reg', `the note for ${id} does not say FOR THE FOUNDER'S REGISTER`)
    noted.push(id)
  }
  if (noted.length) say('LIST', page, 'reg', `marked in place: ${[...new Set(noted)].sort().join(' ')}`)
  const loose = []
  for (const { node, text } of all) {
    const p = node.parentElement
    if (p.closest('[data-w],[data-his]')) continue
    const t = text.trim()
    if (/\[his sentence/.test(t)) say('FAIL', page, 'TR-08', 'a placeholder outside a data-his element')
    if (t === SENT_MARK || t === PAGE_MARK || !/[A-Za-z]{2}/.test(t)) continue
    loose.push(t)
  }
  if (loose.length) say('LIST', page, 'TR-08', `text that carries no attribute (${loose.length}): ` + loose.map((t) => `"${t.slice(0, 48)}"`).join(' · '))
  for (const el of doc.querySelectorAll('[aria-label],[title],[alt],[placeholder]')) {
    for (const a of ['aria-label', 'title', 'alt', 'placeholder']) {
      const v = el.getAttribute(a)
      if (v && v.trim() && !Object.values(words).some((e) => tight(e.text) === tight(v))) say('LIST', page, 'TR-09', `${a}="${v}" is not a registered sentence`)
    }
  }
  const state = STATES[page]
  if (state) {
    const absent = state.words.filter((id) => !seen.has(id))
    if (absent.length) say('LIST', page, 'state', `named for this state in part 2 and not found on the page: ${absent.join(' ')}`)
    const his = state.his.filter((id) => !doc.querySelector(`[data-his="${id}"]`))
    if (his.length) say('LIST', page, 'state', `placeholders named for this state and not found: ${his.join(' ')}`)
    const reg = state.register.filter((id) => !noted.includes(id))
    if (reg.length) say('LIST', page, 'state', `register points named for this state and not marked in place: ${reg.join(' ')}`)
  }
  // TR-07 words that point
  const body = all.map((p) => p.text).join(' ').replace(/\s+/g, ' ')
  for (const m of body.matchAll(/[^.?!]*\b(above|below)\b[^.?!]*[.?!]/g)) say('LIST', page, 'TR-07', `points by position: "${m[0].trim().slice(0, 70)}"`)

  // TR-12 nothing leaves the page
  for (const el of doc.querySelectorAll('[src],[href],[action]')) {
    for (const a of ['src', 'href', 'action']) {
      const v = el.getAttribute(a) || ''
      if (/^(https?:)?\/\//i.test(v)) say('FAIL', page, 'TR-12', `${a} leaves the page for another host: ${v.slice(0, 50)}`)
      if (/^(mailto|sms):/i.test(v)) say('LIST', page, 'TR-12', `${a}="${v.slice(0, 40)}" hands something to another program`)
    }
  }
  for (const s of doc.querySelectorAll('script')) if (/localStorage|sessionStorage|document\.cookie/.test(s.textContent)) say('FAIL', page, 'TR-12', 'a script keeps something in storage or a cookie')

  // the CSS: what the page carries and what it links locally
  let css = [...doc.querySelectorAll('style')].map((s) => s.textContent).join('\n')
  for (const l of doc.querySelectorAll('link[rel~=stylesheet][href]')) {
    const href = l.getAttribute('href')
    if (/^(https?:)?\/\//i.test(href)) continue
    const p = path.resolve(path.dirname(file), href)
    if (fs.existsSync(p)) css += '\n' + fs.readFileSync(p, 'utf8')
    else say('FAIL', page, 'A-06', `a linked stylesheet is not in the folder: ${href}`)
  }
  for (const el of doc.querySelectorAll('[style]')) say('LIST', page, 'A-06', `an inline style on <${el.tagName.toLowerCase()}>: ${el.getAttribute('style').slice(0, 50)}`)
  checkCss(page, css)
  // A-04 targets: which controls declare no minimum height (jsdom applies the
  // page's own rules; it lays nothing out, so this is a list, not a measure)
  const sheet = doc.createElement('style'); sheet.textContent = css; doc.head.appendChild(sheet)
  for (const el of doc.querySelectorAll('button,select,textarea,summary,input:not([type=hidden]),a[href]')) {
    if (el.tagName === 'A' && tight(el.parentElement.textContent) !== tight(el.textContent)) continue // a link inside a sentence
    const cs = dom.window.getComputedStyle(el)
    const min = parseFloat(cs.minHeight || cs.getPropertyValue('min-block-size') || '0') || 0
    if (min < 24) say('LIST', page, 'A-04', `<${el.tagName.toLowerCase()}> "${(el.textContent || el.getAttribute('name') || '').trim().slice(0, 30)}" declares no minimum height of 24px or more: reason its size`)
  }
  dom.window.close()
  return { page, title: doc.title.trim() }
}

;(async () => {
  const dir = path.join(variant, 'pages')
  const files = fs.readdirSync(dir).filter((f) => f.endsWith('.html')).sort()
  const titles = {}
  for (const f of files) {
    const before = fails
    const { page, title } = await checkPage(path.join(dir, f))
    const screen = page.slice(0, 4)
    ;(titles[screen + '|' + title] = titles[screen + '|' + title] || []).push(page)
    if (fails === before) say('OK', page, 'page', 'no failure of the floor found by this tool')
  }
  for (const [key, pages] of Object.entries(titles)) if (pages.length > 1) say('LIST', pages[0], 'A-08', `one title for ${pages.length} states: ${pages.join(' ')} ("${key.split('|')[1].slice(0, 40)}")`)
  const drawn = new Set(files.map((f) => path.basename(f, '.html')))
  const missing = brief.states.map((s) => s.id).filter((id) => !drawn.has(id))
  // an identical finding on many pages is said once, with the pages
  const merged = new Map()
  for (const line of out) {
    const key = line.slice(0, 5) + line.slice(16)
    if (!merged.has(key)) merged.set(key, { line, pages: [] })
    merged.get(key).pages.push(line.slice(5, 15).trim())
  }
  for (const { line, pages } of merged.values()) {
    console.log(pages.length > 3 ? `${line.slice(0, 5)}${(pages.length + ' pages').padEnd(10)} ${line.slice(16)}   [${pages.slice(0, 4).join(' ')} …]` : pages.length > 1 ? pages.map((p) => line.slice(0, 5) + p.padEnd(10) + line.slice(15)).join('\n') : line)
  }
  console.log('')
  console.log(`pages read: ${files.length} of ${brief.states.length} states.`
    + (missing.length ? ` Not drawn (${missing.length}): ${missing.join(' ')}` : ' Every state is drawn.'))
  console.log(`FAIL ${fails} · LIST ${lists}. A clean run is the necessary layer, never the sufficient one.`)
  console.log('NOT CHECKED IN A REAL BROWSER (contrast, target size, focus visibility and reflow are reasoned from the CSS, not measured)')
  process.exit(fails ? 1 : 0)
})().catch((e) => { console.error(e); process.exit(2) })
