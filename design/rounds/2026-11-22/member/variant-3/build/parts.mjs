// The pieces every page is made of: the standing header, the page frame, the account's entries,
// and the forms. Thesis C: a member's page is her own view of the record of her matter.
import { W, P, H, R, V, N, NW, text, mark, esc, slot, dial, CAST, HER_WORDS, WORDS, STATE_LINE, BRIEF } from './lib.mjs'

// ── the standing header (M-01) ──────────────────────────────────────────
export function header(family, o = {}) {
  let line
  if (family === 'web') {
    line = `<p class="safety" role="note" aria-labelledby="sg-name">${W('P-SAFE-WEB', {}, { strongFirst: true })} `
      + `<a class="helplink" data-w="P-SAFE-WEB-LINK" href="M-08.a.html">${esc(WORDS['P-SAFE-WEB-LINK'].text)}</a>`
      + `<span id="sg-name" class="vh" aria-hidden="true" data-w="P-SAFE-WEB-NAME">${esc(WORDS['P-SAFE-WEB-NAME'].text)}</span></p>`
  } else if (family === 'notice') {
    line = `<p class="safety">${W('P-NP-911')}</p>`
  } else {
    line = `<p class="safety">${W('S-SAFE', {}, { campusSafety: true })}</p>`
  }
  const status = family === 'web'
    ? `<p class="helpstatus" role="status" aria-live="polite" data-help-status>${o.help || ''}</p>` : ''
  return `<header class="standing">
  <div class="band-top"><div class="col">${line}</div></div>
  <div class="col headrow"><p class="pagemark" data-w="MARK-PAGE">${esc(WORDS['MARK-PAGE'].text)}</p>${status}${o.notes || ''}</div>
</header>`
}

const short = (id) => {
  const s = STATE_LINE[id]
  if (!s) return ''
  const t = s.line.replace(/^·\s*/, '').replace(/`/g, '')
  const cut = t.search(/\.\s/)
  return (cut > 0 ? t.slice(0, cut + 1) : t).slice(0, 160)
}
const screenTitle = (id) => (BRIEF.screens.find((s) => s.id === id.slice(0, 4)) || {}).title || ''

// ── the page frame ──────────────────────────────────────────────────────
export function frame(s, main) {
  const order = BRIEF.states.map((x) => x.id)
  const i = order.indexOf(s.id)
  const prev = order[i - 1]; const next = order[i + 1]
  const go = (s.go || []).map(([id, label]) => `<li><a href="${id}.html">${id}</a> · ${esc(label)}</li>`).join('')
  const lang = s.lang || 'en'
  const dir = s.dir ? ` dir="${s.dir}"` : ''
  const route = s.id === 'M-28.b'
    ? `<p><a class="ghost" href="M-03.b.html" data-w="B-STR-LINK">${esc(WORDS['B-STR-LINK'].text)}</a></p>`
    : H('H-29', { tag: 'a', attrs: 'href="M-28.b.html"' + (s.routeFocus ? ' data-focus-on-load' : '') })
  return `<!doctype html>
<html lang="${lang}"${dir}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(s.title)}</title>
<link rel="stylesheet" href="../member.css">
${s.noScript ? '' : '<script src="../member.js" defer></script>\n'}</head>
<body class="member">
${header(s.family, { help: s.help, notes: s.headNotes })}
<main class="col" id="main">
${main}
</main>
<footer class="col route">
${route}${s.routeNote || ''}
</footer>
<nav class="proto" aria-label="Prototype">
<div class="col">
<p>PROTOTYPE · not part of the page · state <strong>${s.id}</strong> · <a href="../index.html">Board</a> · <a href="../states.html">Every state</a>${prev ? ` · <a href="${prev}.html">Previous ${prev}</a>` : ''}${next ? ` · <a href="${next}.html">Next ${next}</a>` : ''} · <a href="${s.id}.html?clean">Without the register's notes</a></p>
<p class="what">${dial(esc(screenTitle(s.id)))}. ${dial(esc(short(s.id)))}${s.what ? ' ' + dial(esc(s.what)) : ''}</p>
${go ? `<p>From here:</p><ul>${go}</ul>` : ''}
</div>
</nav>
</body>
</html>
`
}

// ── the account: entries of one record, each complete, each with its own state in its own words ──
export function entry({ h, prov, body, cls = '', attrs = '', level = 2 }) {
  return `<li class="entry ${cls}"${attrs ? ' ' + attrs : ''}>
  <div class="lab"><h${level}>${h}</h${level}>${prov ? `<p class="prov">${prov}</p>` : ''}</div>
  <div class="body">${body}</div>
</li>`
}
export const account = (entries, attrs = '') => `<ol class="account"${attrs ? ' ' + attrs : ''}>\n${entries.join('\n')}\n</ol>`

// ── the report page (M-03 to M-07) ──────────────────────────────────────
export const rpHead = () => `${W('B-RP-TITLE', {}, { tag: 'h1' })}
${P('P-RP-ID', { slots: { DEV_MEMBER: CAST.dev }, pcls: 'dim' })}`

export const guidance = () => `<section class="band" aria-labelledby="g-h">
  ${W('P-DANGER-H', {}, { tag: 'h2', attrs: 'id="g-h"' })}
  <p class="safety">${W('P-SAFE-WEB', {}, { strongFirst: true })} <a class="helplink" data-w="P-SAFE-WEB-LINK" href="M-08.a.html">${esc(WORDS['P-SAFE-WEB-LINK'].text)}</a></p>
</section>`

export function reportForm(o = {}) {
  const st = o.state || 'rest'
  const locked = st === 'sending' || st === 'slow'
  const desc = []
  let before = ''
  if (st === 'refused') { before = `<p class="fielderr" id="content-err">${N('These words could not be sent as they are. Change them, then send again.')}</p>`; desc.push('content-err') }
  if (st === 'limit') { before = `<p class="fieldnote" id="content-limit">${N('You have reached the limit of 20,000 characters.')}</p>`; desc.push('content-limit') }
  const empty = `<p class="fielderr" id="content-empty" data-empty-error hidden>${N('Write what is happening, then send.')}</p>`
  const attrs = [locked ? 'readonly' : '', st === 'refused' ? 'aria-invalid="true"' : '',
    desc.length ? `aria-describedby="${desc.join(' ')}"` : ''].filter(Boolean).join(' ')
  const button = locked
    ? `<button class="fill" type="button" aria-disabled="true" data-w="B-RP-SENDING"${o.focusButton ? ' data-focus-on-load' : ''}>${esc(WORDS['B-RP-SENDING'].text)}</button>`
    : `<button class="fill" type="submit" data-w="B-RP-SEND">${esc(WORDS['B-RP-SEND'].text)}</button>`
  return `<form class="act" method="post" action="M-03.f.html" data-needs-words aria-describedby="report-status">
  ${W('B-RP-LABEL', {}, { tag: 'label', attrs: 'for="content"' })}
  ${before}${empty}
  <textarea class="field" id="content" name="content" rows="5" maxlength="20000" required ${attrs}>${esc(o.value || '')}</textarea>
  ${H('H-07')}
  ${R('R-19', 'a report and a contest are kept on a record never rewritten; nothing says so before she presses: the placeholder stands before the button')}
  ${button}
</form>`
}

export const standingLink = () => `<p class="act">${H('H-22', { tag: 'a', attrs: 'href="M-24.a.html"' })}</p>
${R('R-42', 'the standing question lives at her own door once the code admits her (#631, recommendation drawn); this is the report page\'s one plain link to it')}`

// her way back, given once (M-04.a): the link, the product's sentence, and a copy control that collects nothing
export function wayBack(href = 'M-11.a.html') {
  return entry({
    h: N('Your way back'),
    body: `${P('D-RP-KEEP')}
    <p><a class="ghost" href="${href}" data-receipt-link data-w="B-RP-LINK">${esc(WORDS['B-RP-LINK'].text)}</a></p>
    <div class="actrow"><button class="quiet" type="button" data-copy hidden>${N('Copy this link')}</button><p class="fieldnote" role="status" aria-live="polite" data-copy-said data-ok="${esc(NW('Link copied.'))}" data-no="${esc(NW('This browser did not copy the link.'))}"></p></div>
    ${R('R-17', 'her link is shown once; the copy control collects nothing and appears only where a script runs; no control sends it to her (that needs her contact)')}`,
  })
}

export const herWordsEntry = (sentenceIds, o = {}) => entry({
  h: N('What you sent'),
  prov: o.prov,
  cls: o.cls || '',
  body: `${P(sentenceIds, { pcls: 'now' })}
    <p class="quote">${esc(o.words || HER_WORDS)}</p>
    ${o.noVNote ? '' : V('V-04', 'her own words are shown back to her as the first entry of her account; the page already holds them and nothing new is collected; whether a shared screen may show them is his', 'The report page, after sending, shows her own words back to her as the first entry of her account (M-04, M-05, M-06). The page already holds them (they are in the form she just sent) and nothing new is collected, but a report page can be read over her shoulder or on a shared device; whether it may show them back is his.')}`,
})

// the contest control on the report page (M-07.a), one mark under the form for both, as today
export function rpContestForm(o = {}) {
  const st = o.state || 'rest'
  let msg = ''
  const desc = []
  if (st === 'lost') msg = `<p class="fielderr" id="why-msg" tabindex="-1" data-focus-on-load>${W('S-445-LOST')}</p>`
  if (st === 'refused') { msg = `<p class="fielderr" id="why-err">${N('These words could not be sent as they are. Change them, then send again.')}</p>`; desc.push('why-err') }
  if (st === 'lost') desc.push('why-msg')
  const locked = st === 'sending'
  const attrs = [locked ? 'readonly' : '', st === 'refused' ? 'aria-invalid="true"' : '', desc.length ? `aria-describedby="${desc.join(' ')}"` : ''].filter(Boolean).join(' ')
  const button = locked
    ? `<button class="fill" type="button" aria-disabled="true" data-focus-on-load>${W('B-RP-SENDING')}</button>`
    : W('D-CT-BUTTON', {}, { tag: 'button', cls: 'fill', attrs: 'type="submit"' })
  return `<form class="act" method="post" action="M-07.b.html" data-needs-words>
  ${W('D-CT-LABEL', {}, { tag: 'label', attrs: 'for="why"' })}
  ${msg}<p class="fielderr" id="why-empty" data-empty-error hidden>${N('Write what is wrong, then send.')}</p>
  <textarea class="field" id="why" name="why" rows="3" maxlength="20000" required ${attrs}>${esc(o.value || '')}</textarea>
  ${H('H-07')}
  ${R('R-19', 'nothing says, before she sends a contest, that its words are kept for good: the placeholder stands before the button')}
  ${button}
  <p class="markline">${mark()}</p>
  ${o.noR13 ? '' : R('R-13', 'he seated "Ask for this to be looked at again." / "Tell us in a few words why." / "Thank you. A person will read this." for the appeal; the product shows its drafts here, so this page does')}
</form>`
}

// ── her receipt page (M-11 to M-16): the record of one report ───────────
const ORD = ['first', 'second', 'third', 'fourth']
export function answerBlock(outcome, o = {}) {
  const out = outcome === 'record_expired'
    ? W('D-AP-OUT-record_expired', { policy: CAST.policy })
    : W(`D-AP-OUT-${outcome}`)
  return `<div class="answer"><span class="lbl">${N('The answer')}</span>
    <p><span data-w="D-AP-ANSWERED">${esc('Answered: ')}${out}.</span> ${W(`D-AP-WHY-${outcome}`)} ${mark()}</p>${o.noNote ? '' : '\n    ' + R('R-21', 'an answered entry shows its answer and its why-sentence without the held sentence the product prints before them')}</div>`
}
export function contestEntry(c, i, n) {
  const name = n > 1 ? `Your ${ORD[i]} contest` : (c.question ? 'Your question' : 'Your contest')
  let body
  if (c.answer) body = answerBlock(c.answer, { noNote: c.noNote })
  else if (c.handling) {
    body = `<div class="answer"><span class="lbl">${N('The answer')}</span>${H('H-04', { cls: 'said' })}</div>
    ${R('R-24', 'a seat can close any contest only with one of four answers about notice coverage; beside the placeholder, the four sentences the product would print today')}
    <div class="proto-alt"><p class="prov">${N('what the product would print today, for each of its four answers')}</p>
    ${['covered', 'should_have_been', 'correctly_not_covered', 'record_expired'].map((a) => answerBlock(a, { noNote: true })).join('\n')}</div>`
  } else {
    body = P(c.held ? 'D-AP-HELD' : 'D-AP-UNHELD', { pcls: 'said' })
    if (c.held && !c.noNote) body += '\n' + R('R-23', 'a named human holds it; ruling 215 gives her the seat\'s published name and none exists (#536, #548): no name, no role, no initial')
    if (c.clock) body += `\n${H('H-03')}\n${R('R-25', 'issue #634 builds the clock and adds no member sentence: the held sentence as it stands, and the placeholder')}`
    if (c.named) body += `\n${H('H-06')}`
  }
  return entry({
    h: N(name),
    prov: N(c.answer || c.handling ? 'answered' : 'not answered'),
    body,
    attrs: c.focus ? 'tabindex="-1" data-focus-on-load' : '',
  })
}

export function notHere(o = {}) {
  return entry({
    h: N('Not on this page'),
    cls: 'withheld',
    prov: N('withheld'),
    body: `<ul class="gaps"><li>${N('Your own words.')}</li><li>${N('Any date or time.')}</li><li>${N('Any step before where it stands now.')}</li></ul>
    ${V('V-01', 'the door reads one state and no history; an account of the steps between needs a read the receipt door does not have', 'Thesis C is an account, but her receipt\'s read holds one state and no history (packages/spine/api/receipt_door.py:258-264). The page draws only what it holds and says, in a withheld entry, that earlier steps are not on it. An account of the steps between would need a new read of the card\'s past states, which may also tell a link\'s holder more than the present state does.')}
    ${V('V-02', 'her own words are withheld from this page (M10) and the page says so in a builder\'s label; the reason, a privacy reason, is his to word', 'Her receipt page never shows her own words (M10, receipt_door.py:20-23). Thesis C says so in a withheld entry ("Your own words."), because a withheld thing says it is withheld. The reason is a privacy reason (anyone with the link can read the page) and is his to word; the page gives none.')}
    ${o.time ? R('R-22', 'her page reads no time; this account keeps order without dates, and says so') : ''}`,
  })
}

export function receiptBody(o) {
  // o: state {ids, slots, kind, open}, contests, form, before
  const st = o.state
  const ids = st.ids
  const kind = st.kind || 'confirmed'
  const report = entry({
    h: N('Your report'),
    prov: kind === 'unknown' ? N('not known yet') : N('where it stands as this page opened'),
    cls: kind === 'unknown' ? 'unknown' : '',
    body: `${P(ids, { pcls: 'now', slots: st.slots || {} })}${st.open ? '\n    ' + P('D-11') : ''}${st.extra ? '\n    ' + st.extra : ''}${kind === 'unknown' ? '\n    ' + V('V-03', 'uncertainty is drawn in the evidence entry\'s presumed form (it leans, and its label says the word): a piece used for a second meaning', 'Thesis C draws "not known" (a report not yet routed, opened again, or that the page cannot place) in the evidence entry\'s presumed form: the sentence leans and its mono label says "not known yet", in the warn ink the presumed form uses for its word (DESIGN.md:445-446). The sealed grammar has no form of its own for "not known"; TR-02 asks for one that is neither success nor failure. Using the presumed form for it is a second meaning of a sealed piece.') : ''}`,
  })
  const cs = (o.contests || []).map((c, i, a) => contestEntry(c, i, a.length))
  const form = o.form === false ? '' : receiptForm(o.form || {})
  return `${W('B-RC-TITLE', {}, { tag: 'h1' })}
${o.before || ''}
${account([report, ...cs, notHere({ time: (o.contests || []).length > 0 })])}
${o.link === false ? '' : `${N('This link', { tag: 'h2' })}
${P(o.appeal ? 'D-12A' : 'D-12')}`}
${form}`
}

export function receiptForm(o = {}) {
  const st = o.state || 'rest'
  let msg = ''
  const desc = []
  if (st === 'refused') { msg = `<p class="fielderr" id="why-err">${N('These words could not be sent as they are. Change them, then send again.')}</p>`; desc.push('why-err') }
  if (st === 'lost') { msg = `<p class="fielderr" id="why-msg" tabindex="-1" data-focus-on-load>${W('S-445-LOST')}</p>`; desc.push('why-msg') }
  const attrs = [st === 'refused' ? 'aria-invalid="true"' : '', desc.length ? `aria-describedby="${desc.join(' ')}"` : ''].filter(Boolean).join(' ')
  return `<form class="act" method="post" action="${o.action || 'M-13.b.html'}" data-needs-words>
  ${W('D-CT-LABEL', {}, { tag: 'label', attrs: 'for="why"' })} ${mark()}
  ${msg}<p class="fielderr" id="why-empty" data-empty-error hidden>${N('Write what is wrong, then send.')}</p>
  <textarea class="field" id="why" name="why" rows="4" maxlength="20000" required ${attrs}>${esc(o.value || '')}</textarea>
  ${H('H-07')}
  ${R('R-19', 'nothing says, before she sends a contest, that its words are kept for good: the placeholder stands before the button')}
  ${W('D-CT-BUTTON', {}, { tag: 'button', cls: 'fill', attrs: 'type="submit"' })}
  ${o.r13 ? R('R-13', 'he seated "Ask for this to be looked at again." / "Tell us in a few words why." / "Thank you. A person will read this." for the appeal; the product shows its drafts, so this page does') : ''}
  ${o.notes || ''}
</form>`
}

export const toReport = () => `<p>${W('B-RP-TITLE', {}, { tag: 'a', cls: 'ghost', attrs: 'href="M-03.b.html"' })}</p>`

// ── a message, not a page (a text or an email, shown as she receives it) ──
export const message = (kindLabel, inner) => `<figure class="message" aria-labelledby="msg-k"><p class="prov" id="msg-k">${N(kindLabel)}</p>${inner}</figure>`

export { slot }
