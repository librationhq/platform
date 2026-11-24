#!/usr/bin/env node
/* MY OWN CHECK for variant 2, over every state (jsdom + axe-core from the
   repository's web folder, read only). It is a second instrument beside the
   brief's floor-check.cjs, and it checks what that tool does not:
   every link and form target resolves inside the prototype; every state of
   the brief has its page; the keyboard path of each page, read from the
   markup in DOM order, is written to keyboard-paths.txt.
   Run from anywhere:  node check/check.cjs  > check/check.log
   jsdom lays nothing out: contrast, target size, focus visibility and reflow
   are measured in the engine by check/browser.mjs, not here. */
'use strict'
const fs = require('fs')
const path = require('path')
const WEB = '[home]'
const req = require('module').createRequire(path.join(WEB, 'package.json'))
const { JSDOM, VirtualConsole } = req('jsdom')
const axe = req('axe-core')

const ROOT = path.resolve(__dirname, '..')
const BRIEF = path.resolve(ROOT, '..')
const words = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(BRIEF, 'check/words.json'), 'utf8')).entries.map((e) => [e.id, e]))
const brief = JSON.parse(fs.readFileSync(path.join(BRIEF, 'check/states.json'), 'utf8'))
const HIS = Object.fromEntries(brief.his.map((h) => [h.id, h]))
const SENT = words['MARK-SENTENCE'].text
const PAGEMARK = words['MARK-PAGE'].text
const SAFETY = ['P-SAFE-WEB', 'S-SAFE', 'P-NP-911'].map((id) => words[id].text)
const HANDLES = ['dean-rivera', 'ops-lead', 'r-okafor', 'shield-officer', 'shield-backup', 'loop-oncall', 'seat-loop-desk', 'loop-night', 'loop-nobody']
const tight = (s) => (s || '').replace(/\s+/g, '')
const reEsc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
const pat = (t) => new RegExp('^' + tight(t).split(/\{[^{}]+\}/).map(reEsc).join('.+?') + '$')

const out = []; let fails = 0
const fail = (p, m) => { fails++; out.push(`FAIL ${p.padEnd(8)} ${m}`) }
const note = (p, m) => out.push(`NOTE ${p.padEnd(8)} ${m}`)
const keyboard = []

function textNodes(root, skip) {
  const w = root.ownerDocument.createTreeWalker(root, 4); const parts = []
  for (let n = w.nextNode(); n; n = w.nextNode()) {
    const p = n.parentElement
    if (!p || p.closest('script,style,template,[hidden]')) continue
    if (skip && p.closest(skip)) continue
    if (n.nodeValue.trim()) parts.push(n)
  }
  return parts
}

async function checkFile(file, isState) {
  const name = path.basename(file, '.html')
  const html = fs.readFileSync(file, 'utf8')
  const dom = new JSDOM(html, { runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: new VirtualConsole() })
  const doc = dom.window.document
  dom.window.eval(axe.source)
  const r = await dom.window.axe.run(doc, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] }, resultTypes: ['violations', 'incomplete'] })
  for (const v of r.violations) fail(name, `axe ${v.id}: ${v.help} (${v.nodes.length}) ${v.nodes[0].target.join(' ')}`)
  const inc = r.incomplete.map((v) => v.id)
  if (inc.length && !(inc.length === 1 && inc[0] === 'color-contrast')) note(name, `axe incomplete: ${inc.join(' ')}`)

  const q = (s) => [...doc.querySelectorAll(s)]
  if (q('h1').length !== 1) fail(name, `${q('h1').length} h1`)
  if (q('main').length !== 1) fail(name, `${q('main').length} main`)
  if (!doc.title.trim()) fail(name, 'no title')
  if (!doc.documentElement.lang) fail(name, 'no lang')
  for (const el of q('[tabindex]')) if (+el.getAttribute('tabindex') > 0) fail(name, 'tabindex above 0')

  // every link and form target resolves inside the prototype; nothing leaves
  for (const el of q('[href],[src],[action],[formaction]')) {
    for (const a of ['href', 'src', 'action', 'formaction']) {
      const v = el.getAttribute(a); if (v === null) continue
      if (/^(https?:)?\/\//i.test(v)) { fail(name, `${a} leaves the prototype: ${v}`); continue }
      if (/^(tel|mailto|sms):/i.test(v)) continue
      const target = path.resolve(path.dirname(file), v.split('#')[0].split('?')[0])
      if (!fs.existsSync(target)) fail(name, `${a}="${v}" resolves to nothing`)
    }
  }
  for (const f of q('form')) { if (!f.getAttribute('method') || !f.getAttribute('action')) fail(name, 'a form with no method or action') }
  for (const s of q('script')) if (/localStorage|sessionStorage|document\.cookie|fetch\(|XMLHttpRequest/.test(s.textContent)) fail(name, 'a script stores or fetches')
  for (const el of q('[aria-invalid=true]')) {
    const by = (el.getAttribute('aria-describedby') || '').split(/\s+/).map((i) => doc.getElementById(i)).filter(Boolean)
    if (!by.some((d) => d.textContent.trim())) fail(name, 'a field in error tied to no words')
  }
  for (const el of q('[aria-labelledby],[aria-describedby]')) {
    for (const a of ['aria-labelledby', 'aria-describedby']) for (const i of (el.getAttribute(a) || '').split(/\s+/).filter(Boolean)) if (!doc.getElementById(i)) fail(name, `${a} names a missing id: ${i}`)
  }
  // ids are unique
  const ids = q('[id]').map((e) => e.id); const dup = ids.filter((x, i) => ids.indexOf(x) !== i)
  if (dup.length) fail(name, 'duplicate ids: ' + [...new Set(dup)].join(' '))

  const vis = textNodes(doc.body, '[data-register]')
  const all = vis.map((n) => n.nodeValue).join(' ')
  for (const n of vis) {
    const t = n.nodeValue
    for (const m of t.matchAll(/\b911\b|555-01\d\d/g)) {
      const a = n.parentElement.closest('a[href^="tel:"]')
      if (!a) fail(name, `the number ${m[0]} does not dial`)
      else if (!a.getAttribute('href').replace(/\D/g, '').endsWith(m[0].replace(/\D/g, ''))) fail(name, `the link ${a.getAttribute('href')} does not dial ${m[0]}`)
    }
    for (const m of t.matchAll(/[\w.+-]+@[\w-]+(\.[\w-]+)+/g)) if (!/@example\.edu$/i.test(m[0])) fail(name, 'an address outside example.edu: ' + m[0])
    for (const h of HANDLES) if (t.toLowerCase().includes(h)) fail(name, 'a handle: ' + h)
    if (/[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}/i.test(t)) fail(name, 'an id shaped like a UUID')
  }
  for (const inp of q('input[value]')) if (/@/.test(inp.value) && !/@example\.edu$/.test(inp.value)) fail(name, 'a field value outside example.edu')

  if (isState) {
    // the standing line is first, and the page mark stands once
    if (!SAFETY.some((s) => tight(all).startsWith(tight(s)))) fail(name, 'the first words are not a safety sentence')
    const marks = vis.reduce((k, n) => k + n.nodeValue.split(PAGEMARK).length - 1, 0)
    if (marks !== 1) fail(name, `page mark ${marks} times`)
    // the header holds the standing line, and nothing comes before the header
    const firstEl = doc.body.firstElementChild
    if (!firstEl || firstEl.tagName !== 'HEADER') fail(name, 'the page does not begin with its header')
    // his words, byte for byte, with the marks the product shows
    for (const el of q('[data-w]')) {
      const id = el.getAttribute('data-w'); if (id === 'NEW') continue
      const e = words[id]; if (!e) { fail(name, 'unknown data-w ' + id); continue }
      const got = textNodes(el, '[data-register]').map((n) => n.nodeValue).join(' ').split(SENT).join(' ')
      if (!pat(e.text).test(tight(got))) fail(name, `${id} is not his words: "${got.trim().slice(0, 80)}"`)
      const block = el.closest('p,li,form,fieldset,section,article,div,header') || el
      const next = el.nextElementSibling
      const marked = next && tight(next.textContent) === tight(SENT)
      if (e.status === 'DRAFT' && e.mark === 'sentence' && !block.textContent.includes(SENT)) fail(name, `${id} shown without its sentence mark`)
      if (e.status === 'SEATED' && marked) fail(name, `${id} is seated and carries a draft mark`)
    }
    for (const el of q('[data-his]')) {
      const h = HIS[el.getAttribute('data-his')]
      const want = (h.if_he_wants_one ? '[his sentence, if he wants one: ' : '[his sentence: ') + h.kind + ']'
      if (tight(el.textContent) !== tight(want)) fail(name, `${el.getAttribute('data-his')} is not the placeholder as given`)
    }
    for (const el of q('[data-register]')) if (!el.textContent.includes("FOR THE FOUNDER'S REGISTER")) fail(name, 'a register note without its words')
    // the keyboard path, from the markup, in DOM order (what Tab meets)
    const stops = q('a[href],button,input:not([type=hidden]),textarea,select,summary,[tabindex="0"]')
      .filter((el) => !el.closest('[hidden]') && !(el.closest('details:not([open])') && el.tagName !== 'SUMMARY' && !el.closest('summary')))
      .map((el) => {
        const t = el.tagName.toLowerCase()
        const label = (el.getAttribute('aria-labelledby') ? el.getAttribute('aria-labelledby').split(/\s+/).map((i) => (doc.getElementById(i) || {}).textContent || '').join(' ') : '') || el.textContent || (el.labels && el.labels[0] ? el.labels[0].textContent : '') || ''
        const kind = t === 'a' ? (el.getAttribute('href').startsWith('tel:') ? 'dial' : 'link') : t === 'summary' ? 'fold' : t === 'button' ? (el.getAttribute('aria-disabled') === 'true' ? 'button (waiting)' : 'button') : 'field'
        return `${kind}: ${label.replace(/\s+/g, ' ').trim().slice(0, 60)}`
      })
    const auto = doc.querySelector('[autofocus]')
    keyboard.push(`${name}${auto ? `  (focus on arrival: ${(auto.textContent || auto.id).replace(/\s+/g, ' ').trim().slice(0, 50)})` : ''}\n  ` + stops.map((s, i) => `${i + 1}. ${s}`).join('\n  '))
  }
  dom.window.close()
}

;(async () => {
  const pages = path.join(ROOT, 'pages')
  const files = fs.readdirSync(pages).filter((f) => f.endsWith('.html')).sort()
  const have = new Set(files.map((f) => f.slice(0, -5)))
  const want = brief.states.map((s) => s.id)
  const missing = want.filter((i) => !have.has(i)); const extra = [...have].filter((i) => !want.includes(i))
  if (missing.length) fail('board', 'states with no page: ' + missing.join(' '))
  if (extra.length) fail('board', 'pages that are no state: ' + extra.join(' '))
  for (const f of files) await checkFile(path.join(pages, f), true)
  await checkFile(path.join(ROOT, 'index.html'), false)
  await checkFile(path.join(ROOT, 'states.html'), false)
  // every state is reachable from states.html and from the board
  for (const b of ['index.html', 'states.html']) {
    const h = fs.readFileSync(path.join(ROOT, b), 'utf8')
    const gone = want.filter((i) => !h.includes(`href="pages/${i}.html"`))
    if (gone.length) fail(b, 'states not linked: ' + gone.join(' '))
  }
  fs.writeFileSync(path.join(__dirname, 'keyboard-paths.txt'), '# The keyboard path of every state, read from the markup in DOM order.\n# A closed fold contributes only its summary; Enter or Space opens it and its controls follow in order.\n\n' + keyboard.join('\n\n') + '\n')
  out.forEach((l) => console.log(l))
  console.log('')
  console.log(`checked: ${files.length} state pages of ${want.length} states, plus the board and the list of states.`)
  console.log(`axe-core ${axe.version} in jsdom, tags wcag2a wcag2aa wcag21a wcag21aa wcag22aa: violations are FAIL lines above; "color-contrast" is incomplete on every page because jsdom has no layout and the cards are gradients (it is measured in the engine: check/browser.log).`)
  console.log(`FAIL ${fails}`)
  console.log('jsdom lays nothing out: contrast, target size, focus visibility and reflow are measured by check/browser.mjs in Chrome Headless Shell 159 (one process). WebKit was not checked.')
  process.exit(fails ? 1 : 0)
})().catch((e) => { console.error(e); process.exit(2) })
