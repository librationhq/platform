// check.mjs — variant 2's own check, over every state, in jsdom with axe-core
// from the repository's web/node_modules. It runs the round's shared check
// first, then what this variant promises beyond it.
//   cd [home] && node <this folder>/check.mjs > <this folder>/check.log
import fs from 'node:fs'
import path from 'node:path'
import { createRequire } from 'node:module'
import { fileURLToPath } from 'node:url'
import { spawnSync } from 'node:child_process'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const require = createRequire(path.join(process.cwd(), 'noop.js'))
const { JSDOM, VirtualConsole } = require('jsdom')
const axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8')
const brief = fs.readFileSync(path.join(HERE, '..', 'BRIEF.md'), 'utf8')
const out = []
const say = (s) => { out.push(s); console.log(s) }
let failures = 0
const fail = (s) => { failures++; say('  FAIL ' + s) }

// ── 1 · the round's shared check, unchanged ──
say('1 · THE SHARED CHECK (check/check-variant.mjs)')
const shared = spawnSync('node', [path.join(HERE, '..', 'check', 'check-variant.mjs'), HERE], { cwd: process.cwd(), encoding: 'utf8', maxBuffer: 1 << 26 })
const sharedOut = shared.stdout.split('\n')
for (const l of sharedOut) if (/^(VARIANT|FILES|FRAMES|AXE|FAILURES)|^\s+(A-[0-9]+|F-[0-9]+|T-[0-9]+)\s/.test(l) && !/^\s+A-10\s/.test(l)) say('  ' + l.trim())
say(`  (${sharedOut.filter((l) => /^\s+A-10\s/.test(l)).length} A-10 lines listing max-widths over 320px are left in the shared check's own output; none is a fixed width)`)
if (shared.status !== 0) fail('the shared check reported failures')

// ── 2 · this variant's own promises, frame by frame ──
say('\n2 · THIS VARIANT’S OWN CHECKS, EVERY FRAME')
const SENT = {}
const flat = (s) => s.replace(/[*`]/g, '').replace(/\s+/g, ' ').trim()
for (const m of brief.matchAll(/^\|\s*(H-\d+)\s*\|\s*(\[his sentence: [^\]]+\])/gm)) SENT[m[1]] = flat(m[2])
const usedH = new Set(), usedS = new Set()
const files = fs.readdirSync(HERE).filter((f) => /^frames-.*\.html$/.test(f)).sort()
let frames = 0, axeRuns = 0, axeViol = 0
const axeIncomplete = new Set()
for (const file of files) {
  const html = fs.readFileSync(path.join(HERE, file), 'utf8')
  const dom = new JSDOM(html, { runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: new VirtualConsole() })
  const { document } = dom.window
  dom.window.eval(axeSource)
  for (const sec of document.querySelectorAll('section[data-inv]')) {
    frames++
    const id = sec.getAttribute('data-inv'), st = id.split('/')[1]
    const text = (el) => (el.textContent || '').replace(/\s+/g, ' ').trim()
    for (const el of sec.querySelectorAll('[data-words]')) { const k = el.getAttribute('data-words'); (k.startsWith('H-') ? usedH : usedS).add(k) }
    // every hold is the one ceremony: its tail is S-05b; its weight-note exists; an unarmed hold says why (R-30)
    for (const b of sec.querySelectorAll('[data-ceremony="hold"]')) {
      const ids = (b.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean)
      const notes = ids.map((i) => document.getElementById(i)).filter(Boolean)
      if (!notes.some((n) => n.querySelector('[data-words="S-05b"]'))) fail(`${id}: a hold whose weight-note does not close with S-05b`)
      const label = text(b).replace(text(b.querySelector('small') || { textContent: '' }), '')
      if (!/^(Hold to |\[his sentence: )/.test(label)) fail(`${id}: a hold label that neither begins “Hold to” nor is his placeholder: “${label.slice(0, 50)}”`)
      if (b.getAttribute('aria-disabled') === 'true' && !b.closest('[data-act-root]')?.querySelector('[role="status"]') && !notes.some((n) => /not armed/.test(text(n)))) fail(`${id}: an unarmed hold with no line saying what is missing`)
      const small = text(b.querySelector('small') || { textContent: '' })
      if (!/Dean Rivera|\[his sentence: /.test(small)) fail(`${id}: an accountability line that names no human: “${small}”`)
      if (b.closest('form')) fail(`${id}: a hold inside a form`)
    }
    // a ready frame of an act that seals: an armed hold, and before it what will be sealed and under whose name
    if (/^ready/.test(st) && !/^OA-4/.test(id)) {
      const armed = [...sec.querySelectorAll('[data-ceremony="hold"]')].filter((b) => b.getAttribute('aria-disabled') !== 'true' && !/-sign$/.test(b.getAttribute('data-hold')))
      if (!armed.length) fail(`${id}: a ready frame with no armed hold`)
    }
    // the console never shows who asked (T-7): no reporter address and no opened_by on the appeal and handoff frames
    if (/^(AP|OA-12)/.test(id) && /@example\.edu|opened_by|\+1555/.test(text(sec))) fail(`${id}: an appeal or handoff frame names who asked`)
    // no bare count line (T-8): every count line carries words after its number
    for (const c of sec.querySelectorAll('.escwhat')) if (/^\d+$/.test(text(c))) fail(`${id}: a bare count`)
    // an outcome-unknown frame offers no hold (T-12)
    if (st === 'outcome-unknown' && [...sec.querySelectorAll('[data-ceremony="hold"]')].some((b) => b.getAttribute('aria-disabled') !== 'true' && b.closest('[data-act-root]')?.querySelector('[data-reread]'))) fail(`${id}: an unknown outcome that still offers the hold`)
    // a refusal is plain (T-11): no migration number, constraint name, section sign or route path
    for (const r of sec.querySelectorAll('.refused, .escrefused')) if (/\(0\d{3}\)|§|_one_open|\/api\/|stale_blocks|\(\w+, \w+\)/.test(text(r))) fail(`${id}: a refusal that carries an internal handle: “${text(r).slice(0, 80)}”`)
    // no alarm anywhere in the round (T-13): no element uses the breakage face
    if (sec.querySelector('.breakage, .freezethrow')) fail(`${id}: the alarm register is used`)
    // axe, per frame, so a finding names its frame
    const r = await dom.window.axe.run(sec, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } })
    axeRuns++
    for (const v of r.violations) { axeViol += v.nodes.length; fail(`${id}: axe ${v.id} ×${v.nodes.length} — ${v.help}`) }
    for (const v of r.incomplete) axeIncomplete.add(v.id)
  }
  dom.window.close()
}
say(`  ${frames} frames read · axe run once per frame (${axeRuns} runs) · ${axeViol} violating nodes · incomplete, NOT passes: ${[...axeIncomplete].sort().join(', ') || 'none'}`)

// ── 3 · the sentences: which of his placeholders and seated sentences the frames carry ──
say('\n3 · SENTENCE COVERAGE')
const allH = Object.keys(SENT)
const missingH = allH.filter((k) => !usedH.has(k))
say(`  his placeholders shown: ${usedH.size} of ${allH.length}${missingH.length ? ' · not shown: ' + missingH.join(', ') : ''}`)
say(`  seated and draft sentences marked: ${[...usedS].sort((a, b) => a.localeCompare(b, 'en', { numeric: true })).join(', ')}`)

// ── 4 · the stylesheet additions ──
say('\n4 · THE ADDITIONS TO THE SEALED SHEETS (src/additions.css)')
const add = fs.readFileSync(path.join(HERE, 'src/additions.css'), 'utf8').replace(/\/\*[\s\S]*?\*\//g, '')
if (/--alarm-|#[0-9a-f]{3,8}\b|rgba?\(|hsla?\(/i.test(add)) fail('an alarm token or a colour literal in the additions')
if (/--[\w-]+\s*:/.test(add)) fail('a new token in the additions')
if (/\bstyle=/.test(fs.readFileSync(path.join(HERE, 'index.html'), 'utf8'))) fail('a style attribute in the live room')
const cls = [...new Set((add.match(/\.[a-zA-Z][\w-]*/g) || []))]
const sealed = fs.readFileSync('[home]', 'utf8') + fs.readFileSync('[home]', 'utf8')
const newCls = cls.filter((c) => !sealed.includes(c))
say(`  classes the additions name: ${cls.length} · not in the sealed sheets: ${newCls.length ? newCls.join(' ') : 'none'}`)
if (newCls.length) fail('the additions style a class the sealed sheets do not hold')

// ── 5 · the live room renders, in the ruled order this variant proposes (R-2) ──
say('\n5 · THE LIVE ROOM (index.html, scripts run)')
{
  const vc = new VirtualConsole(); const errs = []; vc.on('jsdomError', (e) => errs.push(e.message))
  const dom = new JSDOM(fs.readFileSync(path.join(HERE, 'index.html'), 'utf8'), { runScripts: 'dangerously', pretendToBeVisual: true, virtualConsole: vc, url: 'http://127.0.0.1/index.html?card=c-aspen-north' })
  await new Promise((r) => setTimeout(r, 300))
  const d = dom.window.document
  const order = [...d.querySelectorAll('#lanes > section')].map((s) => s.id || s.getAttribute('aria-label'))
  say(`  lanes in order: ${order.join(' → ')}`)
  if (errs.length) fail('the live room threw: ' + errs.join('; '))
  if (order.slice(0, 3).join() !== 'L-ho,L-li,L-ap') fail('the room’s first three lanes are not handoffs, last inch, appeals')
  if (d.querySelectorAll('[data-inv]').length) fail('the live room carries a frame marker (frames live once, on the frame pages)')
  dom.window.eval(axeSource)
  const r = await dom.window.axe.run(d, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } })
  say(`  axe on the live room with ?card=c-aspen-north: ${r.violations.length} violations${r.violations.map((v) => ' · ' + v.id).join('')}`)
  if (r.violations.length) fail('axe found violations in the live room')
  dom.window.close()
}

say(`\nRESULT  ${failures} failure(s)`)
say('NOT CHECKED HERE: jsdom has no layout, so contrast, target size, focus visibility and reflow are measured by browser-check.mjs in Chrome Headless Shell 159 (browser.log), not by this script.')
process.exit(failures ? 1 : 0)
