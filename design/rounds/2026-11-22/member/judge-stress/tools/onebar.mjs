// One bar: each variant served on 127.0.0.1, the network throttled in the engine (GPRS-like and 2G-like),
// cache off. Measures first contentful paint and when the safety sentence is first laid out, and what the page is
// if member.css never arrives (blocked), with a screenshot of that first screen.
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, writeFileSync } from 'node:fs'
import { setTimeout as sleep } from 'node:timers/promises'
const [, , shell, base, outDir, ...pairs] = process.argv   // pairs: variant=port
const profile = `${process.env.TMPDIR}/judge-onebar-${process.pid}`; mkdirSync(profile, { recursive: true })
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, 'about:blank'], { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let port; for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl); await new Promise(r => { ws.onopen = r })
let id = 0; const waiters = new Map(); const events = []
ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) } else if (d.method) events.push(d) }
const send = (method, params = {}) => new Promise(res => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
await send('Page.enable'); await send('Network.enable'); await send('Network.setCacheDisabled', { cacheDisabled: true })
await send('Emulation.setDeviceMetricsOverride', { width: 320, height: 568, deviceScaleFactor: 2, mobile: true })
const profiles = { 'GPRS (500 ms, 50 kbit/s)': { latency: 500, downloadThroughput: 50 * 1024 / 8, uploadThroughput: 20 * 1024 / 8 }, '2G (300 ms, 250 kbit/s)': { latency: 300, downloadThroughput: 250 * 1024 / 8, uploadThroughput: 50 * 1024 / 8 } }
const states = ['M-20.a', 'M-11.h', 'M-19.a', 'M-03.d']
const rows = []
for (const pair of pairs) {
  const [v, p] = pair.split('=')
  for (const [pname, net] of Object.entries(profiles)) {
    await send('Network.emulateNetworkConditions', { offline: false, ...net })
    for (const s of states) {
      events.length = 0
      const url = `http://127.0.0.1:${p}/pages/${s}.html`
      await send('Page.navigate', { url })
      for (let i = 0; i < 600; i++) { if (events.some(e => e.method === 'Page.loadEventFired')) break; await sleep(50) }
      await sleep(100)
      const r = await send('Runtime.evaluate', { returnByValue: true, expression: `(() => { const n = performance.getEntriesByType('navigation')[0]; const fcp = performance.getEntriesByName('first-contentful-paint')[0]; const res = performance.getEntriesByType('resource').map(x => x.name.split('/').pop() + ':' + Math.round(x.responseEnd) + 'ms/' + x.transferSize + 'B'); return { html: Math.round(n.responseEnd) + 'ms/' + n.transferSize + 'B', fcp: fcp ? Math.round(fcp.startTime) : null, load: Math.round(n.loadEventEnd), res } })()` })
      rows.push({ v, net: pname, s, ...r.result.result.value })
    }
  }
  // the stylesheet never arrives
  await send('Network.emulateNetworkConditions', { offline: false, latency: 0, downloadThroughput: -1, uploadThroughput: -1 })
  await send('Network.setBlockedURLs', { urls: ['*member.css'] })
  for (const s of ['M-20.a', 'M-06.a', 'M-11.h']) {
    events.length = 0
    await send('Page.navigate', { url: `http://127.0.0.1:${p}/pages/${s}.html` })
    for (let i = 0; i < 100; i++) { if (events.some(e => e.method === 'Page.loadEventFired')) break; await sleep(30) }
    await sleep(100)
    const shot = await send('Page.captureScreenshot', { format: 'png' })
    mkdirSync(`${outDir}/../shots/no-css`, { recursive: true })
    writeFileSync(`${outDir}/../shots/no-css/${v}-${s}.png`, Buffer.from(shot.result.data, 'base64'))
  }
  await send('Network.setBlockedURLs', { urls: [] })
}
writeFileSync(`${outDir}/onebar.json`, JSON.stringify(rows, null, 1))
for (const r of rows) console.log(`${r.v} | ${r.net} | ${r.s} | html ${r.html} | first paint ${r.fcp} ms | load ${r.load} ms | ${r.res.join(' ')}`)
ws.close(); child.kill()
