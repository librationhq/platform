// The frame every member page shares: the standing line first, the page
// mark once, the page's one thing, the rest, the route to ask, and (for the
// prototype only) the scaffolding that joins the states.
import { w, sp, his, nw, pw, reg, esc, telify, fillSlots, WORDS, MARK_PAGE, LOG } from './lib.mjs'
import { R } from './register.mjs'

export const r = (key) => reg(key.match(/^[RV]-\d\d/)[0], R[key])

// the standing line of the web pages (M-01.a): his present draft, with the
// numbers that dial and the link that opens the emergency page
function bandWeb() {
  return `<div class="band" role="note" aria-label="Emergency guidance"><div class="col">
${w('P-SAFE-WEB', { tag: 'p', cls: 'line', post: (h) => h.replace('Emergency?', '<strong>Emergency?</strong>') })}
<p class="helplink"><a data-w="P-SAFE-WEB-LINK" href="M-08.a.html">${esc(WORDS['P-SAFE-WEB-LINK'].text)}</a></p>
</div></div>`
}
// the pages the API writes (M-01.b): his seated sentence, first
function bandApi() {
  return `<div class="band"><div class="col">
${w('S-SAFE', { tag: 'p', cls: 'line', campusSafety: true })}
</div></div>`
}
// the notice page and the opt-out: the product's last sentence, moved first
function bandNotice() {
  return `<div class="band"><div class="col">
${w('P-NP-911', { tag: 'p', cls: 'line' })}
</div></div>`
}

export function page(s) {
  const kind = s.kind || 'web'
  const band = kind === 'web' ? bandWeb() : kind === 'notice' ? bandNotice() : bandApi()
  const status = kind === 'web'
    ? `<p class="helpstatus" role="status" aria-live="polite" data-standing-help-status>${s.helpStatus || ''}</p>`
    : ''
  const notes = [...(s.hdrNotes || [])]
  if (kind === 'notice') { notes.push(r('R-14-notice'), r('R-15')) }
  const route = s.noRoute ? '' : `<footer class="route col">
<p>${his('H-29', { tag: 'a', attrs: 'href="M-28.b.html"' })}</p>
</footer>`
  const leads = (s.leads || []).map((id) => `<a href="${id}.html">${id}</a>`).join('')
  const proto = `<nav class="proto col" aria-labelledby="proto-h">
<p>${pw('Prototype scaffolding, not a page of the product.', { cls: 'kickp' })} <span id="proto-h" data-w="NEW">State</span> <span data-w="NEW">${esc(s.id)}</span>: ${pw(s.desc)}</p>
${leads ? `<p>${pw('Leads to:')} ${leads}</p>` : ''}
<p><a href="../index.html">${pw('The board')}</a><a href="../states.html">${pw('Every state')}</a></p>
</nav>`
  const lang = s.lang || 'en'
  return `<!doctype html>
<html lang="${lang}" class="member"${s.dir ? ` dir="${s.dir}"` : ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(s.title)}</title>
<link rel="stylesheet" href="../member.css">
</head>
<body>
<header class="standing">
${band}
<div class="col markrow"><small class="pagemark" data-w="MARK-PAGE">${MARK_PAGE}</small>${status}</div>
${notes.length ? `<div class="col">${notes.join('\n')}</div>` : ''}
</header>
<main class="col">
${s.main}
</main>
${route}
${proto}
${s.script || ''}
</body>
</html>
`
}
