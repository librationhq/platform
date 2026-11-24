// Variant 3's own check. Two layers, both over every state page (and the board and the list):
//   1. jsdom + axe-core (WCAG 2.0, 2.1, 2.2 A and AA tags), scripts not run: the page as served without script.
//   2. Chrome Headless Shell 159, one process, driven over DevTools: each page at 1280, 640 and 320 CSS px
//      in the dark theme (primary) and at 1280 and 320 in the light theme; axe-core run inside the engine
//      (contrast included, scripts running); sideways overflow at 320; every focusable element's ring and
//      size; the Tab order from the top of the page; a screenshot of each page at each width.
//   3. The acts, walked by keyboard alone in the engine: Tab, type, Enter; where the page lands and where focus rests.
// Run from the variant folder:  node check/check.mjs > check.log
import fs from 'node:fs'
import path from 'node:path'
import { createRequire } from 'node:module'
import { fileURLToPath } from 'node:url'
import { launch } from './cdp.mjs'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const ROOT = path.resolve(HERE, '..')
const req = createRequire('[home]')
const { JSDOM, VirtualConsole } = req('jsdom')
const axePath = req.resolve('axe-core/axe.min.js')
const axeSrc = fs.readFileSync(axePath, 'utf8')
const axeVersion = JSON.parse(fs.readFileSync(path.join(path.dirname(axePath), 'package.json'), 'utf8')).version
const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']
const only = process.argv[2] ? new RegExp(process.argv[2]) : null
const pages = fs.readdirSync(path.join(ROOT, 'pages')).filter((f) => f.endsWith('.html')).sort()
  .map((f) => ({ id: f.replace(/\.html$/, ''), file: path.join(ROOT, 'pages', f) }))
  .concat([{ id: 'index', file: path.join(ROOT, 'index.html') }, { id: 'states', file: path.join(ROOT, 'states.html') }])
  .filter((p) => !only || only.test(p.id))
const log = (...a) => console.log(...a)
const SHOTS = path.join(ROOT, 'shots')
fs.mkdirSync(SHOTS, { recursive: true })

log(`VARIANT 3 CHECK · ${new Date().toISOString()} · ${pages.length} pages (${pages.filter((p) => /^M-/.test(p.id)).length} states, the board, the list)`)
log(`axe-core ${axeVersion} · tags ${TAGS.join(' ')}`)

// ── 1. jsdom, scripts off ────────────────────────────────────────────────
let jsV = 0; const jsInc = {}; const jsFind = []
for (const p of pages) {
  const dom = new JSDOM(fs.readFileSync(p.file, 'utf8'), { runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: new VirtualConsole() })
  dom.window.eval(axeSrc)
  const r = await dom.window.axe.run(dom.window.document, { runOnly: { type: 'tag', values: TAGS }, resultTypes: ['violations', 'incomplete'] })
  for (const v of r.violations) { jsV++; jsFind.push(`  VIOLATION ${p.id} ${v.id}: ${v.help} (${v.nodes.length})`) }
  for (const v of r.incomplete) jsInc[v.id] = (jsInc[v.id] || 0) + 1
  const d = dom.window.document
  if (/^M-/.test(p.id)) {
    if (d.querySelectorAll('h1').length !== 1) jsFind.push(`  STRUCTURE ${p.id}: ${d.querySelectorAll('h1').length} h1`)
    if (d.querySelectorAll('main').length !== 1) jsFind.push(`  STRUCTURE ${p.id}: main count`)
    const first = d.querySelector('header .safety')
    if (!first || d.body.firstElementChild.tagName !== 'HEADER') jsFind.push(`  STRUCTURE ${p.id}: the standing line is not first`)
  }
  dom.window.close()
}
log('')
log('1. JSDOM (scripts off) + axe-core')
for (const f of jsFind) log(f)
log(`   pages ${pages.length} · violations ${jsV} · incomplete (rule: pages) ${Object.entries(jsInc).map(([k, v]) => `${k}: ${v}`).join(', ') || 'none'}`)

// ── 2. the engine ────────────────────────────────────────────────────────
const b = await launch()
const ua = await b.evalJs('navigator.userAgent')
log('')
log(`2. ENGINE · ${ua.replace(/\s+/g, ' ')}`)
const RUNS = [['dark', 1280], ['dark', 640], ['dark', 320], ['light', 1280], ['light', 320]]
const engine = { runs: 0, violations: 0, incomplete: {}, overflow: [], ring: [], small: [], obscured: [], findings: [], contrastChecked: 0 }
const tabOrders = {}
const PROBE = `(() => {
  const vis = (e) => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && !e.closest('[hidden]') }
  const ctrls = [...document.querySelectorAll('a[href],button,input:not([type=hidden]),textarea,select,summary')].filter(vis)
  const small = []
  for (const e of ctrls) {
    const r = e.getBoundingClientRect()
    const inSentence = e.tagName === 'A' && e.parentElement && e.parentElement.textContent.replace(/\\s+/g,'') !== e.textContent.replace(/\\s+/g,'') && getComputedStyle(e).display === 'inline'
    if ((r.width < 24 || r.height < 24) && !inSentence && !e.closest('.proto')) small.push(e.tagName + ' "' + (e.textContent || e.name || '').trim().slice(0, 30) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height))
  }
  return { overflow: document.documentElement.scrollWidth > innerWidth, sw: document.documentElement.scrollWidth, iw: innerWidth, small }
})()`
for (const p of pages) {
  for (const [theme, w] of RUNS) {
    await b.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: theme }, { name: 'prefers-reduced-motion', value: 'reduce' }] })
    await b.width(w, w === 320 ? 640 : 900)
    await b.go('file://' + p.file, 120)
    const probe = await b.evalJs(PROBE)
    if (probe.overflow) engine.overflow.push(`${p.id} ${theme} ${w}: scrollWidth ${probe.sw} > ${probe.iw}`)
    for (const s of probe.small) engine.small.push(`${p.id} ${w}: ${s}`)
    await b.evalJs(axeSrc + ';0')
    const r = await b.evalJs(`axe.run(document, { runOnly: { type: 'tag', values: ${JSON.stringify(TAGS)} }, resultTypes: ['violations','incomplete'] }).then(r => ({ v: r.violations.map(v => ({ id: v.id, n: v.nodes.length, t: v.nodes.slice(0,3).map(n => n.target.join(' ') + ' :: ' + (n.failureSummary||'').split('\\n').slice(1,2).join(' ')) })), i: r.incomplete.map(v => ({ id: v.id, n: v.nodes.length, t: v.nodes.slice(0,2).map(n => n.target.join(' ') + ' :: ' + ((n.any[0]||{}).message||'')) })), c: r.passes.concat(r.violations).some(v => v.id === 'color-contrast') }))`)
    engine.runs++
    if (r.c) engine.contrastChecked++
    for (const v of r.v) { engine.violations++; engine.findings.push(`  VIOLATION ${p.id} ${theme} ${w}: ${v.id} (${v.n}) ${v.t.join(' | ')}`) }
    for (const v of r.i) {
      engine.incomplete[v.id] = engine.incomplete[v.id] || { pages: new Set(), sample: v.t[0] }
      engine.incomplete[v.id].pages.add(p.id)
    }
    if (theme === 'dark' || w === 320) {
      if (/^M-/.test(p.id) || theme === 'dark') await b.shot(path.join(SHOTS, `${p.id}.${theme}.${w}.png`))
    }
    // the keyboard: from the top of the page, Tab through every stop; each stop must show the ring and be in view
    if (theme === 'dark' && w === 320 && /^M-/.test(p.id)) {
      await b.go('file://' + p.file + '?kbd', 80)
      await b.evalJs('document.activeElement && document.activeElement.blur(); window.getSelection().collapse(document.body, 0); window.scrollTo(0,0); 0')
      const stops = []
      for (let k = 0; k < 60; k++) {
        await b.key('Tab')
        const s = await b.evalJs(`(() => { const e = document.activeElement; if (!e || e === document.body) return null
          if (e.__kbdSeen) return { wrap: true }; e.__kbdSeen = true
          const r = e.getBoundingClientRect(); const cs = getComputedStyle(e)
          const cx = Math.min(Math.max(r.left + r.width / 2, 1), innerWidth - 1), cy = Math.min(Math.max(r.top + Math.min(r.height, 40) / 2, 1), innerHeight - 1)
          const at = document.elementFromPoint(cx, cy)
          return { d: e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + ' "' + (e.textContent || e.value || e.name || '').trim().replace(/\\s+/g, ' ').slice(0, 44) + '"',
            ring: cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 2, inView: r.bottom > 0 && r.top < innerHeight,
            covered: !!(at && at !== e && !e.contains(at) && !at.contains(e)), proto: !!e.closest('.proto'), h: Math.round(r.height), w: Math.round(r.width) } })()`)
        if (!s || s.wrap) break
        stops.push(s)
        if (!s.ring) engine.ring.push(`${p.id}: no 2px ring on ${s.d}`)
        if (!s.inView || s.covered) engine.obscured.push(`${p.id}: ${s.d} ${s.inView ? 'covered' : 'not scrolled into view'}`)
      }
      tabOrders[p.id] = stops.filter((s) => !s.proto).map((s) => s.d)
    }
  }
}
log(`   engine runs ${engine.runs} (${pages.length} pages × dark 1280/640/320 + light 1280/320) · color-contrast evaluated in ${engine.contrastChecked} runs`)
for (const f of engine.findings) log(f)
log(`   violations ${engine.violations}`)
log(`   incomplete (axe could not decide): ${Object.keys(engine.incomplete).length ? Object.entries(engine.incomplete).map(([k, v]) => `${k} on ${v.pages.size} pages (e.g. ${v.sample})`).join('; ') : 'none'}`)
log(`   sideways overflow: ${engine.overflow.length ? engine.overflow.join('; ') : 'none, at any width, in either theme'}`)
log(`   controls under 24 x 24 CSS px outside a sentence: ${engine.small.length ? [...new Set(engine.small)].join('; ') : 'none'}`)
log(`   focus stops without the 2px ink ring: ${engine.ring.length ? engine.ring.join('; ') : 'none'}`)
log(`   focus stops covered or out of view: ${engine.obscured.length ? engine.obscured.join('; ') : 'none'}`)
fs.writeFileSync(path.join(HERE, 'tab-orders.json'), JSON.stringify(tabOrders, null, 1))
const firstStops = Object.entries(tabOrders).map(([id, s]) => [id, s[0] || '(none)'])
const notFirst = firstStops.filter(([, s]) => !/tel|911|campus safety/.test(s) && !/^a "911"/.test(s))
log(`   first Tab stop on every state page: ${notFirst.length ? 'NOT a number on ' + notFirst.map(([i, s]) => i + ' ' + s).join('; ') : 'the first number of the standing line (911), on all ' + firstStops.length}`)

// ── 3. the acts, by keyboard alone ───────────────────────────────────────
log('')
log('3. THE ACTS, BY KEYBOARD ALONE (engine, dark, 320 px)')
const url = (id) => 'file://' + path.join(ROOT, 'pages', id + '.html')
async function tabTo(pred, max = 50) {
  for (let k = 0; k < max; k++) {
    await b.key('Tab')
    const ok = await b.evalJs(`(() => { const e = document.activeElement; return !!e && (${pred})(e) })()`)
    if (ok) return true
  }
  return false
}
const here = async () => b.evalJs(`(() => { const e = document.activeElement; return { page: location.pathname.split('/').pop(), focus: e ? e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + ' "' + (e.textContent || '').trim().replace(/\\s+/g, ' ').slice(0, 50) + '"' : 'none', title: document.title } })()`)
await b.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] })
await b.width(320, 640)
const acts = [
  ['W1 report: type words, Tab to "Send report", Enter', 'M-03.b', async () => { await tabTo("e => e.id === 'content'"); await b.type('The west entrance door will not open.'); await tabTo("e => e.getAttribute('data-w') === 'B-RP-SEND'"); await b.key('Enter') }, 'M-03.f.html'],
  ['W1 report with no words: Enter on "Send report" says so, keeps the page', 'M-03.b', async () => { await tabTo("e => e.getAttribute('data-w') === 'B-RP-SEND'"); await b.key('Enter') }, 'M-03.b.html',
    "document.activeElement.id === 'content' && !document.getElementById('content-empty').hidden && document.getElementById('content').getAttribute('aria-describedby').includes('content-empty')"],
  ['W1 received: focus rests on the result; Tab reaches her link', 'M-04.a', async () => { await tabTo("e => e.hasAttribute('data-receipt-link')") }, 'M-04.a.html', "document.activeElement.hasAttribute('data-receipt-link')"],
  ['W1 her link, Enter: her receipt page', 'M-04.a', async () => { await tabTo("e => e.hasAttribute('data-receipt-link')"); await b.key('Enter') }, 'M-11.a.html'],
  ['M-07 contest on the report page: type, Tab, Enter', 'M-04.a', async () => { await tabTo("e => e.id === 'why'"); await b.type('The door still does not open.'); await tabTo("e => e.getAttribute('data-w') === 'D-CT-BUTTON'"); await b.key('Enter') }, 'M-07.b.html', "document.activeElement.getAttribute('aria-disabled') === 'true'"],
  ['W2 "Is this an emergency?" from the standing line', 'M-03.b', async () => { await tabTo("e => e.getAttribute('data-w') === 'P-SAFE-WEB-LINK'"); await b.key('Enter') }, 'M-08.a.html'],
  ['W2 back from the emergency page', 'M-08.a', async () => { await tabTo("e => e.getAttribute('data-w') === 'P-EH-BACK'"); await b.key('Enter') }, 'M-03.b.html'],
  ['W2 emergency answer: focus rests on its heading', 'M-06.a', async () => {}, 'M-06.a.html', "document.activeElement.getAttribute('data-w') === 'P-DF-H'"],
  ['W2 try recording the guidance again', 'M-06.c', async () => { await tabTo("e => e.getAttribute('data-w') === 'S-325-25'"); await b.key('Enter') }, 'M-06.d.html', "document.activeElement.getAttribute('data-w') === 'S-325-25' && document.activeElement.getAttribute('aria-disabled') === 'true'"],
  ['W4 contest from her receipt page: type, Tab, Enter; focus on her new entry', 'M-13.a', async () => { await tabTo("e => e.id === 'why'"); await b.type('Nobody came and it is still broken.'); await tabTo("e => e.getAttribute('data-w') === 'D-CT-BUTTON'"); await b.key('Enter') }, 'M-13.b.html', "document.activeElement.tagName === 'LI'"],
  ['W5 follow-up question: Tab to "No", Enter', 'M-20.a', async () => { await tabTo("e => e.getAttribute('data-w') === 'S-RB-A-NO'"); await b.key('Enter') }, 'M-20.c.html', "document.activeElement.getAttribute('data-w') === 'S-RB-THANKS'"],
  ['W5 follow-up question: Space on "I can\'t tell from here"', 'M-20.a', async () => { await tabTo("e => e.getAttribute('data-w') === 'S-RB-A-UNSURE'"); await b.key(' ') }, 'M-20.e.html'],
  ['W7 code door: type her contact, Enter', 'M-24.a', async () => { await tabTo("e => e.id === 'contact'"); await b.type('loop-nadia@example.edu'); await b.key('Enter') }, 'M-24.b.html', "document.activeElement.getAttribute('data-w') === 'S-325-05'"],
  ['W7 code door: type the code, Enter', 'M-24.b', async () => { await tabTo("e => e.id === 'code'"); await b.type('480215'); await b.key('Enter') }, 'M-24.f.html'],
  ['W7 signed in: "See your record"', 'M-24.f', async () => { await tabTo("e => e.getAttribute('data-w') === 'S-325-15'"); await b.key('Enter') }, 'M-25.a.html'],
  ['W7 her record: "Sign out"', 'M-25.a', async () => { await tabTo("e => e.getAttribute('data-w') === 'S-325-16'"); await b.key('Enter') }, 'M-24.h.html'],
  ['W7 wrong code: focus on the code field, its error read with it', 'M-24.d', async () => {}, 'M-24.d.html', "document.activeElement.id === 'code' && document.activeElement.getAttribute('aria-describedby') === 'code-err'"],
  ['W8 the standing question\'s link on the report page', 'M-26.a', async () => { await tabTo("e => e.getAttribute('data-his') === 'H-22'"); await b.key('Enter') }, 'M-24.a.html'],
  ['W10 stop routine email', 'M-23.a', async () => { await tabTo("e => e.getAttribute('data-w') === 'P-OPT-TITLE' && e.tagName === 'BUTTON'"); await b.key('Enter') }, 'M-23.b.html', "document.activeElement.getAttribute('data-w') === 'P-OPT-TITLE-DONE'"],
  ['W9 a link that opens nothing: "make a new report"', 'M-15.a', async () => { await tabTo("e => e.textContent.trim() === 'make a new report'"); await b.key('Enter') }, 'M-03.b.html'],
  ['M-28 the route to a named human, from any page', 'M-11.d', async () => { await tabTo("e => e.getAttribute('data-his') === 'H-29'"); await b.key('Enter') }, 'M-28.b.html'],
]
let actFails = 0
for (const [name, start, run, want, cond] of acts) {
  await b.go(url(start) + '?walk', 150)
  await b.evalJs('window.scrollTo(0,0); 0')
  if (!cond || !/focus rests|focus on/.test(name)) await b.evalJs('document.activeElement && document.activeElement.blur(); window.getSelection().collapse(document.body, 0); 0')
  await run()
  await new Promise((r) => setTimeout(r, 450))
  const h = await here()
  const okPage = h.page === want
  const okCond = cond ? await b.evalJs(`(() => { try { return !!(${cond}) } catch (e) { return false } })()`) : true
  if (!okPage || !okCond) actFails++
  log(`   ${okPage && okCond ? 'OK  ' : 'FAIL'} ${name}: ${start} → ${h.page} · focus ${h.focus}${okCond ? '' : ' · condition not met'}`)
}
await b.close()

log('')
log('SUMMARY')
log(`   states checked: ${pages.filter((p) => /^M-/.test(p.id)).length} of 158 (plus the board and the list of states)`)
log(`   jsdom + axe: violations ${jsV}; incomplete ${Object.entries(jsInc).map(([k, v]) => `${k} ${v}`).join(', ') || 'none'}`)
log(`   engine + axe: ${engine.runs} runs; violations ${engine.violations}; incomplete ${Object.entries(engine.incomplete).map(([k, v]) => `${k} on ${v.pages.size} pages`).join(', ') || 'none'}`)
log(`   overflow at 320: ${engine.overflow.length}; unringed focus stops: ${engine.ring.length}; covered focus stops: ${engine.obscured.length}; small controls: ${new Set(engine.small).size}; keyboard acts failed: ${actFails} of ${acts.length}`)
log('   NOT SHOWN: one headless process is not how a member\'s browser runs; WebKit (what an iPhone runs) was not checked; no screen reader was run; 200% text zoom and user text spacing were not measured.')
