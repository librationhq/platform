// engine-frames.mjs — every frame of one variant in Chrome Headless Shell 159 (one process):
// widths 1280, 640, 320 in the dark scheme (axe WCAG 2.0/2.1/2.2 A+AA in the engine, own contrast, overflow,
// target sizes, a Tab walk with ring/cover checks, a screenshot), then 1280 light (axe + contrast), then
// 320 with WCAG 1.4.12 text spacing forced (overflow and clipping only).
// RUN: node engine-frames.mjs <1|2|3> [limit]
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { startEngine } from './cdp.mjs'
const HERE = path.dirname(fileURLToPath(import.meta.url))
const V = process.argv[2]; const LIMIT = +process.argv[3] || 1e9
const VDIR = path.join(HERE, '..', `variant-${V}`)
const AXE = fs.readFileSync('[home]', 'utf8')
const MEASURE = fs.readFileSync(path.join(HERE, 'measure.js'), 'utf8')
const frames = JSON.parse(fs.readFileSync(path.join(HERE, 'logs', `jsdom-v${V}.json`), 'utf8')).map((r) => ({ file: r.file, inv: r.inv })).slice(0, LIMIT)
const OUT = path.join(HERE, 'logs', `engine-v${V}.jsonl`)
fs.writeFileSync(OUT, '')
const SHOTS = path.join(HERE, 'shots', `v${V}`); fs.mkdirSync(SHOTS, { recursive: true })
const TAGS = "['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']"
const e = await startEngine('v' + V)
const t0 = Date.now()
const sel = (inv) => `section[data-inv="${inv}"]`
async function setWidth(w) { await e.send('Emulation.setDeviceMetricsOverride', { width: w, height: 900, deviceScaleFactor: 1, mobile: false }) }
async function scheme(s) { await e.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: s }] }) }
async function inject() { await e.evalJs(AXE + ';' + MEASURE + ';0') }
async function axeRun(inv) {
  const ctx = V === '2' ? `{ include: [['${sel(inv)}']] }` : 'document'
  return e.evalJs(`axe.run(${ctx}, { runOnly: { type: 'tag', values: ${TAGS} }, resultTypes: ['violations','incomplete'] }).then(r => ({ v: r.violations.map(x => ({ id: x.id, n: x.nodes.length, t: x.nodes.slice(0,3).map(n => n.target.join(' ')), s: (x.nodes[0]||{}).failureSummary })), i: r.incomplete.map(x => ({ id: x.id, n: x.nodes.length })) }))`)
}
async function tabWalk(inv) {
  // start from just before the frame (V2) or the top of the page (V1, V3)
  await e.evalJs(`(() => { document.activeElement && document.activeElement.blur && document.activeElement.blur(); document.querySelectorAll('#__start').forEach(x => x.remove()); const s = document.createElement('span'); s.tabIndex = -1; s.id = '__start'; const host = ${V === '2' ? `document.querySelector('${sel(inv)}')` : 'document.body'}; host.insertBefore(s, host.firstChild); s.focus(); return 1 })()`)
  const stops = []; const seen = new Set()
  for (let i = 0; i < 140; i++) {
    await e.key('Tab')
    const f = await e.evalJs(`__judge.focusInfo(document.querySelector('${sel(inv)}'))`)
    if (f.body) break
    const k = f.el + '|' + f.name
    if (seen.has(k) && stops.length > 2) break
    seen.add(k)
    if (V === '2' && !f.inRoot) break
    stops.push(f)
  }
  return stops
}
async function shot(inv, file) {
  const clip = await e.evalJs(`(() => { const s = document.querySelector('${sel(inv)}'); const b = ${V === '1' ? "s.closest('article.framebox') || s" : V === '2' ? 's' : 'document.documentElement'}; window.scrollTo(0,0); const r = b.getBoundingClientRect(); return { x: 0, y: Math.max(0, r.top + scrollY), width: innerWidth, height: Math.min(Math.max(r.height, 200), 7000), scale: 1 } })()`)
  const r = await e.send('Page.captureScreenshot', { format: 'jpeg', quality: 38, clip, captureBeyondViewport: true })
  if (r.result?.data) fs.writeFileSync(file, Buffer.from(r.result.data, 'base64'))
}
const V2PAGES = new Map()
let NAVN = 0
async function open(fr, width) {
  if (V === '1') {
    const id = fr.inv.replace('/', '--')
    await e.nav(`file://${VDIR}/${fr.file}?n=${++NAVN}#${id}`, 250)
    const ok = await e.evalJs(`!!document.querySelector('.framebox:target ${sel(fr.inv)}')`)
    if (!ok) {
      const real = await e.evalJs(`(document.querySelector('${sel(fr.inv)}').closest('article.framebox')||{}).id || ''`)
      await e.nav(`file://${VDIR}/${fr.file}?n=${++NAVN}#${real}`, 250)
    }
    await inject()
  } else if (V === '2') {
    const k = fr.file + '@' + width
    if (V2PAGES.get('cur') !== k) { await e.nav(`file://${VDIR}/${fr.file}`, 400); await inject(); V2PAGES.set('cur', k) }
    await e.evalJs(`document.querySelector('${sel(fr.inv)}').scrollIntoView(); 0`)
  } else {
    await e.nav(`file://${VDIR}/${fr.file}`, 200)
    await inject()
  }
  return e.evalJs(`(() => { const a = document.activeElement; return a && a !== document.body ? (a.id || a.tagName) : null })()`)
}
const rootExpr = (inv) => `document.querySelector('${sel(inv)}')`
let n = 0
for (const width of [1280, 640, 320]) {
  await scheme('dark'); await setWidth(width); V2PAGES.clear()
  for (const fr of frames) {
    const rec = { inv: fr.inv, file: fr.file, width, scheme: 'dark' }
    try {
      rec.focusOnOpen = await open(fr, width)
      rec.axe = await axeRun(fr.inv)
      rec.contrast = await e.evalJs(`__judge.contrast(${rootExpr(fr.inv)})`)
      if (width === 1280) rec.nonText = await e.evalJs(`__judge.nonText(${rootExpr(fr.inv)})`)
      rec.overflow = await e.evalJs(`__judge.overflow(${rootExpr(fr.inv)})`)
      rec.targets = await e.evalJs(`__judge.targets(${rootExpr(fr.inv)})`)
      rec.tab = await tabWalk(fr.inv)
      await shot(fr.inv, path.join(SHOTS, `${fr.inv.replace('/', '--')}--dark-${width}.jpg`))
      if (V === '2') await e.evalJs(`document.getElementById('__start')?.remove(); 0`)
    } catch (err) { rec.error = String(err).slice(0, 300); V2PAGES.clear() }
    fs.appendFileSync(OUT, JSON.stringify(rec) + '\n'); n++
  }
  console.log(`v${V} width ${width} done, ${n} runs, ${Math.round((Date.now() - t0) / 1000)}s`)
}
// light, 1280: axe and contrast
await scheme('light'); await setWidth(1280); V2PAGES.clear()
for (const fr of frames) {
  const rec = { inv: fr.inv, file: fr.file, width: 1280, scheme: 'light' }
  try { await open(fr, 'L1280'); rec.axe = await axeRun(fr.inv); rec.contrast = await e.evalJs(`__judge.contrast(${rootExpr(fr.inv)})`); rec.nonText = await e.evalJs(`__judge.nonText(${rootExpr(fr.inv)})`) } catch (err) { rec.error = String(err).slice(0, 300); V2PAGES.clear() }
  fs.appendFileSync(OUT, JSON.stringify(rec) + '\n'); n++
}
console.log(`v${V} light done, ${n} runs, ${Math.round((Date.now() - t0) / 1000)}s`)
// 320 with text spacing forced (1.4.12)
await scheme('dark'); await setWidth(320); V2PAGES.clear()
const SPACING = `(() => { const s = document.createElement('style'); s.id='__sp'; s.textContent = '* { line-height: 1.5 !important; letter-spacing: .12em !important; word-spacing: .16em !important } p { margin-bottom: 2em !important }'; document.head.appendChild(s); return 1 })()`
for (const fr of frames) {
  const rec = { inv: fr.inv, file: fr.file, width: 320, scheme: 'dark', spacing: true }
  try {
    await open(fr, 'S320'); await e.evalJs(SPACING); await e.sleep(60)
    rec.overflow = await e.evalJs(`__judge.overflow(${rootExpr(fr.inv)})`)
    await e.evalJs(`document.getElementById('__sp')?.remove(); 0`)
  } catch (err) { rec.error = String(err).slice(0, 300); V2PAGES.clear() }
  fs.appendFileSync(OUT, JSON.stringify(rec) + '\n'); n++
}
console.log(`v${V} spacing done, ${n} runs, ${Math.round((Date.now() - t0) / 1000)}s`)
e.close()
