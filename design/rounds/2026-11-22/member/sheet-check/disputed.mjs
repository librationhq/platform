// The choosing sheet's own engine check: only the states where the judges disagree or where
// the recommendation rests on one measurement. Extended from scratchpad/tools/browser-drive-proof.mjs.
// One Chrome Headless Shell process, single-process mode, pages opened as file://.
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, writeFileSync, rmSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'

const [, , shell, root, axePath, outDir] = process.argv
const STATES = ['M-03.j', 'M-04.a', 'M-06.a', 'M-06.d', 'M-07.b', 'M-07.e', 'M-11.i', 'M-12.i', 'M-19.a', 'M-19.f', 'M-20.a', 'M-24.b', 'M-24.i']
const CONFIGS = [['dark', 1280], ['dark', 640], ['dark', 320], ['light', 320]]
mkdirSync(`${outDir}/shots`, { recursive: true })

const profile = `${process.env.TMPDIR}/sheetchk${process.pid}`
mkdirSync(profile, { recursive: true })
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'],
  { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let err = ''; child.stderr.on('data', d => { err += d })
let port
for (let i = 0; i < 100 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
if (!port) { console.log('NO DEBUG PORT', err.slice(0, 600)); child.kill(); process.exit(2) }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const waiters = new Map()
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } }
const send = (method, params = {}) => new Promise(res => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const evalJs = async expr => (await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true })).result?.result?.value
const key = async (k, shift = false) => {
  const p = { key: k, code: k, windowsVirtualKeyCode: k === 'Tab' ? 9 : 13, modifiers: shift ? 8 : 0 }
  await send('Input.dispatchKeyEvent', { type: 'keyDown', ...p }); await send('Input.dispatchKeyEvent', { type: 'keyUp', ...p })
}
const axeSrc = readFileSync(axePath, 'utf8')
await send('Page.enable')

const describe = `(e => { if (!e || e === document.body) return 'BODY'; const r = e.getBoundingClientRect(); const cs = getComputedStyle(e);
  return { tag: e.tagName.toLowerCase(), text: (e.getAttribute('aria-label') || e.textContent || e.value || '').trim().replace(/\\s+/g, ' ').slice(0, 50),
    ring: cs.outlineStyle !== 'none' && parseFloat(cs.outlineWidth) >= 2, inView: r.bottom > 0 && r.top < innerHeight && r.width > 0 } })`

const results = []
for (const v of [1, 2, 3]) {
  for (const s of STATES) {
    const url = `file://${root}/variant-${v}/pages/${s}.html`
    for (const [scheme, width] of CONFIGS) {
      await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }] })
      await send('Emulation.setDeviceMetricsOverride', { width, height: width === 320 ? 568 : 800, deviceScaleFactor: 1, mobile: width < 500 })
      await send('Page.navigate', { url }); await sleep(900) // past the 260 ms entry motion that fooled axe once
      const row = { v, s, scheme, width }
      row.focusOnLoad = await evalJs(`(${describe})(document.activeElement)`)
      row.overflow = await evalJs(`document.documentElement.scrollWidth > innerWidth`)
      await evalJs(axeSrc + '; 0')
      row.axe = await evalJs(`axe.run(document, { runOnly: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] }).then(r => ({ violations: r.violations.map(x => x.id + ':' + x.nodes.length), incomplete: r.incomplete.length, contrastJudged: r.passes.concat(r.violations).some(x => x.id === 'color-contrast') }))`)
      if (scheme === 'dark' && width === 320) {
        // the acts in flight: can a second press send again?
        row.formButtons = await evalJs(`[...document.querySelectorAll('main form button')].map(b => ({ text: b.textContent.trim().slice(0, 30), type: b.type, disabled: b.disabled, ariaDisabled: b.getAttribute('aria-disabled') }))`)
        row.fields = await evalJs(`[...document.querySelectorAll('main textarea')].map(t => ({ id: t.id, readOnly: t.readOnly, invalid: t.getAttribute('aria-invalid'), valueLen: t.value.length }))`)
        // the member's own first screen: register notes and prototype strips hidden
        await evalJs(`document.querySelectorAll('[data-register], .proto, .what').forEach(e => e.style.display = 'none'); 0`)
        await sleep(150)
        row.y = await evalJs(`(() => { const y = q => { const e = document.querySelector(q); return e ? Math.round(e.getBoundingClientRect().top + scrollY) : null };
          return { validity: y('[data-w="P-NP-IS-VALID"], [data-w="P-NP-WAS-RECORDED"]'), keepLink: y('main [data-w="B-RP-LINK"]'), contestField: y('main textarea'), contestFold: y('main details summary'),
            thirdAnswer: (() => { const b = [...document.querySelectorAll('main button')].find(b => /can.t tell/i.test(b.textContent)); return b ? Math.round(b.getBoundingClientRect().top + scrollY) : null })(),
            pageHeight: document.documentElement.scrollHeight } })()`)
        const shot = await send('Page.captureScreenshot', { format: 'png' })
        writeFileSync(`${outDir}/shots/v${v}-${s}@320x568-clean.png`, Buffer.from(shot.result.data, 'base64'))
        // the keyboard walk from the top of the page
        await send('Page.navigate', { url }); await sleep(700)
        await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: 1, y: 1, button: 'left', clickCount: 1 })
        await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: 1, y: 1, button: 'left', clickCount: 1 })
        const stops = []
        for (let i = 0; i < 40; i++) {
          await key('Tab')
          const d = await evalJs(`(${describe})(document.activeElement)`)
          if (d === 'BODY' || (stops.length && d.text === stops[0].text && d.tag === stops[0].tag)) break
          stops.push(d)
        }
        row.tab = { count: stops.length, first: stops[0]?.text, noRing: stops.filter(x => !x.ring).length, offScreen: stops.filter(x => !x.inView).length }
      }
      if (scheme === 'dark' && width !== 320) {
        const shot = await send('Page.captureScreenshot', { format: 'png' })
        writeFileSync(`${outDir}/shots/v${v}-${s}@${width}.png`, Buffer.from(shot.result.data, 'base64'))
      }
      results.push(row)
    }
  }
}
writeFileSync(`${outDir}/disputed.json`, JSON.stringify(results, null, 1))
const ua = await evalJs('navigator.userAgent')
ws.close(); child.kill()
await sleep(300)
rmSync(profile, { recursive: true, force: true })
console.log(ua)
console.log('runs', results.length, 'axe violations', results.reduce((n, r) => n + (r.axe?.violations.length || 0), 0), 'overflow', results.filter(r => r.overflow).length)
