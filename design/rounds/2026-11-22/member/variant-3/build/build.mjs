// Builds variant 3 of the member-page round: pages/<state>.html for every state of the brief,
// the board (index.html), the list of states (states.html), REGISTER.md and WORDS.md.
// Run: node build/build.mjs   (from the variant folder; it needs jsdom from the repository's web/)
import fs from 'node:fs'
import path from 'node:path'
import { createRequire } from 'node:module'
import { ROOT, BRIEF, STATE_LINE, V_POINTS, WORDS, esc, setPage } from './lib.mjs'
import { frame } from './parts.mjs'
import { STATES } from './states.mjs'

const req = createRequire('[home]')
const { JSDOM } = req('jsdom')
const PAGES = path.join(ROOT, 'pages')
fs.mkdirSync(PAGES, { recursive: true })
for (const f of fs.readdirSync(PAGES)) if (f.endsWith('.html')) fs.unlinkSync(path.join(PAGES, f))

// pseudo-localisation: each letter marked, each sentence padded by 40 per cent; numbers untouched
const MAP = { a: 'à', b: 'ƀ', c: 'ç', d: 'ð', e: 'é', f: 'ƒ', g: 'ĝ', h: 'ĥ', i: 'î', j: 'ĵ', k: 'ķ', l: 'ļ', m: 'ɱ', n: 'ñ', o: 'ö', p: 'þ', q: 'ǫ', r: 'ŕ', s: 'š', t: 'ţ', u: 'û', v: 'ṽ', w: 'ŵ', x: 'ẋ', y: 'ý', z: 'ž',
  A: 'Å', B: 'Ɓ', C: 'Ç', D: 'Ð', E: 'É', F: 'Ƒ', G: 'Ĝ', H: 'Ĥ', I: 'Î', J: 'Ĵ', K: 'Ķ', L: 'Ļ', M: 'Ṁ', N: 'Ñ', O: 'Ö', P: 'Þ', Q: 'Ǫ', R: 'Ŕ', S: 'Š', T: 'Ţ', U: 'Û', V: 'Ṽ', W: 'Ŵ', X: 'Ẋ', Y: 'Ý', Z: 'Ž' }
const pseudoText = (s) => s.replace(/[A-Za-z]/g, (c) => MAP[c] || c)
const pad = (n) => { const k = Math.max(1, Math.ceil(n * 0.4)); const w = []; for (let i = 0; i < k; i += 6) w.push('·'.repeat(Math.min(6, k - i))); return ' ' + w.join(' ') }
function pseudo(html, whole) {
  const dom = new JSDOM(html)
  const doc = dom.window.document
  const skip = '.proto,.reg,.pagemark,script,style,a.tel,.slot,title'
  const roots = whole ? [doc.body] : [...doc.querySelectorAll('[data-pseudo-block]')]
  for (const root of roots) {
    for (const el of root.querySelectorAll('[data-w],[data-his]')) {
      if (el.closest('.proto,.reg,.pagemark')) continue
      const len = el.textContent.length
      el.appendChild(doc.createTextNode(pad(len)))
      el.setAttribute('data-pseudo-of', el.getAttribute('data-w') || el.getAttribute('data-his'))
      el.removeAttribute('data-w'); el.removeAttribute('data-his')
    }
    const walk = doc.createTreeWalker(root, 4)
    const nodes = []
    for (let n = walk.nextNode(); n; n = walk.nextNode()) nodes.push(n)
    for (const n of nodes) { if (n.parentElement && !n.parentElement.closest(skip)) n.nodeValue = pseudoText(n.nodeValue) }
    if (!whole) { const t = root.textContent; root.textContent = '⟦' + t + pad(t.length) + '⟧' }
  }
  return dom.serialize()
}

// what each page marks for the register, and which builder's words it carries, read from the page itself
const regUse = new Map(); const newUse = new Map()
function scan(id, html) {
  for (const m of html.matchAll(/data-register="([RV]-\d\d)">FOR THE FOUNDER'S REGISTER · [RV]-\d\d · ([^<]*)</g)) {
    if (!regUse.has(m[1])) regUse.set(m[1], new Map())
    const lines = regUse.get(m[1]); const t = m[2].replace(/&quot;/g, '"').replace(/&amp;/g, '&').replace(/&#39;/g, "'")
    if (!lines.has(t)) lines.set(t, new Set())
    lines.get(t).add(id)
  }
  const dom = new JSDOM(html)
  for (const el of dom.window.document.querySelectorAll('[data-w="NEW"]')) {
    const t = el.textContent.trim()
    if (!newUse.has(t)) newUse.set(t, new Set())
    newUse.get(t).add(id)
  }
  for (const el of dom.window.document.querySelectorAll('[data-ok],[data-no]')) {
    for (const a of ['data-ok', 'data-no']) {
      const t = el.getAttribute(a); if (!t) continue
      if (!newUse.has(t)) newUse.set(t, new Set())
      newUse.get(t).add(id + ' (said by the script)')
    }
  }
}

const order = BRIEF.states.map((s) => s.id)
const byId = Object.fromEntries(STATES.map((s) => [s.id, s]))
const missing = order.filter((id) => !byId[id])
if (missing.length) { console.error('states not drawn: ' + missing.join(' ')); process.exit(1) }
for (const id of order) {
  const s = byId[id]
  setPage(id)
  let html = frame(s, s.main())
  if (s.pseudo) html = pseudo(html, true)
  else if (html.includes('data-pseudo-block')) html = pseudo(html, false)
  if (!html.startsWith('<!doctype html>')) html = '<!doctype html>\n' + html.replace(/^<!DOCTYPE html>\n?/, '')
  fs.writeFileSync(path.join(PAGES, id + '.html'), html)
  scan(id, html)
}

// ── the board and the list of states ─────────────────────────────────────
const screens = BRIEF.screens
const WALKS = [
  ['W1', 'She reports a blocked entrance, is told it was received, and keeps her way back.', ['M-01.a', 'M-03.a', 'M-03.b', 'M-03.c', 'M-03.d', 'M-03.f', 'M-04.a']],
  ['W2', 'Her words name danger.', ['M-03.f', 'M-06.a', 'M-06.b', 'M-06.c', 'M-06.d', 'M-06.e', 'M-08.a']],
  ['W3', 'The network fails as she sends.', ['M-03.g', 'M-03.h', 'M-03.i', 'M-02.a']],
  ['W4', 'She returns a week later to a report closed without confirmation, says this is wrong, and returns again to an answer.', ['M-11.h', 'M-13.a', 'M-13.b', 'M-12.b', 'M-12.d', 'M-12.e', 'M-12.f', 'M-12.g', 'M-12.i', 'M-13.d']],
  ['W5', 'She reported by text; she opens her link on her phone; later she is asked whether the fix held, and says No.', ['M-17.a', 'M-17.b', 'M-11.d', 'M-20.a', 'M-20.c', 'M-20.g']],
  ['W6', 'A person at the place named opens an urgent notice\'s link. Later the notice is corrected.', ['M-19.a', 'M-19.b', 'M-19.c', 'M-19.e', 'M-19.j', 'M-19.k']],
  ['W7', 'A member who uses a screen reader signs in with a code and reads her record.', ['M-24.a', 'M-24.b', 'M-24.c', 'M-24.d', 'M-24.e', 'M-24.f', 'M-25.a', 'M-25.b', 'M-25.c', 'M-25.d', 'M-25.e']],
  ['W8', 'A member who was never warned asks whether she should have been.', ['M-26.a', 'M-26.b', 'M-26.c', 'M-26.e', 'M-16.a', 'M-16.d', 'M-16.f']],
  ['W9', 'A link opens nothing; a link is opened too often.', ['M-15.a', 'M-15.c', 'M-09.a', 'M-10.a']],
  ['W10', 'She stops routine email.', ['M-23.a', 'M-23.b', 'M-23.c', 'M-23.d']],
  ['W11', 'She reads Spanish; she reads a right-to-left script.', ['M-27.a', 'M-27.b', 'M-27.c', 'M-27.d', 'M-11.d', 'M-06.a']],
]
const shortLine = (id) => {
  const t = STATE_LINE[id].line.replace(/^·\s*/, '').replace(/`/g, '')
  const cut = t.search(/\.\s/)
  return cut > 0 ? t.slice(0, cut + 1) : t.slice(0, 140)
}
const docHead = (title) => `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<link rel="stylesheet" href="member.css">
</head>
<body class="member board">`
const boardScreens = screens.map((sc) => {
  const states = BRIEF.states.filter((s) => s.screen === sc.id).map((st) => {
    const s = byId[st.id]
    const go = (s.go || []).map(([g, label]) => `<a href="pages/${g}.html">${g}</a> ${esc(label)}`).join(' · ')
    return `<li><span class="sid"><a href="pages/${st.id}.html">${st.id}</a></span> · ${esc(shortLine(st.id))}<br><span class="bld">${esc(s.build || '')}</span>${go ? `<br><span class="go">From here: ${go}</span>` : ''}</li>`
  }).join('\n')
  return `<section class="screen" aria-labelledby="h-${sc.id}"><h2 id="h-${sc.id}">${sc.id} · ${esc(sc.title)}</h2><ul class="states">${states}</ul></section>`
}).join('\n')
const walks = WALKS.map(([w, who, ids]) => `<li><strong>${w}</strong> · ${esc(who)} ${ids.map((i) => `<a href="pages/${i}.html">${i}</a>`).join(' → ')}</li>`).join('\n')
const index = `${docHead('Her copy of the record — member pages, variant 3')}
<main class="col" id="main">
<p class="prov">Member-page round · issue #507 · variant 3 of 3 · prototype on fictional data</p>
<h1>Her copy of the record</h1>
<p>A member's page is her own view of the record of her matter: what was said, what was done, what was decided, each entry complete and separate with its own state in its own words. What is not known is an entry that says so; what is withheld is an entry that says it is withheld. Help still comes first on every page: the standing line, then the one fact that is true now, then the account.</p>
<p class="dim">Every state of the brief (158, in its order) is a standalone page under <code>pages/</code>, whole with scripts off. Acts are joined by ordinary links and forms, so every walk works by keyboard and without script. The grey band at the foot of each page is the prototype's own scaffolding, not part of the page; <code>?clean</code> on any page hides the register's notes.</p>
<p class="reg" data-register="R-01">FOR THE FOUNDER'S REGISTER · R-01 · the candidate draws no member page; this variant holds every member page to the console's five laws, three voices and eleven DON'Ts all the same</p>
<p class="reg" data-register="R-02">FOR THE FOUNDER'S REGISTER · R-02 · the sealed palette in both themes, scoped to one class on the page, in place of the member sheet's blue accent; the theme follows the device (R-03)</p>
<p><a class="ghost" href="states.html">Every state, as one list</a> · <a class="ghost" href="NOTES.md">NOTES.md</a> · <a class="ghost" href="REGISTER.md">REGISTER.md</a> · <a class="ghost" href="WORDS.md">WORDS.md</a> · <a class="ghost" href="check.log">check.log</a></p>
<h2>The eleven walks</h2>
<ul class="states">${walks}</ul>
<h2>Every screen, every state</h2>
<p class="dim">Under each state: whether it is served today, owed by a named open issue, or needs a new read, field or ruling; and the states its acts lead to.</p>
${boardScreens}
<p class="dim">Checked in Chrome Headless Shell 159 (one process, on this machine) at 1280, 640 and 320 CSS pixels, and in jsdom with axe-core 4.12.1: see check.log. Not checked: WebKit (what an iPhone runs), a real screen reader, a member's own browser.</p>
</main>
</body>
</html>
`
fs.writeFileSync(path.join(ROOT, 'index.html'), index)
const list = `${docHead('Every state — member pages, variant 3')}
<main class="col" id="main">
<p class="prov">Member-page round · variant 3 · every state of the brief, in its order</p>
<h1>Every state</h1>
<p class="dim">${order.length} states. Each link opens the state's page as a member would be served it. <a href="index.html">Back to the board</a>.</p>
${screens.map((sc) => `<h2>${sc.id} · ${esc(sc.title)}</h2><ul class="states">${BRIEF.states.filter((s) => s.screen === sc.id).map((st) => `<li><span class="sid"><a href="pages/${st.id}.html">${st.id}</a></span> · ${esc(shortLine(st.id))}</li>`).join('')}</ul>`).join('\n')}
</main>
</body>
</html>
`
fs.writeFileSync(path.join(ROOT, 'states.html'), list)

// ── REGISTER.md and WORDS.md, generated from the pages themselves ───────────
const regIds = [...regUse.keys()].sort((a, b) => (a[0] === b[0] ? +a.slice(2) - +b.slice(2) : a[0] === 'R' ? -1 : 1))
let reg = `# REGISTER — variant 3, "Her copy of the record"

Generated by \`build/build.mjs\` from the pages themselves: every place a page is marked FOR THE FOUNDER'S REGISTER, by the R number of the brief's part 6, then every new point this variant found (V-01 onward). The board (\`index.html\`) also carries R-01 and R-02.

`
for (const id of regIds) {
  const lines = regUse.get(id)
  reg += `## ${id}\n\n`
  if (id.startsWith('V')) reg += `${V_POINTS[id] || ''}\n\n`
  for (const [line, pages] of lines) reg += `- ${line} — ${[...pages].sort().join(' ')}\n`
  reg += '\n'
}
fs.writeFileSync(path.join(ROOT, 'REGISTER.md'), reg)
let wd = `# WORDS — the builder's words this variant wrote

Generated by \`build/build.mjs\` from the pages: every element marked \`data-w="NEW"\`, and every word a script shows later. Each is a routine label, confirmation or error inside approved behaviour, 20 words or fewer. None is about safety, consent, privacy, a right, an appeal or a promise; where one came near that line it is marked for the register instead (V-02, V-04, V-09). The prototype's own scaffolding (the grey band at the foot of each page, the board, the list of states, the "PROTOTYPE" labels) is not member text and is not listed.

| words | pages |
|---|---|
`
for (const [t, pages] of [...newUse.entries()].sort((a, b) => a[0].localeCompare(b[0]))) {
  const ps = [...pages].sort()
  wd += `| ${t.replace(/\|/g, '\\|')} | ${ps.length > 8 ? ps.slice(0, 8).join(' ') + ` … (${ps.length} pages)` : ps.join(' ')} |\n`
}
fs.writeFileSync(path.join(ROOT, 'WORDS.md'), wd)
console.log(`built ${order.length} pages; register points ${regIds.length}; builder's words ${newUse.size}`)
