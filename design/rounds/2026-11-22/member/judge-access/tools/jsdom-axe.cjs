// Judge (access lens): jsdom 30.0.1 + axe-core 4.12.1 from the repository's web folder, over every page of
// one variant, scripts NOT run (the page as served with scripts off), the variant's stylesheet loaded.
// Usage: node jsdom-axe.cjs <variant folder> <out json>
const { createRequire } = require('node:module')
const req = createRequire('[home]')
const { JSDOM, VirtualConsole } = req('jsdom')
const fs = require('node:fs'); const path = require('node:path')
const axeSrc = fs.readFileSync(req.resolve('axe-core/axe.min.js'), 'utf8')
const [, , dir, outFile] = process.argv
const pages = fs.readdirSync(path.join(dir, 'pages')).filter(f => f.endsWith('.html')).sort().map(f => path.join(dir, 'pages', f))
pages.push(path.join(dir, 'index.html'), path.join(dir, 'states.html'))
;(async () => {
  const out = {}
  for (const f of pages) {
    const vc = new VirtualConsole() // silence css parse noise
    const dom = await JSDOM.fromFile(f, { runScripts: 'outside-only', resources: 'usable', pretendToBeVisual: true, virtualConsole: vc })
    await new Promise(r => { if (dom.window.document.readyState === 'complete') r(); else dom.window.addEventListener('load', r) })
    dom.window.eval(axeSrc)
    const r = await dom.window.axe.run(dom.window.document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa'] }, resultTypes: ['violations', 'incomplete'] })
    out[path.basename(f, '.html')] = {
      v: r.violations.map(x => ({ id: x.id, n: x.nodes.length, nodes: x.nodes.slice(0, 3).map(n => n.target.join(' ') + ' :: ' + (n.failureSummary || '').slice(0, 160)) })),
      i: r.incomplete.map(x => ({ id: x.id, n: x.nodes.length, why: [...new Set(x.nodes.map(n => ((n.any[0] || n.all[0] || n.none[0] || {}).message || '').slice(0, 140)))].slice(0, 3) }))
    }
    dom.window.close()
  }
  fs.writeFileSync(outFile, JSON.stringify(out, null, 1))
  const vio = {}, inc = {}
  for (const [k, v] of Object.entries(out)) { for (const x of v.v) (vio[x.id] = vio[x.id] || []).push(k); for (const x of v.i) (inc[x.id] = inc[x.id] || []).push(k) }
  console.log('pages', Object.keys(out).length)
  console.log('violations by rule:', JSON.stringify(Object.fromEntries(Object.entries(vio).map(([k, v]) => [k, v.length + ' pages: ' + v.slice(0, 8).join(' ')]))))
  console.log('incomplete by rule:', JSON.stringify(Object.fromEntries(Object.entries(inc).map(([k, v]) => [k, v.length + ' pages']))))
  const whys = {}
  for (const v of Object.values(out)) for (const x of v.i) for (const w of x.why) whys[x.id + ' :: ' + w] = (whys[x.id + ' :: ' + w] || 0) + 1
  console.log('incomplete reasons:'); for (const [k, n] of Object.entries(whys)) console.log('  ', n, k)
})()
