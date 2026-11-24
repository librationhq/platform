// M-19 to M-23: the pages a link in a message opens.
import { w, sp, dp, his, nw, esc, txt, MARK, slot, CAST } from './lib.mjs'
import { r } from './frame.mjs'
import { restOpen, restClose, fold, msg } from './parts.mjs'

const NOTICE_SLOTS = { place: esc(CAST.noticePlace), owner_ref: slot('published name'), approver_ref: slot('published name'), approved_at: slot('date'), instruction: slot("a named human's typed line, or nothing") + ' ' }

// The notice page. The one thing is what bears on her safety now: the
// notice's own words when they are published, whether it is still in
// effect, and any anomaly. Who stands behind it, and what opening the page
// recorded, are gathered beneath (V-10, V-11).
function notice(o) {
  const banner = o.banner || ''
  const content = o.words
    ? `<div class="well notice-words">${w('S-NT-ordinary.urgent', { tag: 'p', slots: NOTICE_SLOTS })}</div>`
    : sp('P-NP-NOCONTENT')
  const validity = o.validity === false ? '' : sp(o.validity || 'P-NP-IS-VALID', { cls: o.over ? '' : 'said' })
  const approval = o.noApproval ? '' : `${sp('P-NP-APPROVED', { slots: NOTICE_SLOTS })}`
  const counted = o.counted
    ? `<p>${w('P-NP-COUNTED')} ${w('P-NP-DEVICE')}</p>`
    : `<p>${w('P-NP-NOTCOUNTED')} ${w('P-NP-DEVICE')}</p>`
  return `<h1>${w('B-NP-TITLE')}</h1>
<section class="one card">
${banner}
${o.words ? content + '\n' + validity : validity + '\n' + content}
${o.noApproval ? `<div class="attn">${sp('P-NP-NOAPPROVAL')}</div>${r('V-12')}` : ''}
${o.cardExtra || ''}
</section>
${o.afterCard || ''}
${restOpen()}
${fold(nw('Who owns and approved this notice'), `${sp('P-NP-OWNER', { slots: NOTICE_SLOTS })}\n${approval}\n${r('R-33')}\n${o.first ? r('V-10') : ''}`)}
${fold(nw('What opening this page recorded'), `${counted}\n${o.first ? r('V-11') + r('V-19') : ''}`)}
${restClose}`
}
const over = (id, extra = '') => `<div class="${id === 'P-NP-UNKNOWN' ? 'unsure' : /withdrawn|rejected/.test(id) ? 'attn' : 'over'}">
<p class="said"><strong>${w(id)}</strong>${extra}</p>
</div>`
const N = (o, desc, leads = []) => () => ({ kind: 'notice', title: 'Campus notice' + (o.t ? ' — ' + o.t : ''), desc, main: notice(o), leads, hdrNotes: o.hdr })

export const NOTICE = {
  'M-19.a': N({ counted: true, first: true, hdr: [r('R-34')] }, 'Live, content not yet published. What bears on her now first; who approved it and what the page recorded, folded beneath.', ['M-19.b', 'M-19.c']),
  'M-19.b': N({ counted: true, words: true, t: txt('S-NT-ordinary.urgent', { place: CAST.noticePlace, instruction: '' }).split('. ')[0], cardExtra: r('R-32') }, 'Live, with the signed words on the page (ruled, not built). The words she was sent lead.', ['M-19.j']),
  'M-19.c': N({ over: true, banner: over('P-NP-OVER-resolved', ' ' + w('P-NP-KEPT')), validity: 'P-NP-WAS-RECORDED', t: txt('P-NP-OVER-resolved') }, 'Ended by a human. It still renders, saying so: a notice that vanished would rewrite what she was told.'),
  'M-19.d': N({ over: true, banner: over('P-NP-OVER-expired', ' ' + w('P-NP-KEPT')), validity: 'P-NP-WAS-RECORDED', t: txt('P-NP-OVER-expired') }, 'Ended: its state is expired.'),
  'M-19.e': N({ over: true, banner: `<div class="over"><p class="said">${w('P-NP-CLOCK', { post: (h) => h.replace('This notice has expired', '<strong>This notice has expired</strong>') })} ${w('P-NP-KEPT')}</p></div>`, validity: 'P-NP-WAS-VALID', t: 'expired on ' + CAST.expiry }, 'Its clock ran out while its state still read live. A different fact from M-19.d, and the page says which.'),
  'M-19.f': N({ over: true, banner: over('P-NP-OVER-withdrawn', ' ' + w('P-NP-KEPT')), validity: 'P-NP-WAS-RECORDED', t: 'withdrawn' }, 'Withdrawn before approval: an anomaly, because she holds the message. "Rejected" takes the same place with its own sentence.'),
  'M-19.g': N({ over: true, banner: over('P-NP-UNKNOWN'), validity: false, t: 'status not determined' }, 'A state the page does not know. Uncertainty, and no validity claimed, and no ending implied.'),
  'M-19.h': N({ counted: true, noApproval: true, t: 'no recorded approval' }, 'No approval on record: the anomaly rises into the one card.'),
  'M-19.i': N({ counted: true, validity: 'P-NP-NOEXPIRY', t: 'no expiry recorded' }, 'No expiry on record: the true thing in place of a validity line.'),
  'M-19.j': () => ({ kind: 'notice', title: 'Campus notice — corrected', desc: 'Corrected. What is true now leads, with his sentence. The original sits in a fold under his mark, once the harmed were told.',
    main: `<h1>${w('B-NP-TITLE')}</h1>
<section class="one card">
${his('H-11')}
<div class="well notice-words">${w('S-NT-correction.urgent', { tag: 'p', slots: NOTICE_SLOTS })}</div>
${sp('P-NP-IS-VALID')}
</section>
${restOpen()}
${fold(his('H-12', { tag: 'span', cls: 'insum' }), `<div class="correction"><p class="was">${w('S-NT-ordinary.urgent', { slots: NOTICE_SLOTS })}</p></div>`)}
${r('R-32-corr')}
${fold(nw('Who owns and approved this notice'), `${sp('P-NP-OWNER', { slots: NOTICE_SLOTS })}\n${sp('P-NP-APPROVED', { slots: NOTICE_SLOTS })}`)}
${fold(nw('What opening this page recorded'), `<p>${w('P-NP-COUNTED')} ${w('P-NP-DEVICE')}</p>`)}
${restClose}`, leads: [] }),
}

// one page for every link that opens nothing (M13): a notice link, a
// follow-up link, a refused answer
const deadLink = (desc, notes = '') => () => ({ kind: 'api', title: 'This link opens nothing', desc,
  main: `<h1>${nw('This link opens nothing here')}</h1>
<section class="one card">
${his('H-08')}
<p><a class="waylink" href="M-03.b.html">${w('B-STR-LINK')}<span class="go" aria-hidden="true">→</span></a></p>
</section>
${r('R-35')}${notes}`, leads: ['M-03.b'] })
NOTICE['M-19.k'] = deadLink('A notice link that opens nothing. One page for every cause, with the safety line, in place of raw JSON.')
NOTICE['M-20.g'] = deadLink('A follow-up link that opens nothing: answered, ended, never valid, or no place nameable. The same one page.')
NOTICE['M-20.f'] = deadLink('A Yes that cannot be taken now is answered by the same one page, so nothing about the case leaks.', r('R-36'))

// M-20: did the fix hold? The one question is the page.
function question(o = {}) {
  return `<section class="one card">
${w('S-RB-LEAD', { tag: 'p', cls: 'lead' })}
<form method="get" action="M-20.b.html">
<fieldset class="answers">
<legend><h1>${w('S-RB-Q-access.entrance')}</h1></legend>
${o.h09 ? his('H-09') : ''}
<button class="answer" type="submit" formaction="${o.yes || 'M-20.b.html'}">${w('S-RB-A-YES')}</button>
<button class="answer" type="submit" formaction="M-20.c.html">${w('S-RB-A-NO')}</button>
<button class="answer" type="submit" formaction="M-20.e.html">${w('S-RB-A-UNSURE')}</button>
</fieldset>
</form>
${o.notes || ''}
</section>`
}
const thanks = (h10, desc, leads = []) => () => ({ kind: 'api', title: txt('S-RB-THANKS'), desc,
  main: `<section class="one card arrive" role="status" tabindex="-1" autofocus aria-labelledby="th-h">
<h1 id="th-h">${w('S-RB-THANKS')}</h1>
${h10 ? his('H-10') + r('R-37') : ''}
</section>`, leads })
NOTICE['M-20.a'] = () => ({ kind: 'api', title: txt('S-RB-Q-access.entrance'), desc: 'The question, from a text, on her phone, perhaps at the place. Three answers of one weight; Yes means the fix held.',
  main: question(), leads: ['M-20.b', 'M-20.c', 'M-20.e', 'M-20.f'] })
NOTICE['M-20.b'] = thanks(false, 'She answered Yes. His seated thanks; the link is spent.', ['M-20.g'])
NOTICE['M-20.c'] = thanks(true, 'She answered No. The work reopens and the page does not say so; his placeholder, if he wants one.', ['M-20.d'])
NOTICE['M-20.d'] = thanks(true, 'A second No, after a second fix: a named human now holds it, and the page does not say so.')
NOTICE['M-20.e'] = thanks(true, '"I can\'t tell from here": nothing sealed, the question stays open, and she may come back.', ['M-20.a'])
NOTICE['M-20.h'] = () => ({ kind: 'api', title: txt('S-RB-Q-access.entrance'), desc: 'Before she answers: his placeholder, if he wants one, says what her answer does. Nothing else is added.',
  main: question({ h09: true, notes: r('R-37') }), leads: ['M-20.b', 'M-20.c', 'M-20.e'] })
NOTICE['M-20.i'] = () => ({ kind: 'api', title: txt('S-RB-Q-access.entrance'), desc: 'Her phone fetched the link before she did. Nothing changed: the page writes nothing until an answer is pressed.',
  main: question(), leads: ['M-20.b', 'M-20.c', 'M-20.e'] })

// M-21: the same question to people beyond the reporter (seated, unbuilt)
NOTICE['M-21.a'] = () => ({ kind: 'api', title: 'Has it been put right?', desc: 'The question to a person who did not report: his seated lead and question, whole.',
  main: `<section class="one card">
<form method="get" action="M-21.c.html">
<fieldset class="answers">
<legend><h1>${w('S-AS-LEAD', { slots: { place: esc(CAST.place), 'leaf phrase': slot('leaf phrase') } })}</h1></legend>
${sp('S-AS-ANSWERS', { cls: 'note' })}
<button class="answer slot" type="submit">${nw('[first answer of the line]')}</button>
<button class="answer slot" type="submit">${nw('[second answer of the line]')}</button>
<button class="answer slot" type="submit">${nw('[third answer of the line]')}</button>
</fieldset>
</form>
${r('V-13')}${r('R-38')}
</section>`, leads: ['M-21.c'] })
NOTICE['M-21.b'] = NOTICE['M-21.a']
NOTICE['M-21.c'] = () => ({ kind: 'api', title: 'After her answer', desc: 'After she answers: his seated thanks speaks of "your report", and she made none. His placeholder.',
  main: `<section class="one card arrive" role="status" tabindex="-1" autofocus>
<h1 class="his-h">${his('H-31', { tag: 'span' })}</h1>
${r('R-38')}
</section>`, leads: [] })

// M-22: the web reporter's question (ruled, unbuilt)
NOTICE['M-22.a'] = () => ({ kind: 'api', title: 'The email that asks', desc: 'The email that asks a web reporter whether the fix held: his placeholder. Its link opens the question page.',
  main: `<h1>${nw('The email that asks')}</h1>
${msg('Email', `${his('H-13')}<p><a class="waylink" href="M-20.a.html">${nw('[the link to the question]', { cls: 'slot' })}<span class="go" aria-hidden="true">→</span></a></p>`, { after: r('R-38') })}`, leads: ['M-20.a'] })

// M-23: the email opt-out. The one act, with what it does said before it.
NOTICE['M-23.a'] = () => ({ kind: 'notice', title: txt('P-OPT-TITLE'), desc: 'Before the act: what it stops, that opening changed nothing, that it cannot be undone here; then the one button.',
  main: `<h1>${w('P-OPT-TITLE')}</h1>
<section class="one card">
${sp('P-OPT-WHAT', { cls: 'said' })}
${sp('P-OPT-NOTHING-YET')}
${sp('P-OPT-NOUNDO')}
${r('R-39')}
<form method="get" action="M-23.b.html"><div class="act"><button class="fill" type="submit">${w('P-OPT-TITLE')}</button></div></form>
${r('R-06')}
</section>`, leads: ['M-23.b', 'M-23.d'] })
NOTICE['M-23.b'] = () => ({ kind: 'notice', title: txt('P-OPT-TITLE-DONE'), desc: 'After the act: stopped, for this address and this channel only.',
  main: `<section class="one card arrive" role="status" tabindex="-1" autofocus aria-labelledby="opt-h">
<h1 id="opt-h">${w('P-OPT-TITLE-DONE')}</h1>
${sp('P-OPT-DONE', { cls: 'said' })}
${sp('P-OPT-TEXTS')}
${sp('P-OPT-NOUNDO')}
${r('R-39')}
</section>`, leads: [] })
const optRefused = (desc) => () => ({ kind: 'notice', title: txt('P-OPT-TITLE') + ' — this link stops nothing', desc,
  main: `<h1>${w('P-OPT-TITLE')}</h1>
<section class="one card">
${sp('P-OPT-REFUSED', { cls: 'said' })}
</section>
${r('R-35-opt')}`, leads: [] })
NOTICE['M-23.c'] = optRefused('The link stops nothing: one sentence for every cause, on a page, in place of JSON.')
NOTICE['M-23.d'] = optRefused('The button pressed twice: the second press is refused exactly as M-23.c, though the first worked.')
