// Judge (access lens) engine run. Extended from scratchpad/tools/browser-drive-proof.mjs.
// One Chrome Headless Shell process (single-process, as this sandbox allows), driven over DevTools.
// Usage: node engine.mjs <shell> <axe.min.js> <variant folder> <out folder> <shots folder> [page filter regex]
// For every page of the variant (pages/*.html, index.html, states.html):
//   dark 1280 / 640 / 320 and light 1280 / 320: axe (wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa), overflow,
//   control sizes, a viewport screenshot;
//   dark 320: the keyboard walk from the top (click at the page's top-left corner, then Tab), with ring,
//   on-screen and covered checks at each stop, then Shift+Tab back; where focus rests on load;
//   the accessibility tree read in order (what a screen reader meets); headings, landmarks, live regions,
//   fields; text with scripts off against text with scripts on; WCAG 1.4.12 text spacing at 320.
import { spawn } from 'node:child_process'
import { readFileSync, existsSync, mkdirSync, writeFileSync, readdirSync } from 'node:fs'
import { join, basename, resolve } from 'node:path'
import { setTimeout as sleep } from 'node:timers/promises'

const [, , shell, axePath, variantDir, outDir, shotsDir, filter] = process.argv
const axeSrc = readFileSync(axePath, 'utf8')
mkdirSync(outDir, { recursive: true }); mkdirSync(shotsDir, { recursive: true }); mkdirSync(join(outDir, 'ax'), { recursive: true })
const profile = `${process.env.TMPDIR}/judgeacc${process.pid}`
mkdirSync(profile, { recursive: true })
const child = spawn(shell, ['--headless', '--disable-gpu', '--no-sandbox', '--single-process', '--no-zygote', '--remote-debugging-port=0', `--user-data-dir=${profile}`, '--hide-scrollbars', 'about:blank'],
  { env: { ...process.env, MAC_CHROMIUM_TMPDIR: process.env.TMPDIR }, stdio: ['ignore', 'ignore', 'pipe'] })
let err = ''; child.stderr.on('data', d => { err += d })
let port
for (let i = 0; i < 150 && !port; i++) { await sleep(100); const f = `${profile}/DevToolsActivePort`; if (existsSync(f)) port = readFileSync(f, 'utf8').split('\n')[0] }
if (!port) { console.log('NO DEBUG PORT', err.slice(0, 600)); child.kill(); process.exit(2) }
const targets = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json()
const ws = new WebSocket(targets.find(t => t.type === 'page').webSocketDebuggerUrl)
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej })
let id = 0; const waiters = new Map(); const evWaiters = []
ws.onmessage = m => {
  const d = JSON.parse(m.data)
  if (d.id && waiters.has(d.id)) { waiters.get(d.id)(d); waiters.delete(d.id) }
  else if (d.method) { for (let i = evWaiters.length - 1; i >= 0; i--) if (evWaiters[i].method === d.method) { evWaiters[i].res(d); evWaiters.splice(i, 1) } }
}
const send = (method, params = {}) => new Promise(res => { const i = ++id; waiters.set(i, res); ws.send(JSON.stringify({ id: i, method, params })) })
const waitEvent = (method, ms = 8000) => new Promise(res => { const w = { method, res }; evWaiters.push(w); setTimeout(() => { const k = evWaiters.indexOf(w); if (k >= 0) { evWaiters.splice(k, 1); res(null) } }, ms) })
const evalJs = async expr => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) return { __error: r.result.exceptionDetails.exception?.description?.slice(0, 300) }; return r.result?.result?.value }
await send('Page.enable')
await send('Accessibility.enable')

async function load(url, { width, scheme, scripts = true }) {
  await send('Emulation.setDeviceMetricsOverride', { width, height: width <= 400 ? 720 : 900, deviceScaleFactor: 1, mobile: width < 500 })
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }, { name: 'prefers-reduced-motion', value: 'no-preference' }] })
  await send('Emulation.setScriptExecutionDisabled', { value: !scripts })
  const ev = waitEvent('Page.loadEventFired')
  await send('Page.navigate', { url })
  await ev
  await sleep(420) // the sealed 260 ms materialise has ended
}
const key = async (shift = false) => {
  const mod = shift ? 8 : 0
  await send('Input.dispatchKeyEvent', { type: 'rawKeyDown', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, modifiers: mod })
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Tab', code: 'Tab', windowsVirtualKeyCode: 9, modifiers: mod })
}
const click = async (x, y) => {
  await send('Input.dispatchMouseEvent', { type: 'mousePressed', x, y, button: 'left', clickCount: 1 })
  await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x, y, button: 'left', clickCount: 1 })
}

const PAGE_HELPERS = `
window.__j = {
  path(e){ if(!e||e===document.body||e===document.documentElement) return e?e.tagName:'null'; const p=[]; while(e&&e.nodeType===1&&e!==document.body){ let i=1,s=e; while((s=s.previousElementSibling)) i++; p.unshift(e.tagName.toLowerCase()+':'+i); e=e.parentElement } return p.join('>') },
  txt(e){ return ((e.getAttribute&&e.getAttribute('aria-label'))||e.innerText||e.value||e.textContent||'').replace(/\\s+/g,' ').trim().slice(0,70) },
  inHeader(e){ return !!(e && e.closest && e.closest('header')) },
  isInline(e){ if(e.tagName!=='A') return false; const cs=getComputedStyle(e); const blk=e.closest('p,li,h1,h2,h3,td,blockquote,div,span[data-w]'); if(!blk) return false; const own=(e.textContent||'').trim().length; const all=(blk.textContent||'').trim().length; return all > own + 8 },
  tabbables(){ const sel='a[href],button,input:not([type=hidden]),textarea,select,summary,[tabindex]'; return [...document.querySelectorAll(sel)].filter(e=>{ if(e.disabled) return false; if(e.tabIndex<0) return false; if(e.closest('[inert]')) return false; const d=e.closest('details'); if(d && !d.open && e.tagName!=='SUMMARY' ) { if(!(e.parentElement===d)) return false } if(e.tagName==='SUMMARY' && e.parentElement.tagName!=='DETAILS') return false; const r=e.getClientRects(); if(!r.length) return false; const cs=getComputedStyle(e); if(cs.visibility==='hidden') return false; return true }) },
}; 0`

async function pageFacts() {
  return evalJs(`(() => { ${''}
    const j = window.__j
    const hs = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6,[role=heading]')].map(h => ({ l: +(h.getAttribute('aria-level') || h.tagName[1] || 0), t: j.txt(h), hidden: !h.getClientRects().length, inClosedDetails: !!(h.closest('details:not([open])')) }))
    const live = [...document.querySelectorAll('[aria-live],[role=status],[role=alert],[role=log]')].map(e => ({ role: e.getAttribute('role'), live: e.getAttribute('aria-live'), t: j.txt(e), focusable: e.tabIndex >= -1 && e.hasAttribute('tabindex') }))
    const fields = [...document.querySelectorAll('input:not([type=hidden]),textarea,select')].map(f => {
      const lab = f.labels && f.labels.length ? [...f.labels].map(l => j.txt(l)).join(' | ') : (f.getAttribute('aria-labelledby') ? f.getAttribute('aria-labelledby').split(/\\s+/).map(i => { const e = document.getElementById(i); return e ? j.txt(e) : '!MISSING ' + i }).join(' ') : (f.getAttribute('aria-label') || ''))
      const desc = (f.getAttribute('aria-describedby') || '').split(/\\s+/).filter(Boolean).map(i => { const e = document.getElementById(i); return e ? (e.hidden ? '[hidden] ' : '') + j.txt(e) : '!MISSING ' + i })
      return { tag: f.tagName.toLowerCase(), type: f.type, id: f.id, label: lab, desc, invalid: f.getAttribute('aria-invalid'), required: f.required, readonly: f.readOnly, disabled: f.disabled, autocomplete: f.getAttribute('autocomplete'), inputmode: f.getAttribute('inputmode'), value: (f.value || '').slice(0, 40), autofocus: f.autofocus, inClosedDetails: !!f.closest('details:not([open])') }
    })
    const details = [...document.querySelectorAll('details')].map(d => ({ open: d.open, summary: j.txt(d.querySelector('summary') || d), inner: (d.innerText || '').replace(/\\s+/g, ' ').length }))
    const landmarks = [...document.querySelectorAll('header,main,footer,nav,aside,section[aria-label],section[aria-labelledby],[role=region],[role=note],[role=banner],[role=contentinfo],[role=navigation],form[aria-label],form[aria-labelledby]')].map(e => e.tagName.toLowerCase() + (e.getAttribute('role') ? '[' + e.getAttribute('role') + ']' : '') + ':' + (e.getAttribute('aria-label') || (e.getAttribute('aria-labelledby') ? e.getAttribute('aria-labelledby').split(/\\s+/).map(i => { const x = document.getElementById(i); return x ? j.txt(x) : '!MISSING' }).join(' ') : '')))
    const buttons = [...document.querySelectorAll('button')].map(b => ({ t: j.txt(b), type: b.type, disabled: b.disabled, ariaDisabled: b.getAttribute('aria-disabled'), hidden: !b.getClientRects().length }))
    const ae = document.activeElement
    const firstWords = (document.body.innerText || '').replace(/\\s+/g, ' ').trim().slice(0, 80)
    const dir = document.documentElement.getAttribute('dir'), lang = document.documentElement.getAttribute('lang')
    const langs = [...document.querySelectorAll('[lang]')].map(e => e.getAttribute('lang')).filter((v, i, a) => a.indexOf(v) === i)
    const tels = [...document.querySelectorAll('a[href^="tel:"]')].map(a => j.txt(a))
    const ext = [...document.querySelectorAll('[src],[href],[action]')].map(e => e.getAttribute('src') || e.getAttribute('href') || e.getAttribute('action')).filter(u => /^(https?:)?\\/\\//.test(u))
    return { title: document.title, h: hs, h1: hs.filter(h => h.l === 1).length, live, fields, details, landmarks, buttons, dir, lang, langs, tels, ext,
      focusOnLoad: ae && ae !== document.body ? { tag: ae.tagName, t: j.txt(ae), inHeader: j.inHeader(ae), beforeMainHeader: !!document.querySelector('header') && !j.inHeader(ae) } : null,
      firstWords, bodyText: (document.body.innerText || '').replace(/\\s+/g, ' ').trim() }
  })()`)
}

async function sizesAndOverflow() {
  return evalJs(`(() => { const j = window.__j
    const de = document.documentElement
    const over = de.scrollWidth > innerWidth + 0.5
    const wide = over ? [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); return r.right > innerWidth + 0.5 && r.width > 0 }).slice(0, 5).map(e => e.tagName + '.' + e.className + ' ' + Math.round(e.getBoundingClientRect().right)) : []
    const small = j.tabbables().map(e => { const r = e.getBoundingClientRect(); return { e, w: r.width, h: r.height } }).filter(x => x.w < 24 || x.h < 24).map(x => ({ tag: x.e.tagName, t: j.txt(x.e), w: Math.round(x.w), h: Math.round(x.h), inline: j.isInline(x.e), proto: !!x.e.closest('.proto,.proto-alt,[aria-label^=Prototype]') }))
    const tels = [...document.querySelectorAll('a[href^="tel:"]')].map(e => { const r = e.getBoundingClientRect(); return { t: j.txt(e), w: Math.round(r.width), h: Math.round(r.height), inHeader: j.inHeader(e), inline: j.isInline(e) } })
    return { scrollWidth: de.scrollWidth, innerWidth, over, wide, small, tels, height: de.scrollHeight }
  })()`)
}

async function runAxe() {
  await evalJs(axeSrc + '; 0')
  return evalJs(`axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa'] }, resultTypes: ['violations','incomplete'] }).then(r => ({
    v: r.violations.map(x => ({ id: x.id, n: x.nodes.length, impact: x.impact, nodes: x.nodes.slice(0, 4).map(n => ({ t: n.target.join(' '), why: (n.failureSummary || '').slice(0, 220) })) })),
    i: r.incomplete.map(x => ({ id: x.id, n: x.nodes.length, nodes: x.nodes.slice(0, 6).map(n => ({ t: n.target.join(' '), why: ((n.any[0] || n.all[0] || n.none[0] || {}).message || '').slice(0, 200), data: (n.any[0] || {}).data ? JSON.stringify((n.any[0] || {}).data).slice(0, 200) : '' })) })),
    contrastRun: true }))`)
}

async function walk() {
  // start from the top: a click on the page's top-left corner sets the navigation starting point there
  await evalJs(`scrollTo(0,0); 0`)
  await click(3, 3)
  const stops = []; const seen = new Set()
  for (let k = 0; k < 90; k++) {
    await key(false)
    const s = await evalJs(`(() => { const j = window.__j; const e = document.activeElement; if (!e || e === document.body) return { body: true }
      const r = e.getBoundingClientRect(); const cs = getComputedStyle(e)
      const cx = Math.min(Math.max(r.left + r.width / 2, 0), innerWidth - 1), cy = Math.min(Math.max(r.top + Math.min(r.height, 40) / 2, 0), innerHeight - 1)
      const hit = document.elementFromPoint(cx, cy)
      return { p: j.path(e), tag: e.tagName, t: j.txt(e), w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top), bottom: Math.round(r.bottom),
        onScreen: r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth,
        covered: !(hit && (hit === e || e.contains(hit) || hit.contains(e))),
        ring: cs.outlineStyle + ' ' + cs.outlineWidth + ' ' + cs.outlineColor + ' off ' + cs.outlineOffset, fv: e.matches(':focus-visible'),
        inline: j.isInline(e), inHeader: j.inHeader(e), proto: !!e.closest('.proto,.proto-alt,[aria-label^=Prototype]') } })()`)
    if (s.body) { if (stops.length) break; else continue }
    if (seen.has(s.p)) break
    seen.add(s.p); stops.push(s)
  }
  const order = await evalJs(`(() => { const j = window.__j; const ps = ${JSON.stringify(stops.map(s => s.p))}; const els = ps.map(p => { let e = document.body; for (const seg of p.split('>')) { const [t, i] = seg.split(':'); e = e.children[+i - 1]; if (!e) return null } return e }); let bad = []; for (let i = 1; i < els.length; i++) if (els[i - 1] && els[i] && (els[i - 1].compareDocumentPosition(els[i]) & Node.DOCUMENT_POSITION_PRECEDING)) bad.push(i); const all = j.tabbables().length; return { outOfOrder: bad, tabbable: all } })()`)
  // Shift+Tab back from the last stop: the reverse path must be the forward path reversed
  const back = []
  for (let k = 0; k < Math.min(stops.length + 2, 90); k++) {
    await key(true)
    const p = await evalJs(`(() => { const e = document.activeElement; return (!e || e === document.body) ? 'BODY' : window.__j.path(e) })()`)
    if (p === 'BODY') break
    back.push(p)
    if (back.length >= stops.length) break
  }
  return { stops, order, back }
}

function axReading(nodes) {
  const byId = new Map(nodes.map(n => [n.nodeId, n]))
  const root = nodes[0]
  const out = []
  const SKIP = new Set(['generic', 'none', 'InlineTextBox', 'LineBreak', 'RootWebArea', 'paragraph', 'LayoutTable', 'group', 'presentation'])
  const walkN = (n, depth) => {
    if (!n) return
    const role = n.role?.value, name = (n.name?.value || '').replace(/\s+/g, ' ').trim()
    if (!n.ignored) {
      if (role === 'StaticText') { if (name) out.push(name) }
      else if (!SKIP.has(role)) {
        const props = Object.fromEntries((n.properties || []).map(p => [p.name, p.value?.value]))
        let tag = `[${role}${props.level ? ' ' + props.level : ''}${props.expanded !== undefined ? (props.expanded ? ' expanded' : ' collapsed') : ''}${props.disabled ? ' disabled' : ''}${props.invalid && props.invalid !== 'false' ? ' invalid' : ''}${props.live ? ' live=' + props.live : ''}${props.required ? ' required' : ''}${props.focused ? ' FOCUSED' : ''}]`
        const desc = (n.description?.value || '').replace(/\s+/g, ' ').trim()
        out.push(`${tag} ${name}${desc ? '  {described: ' + desc + '}' : ''}`)
        // controls and headings speak their name; do not repeat their text children
        if (['link', 'button', 'heading', 'textbox', 'DisclosureTriangle', 'checkbox', 'radio', 'combobox', 'image'].includes(role)) return
      }
    }
    for (const c of n.childIds || []) walkN(byId.get(c), depth + 1)
  }
  walkN(root, 0)
  return out
}

const files = [...readdirSync(join(variantDir, 'pages')).filter(f => f.endsWith('.html')).sort().map(f => join(variantDir, 'pages', f)), join(variantDir, 'index.html'), join(variantDir, 'states.html')]
  .filter(f => !filter || new RegExp(filter).test(basename(f)))
const CFG = [{ k: 'd1280', width: 1280, scheme: 'dark' }, { k: 'd640', width: 640, scheme: 'dark' }, { k: 'd320', width: 320, scheme: 'dark' }, { k: 'l1280', width: 1280, scheme: 'light' }, { k: 'l320', width: 320, scheme: 'light' }]
const results = {}
const t0 = Date.now()
for (const f of files) {
  const name = basename(f, '.html')
  const url = 'file://' + resolve(f)
  const R = { cfg: {} }
  try {
    for (const c of CFG) {
      await load(url, c)
      await evalJs(PAGE_HELPERS)
      const so = await sizesAndOverflow()
      const ax = await runAxe()
      const shot = await send('Page.captureScreenshot', { format: 'png' })
      if (shot.result?.data) writeFileSync(join(shotsDir, `${name}@${c.k}.png`), Buffer.from(shot.result.data, 'base64'))
      R.cfg[c.k] = { ...so, axe: ax }
      if (c.k === 'd320') {
        R.facts = await pageFacts()
        const tree = await send('Accessibility.getFullAXTree', {})
        const reading = axReading(tree.result?.nodes || [])
        writeFileSync(join(outDir, 'ax', name + '.txt'), reading.join('\n') + '\n')
        // full-page screenshot at 320 dark for the reading of length
        const full = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: true })
        if (full.result?.data) writeFileSync(join(shotsDir, `${name}@d320-full.png`), Buffer.from(full.result.data, 'base64'))
        R.walk = await walk()
      }
    }
    // scripts off: the same words?
    await load(url, { width: 320, scheme: 'dark', scripts: false })
    await evalJs(PAGE_HELPERS)
    const off = await evalJs(`(document.body.innerText||'').replace(/\\s+/g,' ').trim()`)
    const on = R.facts?.bodyText || ''
    R.scriptsOff = { same: off === on, onlyOn: on.length - off.length }
    if (off !== on) { const a = new Set(on.split(/(?<=[.!?…])\s+/)), b = new Set(off.split(/(?<=[.!?…])\s+/)); R.scriptsOff.missingWithout = [...a].filter(x => !b.has(x)).slice(0, 6); R.scriptsOff.extraWithout = [...b].filter(x => !a.has(x)).slice(0, 6) }
    await send('Emulation.setScriptExecutionDisabled', { value: false })
    // WCAG 1.4.12 text spacing, at 320, dark
    await load(url, { width: 320, scheme: 'dark' })
    await evalJs(PAGE_HELPERS)
    R.spacing = await evalJs(`(() => { const s = document.createElement('style'); s.textContent = '*{line-height:1.5 !important;letter-spacing:.12em !important;word-spacing:.16em !important} p{margin-bottom:2em !important}'; document.head.appendChild(s); return new Promise(r => requestAnimationFrame(() => requestAnimationFrame(() => { const de = document.documentElement; const clipped = [...document.querySelectorAll('body *')].filter(e => { const cs = getComputedStyle(e); return (cs.overflow !== 'visible' || cs.overflowX !== 'visible' || cs.overflowY !== 'visible') && (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) && e.clientWidth > 0 && !['TEXTAREA', 'INPUT'].includes(e.tagName) }).slice(0, 5).map(e => e.tagName + '.' + e.className); r({ over: de.scrollWidth > innerWidth + 0.5, scrollWidth: de.scrollWidth, clipped }) }))) })()`)
  } catch (e) { R.error = String(e).slice(0, 300) }
  results[name] = R
  process.stdout.write(`${name} `)
}
writeFileSync(join(outDir, 'engine.json'), JSON.stringify({ ua: await evalJs('navigator.userAgent'), ran: new Date().toISOString(), seconds: Math.round((Date.now() - t0) / 1000), results }, null, 1))
console.log('\nDONE', Object.keys(results).length, 'pages in', Math.round((Date.now() - t0) / 1000), 's')
ws.close(); child.kill()
