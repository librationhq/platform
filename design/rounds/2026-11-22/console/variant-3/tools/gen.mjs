// gen.mjs — writes every frame of appendix A as its own page, plus states.html.
// Run: node tools/gen.mjs   (from anywhere; it writes beside tools/)
import fs from 'node:fs'
import path from 'node:path'
import { OUT, FRAMES, CSS, esc } from './lib.mjs'
import { page, file, standing } from './parts.mjs'
import ap from './frames-ap.mjs'
import oa from './frames-oa.mjs'
import cr from './frames-correct.mjs'
import ho from './frames-ho.mjs'
import fu from './frames-fu.mjs'
import rm from './frames-room.mjs'

const all = [...rm, ...ap, ...oa, ...cr, ...ho, ...fu]
const byId = new Map()
for (const f of all) { if (byId.has(f.id)) throw new Error('twice: ' + f.id); byId.set(f.id, f) }
const order = []
for (const [item, spec] of Object.entries(FRAMES)) for (const st of spec.states) {
  const id = `${item}/${st}`
  if (!byId.has(id)) throw new Error('missing frame ' + id)
  order.push(id)
}
for (const id of byId.keys()) if (!order.includes(id)) throw new Error('not in appendix A: ' + id)

export const WALKS = [
  { name: 'Walk 1 · She contested', steps: ['RM-1/storm-all', 'AP-1/rows', 'AP-2/row-handling-mine', 'AP-4/rest', 'AP-4/ready', 'AP-4/done-wrong', 'OA-9/rest'] },
  { name: 'Walk 2 · Someone may be in danger', steps: ['RM-1/storm-all', 'OA-12/rest', 'OA-12/ready', 'OA-12/holding', 'OA-12/sending', 'OA-12/result-not-confirmed', 'OA-12/second'] },
  { name: 'Walk 3 · Twelve people were not reached', steps: ['RM-1/storm-all', 'FU-1/many', 'FU-1/taken-by-other', 'FU-2/rest', 'FU-2/sending', 'FU-2/done', 'FU-3/close-by-taker'] },
]
const ALSO = {
  'AP-3/sending': [['the reply lands', 'AP-3/done'], ['the reply never comes', 'AP-3/outcome-unknown'], ['the store refuses', 'AP-3/refused-already-answered']],
  'OA-10/sending': [['the reply lands', 'OA-10/done-staged'], ['the reply never comes', 'OA-10/outcome-unknown']],
  'OA-12/sending': [['the reply lands', 'OA-12/done'], ['the reply is lost', 'OA-12/result-not-confirmed'], ['another seat claimed first', 'OA-12/refused-already-owned']],
  'FU-2/sending': [['the reply lands', 'FU-2/done'], ['the reply never comes', 'FU-2/outcome-unknown'], ['a colleague took it first', 'FU-2/refused-already-taken']],
  'SO-1/sending': [['the reply lands', 'SO-1/done'], ['it could not be sent', 'SO-1/failed']],
}
function nav(id) {
  const f = byId.get(id)
  const item = id.split('/')[0]
  const sib = order.filter((x) => x.startsWith(item + '/'))
  const i = sib.indexOf(id)
  const links = []
  if (i > 0) links.push(`<a href="${file(sib[i - 1])}">← ${esc(sib[i - 1])}</a>`)
  if (i < sib.length - 1) links.push(`<a href="${file(sib[i + 1])}">${esc(sib[i + 1])} →</a>`)
  for (const [t, to] of ALSO[id] || []) links.push(`<a href="${file(to)}">${esc(t)}: ${esc(to)}</a>`)
  for (const w of WALKS) { const k = w.steps.indexOf(id); if (k >= 0 && k < w.steps.length - 1) links.push(`<a href="${file(w.steps[k + 1])}">${esc(w.name.split(' · ')[0])}, step ${k + 2} →</a>`) }
  links.push('<a href="states.html">Every state</a>')
  return `<nav class="protonav" aria-label="Prototype frames"><p><b>Prototype, not part of the console.</b> Frame ${esc(id)}${f.inherits ? ` · inherits ${esc(f.inherits)}` : ''} — ${esc(f.desc)}</p><p>${links.join(' ')}</p></nav>`
}
let n = 0
for (const id of order) { fs.writeFileSync(path.join(OUT, file(id)), page(byId.get(id), nav(id))); n++ }

// states.html — every state, linked; the three walks
const head = (title) => `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>${title}</title><style>${CSS}</style></head>
<body class="console">`
const groups = Object.entries(FRAMES).map(([item, spec]) => `<section aria-labelledby="g-${item}" class="ledgrid"><h2 class="lentry" id="g-${item}">${item}${spec.reference ? ' · reference ceremony' : spec.inherits ? ` · inherits ${spec.inherits}` : ''}</h2><ul>${spec.states.map((st) => { const id = `${item}/${st}`; return `<li class="kv"><a href="${file(id)}">${esc(id)}</a><span class="k">${esc(byId.get(id).desc)}</span></li>` }).join('')}</ul></section>`).join('')
const walks = WALKS.map((w) => `<li><b>${esc(w.name)}</b><ol>${w.steps.map((s) => `<li><a href="${file(s)}">${esc(s)}</a> — ${esc(byId.get(s).desc)}</li>`).join('')}</ol></li>`).join('')
fs.writeFileSync(path.join(OUT, 'states.html'), `${head('Every state · Libration console · variant 3 (fictional)')}
${standing()}
<main class="surface" id="main"><div class="ledgrid">
<h1 class="brief">Variant 3 · the brief and one act</h1>
<p class="briefattr kicker">${order.length} frames · every state of appendix A · fictional data only · prototype scaffolding, not part of the console</p>
<p class="esccalm">At two in the morning the console says, in one sentence, the one thing that needs this human now, and offers exactly one act for it. Everything else that is owed stands behind a named door with its count and its basis. Each act is taken in focus, with the record it binds directly above it and what the member will read quoted before the hold. After an act the brief reads again and names the next thing. Where the brief would speak about an appeal, a harm or a person in danger, the sentence is his, and the page shows his placeholder.</p>
<p class="doors"><a href="index.html">Open the console at rest (the room, RM-1/storm-all)</a> · <a href="NOTES.md">NOTES.md</a></p>
<h2 class="lentry">The three walks</h2><ol class="escmeta">${walks}</ol>
<h2 class="lentry">Every frame, by inventory item</h2>
${groups}
</div></main>
</body></html>
`)
fs.writeFileSync(path.join(OUT, 'emergency-help.html'), `${head('Emergency guidance · not part of this round')}
${standing()}
<main class="surface" id="main"><h1 class="brief">If someone may be in danger, call 911 now.</h1>
<p class="esccalm">In the product, the standing line’s last link opens the member surface’s emergency guidance page. That page is not part of this round and is not drawn here.</p>
<p class="doors"><a href="index.html">Back to the console</a></p></main></body></html>
`)
console.log(`wrote ${n} frames + states.html + emergency-help.html to ${OUT}`)
