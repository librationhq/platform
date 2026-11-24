// walks.mjs — walk 2 (claim, lose the reply, recover) by keyboard alone in variants 1 and 3, and what focus does
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url'; import { startEngine } from './cdp.mjs'
const HERE = path.dirname(fileURLToPath(import.meta.url)); const D = (v) => path.join(HERE, '..', `variant-${v}`)
const MEASURE = fs.readFileSync(path.join(HERE, 'measure.js'), 'utf8')
const e = await startEngine('walks'); const out = []; const say = (...a) => { out.push(a.join(' ')); console.log(a.join(' ')) }
await e.send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false })
const inj = () => e.evalJs(MEASURE + ';0')
const where = () => e.evalJs(`location.pathname.split('/').pop() + location.search + location.hash`)
const active = async () => { await inj(); return e.evalJs(`(() => { const a = document.activeElement; if (!a || a === document.body) return 'BODY (focus lost)'; return (a.id ? '#' + a.id : a.tagName) + ' «' + (__judge.name(a) || '').slice(0, 110) + '»' })()`) }
async function tabList(n) { const l = []; for (let i = 0; i < n; i++) { await e.key('Tab'); l.push(await active()) } return l }
async function hold() { await e.key(' ', { downOnly: true }); await e.sleep(1050); await e.key(' ', { upOnly: true }); await e.sleep(900) }
async function tabTo(pred, max = 80) { for (let i = 1; i <= max; i++) { await e.key('Tab'); if (await e.evalJs(`(${pred})(document.activeElement)`)) return i } return -1 }
for (const v of [1, 3]) {
  say(`\n════ VARIANT ${v} · walk 2 by keyboard alone`)
  await e.nav(v === 1 ? `file://${D(1)}/index.html#RM-1--storm-all` : `file://${D(3)}/index.html`, 400); await inj()
  await e.evalJs(`(() => { const s = document.createElement('span'); s.tabIndex = -1; document.body.prepend(s); s.focus(); return 1 })()`)
  const n = await tabTo(`a => a.tagName === 'INPUT'`); say(`  ${n} Tab presses to ${await active()}`)
  say(`  the row it belongs to: ${await e.evalJs(`(() => { const r = document.activeElement.closest('.esc'); return r ? r.querySelector('.escwho')?.textContent.trim() + ' · ' + (r.querySelector('.esckick')?.textContent.trim() || '').slice(0, 80) : '?' })()`)}`)
  await e.send('Input.insertText', { text: 'Calling the residence desk now; I own this.' }); await e.sleep(100)
  await e.key('Tab'); say(`  Tab → ${await active()}`)
  say(`  its description: ${await e.evalJs(`(() => { const a = document.activeElement; return (a.getAttribute('aria-describedby')||'').split(/\\s+/).map(i => document.getElementById(i)?.textContent.replace(/\\s+/g,' ').trim()).join(' | ').slice(0, 300) })()`)}`)
  await hold(); say(`  Space held 1050ms → at ${await where()} · focus ${await active()}`)
  // lose the reply: the frame the prototype names for a 503 / a lost reply
  const lost = v === 1 ? `file://${D(1)}/handoffs.html#OA-12--sending` : `file://${D(3)}/OA-12--sending.html?from=act`
  const tabsHere = await tabList(4); say(`  on the sending frame, the next Tab stops: ${tabsHere.join(' → ')}`)
  if (v === 1) { await e.nav(`file://${D(1)}/handoffs.html?x=1#OA-12--sending`, 300); await e.evalJs(`location.hash = 'OA-12--result-not-confirmed'; 0`); await e.sleep(300) }
  else { await e.nav(`file://${D(3)}/OA-12--result-not-confirmed.html?from=act`, 300) }
  say(`  reply lost (503) → at ${await where()} · focus ${await active()}`)
  const t = await tabList(6); say(`  the next Tab stops: ${t.join(' → ')}`)
  const rec = await e.evalJs(`(() => { const s = document.querySelector('section[data-inv="OA-12/result-not-confirmed"]'); const h = s.querySelector('[data-ceremony=hold]'); return { hold: h ? (h.textContent.replace(/\\s+/g,' ').trim().slice(0,120) + ' armed=' + h.getAttribute('aria-disabled')) : null, reason: [...s.querySelectorAll('input')].map(i => i.value).join(' | '), rid: (s.textContent.match(/rq-[\\w-]+/g)||[]).join(','), reread: [...s.querySelectorAll('button,a')].map(b => b.textContent.trim()).filter(x => /read/i.test(x)).join(' | ') } })()`)
  say(`  recovery on the frame: ${JSON.stringify(rec)}`)
}
fs.writeFileSync(path.join(HERE, 'logs', 'walk2.log'), out.join('\n') + '\n'); e.close()
