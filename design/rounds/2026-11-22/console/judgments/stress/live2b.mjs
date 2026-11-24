// Variant 2's live room, second pass: ratify with a lost reply; the masthead after a 401; whose name the acts carry
// after another operator signs in; a hold pressed twice while sending; claim the 4-minute handoff at 320 px.
import { writeFileSync } from 'node:fs'
import { startEngine, HELPERS } from './cdp.mjs'
import { setTimeout as sleep } from 'node:timers/promises'
const ROOT = '[scratch]/design/console'
const URL = `file://${ROOT}/variant-2/index.html`
const e = await startEngine('live2b')
await e.width(1280); await e.scheme('dark')
const out = {}
async function fresh() { await e.go('about:blank', 30); await e.go(URL, 700); await e.evalJs(HELPERS) }
const setReply = (v) => e.evalJs(`(() => { const s = document.getElementById('reply'); s.value = '${v}'; s.dispatchEvent(new Event('change', {bubbles:true})); return s.value })()`)
const rootSel = (p) => `document.querySelector('[data-act-root="${p}"]')`
const snap = (p) => e.evalJs(`(() => { const r = ${rootSel(p)}; const h = document.querySelector('[data-hold="${p}"]');
  return { text: r ? r.innerText.replace(/\\n+/g,' ⏎ ').slice(-900) : null, hold: h ? { ariaDisabled: h.getAttribute('aria-disabled'), name: h.textContent.trim().slice(0,160) } : null } })()`)
async function typeIn(id, text) { await e.evalJs(`document.getElementById('${id}').focus(); 1`); await e.type(text); await sleep(60) }
async function hold(p, ms = 1000) { await e.evalJs(`document.querySelector('[data-hold="${p}"]').focus(); 1`); await e.key(' ', 'Space', 32, 'down'); await sleep(ms); await e.key(' ', 'Space', 32, 'up') }

// R1 · ratify, reply lost
await fresh(); await setReply('lost')
await e.evalJs(`[...document.querySelectorAll('[data-disclose]')].find(b => /ratif/i.test(b.textContent)).click(); 1`); await sleep(200)
const P = 'L-c-aspen-north-ratify'
await typeIn(`${P}-issue_class`, 'door will not open'); await typeIn(`${P}-entity_ref`, 'bldg-aspen')
await e.evalJs(`(() => { const s = document.getElementById('${P}-urgency'); s.focus(); s.value = 'urgent'; s.dispatchEvent(new Event('input',{bubbles:true})); s.dispatchEvent(new Event('change',{bubbles:true})); return 1 })()`); await sleep(100)
await e.evalJs(`document.getElementById('${P}-safety-true').focus(); 1`); await e.key(' ', 'Space', 32); await sleep(150)
await typeIn(`${P}-reason`, 'Read the report; it is the north entrance.')
out.R1_ready = await snap(P)
await hold(P); await sleep(250); out.R1_sending = await snap(P); await sleep(1200); out.R1_lost = await snap(P)

// R2 · the masthead and the lanes after a 401 mid-act
await fresh(); await setReply('session')
await e.evalJs(`document.querySelector('[data-act-root="L-ap-0102-act"] input[value="covered"]').click(); 1`); await sleep(100)
await typeIn('L-ap-0102-act-reason', 'Her number was on the level 2 list.')
await hold('L-ap-0102-act'); await sleep(1300)
out.R2_mast = await e.evalJs(`document.querySelector('.mast')?.innerText.replace(/\\n+/g,' ⏎ ')`)
out.R2_lanes = await e.evalJs(`[...document.querySelectorAll('section[aria-label], section[aria-labelledby]')].map(s => (s.getAttribute('aria-label')||s.getAttribute('aria-labelledby')) + ' :: ' + s.innerText.replace(/\\n+/g,' ⏎ ').slice(0,160))`)
out.R2_armedHolds = await e.evalJs(`[...document.querySelectorAll('[data-ceremony="hold"]')].filter(b => b.getAttribute('aria-disabled') !== 'true').map(b => b.getAttribute('data-hold'))`)

// R3 · another operator signs in: whose name do the acts carry?
await setReply('ok')
await e.evalJs(`(() => { const f = document.querySelector('form[data-signin]'); f.querySelector('[name=handle]').value = 'ops-lead'; f.querySelector('[name=password]').value = 'fictional-pass'; f.requestSubmit(); return 1 })()`); await sleep(1000)
out.R3_mast = await e.evalJs(`document.querySelector('.mast')?.innerText.replace(/\\n+/g,' ⏎ ')`)
out.R3_names = await e.evalJs(`[...document.querySelectorAll('[data-ceremony="hold"] small')].map(s => s.closest('[data-ceremony]').getAttribute('data-hold') + ' :: ' + s.textContent.trim())`)

// R4 · two Space-holds on the coverage answer, the second while the first is in flight
await fresh(); await setReply('ok')
await e.evalJs(`(() => { window.__commits = 0; const o = window.setTimeout; return 1 })()`)
await e.evalJs(`document.querySelector('[data-act-root="L-ap-0102-act"] input[value="covered"]').click(); 1`); await sleep(100)
await typeIn('L-ap-0102-act-reason', 'Her number was on the level 2 list.')
await hold('L-ap-0102-act'); await sleep(120); out.R4_sending = await snap('L-ap-0102-act')
await hold('L-ap-0102-act', 1000); await sleep(1200)
out.R4_after = await e.evalJs(`(() => ({ result: document.getElementById('L-ap-done-res')?.innerText, rows: [...document.querySelectorAll('[data-act-root^="L-ap-"]')].map(r => r.getAttribute('data-act-root')) }))()`)

// R5 · the handling answer while sending: is it locked, and what does it say?
await fresh(); await setReply('ok')
await e.evalJs(`document.querySelector('[data-act-root="L-ap-0101-act"] input[value="wrong"]').click(); 1`); await sleep(100)
await typeIn('L-ap-0101-act-reason', 'The ramp entrance is on campus land.')
await hold('L-ap-0101-act'); await sleep(150); out.R5_sending = await snap('L-ap-0101-act')
await sleep(1200); out.R5_done = await e.evalJs(`document.getElementById('L-ap-done-res')?.closest('section')?.innerText.replace(/\\n+/g,' ⏎ ').slice(0,900)`)

await e.close()
writeFileSync(`${ROOT}/judgments/stress/data/live2b.json`, JSON.stringify(out, null, 1))
console.log(JSON.stringify(out, null, 1))
