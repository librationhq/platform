// taborder.mjs <file> <inv> : the reading of one frame as a screen reader tabbing would meet it (from the markup)
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module'
const require = createRequire('[home]'); const { JSDOM, VirtualConsole } = require('jsdom')
const [, , file, inv, mode] = process.argv
const dom = new JSDOM(fs.readFileSync(file, 'utf8'), { virtualConsole: new VirtualConsole() }); const d = dom.window.document
const sec = d.querySelector(`section[data-inv="${inv}"]`)
const box = sec.closest('article.framebox') || sec
const flat = (s) => (s || '').replace(/\s+/g, ' ').trim()
const nm = (el) => { const lb = el.getAttribute('aria-labelledby'); if (lb) return flat(lb.split(/\s+/).map(i => d.getElementById(i)?.textContent).join(' ')); if (el.getAttribute('aria-label')) return el.getAttribute('aria-label'); if (/INPUT|SELECT|TEXTAREA/.test(el.tagName)) { const l = d.querySelector(`label[for="${el.id}"]`); return flat(l?.textContent) } const c = el.cloneNode(true); c.querySelectorAll('[aria-hidden=true]').forEach(n => n.remove()); return flat(c.textContent) }
const ds = (el) => flat((el.getAttribute('aria-describedby') || '').split(/\s+/).filter(Boolean).map(i => d.getElementById(i)?.textContent).join(' | '))
let i = 0
if (mode === 'read') {
  // the virtual-cursor reading: headings, landmarks, live regions and controls in DOM order
  for (const el of box.querySelectorAll('h1,h2,h3,h4,h5,h6,[role=status],[role=alert],[aria-live],a[href],button,input,select,textarea,summary,section[aria-label],section[aria-labelledby],nav,main,blockquote,.well,[data-words="D-15"]')) {
    if (el.closest('[hidden]')) continue
    const role = /^H\d/.test(el.tagName) ? el.tagName : el.getAttribute('role') || el.tagName.toLowerCase()
    console.log(`${++i}. ${role}${el.disabled ? ' [disabled]' : ''}${el.getAttribute('aria-disabled') === 'true' ? ' [dimmed]' : ''}: ${nm(el).slice(0, 150)}${ds(el) ? '  ⟶ desc: ' + ds(el).slice(0, 160) : ''}`)
  }
} else {
  for (const el of box.querySelectorAll('a[href],button,input,select,textarea,summary,[tabindex]')) {
    if (el.closest('[hidden]') || el.disabled || el.getAttribute('tabindex') === '-1') continue
    if (el.closest('details:not([open])') && el.tagName !== 'SUMMARY') continue
    if (el.type === 'radio' && !el.checked && [...d.querySelectorAll(`input[name="${el.name}"]`)].some(r => r.checked || r !== el && [...d.querySelectorAll(`input[name="${el.name}"]`)].indexOf(r) < [...d.querySelectorAll(`input[name="${el.name}"]`)].indexOf(el))) continue
    console.log(`${++i}. ${el.tagName.toLowerCase()}${el.type && el.tagName === 'INPUT' ? '[' + el.type + ']' : ''}${el.getAttribute('aria-disabled') === 'true' ? ' [dimmed]' : ''}: ${nm(el).slice(0, 160)}${ds(el) ? '  ⟶ ' + ds(el).slice(0, 300) : ''}`)
  }
}
