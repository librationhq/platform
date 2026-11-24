// disputes.mjs — the points where the judges disagree, driven in the engine. Writes data/disputes.json and shots/disputes/*.png
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { setTimeout as sleep } from 'node:timers/promises'
import { startEngine } from './cdp.mjs'
const HERE = path.dirname(fileURLToPath(import.meta.url))
const D = (v) => path.join(HERE, '..', `variant-${v}`)
const SH = path.join(HERE, 'shots', 'disputes'); fs.mkdirSync(SH, { recursive: true })
const out = {}
const e = await startEngine('disp')
const dark = () => e.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'dark' }] })
const width = (w) => e.send('Emulation.setDeviceMetricsOverride', { width: w, height: 900, deviceScaleFactor: 2, mobile: false })
const active = () => e.evalJs(`(()=>{const a=document.activeElement; return a ? (a.tagName + '#' + (a.id||'') + ' ' + (a.textContent||'').trim().slice(0,50)) : null})()`)
async function crop(name, sel, pad = 12) {
  const r = await e.evalJs(`(()=>{const el=document.querySelector(${JSON.stringify(sel)}); if(!el) return null; el.scrollIntoView({block:'center'}); const b=el.getBoundingClientRect(); return {x:Math.max(0,b.left-${pad}+scrollX), y:Math.max(0,b.top-${pad}+scrollY), width:Math.min(innerWidth,b.width+${2 * pad}), height:b.height+${2 * pad}, scale:1}})()`)
  if (!r) return null
  const s = await e.send('Page.captureScreenshot', { format: 'png', clip: r, captureBeyondViewport: true })
  fs.writeFileSync(path.join(SH, name + '.png'), Buffer.from(s.result.data, 'base64')); return name + '.png'
}
await dark()

// A · V3 R-29 latch: one press, back to the reason field, keep typing.
{
  await width(1280)
  await e.nav(`file://${D(3)}/AP-3--ready.html`, 300)
  const r = { armedBefore: await e.evalJs(`document.querySelector('[data-ceremony="hold"]').getAttribute('aria-disabled')`) }
  await e.evalJs(`document.querySelector('[data-latch]').focus(); 0`)
  await e.key('Enter')
  await e.evalJs(`(()=>{const f=document.getElementById('ans-ap-0c74-r'); f.focus(); f.setSelectionRange(f.value.length,f.value.length); return 0})()`)
  await e.type('and she')
  r.activeAt300ms = await active()
  await sleep(900)
  r.activeAt1200ms = await active()
  await e.type(' was')
  await sleep(600)
  r.urlAfterTypingSpace = await e.evalJs('location.pathname.split("/").pop() + location.search')
  out.A_v3_latch_focus_theft = r
}
// A2 · V3 R-29 latch used as intended: press, wait, confirm.
{
  await e.nav(`file://${D(3)}/AP-3--ready.html?b=1`, 300)
  await e.evalJs(`document.querySelector('[data-latch]').focus(); 0`)
  await e.key('Enter'); await sleep(1100)
  const r = { activeAfter900: await active() }
  await e.key('Enter'); await sleep(600)
  r.url = await e.evalJs('location.pathname.split("/").pop()')
  out.A2_v3_latch_as_intended = r
}
// B · V2 R-29 latch: toggle on, then hold Enter on the hold for 1.6 s.
{
  await e.nav(`file://${D(2)}/frames-appeals.html#ap-3-ready`, 400)
  const P = 'ap-3-ready-r0-act'
  await e.evalJs(`document.querySelector('[data-latch="${P}"]').focus(); 0`)
  await e.key('Enter')
  const r = { latched: await e.evalJs(`document.querySelector('[data-hold="${P}"]').hasAttribute('data-latched')`) }
  await e.evalJs(`document.querySelector('[data-hold="${P}"]').focus(); 0`)
  await e.keyDown('Enter')
  const t0 = Date.now()
  while (Date.now() - t0 < 1600) { await sleep(33); await e.keyDown('Enter', { autoRepeat: true }) }
  await e.keyUp('Enter')
  await sleep(200)
  r.said = await e.evalJs(`[...document.querySelector('[data-hold="${P}"]').closest('[data-act-root]').querySelectorAll('[data-holdsay]')].map(x=>x.textContent).join(' | ')`)
  out.B_v2_latch_enter_held = r
  // B2 · the same Enter held 1.6 s with the latch OFF (the plain hold).
  await e.nav(`file://${D(2)}/frames-appeals.html?b=2#ap-3-ready`, 400)
  await e.evalJs(`document.querySelector('[data-hold="${P}"]').focus(); 0`)
  await e.keyDown('Enter'); const t1 = Date.now()
  while (Date.now() - t1 < 1600) { await sleep(33); await e.keyDown('Enter', { autoRepeat: true }) }
  await e.keyUp('Enter'); await sleep(200)
  out.B2_v2_plain_hold_enter_held = await e.evalJs(`[...document.querySelector('[data-hold="${P}"]').closest('[data-act-root]').querySelectorAll('[data-holdsay]')].map(x=>x.textContent).join(' | ') || 'nothing said, nothing committed'`)
}
// C · V1 two-press route: (i) as intended, timed; (ii) after the reason is cleared.
{
  await e.nav(`file://${D(1)}/appeal-room.html?c=1#AP-3--ready`, 300)
  await e.evalJs(`document.querySelector('#AP-3--ready [data-reveal]').focus(); 0`)
  await e.key('Enter')
  const r = { focusAfterFirst: await active() }
  await e.evalJs(`document.querySelector('#AP-3--ready [data-ceremony="two-press"]').focus(); 0`)
  const t = Date.now(); await e.key('Enter'); await sleep(100)
  r.hashAfterSecond = await e.evalJs('location.hash'); r.msBetweenSecondPressAndCommit = Date.now() - t
  await e.nav(`file://${D(1)}/appeal-room.html?c=2#AP-3--ready`, 300)
  await e.evalJs(`(()=>{const f=document.getElementById('ap3ready-reason'); f.focus(); f.value=''; f.dispatchEvent(new Event('input',{bubbles:true})); return 0})()`)
  r.holdAfterClear = await e.evalJs(`document.getElementById('ap3ready-hold').getAttribute('aria-disabled')`)
  await e.evalJs(`document.querySelector('#AP-3--ready [data-reveal]').focus(); 0`); await e.key('Enter')
  await e.evalJs(`document.querySelector('#AP-3--ready [data-ceremony="two-press"]').focus(); 0`); await e.key('Enter'); await sleep(150)
  r.hashAfterSecondWithEmptyReason = await e.evalJs('location.hash')
  out.C_v1_two_press = r
}
// D · V2 OA-11 end-time field: every Tab stop inside it, ring or not, at 640.
{
  await width(640)
  await e.nav(`file://${D(2)}/frames-card.html#oa-11-ready`, 400)
  await e.evalJs(`(()=>{const st=document.createElement('style'); st.textContent='section[data-inv]:not([data-inv="OA-11/ready"]){display:none!important}'; document.head.appendChild(st); const f=document.getElementById('oa-11-ready-apo-expiry'); f.focus(); return 0})()`)
  const stops = []
  for (let i = 0; i < 8; i++) {
    const s = await e.evalJs(`(()=>{const a=document.activeElement; const cs=getComputedStyle(a); return {el:a.tagName+'#'+a.id, outline: cs.outlineStyle+' '+cs.outlineWidth, fv: a.matches(':focus-visible')}})()`)
    s.shot = await crop(`v2-OA-11-ready-endtime-stop${i}`, '#oa-11-ready-apo-expiry', 16)
    stops.push(s)
    if (!s.el.includes('expiry')) break
    await e.key('Tab')
  }
  out.D_v2_oa11_datetime = stops
}
// E · V1 FU-1/many jump list at 320.
{
  await width(320)
  await e.nav(`file://${D(1)}/lastinch.html#FU-1--many`, 300)
  out.E_v1_jumplist_320 = await e.evalJs(`(()=>{ const links=[...document.querySelectorAll('#FU-1--many nav a, #FU-1--many .jump a, #FU-1--many a[href^="#"]')].slice(0,14); return links.map(a=>{ const rs=[...a.getClientRects()]; const b=a.getBoundingClientRect(); const at=document.elementFromPoint(b.left+b.width/2, b.top+b.height/2); return { text:a.textContent.trim(), lines: rs.length, h: Math.round(b.height), centreHitsSelf: !!at && (at===a||a.contains(at)) } }) })()`)
  out.E_shot = await crop('v1-FU-1-many-jumplist-320', '#FU-1--many nav, #FU-1--many ul', 8)
}
// F · V3 closed select on AP-3/ready at 320 and 1280.
for (const w of [320, 1280]) {
  await width(w)
  await e.nav(`file://${D(3)}/AP-3--ready.html?w=${w}`, 300)
  out['F_v3_select_' + w] = await e.evalJs(`(()=>{const s=document.getElementById('ans-ap-0c74-o'); const o=s.options[s.selectedIndex]; return { chosenText: o ? o.text : null, boxW: Math.round(s.getBoundingClientRect().width), echo: (document.querySelector('[data-echo="ans-ap-0c74-o"]')||{}).textContent }})()`)
  out['F_shot_' + w] = await crop(`v3-AP-3-ready-select-${w}`, '#ans-ap-0c74-o', 40)
}
await e.close()
fs.writeFileSync(path.join(HERE, 'data', 'disputes.json'), JSON.stringify(out, null, 1))
console.log(JSON.stringify(out, null, 1))
