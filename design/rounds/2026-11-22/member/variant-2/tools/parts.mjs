// The composed pieces of variant 2. Each draws one thing first, whole,
// and gathers the rest beneath it.
import { w, sp, dp, his, nw, esc, txt, MARK, MARK_SENT, slot, CAST, WORDS } from './lib.mjs'
import { r } from './frame.mjs'

export const restOpen = () => `<section class="rest" aria-labelledby="rest-h">
<h2 id="rest-h">${nw('More on this page')}</h2>`
export const restClose = '</section>'
export const fold = (summaryHtml, inner, o = {}) => `<details class="fold"${o.open ? ' open' : ''}${o.id ? ` id="${o.id}"` : ''}>
<summary>${summaryHtml}</summary>
<div class="inner">
${inner}
</div>
</details>`

// ── the report page (M-03 to M-07) ──────────────────────────────────────
export function guidance() {
  return `<section class="guidance" aria-labelledby="guide-h">
<h2 id="guide-h">${w('P-DANGER-H')}</h2>
<div role="note" aria-label="Emergency guidance">
${w('P-SAFE-WEB', { tag: 'p', cls: 'line', post: (h) => h.replace('Emergency?', '<strong>Emergency?</strong>') })}
<p class="helplink"><a data-w="P-SAFE-WEB-LINK" href="M-08.a.html">${esc(WORDS['P-SAFE-WEB-LINK'].text)}</a></p>
</div>
</section>`
}

export function reportForm(o = {}) {
  const st = o.state || 'rest' // rest | sending | slow | failed | refused | limit
  const ids = ['content-hint']
  let before = ''; let after = ''
  if (st === 'sending' || st === 'slow') {
    before = `<div class="unsure" role="status" aria-live="polite" id="send-status"${o.autofocus ? ' tabindex="-1" autofocus' : ''}>
${w('P-RP-PENDING', { tag: 'p', post: (h) => h.replace('Not yet received.', '<strong>Not yet received.</strong>') })}
${st === 'slow' ? `<p>${nw('Still trying to send. Your words are still here.')}</p>` : ''}
${r('V-04')}
</div>`
    ids.push('send-status')
  }
  if (st === 'failed') {
    before = `<div class="unsure" role="status" id="send-status" tabindex="-1" autofocus>
${dp('D-RP-FAILED', { post: (h) => h.replace('We could not confirm that your report was received.', '<strong>We could not confirm that your report was received.</strong>') })}
${r('V-05')}
</div>`
  }
  let err = ''
  if (st === 'refused') { err = `<p class="err" id="content-err">${nw('These words could not be stored as they stand. Change them, then send again.')}</p>`; ids.push('content-err') }
  if (st === 'limit') { err = `<p class="err" id="content-err" role="status">${nw('This box holds 20,000 characters, and it is full.')}</p>`; ids.push('content-err') }
  const locked = st === 'sending' || st === 'slow'
  const button = locked
    ? `<button class="fill" type="button" aria-disabled="true">${w('B-RP-SENDING')}</button>`
    : `<button class="fill" type="submit">${w('B-RP-SEND')}</button>`
  return `<section class="one card" aria-labelledby="content-label">
${before}
<form method="get" action="${o.action || 'M-03.f.html'}" id="report-form">
<label class="label" for="content" id="content-label">${w('B-RP-LABEL')}</label>
<p class="hint" id="content-hint">${nw('The button sends once the box has words in it.')}</p>
${err}
<textarea class="field" id="content" required maxlength="20000" rows="6" aria-describedby="${ids.join(' ')}"${err ? ' aria-invalid="true"' : ''}${locked ? ' readonly' : ''}${o.focusField ? ' autofocus' : ''}>${esc(o.text || '')}</textarea>
${o.h07 === false ? '' : his('H-07', { cls: 'fieldgap' })}
${o.notes || ''}
<div class="act">${button}</div>
</form>
${after}
</section>`
}

export function receiptLink(o = {}) {
  return `<p>${w('D-RP-KEEP')} ${MARK}</p>
<p><a class="waylink" data-receipt-link href="${o.href || 'M-11.a.html'}">${w('B-RP-LINK')}<span class="go" aria-hidden="true">→</span></a></p>
<p class="copyrow" hidden data-copy><button type="button" class="quiet" data-copy-btn>${nw('Copy the link')}</button> <span role="status" data-copy-status></span></p>`
}
export const COPY_SCRIPT = `<script>
/* R-17: copying her link collects nothing; without script the control is not shown. Nothing is stored. */
(function(){var row=document.querySelector('[data-copy]');var a=document.querySelector('[data-receipt-link]');
if(!row||!a||!navigator.clipboard)return;row.hidden=false;var s=row.querySelector('[data-copy-status]');
row.querySelector('[data-copy-btn]').addEventListener('click',function(){navigator.clipboard.writeText(a.href).then(
function(){s.textContent='Copied.'},function(){s.textContent='This browser did not allow copying. Press and hold the link instead.'})})})();
</script>`

export function admitted(o = {}) {
  return `<section class="one card arrive" id="report-status" role="status" tabindex="-1"${o.autofocus === false ? '' : ' autofocus'}>
${w('P-RP-ADMITTED', { tag: 'p', cls: 'said', post: (h) => h.replace('Received.', '<strong>Received.</strong>') })}
${o.link === false ? '' : receiptLink(o)}
${o.notes || ''}
</section>`
}

// the contest, folded beneath what the page says (V-01)
export function contestFold(o = {}) {
  const st = o.state || 'closed' // closed | open | sending | lost | refused
  const open = st !== 'closed'
  let err = ''
  if (st === 'lost') err = `<p class="err" id="ct-err">${w('S-445-LOST')}</p>`
  if (st === 'refused') err = `<p class="err" id="ct-err">${nw('These words could not be taken as they stand. Change them, then send again.')}</p>`
  const sending = st === 'sending'
  const desc = err ? ' aria-describedby="ct-err"' : sending ? ' aria-describedby="ct-status"' : ''
  return `<section class="actfold" aria-labelledby="ct-label">
<details class="fold"${open ? ' open' : ''}>
<summary><span id="ct-label" data-w="D-CT-LABEL">${esc(WORDS['D-CT-LABEL'].text)}</span> ${MARK}</summary>
<div class="inner">
<form method="get" action="${o.action || 'M-13.b.html'}">
${sending ? `<p class="unsure" role="status" id="ct-status" tabindex="-1" autofocus>${nw('Sending what you wrote. Keep this page open.')}</p>` : ''}
${err}
<textarea class="field" id="contest-why" required maxlength="20000" rows="4" aria-labelledby="ct-label"${desc}${err ? ' aria-invalid="true" autofocus' : ''}${sending ? ' readonly' : ''}${o.focusField ? ' autofocus' : ''}>${esc(o.text || '')}</textarea>
${o.h07 ? his('H-07', { cls: 'fieldgap' }) : ''}
${o.inNotes || ''}
<div class="act">${sending ? `<button class="fill" type="button" aria-disabled="true">${nw('Sending…')}</button>` : `<button class="fill" type="submit">${w('D-CT-BUTTON')}</button>`} ${MARK}</div>
</form>
</div>
</details>
${o.notes || ''}
</section>`
}

// ── her contests (M-12) ─────────────────────────────────────────────────
export function contestSaid(c) {
  if (c.k === 'held') return `${w('D-AP-HELD')} ${MARK}`
  if (c.k === 'unheld') return `${w('D-AP-UNHELD')} ${MARK}`
  return `<span data-w="D-AP-ANSWERED"><strong>Answered:</strong> ${w('D-AP-OUT-' + c.out)}.</span> ${w('D-AP-WHY-' + c.out)} ${MARK}`
}
export const contestsText = (c) => c.k === 'held' ? txt('D-AP-HELD') : c.k === 'unheld' ? txt('D-AP-UNHELD') : `Answered: ${txt('D-AP-OUT-' + c.out)}.`
export function contestList(list) {
  if (!list || !list.length) return ''
  if (list.length === 1) {
    const c = list[0]
    return `<div class="entry">${c.label ? `<p class="elabel">${nw(c.label)}</p>` : ''}<p class="csaid">${contestSaid(c)}</p>${c.after || ''}</div>`
  }
  return `<ol class="entries">
${list.map((c) => `<li class="entry">${c.label ? `<p class="elabel">${nw(c.label)}</p>` : ''}<p class="csaid">${contestSaid(c)}</p>${c.after || ''}</li>`).join('\n')}
</ol>`
}

// ── her receipt page (M-11 to M-13) ─────────────────────────────────────
const NAMED = {
  received: ['S-ST-received', 'D-ST-received', true], routed: ['S-ST-routed', 'D-ST-routed', true],
  done: ['S-ST-done', 'D-ST-done', false], closed_verified: ['S-ST-closed_verified', 'D-ST-closed_verified', false],
  closed_unverified: ['S-ST-closed_unverified', 'D-ST-closed_unverified', false],
}
export function statusOf(key, named = true) {
  if (NAMED[key]) {
    const [s, d, open] = NAMED[key]
    return named ? { html: sp(s, { cls: 'said' }), text: txt(s), open } : { html: dp(d, { cls: 'said' }), text: txt(d) + ' (' + MARK_SENT + ')', open }
  }
  if (key === 'unrouted') return { html: dp('D-ST-unrouted', { cls: 'said' }), text: txt('D-ST-unrouted') + ' (' + MARK_SENT + ')', open: true }
  if (key === 'not_campus') return { html: sp('S-ST-not_campus', { cls: 'said' }) + '\n' + dp('D-ST-not_campus'), text: txt('S-ST-not_campus'), open: false, nc: true }
  if (key === 'returned') return { html: sp('P-RC-REENTERED', { cls: 'said' }), text: 'Your report was looked at again.', open: false }
  if (key === 'reopened') return { html: dp('D-ST-reopened', { cls: 'said' }), text: txt('D-ST-reopened') + ' (' + MARK_SENT + ')', open: true }
  if (key === 'unknown') return { html: dp('D-ST-unknown', { cls: 'said' }), text: txt('D-ST-unknown') + ' (' + MARK_SENT + ')', open: false }
  throw new Error('status ' + key)
}

export function receiptMain(o = {}) {
  const st = statusOf(o.key || 'received', o.named !== false)
  const card = `<section class="one card" aria-labelledby="rc-h">
${contestList(o.contests)}
${st.html}
${st.open ? dp('D-11') : ''}
${o.cardExtra || ''}
${st.nc ? r('R-13-nc') : ''}
${o.cardNotes || ''}
</section>`
  const d12 = `<p class="note">${w('D-12')} ${MARK}</p>`
  const form = o.form === false ? '' : contestFold({ state: o.form || 'closed', text: o.formText, h07: o.h07, notes: o.formNotes, inNotes: o.formInNotes, action: o.action })
  return {
    main: `<h1 id="rc-h">${w('B-RC-TITLE')}</h1>
${card}
${d12}
${form}`,
    title: `${txt('B-RC-TITLE')} — ${o.contests && o.contests.length ? o.contests.map(contestsText).join(' ') + ' ' : ''}${st.text}${o.tsuffix ? ' — ' + o.tsuffix : ''}`,
  }
}

// ── the emergency answer on the report page (M-06) ─────────────────────
export function deflection(o = {}) {
  const queued = o.queued
  const statePara = queued
    ? sp('P-DF-QUEUED', { post: (h) => h.replace('saved but still waiting in line', '<strong>saved but still waiting in line</strong>').replace('Do not wait for it.', '<strong>Do not wait for it.</strong>') })
    : `<p>${w('P-DF-KEPT')}${o.rec === 'confirmed' ? ' ' + w('P-DF-STEP') : ''}</p>`
  let rec = ''
  if (!queued && o.link !== false) {
    if (o.rec === 'confirmed') rec = `<div role="status" aria-live="polite">${sp('S-325-23')}</div>`
    else if (o.rec === 'failed' || o.rec === 'retrying') {
      rec = `<div role="status" aria-live="polite" class="unsure">
${sp('S-325-24')}
<form method="get" action="M-06.d.html"><button class="quiet" ${o.rec === 'retrying' ? 'type="button" aria-disabled="true"' : 'type="submit"'}>${w('S-325-25')}</button></form>
</div>`
    } else rec = '<div role="status" aria-live="polite"></div>'
  }
  return `<h1 tabindex="-1" autofocus>${w('P-DF-H')}</h1>
<section class="one card">
${w('P-DF-1', { tag: 'p', cls: 'said', slab: true })}
</section>
${o.notes || ''}
${statePara}
${rec}
${!queued && o.link !== false ? receiptLink() : ''}
${restOpen()}
${fold(nw('How this page was chosen'), `${sp('P-DF-RULE', { cls: 'note' })}\n${r('V-07')}`)}
${restClose}
${r('V-22')}`
}

// ── message mock-ups: a text or an email, not a page ────────────────────
export function msg(kindLabel, bodyHtml, o = {}) {
  return `<section class="one card" aria-labelledby="msg-h">
<p class="kick" id="msg-h">${nw(kindLabel)}</p>
<div class="well msg">${bodyHtml}</div>
${o.after || ''}
</section>`
}
