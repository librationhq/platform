import { startEngine, HELPERS } from '../cdp.mjs'
import { setTimeout as sleep } from 'node:timers/promises'
const ROOT = '[scratch]/design/console'
const e = await startEngine('ring2')
await e.width(640); await e.scheme('dark')
for (const [v, url, sel] of [[1, `file://${ROOT}/variant-1/correction-room.html#OA-11--ready`, '#OA-11--ready'], [2, `file://${ROOT}/variant-2/frames-card.html`, '[data-inv="OA-11/ready"]'], [3, `file://${ROOT}/variant-3/OA-11--ready.html`, '[data-inv="OA-11/ready"]']]) {
  await e.go('about:blank', 30); await e.go(url, 500); await e.evalJs(HELPERS)
  await e.evalJs(`(() => { const i = document.querySelector('${sel} input[type="datetime-local"]'); const prev = [...document.querySelectorAll('a[href],button,input,select,textarea')].filter(x => __j.vis(x)); const k = prev.indexOf(i); prev[k-1].focus(); return 1 })()`)
  for (let i = 0; i < 7; i++) await e.tab()
  await sleep(150)
  const info = await e.evalJs(`(() => { const a = document.activeElement; const cs = getComputedStyle(a); a.scrollIntoView({block:'center'}); const r = a.getBoundingClientRect(); return { sy: scrollY, id: a.id, outline: cs.outlineStyle + ' ' + cs.outlineWidth, fv: a.matches(':focus-visible'), fw: a.parentElement.matches(':focus-within'), pOutline: getComputedStyle(a.parentElement).outlineStyle, r: { x: r.left, y: r.top, w: r.width, h: r.height } } })()`)
  const r = info.r
  await e.shot(`${ROOT}/judgments/stress/shots/ring-OA-11-ready-7th-stop-v${v}-640.jpg`, { clip: { x: 0, y: Math.max(0, r.y + info.sy - 60), width: 640, height: r.h + 120 }, quality: 70 })
  console.log('V' + v, JSON.stringify(info))
}
await e.close()
