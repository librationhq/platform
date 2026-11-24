// check.mjs — variant 1's own check, in jsdom with axe-core, over every state.
//   cd [home] && node <this file>   → prints, and writes check.log
// It runs axe-core on EACH FRAME ALONE (wcag2a, wcag2aa, wcag21a, wcag21aa,
// wcag22aa), and checks what the brief's shared script does not: every id
// unique per page; every aria-describedby / aria-labelledby / aria-controls /
// label[for] / data-focus-after / data-needs / data-missing target exists, and
// each focus target can take focus; every link between pages and frames lands
// on a frame that exists; states.html lists all 197; every data-words element
// holds its sentence exactly; every not-on-the-wire datum sits in a register
// mark; every hold has the ceremony's structure; fictional data; no network.
// jsdom has no layout: contrast, target size, focus visibility and reflow are
// measured in browser-check.mjs (browser.log), not here.
import fs from 'node:fs'
import path from 'node:path'
import { createRequire } from 'node:module'
import { fileURLToPath } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const require = createRequire('[home]')
const { JSDOM, VirtualConsole } = require('jsdom')
const axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8')
const brief = fs.readFileSync(path.join(HERE, '..', 'BRIEF.md'), 'utf8')
const flat = (s) => s.replace(/&amp;/g, '&').replace(/ /g, ' ').replace(/[*`]/g, '').replace(/\s+/g, ' ').trim()
const FRAMES = JSON.parse(/<!-- FRAMES:BEGIN -->\s*```json\s*([\s\S]*?)```/.exec(brief)[1]).items
const SENT = new Map()
for (const m of brief.matchAll(/^\|\s*((?:S|D)-\d+[a-z]?)\s*\|\s*«([\s\S]*?)»\s*\[/gm)) SENT.set(m[1], flat(m[2]))
for (const m of brief.matchAll(/^\|\s*(H-\d+)\s*\|\s*(\[his sentence: [^\]]+\])/gm)) SENT.set(m[1], flat(m[2]))
const REG = new Set([...brief.matchAll(/^\|\s*(R-\d+)\s*\|/gm)].map((m) => m[1]))
const match = (key, t) => {
  const s = SENT.get(key)
  if (key.startsWith('H-')) return t === s || t.startsWith(s + ' ')
  if (/^\{.*\}$/.test(s)) return [...s.matchAll(/'([^']*)'/g)].map((m) => m[1]).includes(t)
  const re = new RegExp('^[“"]?' + s.replace(/^“|”$/g, '').replace(/[.*+?^$()|[\]\\]/g, '\\$&').replace(/\\\$\{[^}]*\}|\{[^}]*\}/g, '.+?') + '[”"]?$')
  return re.test(t)
}

const out = []
const fails = []
const fail = (s) => fails.push(s)
const files = fs.readdirSync(HERE).filter((f) => f.endsWith('.html')).sort()
const frameIds = new Map() // id -> file
const docs = new Map()
for (const f of files) {
  const dom = new JSDOM(fs.readFileSync(path.join(HERE, f), 'utf8'), { runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: new VirtualConsole() })
  docs.set(f, dom)
  for (const b of dom.window.document.querySelectorAll('article.framebox')) frameIds.set(b.id, f)
}

const seenInv = new Map()
const used = { S: new Set(), D: new Set(), H: new Set(), R: new Set() }
let axeRuns = 0, axeViolations = 0, axeNodes = 0
const incomplete = new Map()
for (const [f, dom] of docs) {
  const d = dom.window.document
  const text = (el) => flat(el.textContent || '')
  const where = (el) => el.closest('[data-inv]')?.getAttribute('data-inv') || f
  // ids
  const ids = new Map()
  for (const el of d.querySelectorAll('[id]')) ids.set(el.id, (ids.get(el.id) || 0) + 1)
  for (const [k, n] of ids) if (n > 1) fail(`${f}: id "${k}" appears ${n} times`)
  // references
  for (const el of d.querySelectorAll('[aria-describedby],[aria-labelledby],[aria-controls],label[for],[data-needs],[data-missing]')) {
    for (const a of ['aria-describedby', 'aria-labelledby', 'aria-controls', 'for', 'data-needs']) {
      for (const r of (el.getAttribute(a) || '').split(/\s+/).filter(Boolean)) if (!d.getElementById(r)) fail(`${where(el)}: ${a} → "${r}" does not exist`)
    }
  }
  for (const sec of d.querySelectorAll('[data-inv]')) {
    const inv = sec.getAttribute('data-inv')
    seenInv.set(inv, (seenInv.get(inv) || 0) + 1)
    const fa = sec.getAttribute('data-focus-after')
    if (fa) {
      const t = d.getElementById(fa)
      if (!t) fail(`${inv}: data-focus-after "${fa}" does not exist`)
      else if (!sec.contains(t)) fail(`${inv}: data-focus-after "${fa}" is outside the frame`)
      else if (!/^(A|BUTTON|INPUT|SELECT|TEXTAREA|SUMMARY)$/.test(t.tagName) && t.getAttribute('tabindex') === null) fail(`${inv}: focus target "${fa}" cannot take focus (no tabindex)`)
    }
    if (/\/(done|refused|flat-miss|session-ended|outcome-unknown|unreadable|failed|result-not-confirmed|second|noseat-read|norecord)/.test(inv) && !sec.querySelector('[role=status],[role=alert]') && !fa) fail(`${inv}: a result with no live region and no focus target`)
  }
  // links
  for (const a of d.querySelectorAll('a[href]')) {
    const h = a.getAttribute('href')
    if (/^(https?:)?\/\//.test(h)) { fail(`${f}: an external link ${h}`); continue }
    if (/^tel:/.test(h)) continue
    const [file, hash] = h.split('#')
    const target = file || f
    if (!docs.has(target)) { fail(`${where(a)}: link to a missing page ${h}`); continue }
    if (hash && !docs.get(target).window.document.getElementById(hash)) fail(`${where(a)}: link to a missing anchor ${h}`)
  }
  for (const b of d.querySelectorAll('button[data-go],[data-next]')) {
    const h = b.getAttribute('data-go') || b.getAttribute('data-next')
    if (!h) continue
    const [file, hash] = h.split('#')
    const target = file || f
    if (!docs.has(target) || (hash && !docs.get(target).window.document.getElementById(hash))) fail(`${where(b)}: control leads to a missing state ${h}`)
  }
  // sentences
  for (const el of d.querySelectorAll('[data-words]')) {
    const k = el.getAttribute('data-words')
    used[k[0]].add(k)
    if (!SENT.has(k)) fail(`${where(el)}: no sentence ${k}`)
    else if (!match(k, text(el))) fail(`${where(el)}: ${k} not verbatim: "${text(el).slice(0, 80)}"`)
  }
  for (const el of d.querySelectorAll('[data-register]')) {
    const r = el.getAttribute('data-register'); used.R.add(r)
    if (!REG.has(r)) fail(`${where(el)}: ${r} is not a point of part 6`)
    if (!/^FOR THE FOUNDER[’']S REGISTER/.test(text(el))) fail(`${where(el)}: a ${r} mark does not begin with the words`)
  }
  for (const el of d.querySelectorAll('[data-wire="none"]')) if (!el.closest('[data-register]')) fail(`${where(el)}: not-on-the-wire datum outside a register mark`)
  // holds
  for (const b of d.querySelectorAll('[data-ceremony="hold"]')) {
    if (b.tagName !== 'BUTTON' || b.type !== 'button' || b.closest('form')) fail(`${where(b)}: a hold that is not a type=button outside a form`)
    if (!b.querySelector('small') || !b.querySelector('[data-safety-motion][aria-hidden="true"]')) fail(`${where(b)}: a hold without its accountability line or its ring`)
    if (!/Dean Rivera/.test(b.querySelector('small')?.textContent || '')) fail(`${where(b)}: a hold whose accountability line does not carry the session’s name`)
    if (b.getAttribute('aria-disabled') === 'true') {
      const desc = (b.getAttribute('aria-describedby') || '').split(/\s+/).map((i) => d.getElementById(i)).filter(Boolean)
      if (!desc.some((x) => /^Not armed|Sent\./.test(text(x))) && !b.closest('[data-inv]')?.querySelector('[role=status]')) fail(`${where(b)}: an unarmed hold with no words saying why`)
    }
  }
  // fictional data, no network
  const body = d.body.textContent
  for (const m of body.matchAll(/[\w.+-]+@([\w-]+(?:\.[\w-]+)+)/g)) if (m[1] !== 'example.edu') fail(`${f}: address ${m[0]}`)
  for (const m of body.matchAll(/\b\d{3}[-.]\d{4}\b/g)) if (!/^555[-.]01\d\d$/.test(m[0])) fail(`${f}: number ${m[0]}`)
  for (const el of d.querySelectorAll('[src],link[href]')) fail(`${f}: loads ${el.getAttribute('src') || el.getAttribute('href')}`)
  if (/@import|url\(/.test([...d.querySelectorAll('style')].map((s) => s.textContent).join(''))) fail(`${f}: the stylesheet fetches`)
  if (d.documentElement.getAttribute('lang') !== 'en' || !d.documentElement.classList.contains('console')) fail(`${f}: html lacks lang="en" or class console`)

  // axe, each frame alone
  dom.window.eval(axeSource)
  const boxes = [...d.querySelectorAll('article.framebox')]
  for (const box of boxes) {
    const r = await dom.window.axe.run({ include: [['#' + box.id]] }, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] } })
    axeRuns++
    for (const v of r.violations) { axeViolations++; axeNodes += v.nodes.length; fail(`${box.id}: axe ${v.id} × ${v.nodes.length} (${v.help}) at ${v.nodes[0].target.join(' ')}`) }
    for (const v of r.incomplete) incomplete.set(v.id, (incomplete.get(v.id) || 0) + 1)
  }
  if (f === 'states.html') {
    const links = [...d.querySelectorAll('.statelist a')].map((a) => a.getAttribute('href'))
    out.push(`states.html lists ${links.length} frames; ${links.filter((h) => { const [p, h2] = h.split('#'); return frameIds.get(h2) === p }).length} of them land on the frame they name`)
    if (/MISSING/.test(d.body.textContent)) fail('states.html names a MISSING frame')
  }
}
const required = Object.entries(FRAMES).flatMap(([k, s]) => s.states.map((st) => `${k}/${st}`))
const missing = required.filter((r) => !seenInv.has(r))
const twice = [...seenInv].filter(([, n]) => n > 1).map(([k]) => k)
for (const m of missing) fail(`frame ${m} is missing`)
for (const t of twice) fail(`frame ${t} appears twice`)
const allH = [...SENT.keys()].filter((k) => k.startsWith('H-'))
const unusedH = allH.filter((k) => !used.H.has(k))

out.unshift(`VARIANT 1 · the room · ${new Date().toISOString()}`, `pages: ${files.join(', ')}`)
out.push(`frames: ${seenInv.size} present of ${required.length} required; missing ${missing.length}; twice ${twice.length}`)
out.push(`sentences used: ${used.S.size} seated, ${used.D.size} draft-today, ${used.H.size} of ${allH.length} his-to-write placeholders${unusedH.length ? ` (not used: ${unusedH.join(', ')})` : ''}; register points met in place: ${[...used.R].sort((a, b) => +a.slice(2) - +b.slice(2)).join(', ')}`)
out.push(`not met in place: ${[...REG].filter((r) => !used.R.has(r)).join(', ') || 'none'}`)
out.push('')
out.push(`FAILURES (${fails.length})`)
for (const x of fails) out.push('  ' + x)
out.push('')
out.push(`states checked: ${axeRuns} frames, each alone, by axe-core ${JSON.parse(fs.readFileSync(require.resolve('axe-core/package.json'), 'utf8')).version} in jsdom (wcag2a, wcag2aa, wcag21a, wcag21aa, wcag22aa)`)
out.push(`violations: ${axeViolations} rules, ${axeNodes} nodes`)
out.push(`incomplete (NOT passes; jsdom has no layout): ${[...incomplete].map(([k, n]) => `${k} in ${n} frames`).join(', ') || 'none'} — contrast, target size, reflow and focus are measured in the real engine: see browser.log`)
const txt = out.join('\n') + '\n'
fs.writeFileSync(path.join(HERE, 'check.log'), txt)
console.log(txt)
process.exit(fails.length ? 1 : 0)
