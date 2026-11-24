// THE REAL-ENGINE CHECK for variant 1. Extended from scratchpad/tools/browser-drive-proof.mjs.
// One Chrome Headless Shell process (single-process mode, as this sandbox allows), driven over its
// local DevTools port with Node's own fetch and WebSocket. For every page in pages/:
//   at 1280, 640 and 320 CSS px, dark theme: overflow, axe-core (WCAG 2.0/2.1/2.2 A and AA, contrast
//   included), the whole Tab path (order, focus ring, focus not hidden), target sizes, a full-page
//   screenshot; and at 320 px in the light theme, axe again and a screenshot.
// Usage: node browser-check.mjs <shell> <variant dir> <axe.min.js> [page-id-filter]
// Writes <variant>/tools/browser-results.json and prints a summary. Ends the engine it starts.
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, writeFileSync, readdirSync, rmSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
import { join } from 'node:path'

import { resolve } from 'node:path'
const [, , shell, variantArg, axePath, filter] = process.argv
const variant = resolve(variantArg)
const pagesDir = join(variant, 'pages')
const shots = join(variant, 'shots')
mkdirSync(shots, { recursive: true })
const profile = `${process.env.TMPDIR}/v1drv${process.pid}`
mkdirSync(profile, { recursive: true })
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote',
  '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--hide-scrollbars', 'about:blank'],
{ env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let err = ''; child.stderr.on('data', (d) => { err += d })
const end = (code) => { try { ws && ws.close() } catch {} child.kill(); try { rmSync(profile, { recursive: true, force: true }) } catch {} process.exit(code) }
let port
for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
if (!port) { console.log('NO DEBUG PORT', err.slice(0, 600)); end(2) }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
var ws = new WebSocket(targets.find((t) => t.type === 'page').webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const waiters = new Map(); const events = []
ws.onmessage = (m) => {
  const d = JSON.parse(m.data)
  if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } else if (d.method) events.push(d.method)
}
const send = (method, params = {}) => new Promise((res) => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const evalJs = async (expr) => {
  const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })
  if (r.result?.exceptionDetails) throw new Error(JSON.stringify(r.result.exceptionDetails).slice(0, 400))
  return r.result?.result?.value
}
const axeSrc = readFileSync(axePath, 'utf8')
await send('Page.enable'); await send('Runtime.enable')
const version = (await send('Browser.getVersion')).result

async function load(url) {
  events.length = 0
  await send('Page.navigate', { url })
  for (let i = 0; i < 100; i++) { if (events.includes('Page.loadEventFired')) break; await sleep(20) }
  await sleep(60)
}
async function setWidth(width) {
  await send('Emulation.setDeviceMetricsOverride', { width, height: width < 500 ? 640 : 800, deviceScaleFactor: 1, mobile: width < 500 })
}
async function setTheme(theme) {
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: theme }] })
}
async function axe() {
  const has = await evalJs('typeof axe')
  if (has !== 'object') await evalJs(axeSrc + '; 0')
  return evalJs(`axe.run(document, { runOnly: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'], resultTypes: ['violations','incomplete'] }).then(r => ({
    violations: r.violations.map(v => ({ id: v.id, n: v.nodes.length, targets: v.nodes.slice(0,3).map(x => x.target.join(' ')), summary: (v.nodes[0]||{}).failureSummary })),
    incomplete: r.incomplete.map(v => ({ id: v.id, n: v.nodes.length, why: v.nodes.slice(0,2).map(x => (x.any[0]||x.all[0]||{}).message) })),
    contrastRan: r.violations.concat(r.incomplete).some(v => v.id==='color-contrast') || true }))`)
}
const PROBE = `(() => {
  const e = document.activeElement
  if (!e || e === document.body) return null
  const r = e.getBoundingClientRect(); const cs = getComputedStyle(e)
  const cx = r.left + r.width / 2, cy = r.top + r.height / 2
  const hit = document.elementFromPoint(Math.max(0, Math.min(innerWidth - 1, cx)), Math.max(0, Math.min(innerHeight - 1, cy)))
  const sentence = e.tagName === 'A' && e.parentElement && e.parentElement.textContent.replace(/\\s+/g,'').length > e.textContent.replace(/\\s+/g,'').length + 2
  const all = [...document.querySelectorAll('a[href],button:not([disabled]),input:not([type=hidden]):not([disabled]),textarea:not([disabled]),select,[tabindex]:not([tabindex="-1"])')]
  return { tag: e.tagName.toLowerCase(), text: (e.getAttribute('aria-label') || e.textContent || e.id || '').replace(/\\s+/g,' ').trim().slice(0, 48),
    domIndex: all.indexOf(e), w: Math.round(r.width), h: Math.round(r.height),
    outline: cs.outlineStyle + ' ' + cs.outlineWidth, offset: cs.outlineOffset, fv: e.matches(':focus-visible'),
    inView: r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth,
    obscured: !(hit && (hit === e || e.contains(hit) || hit.contains(e) || (hit.closest && hit.closest('label') && hit.closest('label').htmlFor === e.id))),
    inSentence: sentence }
})()`
async function tabWalk() {
  await evalJs('document.activeElement && document.activeElement.blur(); window.scrollTo(0,0); 0')
  const path = []
  for (let i = 0; i < 80; i++) {
    await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 })
    await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9 })
    const p = await evalJs(PROBE)
    if (!p) break
    if (path.length && p.domIndex === path[0].domIndex && p.text === path[0].text) break
    path.push(p)
  }
  return path
}

const files = readdirSync(pagesDir).filter((f) => f.endsWith('.html') && (!filter || f.startsWith(filter))).sort()
const results = { engine: version.product, userAgent: version.userAgent, axe: null, when: new Date().toISOString(), pages: {} }
for (const f of files) {
  const pid = f.replace(/\.html$/, '')
  const url = 'file://' + join(pagesDir, f)
  const rec = { widths: {} }
  await setTheme('dark')
  for (const width of [1280, 640, 320]) {
    await setWidth(width); await load(url)
    const geo = await evalJs(`({ title: document.title, innerWidth, scrollWidth: document.documentElement.scrollWidth,
      overflowX: document.documentElement.scrollWidth > innerWidth,
      firstText: (document.body.innerText || '').trim().split('\\n')[0].slice(0, 80),
      targets: [...document.querySelectorAll('a[href],button,input:not([type=hidden]),textarea')].map(e => { const r = e.getBoundingClientRect();
        const inS = e.tagName==='A' && e.parentElement && e.parentElement.textContent.replace(/\\s+/g,'').length > e.textContent.replace(/\\s+/g,'').length + 2;
        return { t: (e.textContent||e.id||'').trim().slice(0,30), w: Math.round(r.width), h: Math.round(r.height), inS } }).filter(x => !x.inS && (x.w < 24 || x.h < 24)),
      clipped: [...document.querySelectorAll('main *, header *')].filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && (r.right > innerWidth + 1 || r.left < -1) }).slice(0,5).map(e => e.tagName + '.' + e.className + ':' + Math.round(e.getBoundingClientRect().right)) })`)
    const a = await axe()
    if (!results.axe) results.axe = await evalJs('axe.version')
    const path = await tabWalk()
    const shot = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true })
    writeFileSync(join(shots, `${pid}@${width}.png`), Buffer.from(shot.result.data, 'base64'))
    const orderOk = path.every((p, i) => i === 0 || p.domIndex > path[i - 1].domIndex)
    rec.widths[width] = {
      ...geo, axeViolations: a.violations, axeIncomplete: a.incomplete,
      tab: path.map((p) => `${p.tag}:${p.text}`), tabCount: path.length, orderFollowsDom: orderOk,
      ringMissing: path.filter((p) => !(p.outline.startsWith('solid') && parseFloat(p.outline.split(' ')[1]) >= 2)).map((p) => p.text),
      focusHidden: path.filter((p) => !p.inView || p.obscured).map((p) => p.text),
      smallFocusTargets: path.filter((p) => !p.inSentence && (p.w < 24 || p.h < 24)).map((p) => `${p.text} ${p.w}x${p.h}`),
    }
  }
  await setTheme('light'); await setWidth(320); await load(url)
  const al = await axe()
  const shotL = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true })
  writeFileSync(join(shots, `${pid}@320-light.png`), Buffer.from(shotL.result.data, 'base64'))
  rec.light320 = { axeViolations: al.violations, axeIncomplete: al.incomplete }
  results.pages[pid] = rec
  const bad = [1280, 640, 320].flatMap((w) => { const r = rec.widths[w]; return [
    ...r.axeViolations.map((v) => `${w}:axe:${v.id}`), r.overflowX ? `${w}:overflow` : null, r.orderFollowsDom ? null : `${w}:tab-order`,
    ...r.ringMissing.map((t) => `${w}:no-ring:${t}`), ...r.focusHidden.map((t) => `${w}:focus-hidden:${t}`), ...r.smallFocusTargets.map((t) => `${w}:small:${t}`),
    ...r.targets.map((t) => `${w}:small-target:${t.t}:${t.w}x${t.h}`)].filter(Boolean) }).concat(rec.light320.axeViolations.map((v) => `light320:axe:${v.id}`))
  rec.problems = bad
  process.stdout.write(`${pid.padEnd(16)} tabs@320=${rec.widths[320].tabCount} ${bad.length ? 'PROBLEMS ' + bad.join(' | ') : 'clean'}\n`)
}
writeFileSync(join(variant, 'tools', filter ? `browser-results-${filter}.json` : 'browser-results.json'), JSON.stringify(results, null, 1))
const all = Object.values(results.pages)
const n = (fn) => all.reduce((k, r) => k + fn(r), 0)
console.log(`\nENGINE ${results.engine} · axe-core ${results.axe} · ${files.length} pages × (1280, 640, 320 dark + 320 light)`)
console.log(`axe violations: ${n((r) => [1280, 640, 320].reduce((k, w) => k + r.widths[w].axeViolations.length, 0) + r.light320.axeViolations.length)}`)
console.log(`pages with horizontal overflow at 320: ${all.filter((r) => r.widths[320].overflowX).length}`)
console.log(`tab paths out of DOM order: ${n((r) => [1280, 640, 320].filter((w) => !r.widths[w].orderFollowsDom).length)}`)
console.log(`focused controls without the 2px ring: ${n((r) => [1280, 640, 320].reduce((k, w) => k + r.widths[w].ringMissing.length, 0))}`)
console.log(`focused controls hidden or covered: ${n((r) => [1280, 640, 320].reduce((k, w) => k + r.widths[w].focusHidden.length, 0))}`)
console.log(`controls under 24x24 (not a link inside a sentence): ${n((r) => [1280, 640, 320].reduce((k, w) => k + r.widths[w].targets.length, 0))}`)
const inc = {}; for (const r of all) for (const w of [1280, 640, 320]) for (const i of r.widths[w].axeIncomplete) inc[i.id] = (inc[i.id] || 0) + 1
for (const i of all.flatMap((r) => r.light320.axeIncomplete)) inc[i.id + ' (light)'] = (inc[i.id + ' (light)'] || 0) + 1
console.log(`axe incomplete (page-width runs): ${JSON.stringify(inc)}`)
end(0)
