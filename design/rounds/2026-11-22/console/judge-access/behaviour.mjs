// behaviour.mjs — the ceremony and the walks driven in the engine, as a keyboard user, and as an assistive
// technology that sends only a click (a screen reader's browse mode, a switch, speech input) would drive them.
// It records what changes focus and what changes inside a live region: an approximation of what is announced.
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { startEngine } from './cdp.mjs'
const HERE = path.dirname(fileURLToPath(import.meta.url))
const D = (v) => path.join(HERE, '..', `variant-${v}`)
const MEASURE = fs.readFileSync(path.join(HERE, 'measure.js'), 'utf8')
const REC = `(() => { if (window.__log) return 0; window.__log = [];
  document.addEventListener('focusin', (e) => __log.push(['focus', (__judge.name(e.target) || '').slice(0, 110), e.target.id || e.target.tagName]), true);
  new MutationObserver((ms) => { for (const m of ms) { const n = m.target.nodeType === 3 ? m.target.parentElement : m.target; const live = n && n.closest && n.closest('[aria-live],[role=status],[role=alert]'); if (live && !live.closest('[hidden]')) { const t = (live.textContent || '').replace(/\\s+/g, ' ').trim().slice(0, 170); if (__log.length === 0 || __log[__log.length-1][1] !== t) __log.push(['live', t]) } } }).observe(document.body, { subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ['hidden'] }); return 1 })()`
const out = []
const say = (...a) => { const s = a.join(' '); out.push(s); console.log(s) }
const e = await startEngine('beh')
await e.send('Emulation.setDeviceMetricsOverride', { width: 1280, height: 900, deviceScaleFactor: 1, mobile: false })
await e.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] })
async function open(url, wait = 300) { await e.nav(url, wait); await e.evalJs(MEASURE + ';' + REC) }
const where = () => e.evalJs(`location.pathname.split('/').pop() + location.search + location.hash`)
const active = () => e.evalJs(`(() => { const a = document.activeElement; if (!a || a === document.body) return 'BODY'; return (a.id ? '#' + a.id : a.tagName) + ' «' + (__judge.name(a) || '').slice(0, 100) + '»' })()`)
const log = async () => { const l = await e.evalJs(`(window.__log || []).splice(0)`); return (l || []).map((x) => x.join(': ')).join(' ‖ ') }
async function focus(sel) { return e.evalJs(`(() => { const el = document.querySelector(${JSON.stringify(sel)}); if (!el) return false; el.focus(); return true })()`) }
async function spaceHold(ms) { await e.key(' ', { downOnly: true }); await e.sleep(ms); await e.key(' ', { upOnly: true }) }
async function clickCenter(sel) {
  const r = await e.evalJs(`(() => { const el = document.querySelector(${JSON.stringify(sel)}); if (!el) return null; el.scrollIntoView({block:'center'}); const b = el.getBoundingClientRect(); return { x: b.left + b.width / 2, y: b.top + b.height / 2 } })()`)
  if (!r) return false
  await e.send('Input.dispatchMouseEvent', { type: 'mousePressed', x: r.x, y: r.y, button: 'left', clickCount: 1 })
  await e.sleep(60)
  await e.send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: r.x, y: r.y, button: 'left', clickCount: 1 })
  return true
}
const atClick = (sel) => e.evalJs(`(() => { const el = document.querySelector(${JSON.stringify(sel)}); if (!el) return false; el.click(); return true })()`) // what a screen reader's default action sends
async function typeInto(sel, text) { await focus(sel); await e.send('Input.insertText', { text }) }
async function tabsTo(predicate, max = 200) {
  await e.evalJs(`(() => { const s = document.createElement('span'); s.tabIndex = -1; document.body.insertBefore(s, document.body.firstChild); s.focus(); return 1 })()`)
  for (let i = 1; i <= max; i++) { await e.key('Tab'); if (await e.evalJs(`(() => { const a = document.activeElement; return (${predicate})(a) })()`)) return i }
  return -1
}
async function ceremony(label, url, holdSel, prep) {
  say(`\n— ${label}: ${url.split('/').pop()}`)
  // 1 · Enter does nothing
  await open(url); if (prep) await prep(); await focus(holdSel); await log()
  await e.key('Enter'); await e.sleep(300); say(`  Enter on the hold → at ${await where()} · heard: ${await log() || '(nothing)'}`)
  // 2 · a click with no held key or pointer (screen reader browse mode, switch, voice "click")
  await open(url); if (prep) await prep(); await focus(holdSel); await log()
  await atClick(holdSel); await e.sleep(1100); say(`  default-action click (AT) → at ${await where()} · heard: ${await log() || '(nothing)'}`)
  await open(url); if (prep) await prep(); await log()
  await clickCenter(holdSel); await e.sleep(1100); say(`  quick pointer click → at ${await where()} · heard: ${await log() || '(nothing)'}`)
  // 3 · early release
  await open(url); if (prep) await prep(); await focus(holdSel); await log()
  await spaceHold(400); await e.sleep(700); say(`  Space released at 400ms → at ${await where()} · heard: ${await log() || '(nothing)'}`)
  // 4 · the full hold
  await open(url); if (prep) await prep(); await focus(holdSel); await log()
  await spaceHold(1050); await e.sleep(900); await e.evalJs(MEASURE + ';' + REC)
  say(`  Space held 1050ms → at ${await where()} · focus ${await active()} · heard: ${await log() || '(nothing)'}`)
}

// ───────────── VARIANT 1
say('════ VARIANT 1')
await ceremony('AP-3/ready', `file://${D(1)}/appeal-room.html?b=1#AP-3--ready`, '#ap3ready-hold')
say('  R-29 two-press route, by default-action clicks only:')
await open(`file://${D(1)}/appeal-room.html?b=2#AP-3--ready`); await log()
await atClick('[data-reveal="ap3ready-two"]'); await e.sleep(200); say(`    first press → focus ${await active()} · heard: ${await log()}`)
await atClick('#ap3ready-two [data-ceremony="two-press"]'); await e.sleep(600); await e.evalJs(MEASURE + ';' + REC)
say(`    second press → at ${await where()} · focus ${await active()}`)
await ceremony('OA-12/ready', `file://${D(1)}/handoffs.html?b=3#OA-12--ready`, 'section[data-inv="OA-12/ready"] [data-ceremony="hold"]')
await ceremony('FU-2/rest', `file://${D(1)}/lastinch.html?b=4#FU-2--rest`, 'section[data-inv="FU-2/rest"] [data-ceremony="hold"]')
await ceremony('OA-10/ready', `file://${D(1)}/correction-room.html?b=5#OA-10--ready`, 'section[data-inv="OA-10/ready"] [data-ceremony="hold"]')
for (const [f, id] of [['handoffs.html', 'OA-12--result-not-confirmed'], ['handoffs.html', 'OA-12--done'], ['lastinch.html', 'FU-2--done'], ['appeal-room.html', 'AP-4--done-wrong'], ['appeal-room.html', 'AP-3--outcome-unknown'], ['shell.html', 'SE-1--signed-in-again'], ['shell.html', 'SO-1--done']]) {
  await open(`file://${D(1)}/${f}?b=${id}#${id}`); say(`  open ${id} → focus ${await active()}`)
}
await open(`file://${D(1)}/index.html?b=9#RM-1--storm-all`)
say(`  walk 2 · Tab presses from the top of the storm room to the first claim reason field: ${await tabsTo("a => a && a.matches('section.handoffs input, [class*=handoff] input')")}`)
await open(`file://${D(1)}/index.html?b=10#RM-1--storm-all`)
say(`  walk 3 · Tab presses from the top to the first take hold: ${await tabsTo("a => a && a.matches('[data-ceremony=hold]') && /take/i.test(a.textContent)")}`)
await open(`file://${D(1)}/index.html?b=11#RM-1--storm-all`)
say(`  walk 1 · Tab presses from the top to the door of the Aspen Hall appeal (first appeals door): ${await tabsTo("a => a && a.closest && a.closest('section.appeals, [aria-labelledby*=apl], [class*=appeal]') && a.tagName==='A'")}`)

// ───────────── VARIANT 3
say('\n════ VARIANT 3')
await ceremony('AP-3/ready', `file://${D(3)}/AP-3--ready.html`, '#ans-ap-0c74')
say('  R-29 latch, by default-action clicks only:')
await open(`file://${D(3)}/AP-3--ready.html`); await log()
await atClick('[data-latch]'); await e.sleep(1150); say(`    first press, then 1150ms → focus ${await active()} · heard: ${await log()}`)
await atClick('#ans-ap-0c74-c'); await e.sleep(600); await e.evalJs(MEASURE + ';' + REC); say(`    second press → at ${await where()} · focus ${await active()}`)
const typeReason = async () => { await typeInto('#cl-r', 'Called the residence desk; nobody owns this yet.') }
await ceremony('OA-12/rest + typed reason', `file://${D(3)}/OA-12--rest.html`, '#cl', typeReason)
await ceremony('FU-2/rest', `file://${D(3)}/FU-2--rest.html`, '[data-ceremony="hold"]')
await ceremony('OA-10/ready', `file://${D(3)}/OA-10--ready.html`, '[data-ceremony="hold"]:not([hidden])')
for (const id of ['OA-12--result-not-confirmed', 'OA-12--done', 'FU-2--done', 'AP-4--done-wrong', 'AP-3--outcome-unknown', 'SE-1--signed-in-again', 'SO-1--done']) {
  await open(`file://${D(3)}/${id}.html?from=act`); say(`  open ${id} (as after an act) → focus ${await active()}`)
}
await open(`file://${D(3)}/index.html`)
say(`  walk 2 · Tab presses from the top of the room to the claim reason field: ${await tabsTo("a => a && a.tagName === 'INPUT'")}`)
await open(`file://${D(3)}/index.html`)
say(`  walk 3 · Tab presses from the top of the room to the follow-ups door: ${await tabsTo("a => a && a.tagName === 'A' && /unreached/.test(a.textContent)")}`)
await open(`file://${D(3)}/index.html`)
say(`  walk 1 · Tab presses from the top of the room to the appeals door: ${await tabsTo("a => a && a.tagName === 'A' && /appeals/.test(a.textContent)")}`)

// ───────────── VARIANT 2 (the live room)
say('\n════ VARIANT 2 (live room, index.html)')
const room = `file://${D(2)}/index.html`
await open(room, 600)
say(`  walk 2 · Tab presses from the top to the first claim reason field: ${await tabsTo("a => a && a.tagName === 'INPUT' && a.closest('[data-act=claim]')")}`)
await open(room, 600)
say(`  walk 3 · Tab presses from the top to the first take hold: ${await tabsTo("a => a && a.matches('[data-ceremony=hold]') && a.closest('[data-act=take]')")}`)
await open(room, 600)
say(`  walk 1 · Tab presses from the top to the first answer control of an appeal: ${await tabsTo("a => a && a.closest && a.closest('[data-act=answer],[data-act=handling]') ")}`)
// typing re-renders the act: is the focused node replaced?
await open(room, 600)
const claimField = 'section [data-act="claim"] input'
await focus(claimField)
await e.evalJs(`window.__n0 = document.activeElement; 0`)
await e.send('Input.insertText', { text: 'C' })
await e.sleep(100)
say(`  typing one character in a claim reason: the focused node is ${await e.evalJs('document.activeElement === window.__n0 ? "the same node" : "a NEW node (the act re-rendered under the cursor)"')} · heard: ${await log() || '(nothing)'}`)
await e.send('Input.insertText', { text: 'alled the desk' }); await e.sleep(100); await log()
// ceremony on the claim: Enter, AT click, early release, then a lost reply and the recovery
const claimHold = 'section [data-act="claim"] [data-ceremony="hold"]'
await focus(claimHold); await log(); await e.key('Enter'); await e.sleep(900); say(`  Enter on the claim hold → heard: ${await log() || '(nothing)'} · focus ${await active()}`)
await atClick(claimHold); await e.sleep(1100); say(`  default-action click (AT) on the claim hold → heard: ${await log() || '(nothing)'} · focus ${await active()}`)
await focus(claimHold); await spaceHold(400); await e.sleep(900); say(`  Space released at 400ms → heard: ${await log() || '(nothing)'}`)
await e.evalJs(`document.getElementById('reply').value = 'lost'; 0`)
await focus(claimHold); await spaceHold(1050); await e.sleep(1300)
say(`  Space held 1050ms, reply lost → focus ${await active()} · heard: ${await log() || '(nothing)'}`)
const replay = await e.evalJs(`(() => { const b = document.querySelector('[data-replay]'); return b ? { name: __judge.name(b), hold: b.hasAttribute('data-ceremony') } : null })()`)
say(`  the recovery control: ${JSON.stringify(replay)}`)
await e.evalJs(`document.getElementById('reply').value = 'ok'; 0`)
if (replay) { await focus('[data-replay]'); await e.key('Enter'); await e.sleep(1200); say(`  Enter on it, reply ok → focus ${await active()} · heard: ${await log() || '(nothing)'}`) }
// take, then close, by keyboard
await open(room, 600)
const takeHold = 'section [data-act="take"] [data-ceremony="hold"]'
await focus(takeHold); await log(); await spaceHold(1050); await e.sleep(1300)
say(`  take hold 1050ms → focus ${await active()} · heard: ${await log() || '(nothing)'}`)
await e.send('Input.insertText', { text: 'Walked to her door; she is fine and has the notice.' }); await e.sleep(150); await log()
await e.key('Tab'); say(`  Tab → focus ${await active()}`)
await spaceHold(1050); await e.sleep(1300); say(`  close hold 1050ms → focus ${await active()} · heard: ${await log() || '(nothing)'}`)
// the R-29 latch on the coverage answer, by default-action clicks only
await open(room, 600)
const ansRoot = await e.evalJs(`(() => { const r = [...document.querySelectorAll('[data-act=answer]')].find(x => x.querySelector('[data-latch]')); return r ? r.getAttribute('data-act-root') : null })()`)
say(`  latch offered on: ${ansRoot}`)
if (ansRoot) {
  const R = `[data-act-root="${ansRoot}"]`
  await atClick(`${R} input[type=radio][value=should_have_been]`); await e.sleep(150)
  await typeInto(`${R} input[data-field=reason]`, 'Her endpoint was not in the audience.'); await e.sleep(150); await log()
  await atClick(`${R} [data-latch]`); await e.sleep(200); say(`    latch toggled → focus ${await active()} · heard: ${await log() || '(nothing)'}`)
  await atClick(`${R} [data-ceremony=hold]`); await e.sleep(1150); say(`    first press, 1150ms → focus ${await active()} · heard: ${await log() || '(nothing)'}`)
  await atClick(`${R} [data-ceremony=hold]`); await e.sleep(1300); say(`    second press → focus ${await active()} · heard: ${await log() || '(nothing)'}`)
}
// V2 frames page: the latch in AP-3/ready
await open(`file://${D(2)}/frames-appeals.html`, 500)
await atClick('#ap-3-ready [data-latch]'); await e.sleep(200)
await atClick('#ap-3-ready [data-ceremony=hold]'); await e.sleep(1150); say(`  frames AP-3/ready latch first press → heard: ${await log() || '(nothing)'}`)
await atClick('#ap-3-ready [data-ceremony=hold]'); await e.sleep(600); say(`  second press → focus ${await active()} · heard: ${await log() || '(nothing)'}`)
fs.writeFileSync(path.join(HERE, 'logs', 'behaviour.log'), out.join('\n') + '\n')
e.close()
