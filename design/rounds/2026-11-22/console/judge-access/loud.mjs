import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'
const require = createRequire('[home]'); const { JSDOM, VirtualConsole } = require('jsdom')
for (const v of [1, 2, 3]) {
  const dir = `variant-${v}`; const kinds = new Map()
  for (const f of fs.readdirSync(dir).filter((f) => f.endsWith('.html'))) {
    const d = new JSDOM(fs.readFileSync(path.join(dir, f), 'utf8'), { virtualConsole: new VirtualConsole() }).window.document
    for (const r of d.querySelectorAll('.esc.high, .high')) {
      if (!r.closest('[data-inv]')) continue
      const k = (r.querySelector('.esckick')?.textContent || '(no kicker)').replace(/\s+/g, ' ').trim().slice(0, 120)
      kinds.set(k, (kinds.get(k) || 0) + 1)
    }
  }
  console.log(`== V${v}`); for (const [k, n] of kinds) console.log(`  ${n}× ${k}`)
}
