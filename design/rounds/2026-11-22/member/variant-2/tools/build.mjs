// Builds variant 2 of the member-page round: pages/<state>.html for every
// state of BRIEF.md part 2, the board (index.html), the list (states.html),
// WORDS.md and REGISTER.md. Run: node tools/build.mjs
import { writeFileSync, mkdirSync, readdirSync, unlinkSync } from 'node:fs'
import path from 'node:path'
import { ROOT, STATES, SCREENS, LOG, setPage, esc, WORDS } from './lib.mjs'
import { page } from './frame.mjs'
import { R } from './register.mjs'
import { WEB } from './states-web.mjs'
import { RECEIPT } from './states-receipt.mjs'
import { NOTICE } from './states-notice.mjs'
import { DOOR } from './states-door.mjs'

const SPECS = { ...WEB, ...RECEIPT, ...NOTICE, ...DOOR }
const missing = STATES.map((s) => s.id).filter((id) => !SPECS[id])
if (missing.length) { console.error('no spec for: ' + missing.join(' ')); process.exit(1) }

// What each state stands on (rubric question 8): served today; owed by a
// named open issue; or needs a new read, field or ruling.
const BUILD = {
  'M-01': 'Served today. New: the sealed palette and the number targets (CSS only).',
  'M-01.b': 'Served today; making the emergency number and "campus safety" dial needs a change to the API pages\' template (ride_back._html).',
  'M-02': 'Served today (web/index.html).',
  'M-02.b': 'Needs a server-rendered help page at the root (index.html\'s own note names it the upgrade).',
  'M-03': 'Served today.',
  'M-03.d': 'Served today; the always-pressable button with a hint replaces the disabled one (client only).',
  'M-03.e': 'Needs builder\'s words at the field (client only; no route change).',
  'M-03.g': 'Needs a client timer to say "still trying" (no route change).',
  'M-03.j': 'Needs the page to tell the route\'s refusal (Invalid report input.) from a lost reply (client only).',
  'M-04': 'Served today. The copy control is client only (R-17).',
  'M-04.d': 'Served today; her way back without her link waits on her own door (#504).',
  'M-05': 'Served today.',
  'M-06': 'Served today.',
  'M-06.g': 'Served today; the queued-contest sentence is owed by the code\'s own note (ReportPage.tsx:190-192).',
  'M-07': 'Served today.',
  'M-07.b': 'Owed by #604 (focus while the contest is sent).',
  'M-07.e': 'Owed by #445: his sentence is on another branch.',
  'M-07.f': 'Needs the page to tell a refusal from a lost reply (client only).',
  'M-08': 'Served today; the campus resource is owed by #538 (ruling 218).',
  'M-09': 'Served today.',
  'M-09.b': 'Served today; the body is untrue here (#445).',
  'M-10': 'Owed by #445: pages in place of the framework\'s own answers.',
  'M-11': 'Served today: the same Status read (receipt_door.py:258-264); the page is restyled. A per-state title needs receipt_door.TITLE to vary.',
  'M-12': 'Served today for one contest (appeal.receipt).',
  'M-12.h': 'Owed by the drafted issue on a true answer to a contested handling (#627, #635); the answers are his.',
  'M-12.i': 'Owed by #624: the read returns every contest, not the newest.',
  'M-12.j': 'Owed by #634 (the clock); the sentence is his if he wants one.',
  'M-12.k': 'Owed by #548 and #536 (a published name); ruling 215.',
  'M-13': 'Served today.',
  'M-13.c': 'Needs new behaviour: the route answers a refused contest with her page, the error and her words (app.py:744-746 returns the page unchanged).',
  'M-13.d': 'Needs a new read: the door must learn that her contest collapsed into an open one (appeal.py:73-76), and his sentence (H-05).',
  'M-13.f': 'Served today (the outage page); his sentence on a second page is his (R-27).',
  'M-13.g': 'Needs engineering: a page between sending and showing (R-28).',
  'M-13.h': 'Not drawable: her browser\'s own page. Would need new behaviour (R-27).',
  'M-14': 'Served today; the numbers as links need a template change.',
  'M-15': 'Served today.',
  'M-15.c': 'Owed by the framed decision on the receipt door\'s throttle (#630, ruling 165).',
  'M-16': 'Served today.',
  'M-17': 'Owed by the drafted issue on the texted reporter\'s way back (#637).',
  'M-17.d': 'Served today (the reply).',
  'M-18': 'Owed by #485 (a reference for a queued report).',
  'M-19': 'Served today (restyled; the order changed). Published names and dates as slots need ruling 215, #536, #548.',
  'M-19.b': 'Owed by ruling 216\'s unit (the notice\'s own words on the page).',
  'M-19.j': 'Owed by ruling 216\'s unit; the two sentences are his.',
  'M-19.k': 'Owed by #445 / R-35: a page in place of raw JSON.',
  'M-20': 'Served today.',
  'M-20.g': 'Owed (R-35): a page in place of raw JSON.',
  'M-20.f': 'Served today (the refusal); its page is owed (R-35).',
  'M-21': 'Needs new behaviour: ride_back.askable refuses people beyond the reporter; seated, unbuilt.',
  'M-22': 'Needs new behaviour: ruling 207; waits on #504 and a web report\'s real author.',
  'M-23': 'Served today.',
  'M-23.c': 'Needs a page in place of the JSON refusal (R-35).',
  'M-24': 'Owed by #504 (member_code.py is not in the tree).',
  'M-25': 'Owed by #504 and #496 (member_record.py is not in the tree); its fields are not established.',
  'M-26': 'Owed by the framed decision #631, then #504.',
  'M-27': 'Owed by #522 and #535 (her language on the record; reviewed variants).',
  'M-27.c': 'Owed by ruling 348\'s unit; the message is his.',
  'M-28': 'Owed by #528 (ruling 206).',
}
const buildOf = (id) => BUILD[id] || BUILD[id.slice(0, 4)] || ''

// ── pages ───────────────────────────────────────────────────────────────
mkdirSync(path.join(ROOT, 'pages'), { recursive: true })
for (const f of readdirSync(path.join(ROOT, 'pages'))) unlinkSync(path.join(ROOT, 'pages', f))
const BUILT = {}
const SEEN = { NEW: {}, REG: {} }
for (const s of STATES) {
  setPage(s.id)
  const spec = SPECS[s.id]()
  spec.id = s.id
  BUILT[s.id] = spec
  const html = page(spec)
  writeFileSync(path.join(ROOT, 'pages', s.id + '.html'), html)
  // the record of words and marks is read back from the page itself, so it
  // is true of what was written, whatever was computed when
  const body = html.replace(/<nav class="proto[\s\S]*?<\/nav>/, '')
  const un = (t) => t.replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&')
  for (const m of body.matchAll(/data-w="NEW"[^>]*>([^<]*)</g)) (SEEN.NEW[un(m[1])] = SEEN.NEW[un(m[1])] || new Set()).add(s.id)
  for (const m of body.matchAll(/data-register="([^"]+)">FOR THE FOUNDER'S REGISTER · [^ ]+ · ([^<]*)<\/p>/g)) {
    const e = (SEEN.REG[m[1]] = SEEN.REG[m[1]] || { lines: new Set(), pages: new Set() }); e.lines.add(un(m[2])); e.pages.add(s.id)
  }
}

// ── the board ───────────────────────────────────────────────────────────
const shell = (title, body) => `<!doctype html>
<html lang="en" class="member board">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(title)}</title>
<link rel="stylesheet" href="member.css">
</head>
<body>
${body}
</body>
</html>
`
const WALKS = [
  ['W1', 'She reports a blocked entrance, is told it was received, and keeps her way back.', ['M-01.a', 'M-03.a', 'M-03.d', 'M-03.f', 'M-04.a']],
  ['W2', 'Her words name danger.', ['M-03.f', 'M-06.a', 'M-06.b', 'M-06.c', 'M-06.d', 'M-06.e', 'M-08.a']],
  ['W3', 'The network fails as she sends.', ['M-03.g', 'M-03.h', 'M-03.i', 'M-02.a']],
  ['W4', 'She returns to a report closed without confirmation, says this is wrong, returns to an answer.', ['M-11.h', 'M-13.a', 'M-13.b', 'M-12.b', 'M-12.d', 'M-12.e', 'M-12.f', 'M-12.g', 'M-12.i', 'M-13.d']],
  ['W5', 'She reported by text, opens her link on her phone, and later answers No.', ['M-17.a', 'M-17.b', 'M-11.d', 'M-20.a', 'M-20.c', 'M-20.g']],
  ['W6', 'A person at the place opens an urgent notice; later it is corrected.', ['M-19.a', 'M-19.b', 'M-19.c', 'M-19.e', 'M-19.j', 'M-19.k']],
  ['W7', 'A member with a screen reader signs in with a code and reads her record.', ['M-24.a', 'M-24.b', 'M-24.c', 'M-24.d', 'M-24.e', 'M-24.f', 'M-25.a', 'M-25.b', 'M-25.c', 'M-25.d', 'M-25.e']],
  ['W8', 'A member who was never warned asks whether she should have been.', ['M-26.a', 'M-26.b', 'M-26.c', 'M-26.e', 'M-16.a', 'M-16.d', 'M-16.f']],
  ['W9', 'A link opens nothing; a link is opened too often.', ['M-15.a', 'M-15.c', 'M-09.a', 'M-10.a']],
  ['W10', 'She stops routine email.', ['M-23.a', 'M-23.b', 'M-23.c', 'M-23.d']],
  ['W11', 'She reads Spanish; she reads a right-to-left script.', ['M-27.a', 'M-27.b', 'M-27.c', 'M-27.d']],
]
const link = (id) => `<a class="sid" href="pages/${id}.html">${id}</a>`
const screensHtml = SCREENS.map((sc) => {
  const rows = STATES.filter((s) => s.screen === sc.id).map((s) => {
    const b = BUILT[s.id]
    return `<tr><td>${link(s.id)}</td><td>${esc(b.desc)}</td><td>${(b.leads || []).map((x) => `<a class="sid" href="pages/${x}.html">${x}</a>`).join(' ') || '—'}</td><td>${esc(buildOf(s.id))}</td></tr>`
  }).join('\n')
  return `<section aria-labelledby="h-${sc.id}"><h2 id="h-${sc.id}">${esc(sc.id)} · ${esc(sc.title)}</h2>
<table><thead><tr><th scope="col">State</th><th scope="col">What the page does</th><th scope="col">Leads to</th><th scope="col">What it stands on</th></tr></thead>
<tbody>
${rows}
</tbody></table></section>`
}).join('\n')

writeFileSync(path.join(ROOT, 'index.html'), shell('Member pages, variant 2: one thing, then the rest', `<header class="col"><p class="kick">Member-page round · issue #507 · variant 2 of 3 · fictional data only</p></header>
<main class="col">
<h1>One thing, then the rest</h1>
<p class="said">Every page decides what this person most likely came for at this moment and gives that the page: one answer or one act, whole, above anything else. Everything else the record holds is still there, gathered beneath, each fold named by what it holds.</p>
<p>The standing line is first on every page and is never folded. Danger, uncertainty, an answer to her contest, a refusal and a warning about her link are never folded. Acts that are not this moment's act, and facts that are not about now, fold down, and every fold of a fact is marked for his register.</p>
<p><a class="waylink" href="states.html">Every state, in order, one link each<span class="go" aria-hidden="true">→</span></a></p>
<section aria-labelledby="h-reg"><h2 id="h-reg">Stated on the board, as the brief asks</h2>
<p class="reg" data-register="R-01">FOR THE FOUNDER'S REGISTER · R-01 · ${esc(R['R-01'])}</p>
<p class="reg" data-register="R-02">FOR THE FOUNDER'S REGISTER · R-02 · ${esc(R['R-02'])}</p>
<p class="reg" data-register="R-03">FOR THE FOUNDER'S REGISTER · R-03 · ${esc(R['R-03'])}</p>
<p class="reg" data-register="R-06">FOR THE FOUNDER'S REGISTER · R-06 · ${esc(R['R-06'])}</p>
<p class="reg" data-register="R-07">FOR THE FOUNDER'S REGISTER · R-07 · ${esc(R['R-07'])}</p>
<p class="reg" data-register="R-10">FOR THE FOUNDER'S REGISTER · R-10 · ${esc(R['R-10'])}</p>
<p class="reg" data-register="R-11">FOR THE FOUNDER'S REGISTER · R-11 · ${esc(R['R-11'])}</p>
<p class="reg" data-register="R-43">FOR THE FOUNDER'S REGISTER · R-43 · ${esc(R['R-43'])}</p>
<p class="reg" data-register="V-19">FOR THE FOUNDER'S REGISTER · V-19 · ${esc(R['V-19'])}</p>
<p class="reg" data-register="V-20">FOR THE FOUNDER'S REGISTER · V-20 · ${esc(R['V-20'])}</p>
</section>
<section aria-labelledby="h-walks"><h2 id="h-walks">The eleven walks</h2>
<ul>${WALKS.map(([id, t, ids]) => `<li><strong>${id}</strong> ${esc(t)} ${ids.map(link).join(' → ')}</li>`).join('\n')}</ul>
</section>
<section aria-labelledby="h-what"><h2 id="h-what">What this does not show</h2>
<p>Checked in one engine only: Chrome Headless Shell 159, run as a single process, on this machine. That is not how a member's browser runs. WebKit, what an iPhone runs, was not checked. No screen reader was run; the screen-reader route was read from the markup.</p>
</section>
${screensHtml}
</main>`))

writeFileSync(path.join(ROOT, 'states.html'), shell('Member pages, variant 2: every state', `<main class="col">
<h1>Every state, one link each</h1>
<p>${STATES.length} states of the brief's inventory, in its order. Each opens as the page a member would be served, with scripts off or on. <a href="index.html">The board</a> says what each does and what it stands on.</p>
${SCREENS.map((sc) => `<section aria-labelledby="s-${sc.id}"><h2 id="s-${sc.id}">${esc(sc.id)} · ${esc(sc.title)}</h2><ul>
${STATES.filter((s) => s.screen === sc.id).map((s) => `<li>${link(s.id)} ${esc(BUILT[s.id].desc)}</li>`).join('\n')}
</ul></section>`).join('\n')}
</main>`))

// ── WORDS.md and REGISTER.md ────────────────────────────────────────────
const byText = SEEN.NEW
let wm = `# WORDS: every builder's word this variant wrote\n\nGenerated by tools/build.mjs. Each is marked \`data-w="NEW"\` where it stands. None is a sentence about safety, consent, privacy, a right, an appeal or a promise; slots in square brackets are drawn places, not words.\n\n| words | pages |\n|---|---|\n`
for (const [t, pages] of Object.entries(byText).sort()) wm += `| ${t.replace(/\|/g, '\\|')} | ${[...pages].sort().join(' ')} |\n`
wm += `\nTwo more, written by the page's one small script when her browser allows copying her link (M-04, M-06, M-07): "Copied." and "This browser did not allow copying. Press and hold the link instead."\n\n## Prototype scaffolding (not a member's word)\n\nThe strip at the foot of each page (dashed rule, mono) joins the states for a judge: "Prototype scaffolding, not a page of the product.", "State", the state id and a one-line description, "Leads to:", "The board", "Every state". It is not part of any page as served.\n`
writeFileSync(path.join(ROOT, 'WORDS.md'), wm)

let rm = `# REGISTER: every place this variant marked FOR THE FOUNDER'S REGISTER\n\nGenerated by tools/build.mjs from the marks in the pages. R-nn are the brief's points (part 6); V-nn are points this variant found. R-01, R-02, R-03, R-06, R-07, R-10, R-11 bind every page and are stated on the board.\n\n`
const BOARD = ['R-01', 'R-02', 'R-03', 'R-06', 'R-07', 'R-10', 'R-11', 'R-43', 'V-19', 'V-20']
const ids = new Set([...Object.keys(SEEN.REG), ...BOARD])
for (const id of [...ids].sort()) {
  const e = SEEN.REG[id]
  const lines = e ? [...e.lines] : [R[id]]
  rm += `## ${id}\n\n${lines.map((l) => '- ' + l).join('\n')}\n\nMarked in place on: ${e ? [...e.pages].sort().join(' ') : ''}${BOARD.includes(id) ? (e ? '; and ' : '') + 'stated on the board (binds every page)' : ''}\n\n`
}
writeFileSync(path.join(ROOT, 'REGISTER.md'), rm)
console.log(`built ${STATES.length} pages; ${Object.keys(byText).length} builder's words; ${ids.size} register points`)
