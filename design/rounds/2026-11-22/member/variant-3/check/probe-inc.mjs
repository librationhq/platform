import fs from 'node:fs'; import { createRequire } from 'node:module'; import { launch } from './cdp.mjs'
const req = createRequire('[home]')
const axe = fs.readFileSync(req.resolve('axe-core/axe.min.js'),'utf8')
const dir = new URL('../pages/', import.meta.url).pathname
const b = await launch(); const reasons = {}
try {
for (const f of fs.readdirSync(dir).filter(f=>f.endsWith('.html'))) {
  for (const theme of ['dark','light']) {
  await b.send('Emulation.setEmulatedMedia',{features:[{name:'prefers-color-scheme',value:theme}]}); await b.width(320,640)
  await b.go('file://'+dir+f,80); await b.evalJs(axe+';0')
  const r = await b.evalJs(`axe.run(document,{runOnly:['color-contrast'],resultTypes:['incomplete']}).then(r=>r.incomplete.flatMap(v=>v.nodes.map(n=>(n.any[0]||{}).message.replace(/[0-9.]+/g,'#')+' @ '+n.html.slice(0,50))))`)
  for (const m of r) { const k=m.split(' @ ')[0]; reasons[k]=reasons[k]||new Set(); reasons[k].add(m.split(' @ ')[1]) }
  }
}} finally { await b.close() }
for (const [k,v] of Object.entries(reasons)) console.log(k, '\n   ', [...v].slice(0,6).join('\n    '))
