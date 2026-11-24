// build.mjs — writes the variant's pages from src/. Reads (never writes) the
// repository's two sealed sheets and the round's brief, so every token and every
// seated sentence is copied, not retyped.
//   node build.mjs
import fs from 'node:fs'
import path from 'node:path'
import vm from 'node:vm'
import { fileURLToPath } from 'node:url'

const HERE = path.dirname(fileURLToPath(import.meta.url))
const REPO = '[home]'
const BRIEF = path.join(HERE, '..', 'BRIEF.md')
const brief = fs.readFileSync(BRIEF, 'utf8')

// ── the sentences, exactly as check-variant.mjs reads them ──
const flat = (s) => s.replace(/&amp;/g, '&').replace(/ /g, ' ').replace(/[*`]/g, '').replace(/\s+/g, ' ').trim()
const SENT = {}
for (const m of brief.matchAll(/^\|\s*((?:S|D)-\d+[a-z]?)\s*\|\s*«([\s\S]*?)»\s*\[/gm)) SENT[m[1]] = flat(m[2])
for (const m of brief.matchAll(/^\|\s*(H-\d+)\s*\|\s*(\[his sentence: [^\]]+\])/gm)) SENT[m[1]] = flat(m[2])
const FR = JSON.parse(/<!-- FRAMES:BEGIN -->\s*```json\s*([\s\S]*?)```/.exec(brief)[1]).items

// ── the sealed sheets, verbatim, then this variant's additions ──
const tokens = fs.readFileSync(path.join(REPO, 'web/src/console/console-tokens.css'), 'utf8')
const shellCss = fs.readFileSync(path.join(REPO, 'web/src/console/console-shell.css'), 'utf8')
const additions = fs.readFileSync(path.join(HERE, 'src/additions.css'), 'utf8')
const CSS = `/* ═══ console-tokens.css, copied unchanged from web/src/console/ ═══ */\n${tokens}\n/* ═══ console-shell.css, copied unchanged from web/src/console/ ═══ */\n${shellCss}\n${additions}`

// ── the components, run in node exactly as the browser runs them ──
const ctx = { SENT, console }
ctx.globalThis = ctx
vm.createContext(ctx)
const uiSrc = fs.readFileSync(path.join(HERE, 'src/ui.js'), 'utf8')
const ui2Src = fs.readFileSync(path.join(HERE, 'src/ui2.js'), 'utf8')
vm.runInContext(uiSrc, ctx)
vm.runInContext(ui2Src, ctx)
const U = ctx.UI
const { frames } = await import(path.join(HERE, 'src/frames.mjs'))
const ALL = frames(U)

// every frame of appendix A exactly once, and nothing else
const want = new Set(Object.entries(FR).flatMap(([k, v]) => v.states.map((s) => `${k}/${s}`)))
const have = new Map()
for (const f of ALL) { if (have.has(f.id)) throw new Error('twice: ' + f.id); have.set(f.id, f) }
for (const id of want) if (!have.has(id)) throw new Error('missing: ' + id)
for (const id of have.keys()) if (!want.has(id)) throw new Error('not in appendix A: ' + id)

const slug = (id) => id.toLowerCase().replace(/[^a-z0-9]+/g, '-')
const PAGES = {
  shell: ['frames-shell.html', 'The shell', 'Sign-out, a session that ends, and the whole room (SO-1, SE-1, RM-1)'],
  appeals: ['frames-appeals.html', 'The appeals', 'The answering seat’s card, its rows, the answer, the take-over and the clock (AP-1 to AP-6)'],
  triage: ['frames-triage.html', 'Triage acts', 'Ratify, route by hand, and not the campus’s, on the queue’s rows (OA-1 to OA-3)'],
  card: ['frames-card.html', 'One card’s acts', 'The instruction line, withdraw, the work order, attest, the question to the reporter, reopen, the correction and the apology (OA-4 to OA-11)'],
  handoffs: ['frames-handoffs.html', 'Emergency handoffs', 'The handoffs card and its claim (OA-12)'],
  followups: ['frames-followups.html', 'The last inch, with taking', 'Who has a follow-up, the take act, and the close (FU-1 to FU-3)'],
}
const NAV = () => `<nav aria-label="Prototype pages"><p><a href="index.html">The live room</a> <a href="states.html">Every state</a> ${Object.values(PAGES).map(([f, t]) => `<a href="${f}">${t}</a>`).join(' ')}</p></nav>`
const R32 = U.REG(32, 'the standing safety line is the member surface’s, as the console carries it today; its words are kept and it wears the console’s own .safety face, because this prototype may hold no palette but the console’s. The light theme under it is not this round’s to cure')

function page(file, title, mainHtml, scripts, desc) {
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
<meta name="description" content="${U.esc(desc || '')}">
<style>
${CSS}
</style>
</head>
<body class="console">
${U.strips()}
${mainHtml}
${scripts ? `<script>\n${scripts}\n</script>` : ''}
</body>
</html>
`
}

const FRAME_SCRIPT = `
(function(){
  'use strict'
  // the hold works on every frame; a completed hold here sends nothing
  window.HOLD.wire(document, function (k, btn) {
    window.HOLD.say(btn, 'The hold completed. Nothing is sent from this page of frames: the states that follow are drawn as their own frames below (sending, done, each refusal), and the live room sends to its pretend record.')
  })
  document.addEventListener('click', function (e) {
    var t = e.target.closest('button'); if (!t) return
    if (t.hasAttribute('data-latch')) {
      var on = t.getAttribute('aria-pressed') !== 'true'
      t.setAttribute('aria-pressed', on ? 'true' : 'false')
      var root = t.closest('[data-act-root]'); var h = root && root.querySelector('[data-ceremony="hold"]')
      if (h) { if (on) h.setAttribute('data-latched', ''); else h.removeAttribute('data-latched') }
      return
    }
    if (t.hasAttribute('data-disclose')) {
      var open = t.getAttribute('aria-expanded') === 'true'
      var panel = document.getElementById(t.getAttribute('aria-controls'))
      if (panel && panel.children.length) { t.setAttribute('aria-expanded', open ? 'false' : 'true'); panel.hidden = open; return }
      var sec = t.closest('section[data-inv]')
      var note = sec && sec.querySelector('[data-frame-note]')
      if (!note && sec) { note = document.createElement('p'); note.className = 'escmeta'; note.setAttribute('role', 'status'); note.setAttribute('data-frame-note', ''); t.parentElement.after(note) }
      if (note) note.textContent = 'This door opens the act. Its open states are drawn as the frames that follow this one (rest, ready, and the rest).'
    }
  })
})()
`

const holdSrc = fs.readFileSync(path.join(HERE, 'src/hold.js'), 'utf8')
const appSrc = fs.readFileSync(path.join(HERE, 'src/app.js'), 'utf8')
const SENT_JSON = `window.SENT = ${JSON.stringify(SENT)};`
const out = (f, html) => fs.writeFileSync(path.join(HERE, f), html)

// ── the frame pages ──
for (const [key, [file, title, sub]] of Object.entries(PAGES)) {
  const fs_ = ALL.filter((f) => f.page === key)
  const sections = fs_.map((f) => {
    const s = slug(f.id)
    const body = f.body(s)
    const focus = f.focus ? f.focus(s) : null
    return `<section data-inv="${f.id}" id="${s}" aria-labelledby="${s}-t"${f.inherits ? ` data-inherits="${f.inherits}"` : ''}${focus ? ` data-focus-after="${focus}"` : ''}>
<h2 id="${s}-t" class="meta">${f.id}</h2>
<p class="escmeta">${U.esc(f.truth)}${f.inherits ? ` Shares the states of ${f.inherits}.` : ''}${focus ? ` After the act, focus goes to ${U.mono('#' + focus)}.` : ''}</p>
<div class="surface">${body}</div>
</section>`
  }).join('\n')
  const main = `<main id="main"><div class="surface"><h1>${title}</h1><p class="terms">${U.esc(sub)}. Variant 2, “the owed lanes”: everything a named human owes someone is a row in a lane, with its own ceremony. Fictional data only. ${fs_.length} frames on this page.</p>${NAV()}${R32}</div>
${sections}</main>`
  out(file, page(file, `${title} · Owed lanes`, main, [SENT_JSON, holdSrc, FRAME_SCRIPT].join('\n;\n'), `Variant 2 frames: ${sub}`))
}

// ── states.html: every state, linked ──
const rows = Object.entries(FR).map(([item, spec]) => {
  const list = spec.states.map((st) => {
    const f = have.get(`${item}/${st}`)
    return `<li><a href="${PAGES[f.page][0]}#${slug(f.id)}">${U.mono(st)}</a> — ${U.esc(f.truth)}</li>`
  }).join('')
  return `<section aria-labelledby="st-${slug(item)}" class="card esccard"><h2 id="st-${slug(item)}">${item}${spec.reference ? ' · a reference ceremony' : ''}${spec.inherits ? ` · shares the states of ${spec.inherits}` : ''}</h2><ul>${list}</ul></section>`
}).join('\n')
out('states.html', page('states.html', 'Every state · Owed lanes', `<main id="main"><div class="surface"><h1>Every state of the round</h1><p class="terms">${want.size} frames, each linked to where it is drawn. The live room is <a href="index.html">index.html</a>; it opens the case-room of a card with <span class="mono">?card=</span>, for example <a href="index.html?card=c-aspen-north#card">c-aspen-north</a>, <a href="index.html?card=c-cadwell-main#card">c-cadwell-main</a>, <a href="index.html?card=c-aspen-route#card">c-aspen-route</a> and <a href="index.html?card=c-cedar-stair#card">c-cedar-stair</a>.</p>${NAV()}</div>${rows}</main>`, '', 'Every state of variant 2, linked'))

// ── the live room ──
const live = `<main id="main"><div class="surface"><div id="shell"></div>${U.REG(1, 'the masthead draws one seat string and no control; a quiet “Sign out” stands right after the seat’s name, the next Tab stop')}<div class="room"><div id="lanes"></div>${U.rail(U.ORDER('L') + U.REG(31, 'the page keeps one title; after each act, focus goes to the lane’s result line, the next row, or the field it names'))}</div></div></main>
<aside aria-label="Prototype controls" class="surface"><h2>Prototype controls</h2><p class="terms">Not part of the console. The pretend server answers every act with the reply chosen here.</p><label class="reasonlabel" for="reply">What the next reply will be</label><select class="reasonin" id="reply"><option value="ok">It answers: the act is recorded (2xx)</option><option value="409">It refuses: the state does not allow it (409)</option><option value="422">It refuses a field (422)</option><option value="404">It misses flat (404)</option><option value="session">The session has ended (401)</option><option value="lost">No reply comes (a lost reply)</option></select>${NAV()}${R32}</aside>`
out('index.html', page('index.html', 'Owed lanes · Console', live, [SENT_JSON, uiSrc, ui2Src, holdSrc, appSrc].join('\n;\n'), 'Variant 2 of the console’s missing screens: the owed lanes, live on fictional data'))

// ── the member's emergency link, which this prototype does not reproduce ──
out('emergency-help.html', page('emergency-help.html', 'Emergency guidance · Owed lanes', `<main id="main"><div class="surface"><h1>Emergency guidance</h1><p class="terms">In the product this link opens the member surface’s emergency guidance page at <span class="mono">/emergency-help</span>. Its words are his and are not reproduced in this prototype.</p>${NAV()}</div></main>`, '', 'Where the safety line’s link goes in the product'))

console.log(`built ${ALL.length} frames on ${Object.keys(PAGES).length} pages, states.html, index.html, emergency-help.html`)
