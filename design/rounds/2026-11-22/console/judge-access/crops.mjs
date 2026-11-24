import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { startEngine } from './cdp.mjs'
const HERE = path.dirname(fileURLToPath(import.meta.url)); const D = (v) => path.join(HERE, '..', `variant-${v}`)
const e = await startEngine('crops'); fs.mkdirSync(path.join(HERE, 'shots', 'crops'), { recursive: true })
const jobs = [
  [1, 'appeal-room.html?c=1#AP-3--ready', 'section[data-inv="AP-3/ready"] .theact', 320, 'v1-AP-3-ready-act-320'],
  [2, 'frames-appeals.html', 'section[data-inv="AP-3/ready"] .escact', 320, 'v2-AP-3-ready-act-320'],
  [3, 'AP-3--ready.html', '.escact', 320, 'v3-AP-3-ready-act-320'],
  [3, 'OA-1--ready.html', '.escact', 320, 'v3-OA-1-ready-act-320'],
  [1, 'index.html?c=2#RM-1--storm-all', 'section[data-inv="RM-1/storm-all"] .surface', 320, 'v1-RM-1-storm-top-320'],
  [2, 'frames-shell.html', 'section[data-inv="RM-1/storm-all"] .surface', 320, 'v2-RM-1-storm-top-320'],
  [3, 'index.html', 'body', 320, 'v3-RM-1-storm-top-320'],
]
for (const [v, url, sel, w, name] of jobs) {
  await e.send('Emulation.setDeviceMetricsOverride', { width: w, height: 900, deviceScaleFactor: 1, mobile: false })
  await e.nav(`file://${D(v)}/${url}`, 400)
  const clip = await e.evalJs(`(() => { const el = document.querySelector(${JSON.stringify(sel)}); window.scrollTo(0,0); const r = el.getBoundingClientRect(); return { x: 0, y: r.top + scrollY, width: ${w}, height: Math.min(r.height, 1600), scale: 1 } })()`)
  const r = await e.send('Page.captureScreenshot', { format: 'png', clip, captureBeyondViewport: true })
  fs.writeFileSync(path.join(HERE, 'shots', 'crops', name + '.png'), Buffer.from(r.result.data, 'base64'))
}
e.close()
