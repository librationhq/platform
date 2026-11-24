// Dump each page of a variant as structured text: headings, paragraphs, controls, folds, marks, register notes.
// Usage (from the repository's web folder so jsdom resolves): node dump.cjs <variantDir> <outFile>
const { JSDOM } = require('jsdom')
const fs = require('fs'), path = require('path')
const [, , vdir, out] = process.argv
const pages = fs.readdirSync(path.join(vdir, 'pages')).filter(f => f.endsWith('.html')).sort()
let txt = ''
function walk(node, depth, acc) {
  for (const n of node.childNodes) {
    if (n.nodeType === 3) { const t = n.textContent.replace(/\s+/g, ' '); if (t.trim()) acc.push(t); continue }
    if (n.nodeType !== 1) continue
    const tag = n.tagName.toLowerCase()
    if (tag === 'script' || tag === 'style') continue
    if (n.classList.contains('proto') ) { acc.push('\n    {PROTO-STRIP}\n'); continue }
    const attrs = []
    if (n.hasAttribute('data-register')) { acc.push(`\n    {REG ${n.getAttribute('data-register')}: ${n.textContent.replace(/\s+/g, ' ').replace(/^FOR THE FOUNDER'S REGISTER · /, '').slice(0, 260)}}\n`); continue }
    if (n.hasAttribute('hidden')) attrs.push('HIDDEN')
    if (n.getAttribute('aria-hidden') === 'true') attrs.push('aria-hidden')
    if (n.hasAttribute('role')) attrs.push('role=' + n.getAttribute('role'))
    if (n.hasAttribute('aria-live')) attrs.push('live=' + n.getAttribute('aria-live'))
    if (n.hasAttribute('tabindex')) attrs.push('tabindex=' + n.getAttribute('tabindex'))
    if (n.hasAttribute('autofocus') || n.hasAttribute('data-focus') || n.hasAttribute('data-focus-on-load')) attrs.push('FOCUS')
    if (n.hasAttribute('disabled')) attrs.push('DISABLED')
    if (n.hasAttribute('readonly')) attrs.push('READONLY')
    if (n.hasAttribute('aria-disabled')) attrs.push('aria-disabled=' + n.getAttribute('aria-disabled'))
    if (n.hasAttribute('aria-invalid')) attrs.push('aria-invalid')
    if (n.hasAttribute('aria-label')) attrs.push('aria-label="' + n.getAttribute('aria-label') + '"')
    if (n.hasAttribute('data-his')) attrs.push('his=' + n.getAttribute('data-his'))
    if (n.className && typeof n.className === 'string' && /mark|pagemark|fill|ghost|quiet|seal|warn|alarm|urgent|band|unsure|presumed|uncertain|now|card|slab|lean|struct/.test(n.className)) attrs.push('.' + n.className.trim().replace(/\s+/g, '.'))
    const a = attrs.length ? `<${attrs.join(' ')}>` : ''
    if (/^h[1-6]$/.test(tag)) { acc.push(`\n  ${tag.toUpperCase()}${a} `); walk(n, depth + 1, acc); acc.push('\n'); continue }
    if (tag === 'a') { acc.push(`[A${a}→${(n.getAttribute('href') || '').replace(/^.*\//, '')} "`); walk(n, depth + 1, acc); acc.push('"]'); continue }
    if (tag === 'button') { acc.push(`[BUTTON type=${n.getAttribute('type') || 'submit'}${a} "`); walk(n, depth + 1, acc); acc.push('"]'); continue }
    if (tag === 'input' || tag === 'textarea') { acc.push(`[${tag.toUpperCase()} type=${n.getAttribute('type') || ''} name=${n.getAttribute('name') || ''} ac=${n.getAttribute('autocomplete') || ''} im=${n.getAttribute('inputmode') || ''} req=${n.hasAttribute('required')} max=${n.getAttribute('maxlength') || ''} val="${(n.getAttribute('value') || n.textContent || '').slice(0, 60)}" desc=${n.getAttribute('aria-describedby') || ''} ${a}]`); continue }
    if (tag === 'form') { acc.push(`\n  [FORM method=${n.getAttribute('method')} action=${n.getAttribute('action')}${a}]\n`); walk(n, depth + 1, acc); acc.push('\n  [/FORM]\n'); continue }
    if (tag === 'details') { acc.push(`\n  [DETAILS${n.hasAttribute('open') ? ' OPEN' : ' CLOSED'}${a}]`); walk(n, depth + 1, acc); acc.push('[/DETAILS]\n'); continue }
    if (tag === 'summary') { acc.push(' [SUMMARY "'); walk(n, depth + 1, acc); acc.push('"] '); continue }
    if (tag === 'label') { acc.push('[LABEL "'); walk(n, depth + 1, acc); acc.push('"]'); continue }
    if (['p', 'li', 'section', 'div', 'header', 'main', 'footer', 'ol', 'ul', 'blockquote', 'fieldset', 'legend', 'nav', 'dl', 'dt', 'dd', 'figure', 'figcaption', 'pre'].includes(tag)) {
      const blockTag = ['header', 'main', 'footer', 'section', 'ol', 'ul', 'fieldset', 'legend', 'blockquote', 'nav', 'figure'].includes(tag) ? tag.toUpperCase() : ''
      acc.push(`\n  ${blockTag ? '<' + blockTag + '>' : ''}${a ? a + ' ' : ''}`); walk(n, depth + 1, acc); continue
    }
    if (a) acc.push(a)
    walk(n, depth + 1, acc)
  }
}
for (const p of pages) {
  const html = fs.readFileSync(path.join(vdir, 'pages', p), 'utf8')
  const dom = new JSDOM(html)
  const d = dom.window.document
  const acc = []
  walk(d.body, 0, acc)
  const body = acc.join('').replace(/\n\s*\n+/g, '\n').replace(/[ \t]+\n/g, '\n')
  txt += `\n\n################ ${p}  title="${d.title}" lang=${d.documentElement.lang} dir=${d.documentElement.getAttribute('dir') || ''} bytes=${html.length}\n${body}`
}
fs.writeFileSync(out, txt)
console.log('wrote', out, pages.length)
