// M-11 to M-18: the page her receipt link opens, and what leads to it.
import { w, sp, dp, his, nw, esc, txt, MARK, MARK_SENT } from './lib.mjs'
import { r } from './frame.mjs'
import { receiptMain, contestFold, restOpen, restClose, fold, msg, contestSaid } from './parts.mjs'

const rc = (o, desc, leads, extra = {}) => () => { const p = receiptMain(o); return { kind: 'api', title: p.title, desc, main: p.main + (extra.after || ''), leads, hdrNotes: extra.hdrNotes } }
const WHY = 'The door was marked fixed but it still will not open from outside.'
const C = {
  held: { k: 'held' }, unheld: { k: 'unheld' },
  covered: { k: 'answered', out: 'covered' }, should: { k: 'answered', out: 'should_have_been' },
  correctly: { k: 'answered', out: 'correctly_not_covered' }, expired: { k: 'answered', out: 'record_expired' },
}
const base = { key: 'closed_unverified' } // W4: closed without confirmation

export const RECEIPT = {
  'M-11.a': rc({ key: 'received', formNotes: r('V-01'), cardNotes: r('V-02') }, 'Received, and the place can be named. His seated sentence is the one thing; she need not report again.', ['M-13.a', 'M-11.d']),
  'M-11.b': rc({ key: 'received', named: false }, 'Received, and no place can lawfully be named: the product\'s draft, marked.', ['M-13.a']),
  'M-11.c': rc({ key: 'unrouted' }, 'Nobody has been decided on yet. Said as uncertainty: not done, not broken.', ['M-13.a', 'M-11.d']),
  'M-11.d': rc({ key: 'routed' }, 'Given to an owner; place and role both nameable. The role is a desk, never a person.', ['M-13.a', 'M-11.f']),
  'M-11.e': rc({ key: 'routed', named: false }, 'Given to an owner; the place or the role cannot be named.', ['M-13.a']),
  'M-11.f': rc({ key: 'done' }, 'The work is recorded as done. Not fixed, not checked: recorded as done.', ['M-13.a', 'M-11.g', 'M-11.h']),
  'M-11.g': rc({ key: 'closed_verified' }, 'Closed, and the fix held.', ['M-13.a']),
  'M-11.h': rc({ key: 'closed_unverified', formNotes: r('V-01') }, 'Closed, and nobody confirmed the fix. Her act is one press away, folded beneath.', ['M-13.a']),
  'M-11.i': rc({ key: 'not_campus' }, 'Not something the campus can act on; the draft tells her to report again; his seated second sentence is withheld.', ['M-13.a', 'M-11.j']),
  'M-11.j': rc({ key: 'returned' }, 'The campus turned it away, that was the error, and it is back with the campus.', ['M-13.a']),
  'M-11.k': rc({ key: 'reopened' }, 'Opened again; what happens next is not known.', ['M-13.a']),
  'M-11.l': rc({ key: 'unknown' }, 'The page cannot say where the report is (a merged report among them, never said).', ['M-13.a']),
  'M-11.m': rc({ key: 'routed', tsuffix: 'one bar' }, 'One bar: the page arrives whole or not at all, the safety sentence first. No loading state is drawn.', ['M-13.a']),

  'M-12.a': rc({ ...base }, 'No contest: nothing is shown, and nothing is put in its place.', ['M-13.a']),
  'M-12.b': rc({ ...base, contests: [C.held], cardNotes: r('R-23') }, 'One contest, held by a named human. It leads her page; the human is not named.', ['M-12.d', 'M-13.d']),
  'M-12.c': rc({ ...base, contests: [C.unheld] }, 'One contest that no named human holds. Nothing claims anyone holds it or will answer.', ['M-12.d']),
  'M-12.d': rc({ ...base, contests: [C.covered], cardNotes: r('R-21') }, 'Answered: she was covered. The answer and its one why-sentence, under one mark.', ['M-13.a']),
  'M-12.e': rc({ ...base, contests: [C.should] }, 'Answered: she should have been covered, and a correction follows.', ['M-13.a']),
  'M-12.f': rc({ ...base, contests: [C.correctly] }, 'Answered: she was correctly not covered.', ['M-13.a']),
  'M-12.g': rc({ ...base, contests: [C.expired] }, 'Answered: the record has expired, cited by policy, never by a date.', ['M-13.a']),
  'M-12.h': rc({ ...base, contests: [{ ...C.should, after: `${his('H-04', { cls: 'fieldgap' })}` }],
    cardExtra: fold(nw('The four answers this page can show today'), `<ul class="entries">
<li class="entry"><p class="csaid">${contestSaid(C.covered)}</p></li>
<li class="entry"><p class="csaid">${contestSaid(C.should)}</p></li>
<li class="entry"><p class="csaid">${contestSaid(C.correctly)}</p></li>
<li class="entry"><p class="csaid">${contestSaid(C.expired)}</p></li>
</ul>`), cardNotes: r('R-24') }, 'She contested how her report was handled; the answer speaks of a notice. His placeholder stands beside the product\'s words.', ['M-13.a']),
  'M-12.i': rc({ ...base, contests: [
    { ...C.correctly, label: 'First contest' },
    { ...C.held, label: 'Second contest' },
  ], cardNotes: r('R-21') + r('R-22') + r('V-02') }, 'Two contests: the first answered, a later one held. Each its own entry and state, in stored order. None folded.', ['M-13.a']),
  'M-12.j': rc({ ...base, contests: [{ ...C.held, after: his('H-03', { cls: 'fieldgap' }) }], cardNotes: r('R-25') }, 'A contest that has waited past its clock. The held sentence stands; his placeholder, if he wants one.', ['M-13.a']),
  'M-12.k': rc({ ...base, contests: [{ ...C.held, after: his('H-06', { cls: 'fieldgap' }) }], cardNotes: r('R-23') }, 'The seat that holds her contest by its published name: his placeholder; no name exists.', ['M-13.a']),

  'M-13.a': rc({ ...base, tsuffix: 'say this is wrong', form: 'open', h07: true, formInNotes: r('R-13') + r('R-19'), formNotes: r('V-01'), action: 'M-13.b.html' }, 'Saying "this is wrong": the fold is open. Label and button are his drafts; the placeholder stands before the button.', ['M-13.b', 'M-13.c', 'M-13.e', 'M-13.f']),
  'M-13.b': rc({ ...base, contests: [C.held] }, 'Taken: her page again, her contest leading. The answer is a whole page; its title says so.', ['M-13.d', 'M-13.g']),
  'M-13.c': rc({ ...base, tsuffix: 'your words were not taken', form: 'refused', formText: '​​' }, 'Her words were refused as they stand. Builder\'s error, tied to the field; her words kept.', ['M-13.b']),
  'M-13.d': rc({ ...base, contests: [{ ...C.held, after: his('H-05', { cls: 'fieldgap' }) }], form: 'open', formNotes: r('R-26') }, 'She contested again while the first is open; her new words were not kept. His placeholder answers her; the form stays open.', ['M-13.b']),
}
// M-13.e: the emergency answer, the same page as M-14.a
const deflect = (queued) => () => ({ kind: 'api', title: txt('D-DF-HEADING') + (queued ? ' — waiting in line' : ''),
  desc: queued ? 'Her contest named danger and waits in line. The numbers first; nothing recorded as sent.' : 'Her contest named danger. The numbers are the page; what she said was received.',
  hdrNotes: [r('R-14-api')],
  main: `<div class="dfh"><h1 tabindex="-1" autofocus>${w('D-DF-HEADING')}</h1> ${MARK}</div>
<section class="one card">
${dp('D-DF-1', { cls: 'said' })}
${dp('D-DF-2', { cls: 'said', slab: true })}
</section>
${dp(queued ? 'D-DF-QUEUED' : 'D-DF-RECEIVED')}
<p><a class="waylink" href="M-12.b.html">${w('B-RP-LINK')}<span class="go" aria-hidden="true">→</span></a></p>
${r('R-28')}${r('V-22')}`, leads: ['M-12.b'] })
RECEIPT['M-13.e'] = deflect(false)
RECEIPT['M-14.a'] = deflect(false)
RECEIPT['M-14.b'] = deflect(true)

const refusal = (sentence, desc, notes = '', extra = '') => () => ({ kind: 'api', title: txt('B-RC-TITLE') + ' — ' + (sentence.startsWith('H-') ? 'wait' : txt(sentence).split('. ')[0]), desc,
  main: `<h1>${w('B-RC-TITLE')}</h1>
<section class="one card">
${sentence.startsWith('H-') ? his(sentence) : sp(sentence, { cls: 'said' })}
${extra}
<p><a class="waylink" href="M-03.b.html">${w('B-STR-LINK')}<span class="go" aria-hidden="true">→</span></a></p>
</section>
${notes}`, leads: ['M-03.b'] })
RECEIPT['M-13.f'] = refusal('B-RC-UNAVAILABLE', 'The database could not answer her sending. She cannot tell whether it was taken; his seated sentence for that moment, on a second page.', r('R-27-second'), sp('S-445-LOST'))
RECEIPT['M-13.g'] = rc({ ...base, contests: [C.held], tsuffix: 'after a reload' }, 'She reloads, or goes back, after sending: her browser offers to send again.', ['M-13.b'], { after: r('R-28-reload') })
RECEIPT['M-13.h'] = () => ({ kind: 'api', title: 'Her browser\'s own error page', desc: 'The network failed on the way. Her browser shows its own page; nothing of the product reaches her.',
  main: `<h1>${nw('What reaches her is her browser\'s own error page')}</h1>
${r('R-27-net')}`, leads: ['M-13.a'] })
RECEIPT['M-15.a'] = refusal('B-RC-REFUSED', 'The link opens nothing here. One page for every cause; the safety sentence and the way to report.', r('R-30'))
RECEIPT['M-15.b'] = refusal('B-RC-UNAVAILABLE', 'The page cannot be shown right now.')
RECEIPT['M-15.c'] = refusal('H-02', 'Opened too often: his placeholder. The safety line and the way to report stay, and neither waits.', r('R-29'))

// M-16: the page of a question that names no report: no form
const appealPage = (c, desc) => () => ({ kind: 'api', title: txt('B-RC-TITLE') + ' — ' + (c.k === 'answered' ? `Answered: ${txt('D-AP-OUT-' + c.out)}.` : txt(c.k === 'held' ? 'D-AP-HELD' : 'D-AP-UNHELD')), desc,
  main: `<h1>${w('B-RC-TITLE')}</h1>
<section class="one card">
<p class="said">${contestSaid(c)}</p>
${c.k !== 'answered' ? r('R-42-reply') : ''}
</section>
<p class="note">${w('D-12A')} ${MARK}</p>
${r('V-09')}`, leads: [] })
RECEIPT['M-16.a'] = appealPage(C.held, 'Asked, and a named human holds it. No form on this page.')
RECEIPT['M-16.b'] = appealPage(C.unheld, 'Asked, and no named human holds it.')
RECEIPT['M-16.c'] = appealPage(C.covered, 'Answered: covered.')
RECEIPT['M-16.d'] = appealPage(C.should, 'Answered: she should have been covered, and a correction follows.')
RECEIPT['M-16.e'] = appealPage(C.correctly, 'Answered: correctly not covered.')
RECEIPT['M-16.f'] = appealPage(C.expired, 'Answered: the record has expired, by policy, with no date.')

// M-17: the texted reporter
const sms = (body, desc, leads, notes = '', t = '') => () => ({ kind: 'api', title: 'The reply to her text' + (t ? ' — ' + t : ''), desc,
  main: `<h1>${nw('The reply to her text')}</h1>
${msg('Text message', body, { after: notes })}`, leads })
RECEIPT['M-17.a'] = sms(`${w('P-SMS-RECEIVED', { tag: 'p' })}${w('P-SMS-SAFETY', { tag: 'p' })}${his('H-01')}`,
  'The reply to an admitted text, with the place for his sentence that gives her the way back.', ['M-17.b'], r('R-31'))
RECEIPT['M-17.b'] = rc({ key: 'routed' }, 'Her link opened on her phone, with nothing before it. The page makes sense to someone who never saw the report page.', ['M-13.a', 'M-20.a'], { after: r('R-31-two') })
RECEIPT['M-17.c'] = sms(`${w('P-SMS-QUEUED', { tag: 'p' })}${w('P-SMS-SAFETY', { tag: 'p' })}`, 'Her text waited in line: no link is given until one opens something.', [], '', 'waiting in line')
RECEIPT['M-17.d'] = sms(`${w('P-SMS-REDIRECT', { tag: 'p' })}${w('P-SMS-RECEIVED', { tag: 'p' })}`, 'Her text named an emergency: the redirect leads the reply, and nothing is placed before it.', [], '', 'an emergency named')
RECEIPT['M-17.e'] = sms(`${w('P-SMS-RECEIVED', { tag: 'p' })}${w('P-SMS-SAFETY', { tag: 'p' })}`, 'Her phone cannot open a link. Nothing is drawn that says she has the contest by text.', [], r('R-31'), 'a phone that opens no link')

// M-18: a queued report's reference
RECEIPT['M-18.a'] = () => ({ title: 'Report a campus issue — received, waiting in line', desc: 'What a queued reporter is given: his placeholder beside the present sentence.',
  main: `<h1>${w('B-RP-TITLE')}</h1>
${w('P-RP-ID', { tag: 'p', cls: 'who' })}
<section class="one card arrive" role="status" tabindex="-1" autofocus>
${w('P-RP-QUEUED', { tag: 'p', cls: 'said', post: (h) => h.replace('Received, and waiting in line.', '<strong>Received, and waiting in line.</strong>') })}
${his('H-27')}
${r('R-18')}
</section>`, leads: ['M-18.b'] })
RECEIPT['M-18.b'] = refusal('H-27', 'The page her reference opens before her report is opened. It may not say received with a place.')
RECEIPT['M-18.c'] = rc({ key: 'received' }, 'After her report is opened, her reference opens her receipt page.', ['M-13.a'])
