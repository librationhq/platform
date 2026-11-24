// check.mjs — this variant's own check, over every state, in jsdom with axe-core from the
// repository's web/node_modules; then the real-engine results (tools/browser.mjs) summarised.
// Run: node tools/check.mjs > check.log
import fs from 'node:fs'
import path from 'node:path'
import { createRequire } from 'node:module'
import { OUT, SENT, FRAMES } from './lib.mjs'

const require = createRequire('[home]')
const { JSDOM, VirtualConsole } = require('jsdom')
const AXE = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8')
const flat = (s) => (s || '').replace(/\s+/g, ' ').trim()
const files = fs.readdirSync(OUT).filter((f) => f.endsWith('.html')).sort()
const required = new Set(Object.entries(FRAMES).flatMap(([i, s]) => s.states.map((st) => `${i}/${st}`)))
const fails = []; const seen = new Set()
const fail = (f, m) => fails.push(`${f}: ${m}`)
let axeViol = 0; const incomplete = new Map(); let axePasses = 0
const matcher = (k, t) => {
  const s = SENT.get(k); if (!s) return false
  if (k.startsWith('H-')) return t === s || t.startsWith(s + ' ')
  if (/^\{.*\}$/.test(s)) return [...s.matchAll(/'([^']*)'/g)].map((m) => m[1]).includes(t)
  const re = new RegExp('^[“"]?' + s.replace(/^“|”$/g, '').replace(/[.*+?^$()|[\]\\]/g, '\\$&').replace(/\\\$\{[^}]*\}|\{[^}]*\}/g, '.+?') + '[”"]?$')
  return re.test(t)
}
const filled = (f) => {
  if (f.disabled || f.closest('[hidden]')) return true
  if (f.tagName === 'SELECT') return !!f.value
  const v = f.tagName === 'TEXTAREA' ? f.textContent : (f.getAttribute('value') || '')
  if (!/\S/.test(v)) return false
  if (f.dataset.shape) { const re = new RegExp(f.dataset.shape); return v.split('\n').map((l) => l.trim()).filter(Boolean).every((l) => re.test(l)) }
  return true
}

for (const file of files) {
  const html = fs.readFileSync(path.join(OUT, file), 'utf8')
  const dom = new JSDOM(html, { runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: new VirtualConsole() })
  const d = dom.window.document
  const frame = d.querySelector('[data-inv]')
  const id = frame?.getAttribute('data-inv')
  const st = id ? id.split('/')[1] : ''
  if (id) { if (seen.has(id)) fail(file, 'frame twice ' + id); seen.add(id); if (!required.has(id)) fail(file, 'frame not in appendix A') }
  // structure
  if (d.documentElement.lang !== 'en') fail(file, 'no lang')
  if (!d.title) fail(file, 'no title')
  const h1 = d.querySelectorAll('h1'); if (h1.length !== 1) fail(file, `${h1.length} h1 elements`)
  let last = 0
  for (const h of d.querySelectorAll('h1,h2,h3,h4,h5,h6')) { const l = +h.tagName[1]; if (last && l > last + 1) fail(file, `heading skips ${last}→${l}: "${flat(h.textContent).slice(0, 40)}"`); last = l }
  const ids = new Map(); for (const e of d.querySelectorAll('[id]')) ids.set(e.id, (ids.get(e.id) || 0) + 1)
  for (const [k, v] of ids) if (v > 1) fail(file, `id "${k}" ×${v}`)
  for (const e of d.querySelectorAll('[aria-describedby],[aria-labelledby]')) for (const a of ['aria-describedby', 'aria-labelledby']) for (const r of (e.getAttribute(a) || '').split(/\s+/).filter(Boolean)) if (!d.getElementById(r)) fail(file, `${a} → missing #${r}`)
  for (const e of d.querySelectorAll('label[for]')) if (!d.getElementById(e.getAttribute('for'))) fail(file, `label for missing #${e.getAttribute('for')}`)
  for (const f of d.querySelectorAll('input,select,textarea')) if (!f.id || !d.querySelector(`label[for="${f.id}"]`) || !flat(d.querySelector(`label[for="${f.id}"]`).textContent)) fail(file, `unlabelled field #${f.id}`)
  for (const [attr] of [['data-latch'], ['data-confirm'], ['data-reveal'], ['data-focus-after']]) for (const e of d.querySelectorAll(`[${attr}]`)) if (!d.getElementById(e.getAttribute(attr))) fail(file, `${attr} → missing #${e.getAttribute(attr)}`)
  // links and prototype navigation resolve to files that exist
  for (const e of d.querySelectorAll('a[href],[data-go],[data-next],[data-signin]')) {
    const t = e.getAttribute('href') || e.getAttribute('data-go') || e.getAttribute('data-next') || e.getAttribute('data-signin')
    if (/^(tel:|#)/.test(t)) continue
    if (/^[a-z]+:/i.test(t) || t.startsWith('//')) { fail(file, `external reference ${t}`); continue }
    const f = t.split(/[?#]/)[0]; if (!fs.existsSync(path.join(OUT, f))) fail(file, `link to missing ${t}`)
    const h = t.split('#')[1]; if (h && f && !fs.readFileSync(path.join(OUT, f), 'utf8').includes(`id="${h}"`)) fail(file, `anchor #${h} missing in ${f}`)
    if (h && !f && !d.getElementById(h)) fail(file, `anchor #${h} missing`)
  }
  for (const e of d.querySelectorAll('[src],link[href]')) fail(file, 'loads ' + (e.getAttribute('src') || e.getAttribute('href')))
  for (const e of d.querySelectorAll('[style]')) fail(file, 'style attribute')
  for (const e of d.querySelectorAll('[tabindex]')) if (+e.getAttribute('tabindex') > 0) fail(file, 'positive tabindex')
  // the hold
  for (const b of d.querySelectorAll('[data-ceremony="hold"]')) {
    if (b.tagName !== 'BUTTON' || b.type !== 'button' || b.closest('form')) fail(file, `hold #${b.id} not a free button`)
    if (!b.querySelector('small')) fail(file, `hold #${b.id} has no accountability line`)
    const ring = b.querySelector('.holdring'); if (!ring || !ring.hasAttribute('data-safety-motion') || ring.getAttribute('aria-hidden') !== 'true') fail(file, `hold #${b.id} ring`)
    const m = d.getElementById(b.id + '-m'), w = d.getElementById(b.id + '-w')
    if (!m || !w) { fail(file, `hold #${b.id} has no weight-note or no armed-state text`); continue }
    if (!w.querySelector('[data-words="S-05b"]')) fail(file, `hold #${b.id} weight-note lacks "The hold is the weight."`)
    const act = b.closest('[data-act]')
    if (act && act.dataset.state !== 'locked') {
      const need = [...act.querySelectorAll('[data-req]')].filter((f) => !filled(f)).map((f) => f.dataset.need)
      const want = need.length ? 'true' : 'false'
      if (b.getAttribute('aria-disabled') !== want) fail(file, `hold #${b.id} aria-disabled=${b.getAttribute('aria-disabled')} but its fields say ${want} (${need.join(', ')})`)
      if (need.length && !flat(m.textContent).startsWith('Not armed')) fail(file, `hold #${b.id} unarmed without saying why`)
    }
    if (act && act.dataset.state === 'locked' && b.getAttribute('aria-disabled') !== 'true') fail(file, `hold #${b.id} live while sending`)
  }
  // sentences, marks, register
  for (const e of d.querySelectorAll('[data-words]')) if (!matcher(e.getAttribute('data-words'), flat(e.textContent))) fail(file, `${e.getAttribute('data-words')} not verbatim: "${flat(e.textContent).slice(0, 80)}"`)
  for (const e of d.querySelectorAll('[data-words^="H-"]')) if (!flat(e.textContent).startsWith('[his sentence:')) fail(file, 'H placeholder altered')
  if (frame && !/^(loading|absent)$/.test(st) && !flat(frame.textContent).includes('DRAFT, not locked')) fail(file, 'no DRAFT mark')
  for (const e of d.querySelectorAll('[data-register]')) if (!/^FOR THE FOUNDER[’']S REGISTER · R-\d+/.test(flat(e.textContent))) fail(file, 'register mark does not begin with the words')
  for (const e of d.querySelectorAll('[data-wire="none"]')) if (!e.closest('[data-register]')) fail(file, 'datum not on the wire outside a register mark')
  if (frame && /^(done|refused|flat-miss|session-ended|outcome-unknown|unreadable|failed|result-not-confirmed|second|noseat-read|norecord|offline)/.test(st)) {
    const after = frame.getAttribute('data-focus-after')
    if (!after || !d.getElementById(after)) fail(file, 'result frame names no focus target')
    if (!frame.querySelector('[role="status"],[role="alert"],[aria-live]')) fail(file, 'result frame has no live region')
  }
  // truth: no staged act is said sealed in a result; nothing alarm-red; fictional data only
  for (const e of d.querySelectorAll('[role="status"]')) if (/\bsealed\b/i.test(e.textContent) && !e.closest('small') && !/does not say which, deliberately/.test(e.textContent)) fail(file, `a result says sealed: "${flat(e.textContent).slice(0, 60)}"`)
  if (d.querySelector('.breakage,.freezethrow')) fail(file, 'alarm register used')
  const all = d.body.textContent + ' ' + [...d.querySelectorAll('[value]')].map((e) => e.getAttribute('value')).join(' ') + [...d.querySelectorAll('textarea')].map((e) => e.textContent).join(' ')
  for (const m of all.matchAll(/[\w.+-]+@([\w-]+(?:\.[\w-]+)+)/g)) if (!/^example\.edu$/i.test(m[1]) && !/\.test$/i.test(m[1])) fail(file, `address outside example.edu: ${m[0]}`)
  for (const m of all.matchAll(/\b\d{3}[-.]\d{4}\b/g)) if (!/^555[-.]01\d\d$/.test(m[0])) fail(file, `number outside 555-01xx: ${m[0]}`)
  // axe-core in jsdom (contrast cannot be computed here; the real engine does it below)
  dom.window.eval(AXE)
  const r = await dom.window.axe.run(d, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } })
  axePasses += r.passes.length
  for (const v of r.violations) { axeViol += v.nodes.length; fail(file, `axe ${v.id} ×${v.nodes.length}`) }
  for (const v of r.incomplete) incomplete.set(v.id, (incomplete.get(v.id) || 0) + v.nodes.length)
  dom.window.close()
}
for (const id of required) if (!seen.has(id)) fails.push(`missing frame ${id}`)

console.log(`VARIANT 3 · the brief and one act · own check · ${new Date().toISOString()}`)
console.log(`jsdom ${require('jsdom/package.json').version} · axe-core ${require('axe-core/package.json').version}`)
console.log(`pages read: ${files.length} (${seen.size} frames of ${required.size} in appendix A, plus states.html and emergency-help.html)`)
console.log(`FAILURES (${fails.length})`); for (const f of fails) console.log('  ' + f)

// ── the real engine's results ──────────────────────────────────────────────
const br = path.join(OUT, 'browser-results.json')
if (fs.existsSync(br)) {
  const R = JSON.parse(fs.readFileSync(br, 'utf8'))
  let runs = 0, vio = 0, over = 0, small = 0, focusP = 0, cbad = 0, lbad = 0, lvio = 0, cchecked = 0, shots = 0
  const inc = new Map(); const detail = []
  for (const [f, ws] of Object.entries(R.pages)) for (const [w, v] of Object.entries(ws)) {
    runs++; shots++
    for (const x of v.axe.violations) { vio += x.n; detail.push(`${f}@${w} axe ${x.id} ×${x.n} ${x.t.join(' | ')}`) }
    for (const x of v.axe.incomplete) inc.set(x.id, (inc.get(x.id) || 0) + x.n)
    if (v.overflowX) { over++; detail.push(`${f}@${w} overflows: scrollWidth ${v.scrollWidth}`) }
    if (v.smallTargets.length) { small += v.smallTargets.length; detail.push(`${f}@${w} small targets: ${v.smallTargets.join(' | ')}`) }
    if (v.focusProblems.length) { focusP += v.focusProblems.length; detail.push(`${f}@${w} focus: ${v.focusProblems.join(' | ')}`) }
    cchecked += v.contrast.checked
    if (v.contrast.badCount) { cbad += v.contrast.badCount; detail.push(`${f}@${w} contrast below AA: ${v.contrast.bad.join(' | ')}`) }
    if (v.light) { shots++; if (v.light.contrast.badCount) { lbad += v.light.contrast.badCount; detail.push(`${f}@1280 light contrast below AA: ${v.light.contrast.bad.join(' | ')}`) } if (v.light.axe.violations.length) { lvio += v.light.axe.violations.length; detail.push(`${f}@1280 light axe: ${v.light.axe.violations.join(', ')}`) } }
  }
  console.log('')
  console.log(`REAL ENGINE · ${R.engine} · single process, headless · run ${R.when}`)
  for (const x of detail) console.log('  ' + x)
  console.log(`  ceremony by keyboard:`)
  for (const c of R.ceremony) console.log('    ' + JSON.stringify(c))
  const cer = R.ceremony.filter((c) => c.hold !== 'R-29 latch')
  const cerOk = cer.every((c) => !c.enterNavigated && !c.earlyReleaseNavigated && (c.fullHoldOk !== false)) && R.ceremony.some((c) => c.hold === 'R-29 latch' && c.confirmShownAfter900ms && /sending/.test(c.landedOn))
  console.log('')
  console.log(`SUMMARY`)
  console.log(`  jsdom: ${files.length} pages · ${seen.size}/${required.size} frames · axe violations ${axeViol} · own-check failures ${fails.length} · axe incomplete (not passes): ${[...incomplete].map(([k, v]) => `${k} ×${v}`).join(', ') || 'none'}`)
  console.log(`  engine: ${Object.keys(R.pages).length} pages × 1280/640/320 = ${runs} runs (dark) + ${Object.keys(R.pages).length} light runs at 1280 · axe violations ${vio} dark, ${lvio} light · axe incomplete: ${[...inc].map(([k, v]) => `${k} ×${v}`).join(', ') || 'none'}`)
  console.log(`  engine: text contrast measured against both stops of every gradient ground: ${cchecked} text elements, ${cbad} below AA dark, ${lbad} below AA light · horizontal overflow ${over} · targets under 24px without the spacing or inline exception ${small} · focus stops not visible, off-screen or covered ${focusP} · ${shots} screenshots in shots/`)
  console.log(`  ceremony: Space-hold commits after 900ms, early release and Enter commit nothing, an unarmed hold commits nothing, the R-29 latch seals by two presses: ${cerOk ? 'all held' : 'NOT ALL HELD'}`)
} else console.log('\n(no browser-results.json yet: run tools/browser.mjs)')
console.log('NOT SHOWN: one headless single-process Chromium is not how a member’s or an operator’s browser runs; WebKit (Safari, every iPhone) was not checked; no screen reader was run — names, roles and order are checked by axe and by reading the markup.')
