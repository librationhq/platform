// Print a page as the sequence of what it says: register ids, builder's words, placeholders, notes, slots, loose text.
const fs = require('fs'); const path = require('path')
const req = require('module').createRequire('[home]')
const { JSDOM } = req('jsdom')
for (const f of process.argv.slice(2)) {
  const doc = new JSDOM(fs.readFileSync(f, 'utf8')).window.document
  const out = []
  const walk = (el) => {
    for (const c of el.children) {
      if (c.matches('script,style,.proto,nav.proto,footer .proto')) continue
      if (c.matches('[data-register]')) { out.push('{' + c.getAttribute('data-register') + '}'); continue }
      if (c.matches('[data-his]')) { out.push('<' + c.getAttribute('data-his') + '>'); continue }
      if (c.matches('[data-w]')) { const w = c.getAttribute('data-w'); out.push(w === 'NEW' ? '"' + c.textContent.replace(/\s+/g, ' ').trim() + '"' : (/^h[1-3]$/i.test(c.tagName) ? c.tagName.toLowerCase() + ':' : '') + w); continue }
      if (c.matches('.mark') ) { out.push('†'); continue }
      if (c.matches('.slot')) { out.push('[slot ' + c.textContent.trim().slice(0, 40) + ']'); continue }
      if (/^H[1-3]$/.test(c.tagName) && !c.querySelector('[data-w]')) out.push(c.tagName.toLowerCase() + ':(' + c.textContent.trim().slice(0, 40) + ')')
      if (c.matches('details')) out.push('▸fold' + (c.hasAttribute('open') ? '(open)' : ''))
      if (c.matches('button,input,textarea') && !c.querySelector('[data-w]')) out.push('[' + c.tagName.toLowerCase() + (c.getAttribute('type') ? ' ' + c.getAttribute('type') : '') + ']')
      walk(c)
    }
  }
  walk(doc.body)
  console.log(path.basename(path.dirname(path.dirname(f))) + '/' + path.basename(f) + ' :: ' + out.join(' · '))
}
