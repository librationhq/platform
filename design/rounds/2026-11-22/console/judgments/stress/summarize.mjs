// Summarize the sweep: per variant and width, axe violations, contrast, overflow, targets, keyboard path, survival at 320.
import { readFileSync, writeFileSync } from 'node:fs'
const D = '[scratch]/design/console/judgments/stress/data'
const lines = {}
const report = []
for (const v of ['1', '2', '3']) {
  const rows = readFileSync(`${D}/v${v}.jsonl`, 'utf8').trim().split('\n').map(l => JSON.parse(l))
  const fr = rows.filter(r => !r.pageLevel)
  const pages = rows.filter(r => r.pageLevel)
  const frames = new Set(fr.map(r => r.frame))
  report.push(`\n== VARIANT ${v}: ${frames.size} frames, ${fr.length} frame-runs, ${fr.filter(r => r.shot).length} screenshots`)
  for (const w of [1280, 640, 320, 'L1280']) {
    const R = fr.filter(r => r.width === w)
    const viol = R.flatMap(r => (r.axeViolations || []).flatMap(x => x.nodes.map(n => ({ frame: r.frame, id: x.id, inFrame: n.inFrame !== false, target: n.target, html: n.html, summary: n.summary }))))
    const violIn = viol.filter(x => x.inFrame)
    const contrastFails = R.flatMap(r => (r.contrast?.fails || []).map(f => ({ frame: r.frame, ...f })))
    const minC = Math.min(...R.map(r => r.contrast?.min ?? 99))
    const ovf = R.filter(r => r.overflow && (r.overflow.docScroll > r.overflow.vw || r.overflow.sample.some(s => !s.clippedByScroller)))
    const stops = R.flatMap(r => (r.stops || []).map(s => ({ frame: r.frame, ...s })))
    const noRing = stops.filter(s => !s.ring), covered = stops.filter(s => s.covered), off = stops.filter(s => !s.inView)
    const small = R.flatMap(r => (r.small || []).map(s => ({ frame: r.frame, ...s })))
    const missing = R.filter(r => r.missing)
    report.push(`  width ${w}: runs ${R.length} · axe violating nodes ${viol.length} (inside the frame ${violIn.length}) [${[...new Set(viol.map(x => x.id))].join(', ')}] · own contrast: elements ${R.reduce((a, r) => a + (r.contrast?.n || 0), 0)}, fails ${contrastFails.length}, min ${minC} · overflow runs ${ovf.length} · tab stops ${stops.length}: no ring ${noRing.length}, covered ${covered.length}, off-view ${off.length} · small non-inline targets ${small.length} · missing ${missing.length}`)
    for (const x of viol.slice(0, 6)) report.push(`     axe ${x.id} ${x.frame} inFrame=${x.inFrame} ${x.target} :: ${x.html.slice(0, 110)} :: ${x.summary.slice(0, 140)}`)
    for (const x of contrastFails.slice(0, 6)) report.push(`     contrast ${x.frame} ${x.ratio}<${x.need} op=${x.opacity} dis=${x.disabledish} "${x.text}" .${x.cls}`)
    for (const x of ovf.slice(0, 4)) report.push(`     overflow ${x.frame} doc ${x.overflow.docScroll}/${x.overflow.vw} ${JSON.stringify(x.overflow.sample.slice(0, 2))}`)
    for (const x of noRing.slice(0, 4)) report.push(`     noring ${x.frame} ${x.tag} ${x.name} ${x.outline}`)
    for (const x of covered.slice(0, 4)) report.push(`     covered ${x.frame} ${x.tag} ${x.name} by ${x.by}`)
    for (const x of off.slice(0, 4)) report.push(`     offview ${x.frame} ${x.tag} ${x.name}`)
    const smallUniq = [...new Map(small.map(s => [s.tag + s.name + s.w + 'x' + s.h, s])).values()]
    for (const x of smallUniq.slice(0, 8)) report.push(`     small ${x.frame} ${x.tag} "${x.name}" ${x.w}x${x.h}`)
  }
  // survival across widths
  const lost = []
  for (const f of frames) {
    const a = fr.find(r => r.frame === f && r.width === 1280), b = fr.find(r => r.frame === f && r.width === 320)
    if (!a || !b || !a.seen || !b.seen) continue
    for (const k of ['dean', 'draftMark', 'sandbox', 'safety']) if (a.seen[k] && !b.seen[k]) lost.push(`${f}:${k}`)
  }
  report.push(`  lost between 1280 and 320 (operator's name, DRAFT mark, sandbox strip, safety line): ${lost.length ? lost.join(' ') : 'none'}`)
  if (pages.length) for (const p of pages.filter(p => p.width === 320)) report.push(`  page ${p.page} @320: doc scroll ${p.docScroll}, tab stops ${p.totalStops}, outside-frame axe ${JSON.stringify(p.outsideFrames).slice(0, 200)}`)
}
const txt = report.join('\n')
writeFileSync(`${D}/sweep-summary.txt`, txt)
console.log(txt)
