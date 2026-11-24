#!/usr/bin/env node
/* The fidelity judge's own read of one variant: every sentence against the
   register (strict, white space collapsed, not removed), every slot fill
   against the cast, every mark beside what it marks, every sentence used
   only where part 2 places it, every builder's word and every loose string,
   every title, every hidden name, every quotation inside a register note,
   and the repository's own W-TEL / W-MARK rule on the web states.
   Reads only. jsdom is loaded from the repository's web folder.
   usage: node fidelity.cjs <member folder> <variant folder> <out.json> */
'use strict'
const fs = require('fs')
const path = require('path')
const req = require('module').createRequire('[home]')
const { JSDOM, VirtualConsole } = req('jsdom')

const [, , MEMBER, VARIANT, OUT] = process.argv
const words = Object.fromEntries(JSON.parse(fs.readFileSync(path.join(MEMBER, 'check/words.json'), 'utf8')).entries.map((e) => [e.id, e]))
const brief = JSON.parse(fs.readFileSync(path.join(MEMBER, 'check/states.json'), 'utf8'))
const STATES = Object.fromEntries(brief.states.map((s) => [s.id, s]))
const SENT_MARK = words['MARK-SENTENCE'].text
const PAGE_MARK = words['MARK-PAGE'].text
const SKIP = '[data-register], .proto, nav.proto'
const norm = (s) => (s || '').replace(/\s+/g, ' ').trim()
const esc = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')

const CAST = {
  '{place}': ['Aspen Hall', 'Cedar Library', 'Aspen Hall, level 2', 'Aspen Hall lobby', 'Aspen west entrance'],
  '{owner role}': ['Doors and access duty desk', 'Vertical transport duty desk', 'Grounds and lighting duty desk', 'Mechanical utilities duty desk', 'Facilities on-call (after hours)', 'Campus access coordinator'],
  '{campus}': ['Meridian Ridge University (synthetic)'],
  '{policy}': ['retention/v0:notice-delivery (fictional)'],
  '{minutes}': ['10'],
  '{DEV_MEMBER}': ['member-demo@example.edu'],
  '{outcome}': ['you were covered', 'you should have been covered, and a correction follows', 'you were correctly not covered', 'the record has expired under retention/v0:notice-delivery (fictional)'],
}
function slotRegex(text) {
  const slots = text.match(/\{[^{}]+\}/g) || []
  const parts = norm(text).split(/\{[^{}]+\}/).map(esc)
  return { rx: new RegExp('^' + parts.join('(.*?)') + '$', 's'), slots }
}

// text of an element, skipping notes, scaffolding and the sentence mark
function textOf(el, { keepMarks = false } = {}) {
  const doc = el.ownerDocument
  const w = doc.createTreeWalker(el, 4)
  let s = ''
  for (let n = w.nextNode(); n; n = w.nextNode()) {
    const p = n.parentElement
    if (!p || p.closest('script,style,template')) continue
    if (p.closest(SKIP) && !el.closest(SKIP)) continue
    if (!keepMarks && norm(p.textContent) === SENT_MARK && p !== el) continue
    s += n.nodeValue
  }
  return s
}
function* textNodes(root) {
  const w = root.ownerDocument.createTreeWalker(root, 4)
  for (let n = w.nextNode(); n; n = w.nextNode()) yield n
}
function following(doc, el) {
  // the text nodes after el's subtree, in document order, skipping notes and scaffolding
  const out = []
  const all = [...textNodes(doc.body)]
  let after = false
  for (const n of all) {
    if (!after) { if (el.compareDocumentPosition(n) & 4 && !el.contains(n)) after = true; else continue }
    const p = n.parentElement
    if (!p || p.closest('script,style,template') || p.closest(SKIP)) continue
    if (!n.nodeValue.trim()) continue
    out.push(n)
    if (out.length > 40) break
  }
  return out
}
const isMarkNode = (n) => norm(n.nodeValue) === SENT_MARK || norm(n.parentElement.textContent) === SENT_MARK

const result = { variant: VARIANT, pages: {}, newWords: {}, loose: {}, titles: {}, hidden: {}, notes: [], mismatches: [], slots: [], marks: [], placement: [], wtel: [], seatedInMarkedBlock: [] }
const pages = fs.readdirSync(path.join(VARIANT, 'pages')).filter((f) => f.endsWith('.html')).sort()
const usedBy = {}
for (const f of pages) {
  const id = f.replace(/\.html$/, '')
  const html = fs.readFileSync(path.join(VARIANT, 'pages', f), 'utf8')
  const dom = new JSDOM(html, { runScripts: undefined, virtualConsole: new VirtualConsole() })
  const doc = dom.window.document
  const base = id.replace(/-(noplace|rejected)$/, '')
  const state = STATES[base]
  result.titles[id] = doc.title
  const seen = []
  for (const el of doc.querySelectorAll('[data-w]')) {
    if (el.closest(SKIP) && !el.matches('[data-register]')) {
      if (el.closest('[data-register]')) continue
    }
    const wid = el.getAttribute('data-w')
    const got = norm(textOf(el))
    if (wid === 'NEW') {
      if (el.closest('.proto, nav.proto')) continue
      ;(result.newWords[got] = result.newWords[got] || []).push(id)
      continue
    }
    const e = words[wid]
    if (!e) { result.mismatches.push({ page: id, id: wid, why: 'no such register id' }); continue }
    seen.push(wid)
    ;(usedBy[wid] = usedBy[wid] || new Set()).add(id)
    const { rx, slots } = slotRegex(e.text)
    const m = got.match(rx)
    if (!m) result.mismatches.push({ page: id, id: wid, want: e.text, got })
    else slots.forEach((s, i) => result.slots.push({ page: id, id: wid, slot: s, value: m[i + 1] }))
    // the mark beside it
    if (['MARK-PAGE', 'MARK-SENTENCE'].includes(wid)) continue
    const own = norm(textOf(el, { keepMarks: true })).includes(SENT_MARK)
    const next = following(doc, el)
    let directly = own || (next[0] && isMarkNode(next[0]))
    let chain = directly
    if (!chain) {
      for (const n of next) {
        if (isMarkNode(n)) { chain = true; break }
        const host = n.parentElement.closest('[data-w]')
        if (host && words[host.getAttribute('data-w')] && words[host.getAttribute('data-w')].status === 'DRAFT' && words[host.getAttribute('data-w')].mark === 'sentence') continue
        if (!/[A-Za-z0-9]/.test(n.nodeValue)) continue
        break
      }
    }
    const kind = e.status === 'DRAFT' && e.mark === 'sentence' ? 'needs' : 'none'
    if (kind === 'needs' && !chain) result.marks.push({ page: id, id: wid, problem: 'draft without its mark after it' })
    if (kind === 'none' && directly) result.marks.push({ page: id, id: wid, problem: `${e.status} sentence directly followed by the sentence mark` })
    if (kind === 'none' && !directly && e.status === 'SEATED') {
      const block = el.closest('p,li,label,summary,legend,h1,h2,h3,dd,blockquote')
      if (block && norm(block.textContent).includes(SENT_MARK) && !block.closest(SKIP)) result.seatedInMarkedBlock.push({ page: id, id: wid, block: norm(block.textContent).slice(0, 220) })
    }
    // placement: used where part 2 places it?
    const always = ['P-SAFE-WEB', 'P-SAFE-WEB-LINK', 'P-SAFE-WEB-NAME', 'S-SAFE', 'P-NP-911', 'MARK-PAGE', 'MARK-SENTENCE']
    if (state && !always.includes(wid) && !state.words.includes(wid)) result.placement.push({ page: id, id: wid, status: e.status })
  }
  // aria-label etc. (P-SAFE-WEB-NAME is an aria-label by design)
  for (const el of doc.querySelectorAll('[aria-label],[title],[alt],[placeholder],[aria-description],[aria-roledescription]')) {
    if (el.closest(SKIP)) continue
    for (const a of ['aria-label', 'title', 'alt', 'placeholder', 'aria-description', 'aria-roledescription']) {
      const v = el.getAttribute(a)
      if (v && v.trim()) (result.hidden[`${a}="${v}"`] = result.hidden[`${a}="${v}"`] || []).push(id)
    }
  }
  for (const el of doc.querySelectorAll('[data-his]')) (usedBy['his:' + el.getAttribute('data-his')] = usedBy['his:' + el.getAttribute('data-his')] || new Set()).add(id)
  // loose text: no data-w, data-his, note, scaffolding, mark
  for (const n of textNodes(doc.body)) {
    const p = n.parentElement
    if (!p || p.closest('script,style,template') || p.closest(SKIP) || p.closest('[data-w],[data-his]')) continue
    const t = norm(n.nodeValue)
    if (!t || t === SENT_MARK || t === PAGE_MARK || !/[A-Za-z]{2}/.test(t)) continue
    ;(result.loose[t] = result.loose[t] || []).push(id)
  }
  // quotations inside register notes
  for (const el of doc.querySelectorAll('[data-register]')) {
    result.notes.push({ page: id, reg: el.getAttribute('data-register'), text: norm(el.textContent) })
  }
  // the repository's own W-TEL and W-MARK rules (web/src/a11y.test.tsx:859-924), read off this page
  const TEL = /911|555-01\d\d/g
  const counts = {}; const bare = []; const wordLinks = []
  for (const n of textNodes(doc.body)) {
    const p = n.parentElement
    if (!p || p.closest('script,style') || p.closest(SKIP) || p.closest('[data-his]')) continue
    for (const [num] of (n.nodeValue || '').matchAll(TEL)) {
      counts[num] = (counts[num] || 0) + 1
      const a = p.closest('a')
      if (!a || a.getAttribute('href') !== `tel:${num}`) bare.push(`${num} in "${norm(p.textContent).slice(0, 50)}"`)
    }
  }
  for (const a of doc.querySelectorAll('a[href^="tel:"]')) {
    if (a.closest(SKIP)) continue
    const shown = [...(a.textContent || '').matchAll(TEL)].map((x) => x[0])
    if (!shown.length || shown.some((x) => `tel:${x}` !== a.getAttribute('href'))) wordLinks.push(`${a.getAttribute('href')} shows "${norm(a.textContent)}"`)
  }
  let marksTotal = 0; let marksHeader = 0
  for (const n of textNodes(doc.body)) {
    const p = n.parentElement
    if (!p || p.closest('script,style') || p.closest(SKIP)) continue
    const k = n.nodeValue.split(PAGE_MARK).length - 1
    marksTotal += k; if (p.closest('header')) marksHeader += k
  }
  result.wtel.push({ page: id, counts, bare, wordLinks, marksTotal, marksHeader,
    region: !!doc.querySelector('section[aria-labelledby],section[aria-label],[role=region]'),
    reportStatus: !!doc.querySelector('#report-status'),
    bannerOk: (() => { const h = doc.querySelector('header'); return !!h && !h.closest('section,article,aside,nav,main') })() })
  result.pages[id] = { seen }
  dom.window.close()
}
result.usedBy = Object.fromEntries(Object.entries(usedBy).map(([k, v]) => [k, [...v]]))
fs.writeFileSync(OUT, JSON.stringify(result, null, 1))
console.log(`${path.basename(VARIANT)}: pages ${pages.length}; mismatches ${result.mismatches.length}; mark problems ${result.marks.length}; seated-in-marked-block ${result.seatedInMarkedBlock.length}; placement ${result.placement.length}; NEW ${Object.keys(result.newWords).length}; loose ${Object.keys(result.loose).length}; hidden ${Object.keys(result.hidden).length}`)
