// Summarise the engine walk: axe violations, overflow, ring/cover failures on the Tab path, small targets,
// first-screen geometry at 320 (where the first number, the h1 and the first act stand), and the script-off text.
import { readFileSync, writeFileSync } from 'node:fs'
const dir = process.argv[2]
const out = []
const P = s => out.push(s)
for (const v of ['variant-1', 'variant-2', 'variant-3']) {
  const r = JSON.parse(readFileSync(`${dir}/${v}.json`, 'utf8'))
  const states = Object.keys(r)
  let runs = 0, viol = [], overflow = [], noring = [], covered = [], offview = [], small = [], orderBreaks = [], incompl = {}, focusLoad = [], bodyEnd = 0
  const geo = []
  for (const s of states) {
    for (const k of Object.keys(r[s])) {
      if (k === 'scriptOff') continue
      runs++
      const x = r[s][k]
      for (const vv of x.axe.v || []) viol.push(`${s}@${k} ${vv.id} x${vv.n} ${vv.t.join(' || ')}`)
      for (const i of x.axe.inc || []) incompl[i.id] = (incompl[i.id] || 0) + i.n
      if (x.m.overflowX || x.m.over.length) overflow.push(`${s}@${k} sw=${x.m.sw} iw=${x.m.iw} ${x.m.over.slice(0, 3).join('; ')}`)
      let last = -1
      for (const f of x.path) {
        if (f.end) { bodyEnd++; continue }
        if (!f.ring && !f.shadow) noring.push(`${s}@${k} "${f.text}" ${f.outline}`)
        if (f.covered) covered.push(`${s}@${k} "${f.text}" hit=${f.hit}`)
        if (!f.inView) offview.push(`${s}@${k} "${f.text}" y=${f.y}`)
        if (f.idx < last) orderBreaks.push(`${s}@${k} "${f.text}" idx ${f.idx} after ${last}`)
        last = f.idx
      }
      for (const sm of x.m.small) if (!sm.inlineInText) small.push(`${s}@${k} ${sm.tag} "${sm.text}" ${sm.w}x${sm.h}`)
      if (k === '320-dark') {
        geo.push({ s, h1: x.m.h1 ? x.m.h1.y : null, tel: x.m.firstTelY, act: x.m.firstAct ? x.m.firstAct.y : null, actText: x.m.firstAct ? x.m.firstAct.text : '', docH: x.m.docH, focus: x.m.focusOnLoad, tels: x.m.telSizes.map(t => `${t.n.replace('tel:', '')}:${t.w}x${t.h}@${t.y}`).join(' '), title: x.m.title, path: x.path.filter(p => !p.end).map(p => p.text.slice(0, 22)).join(' › ') })
      }
    }
  }
  P(`\n================ ${v}: ${states.length} pages, ${runs} engine runs (1280/640/320 dark, 320 light)`)
  P(`axe violations (wcag2a/aa, 21a/aa, 22aa, contrast included): ${viol.length}`); viol.slice(0, 30).forEach(x => P('  ' + x))
  P(`axe incomplete, nodes summed over runs: ${JSON.stringify(incompl)}`)
  P(`horizontal overflow / element past the edge: ${overflow.length}`); overflow.slice(0, 20).forEach(x => P('  ' + x))
  P(`Tab stops without a 2px ring: ${noring.length}`); noring.slice(0, 15).forEach(x => P('  ' + x))
  P(`Tab stops covered by something else: ${covered.length}`); covered.slice(0, 15).forEach(x => P('  ' + x))
  P(`Tab stops not in view after focus: ${offview.length}`); offview.slice(0, 15).forEach(x => P('  ' + x))
  P(`Tab order out of DOM order: ${orderBreaks.length}`); orderBreaks.slice(0, 10).forEach(x => P('  ' + x))
  P(`controls under 24x24 (not an inline link in a sentence): ${small.length}`); [...new Set(small.map(x => x.replace(/^\S+@\S+ /, '')))].slice(0, 15).forEach(x => P('  ' + x))
  P(`\n-- first screen at 320 x 640 (dark): y of h1, of the first number, of the first act/field in main; page height; focus on load`)
  for (const g of geo) P(`  ${g.s.padEnd(16)} h1@${String(g.h1).padStart(4)} tel@${String(g.tel).padStart(4)} act@${String(g.act).padStart(5)} H=${String(g.docH).padStart(5)} focus=${g.focus.slice(0, 50)} | act="${g.actText}"`)
  P(`\n-- number targets at 320 (first page of each screen)`)
  const seen = new Set()
  for (const g of geo) { const scr = g.s.slice(0, 4); if (seen.has(scr)) continue; seen.add(scr); P(`  ${g.s.padEnd(16)} ${g.tels}`) }
  P(`\n-- script off: text that appears only with script / only without`)
  for (const s of states) { const so = r[s].scriptOff; if (so.onlyWithScript.length || so.onlyWithout.length) P(`  ${s}: with=${JSON.stringify(so.onlyWithScript)} without=${JSON.stringify(so.onlyWithout)}`) }
  P(`\n-- Tab path at 320 (dark), key states`)
  for (const g of geo) if (/^M-(03\.d|04\.a|06\.a|06\.c|07\.b|11\.h|13\.a|14\.a|19\.a|20\.a|23\.a|24\.b|24\.d)$/.test(g.s)) P(`  ${g.s}: ${g.path}`)
}
writeFileSync(`${dir}/summary.txt`, out.join('\n'))
console.log(out.join('\n').slice(0, 200))
