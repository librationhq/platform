// The stress lens, driven in the engine: what a slip does to a hold.
// For each variant, on AP-3/ready (the reference ceremony) and the OA-12 and FU-2 holds:
//  - Enter tapped, Enter held with auto-repeat, Space released early, pointer released early, pointer leaving the button
//  - a reason of spaces or of a zero-width space: does the hold arm?
//  - the R-29 route: a double tap, a held Enter, and the designed two presses
import { writeFileSync } from 'node:fs'
import { startEngine, HELPERS } from './cdp.mjs'
import { setTimeout as sleep } from 'node:timers/promises'

const ROOT = '[scratch]/design/console'
const OUT = `${ROOT}/judgments/stress`
const url = (v, frame) => v === 1 ? `file://${ROOT}/variant-1/${{ 'AP-3': 'appeal-room', 'OA-12': 'handoffs', 'FU-2': 'lastinch', 'OA-10': 'correction-room' }[frame.split('/')[0]]}.html#${frame.replace('/', '--')}`
  : v === 2 ? `file://${ROOT}/variant-2/${{ 'AP-3': 'frames-appeals', 'OA-12': 'frames-handoffs', 'FU-2': 'frames-followups', 'OA-10': 'frames-card' }[frame.split('/')[0]]}.html`
  : `file://${ROOT}/variant-3/${frame.replace('/', '--')}.html`

const results = []
const e = await startEngine('stress')
await e.width(1280); await e.scheme('dark')

async function open(v, frame) {
  await e.go('about:blank', 30); await e.go(url(v, frame), 400); await e.evalJs(HELPERS)
  await e.evalJs(`window.__start = location.href; window.__said = []; new MutationObserver(m => { for (const r of m) { const t = r.target.nodeType === 3 ? r.target.parentElement : r.target; if (t && t.closest && t.closest('[role=status],[aria-live],[data-holdsay]')) window.__said.push((t.closest('[role=status],[aria-live],[data-holdsay]').textContent||'').trim().slice(0,160)) } }).observe(document.body, { subtree: true, childList: true, characterData: true }); 1`)
}
const sel = (frame) => `document.querySelector('[data-inv="${frame}"]')`
async function holdInfo(frame) {
  return e.evalJs(`(() => { const s = ${sel(frame)}; const b = s && s.querySelector('[data-ceremony="hold"]'); if (!b) return null; b.scrollIntoView({block:'center'}); const r = b.getBoundingClientRect();
    return { id: b.id, label: (b.textContent||'').replace(/\\s+/g,' ').trim().slice(0,140), ariaDisabled: b.getAttribute('aria-disabled'), x: r.left + r.width/2, y: r.top + r.height/2 } })()`)
}
async function focusHold(frame) { return e.evalJs(`(() => { const b = ${sel(frame)}.querySelector('[data-ceremony="hold"]'); b.focus(); return document.activeElement === b })()`) }
async function committed() {
  return e.evalJs(`(() => ({ moved: location.href !== window.__start, href: location.href.split('/').pop(), completedSaid: [...document.querySelectorAll('[data-holdsay]')].some(x => /completed/i.test(x.textContent)), said: window.__said.slice(-3) }))()`)
}
async function enterHeld(ms) {
  await e.key('Enter', 'Enter', 13, 'down')
  const t0 = Date.now(); await sleep(500)
  while (Date.now() - t0 < ms) { await e.key('Enter', 'Enter', 13, 'down', { autoRepeat: true }); await sleep(33) }
  await e.key('Enter', 'Enter', 13, 'up')
}
async function spaceFor(ms) { await e.key(' ', 'Space', 32, 'down'); await sleep(ms); await e.key(' ', 'Space', 32, 'up') }
async function pointerFor(info, ms, leaveAt = null) {
  await e.mouse('mouseMoved', info.x, info.y, 0); await e.mouse('mousePressed', info.x, info.y)
  if (leaveAt != null) { await sleep(leaveAt); await e.mouse('mouseMoved', info.x, info.y + 300) ; await sleep(ms - leaveAt); await e.mouse('mouseReleased', info.x, info.y + 300) }
  else { await sleep(ms); await e.mouse('mouseReleased', info.x, info.y) }
}

for (const v of [1, 2, 3]) {
  for (const frame of ['AP-3/ready', 'OA-12/ready', 'OA-10/ready']) {
    const rec = { v, frame, tests: {} }
    // 1. Enter tapped
    await open(v, frame); let h = await holdInfo(frame); rec.hold = h
    if (!h) { rec.missing = true; results.push(rec); continue }
    await focusHold(frame); await e.key('Enter', 'Enter', 13); await sleep(1200); rec.tests.enterTap = await committed()
    // 2. Enter held 1.6 s with auto-repeat
    await open(v, frame); await focusHold(frame); await enterHeld(1600); await sleep(300); rec.tests.enterHeld = await committed()
    // 3. Space released at 400 ms
    await open(v, frame); await focusHold(frame); await spaceFor(400); await sleep(900); rec.tests.spaceEarly = await committed()
    // 4. Space held 1100 ms
    await open(v, frame); await focusHold(frame); await spaceFor(1100); await sleep(300); rec.tests.spaceFull = await committed()
    // 5. pointer released at 400 ms
    await open(v, frame); h = await holdInfo(frame); await pointerFor(h, 400); await sleep(900); rec.tests.pointerEarly = await committed()
    // 6. pointer leaves the button at 300 ms and is released at 1200 ms
    await open(v, frame); h = await holdInfo(frame); await pointerFor(h, 1200, 300); await sleep(300); rec.tests.pointerLeaves = await committed()
    // 7. pointer held 1100 ms
    await open(v, frame); h = await holdInfo(frame); await pointerFor(h, 1100); await sleep(300); rec.tests.pointerFull = await committed()
    // 8. Space-hold then, immediately after it lands, a second Space-hold (a double act)
    await open(v, frame); await focusHold(frame); await spaceFor(1000); await sleep(150)
    rec.tests.afterFirst = await e.evalJs(`(() => { const a = document.activeElement; const holds = [...document.querySelectorAll('[data-ceremony="hold"]')].filter(b => __j.vis(b)); return { focus: a && (a.id || a.tagName) + ' ' + (a.textContent||'').trim().slice(0,80), armedHoldsVisible: holds.filter(b => b.getAttribute('aria-disabled') !== 'true' && !b.disabled).map(b => b.id) } })()`)
    results.push(rec)
  }
  // The reason field: does a reason of spaces, or of a zero-width space, arm the AP-3 hold?
  {
    const frame = 'AP-3/outcome-chosen'
    await open(v, frame)
    const before = await holdInfo(frame)
    const fld = await e.evalJs(`(() => { const s = ${sel(frame)}; const f = [...s.querySelectorAll('input[type=text],input:not([type]),textarea')].find(x => __j.vis(x) && !x.disabled && !x.value); if (!f) return null; f.focus(); return f.id })()`)
    let spaces = null, zw = null, word = null
    if (fld) {
      await e.type('   '); await sleep(100); spaces = (await holdInfo(frame))?.ariaDisabled
      await e.evalJs(`(() => { const f = document.getElementById('${fld}'); f.value=''; f.dispatchEvent(new Event('input',{bubbles:true})); f.focus(); return 1 })()`)
      await e.type('​'); await sleep(100); zw = (await holdInfo(frame))?.ariaDisabled
      await e.evalJs(`(() => { const f = document.getElementById('${fld}'); f.value=''; f.dispatchEvent(new Event('input',{bubbles:true})); f.focus(); return 1 })()`)
      await e.type('Checked the notice log for level 2.'); await sleep(100); word = (await holdInfo(frame))?.ariaDisabled
    }
    const desc = await e.evalJs(`(() => { const b = ${sel(frame)}.querySelector('[data-ceremony="hold"]'); return __j.desc(b) })()`)
    results.push({ v, frame, reasonField: fld, ariaDisabledBefore: before?.ariaDisabled, afterSpaces: spaces, afterZeroWidth: zw, afterWords: word, describedNow: desc })
  }
  // The R-29 route on AP-3/ready
  {
    const frame = 'AP-3/ready'
    const R = { v, frame, r29: {} }
    const findLatch = `(() => { const s = ${sel(frame)}; const b = [...s.querySelectorAll('button')].find(x => /press|latch|without keeping|key down|two presses/i.test(x.textContent) && x.getAttribute('data-ceremony') !== 'hold'); if (!b) return null; b.scrollIntoView({block:'center'}); b.focus(); return { id: b.id, text: b.textContent.trim().slice(0,100), pressed: b.getAttribute('aria-pressed'), expanded: b.getAttribute('aria-expanded') } })()`
    const state = `(() => { const a = document.activeElement; return { focus: a ? (a.tagName + '#' + a.id + ' ' + (a.textContent||'').replace(/\\s+/g,' ').trim().slice(0,100)) : null, moved: location.href !== window.__start, href: location.href.split('/').pop(), completedSaid: [...document.querySelectorAll('[data-holdsay]')].some(x => /completed/i.test(x.textContent)), said: window.__said.slice(-4) } })()`
    // a. one Enter on the route, then a second Enter 1.2 s later (a tired double tap, slow)
    await open(v, frame); R.latch = await e.evalJs(findLatch)
    if (R.latch) {
      if (v === 2) { // the toggle turns the latch on; the hold itself takes the presses
        await e.key('Enter', 'Enter', 13); await sleep(200)
        R.latchOn = await e.evalJs(`(() => { const s = ${sel(frame)}; const h = s.querySelector('[data-ceremony="hold"]'); h.focus(); return h.hasAttribute('data-latched') })()`)
      } else { await e.key('Enter', 'Enter', 13) }
      await sleep(300); R.r29.after1 = await e.evalJs(state)
      await sleep(900); R.r29.after1200 = await e.evalJs(state)
      await e.key('Enter', 'Enter', 13); await sleep(400); R.r29.secondEnter = await e.evalJs(state)
      // b. Enter held with auto-repeat for 1.6 s on the route
      await open(v, frame); await e.evalJs(findLatch)
      if (v === 2) { await e.key('Enter', 'Enter', 13); await sleep(200); await e.evalJs(`${sel(frame)}.querySelector('[data-ceremony="hold"]').focus(); 1`) }
      await enterHeld(1600); await sleep(300); R.r29.enterHeld = await e.evalJs(state)
      // c. a quick double tap (two Enters 150 ms apart), then nothing
      await open(v, frame); await e.evalJs(findLatch)
      if (v === 2) { await e.key('Enter', 'Enter', 13); await sleep(200); await e.evalJs(`${sel(frame)}.querySelector('[data-ceremony="hold"]').focus(); 1`) }
      await e.key('Enter', 'Enter', 13); await sleep(150); await e.key('Enter', 'Enter', 13); await sleep(1500); R.r29.doubleTap = await e.evalJs(state)
    }
    results.push(R)
  }
}
await e.close()
writeFileSync(`${OUT}/data/stress-holds.json`, JSON.stringify(results, null, 1))
console.log(JSON.stringify(results, null, 1))
