// node src/build.mjs — writes every page of variant 1 from the brief and the sealed sheets.
import { REGISTRY, FRAMES } from './common.mjs'
import { appealsPage, appealRoomPage } from './appeals.mjs'
import { handoffsPage, lastInchPage } from './lanes.mjs'
import { triagePage, noticePage, workPage, correctionPage } from './ops.mjs'
import { indexPage, shellPage, statesPage } from './shell.mjs'

const total = Object.values(FRAMES).reduce((n, s) => n + s.states.length, 0)
let n = 0
n += shellPage()
n += appealsPage()
n += appealRoomPage()
n += handoffsPage()
n += lastInchPage()
n += triagePage()
n += noticePage()
n += workPage()
n += correctionPage()
n += indexPage(total)
statesPage()
// Qualify every link and state jump with the page that holds its frame.
import fs from 'node:fs'
import path from 'node:path'
import { OUT } from './common.mjs'
const where = new Map(REGISTRY.map((r) => [r.id, r.file]))
for (const f of fs.readdirSync(OUT).filter((x) => x.endsWith('.html'))) {
  const p = path.join(OUT, f)
  const s = fs.readFileSync(p, 'utf8').replace(/(href|data-go|data-next)="#([A-Z]{2}-\d+--[\w-]+)"/g, (m, a, id) => where.has(id) && where.get(id) !== f ? `${a}="${where.get(id)}#${id}"` : m)
  fs.writeFileSync(p, s)
}
const seen = new Map()
for (const r of REGISTRY) seen.set(r.inv, (seen.get(r.inv) || 0) + 1)
const missing = []
for (const [item, s] of Object.entries(FRAMES)) for (const st of s.states) if (!seen.has(`${item}/${st}`)) missing.push(`${item}/${st}`)
const dup = [...seen].filter(([, c]) => c > 1).map(([k]) => k)
console.log(`built ${n} frames of ${total}; missing ${missing.length}${missing.length ? ': ' + missing.join(', ') : ''}; duplicated ${dup.length}${dup.length ? ': ' + dup.join(', ') : ''}`)
