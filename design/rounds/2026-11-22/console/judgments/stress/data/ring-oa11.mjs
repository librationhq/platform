import { startEngine, HELPERS } from '../cdp.mjs'
import { setTimeout as sleep } from 'node:timers/promises'
const ROOT = '[scratch]/design/console'
const e = await startEngine('ring')
await e.width(640); await e.scheme('dark')
for (const [v, url, sel] of [[1, `file://${ROOT}/variant-1/correction-room.html#OA-11--ready`, '#OA-11--ready'], [2, `file://${ROOT}/variant-2/frames-card.html`, '[data-inv="OA-11/ready"]'], [3, `file://${ROOT}/variant-3/OA-11--ready.html`, '[data-inv="OA-11/ready"]']]) {
  await e.go('about:blank', 30); await e.go(url, 500); await e.evalJs(HELPERS)
  const id = await e.evalJs(`(() => { const i = document.querySelector('${sel} input[type="datetime-local"]'); if (!i) return null; const prev = [...document.querySelectorAll('a[href],button,input,select,textarea')].filter(x => __j.vis(x)); const k = prev.indexOf(i); prev[k-1].focus(); return i.id })()`)
  await e.tab(); await sleep(150)
  const info = await e.evalJs(`(() => { const a = document.activeElement; const cs = getComputedStyle(a); const p = getComputedStyle(a.parentElement); a.scrollIntoView({block:'center'}); const r = a.getBoundingClientRect(); return { id: a.id, type: a.type, outline: cs.outlineStyle + ' ' + cs.outlineWidth + ' ' + cs.outlineColor, boxShadow: cs.boxShadow.slice(0,80), parentOutline: p.outlineStyle + ' ' + p.outlineWidth, matchesFV: a.matches(':focus-visible'), r: { x: r.left, y: r.top, w: r.width, h: r.height } } })()`)
  await sleep(100)
  const r = info.r
  await e.shot(`${ROOT}/judgments/stress/shots/ring-OA-11-ready-v${v}-640.jpg`, { clip: { x: Math.max(0, r.x - 40), y: Math.max(0, r.y - 60), width: Math.min(560, 640 - Math.max(0, r.x - 40)), height: r.h + 120 }, quality: 70 })
  console.log('V' + v, id, JSON.stringify(info))
}
await e.close()
