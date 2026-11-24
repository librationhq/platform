// jsdom-frames.mjs — the access judge's own static pass over every frame of one variant.
// Each frame is isolated (every other frame removed), then axe-core runs with the WCAG 2.0/2.1/2.2 A+AA
// tags, then a second pass of named best-practice rules, then the judge's own markup reads.
// RUN from [home]  node <this> <variant folder> <out.json>
import fs from 'node:fs'
import path from 'node:path'
import { createRequire } from 'node:module'
const require = createRequire(path.join(process.cwd(), 'noop.js'))
const { JSDOM, VirtualConsole } = require('jsdom')
const axeSource = fs.readFileSync(require.resolve('axe-core/axe.min.js'), 'utf8')
const [, , dir, outFile] = process.argv
const files = fs.readdirSync(dir).filter((f) => f.endsWith('.html')).sort()
const flat = (s) => (s || '').replace(/\s+/g, ' ').trim()
const results = []
const TAGS = ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']
const EXTRA = ['heading-order', 'landmark-unique', 'label-content-name-mismatch', 'empty-heading', 'page-has-heading-one', 'landmark-one-main', 'region', 'aria-allowed-role', 'presentation-role-conflict']
const SEATS = ['Dean Rivera', 'Operations Lead', 'R. Okafor', 'Loop Night Desk', 'dean-rivera', 'ops-lead', 'r-okafor']

function accName(doc, el) {
  // a reading of the accessible name sufficient for buttons and fields in these prototypes
  const lb = el.getAttribute('aria-labelledby')
  if (lb) return flat(lb.split(/\s+/).map((i) => doc.getElementById(i)?.textContent || '').join(' '))
  if (el.getAttribute('aria-label')) return flat(el.getAttribute('aria-label'))
  if (/^(INPUT|SELECT|TEXTAREA)$/.test(el.tagName)) {
    const l = el.id && doc.querySelector(`label[for="${el.id}"]`)
    return flat(l ? l.textContent : el.closest('label')?.textContent || el.getAttribute('title') || el.getAttribute('placeholder') || '')
  }
  const c = el.cloneNode(true)
  c.querySelectorAll('[aria-hidden="true"],[hidden]').forEach((n) => n.remove())
  return flat(c.textContent)
}
const desc = (doc, el) => flat((el.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean).map((i) => doc.getElementById(i)?.textContent || `«missing #${i}»`).join(' | '))
const focusable = (el) => el.matches('a[href],button,input:not([type=hidden]),select,textarea,summary,[tabindex]') && !el.hasAttribute('disabled') && !el.closest('[hidden]') && el.getAttribute('tabindex') !== '-1'

for (const f of files) {
  const html = fs.readFileSync(path.join(dir, f), 'utf8')
  const probe = new JSDOM(html, { virtualConsole: new VirtualConsole() })
  const ids = [...probe.window.document.querySelectorAll('section[data-inv]')].map((s) => s.getAttribute('data-inv'))
  probe.window.close()
  for (const inv of ids) {
    const dom = new JSDOM(html, { runScripts: 'outside-only', pretendToBeVisual: true, virtualConsole: new VirtualConsole() })
    const { document: doc } = dom.window
    for (const s of [...doc.querySelectorAll('section[data-inv]')]) {
      if (s.getAttribute('data-inv') === inv) continue
      const box = s.closest('article.framebox') || s
      if (!box.querySelector(`[data-inv="${inv}"]`)) box.remove()
    }
    doc.querySelectorAll('.protohead').forEach((n) => n.remove())
    const sec = doc.querySelector(`section[data-inv="${inv}"]`)
    sec.removeAttribute('hidden'); sec.closest('[hidden]')?.removeAttribute('hidden')
    const r = { file: f, inv, violations: [], incomplete: [], extra: [], own: {} }
    dom.window.eval(axeSource)
    try {
      const a = await dom.window.axe.run(doc, { runOnly: { type: 'tag', values: TAGS }, resultTypes: ['violations', 'incomplete'] })
      r.violations = a.violations.map((v) => ({ id: v.id, impact: v.impact, n: v.nodes.length, targets: v.nodes.slice(0, 4).map((n) => n.target.join(' ')), msg: v.nodes[0]?.failureSummary?.slice(0, 200) }))
      r.incomplete = a.incomplete.map((v) => ({ id: v.id, n: v.nodes.length }))
      const b = await dom.window.axe.run(doc, { runOnly: { type: 'rule', values: EXTRA }, resultTypes: ['violations'] })
      r.extra = b.violations.map((v) => ({ id: v.id, n: v.nodes.length, targets: v.nodes.slice(0, 3).map((n) => n.target.join(' ')) }))
    } catch (e) { r.error = e.message }
    // ── own reads, inside the frame
    const o = r.own
    o.holds = [...sec.querySelectorAll('[data-ceremony]')].map((b) => ({
      ceremony: b.getAttribute('data-ceremony'), id: b.id, name: accName(doc, b).slice(0, 260), nameLen: accName(doc, b).length,
      describedby: desc(doc, b).slice(0, 400), disabledAttr: b.hasAttribute('disabled'), ariaDisabled: b.getAttribute('aria-disabled'),
      hidden: !!b.closest('[hidden]'), tellsHow: /space|press and hold|hold the|keep .* down|keep a key/i.test(desc(doc, b) + ' ' + accName(doc, b)),
      namesSigner: SEATS.some((s) => accName(doc, b).includes(s)),
    }))
    o.latch = [...sec.querySelectorAll('[data-latch],[data-ceremony="two-press"],[data-reveal]')].map((b) => ({ tag: b.tagName, text: flat(b.textContent).slice(0, 120), aria: ['aria-pressed', 'aria-expanded', 'aria-controls', 'aria-describedby'].filter((a) => b.hasAttribute(a)).map((a) => `${a}=${b.getAttribute(a)}`).join(' ') }))
    const fa = sec.getAttribute('data-focus-after')
    if (fa) {
      const t = doc.getElementById(fa)
      o.focusAfter = { id: fa, exists: !!t, tag: t?.tagName, tabindex: t?.getAttribute('tabindex'), nativelyFocusable: !!t?.matches('a[href],button,input,select,textarea,summary'), role: t?.getAttribute('role'), live: t?.getAttribute('aria-live') || (t?.closest('[role=status],[role=alert],[aria-live]') ? 'inside live' : null), text: flat(t?.textContent).slice(0, 160), inFrame: !!t && sec.contains(t) }
    }
    o.live = [...sec.querySelectorAll('[role=status],[role=alert],[aria-live]')].map((e) => ({ tag: e.tagName, role: e.getAttribute('role'), live: e.getAttribute('aria-live'), len: flat(e.textContent).length, text: flat(e.textContent).slice(0, 140) }))
    const hs = [...sec.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter((h) => !h.closest('[hidden]')).map((h) => +h.tagName[1])
    const box = sec.closest('article.framebox')
    const outer = box ? [...box.querySelectorAll('h1,h2,h3,h4,h5,h6')].filter((h) => !sec.contains(h)).map((h) => +h.tagName[1]) : []
    const seq = [...outer, ...hs]
    o.headings = seq.join(',')
    o.headingSkips = seq.map((l, i) => (i && l > seq[i - 1] + 1 ? `${seq[i - 1]}→${l}` : null)).filter(Boolean)
    o.invalid = [...sec.querySelectorAll('[aria-invalid="true"]')].map((e) => ({ id: e.id, describedby: desc(doc, e).slice(0, 200) }))
    o.radiosOutsideGroup = [...sec.querySelectorAll('input[type=radio]')].filter((e) => !e.closest('fieldset,[role=radiogroup]')).length
    o.fieldsWithoutVisibleLabel = [...sec.querySelectorAll('input:not([type=hidden]),select,textarea')].filter((e) => !(e.id && doc.querySelector(`label[for="${e.id}"]`))).map((e) => e.id || e.tagName)
    o.tabStops = [...sec.querySelectorAll('*')].filter(focusable).length
    o.missingRefs = [...sec.querySelectorAll('[aria-describedby],[aria-labelledby],[aria-controls]')].flatMap((e) => ['aria-describedby', 'aria-labelledby', 'aria-controls'].flatMap((a) => (e.getAttribute(a) || '').split(/\s+/).filter(Boolean).filter((i) => !doc.getElementById(i)).map((i) => `${a}→#${i}`)))
    o.positiveTabindex = sec.querySelectorAll('[tabindex]:not([tabindex="-1"]):not([tabindex="0"])').length
    o.sectionsUnnamed = [...sec.querySelectorAll('section')].filter((s) => !s.getAttribute('aria-label') && !s.getAttribute('aria-labelledby')).length
    o.selects = [...sec.querySelectorAll('select')].map((s) => ({ id: s.id, maxOptionLen: Math.max(...[...s.options].map((x) => flat(x.textContent).length)), preselected: [...s.options].find((x) => x.hasAttribute('selected'))?.value ?? null }))
    o.detailsSummaries = sec.querySelectorAll('details > summary').length
    results.push(r)
    dom.window.close()
  }
}
fs.writeFileSync(outFile, JSON.stringify(results, null, 1))
const sum = { frames: results.length, violationsFrames: results.filter((r) => r.violations.length).length, violationNodes: results.reduce((a, r) => a + r.violations.reduce((x, v) => x + v.n, 0), 0), byRule: {}, incomplete: {}, extra: {} }
for (const r of results) {
  for (const v of r.violations) sum.byRule[v.id] = (sum.byRule[v.id] || 0) + v.n
  for (const v of r.incomplete) sum.incomplete[v.id] = (sum.incomplete[v.id] || 0) + 1
  for (const v of r.extra) sum.extra[v.id] = (sum.extra[v.id] || 0) + 1
}
console.log(JSON.stringify(sum, null, 1))
