// Variant 2's live room (index.html), driven as the operator under stress: lost replies, a second press,
// a session that ends mid-act, a reason of spaces. Records what the screen says and whether a hold is armed.
import { writeFileSync } from 'node:fs'
import { startEngine, HELPERS } from './cdp.mjs'
import { setTimeout as sleep } from 'node:timers/promises'
const ROOT = '[scratch]/design/console'
const URL = `file://${ROOT}/variant-2/index.html`
const e = await startEngine('live2')
await e.width(1280); await e.scheme('dark')
const out = {}
async function fresh() { await e.go('about:blank', 30); await e.go(URL, 700); await e.evalJs(HELPERS) }
const setReply = (v) => e.evalJs(`(() => { const s = document.getElementById('reply'); s.value = '${v}'; s.dispatchEvent(new Event('change', {bubbles:true})); return s.value })()`)
const rootSel = (p) => `document.querySelector('[data-act-root="${p}"]')`
const snap = (p) => e.evalJs(`(() => { const r = ${rootSel(p)}; const h = document.querySelector('[data-hold="${p}"]'); const a = document.activeElement;
  return { exists: !!r, text: r ? r.innerText.replace(/\\n+/g,' ⏎ ').slice(0, 1400) : null, hold: h ? { ariaDisabled: h.getAttribute('aria-disabled'), disabled: h.disabled, desc: __j.desc(h).slice(0,300) } : null,
    inputs: r ? [...r.querySelectorAll('input,textarea,select')].map(i => (i.type||i.tagName)+':'+(i.type==='radio'?(i.checked?'checked:':'')+i.value:i.value)+(i.disabled?':disabled':'')) : null,
    buttons: r ? [...r.querySelectorAll('button')].map(b => b.textContent.trim().slice(0,70) + (b.getAttribute('aria-disabled')==='true'?' [aria-disabled]':'')) : null,
    focus: a ? (a.tagName + '#' + a.id + ' ' + (a.textContent||'').replace(/\\s+/g,' ').trim().slice(0,90)) : null } })()`)
const pageText = (sel) => e.evalJs(`(() => { const x = document.querySelector('${sel}'); return x ? x.innerText.replace(/\\n+/g,' ⏎ ').slice(0, 1500) : null })()`)
async function chooseRadio(p, re) { return e.evalJs(`(() => { const r = ${rootSel(p)}; const x = [...r.querySelectorAll('input[type=radio]')].find(i => ${re}.test(i.value)); if (!x) return null; x.focus(); x.click(); return x.value })()`) }
async function typeInto(p, re, text) {
  const id = await e.evalJs(`(() => { const r = ${rootSel(p)}; const x = [...r.querySelectorAll('input:not([type=radio]):not([type=checkbox]),textarea,select')].find(i => ${re}.test(i.id + ' ' + (i.getAttribute('data-field')||''))); if (!x) return null; x.focus(); return x.id })()`)
  if (id) await e.type(text)
  await sleep(80); return id
}
async function hold(p, ms = 1000) {
  const ok = await e.evalJs(`(() => { const h = document.querySelector('[data-hold="${p}"]'); if (!h) return false; h.focus(); return document.activeElement === h })()`)
  await e.key(' ', 'Space', 32, 'down'); await sleep(ms); await e.key(' ', 'Space', 32, 'up'); return ok
}

// L1 · walk 1: the contested handling answered "wrong", and the reply is lost
await fresh(); await setReply('lost')
out.L1_before = await snap('L-ap-0101-act')
out.L1_choice = await chooseRadio('L-ap-0101-act', /wrong/)
out.L1_reason = await typeInto('L-ap-0101-act', /reason/, 'The north ramp entrance is on campus land; the verdict was wrong.')
out.L1_ready = await snap('L-ap-0101-act')
await hold('L-ap-0101-act'); await sleep(250); out.L1_sending = await snap('L-ap-0101-act')
await sleep(1200); out.L1_after = await snap('L-ap-0101-act')

// L1b · the same with an ok reply: what the screen says is now owed
await fresh(); await setReply('ok')
await chooseRadio('L-ap-0101-act', /wrong/); await typeInto('L-ap-0101-act', /reason/, 'The north ramp entrance is on campus land; the verdict was wrong.')
await hold('L-ap-0101-act'); await sleep(250); out.L1b_sending = await snap('L-ap-0101-act')
// a second Space-hold while it is sending
await hold('L-ap-0101-act', 1000); await sleep(900)
out.L1b_done = await pageText('[aria-label], section'); out.L1b_apcard = await e.evalJs(`(() => { const d = document.getElementById('L-ap-done-res') || document.getElementById('L-ap-done'); const card = d && (d.closest('section') || d.parentElement); return { focus: document.activeElement && (document.activeElement.id + ' ' + document.activeElement.textContent.trim().slice(0,300)), card: card ? card.innerText.replace(/\\n+/g,' ⏎ ').slice(0,1600) : null } })()`)

// L2 · the coverage answer with a lost reply
await fresh(); await setReply('lost')
await chooseRadio('L-ap-0102-act', /should_have_been/); await typeInto('L-ap-0102-act', /reason/, 'The level 2 list missed her; Tam was on it.')
await hold('L-ap-0102-act'); await sleep(1300); out.L2_after = await snap('L-ap-0102-act')

// L3 · take a follow-up, then close it, and the close's reply is lost
await fresh(); await setReply('ok')
out.L3_take_before = await snap('L-t-4101-take')
await hold('L-t-4101-take'); await sleep(1300)
out.L3_after_take = await snap('L-t-4101-close')
await setReply('lost')
await typeInto('L-t-4101-close', /reason/, 'Called the Loop Hall desk; she was reached in person.')
await hold('L-t-4101-close'); await sleep(1300); out.L3_close_lost = await snap('L-t-4101-close')

// L4 · claim the handoff whose first deadline was missed; the reply is lost; recover by replay
await fresh(); await setReply('lost')
out.L4_rows = await e.evalJs(`(() => [...document.querySelectorAll('[data-act-root$="-act"][data-act="claim"]')].map(r => { const row = r.closest('.esc') || r.parentElement; return r.getAttribute('data-act-root') + ' :: ' + (row ? row.innerText.replace(/\\n+/g,' ⏎ ').slice(0,500) : '') }))()`)
const missed = await e.evalJs(`(() => { const r = [...document.querySelectorAll('[data-act="claim"]')].find(r => /missed/.test((r.closest('.esc')||r.parentElement).innerText)); return r ? r.getAttribute('data-act-root') : document.querySelector('[data-act="claim"]').getAttribute('data-act-root') })()`)
out.L4_root = missed
await typeInto(missed, /reason/, 'Taking it: nobody owns this follow-through.')
await hold(missed); await sleep(1300); out.L4_lost = await snap(missed)
await setReply('ok')
out.L4_replay = await e.evalJs(`(() => { const b = document.querySelector('[data-replay]'); if (!b) return null; b.focus(); b.click(); return b.textContent.trim() })()`)
await sleep(1300)
out.L4_after_replay = await e.evalJs(`(() => { const rows = [...document.querySelectorAll('.esc')].filter(x => /${'ep-|he-'}/.test(x.innerText)); return rows.map(x => x.innerText.replace(/\\n+/g,' ⏎ ').slice(0,420)) })()`)
out.L4_result = await pageText('#L-ho-done-res')

// L5 · ratify, reply lost
await fresh(); await setReply('lost')
out.L5_doors = await e.evalJs(`[...document.querySelectorAll('[data-disclose]')].map(b => b.getAttribute('data-disclose') + ' :: ' + b.textContent.trim().slice(0,80))`)
const ratDoor = await e.evalJs(`(() => { const b = [...document.querySelectorAll('[data-disclose]')].find(b => /ratif/i.test(b.textContent)); if (!b) return null; b.click(); return b.getAttribute('data-disclose') })()`)
await sleep(200); out.L5_root = ratDoor
if (ratDoor) {
  out.L5_fields = await e.evalJs(`(() => { const r = ${rootSel(ratDoor)}; return r ? [...r.querySelectorAll('input,select,textarea')].map(i => i.id + ':' + (i.type||i.tagName) + ':' + i.value) : null })()`)
  await e.evalJs(`(() => { const r = ${rootSel(ratDoor)}; for (const s of r.querySelectorAll('select')) { s.value = s.options[s.options.length-1].value; s.dispatchEvent(new Event('input',{bubbles:true})); s.dispatchEvent(new Event('change',{bubbles:true})) } const rad = r.querySelector('input[type=radio]'); if (rad) { rad.click() } return 1 })()`)
  for (const [re, t] of [[/issue|class/, 'door will not open'], [/entity|place/, 'bldg-aspen'], [/reason/, 'Read the report; the door is the north entrance.']]) await typeInto(ratDoor, re, t)
  out.L5_ready = await snap(ratDoor)
  await hold(ratDoor); await sleep(1300); out.L5_lost = await snap(ratDoor)
}

// L6 · a reason of spaces, or of a zero-width space, on the coverage answer
await fresh(); await chooseRadio('L-ap-0102-act', /covered/)
await typeInto('L-ap-0102-act', /reason/, '   '); out.L6_spaces = (await snap('L-ap-0102-act')).hold
await e.evalJs(`(() => { const r = ${rootSel('L-ap-0102-act')}; const f = [...r.querySelectorAll('input')].find(i => /reason/.test(i.id)); f.select(); return 1 })()`)
await e.type('​'); out.L6_zw = (await snap('L-ap-0102-act')).hold

// L7 · the session ends mid-act; the same operator signs in again; then another operator
await fresh(); await setReply('session')
await chooseRadio('L-ap-0102-act', /should_have_been/); await typeInto('L-ap-0102-act', /reason/, 'The level 2 list missed her.')
await hold('L-ap-0102-act'); await sleep(1300); out.L7_ended = await snap('L-ap-0102-act')
out.L7_mast = await pageText('.mast')
await setReply('ok')
const signin = async (handle) => { await e.evalJs(`(() => { const f = document.querySelector('form[data-signin]'); if (!f) return null; f.querySelector('[name=handle]').value = '${handle}'; f.querySelector('[name=password]').value = 'fictional-pass'; f.requestSubmit(); return 1 })()`); await sleep(900) }
await signin('dean-rivera'); out.L7_same = await snap('L-ap-0102-act'); out.L7_same_note = await pageText('#L-so')
await e.evalJs(`document.querySelector('[data-signout]')?.click(); 1`); await sleep(300)
out.L7_confirm = await pageText('#L-confirm'); await e.evalJs(`document.querySelector('[data-so-drop]')?.click(); 1`); await sleep(1000)
await signin('ops-lead'); out.L7_other = await snap('L-ap-0102-act'); out.L7_other_note = await pageText('#L-so')

await e.close()
writeFileSync(`${ROOT}/judgments/stress/data/live2.json`, JSON.stringify(out, null, 1))
console.log(JSON.stringify(out, null, 1))
