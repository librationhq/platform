import fs from 'node:fs'; import { createRequire } from 'node:module'
const require = createRequire('[home]'); const { JSDOM, VirtualConsole } = require('jsdom')
const [, , file, inv] = process.argv
const d = new JSDOM(fs.readFileSync(file, 'utf8'), { virtualConsole: new VirtualConsole() }).window.document
const sec = d.querySelector(`section[data-inv="${inv}"]`); const box = sec.closest('article.framebox') || (d.querySelectorAll('section[data-inv]').length === 1 ? d.body : sec)
const flat = (s) => (s || '').replace(/\s+/g, ' ').trim()
for (const el of box.querySelectorAll('h1,h2,h3,h4,h5,h6,section[aria-label],section[aria-labelledby],nav,main,aside,header,[role=region],[role=group]')) {
  if (el.closest('[hidden]')) continue
  const lb = el.getAttribute('aria-labelledby'); const name = el.getAttribute('aria-label') || (lb ? flat(lb.split(/\s+/).map(i => d.getElementById(i)?.textContent).join(' ')) : '')
  if (/^H\d$/.test(el.tagName)) console.log('  '.repeat(+el.tagName[1] - 1) + el.tagName + ' ' + flat(el.textContent).slice(0, 110))
  else console.log('      [' + (el.getAttribute('role') || el.tagName.toLowerCase()) + '] ' + name.slice(0, 110))
}
