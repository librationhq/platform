import { startEngine, HELPERS } from './cdp.mjs'
import { setTimeout as sleep } from 'node:timers/promises'
const ROOT = '[scratch]/design/console'
const S = `${ROOT}/judgments/stress/shots`
const e = await startEngine('clips'); await e.scheme('dark')
async function clipAt(url, w, findJs, name, h = 1600, before = 100) {
  await e.width(w); await e.go('about:blank', 30); await e.go(url, 500); await e.evalJs(HELPERS)
  const y = await e.evalJs(findJs)
  if (y == null) { console.log(name, 'not found'); return }
  await e.shot(`${S}/${name}.jpg`, { clip: { x: 0, y: Math.max(0, y - before), width: w, height: h }, quality: 60 })
  console.log(name, 'y=', Math.round(y))
}
const textY = (re, scope = 'document') => `(() => { const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); while (w.nextNode()) { const t = w.currentNode; if (${re}.test(t.textContent) && __j.vis(t.parentElement)) { const r = t.parentElement.getBoundingClientRect(); return r.top + scrollY } } return null })()`
await clipAt(`file://${ROOT}/variant-1/index.html#RM-1--storm-all`, 320, `0`, 'clip-v1-storm-320-top', 2400, 0)
await clipAt(`file://${ROOT}/variant-1/index.html#RM-1--storm-all`, 1280, textY('/smell of gas/'), 'clip-v1-storm-1280-gas-appeal', 900, 250)
await clipAt(`file://${ROOT}/variant-1/index.html#RM-1--storm-all`, 320, textY('/Jump to/'), 'clip-v1-storm-320-jumplist', 700, 60)
await clipAt(`file://${ROOT}/variant-2/frames-shell.html`, 320, `document.querySelector('[data-inv="RM-1/storm-all"]').getBoundingClientRect().top + scrollY`, 'clip-v2-storm-320-top', 2400, 0)
await clipAt(`file://${ROOT}/variant-2/frames-shell.html`, 1280, `(() => { const s = document.querySelector('[data-inv="RM-1/storm-all"]'); const w = document.createTreeWalker(s, NodeFilter.SHOW_TEXT); while (w.nextNode()) { if (/smell of gas/.test(w.currentNode.textContent)) return w.currentNode.parentElement.getBoundingClientRect().top + scrollY } return null })()`, 'clip-v2-storm-1280-gas-appeal', 1100, 250)
await clipAt(`file://${ROOT}/variant-3/AP-1--rows.html`, 1280, textY('/smell of gas/'), 'clip-v3-appeals-1280-gas-appeal', 700, 200)
await clipAt(`file://${ROOT}/variant-3/OA-12--done.html`, 1280, textY('/EP-0385|ep-0385/'), 'clip-v3-OA-12-done-1280', 900, 300)
await clipAt(`file://${ROOT}/variant-3/OA-5--refused-already-flew.html`, 1280, textY('/DRAFTED, UNSIGNED|drafted, unsigned/i'), 'clip-v3-OA-5-refused-already-flew-1280', 700, 150)
await clipAt(`file://${ROOT}/variant-1/notice-room.html#OA-5--refused-already-flew`, 1280, textY('/SIGNED, NOT YET SENT|signed, not yet sent/i'), 'clip-v1-OA-5-refused-already-flew-1280', 1300, 100)
await e.close()
