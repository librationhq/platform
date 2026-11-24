// sweep.mjs — every frame of one variant in the engine at 1280, 640 and 320 CSS px (dark scheme):
// axe-core 4.12.1 with wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa (contrast included), page and frame overflow,
// pointer targets under 24x24 that are not inline text links, a Tab walk (ring present, in view, not covered),
// and a JPEG of the frame. Then 1280 in the light scheme, axe only.
// RUN: node sweep.mjs <1|2|3>   → data/v<n>.jsonl, shots/v<n>/
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { startEngine } from './cdp.mjs'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const V = process.argv[2]
const VDIR = path.join(HERE, '..', `variant-${V}`)
const AXE = fs.readFileSync('[home]', 'utf8')
fs.mkdirSync(path.join(HERE, 'data'), { recursive: true })
const SHOTS = path.join(HERE, 'shots', `v${V}`); fs.mkdirSync(SHOTS, { recursive: true })
const OUT = path.join(HERE, 'data', `v${V}.jsonl`); fs.writeFileSync(OUT, '')

// The frame list, read from the files themselves.
const frames = []
for (const f of fs.readdirSync(VDIR).filter((x) => x.endsWith('.html')).sort()) {
  const s = fs.readFileSync(path.join(VDIR, f), 'utf8')
  for (const m of s.matchAll(/<section[^>]*\bdata-inv="([^"]+)"/g)) frames.push({ file: f, inv: m[1] })
}
const seen = new Set(); const uniq = frames.filter((x) => (seen.has(x.inv) ? false : seen.add(x.inv))).slice(0, +process.argv[3] || 1e9)
console.log(`v${V}: ${uniq.length} frames`)

const PROBE = `window.__s = {
  root(inv){ return document.querySelector('section[data-inv="'+inv+'"]') },
  overflow(inv){ const r=this.root(inv); return { page: document.documentElement.scrollWidth > innerWidth + 1, pageW: document.documentElement.scrollWidth, frame: r ? r.scrollWidth > r.clientWidth + 1 : null } },
  small(inv){ const scope = ${V === '2' ? 'this.root(inv)' : 'document'}; const out=[];
    for (const el of scope.querySelectorAll('a[href],button,input,select,textarea,summary,[tabindex]:not([tabindex="-1"])')) {
      const cs=getComputedStyle(el); if (cs.display==='none'||cs.visibility==='hidden') continue; const r=el.getBoundingClientRect(); if (!r.width||!r.height) continue;
      if (r.width>=24 && r.height>=24) continue;
      if (el.tagName==='A' && cs.display.startsWith('inline')) { let b=el.parentElement; while (b && getComputedStyle(b).display.startsWith('inline')) b=b.parentElement; if (b && (b.textContent||'').trim().length > (el.textContent||'').trim().length + 2) continue }
      if ((el.type==='radio'||el.type==='checkbox') && el.closest('label')) { const lr = el.closest('label').getBoundingClientRect(); if (lr.height>=24) continue }
      out.push({ tag: el.tagName, name: (el.getAttribute('aria-label')||el.textContent||el.value||'').trim().slice(0,50), w: Math.round(r.width), h: Math.round(r.height) }) }
    return out },
  focus(inv){ const e=document.activeElement; if (!e || e===document.body || e===document.documentElement) return { body: true };
    e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); const cs=getComputedStyle(e);
    const ring = (cs.outlineStyle!=='none' && parseFloat(cs.outlineWidth)>0) || (cs.boxShadow && cs.boxShadow!=='none');
    const cx=r.left+Math.min(r.width/2, 10), cy=r.top+Math.min(r.height/2, 10); const at=document.elementFromPoint(Math.max(0,cx),Math.max(0,cy));
    const covered = !!(at && at!==e && !e.contains(at) && !at.contains(e) && !(e.labels && [...e.labels].some(l=>l.contains(at))));
    const inView = r.bottom>0 && r.top<innerHeight && r.right>0 && r.left<innerWidth;
    const r0=this.root(inv); return { tag: e.tagName, id: e.id||'', name: (e.getAttribute('aria-label')||e.textContent||e.value||'').trim().replace(/\\s+/g,' ').slice(0,70), ring, inView, covered, inRoot: r0 ? r0.contains(e) : true } }
}; 0`

const e = await startEngine('v' + V)
const TAGS = "['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']"
let navn = 0
async function open(fr) {
  if (V === '1') {
    const id = fr.inv.replace('/', '--')
    await e.nav(`file://${VDIR}/${fr.file}?n=${++navn}#${id}`, 150)
    const ok = await e.evalJs(`!!document.querySelector('.framebox:target section[data-inv="${fr.inv}"]')`)
    if (!ok) { const real = await e.evalJs(`(document.querySelector('section[data-inv="${fr.inv}"]').closest('article.framebox')||{}).id||''`); if (real) await e.nav(`file://${VDIR}/${fr.file}?n=${++navn}#${real}`, 150) }
  } else if (V === '2') {
    await e.nav(`file://${VDIR}/${fr.file}?n=${++navn}`, 150)
    await e.evalJs(`(()=>{ const st=document.createElement('style'); st.textContent='section[data-inv]:not([data-inv="${fr.inv}"]){display:none!important}'; document.head.appendChild(st); return 0 })()`)
  } else {
    await e.nav(`file://${VDIR}/${fr.file}?n=${++navn}`, 150)
  }
  await e.evalJs(AXE + ';' + PROBE)
}
async function axe(fr) {
  const ctx = V === '2' ? `{ include: [['section[data-inv="${fr.inv}"]']] }` : 'document'
  return e.evalJs(`axe.run(${ctx}, { runOnly: { type: 'tag', values: ${TAGS} }, resultTypes: ['violations','incomplete'] }).then(r => ({ v: r.violations.map(x => ({ id: x.id, n: x.nodes.length, t: x.nodes.slice(0,2).map(n => n.target.join(' ')) })), i: r.incomplete.map(x => x.id) }))`)
}
async function walk(fr) {
  await e.evalJs(`(()=>{ const s=document.createElement('span'); s.tabIndex=-1; s.id='__start'; const host=${V === '2' ? `__s.root('${fr.inv}')` : 'document.body'}; host.insertBefore(s, host.firstChild); s.focus(); return 0 })()`)
  const stops = []; const keys = new Set()
  for (let i = 0; i < 60; i++) {
    await e.key('Tab')
    const f = await e.evalJs(`__s.focus('${fr.inv}')`)
    if (!f || f.body) break
    if (V === '2' && !f.inRoot) break
    const k = f.tag + f.id + f.name; if (keys.has(k) && stops.length > 2) break; keys.add(k)
    stops.push(f)
  }
  return stops
}
async function shot(fr, w) {
  const clip = await e.evalJs(`(()=>{ window.scrollTo(0,0); const r = ${V === '2' ? `__s.root('${fr.inv}')` : 'document.documentElement'}.getBoundingClientRect(); return { x:0, y: Math.max(0, r.top+scrollY), width: innerWidth, height: Math.min(Math.max(r.height,200), 6000), scale: 1 } })()`)
  const r = await e.send('Page.captureScreenshot', { format: 'jpeg', quality: 40, clip, captureBeyondViewport: true })
  if (r.result?.data) fs.writeFileSync(path.join(SHOTS, `${fr.inv.replace('/', '--')}--${w}.jpg`), Buffer.from(r.result.data, 'base64'))
}
const t0 = Date.now()
for (const [w, scheme] of [[1280, 'dark'], [640, 'dark'], [320, 'dark'], [1280, 'light']]) {
  await e.send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: scheme }] })
  await e.send('Emulation.setDeviceMetricsOverride', { width: w, height: 900, deviceScaleFactor: 1, mobile: false })
  for (const fr of uniq) {
    const rec = { inv: fr.inv, file: fr.file, w, scheme }
    try {
      await open(fr)
      rec.axe = await axe(fr)
      if (scheme === 'dark') {
        rec.overflow = await e.evalJs(`__s.overflow('${fr.inv}')`)
        rec.small = await e.evalJs(`__s.small('${fr.inv}')`)
        await shot(fr, w)
        const st = await walk(fr)
        rec.tab = { n: st.length, noRing: st.filter((s) => !s.ring).map((s) => s.tag + ':' + s.name), covered: st.filter((s) => s.covered).map((s) => s.tag + ':' + s.name), outOfView: st.filter((s) => !s.inView).length }
      }
    } catch (err) { rec.error = String(err).slice(0, 200) }
    fs.appendFileSync(OUT, JSON.stringify(rec) + '\n')
  }
  console.log(`v${V} ${w} ${scheme} done at ${Math.round((Date.now() - t0) / 1000)}s`)
}
await e.close()
console.log('ended engine')
