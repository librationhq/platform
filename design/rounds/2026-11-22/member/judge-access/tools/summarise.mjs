// Summarise one variant's engine.json for the access lens. Usage: node summarise.mjs <engine.json> <jsdom.json>
import { readFileSync } from 'node:fs'
const E = JSON.parse(readFileSync(process.argv[2], 'utf8'))
const J = JSON.parse(readFileSync(process.argv[3], 'utf8'))
const R = E.results
const pages = Object.keys(R)
const statePages = pages.filter(p => /^M-/.test(p))
const say = (...a) => console.log(...a)
say(`engine: ${E.ua}`)
say(`ran ${E.ran} · ${pages.length} pages (${statePages.length} state pages + board + list) · ${E.seconds}s`)
const errs = pages.filter(p => R[p].error); if (errs.length) say('ERRORS', errs.map(p => p + ': ' + R[p].error))
// axe in the engine
for (const c of ['d1280', 'd640', 'd320', 'l1280', 'l320']) {
  const vio = {}, inc = {}, overflow = [], small = [], noContrast = []
  for (const p of pages) {
    const x = R[p].cfg?.[c]; if (!x) continue
    for (const v of x.axe?.v || []) (vio[v.id] = vio[v.id] || []).push(p + `(${v.n})`)
    for (const v of x.axe?.i || []) (inc[v.id] = inc[v.id] || []).push([p, v])
    if (x.over) overflow.push(p + ' ' + x.scrollWidth + ' ' + x.wide.join(';'))
    for (const s of x.small || []) if (!s.inline && !s.proto) small.push(`${p}: ${s.tag} "${s.t}" ${s.w}x${s.h}`)
  }
  say(`\n[${c}] axe violations: ${Object.keys(vio).length ? JSON.stringify(vio) : 'none'}`)
  const incSum = Object.fromEntries(Object.entries(inc).map(([k, v]) => [k, `${v.length} pages, ${v.reduce((a, [, x]) => a + x.n, 0)} nodes`]))
  say(`[${c}] axe incomplete: ${JSON.stringify(incSum)}`)
  const reasons = {}
  for (const [k, v] of Object.entries(inc)) for (const [p, x] of v) for (const n of x.nodes) { const key = k + ' :: ' + n.why.replace(/[0-9.]+:1/g, 'N:1').replace(/#[0-9a-f]{6}/g, '#x').slice(0, 120); (reasons[key] = reasons[key] || new Set()).add(n.t.replace(/:nth-child\(\d+\)/g, '').slice(0, 60)) }
  for (const [k, s] of Object.entries(reasons)) say(`   incomplete: ${k}  ⟶ e.g. ${[...s].slice(0, 6).join(' | ')}`)
  say(`[${c}] horizontal overflow: ${overflow.length ? overflow.join(' ; ') : 'none'}`)
  say(`[${c}] controls under 24x24 (not inline in a sentence, not prototype scaffolding): ${small.length ? small.join(' ; ') : 'none'}`)
  const smallInline = pages.flatMap(p => (R[p].cfg?.[c]?.small || []).filter(s => s.inline && !s.proto).map(s => `${p}: "${s.t}" ${s.w}x${s.h}`))
  if (c === 'd320') say(`[${c}] inline links under 24px tall (exempt as links inside a sentence): ${smallInline.length} e.g. ${smallInline.slice(0, 8).join(' ; ')}`)
}
// numbers in the standing line
const telH = {}; for (const p of statePages) for (const t of R[p].cfg?.d320?.tels || []) if (t.inHeader) { const k = t.t; telH[k] = telH[k] || []; telH[k].push(t.h) }
say(`\nstanding-line numbers at 320 (height px, min/max): ${JSON.stringify(Object.fromEntries(Object.entries(telH).map(([k, v]) => [k, [Math.min(...v), Math.max(...v), v.length + ' pages']])))}`)
const telInline = {}; for (const p of statePages) for (const t of R[p].cfg?.d320?.tels || []) if (!t.inHeader) { const k = t.h < 24 ? 'under24' : t.h < 44 ? '24to43' : '44plus'; (telInline[k] = telInline[k] || []).push(p + ' ' + t.t + ' ' + t.w + 'x' + t.h) }
say(`numbers in the page body at 320 by height: ${JSON.stringify(Object.fromEntries(Object.entries(telInline).map(([k, v]) => [k, v.length + ' e.g. ' + v.slice(0, 5).join(' | ')])))}`)
// keyboard walk
const noRing = [], off = [], cov = [], ooo = [], backBad = [], missing = [], firstStop = {}
for (const p of pages) {
  const w = R[p].walk; if (!w) continue
  for (const s of w.stops) {
    const [st, wd] = s.ring.split(' ')
    if (st === 'none' || parseFloat(wd) < 2) noRing.push(`${p}: ${s.tag} "${s.t}" ${s.ring}`)
    if (!s.onScreen) off.push(`${p}: ${s.tag} "${s.t}"`)
    if (s.covered && s.onScreen) cov.push(`${p}: ${s.tag} "${s.t}"`)
  }
  if (w.order.outOfOrder.length) ooo.push(p + ' ' + w.order.outOfOrder.join(','))
  const fwd = w.stops.map(s => s.p)
  // the walk ends when Tab wraps back to the first stop; Shift+Tab from there must meet every stop in reverse
  const rev = [...fwd].reverse()
  const back = w.back
  const same = back.length === rev.length && back.every((b, i) => b === rev[i])
  if (!same) backBad.push(`${p}: fwd ${fwd.length} back ${back.length}`)
  if (w.stops.length !== w.order.tabbable) missing.push(`${p}: walked ${w.stops.length} of ${w.order.tabbable} tabbable`)
  const f = w.stops[0]; if (f && /^M-/.test(p)) { const k = f.t.slice(0, 30); firstStop[k] = (firstStop[k] || 0) + 1 }
}
say(`\nkeyboard walk at 320 dark, from the page's top: ${pages.length} pages, ${pages.reduce((a, p) => a + (R[p].walk?.stops.length || 0), 0)} stops`)
say(`  first stop on state pages: ${JSON.stringify(firstStop)}`)
say(`  stops without a 2px ring: ${noRing.length ? noRing.slice(0, 12).join(' ; ') : 'none'}`)
say(`  stops off screen after the browser scrolled: ${off.length ? off.slice(0, 12).join(' ; ') : 'none'}`)
say(`  stops covered by something else: ${cov.length ? cov.slice(0, 12).join(' ; ') : 'none'}`)
say(`  out of document order: ${ooo.length ? ooo.join(' ; ') : 'none'}`)
say(`  Shift+Tab path not the reverse of Tab: ${backBad.length ? backBad.slice(0, 12).join(' ; ') : 'none'}`)
say(`  walked stops differ from the tabbable count (skip or trap): ${missing.length ? missing.slice(0, 20).join(' ; ') : 'none'}`)
const longest = pages.map(p => [p, R[p].walk?.stops.filter(s => !s.proto).length || 0]).sort((a, b) => b[1] - a[1]).slice(0, 4)
say(`  most member stops on a page: ${longest.map(x => x.join(' ')).join(', ')}`)
// focus on load
const fol = statePages.filter(p => R[p].facts?.focusOnLoad).map(p => `${p}→${R[p].facts.focusOnLoad.tag}"${R[p].facts.focusOnLoad.t.slice(0, 40)}"`)
say(`\nfocus moved on load (scripts on): ${fol.length} pages`); say('  ' + fol.join('\n  '))
// headings and structure
const h1bad = statePages.filter(p => R[p].facts && R[p].facts.h1 !== 1).map(p => p + ':' + R[p].facts.h1)
const skips = []
for (const p of statePages) { const hs = (R[p].facts?.h || []).filter(h => !h.hidden); for (let i = 1; i < hs.length; i++) if (hs[i].l > hs[i - 1].l + 1) skips.push(`${p}: h${hs[i - 1].l}→h${hs[i].l} "${hs[i].t}"`); if (hs[0] && hs[0].l !== 1) skips.push(`${p}: first heading is h${hs[0].l} "${hs[0].t}"`) }
say(`\npages without exactly one h1: ${h1bad.length ? h1bad.join(' ') : 'none'}`)
say(`heading level skips: ${skips.length ? skips.slice(0, 15).join(' ; ') : 'none'}`)
const titles = {}; for (const p of statePages) { const t = R[p].facts?.title; (titles[t] = titles[t] || []).push(p) }
say(`titles shared by more than one state: ${Object.values(titles).filter(v => v.length > 1).map(v => v.join('+')).join(' ; ') || 'none'}`)
const mainCount = statePages.filter(p => (R[p].facts?.landmarks || []).filter(l => l.startsWith('main')).length !== 1)
say(`pages without exactly one main: ${mainCount.join(' ') || 'none'}`)
// fields
const unl = [], dmiss = []
for (const p of statePages) for (const f of R[p].facts?.fields || []) { if (!f.label.trim()) unl.push(p + ' ' + f.id); for (const d of f.desc) if (d.startsWith('!MISSING')) dmiss.push(p + ' ' + f.id + ' ' + d) }
say(`fields without a label: ${unl.join(' ') || 'none'} · describedby to nothing: ${dmiss.join(' ') || 'none'}`)
const otc = statePages.filter(p => /^M-24\.[bd]$/.test(p)).map(p => p + ': ' + (R[p].facts.fields || []).map(f => `${f.id}[ac=${f.autocomplete} im=${f.inputmode}${f.invalid ? ' invalid' : ''}${f.desc.length ? ' desc=' + f.desc.join('/').slice(0, 50) : ''}]`).join(' '))
say(`code door fields: ${otc.join(' ; ')}`)
// details
const det = statePages.filter(p => (R[p].facts?.details || []).length).map(p => `${p}: ${R[p].facts.details.map(d => (d.open ? '[open] ' : '[closed] ') + d.summary.slice(0, 60)).join(' | ')}`)
say(`\nfolds (details): ${det.length} pages`); if (det.length) say('  ' + det.join('\n  '))
// scripts off
const so = statePages.filter(p => R[p].scriptsOff && !R[p].scriptsOff.same).map(p => `${p}: only with script: ${JSON.stringify(R[p].scriptsOff.missingWithout).slice(0, 160)}`)
say(`\nscripts off, words differ: ${so.length} pages`); if (so.length) say('  ' + so.slice(0, 8).join('\n  '))
// text spacing
const sp = pages.filter(p => R[p].spacing && (R[p].spacing.over || R[p].spacing.clipped?.length)).map(p => `${p}: over=${R[p].spacing.over} ${R[p].spacing.scrollWidth} clipped=${R[p].spacing.clipped.join(',')}`)
say(`WCAG 1.4.12 text spacing at 320: ${sp.length ? sp.join(' ; ') : 'no overflow, nothing clipped'}`)
const ext = statePages.filter(p => (R[p].facts?.ext || []).length); say(`links or sources to another host: ${ext.join(' ') || 'none'}`)
const langs = statePages.filter(p => /^M-27/.test(p)).map(p => `${p}: lang=${R[p].facts.lang} dir=${R[p].facts.dir} parts=${R[p].facts.langs.join(',')}`)
say(`language pages: ${langs.join(' ; ')}`)
const heights = statePages.map(p => [p, R[p].cfg?.d320?.height]).sort((a, b) => b[1] - a[1]).slice(0, 5)
say(`tallest pages at 320 (px): ${heights.map(x => x.join(' ')).join(', ')}`)
// jsdom
const jv = {}, ji = {}
for (const [p, v] of Object.entries(J)) { for (const x of v.v) (jv[x.id] = jv[x.id] || []).push(p); for (const x of v.i) (ji[x.id] = ji[x.id] || []).push(p) }
say(`\njsdom + axe (scripts not run): ${Object.keys(J).length} pages · violations ${JSON.stringify(Object.fromEntries(Object.entries(jv).map(([k, v]) => [k, v.length])))} · incomplete ${JSON.stringify(Object.fromEntries(Object.entries(ji).map(([k, v]) => [k, v.length])))}`)
