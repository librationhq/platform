#!/usr/bin/env node
/* VARIANT 1's OWN CHECK. Run from the repository's web folder so jsdom and axe-core resolve:
     cd [home] && node <variant>/tools/check.cjs <variant>
   1. Runs the brief's floor tool (check/floor-check.cjs) and keeps its whole output in CHECK.txt.
   2. Its own checks, per page, in jsdom (no layout): axe-core WCAG 2.0/2.1/2.2 A+AA; the standing
      line is the header's first words and the header comes before main; one page mark; one h1 and
      one main; the route to a named human is the footer's first thing on every page; every link,
      form action and formaction resolves to a file in the folder; every state page is reachable
      from states.html and from the board; nothing points at another host; every form sends without
      script; a field in error is tied to words; a result reached without a new page is in a live
      region; the only script is ../focus.js.
   3. Reads tools/browser-results.json (the real-engine run) and summarises it.
   Writes check.log (everything) and CHECK.txt (the floor tool's own output). Changes nothing else. */
'use strict'
const fs = require('fs')
const path = require('path')
const { execFileSync } = require('child_process')
const req = require('module').createRequire(path.join(process.cwd(), 'package.json'))
const { JSDOM, VirtualConsole } = req('jsdom')
const axe = req('axe-core')

const V = path.resolve(process.argv[2])
const PAGES = path.join(V, 'pages')
const BRIEFCHECK = path.join(path.dirname(V), 'check')
const states = JSON.parse(fs.readFileSync(path.join(BRIEFCHECK, 'states.json'), 'utf8')).states.map((s) => s.id)
const words = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(BRIEFCHECK, 'words.json'), 'utf8')).entries.map((e) => [e.id, e.text]))
const SAFETY = ['P-SAFE-WEB', 'S-SAFE', 'P-NP-911'].map((i) => words[i].replace(/\s+/g, ''))
const log = []
const say = (s) => { log.push(s); console.log(s) }
let fails = 0
const fail = (p, s) => { fails++; say(`FAIL ${p.padEnd(16)} ${s}`) }

// 1. the brief's floor tool
let floor = ''
try {
  floor = execFileSync('node', [path.join(BRIEFCHECK, 'floor-check.cjs'), V], { encoding: 'utf8', maxBuffer: 64e6 })
} catch (e) { floor = (e.stdout || '') + (e.stderr || '') }
fs.writeFileSync(path.join(V, 'CHECK.txt'),
  'CHECK.txt — the brief\'s floor tool (check/floor-check.cjs, jsdom 30.0.1 + axe-core 4.12.1), run over this folder on '
  + new Date().toISOString().slice(0, 10) + '.\n'
  + 'Its LIST lines are argued in NOTES.md ("What the checks say, argued"). The real-engine run that this tool cannot do is in check.log, part 3.\n\n'
  + floor)
const floorTail = floor.trim().split('\n').slice(-3)
say('== 1. THE BRIEF\'S FLOOR TOOL (whole output in CHECK.txt)')
floorTail.forEach((l) => say('   ' + l))
const floorFails = (floor.match(/^FAIL (?!\d+ ·)/mg) || []).length
say(`   FAIL lines: ${floorFails}`)

// 2. own checks
say('\n== 2. THIS VARIANT\'S OWN CHECKS (jsdom, no layout)')
const files = fs.readdirSync(PAGES).filter((f) => f.endsWith('.html')).sort()
const exists = (from, href) => {
  const clean = href.split('#')[0].split('?')[0]
  if (!clean) return true
  return fs.existsSync(path.resolve(path.dirname(from), clean))
}
const linksFrom = {}
;(async () => {
  let axeV = 0; const axeInc = {}
  for (const f of files) {
    const file = path.join(PAGES, f); const pid = f.replace(/\.html$/, '')
    const dom = new JSDOM(fs.readFileSync(file, 'utf8'), { runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: new VirtualConsole() })
    const doc = dom.window.document
    dom.window.eval(axe.source)
    const r = await dom.window.axe.run(doc, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] }, resultTypes: ['violations', 'incomplete'] })
    for (const v of r.violations) { axeV++; fail(pid, `axe ${v.id}: ${v.help}`) }
    for (const i of r.incomplete) axeInc[i.id] = (axeInc[i.id] || 0) + 1
    const header = doc.querySelector('body > header'); const main = doc.querySelector('main'); const footer = doc.querySelector('body > footer')
    if (!header || !main || !footer) fail(pid, 'the page is not header, main, footer')
    else {
      if (header.compareDocumentPosition(main) & 2) fail(pid, 'main comes before the standing line')
      const first = header.textContent.replace(/\s+/g, '')
      if (!SAFETY.some((s) => first.startsWith(s))) fail(pid, `the header's first words are not a registered safety sentence: ${header.textContent.trim().slice(0, 50)}`)
      const route = footer.querySelector('[data-his="H-29"]')
      if (!route || footer.querySelector('.col').firstElementChild !== route.closest('p')) fail(pid, 'the route to a named human is not first in the footer')
    }
    if (doc.querySelectorAll('h1').length !== 1) fail(pid, 'not exactly one h1')
    if (doc.querySelectorAll('main').length !== 1) fail(pid, 'not exactly one main')
    const markCount = (doc.body.textContent.match(/DRAFT, not locked/g) || []).length
    if (markCount !== 1) fail(pid, `page mark ${markCount} times`)
    // links and forms
    linksFrom[pid] = []
    for (const el of doc.querySelectorAll('[href],[src],[action],[formaction]')) {
      for (const a of ['href', 'src', 'action', 'formaction']) {
        const v = el.getAttribute(a); if (v == null) continue
        if (/^(https?:)?\/\//i.test(v)) fail(pid, `${a} points at another host: ${v}`)
        else if (/^tel:/.test(v)) { if (!/^tel:(911|555-01\d\d)$/.test(v)) fail(pid, `a tel: link outside the cast: ${v}`) }
        else if (!exists(file, v)) fail(pid, `${a}="${v}" resolves to no file`)
        else if (/\.html/.test(v)) linksFrom[pid].push(path.basename(v.split('#')[0], '.html'))
      }
    }
    for (const form of doc.querySelectorAll('form')) {
      if (!form.getAttribute('method')) fail(pid, 'a form with no method')
      if (!form.querySelector('button[type=submit], button:not([type])')) fail(pid, 'a form that cannot be sent without script')
    }
    for (const b of doc.querySelectorAll('button')) if (!b.closest('form')) fail(pid, `a button outside any form: ${b.textContent.trim()}`)
    for (const el of doc.querySelectorAll('[aria-invalid=true]')) {
      const ids = (el.getAttribute('aria-describedby') || '').split(/\s+/)
      if (!ids.some((i) => doc.getElementById(i) && doc.getElementById(i).textContent.trim())) fail(pid, 'a field in error tied to no words')
    }
    for (const el of doc.querySelectorAll('[data-focus]')) {
      if (!doc.querySelector('script[src="../focus.js"]')) fail(pid, 'data-focus with no focus script')
      if (!el.closest('[role=status], main') ) fail(pid, 'focus target outside main')
    }
    for (const s of doc.querySelectorAll('script')) if (s.getAttribute('src') !== '../focus.js' || s.textContent.trim()) fail(pid, 'a script other than ../focus.js')
    for (const el of doc.querySelectorAll('[lang]')) if (!/^(en|es)$/.test(el.getAttribute('lang'))) fail(pid, `an unexpected lang: ${el.getAttribute('lang')}`)
    if (/M-27\.d/.test(pid) && doc.documentElement.getAttribute('dir') !== 'rtl') fail(pid, 'the right-to-left page has no dir=rtl on its root')
    for (const a of doc.querySelectorAll('a[href^="tel:"]')) if (/\d/.test(a.textContent) && a.getAttribute('dir') !== 'ltr') fail(pid, `a number that is not held left to right: ${a.textContent}`)
    dom.window.close()
  }
  say(`   pages read: ${files.length} (${states.length} states of part 2, plus ${files.length - states.length} alternates)`)
  say(`   axe-core in jsdom: ${axeV} violations; could not judge: ${JSON.stringify(axeInc)} (jsdom has no layout; the engine run below judges contrast)`)
  // reachability from states.html and from the board
  for (const board of ['states.html', 'index.html']) {
    const d = new JSDOM(fs.readFileSync(path.join(V, board), 'utf8')).window.document
    const linked = new Set([...d.querySelectorAll('a[href^="pages/"]')].map((a) => path.basename(a.getAttribute('href'), '.html')))
    for (const a of d.querySelectorAll('a[href]')) if (!/^(check\.log|CHECK\.txt)$/.test(a.getAttribute('href')) && !exists(path.join(V, board), a.getAttribute('href'))) fail(board, `link to nothing: ${a.getAttribute('href')}`)
    const missing = states.filter((s) => !linked.has(s))
    if (missing.length) fail(board, `states not linked: ${missing.join(' ')}`)
    else say(`   ${board}: every one of the ${states.length} states is linked`)
  }
  const reached = new Set(); const q = ['M-03.d']
  while (q.length) { const p = q.shift(); if (reached.has(p)) continue; reached.add(p); for (const n of linksFrom[p] || []) if (!reached.has(n) && linksFrom[n]) q.push(n) }
  say(`   by the pages' own links and forms alone, from the report page M-03.d: ${reached.size} of ${files.length} pages reachable (the rest are reached from a message, a link in an email, or a link she holds; all are on states.html)`)
  say(`   own checks: ${fails} FAIL`)

  // 3. the real engine
  say('\n== 3. THE REAL ENGINE (tools/browser-check.mjs; results in tools/browser-results.json; screenshots in shots/)')
  const rp = path.join(V, 'tools', 'browser-results.json')
  if (!fs.existsSync(rp)) { say('   NOT RUN: tools/browser-results.json is absent'); fails++ } else {
    const R = JSON.parse(fs.readFileSync(rp, 'utf8'))
    const pages = Object.entries(R.pages)
    say(`   engine: ${R.engine} (${R.userAgent.slice(0, 80)}) · axe-core ${R.axe} inside the engine · run ${R.when}`)
    say(`   states checked: ${pages.length} pages × 4 runs (1280, 640 and 320 CSS px in the dark theme; 320 px in the light theme)`)
    const W = [1280, 640, 320]
    const sum = (fn) => pages.reduce((k, [, r]) => k + fn(r), 0)
    const viol = sum((r) => W.reduce((k, w) => k + r.widths[w].axeViolations.length, 0) + r.light320.axeViolations.length)
    say(`   violations (axe, WCAG 2.0/2.1/2.2 A and AA, contrast included): ${viol}`)
    for (const [p, r] of pages) for (const w of W) for (const v of r.widths[w].axeViolations) say(`     ${p}@${w}: ${v.id} ${v.targets.join(', ')}`)
    for (const [p, r] of pages) for (const v of r.light320.axeViolations) say(`     ${p}@320-light: ${v.id} ${v.targets.join(', ')}`)
    const inc = {}
    for (const [, r] of pages) { for (const w of W) for (const i of r.widths[w].axeIncomplete) inc[`${i.id}@${w}`] = (inc[`${i.id}@${w}`] || 0) + i.n; for (const i of r.light320.axeIncomplete) inc[`${i.id}@320-light`] = (inc[`${i.id}@320-light`] || 0) + i.n }
    say(`   incomplete (axe could not decide; nodes): ${JSON.stringify(inc)}`)
    const why = new Set(); for (const [, r] of pages) for (const w of W) for (const i of r.widths[w].axeIncomplete) for (const m of i.why || []) why.add(`${i.id}: ${m}`)
    ;[...why].slice(0, 8).forEach((m) => say(`     why: ${m}`))
    say(`   horizontal overflow at 320 px: ${sum((r) => r.widths[320].overflowX ? 1 : 0)} pages; at 640: ${sum((r) => r.widths[640].overflowX ? 1 : 0)}; at 1280: ${sum((r) => r.widths[1280].overflowX ? 1 : 0)}`)
    say(`   keyboard: Tab paths walked: ${pages.length * 3}; out of document order: ${sum((r) => W.filter((w) => !r.widths[w].orderFollowsDom).length)}; longest path ${Math.max(...pages.map(([, r]) => r.widths[320].tabCount))} stops`)
    say(`   focus ring (2px solid ink) missing on a focused control: ${sum((r) => W.reduce((k, w) => k + r.widths[w].ringMissing.length, 0))}`)
    say(`   focused control off screen or covered: ${sum((r) => W.reduce((k, w) => k + r.widths[w].focusHidden.length, 0))}`)
    say(`   controls under 24 x 24 CSS px (links inside a sentence excepted): ${sum((r) => W.reduce((k, w) => k + r.widths[w].targets.length, 0))}`)
    for (const [p, r] of pages) for (const w of W) for (const t of r.widths[w].targets) say(`     ${p}@${w}: "${t.t}" ${t.w}x${t.h}`)
    const firsts = new Set(pages.map(([, r]) => r.widths[320].firstText.split(' ').slice(0, 4).join(' ')))
    say(`   first words on screen at 320 px, over all pages: ${[...firsts].join(' | ')}`)
    const shots = fs.readdirSync(path.join(V, 'shots')).filter((f) => f.endsWith('.png')).length
    say(`   screenshots kept: ${shots}`)
    const bad = sum((r) => r.problems.length)
    say(`   pages with any problem above: ${pages.filter(([, r]) => r.problems.length).length} (${bad} findings)`)
    if (bad || viol) fails++
  }
  say('\n== WHAT THIS DOES NOT SHOW')
  say('   One headless Chrome process (single-process mode, as this sandbox allows) is not how a member\'s browser runs.')
  say('   WebKit, what an iPhone runs, was not checked; nor Firefox; nor any real screen reader (VoiceOver, TalkBack, NVDA).')
  say('   200 per cent text and the user\'s own text spacing were not applied; a phone\'s dialler was not reached (tel: links were not followed).')
  say('   axe-core finds a part of WCAG; the keyboard walk records order and focus, not whether the order makes sense: that walk is written in NOTES.md.')
  say(`\nRESULT: ${fails ? 'FAIL ' + fails : 'no failure found'} · brief's floor tool FAIL lines: ${floorFails}`)
  fs.writeFileSync(path.join(V, 'check.log'), log.join('\n') + '\n')
  process.exit(fails ? 1 : 0)
})()
