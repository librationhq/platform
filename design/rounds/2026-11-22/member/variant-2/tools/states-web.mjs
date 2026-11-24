// M-01 to M-10: the pages of the web surface.
import { w, sp, dp, his, nw, esc, txt, MARK, WORDS } from './lib.mjs'
import { r } from './frame.mjs'
import { guidance, reportForm, admitted, contestFold, deflection, restOpen, restClose, fold, receiptMain, COPY_SCRIPT } from './parts.mjs'

const WREN = 'The west entrance door at Aspen Hall will not open from outside. The push plate does nothing.'
const DANGER = 'Smoke is coming from under the door of a room at Aspen Hall, level 2, and someone is inside.'
const head = () => `<h1>${w('B-RP-TITLE')}</h1>
${w('P-RP-ID', { tag: 'p', cls: 'who' })}`
const standingQ = () => `${restOpen()}
<p><a class="quiet" href="M-24.a.html">${his('H-22', { tag: 'span', cls: 'inlinehis' })}</a></p>
${r('R-42')}
${restClose}`
const T = (s) => `Report a campus issue — ${s}`

export const WEB = {
  'M-01.a': () => ({ title: T('at rest'), desc: 'The standing line at rest on the report page: first, a wash and a hairline, both numbers dial.',
    hdrNotes: [r('R-04'), r('R-05'), r('R-14-web'), r('R-12')],
    main: `${head()}\n${reportForm()}\n${standingQ()}`, leads: ['M-08.a', 'M-03.f'] }),
  'M-01.b': () => { const p = receiptMain({ key: 'received' }); return { kind: 'api', title: p.title, desc: 'The standing line on a page the API writes: his seated sentence, first, and both its numbers dial.',
    hdrNotes: [r('R-14-api')], main: p.main, leads: ['M-13.a'] } },
  'M-01.c': () => ({ title: T('opening emergency guidance'), desc: 'She pressed "Is this an emergency?" and the guidance is opening in place; the header says so politely.',
    helpStatus: w('P-HELP-OPENING'), main: `${head()}\n${reportForm({ text: WREN })}`, leads: ['M-08.a', 'M-01.d'] }),
  'M-01.d': () => ({ title: T('emergency guidance has not opened'), desc: 'The guidance did not open in place; the link still works as a plain link.',
    helpStatus: w('P-HELP-UNCONFIRMED'), main: `${head()}\n${reportForm({ text: WREN })}`, leads: ['M-08.a'] }),
  'M-01.e': () => ({ title: T('scripts off'), desc: 'Scripts off: this page is the same page. The link is a plain link; both numbers dial; the form sends.',
    main: `${head()}\n${reportForm()}\n${standingQ()}`, leads: ['M-08.a', 'M-03.f'] }),

  'M-02.a': () => ({ title: txt('P-DANGER-H'), desc: 'Served before any script, and kept if none loads. The numbers are the one thing; no report can be made here.',
    main: `<h1>${w('P-DANGER-H')}</h1>
<section class="one card">
<div class="pair">${w('D-FB-1', { cls: 'said blockp', slab: true, post: (h) => h.replace(/^Call (<a[^>]*>911<\/a>) now\./, '<strong>Call $1 now.</strong>') })}
${w('D-FB-2', { cls: 'blockp' })}
${MARK}</div>
</section>`, leads: ['M-08.a'] }),
  'M-02.b': () => ({ title: txt('B-STR-500'), desc: 'The script loaded and failed at its root. Only the standing line remains in the product today.',
    main: `<h1>${w('B-STR-500')}</h1>
<section class="one card"><p><a class="waylink" href="M-03.b.html">${w('B-STR-LINK')}<span class="go" aria-hidden="true">→</span></a></p></section>
${r('V-03')}`, leads: ['M-03.b'] }),

  'M-03.a': () => ({ title: T('if someone may be in danger'), desc: 'First paint: the posture is not known, so the guidance is raised before the form. The form is usable at once.',
    main: `${head()}\n${guidance()}\n${reportForm()}`, leads: ['M-03.b', 'M-03.c', 'M-03.f'] }),
  'M-03.b': () => ({ title: T('ready'), desc: 'The posture read answered "not elevated": the raised guidance leaves; the standing line stays.',
    main: `${head()}\n${reportForm()}\n${standingQ()}`, leads: ['M-03.f'] }),
  'M-03.c': () => ({ title: T('guidance stays raised'), desc: 'The posture read failed, or said "elevated". The raised guidance stays; the form stays usable.',
    main: `${head()}\n${guidance()}\n${reportForm({ text: WREN })}`, leads: ['M-03.f'] }),
  'M-03.d': () => ({ title: T('the form'), desc: 'The form at rest: one field, one button. The button is never greyed out; a hint says what it needs.',
    main: `${head()}\n${r('R-16')}\n${reportForm({ notes: r('R-08') + r('R-06') + r('R-19') })}\n${standingQ()}`, leads: ['M-03.f', 'M-03.e', 'M-03.j'] }),
  'M-03.e': () => ({ title: T('the box is full'), desc: 'Her words reach 20,000 characters. The field says so, in words tied to it.',
    main: `${head()}\n${reportForm({ state: 'limit', text: WREN + ' (and much more, to the limit)', focusField: true })}`, leads: ['M-03.f'] }),
  'M-03.f': () => ({ title: T('not yet received'), desc: 'Sending. Not yet received: nothing is claimed beyond that. The field is locked, the button says Sending.',
    main: `${head()}\n${reportForm({ state: 'sending', text: WREN, autofocus: true })}`, leads: ['M-04.a', 'M-05.a', 'M-03.g', 'M-03.h', 'M-06.a'] }),
  'M-03.g': () => ({ title: T('still trying to send'), desc: 'Sending, and the network is slow or gone. It is still trying; nothing says it failed or arrived.',
    main: `${head()}\n${reportForm({ state: 'slow', text: WREN })}`, leads: ['M-03.h', 'M-04.a'] }),
  'M-03.h': () => ({ title: T('could not confirm'), desc: 'No reply confirmed her report. Uncertainty, not failure: her words stay in the form and she may send again.',
    main: `${head()}\n${reportForm({ state: 'failed', text: WREN, action: 'M-04.a.html' })}`, leads: ['M-04.a', 'M-03.f'] }),
  'M-03.i': () => ({ title: T('after a reload'), desc: 'She closed or reloaded the page while sending. Everything is gone; the page cannot know. Before, it said so.',
    main: `${head()}\n${guidance()}\n${reportForm()}`, leads: ['M-03.f'] }),
  'M-03.j': () => ({ title: T('words not stored'), desc: 'Her words were refused as they stand. The error is tied to the field and her words are kept.',
    main: `${head()}\n${reportForm({ state: 'refused', text: WREN, focusField: true })}`, leads: ['M-03.f'] }),

  'M-04.a': () => ({ title: T('received'), desc: 'Received, with her link. The one thing is the way back; focus moves to it and it is announced.',
    main: `${head()}\n${admitted({ notes: r('R-09') + r('R-17') })}
${restOpen()}
${contestFold({ action: 'M-07.b.html', notes: r('V-01') })}
<p><a class="ghost" href="M-03.b.html">${nw('Report something else')}</a></p>
${r('V-23')}
${restClose}`, script: COPY_SCRIPT, leads: ['M-11.a', 'M-07.a', 'M-04.d'] }),
  'M-04.b': () => ({ title: T('received, no link'), desc: 'Received, and no link could be given. The one sentence alone: no contest, no new prose.',
    main: `${head()}\n${admitted({ link: false })}
${restOpen()}<p><a class="ghost" href="M-03.b.html">${nw('Report something else')}</a></p>${restClose}`, leads: ['M-03.b'] }),
  'M-04.c': () => ({ title: T('received, guidance raised'), desc: 'Received while the understanding service was down: the raised guidance stays, with the result.',
    main: `${head()}\n${admitted()}\n${guidance()}
${restOpen()}
${contestFold({ action: 'M-07.b.html' })}
<p><a class="ghost" href="M-03.b.html">${nw('Report something else')}</a></p>
${restClose}`, script: COPY_SCRIPT, leads: ['M-11.a', 'M-07.a'] }),
  'M-04.d': () => ({ title: T('a new visit'), desc: 'She left without keeping her link. It cannot be shown again. She can make a new report.',
    main: `${head()}\n${r('R-17-left')}\n${reportForm()}`, leads: ['M-03.f', 'M-15.a'] }),

  'M-05.a': () => ({ title: T('received, waiting in line'), desc: 'Queued in a flood. Saved, not lost, will be picked up; no link, no reference, no contest.',
    main: `${head()}
<section class="one card arrive" role="status" tabindex="-1" autofocus>
${w('P-RP-QUEUED', { tag: 'p', cls: 'said', post: (h) => h.replace('Received, and waiting in line.', '<strong>Received, and waiting in line.</strong>').replace('If this is urgent, do not wait for us.', '<strong>If this is urgent, do not wait for us.</strong>') })}
${r('R-18')}
</section>`, leads: ['M-18.a'] }),
  'M-05.b': () => ({ title: txt('P-DF-H') + ' — waiting in line', desc: 'Queued, and her words named an emergency: the emergency answer at once. Guidance never waits on the queue.',
    main: deflection({ queued: true, notes: r('V-21') }), leads: ['M-08.a'] }),

  'M-06.a': () => ({ title: txt('P-DF-H'), desc: 'The emergency answer, first shown. The numbers are the page; the record has not answered and nothing is said of it.',
    hdrNotes: [r('R-04'), r('R-05')], main: deflection({}), script: COPY_SCRIPT, leads: ['M-06.b', 'M-06.c'] }),
  'M-06.b': () => ({ title: txt('P-DF-H') + ' — recorded', desc: 'The record confirmed the guidance was shown: his seated sentence, announced politely.',
    main: deflection({ rec: 'confirmed' }), script: COPY_SCRIPT, leads: ['M-11.a'] }),
  'M-06.c': () => ({ title: txt('P-DF-H') + ' — not confirmed', desc: 'Not confirmed within ten seconds. His sentence and his button; her help does not change. The numbers are above.',
    main: deflection({ rec: 'failed' }), script: COPY_SCRIPT, leads: ['M-06.d'] }),
  'M-06.d': () => ({ title: txt('P-DF-H') + ' — trying again', desc: 'Trying again: the button cannot be pressed while the attempt runs, and keeps focus.',
    main: deflection({ rec: 'retrying' }), script: COPY_SCRIPT, leads: ['M-06.b', 'M-06.c'] }),
  'M-06.e': () => ({ title: txt('P-DF-H') + ' — waiting in line', desc: 'Her report waits in line: nothing recorded, nothing said to be recorded, no link.',
    main: deflection({ queued: true }), leads: ['M-08.a'] }),
  'M-06.f': () => ({ title: txt('P-DF-H') + ' — no link', desc: 'No link could be given: the help, and no line about the record.',
    main: deflection({ link: false }), leads: ['M-08.a'] }),
  'M-06.g': () => ({ title: txt('P-DF-H') + ' — from what you said', desc: 'Reached from a contest whose words named an emergency. As the first answer, with its owed sentence marked.',
    main: deflection({ notes: r('R-20') }), script: COPY_SCRIPT, leads: ['M-06.b', 'M-06.c'] }),
  'M-06.h': () => ({ title: txt('P-DANGER-H') + ' — scripts off', desc: 'Scripts off: the web page cannot show the emergency answer. The page before any script is what she has.',
    main: `<h1>${w('P-DANGER-H')}</h1>
<section class="one card">
<div class="pair">${w('D-FB-1', { cls: 'said blockp', slab: true, post: (h) => h.replace(/^Call (<a[^>]*>911<\/a>) now\./, '<strong>Call $1 now.</strong>') })}
${w('D-FB-2', { cls: 'blockp' })}
${MARK}</div>
</section>`, leads: ['M-08.a'] }),

  'M-07.a': () => ({ title: T('received — say this is wrong'), desc: 'The contest, opened under her received report. Label and button are his drafts; the placeholder stands before the button.',
    main: `${head()}\n${admitted({ autofocus: false })}
${restOpen()}
${contestFold({ state: 'open', action: 'M-07.b.html', h07: true, focusField: true, inNotes: r('R-13') + r('R-19'), notes: r('V-01') })}
<p><a class="ghost" href="M-03.b.html">${nw('Report something else')}</a></p>
${restClose}`, script: COPY_SCRIPT, leads: ['M-07.b'] }),
  'M-07.b': () => ({ title: T('sending what you wrote'), desc: 'Sending her contest. The form stays, locked; focus rests on words she can see (#604).',
    main: `${head()}\n${admitted({ autofocus: false })}
${restOpen()}
${contestFold({ state: 'sending', text: 'The door was marked fixed but it still will not open from outside.' })}
${restClose}`, script: COPY_SCRIPT, leads: ['M-07.c', 'M-07.d', 'M-07.e', 'M-07.f', 'M-07.g'] }),
  'M-07.c': () => ({ title: T(txt('D-AP-HELD')), desc: 'Taken, and a named human holds it. The reply is announced where focus rests. The form is not offered again.',
    main: `${head()}\n${admitted({ autofocus: false })}
<section class="one card arrive" role="status" tabindex="-1" autofocus aria-labelledby="ct-done">
<p class="csaid" id="ct-done">${w('D-AP-HELD')} ${MARK}</p>
${r('R-23')}${r('R-13')}
</section>`, script: COPY_SCRIPT, leads: ['M-07.h', 'M-11.a'] }),
  'M-07.d': () => ({ title: T(txt('D-AP-UNHELD')), desc: 'Taken, and no named human holds it. Nothing claims anyone holds it, will read it, or will answer.',
    main: `${head()}\n${admitted({ autofocus: false })}
<section class="one card arrive" role="status" tabindex="-1" autofocus aria-labelledby="ct-done">
<p class="csaid" id="ct-done">${w('D-AP-UNHELD')} ${MARK}</p>
</section>`, script: COPY_SCRIPT, leads: ['M-11.a'] }),
  'M-07.e': () => ({ title: T('we could not confirm'), desc: 'The reply was lost. His seated sentence at the field; her words stay; her report and link are as they were.',
    main: `${head()}\n${admitted({ autofocus: false })}
${restOpen()}
${contestFold({ state: 'lost', text: 'The door was marked fixed but it still will not open from outside.', action: 'M-07.b.html', h07: true })}
${restClose}`, script: COPY_SCRIPT, leads: ['M-07.b'] }),
  'M-07.f': () => ({ title: T('words not taken'), desc: 'Her words were refused as they stand. Builder\'s error words, tied to the field; her words kept.',
    main: `${head()}\n${admitted({ autofocus: false })}
${restOpen()}
${contestFold({ state: 'refused', text: 'The door was marked fixed but it still will not open from outside.', action: 'M-07.b.html', h07: true })}
${restClose}`, script: COPY_SCRIPT, leads: ['M-07.b'] }),
  'M-07.g': () => ({ title: txt('P-DF-H') + ' — from what you said', desc: 'Her contest named an emergency: the emergency answer, as M-06.g.',
    main: deflection({ notes: r('R-20') }), script: COPY_SCRIPT, leads: ['M-06.b'] }),
  'M-07.h': () => ({ title: T('after you said this was wrong'), desc: 'After it was taken: the form is not offered again here. A further contest is made from her receipt page.',
    main: `${head()}\n${admitted({ autofocus: false })}
<section class="one card" aria-labelledby="ct-done">
<p class="csaid" id="ct-done">${w('D-AP-HELD')} ${MARK}</p>
</section>`, script: COPY_SCRIPT, leads: ['M-11.a'] }),

  'M-08.a': () => ({ title: txt('P-DANGER-H'), desc: 'The emergency page: static, no AI in its path. The numbers first, as the one thing; the way back last.',
    main: `<h1 tabindex="-1" autofocus>${w('P-DANGER-H')}</h1>
<section class="one card">
${w('P-EH-1', { tag: 'p', cls: 'said', slab: true, post: (h) => h.replace(/^Call (<a[^>]*>911<\/a>) now\./, '<strong>Call $1 now.</strong>') })}
${sp('P-EH-2')}
</section>
<p><span class="slot">[campus resource]</span></p>
${r('R-44')}
<p><a class="ghost" href="M-03.b.html">${w('P-EH-BACK')}</a></p>
${r('V-22')}`, leads: ['M-03.b'] }),
  'M-08.b': () => ({ title: txt('P-DANGER-H') + ' — with words behind', desc: 'She came here with words typed in the report form. They may be gone when she returns; the header said so first.',
    main: `<h1 tabindex="-1" autofocus>${w('P-DANGER-H')}</h1>
<section class="one card">
${w('P-EH-1', { tag: 'p', cls: 'said', slab: true, post: (h) => h.replace(/^Call (<a[^>]*>911<\/a>) now\./, '<strong>Call $1 now.</strong>') })}
${sp('P-EH-2')}
</section>
<p><span class="slot">[campus resource]</span></p>
<p><a class="ghost" href="M-03.b.html">${w('P-EH-BACK')}</a></p>`, leads: ['M-03.b'] }),

  'M-09.a': () => ({ title: txt('B-STR-404'), desc: 'A path that does not exist. The sentence points to the numbers, and the standing line holds them first.',
    main: `<h1>${w('B-STR-404')}</h1>
<section class="one card">${sp('P-STR-BODY', { cls: 'said' })}
<p><a class="waylink" href="M-03.b.html">${w('B-STR-LINK')}<span class="go" aria-hidden="true">→</span></a></p></section>`, leads: ['M-03.b'] }),
  'M-09.b': () => ({ title: txt('B-STR-500'), desc: 'A page that failed to render. The body sentence is shown as it stands, and it is untrue here.',
    main: `<h1>${w('B-STR-500')}</h1>
<section class="one card">${sp('P-STR-BODY', { cls: 'said' })}
${r('V-08')}
<p><a class="waylink" href="M-03.b.html">${w('B-STR-LINK')}<span class="go" aria-hidden="true">→</span></a></p></section>`, leads: ['M-03.b'] }),
  'M-09.c': () => ({ title: txt('B-STR-404') + ' — a malformed notice link', desc: 'A malformed notice link lands here on purpose, so that a frightened person gets the numbers.',
    main: `<h1>${w('B-STR-404')}</h1>
<section class="one card">${sp('P-STR-BODY', { cls: 'said' })}
<p><a class="waylink" href="M-03.b.html">${w('B-STR-LINK')}<span class="go" aria-hidden="true">→</span></a></p></section>`, leads: ['M-03.b'] }),
}

// M-10: the machine's own answers, given a page (R-46)
const machine = (h, desc) => () => ({ kind: 'api', title: h, desc,
  main: `<h1>${nw(h)}</h1>
<section class="one card"><p><a class="waylink" href="M-03.b.html">${w('B-STR-LINK')}<span class="go" aria-hidden="true">→</span></a></p></section>
${r('R-46')}`, leads: ['M-03.b'] })
WEB['M-10.a'] = machine('Nothing is at this address', 'In place of the framework\'s "Not Found": the standing line, a heading, the way to report.')
WEB['M-10.b'] = machine('This address cannot take that request', 'In place of "Method Not Allowed": the standing line, a heading, the way to report.')
WEB['M-10.c'] = machine('This page cannot be shown right now', 'In place of "Internal Server Error", which the notice, the question and the opt-out answer today.')
WEB['M-10.d'] = machine('This link cannot be read', 'In place of a validation list ending "Invalid input." for a malformed notice link.')
