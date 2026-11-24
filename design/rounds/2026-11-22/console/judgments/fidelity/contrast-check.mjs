// contrast-check.mjs <variantDir> <out.json> — own text-contrast computation per frame at 1280, dark and light.
// For each visible text node: its colour against the composited ground (ancestor background colours, and every
// colour stop of an ancestor's gradient). Reports the lowest ratio and every case under its WCAG floor.
import { spawn } from 'node:child_process'; import fs from 'node:fs'; import path from 'node:path'; import { setTimeout as sleep } from 'node:timers/promises'
const SHELL = '[home]'
const [, , VDIR, OUT] = process.argv
const profile = `${process.env.TMPDIR}/ctr${process.pid}`; fs.mkdirSync(profile, { recursive: true })
const child = spawn(SHELL, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: 'ignore' })
let port; for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (fs.existsSync(f)) port = fs.readFileSync(f, 'utf8').split('\n')[0] }
const t = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(t.find(x => x.type === 'page').webSocketDebuggerUrl); await new Promise(r => ws.onopen = r)
let id = 0; const w = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && w.has(d.id)) { w.get(d.id)(d); w.delete(d.id) } }
const send = (method, params = {}) => new Promise(r => { const i = ++id; w.set(i, r); ws.send(JSON.stringify({ id: i, method, params })) })
const ev = async e => { const r = await send('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true }); if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 400)); return r.result?.result?.value }
await send('Page.enable'); await send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false })
const FN = `(sel) => {
  const P = s => { const m = s.match(/rgba?\\(([^)]+)\\)/); if (!m) return null; const p = m[1].split(/[ ,\\/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1] }
  const stops = s => [...s.matchAll(/rgba?\\([^)]+\\)/g)].map(x => P(x[0]))
  const L = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4) }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]) }
  const over = (top, bot) => { const a = top[3]; return [top[0] * a + bot[0] * (1 - a), top[1] * a + bot[1] * (1 - a), top[2] * a + bot[2] * (1 - a), 1] }
  const grounds = (el) => { // list of possible opaque grounds behind el
    const chain = []; for (let e = el; e; e = e.parentElement) chain.push(e)
    let gs = [[255, 255, 255, 1]]
    for (const e of chain.reverse()) { const cs = getComputedStyle(e); const bi = cs.backgroundImage; const bc = P(cs.backgroundColor)
      if (bc && bc[3] > 0) gs = gs.map(g => over(bc, g))
      if (bi && bi !== 'none' && /gradient/.test(bi)) { const st = stops(bi).filter(Boolean); if (st.length) gs = st.flatMap(s => gs.map(g => over(s, g))) }
      if (gs.length > 8) gs = gs.slice(0, 8) }
    return gs }
  const sec = document.querySelector(sel); if (!sec) return null
  const tw = document.createTreeWalker(sec, NodeFilter.SHOW_TEXT); const res = { n: 0, min: 99, minAt: '', fails: [] }
  const seen = new Set()
  for (let n = tw.nextNode(); n; n = tw.nextNode()) { const el = n.parentElement; if (!el || seen.has(el) || !n.textContent.trim()) continue; seen.add(el)
    const cs = getComputedStyle(el); const r = el.getBoundingClientRect(); if (cs.visibility === 'hidden' || cs.display === 'none' || r.width === 0 || el.closest('[hidden],[aria-hidden=true]')) continue
    let op = 1; for (let e = el; e; e = e.parentElement) op *= +getComputedStyle(e).opacity
    const fg = P(cs.color); if (!fg) continue
    const large = parseFloat(cs.fontSize) >= 24 || (parseFloat(cs.fontSize) >= 18.66 && +cs.fontWeight >= 700)
    const floor = large ? 3 : 4.5
    const dis = el.closest('[aria-disabled=true],:disabled')
    for (const g of grounds(el)) { const c = over([fg[0], fg[1], fg[2], fg[3] * op], g); const a = L(c), b = L(g); const ratio = (Math.max(a, b) + .05) / (Math.min(a, b) + .05)
      res.n++; if (ratio < res.min) { res.min = ratio; res.minAt = el.tagName.toLowerCase() + '.' + el.className + ' "' + n.textContent.trim().slice(0, 40) + '"' }
      if (ratio < floor && !dis) res.fails.push({ el: el.tagName.toLowerCase() + '.' + String(el.className).slice(0, 30), text: n.textContent.trim().slice(0, 50), ratio: +ratio.toFixed(2), floor }) } }
  res.min = +res.min.toFixed(2); res.fails = res.fails.slice(0, 6); return res }`
const files = fs.readdirSync(VDIR).filter(f => f.endsWith('.html')).sort()
const out = []
for (const scheme of ['dark', 'light']) {
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }] })
  for (const f of files) {
    await send('Page.navigate', { url: 'file://' + path.join(VDIR, f) }); await sleep(450)
    const frames = await ev(`[...document.querySelectorAll('section[data-inv]')].map(s => ({ inv: s.getAttribute('data-inv'), box: s.closest('.framebox')?.id || null }))`)
    for (const fr of frames) {
      if (fr.box) { await ev(`location.hash = ${JSON.stringify('#' + fr.box)}; 1`); await sleep(40) }
      const r = await ev(`(${FN})(${JSON.stringify(`section[data-inv="${fr.inv}"]`)})`)
      out.push({ scheme, inv: fr.inv, ...r })
    }
  }
}
fs.writeFileSync(OUT, JSON.stringify(out))
const fails = out.filter(r => r.fails?.length)
console.log(JSON.stringify({ runs: out.length, textChecks: out.reduce((a, r) => a + (r.n || 0), 0), min: Math.min(...out.map(r => r.min ?? 99)), minAt: out.reduce((a, r) => (r.min ?? 99) < a.min ? r : a, { min: 99 }), failRuns: fails.length, sample: fails.slice(0, 5) }))
ws.close(); child.kill()
