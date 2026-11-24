// Judge (access lens) engine run. Extended from scratchpad/tools/browser-drive-proof.mjs.
// One Chrome Headless Shell process (single-process, as this sandbox allows), driven over DevTools.
// Usage: node engine.mjs <shell> <axe.min.js> <variant folder> <out folder> <shots folder> [page filter regex]
// For every page of the variant (pages/*.html, index.html, states.html):
//   dark 1280 / 640 / 320 and light 1280 / 320: axe (wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa), overflow,
//   control sizes, a viewport screenshot;
//   dark 320: the keyboard walk from the top (click at the page's top-left corner, then Tab), with ring,
//   on-screen and covered checks at each stop, then Shift+Tab back; where focus rests on load;
//   the accessibility tree read in order (what a screen reader meets); headings, landmarks, live regions,
//   fields; text with scripts off against text with scripts on; WCAG 1.4.12 text spacing at 320.
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, writeFileSync, readdirSync } from 'node:fs'
import { join, basename, resolve } from 'node:path'
import { setTimeout as sleep } from 'node:timers/promises'

const [, , shell, variantDir] = process.argv
const outDir=process.env.TMPDIR+'/jl', shotsDir=process.env.TMPDIR+'/jl', axePath=null
mkdirSync(outDir, { recursive: true }); mkdirSync(shotsDir, { recursive: true }); mkdirSync(join(outDir, 'ax'), { recursive: true })
const profile = `${process.env.TMPDIR}/judgeacc${process.pid}`
mkdirSync(profile, { recursive: true })
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--hide-scrollbars', 'about:blank'],
  { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let err = ''; child.stderr.on('data', d => { err += d })
let port
for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
if (!port) { console.log('NO DEBUG PORT', err.slice(0, 600)); child.kill(); process.exit(2) }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const waiters = new Map(); const evWaiters = []
ws.onmessage = m => {
  const d = JSON.parse(m.data)
  if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) }
  else if (d.method) { for (let i = evWaiters.length - 1; i >= 0; i--) if (evWaiters[i].method === d.method) { evWaiters[i].res(d); evWaiters.splice(i, 1) } }
}
const send = (method, params = {}) => new Promise(res => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const waitEvent = (method, ms = 8000) => new Promise(res => { const w = { method, res }; evWaiters.push(w); setTimeout(() => { const k = evWaiters.indexOf(w); if (k >= 0) { evWaiters.splice(k, 1); res(null) } }, ms) })
const evalJs = async expr => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) return { __error: r.result.exceptionDetails.exception?.description?.slice(0, 300) }; return r.result?.result?.value }
await send('Page.enable')
await send('Accessibility.enable')

async function load(url, { width, scheme, scripts = true }) {
  await send('Emulation.setDeviceMetricsOverride', { width, height: width <= 400 ? 720 : 900, deviceScaleFactor: 1, mobile: width < 500 })
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: 'no-preference' }] })
  await send('Emulation.setScriptExecutionDisabled', { value: !scripts })
  const ev = waitEvent('Page.loadEventFired')
  await send('Page.navigate', { url })
  await ev
  await sleep(420) // the sealed 260 ms materialise has ended
}
const key = async (shift = false) => {
  const mod = shift ? 8 : 0
  await send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, modifiers: mod })
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, modifiers: mod })
}
const click = async (x, y) => {
  await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 })
  await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 })
}


const pages = ['M-04.a','M-06.a','M-11.h','M-12.i','M-13.a','M-19.a','M-20.a','M-24.b','M-25.a','M-14.a','M-08.a']
const out = {}
for (const v of [1,2,3]) for (const p of pages) {
  const url = 'file://' + resolve(variantDir, '..', 'variant-' + v, 'pages', p + '.html')
  await load(url, { width: 320, scheme: 'dark' })
  out['V'+v+' '+p] = await evalJs(`(() => { for (const e of document.querySelectorAll('.reg,[data-register],.proto,.proto-alt,nav[aria-label^=Prototype],aside[aria-label^=Prototype]')) e.style.display='none'
    const H = document.documentElement.scrollHeight
    const q = s => { const e = [...document.querySelectorAll('button,summary,textarea,input,a')].find(x => s.test((x.innerText||x.value||'').trim()) || s.test(x.id||'')); return e ? Math.round(e.getBoundingClientRect().top + scrollY) : null }
    const band = document.querySelector('header'); const hb = band ? Math.round(band.getBoundingClientRect().height) : null
    return { height: H, header: hb, contestBtnY: q(/Say this is wrong|^What is wrong/), yesY: q(/^Yes$/), firstFieldY: (() => { const f = document.querySelector('main textarea, main input:not([type=hidden])'); return f ? Math.round(f.getBoundingClientRect().top + scrollY) : null })() } })()`)
}
for (const [k, x] of Object.entries(out)) console.log(k.padEnd(12), JSON.stringify(x))
ws.close(); child.kill()
