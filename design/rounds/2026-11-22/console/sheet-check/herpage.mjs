// herpage.mjs — V1 AP-3/ready: change the chosen answer and read what the "her page" well says before and after.
import fs from 'node:fs'; import { startEngine } from './cdp.mjs'
const e = await startEngine('her')
await e.send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false })
await e.nav(`file://${process.cwd()}/../variant-1/appeal-room.html#AP-3--ready`, 300)
const read = () => e.evalJs(`(()=>{ const f=document.querySelector('#AP-3--ready'); const w=f.querySelector('.herpage, [data-register="R-8"]'); return w ? w.textContent.replace(/\\s+/g,' ').trim().slice(0,400) : 'no well found' })()`)
const before = await read()
await e.evalJs(`(()=>{ const r=document.getElementById('ap3ready-outcome-2'); r.focus(); r.click(); return r.checked })()`)
const after = await read()
const out = { chosenAfter: await e.evalJs(`document.querySelector('input[name="ap3ready-outcome"]:checked').value`), before, after, same: before === after }
fs.writeFileSync('data/v1-herpage.json', JSON.stringify(out, null, 1)); console.log(JSON.stringify(out, null, 1))
await e.close()
