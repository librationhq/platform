// Extract every unmarked visible text run from each frame of a variant, deduplicated.
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'
const require = createRequire(path.join(process.cwd(), 'noop.js'))
const { JSDOM, VirtualConsole } = require('jsdom')
const [,, dir, out] = process.argv
const flat = s => s.replace(/\s+/g, ' ').trim()
const map = new Map()
const words = new Map()
for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.html')).sort()) {
  const html = fs.readFileSync(path.join(dir, f), 'utf8')
  const dom = new JSDOM(html, { virtualConsole: new VirtualConsole() })
  const d = dom.window.document
  for (const el of d.querySelectorAll('[data-words]')) {
    const k = el.getAttribute('data-words'); const fr = el.closest('[data-inv]')?.getAttribute('data-inv') || f
    const key = k + ' | ' + flat(el.textContent)
    if (!words.has(key)) words.set(key, new Set()); words.get(key).add(fr)
  }
  const w = d.createTreeWalker(d.body, dom.window.NodeFilter.SHOW_TEXT)
  for (let n = w.nextNode(); n; n = w.nextNode()) {
    const host = n.parentElement; if (!host) continue
    if (host.closest('script,style,[data-words]')) continue
    const t = flat(n.textContent); if (!t || t.length < 2) continue
    const fr = host.closest('[data-inv]')?.getAttribute('data-inv') || ('(outside) ' + f)
    const reg = host.closest('[data-register]') ? 'REG' : (host.closest('.screenhead,.protonav,.proto,.framehead,.framelabel') ? 'SCAF' : 'UI')
    const tag = host.tagName.toLowerCase() + (host.className && typeof host.className === 'string' ? '.' + host.className.split(/\s+/).join('.') : '')
    const key = reg + ' | ' + t
    if (!map.has(key)) map.set(key, { tags: new Set(), frames: new Set() })
    map.get(key).tags.add(tag); map.get(key).frames.add(fr)
  }
  dom.window.close()
}
const lines = []
for (const [k, v] of [...map].sort()) lines.push(`${k}  ⟨${[...v.tags].slice(0,3).join(',')}⟩ ×${v.frames.size} [${[...v.frames].slice(0,4).join(', ')}${v.frames.size>4?', …':''}]`)
fs.writeFileSync(out, lines.join('\n') + '\n')
const wl = []
for (const [k, v] of [...words].sort()) wl.push(`${k}  ×${v.size} [${[...v].slice(0,4).join(', ')}${v.size>4?', …':''}]`)
fs.writeFileSync(out.replace(/\.txt$/, '-marked.txt'), wl.join('\n') + '\n')
console.log(dir, 'unmarked runs', map.size, 'marked', words.size)
