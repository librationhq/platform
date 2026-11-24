import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'
const require = createRequire('[home]'); const { JSDOM, VirtualConsole } = require('jsdom')
const [v, pat] = process.argv.slice(2)
const dir = `variant-${v}`
for (const f of fs.readdirSync(dir).filter((f) => f.endsWith('.html'))) {
  const d = new JSDOM(fs.readFileSync(path.join(dir, f), 'utf8'), { virtualConsole: new VirtualConsole() }).window.document
  for (const r of d.querySelectorAll('.esc.high')) {
    if (!r.closest('[data-inv]')) continue
    const k = r.querySelector('.esckick')?.textContent || ''
    if (!new RegExp(pat).test(k)) continue
    console.log(r.closest('[data-inv]').getAttribute('data-inv'), '|', r.textContent.replace(/\s+/g, ' ').trim().slice(0, 330)); console.log()
  }
}
