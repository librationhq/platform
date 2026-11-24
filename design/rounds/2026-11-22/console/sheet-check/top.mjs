// top.mjs — the first 1700 px of each variant's storm room at 1280, dark → shots/top-v<n>.jpg
import fs from 'node:fs'; import { startEngine } from './cdp.mjs'
const e = await startEngine('top')
await e.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] })
await e.send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 1700, deviceScaleFactor: 1, mobile: false })
for (const [v, u] of [[1, 'index.html#RM-1--storm-all'], [2, 'frames-shell.html']]) {
  await e.nav(`file://${process.cwd()}/../variant-${v}/${u}`, 400)
  if (v === 2) await e.evalJs(`(()=>{const st=document.createElement('style'); st.textContent='section[data-inv]:not([data-inv="RM-1/storm-all"]){display:none!important}'; document.head.appendChild(st); document.querySelector('[data-inv="RM-1/storm-all"]').scrollIntoView(); return 0})()`)
  const s = await e.send('Page.captureScreenshot', { format: 'jpeg', quality: 50 })
  fs.writeFileSync(`shots/top-v${v}.jpg`, Buffer.from(s.result.data, 'base64'))
}
await e.close()
