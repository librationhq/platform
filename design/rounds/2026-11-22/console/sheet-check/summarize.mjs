// summarize.mjs — reads data/v{1,2,3}.jsonl and prints one block per variant → data/summary.txt
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
const HERE = path.dirname(fileURLToPath(import.meta.url))
let txt = ''
for (const v of [1, 2, 3]) {
  const rows = fs.readFileSync(path.join(HERE, 'data', `v${v}.jsonl`), 'utf8').trim().split('\n').map((l) => JSON.parse(l))
  const frames = new Set(rows.map((r) => r.inv)).size
  const runs = rows.length
  const errs = rows.filter((r) => r.error)
  const viol = rows.filter((r) => r.axe?.v?.length)
  const ids = {}; viol.forEach((r) => r.axe.v.forEach((x) => { ids[x.id] = (ids[x.id] || 0) + 1 }))
  const incC = rows.filter((r) => r.axe?.i?.includes('color-contrast')).length
  const dark = rows.filter((r) => r.scheme === 'dark')
  const of = {}; const small = {}; const noRing = {}; const cov = {}; const oov = {}; const stops = {}
  for (const w of [1280, 640, 320]) {
    const d = dark.filter((r) => r.w === w)
    of[w] = d.filter((r) => r.overflow?.page).map((r) => r.inv)
    small[w] = d.flatMap((r) => (r.small || []).map((s) => `${r.inv}:${s.tag}:${s.name}:${s.w}x${s.h}`))
    noRing[w] = d.flatMap((r) => (r.tab?.noRing || []).map((s) => `${r.inv}:${s}`))
    cov[w] = d.flatMap((r) => (r.tab?.covered || []).map((s) => `${r.inv}:${s}`))
    oov[w] = d.reduce((a, r) => a + (r.tab?.outOfView || 0), 0)
    stops[w] = d.reduce((a, r) => a + (r.tab?.n || 0), 0)
  }
  txt += `== variant ${v}: ${frames} frames, ${runs} runs (1280/640/320 dark + 1280 light), errors ${errs.length}\n`
  txt += `axe violations (wcag2a, 2aa, 21a, 21aa, 22aa): ${viol.length} runs ${JSON.stringify(ids)}; color-contrast incomplete in ${incC} runs\n`
  for (const w of [1280, 640, 320]) {
    txt += `  ${w}: page overflow ${of[w].length}${of[w].length ? ' ' + of[w].slice(0, 5).join(', ') : ''}; targets <24 not inline ${small[w].length}${small[w].length ? ' ' + [...new Set(small[w])].slice(0, 4).join(' | ') : ''}; tab stops ${stops[w]}, no ring ${noRing[w].length}${noRing[w].length ? ' ' + [...new Set(noRing[w])].slice(0, 4).join(' | ') : ''}, covered ${cov[w].length}${cov[w].length ? ' ' + [...new Set(cov[w])].slice(0, 4).join(' | ') : ''}, out of view ${oov[w]}\n`
  }
  if (errs.length) txt += '  errors: ' + errs.slice(0, 3).map((r) => r.inv + ' ' + r.error).join(' | ') + '\n'
  if (viol.length) txt += '  violating frames: ' + viol.slice(0, 6).map((r) => `${r.inv}@${r.w}${r.scheme[0]}:${r.axe.v.map((x) => x.id + ' ' + x.t.join(',')).join(';')}`).join(' | ') + '\n'
}
fs.writeFileSync(path.join(HERE, 'data', 'summary.txt'), txt)
console.log(txt)
