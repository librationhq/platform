import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'
const require = createRequire(path.join(process.cwd(), 'noop.js'))
const { JSDOM, VirtualConsole } = require('jsdom')
const [,, file, inv, depth] = process.argv
const dom = new JSDOM(fs.readFileSync(file, 'utf8'), { virtualConsole: new VirtualConsole() })
const d = dom.window.document
const sec = d.querySelector(`section[data-inv="${inv}"]`)
const flat = s => s.replace(/\s+/g, ' ').trim()
const max = +(depth || 140)
function walk(el, ind) {
  for (const c of el.children) {
    if (/^(SCRIPT|STYLE)$/.test(c.tagName)) continue
    const tag = c.tagName.toLowerCase()
    const attrs = ['class','data-words','data-register','data-wire','aria-label','data-ceremony','aria-describedby','data-focus-after','role','aria-disabled','hidden','data-inherits'].filter(a => c.hasAttribute(a)).map(a => `${a}=${(c.getAttribute(a)||'').slice(0,40)}`).join(' ')
    const own = flat([...c.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join(' '))
    const leafy = c.children.length === 0 || c.hasAttribute('data-words') || c.hasAttribute('data-register') || /^(P|LABEL|BUTTON|SUMMARY|H\d|SMALL|B|SPAN|A|OPTION|LEGEND)$/.test(c.tagName)
    const txt = leafy ? flat(c.textContent).slice(0, max) : own.slice(0, max)
    console.log(' '.repeat(ind) + `<${tag} ${attrs}>` + (txt ? ' ' + txt : ''))
    if (!(c.hasAttribute('data-words')) && !(leafy && c.children.length === 0) && !/^(P|BUTTON|SMALL|B|LABEL|SUMMARY|H\d|OPTION)$/.test(c.tagName)) walk(c, ind + 1)
    else if (/^(BUTTON|P|LABEL|SUMMARY)$/.test(c.tagName) && c.querySelector('[data-words],small,input,select')) walk(c, ind + 1)
  }
}
console.log('FRAME', inv, sec ? 'found' : 'MISSING', sec?.getAttribute('data-inherits') || '', sec?.getAttribute('data-focus-after') || '')
if (sec) walk(sec, 0)
