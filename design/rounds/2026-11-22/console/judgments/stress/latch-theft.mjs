// R-29 latch: does focus jump to a commit button while the operator has gone back to type?
import { startEngine, HELPERS } from './cdp.mjs'
import { setTimeout as sleep } from 'node:timers/promises'
import { writeFileSync } from 'node:fs'
const ROOT = '[scratch]/design/console'
const e = await startEngine('latch')
await e.width(1280); await e.scheme('dark')
const out = {}
const state = `(() => { const a = document.activeElement; return { href: location.href.split('/').pop(), focus: a ? a.tagName + '#' + a.id + ' ' + (a.textContent||a.value||'').replace(/\\s+/g,' ').trim().slice(0,80) : null } })()`
async function typeSlow(text, gap = 120) { for (const ch of text) { if (ch === ' ') await e.key(' ', 'Space', 32); else await e.key(ch, 'Key' + ch.toUpperCase(), ch.toUpperCase().charCodeAt(0)); await sleep(gap) } }
// V3
await e.go(`file://${ROOT}/variant-3/AP-3--ready.html`, 500); await e.evalJs(HELPERS)
out.v3_latch = await e.evalJs(`(() => { const b = document.querySelector('[data-latch]'); b.focus(); return b.textContent.trim() })()`)
await e.key('Enter', 'Enter', 13); await sleep(100)
// go back to the reason field and keep typing
out.v3_back = await e.evalJs(`(() => { const f = document.querySelector('[data-inv="AP-3/ready"] input[type=text], [data-inv="AP-3/ready"] textarea'); f.focus(); f.setSelectionRange(f.value.length, f.value.length); return f.id })()`)
await typeSlow(' and the lift log', 110)
await sleep(300); out.v3_after = await e.evalJs(state)
// V2 (frames page, latch on, then go back to type)
await e.go('about:blank', 30); await e.go(`file://${ROOT}/variant-2/frames-appeals.html`, 500); await e.evalJs(HELPERS)
await e.evalJs(`(() => { const s = document.querySelector('[data-inv="AP-3/ready"]'); const t = s.querySelector('[data-latch]'); t.click(); const h = s.querySelector('[data-ceremony="hold"]'); h.focus(); return h.hasAttribute('data-latched') })()`)
await e.key('Enter', 'Enter', 13); await sleep(100)
await e.evalJs(`(() => { const s = document.querySelector('[data-inv="AP-3/ready"]'); const f = s.querySelector('input[type=text], textarea'); f.focus(); return f.id })()`)
await typeSlow(' and the lift log', 110); await sleep(300)
out.v2_after = await e.evalJs(`(() => ({ ...(${state}), said: [...document.querySelectorAll('[data-inv="AP-3/ready"] [data-holdsay]')].map(x => x.textContent.slice(0,90)) }))()`)
// V1 (two presses)
await e.go('about:blank', 30); await e.go(`file://${ROOT}/variant-1/appeal-room.html#AP-3--ready`, 500); await e.evalJs(HELPERS)
await e.evalJs(`(() => { const b = [...document.querySelectorAll('#AP-3--ready button')].find(x => /two presses/.test(x.textContent)); b.focus(); return 1 })()`)
await e.key('Enter', 'Enter', 13); await sleep(100)
await e.evalJs(`(() => { const f = document.querySelector('#AP-3--ready textarea'); f.focus(); return f.id })()`)
await typeSlow(' and the lift log', 110); await sleep(300); out.v1_after = await e.evalJs(state)
await e.close()
writeFileSync(`${ROOT}/judgments/stress/data/latch-theft.json`, JSON.stringify(out, null, 1))
console.log(JSON.stringify(out, null, 1))
