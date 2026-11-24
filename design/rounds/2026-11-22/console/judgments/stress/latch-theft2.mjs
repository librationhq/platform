import { startEngine, HELPERS } from './cdp.mjs'
import { setTimeout as sleep } from 'node:timers/promises'
import { writeFileSync } from 'node:fs'
const ROOT = '[scratch]/design/console'
const e = await startEngine('latch2')
await e.width(1280); await e.scheme('dark')
const out = {}
const state = `(() => { const a = document.activeElement; return { href: location.href.split('/').pop(), focus: a ? a.tagName + '#' + a.id + ' ' + (a.textContent||a.value||'').replace(/\\s+/g,' ').trim().slice(0,70) : null } })()`
async function letters(s, gap = 120) { for (const ch of s) { await e.key(ch, 'Key' + ch.toUpperCase(), ch.toUpperCase().charCodeAt(0)); await sleep(gap) } }
for (const [v, url, scope, latchSel] of [
  [3, `file://${ROOT}/variant-3/AP-3--ready.html`, '[data-inv="AP-3/ready"]', '[data-latch]'],
  [2, `file://${ROOT}/variant-2/frames-appeals.html`, '[data-inv="AP-3/ready"]', '[data-latch]'],
  [1, `file://${ROOT}/variant-1/appeal-room.html#AP-3--ready`, '#AP-3--ready', 'button[data-reveal]']]) {
  await e.go('about:blank', 30); await e.go(url, 500); await e.evalJs(HELPERS)
  const fields = await e.evalJs(`[...document.querySelectorAll('${scope} input:not([type=radio]), ${scope} textarea')].map(f => f.id + ':' + __j.vis(f))`)
  if (v === 2) { await e.evalJs(`(() => { const s = document.querySelector('${scope}'); s.querySelector('${latchSel}').click(); s.querySelector('[data-ceremony="hold"]').focus(); return 1 })()`) }
  else await e.evalJs(`document.querySelector('${scope} ${latchSel}').focus(); 1`)
  await e.key('Enter', 'Enter', 13); await sleep(80)
  const moved = await e.evalJs(`(() => { const f = [...document.querySelectorAll('${scope} input:not([type=radio]), ${scope} textarea')].find(f => __j.vis(f) && /reason|-r$/.test(f.id)); if (!f) return null; f.focus(); f.setSelectionRange(f.value.length, f.value.length); return document.activeElement === f ? f.id : 'FOCUS FAILED' })()`)
  await letters('andthelog', 130)
  const afterLetters = await e.evalJs(state)
  await e.key(' ', 'Space', 32); await sleep(400)
  const afterSpace = await e.evalJs(state)
  out['v' + v] = { fields, movedTo: moved, afterLetters, afterSpace }
}
await e.close()
writeFileSync(`${ROOT}/judgments/stress/data/latch-theft2.json`, JSON.stringify(out, null, 1))
console.log(JSON.stringify(out, null, 1))
