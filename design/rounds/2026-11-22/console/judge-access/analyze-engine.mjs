// analyze-engine.mjs — summarise logs/engine-v{1,2,3}.jsonl per variant
import fs from 'node:fs'
const out = []
const p = (...a) => { out.push(a.join(' ')); console.log(a.join(' ')) }
for (const v of [1, 2, 3]) {
  const R = fs.readFileSync(`logs/engine-v${v}.jsonl`, 'utf8').trim().split('\n').map((l) => JSON.parse(l))
  p(`\n═══════ VARIANT ${v} · ${R.length} runs`)
  const errs = R.filter((r) => r.error); p(`errors: ${errs.length}`, errs.slice(0, 3).map((r) => r.inv + '@' + r.width + ' ' + r.error).join(' | '))
  const ax = R.filter((r) => r.axe)
  const viol = {}; const inc = {}
  for (const r of ax) { for (const x of r.axe.v) (viol[x.id] = viol[x.id] || []).push(`${r.inv}@${r.width}${r.scheme === 'light' ? 'L' : ''}(${x.n}) ${x.t[0] || ''}`); for (const x of r.axe.i) inc[x.id] = (inc[x.id] || 0) + 1 }
  p(`axe in engine: ${ax.length} runs · violations by rule:`, Object.keys(viol).length ? '' : 'none')
  for (const [k, l] of Object.entries(viol)) p(`   ${k} × ${l.length} runs: ${l.slice(0, 8).join(' ; ')}`)
  p(`   incomplete (not passes):`, Object.entries(inc).map(([k, n]) => `${k} in ${n} runs`).join(', '))
  // contrast
  const cf = R.filter((r) => r.contrast && r.contrast.failActive)
  p(`own contrast: runs with an active text below AA: ${cf.length}`)
  for (const r of cf.slice(0, 10)) p(`   ${r.inv}@${r.width}${r.scheme}: ${r.contrast.fails.filter((f) => !f.inactive).slice(0, 3).map((f) => `${f.r}<${f.need} ${f.el} "${f.text}" ${f.color} op${f.opacity}`).join(' | ')}`)
  const lows = R.filter((r) => r.contrast).map((r) => ({ r: r.contrast.low.r, w: `${r.inv}@${r.width}${r.scheme}`, el: r.contrast.low.el, t: r.contrast.low.text })).sort((a, b) => a.r - b.r)
  p(`   lowest active ratio: ${lows[0]?.r} at ${lows[0]?.w} ${lows[0]?.el} "${lows[0]?.t}" · texts measured: ${R.filter((r) => r.contrast).reduce((a, r) => a + r.contrast.n, 0)}`)
  const inact = R.filter((r) => r.contrast && r.contrast.failCount > r.contrast.failActive)
  p(`   runs where inactive (aria-disabled) control text is under AA (exempt, noted): ${inact.length}; lowest ${Math.min(...inact.flatMap((r) => r.contrast.fails.filter((f) => f.inactive).map((f) => f.r)))}`)
  // non-text
  const nt = R.filter((r) => r.nonText && r.nonText.length)
  const ntv = {}
  for (const r of nt) for (const x of r.nonText) { const k = `${x.el.replace(/#[^.]+/, '')} border ${x.borderVsGround} fill ${x.fillVsGround} (${r.scheme})`; ntv[k] = (ntv[k] || 0) + 1 }
  p(`field boundaries (1.4.11), distinct:`); for (const [k, n] of Object.entries(ntv).slice(0, 8)) p(`   ${k} × ${n}`)
  // overflow
  for (const w of [1280, 640, 320]) {
    const rs = R.filter((r) => r.width === w && r.scheme === 'dark' && !r.spacing && r.overflow)
    const doc = rs.filter((r) => r.overflow.docOverflow), wide = rs.filter((r) => r.overflow.wideCount), clip = rs.filter((r) => r.overflow.clipped.length)
    p(`overflow @${w}: page ${doc.length} · elements past the edge ${wide.length}${wide.length ? ' e.g. ' + wide.slice(0, 4).map((r) => r.inv + ':' + r.overflow.wide.filter((x) => !x.inScroller).slice(0, 2).map((x) => x.el + '→' + x.right + ' "' + x.text + '"').join(',')).join(' ; ') : ''} · clipped text ${clip.length}${clip.length ? ' e.g. ' + clip.slice(0, 3).map((r) => r.inv + ':' + r.overflow.clipped[0].el + ' "' + r.overflow.clipped[0].text + '"').join(' ; ') : ''}`)
    const sel = rs.flatMap((r) => r.overflow.selects.filter((s) => s.clipped).map((s) => r.inv + ' ' + s.el + ' w' + s.width + '<text' + s.textWidth))
    if (sel.length) p(`   closed <select> clipping its chosen option @${w}: ${sel.length} e.g. ${sel.slice(0, 4).join(' ; ')}`)
  }
  const sp = R.filter((r) => r.spacing && r.overflow)
  p(`1.4.12 text spacing @320: page overflow ${sp.filter((r) => r.overflow.docOverflow).length} · elements past edge ${sp.filter((r) => r.overflow.wideCount).length}${sp.filter((r) => r.overflow.wideCount).length ? ' e.g. ' + sp.filter((r) => r.overflow.wideCount).slice(0, 4).map((r) => r.inv + ':' + r.overflow.wide.filter((x) => !x.inScroller).slice(0, 2).map((x) => x.el + '→' + x.right + ' "' + x.text + '"').join(',')).join(' ; ') : ''} · clipped ${sp.filter((r) => r.overflow.clipped.length).length}${sp.filter((r) => r.overflow.clipped.length).length ? ' e.g. ' + sp.filter((r) => r.overflow.clipped.length).slice(0, 4).map((r) => r.inv + ':' + r.overflow.clipped[0].el + ' "' + r.overflow.clipped[0].text + '" sw' + r.overflow.clipped[0].sw + '/cw' + r.overflow.clipped[0].cw + ' sh' + r.overflow.clipped[0].sh + '/ch' + r.overflow.clipped[0].ch).join(' ; ') : ''}`)
  // targets
  for (const w of [1280, 320]) {
    const rs = R.filter((r) => r.width === w && r.scheme === 'dark' && !r.spacing && r.targets)
    const f = rs.filter((r) => r.targets.fails.length)
    const small = {}
    for (const r of rs) for (const s of r.targets.small) { const k = `${s.el} "${s.text.slice(0, 24)}" ${s.w}×${s.h} ${s.inline ? 'inline' : ''}${s.spaced ? ' spaced' : ''}${s.fails ? ' FAIL' : ''}`; small[k] = (small[k] || 0) + 1 }
    p(`targets @${w}: runs with a failing target ${f.length}${f.length ? ' e.g. ' + f.slice(0, 5).map((r) => r.inv + ':' + r.targets.fails.slice(0, 2).map((s) => s.el + ' "' + s.text + '" ' + s.w + '×' + s.h).join(',')).join(' ; ') : ''}`)
    p(`   undersized kinds:`, Object.entries(small).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([k, n]) => `${k} ×${n}`).join(' | '))
  }
  // focus walk
  for (const w of [1280, 640, 320]) {
    const rs = R.filter((r) => r.width === w && r.scheme === 'dark' && !r.spacing && r.tab)
    const stops = rs.flatMap((r) => r.tab.map((t) => ({ ...t, inv: r.inv })))
    const noRing = stops.filter((t) => !t.ring), covered = stops.filter((t) => t.covered), out = stops.filter((t) => !t.inView), weakRing = stops.filter((t) => t.ring && t.ringRatio < 3)
    p(`Tab walk @${w}: ${stops.length} stops in ${rs.length} frames · no ink ring ${noRing.length}${noRing.length ? ' e.g. ' + [...new Set(noRing.map((t) => t.inv + ' ' + t.el + ' «' + t.name.slice(0, 30) + '»'))].slice(0, 5).join(' ; ') : ''} · ring under 3:1 ${weakRing.length}${weakRing.length ? ' e.g. ' + weakRing.slice(0, 3).map((t) => t.inv + ' ' + t.el + ' ' + t.ringRatio).join(';') : ''} · covered ${covered.length}${covered.length ? ' e.g. ' + covered.slice(0, 4).map((t) => t.inv + ' ' + t.el + ' by ' + t.coveredBy).join(' ; ') : ''} · out of view ${out.length}${out.length ? ' e.g. ' + out.slice(0, 4).map((t) => t.inv + ' ' + t.el + ' ' + t.w + '×' + t.h).join(' ; ') : ''}`)
  }
  const tabMax = R.filter((r) => r.width === 1280 && r.scheme === 'dark' && !r.spacing && r.tab).map((r) => [r.inv, r.tab.length]).sort((a, b) => b[1] - a[1])
  p(`most Tab stops in a frame @1280: ${tabMax.slice(0, 5).map((x) => x.join('=')).join(' ')}`)
  const fo = R.filter((r) => r.width === 1280 && r.scheme === 'dark' && !r.spacing)
  p(`focus on open (frame load, 1280): ${fo.filter((r) => r.focusOnOpen).length} frames place focus · e.g. ${fo.filter((r) => r.focusOnOpen).slice(0, 5).map((r) => r.inv + '→' + r.focusOnOpen).join(' ')}`)
}
fs.writeFileSync('logs/engine-analysis.txt', out.join('\n') + '\n')
