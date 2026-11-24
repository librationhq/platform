// verify-brief.mjs — reads BRIEF.md and checks its own claims against the bytes.
//
// WHAT IT CHECKS
//   1. Every verbatim quote written as  «text» [path:line]  or  «text» [path:from-to]
//      is really on those lines of that file (whitespace, markdown emphasis,
//      HTML/JSX tags and string-concatenation seams normalised on BOTH sides).
//   2. Every quote written as  «text» [S-07] / [D-03]  is contained in the text
//      registered for that key in the brief's own sentence tables.
//   3. The frames JSON block (APPENDIX A) parses; every frame id named in
//      backticks in the body exists in it, and every item in it is named in
//      the body.
//   4. Every register point R-n cited in the body exists in part 6, and every
//      H-n placeholder cited exists in the H table.
//
// HOW TO RUN (the repository is read only; nothing is written anywhere):
//   cd [home] && node <this file> [BRIEF.md]
//
// It needs no module. It prints one line per failure and a summary; exit 1 on
// any failure.

import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const BRIEF = process.argv[2] || path.join(HERE, '..', 'BRIEF.md')
const REPO = '[home]'
const SCRATCH = path.resolve(HERE, '..', '..', '..')   // …/scratchpad

export function norm(s) {
  return s
    .replace(/&amp;/g, '&').replace(/&apos;/g, "'").replace(/&quot;/g, '"')
    .replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&rsquo;/g, '’')
    .replace(/\{' '\}/g, ' ')
    .replace(/\n\s*(?:\/\/|#:?|\*(?!\*))[ \t]?/g, '\n')   // comment leaders
    // html / jsx tags go; the words inside their content-bearing attributes stay
    .replace(/<\/?[A-Za-z][\w.]*(?:\s+[^<>\n]{0,300}?=[^<>\n]{0,300}?)?\s*\/?>/g, (tag) => {
      const kept = [...tag.matchAll(/(?:placeholder|aria-label|said|tier|label|well|small|lead|meta)=\{?["'`]([^"'`]*)["'`]/g)].map((m) => m[1])
      return kept.length ? ' ' + kept.join(' ') + ' ' : ''
    })
    .replace(/['"`]\s*\+\s*['"`]/g, '')                    // 'a ' + 'b'
    .replace(/"\s*\n\s*"/g, '')                            // python "a " "b"
    .replace(/'\s*\n\s*'/g, '')
    .replace(/[*`]/g, '')                                  // md emphasis
    .replace(/\s+/g, ' ')
    .trim()
}

function resolve(p) {
  if (p.startsWith('SCRATCH/')) return path.join(SCRATCH, p.slice(8))
  if (path.isAbsolute(p)) return p
  return path.join(REPO, p)
}

const text = fs.readFileSync(BRIEF, 'utf8')
const failures = []
let quotes = 0, keyQuotes = 0

// ── the sentence registries: table rows  | S-01 | «…» [cite] | …
const registry = new Map()
for (const m of text.matchAll(/^\|\s*((?:S|D)-\d+[a-z]?)\s*\|\s*«([\s\S]*?)»\s*\[([^\]]+)\]/gm)) {
  if (registry.has(m[1])) failures.push(`duplicate sentence key ${m[1]}`)
  registry.set(m[1], norm(m[2]))
}
const hKeys = new Set()
for (const m of text.matchAll(/^\|\s*(H-\d+)\s*\|\s*(\[his sentence: [^\]]+\])/gm)) {
  if (hKeys.has(m[1])) failures.push(`duplicate placeholder key ${m[1]}`)
  hKeys.add(m[1])
}

// ── every «quote» [cite]
const cache = new Map()
for (const m of text.matchAll(/«([\s\S]*?)»\s*\[([^\]\n]+)\]/g)) {
  const said = norm(m[1]), cite = m[2].trim()
  if (/^(?:S|D)-\d+[a-z]?$/.test(cite)) {
    keyQuotes++
    const reg = registry.get(cite)
    if (!reg) failures.push(`quote cites ${cite}, which no table row defines: «${said.slice(0, 60)}»`)
    else if (!reg.includes(said)) failures.push(`quote is not the text of ${cite}: «${said.slice(0, 80)}»`)
    continue
  }
  const c = /^(.+?):(\d+)(?:-(\d+))?$/.exec(cite)
  if (!c) { failures.push(`unreadable cite [${cite}] after «${said.slice(0, 50)}»`); continue }
  quotes++
  const file = resolve(c[1]), from = +c[2], to = +(c[3] || c[2])
  if (!cache.has(file)) {
    try { cache.set(file, fs.readFileSync(file, 'utf8').split('\n')) }
    catch { cache.set(file, null) }
  }
  const lines = cache.get(file)
  if (!lines) { failures.push(`no such file: ${c[1]}`); continue }
  if (to > lines.length || from < 1 || to < from) { failures.push(`${cite}: line range outside the file (${lines.length} lines)`); continue }
  if (to - from > 14) failures.push(`${cite}: a cite spanning more than 15 lines is not a cite`)
  const hay = norm('\n' + lines.slice(from - 1, to).join('\n'))
  if (!hay.includes(said)) {
    // say where it IS, if anywhere, so a wrong line number is a one-step fix
    let at = -1
    for (let i = 0; i < lines.length; i++) {
      if (norm('\n' + lines.slice(i, i + (to - from) + 3).join('\n')).includes(said)) { at = i + 1; break }
    }
    failures.push(`NOT ON THE CITED LINES [${cite}]: «${said.slice(0, 90)}»` + (at > 0 ? `  (found from line ${at})` : '  (not found in that file)'))
  }
}

// ── a guillemet quote with no cite after it is an unverified quote
for (const m of text.matchAll(/«[^»]*»(?!\s*\[)/g)) {
  failures.push(`a quote carries no cite: ${m[0].slice(0, 70)}`)
}

// ── the frames block
let frames = null
const fb = /<!-- FRAMES:BEGIN -->\s*```json\s*([\s\S]*?)```\s*<!-- FRAMES:END -->/.exec(text)
if (!fb) failures.push('no FRAMES block (APPENDIX A)')
else {
  try { frames = JSON.parse(fb[1]) } catch (e) { failures.push('FRAMES block is not JSON: ' + e.message) }
}
let frameCount = 0
if (frames) {
  const body = text.replace(fb[0], '')
  const ids = new Set()
  for (const [item, spec] of Object.entries(frames.items)) {
    for (const st of spec.states) { ids.add(`${item}/${st}`); frameCount++ }
    if (!new RegExp('\\b' + item.replace('-', '\\-') + '\\b').test(body)) failures.push(`item ${item} is in the FRAMES block and nowhere in the body`)
    if (spec.inherits && !frames.items[spec.inherits]) failures.push(`item ${item} inherits ${spec.inherits}, which is not an item`)
  }
  for (const m of body.matchAll(/`([A-Z]{2}-\d+)\/([a-z0-9-]+)`/g)) {
    if (!ids.has(`${m[1]}/${m[2]}`)) failures.push(`the body names frame ${m[1]}/${m[2]}, which the FRAMES block does not hold`)
  }
  // every state of every item is named in the body, as `ITEM/state` or as `state` inside the item's own section
  for (const id of ids) {
    const [item, st] = id.split('/')
    if (!body.includes('`' + id + '`') && !new RegExp('`' + st.replace(/-/g, '\\-') + '`').test(body)) failures.push(`frame ${id} is in the FRAMES block and its state is named nowhere in the body`)
  }
}

// ── register points and placeholders cited exist
const rDefined = new Set([...text.matchAll(/^\|\s*(R-\d+)\s*\|/gm)].map((m) => m[1]))
for (const m of text.matchAll(/\bR-(\d+)\b/g)) {
  if (!rDefined.has(`R-${m[1]}`)) failures.push(`R-${m[1]} is cited and part 6 has no such row`)
}
for (const m of text.matchAll(/\bH-(\d+)\b/g)) {
  if (!hKeys.has(`H-${m[1]}`)) failures.push(`H-${m[1]} is cited and the placeholder table has no such row`)
}

const uniq = [...new Set(failures)]
for (const f of uniq) console.log('FAIL  ' + f)
console.log(`\n${quotes} quotes checked against file and line · ${keyQuotes} checked against the sentence tables · ` +
  `${registry.size} seated/draft sentences · ${hKeys.size} placeholders · ${rDefined.size} register points · ${frameCount} frames`)
console.log(uniq.length ? `${uniq.length} FAILURE(S)` : 'ALL CITES HOLD')
console.log('This reads text only. NOT CHECKED IN A REAL BROWSER.')
process.exit(uniq.length ? 1 : 0)
