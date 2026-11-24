// M-24 to M-28: her own door, her record, the standing question, her
// language, and the route to a named human.
import { w, sp, dp, his, nw, esc, txt, MARK, slot, CAST, WORDS } from './lib.mjs'
import { r } from './frame.mjs'
import { restOpen, restClose, fold, msg, contestSaid, receiptMain, reportForm } from './parts.mjs'

const T = (id) => txt(id)
const doorPage = (o) => () => ({ kind: 'api', title: o.title, desc: o.desc, main: o.main, leads: o.leads || [] })
const way = () => `<p><a class="waylink" href="M-03.b.html">${w('B-STR-LINK')}<span class="go" aria-hidden="true">→</span></a></p>`
const HANDLE = 'loop-wren@example.edu'

function codeForm(o = {}) {
  const err = o.err ? `<div class="err" id="code-err">${his('H-14')}</div>` : ''
  return `<form method="get" action="M-24.f.html">
<label class="label" for="code">${w('S-325-07')}</label>
${err}
<input class="field code" id="code" type="text" autocomplete="one-time-code" inputmode="numeric" required${o.err ? ` value="482193" aria-invalid="true" aria-describedby="code-err"` : ''} autofocus>
<label class="label fieldgap" for="handle">${w('S-325-03')}</label>
<input class="field" id="handle" type="text" autocomplete="username" spellcheck="false" required value="${HANDLE}">
${r('R-40-row6')}${r('V-24')}
<div class="act"><button class="fill" type="submit">${w('S-325-08')}</button></div>
</form>`
}

export const DOOR = {
  'M-24.a': doorPage({ title: T('S-325-01'), desc: 'Asking for a code. One field, one act. Nothing differs whether her contact is on file or not.',
    main: `<h1>${w('S-325-01')}</h1>
<section class="one card">
${sp('S-325-02', { cls: 'lead' })}
<form method="get" action="M-24.b.html">
<label class="label" for="handle">${w('S-325-03')}</label>
<input class="field" id="handle" type="text" autocomplete="username" spellcheck="false" required>
<div class="act"><button class="fill" type="submit">${w('S-325-04')}</button></div>
</form>
</section>`, leads: ['M-24.b', 'M-24.c'] }),
  'M-24.b': doorPage({ title: T('S-325-05'), desc: 'After asking, whether or not the contact is on file: one page. The code field first; her contact kept as she typed it.',
    main: `<h1>${w('S-325-05')}</h1>
<section class="one card">
${sp('S-325-06', { cls: 'lead' })}
${codeForm()}
</section>`, leads: ['M-24.f', 'M-24.d', 'M-24.g'] }),
  'M-24.c': doorPage({ title: 'The message that carries the code', desc: 'The message she receives: his seated subject and body. The ten minutes are said in it.',
    main: `<h1>${nw('The message that carries the code')}</h1>
${msg('Text message or email', `<p><strong>${w('S-325-09')}</strong></p>${w('S-325-10', { tag: 'p' })}`)}`, leads: ['M-24.b'] }),
  'M-24.d': doorPage({ title: T('S-325-05') + ' — the code was not accepted', desc: 'The code is wrong or has expired. His placeholder stands at the field. What she typed is kept, and a new code is one press away.',
    main: `<h1>${w('S-325-05')}</h1>
<section class="one card">
${sp('S-325-06', { cls: 'lead' })}
${codeForm({ err: true })}
${r('R-40-sent')}
</section>
${restOpen()}
<form method="get" action="M-24.b.html"><button class="quiet" type="submit">${w('S-325-04')}</button></form>
${r('V-14')}
${restClose}`, leads: ['M-24.b', 'M-24.e'] }),
  'M-24.e': doorPage({ title: 'Too many tries', desc: 'Too many codes were tried: his placeholder. The safety line and the way to report stay, and neither waits.',
    main: `<h1>${w('S-325-01')}</h1>
<section class="one card">
${his('H-15')}
${way()}
</section>
${r('R-40-sent')}`, leads: ['M-03.b'] }),
  'M-24.f': doorPage({ title: T('S-325-11'), desc: 'Signed in. The one thing is the way to her record; signing out is beneath it.',
    main: `<section class="one card arrive" role="status" tabindex="-1" autofocus aria-labelledby="in-h">
<h1 id="in-h">${w('S-325-11')}</h1>
${sp('S-325-12', { cls: 'said' })}
<p><a class="waylink" href="M-25.a.html">${w('S-325-15')}<span class="go" aria-hidden="true">→</span></a></p>
</section>
${restOpen()}
<form method="get" action="M-24.h.html"><button class="quiet" type="submit">${w('S-325-16')}</button></form>
${restClose}`, leads: ['M-25.a', 'M-24.h'] }),
  'M-24.g': doorPage({ title: T('S-325-13'), desc: 'One more step is needed, and that step is not open yet. His row 14, whole; the emergency number dials.',
    main: `<h1>${w('S-325-13')}</h1>
<section class="one card">${sp('S-325-14', { cls: 'said' })}</section>
${r('R-40-step')}`, leads: [] }),
  'M-24.h': doorPage({ title: T('S-325-21'), desc: 'Signed out. His two rows; nothing else.',
    main: `<section class="one card arrive" role="status" tabindex="-1" autofocus aria-labelledby="out-h">
<h1 id="out-h">${w('S-325-21')}</h1>
${sp('S-325-22', { cls: 'said' })}
</section>`, leads: ['M-24.a'] }),
  'M-24.i': doorPage({ title: 'Your sign-in ended', desc: 'Her sign-in ended while she was doing something: his placeholder. Reporting never needs signing in.',
    main: `<h1 class="his-h">${his('H-16', { tag: 'span' })}</h1>
<section class="one card">
<p><a class="waylink" href="M-24.a.html">${w('S-325-01')}<span class="go" aria-hidden="true">→</span></a></p>
${way()}
</section>
${r('R-40-sent')}${r('V-15')}`, leads: ['M-24.a', 'M-03.b'] }),
}

// ── her record ──────────────────────────────────────────────────────────
const NSLOTS = { place: esc(CAST.noticePlace), instruction: slot("a named human's typed line, or nothing") + ' ' }
const noticeEntry = (open) => `<li class="entry">${fold(`<span class="sumtext">${w('S-325-19')} <span class="sumplace">${esc(CAST.noticePlace)}</span></span>`,
  `<div class="well">${w('S-NT-ordinary.urgent', { tag: 'p', slots: NSLOTS })}</div>
${his('H-20', { cls: 'fieldgap' })}`, { open })}</li>`
const needEntry = () => `<li class="entry">${fold(`<span class="sumtext">${w('S-325-20')} <span class="sumplace">${esc('Aspen Hall')}</span></span>`,
  `<p>${slot('the need, as the record holds it: its fields are not established')}</p>`)}</li>`
const reportEntry = (open) => `<li class="entry">${fold(`<span class="sumtext">${his('H-17', { tag: 'span', cls: 'insum' })} <span class="sumplace">${esc(CAST.place)}</span></span>`,
  `${sp('S-ST-routed')}`, { open })}</li>`
const signOut = () => `${restOpen()}
<form method="get" action="M-24.h.html"><button class="quiet" type="submit">${w('S-325-16')}</button></form>
${restClose}`
function record(o = {}) {
  const entries = o.entries === undefined ? [noticeEntry(o.openNotice), needEntry()] : o.entries
  return `<h1>${w('S-325-17')}</h1>
${o.before || ''}
<section class="one card">
${entries.length ? `<ul class="entries">\n${entries.join('\n')}\n</ul>` : ''}
${o.empty ? his('H-18') : ''}
${o.withheld === false ? '' : `<p class="note">${w('S-325-18')}</p>`}
${o.cardExtra || ''}
${o.notes || ''}
</section>
${signOut()}`
}
const rec = (o, desc, leads = []) => doorPage({ title: T('S-325-17') + (o.t ? ' — ' + o.t : ''), desc, main: record(o), leads })
DOOR['M-25.a'] = rec({ notes: r('V-16') + r('R-41') }, 'A record with entries: each a fold whose summary is its seated kind and its place. What is withheld says so.', ['M-25.c'])
DOOR['M-25.b'] = rec({ t: 'a report', entries: [reportEntry(true), (() => noticeEntry(false))()], notes: r('R-41') }, 'A report she made, as an entry: no label is seated; his placeholder. Its status reads as her receipt page does.')
DOOR['M-25.c'] = rec({ t: 'a notice', openNotice: true, notes: r('R-41') }, 'A notice sent to her, opened: the words she was sent, and his placeholder for how far it got.')
DOOR['M-25.d'] = rec({ t: 'nothing to show', entries: [], empty: true, withheld: false, notes: r('R-41') }, 'Nothing to show: his placeholder, and no filler.')
DOOR['M-25.e'] = rec({ t: 'something withheld', cardExtra: his('H-21'), notes: r('R-41') }, 'Something withheld: for a further check, his seated row 18; for another person\'s data, his placeholder.')
DOOR['M-25.f'] = rec({ t: 'each look recorded', before: his('H-19'), notes: r('R-41') }, 'Each look at her record is itself recorded: his placeholder, if he wants one.')
DOOR['M-25.g'] = doorPage({ title: T('S-325-17') + ' — a question waiting', desc: 'The follow-up question waiting at her door. It is the one thing: the act comes first, her entries beneath.',
  main: `<h1>${w('S-325-17')}</h1>
<section class="one card">
${w('S-RB-LEAD', { tag: 'p', cls: 'lead' })}
<form method="get" action="M-20.b.html">
<fieldset class="answers">
<legend><h2 class="said">${w('S-RB-Q-access.entrance')}</h2></legend>
<button class="answer" type="submit" formaction="M-20.b.html">${w('S-RB-A-YES')}</button>
<button class="answer" type="submit" formaction="M-20.c.html">${w('S-RB-A-NO')}</button>
<button class="answer" type="submit" formaction="M-20.e.html">${w('S-RB-A-UNSURE')}</button>
</fieldset>
</form>
</section>
<section class="card one" aria-labelledby="rest-entries">
<h2 id="rest-entries">${nw('Everything else in your record')}</h2>
<ul class="entries">
${noticeEntry(false)}
${needEntry()}
</ul>
<p class="note">${w('S-325-18')}</p>
</section>
${signOut()}`, leads: ['M-20.b', 'M-20.c', 'M-20.e'] })
DOOR['M-25.h'] = rec({ t: 'what you said was wrong', entries: [
  `<li class="entry"><p class="csaid">${contestSaid({ k: 'held' })}</p></li>`,
  `<li class="entry"><p class="csaid">${contestSaid({ k: 'answered', out: 'should_have_been' })}</p></li>`,
  noticeEntry(false)], notes: r('R-42-reply') }, 'Her contests and the answer to her standing question, as entries, each with its own state.')

// ── the standing question (#631: drawn as recommended) ──────────────────
DOOR['M-26.a'] = () => ({ title: 'Report a campus issue — the standing question', desc: 'The report page carries one plain link to the standing question, beneath the form. Its words are his.',
  main: `<h1>${w('B-RP-TITLE')}</h1>
${w('P-RP-ID', { tag: 'p', cls: 'who' })}
${reportForm()}
${restOpen()}
<p><a class="quiet" href="M-24.a.html">${his('H-22', { tag: 'span', cls: 'inlinehis' })}</a></p>
${r('R-42')}
${restClose}`, leads: ['M-24.a', 'M-26.b'] })
DOOR['M-26.b'] = doorPage({ title: 'The standing question', desc: 'At her own door, signed in: the question\'s form. Every word of it is his; the fields are drawn with their limits.',
  main: `<h1 class="his-h">${his('H-23', { tag: 'span', id: 'sq-h' })}</h1>
<section class="one card">
<form method="get" action="M-26.c.html">
<label class="label" for="sq-what">${nw('[field: what happened]', { cls: 'slot' })}</label>
<textarea class="field" id="sq-what" required maxlength="20000" rows="4"></textarea>
<label class="label fieldgap" for="sq-where">${nw('[field: where]', { cls: 'slot' })}</label>
<input class="field" id="sq-where" type="text" maxlength="500">
<label class="label fieldgap" for="sq-when">${nw('[field: when]', { cls: 'slot' })}</label>
<input class="field" id="sq-when" type="text" maxlength="200">
<div class="act"><button class="fill" type="submit">${nw('[the button]')}</button></div>
</form>
${r('R-42')}
</section>`, leads: ['M-26.c', 'M-26.d', 'M-26.e', 'M-26.f'] })
DOOR['M-26.c'] = doorPage({ title: 'The standing question — ' + T('D-AP-HELD'), desc: 'Taken. The product\'s reply is the contest\'s sentence, which she did not say. The link to its page has no words yet.',
  main: `<section class="one card arrive" role="status" tabindex="-1" autofocus aria-labelledby="sq-done">
<div class="dfh"><h1 class="said" id="sq-done">${w('D-AP-HELD')}</h1> ${MARK}</div>
<p><a class="waylink" href="M-16.a.html">${nw("[the link to her question's own page]", { cls: 'slot' })}<span class="go" aria-hidden="true">→</span></a></p>
${r('R-42-reply')}${r('V-17')}
</section>`, leads: ['M-16.a'] })
DOOR['M-26.d'] = doorPage({ title: 'The standing question — asked again', desc: 'Asked again inside 24 hours while the first is open. It folds into the first; her words are not kept; no new link.',
  main: `<section class="one card arrive" role="status" tabindex="-1" autofocus aria-labelledby="sq-again">
<div class="dfh"><h1 class="said" id="sq-again">${w('D-AP-HELD')}</h1> ${MARK}</div>
${his('H-05')}
${r('R-26')}
</section>`, leads: [] })
DOOR['M-26.e'] = doorPage({ title: 'The standing question — waiting in line', desc: 'Her question waits in line and she is given no way back to its answer: his placeholder.',
  main: `<section class="one card arrive" role="status" tabindex="-1" autofocus>
<h1 class="his-h">${his('H-24', { tag: 'span' })}</h1>
${r('R-42')}
</section>`, leads: [] })
DOOR['M-26.f'] = () => ({ kind: 'api', title: txt('D-DF-HEADING'), desc: 'Her question named an emergency: the emergency answer, numbers first.',
  main: `<div class="dfh"><h1 tabindex="-1" autofocus>${w('D-DF-HEADING')}</h1> ${MARK}</div>
<section class="one card">
${dp('D-DF-1', { cls: 'said' })}
${dp('D-DF-2', { cls: 'said', slab: true })}
</section>
${dp('D-DF-RECEIVED')}
${r('V-22')}`, leads: [] })
DOOR['M-26.g'] = doorPage({ title: txt('B-RC-TITLE') + ' — Answered: ' + txt('D-AP-OUT-should_have_been') + '.', desc: 'Answered: her question\'s own page, as M-16.d, or the same words as an entry of her record.',
  main: `<h1>${w('B-RC-TITLE')}</h1>
<section class="one card"><p class="said">${contestSaid({ k: 'answered', out: 'should_have_been' })}</p></section>
<p class="note">${w('D-12A')} ${MARK}</p>`, leads: ['M-25.h'] })

// ── her language and its direction (M-27) ───────────────────────────────
const ACC = { a: 'å', b: 'ƀ', c: 'ç', d: 'ð', e: 'é', f: 'ƒ', g: 'ĝ', h: 'ĥ', i: 'î', j: 'ĵ', k: 'ķ', l: 'ļ', m: 'ɱ', n: 'ñ', o: 'ö', p: 'þ', r: 'ŕ', s: 'š', t: 'ţ', u: 'û', w: 'ŵ', y: 'ý', z: 'ž', A: 'Å', C: 'Ç', D: 'Ð', E: 'É', I: 'Î', O: 'Ö', R: 'Ŕ', S: 'Š', T: 'Ţ', U: 'Û', W: 'Ŵ', Y: 'Ý' }
export function pseudo(s) {
  const marked = [...s].map((ch) => ACC[ch] || ch).join('')
  const pad = Math.ceil(s.length * 0.4)
  let filler = ''
  for (let i = 0; filler.length < pad; i++) filler += (i % 2 ? ' ' : '·')
  return `[${marked} ${filler.trim()}]`
}
const ps = (id, cls = '') => `<p${cls ? ` class="${cls}"` : ''}>${esc(pseudo(txt(id)))}</p>`
const psm = (id, cls = '') => `<p${cls ? ` class="${cls}"` : ''}>${esc(pseudo(txt(id)))} ${MARK}</p>`
DOOR['M-27.a'] = () => ({ kind: 'api', lang: 'en-XA', title: pseudo(txt('B-RC-TITLE')), desc: 'Pseudo-localised: every sentence marked and padded by 40 per cent, never translated. Nothing clips at 320.',
  hdrNotes: [r('V-18')],
  main: `<h1>${esc(pseudo(txt('B-RC-TITLE')))}</h1>
<section class="one card">
${ps('S-ST-routed', 'said')}
${psm('D-11')}
</section>
${psm('D-12', 'note')}
<section class="actfold"><details class="fold"><summary><span id="ct-label">${esc(pseudo(txt('D-CT-LABEL')))}</span> ${MARK}</summary>
<div class="inner"><form method="get" action="M-13.b.html"><textarea class="field" id="contest-why" required rows="4" aria-labelledby="ct-label"></textarea>
<div class="act"><button class="fill" type="submit">${esc(pseudo(txt('D-CT-BUTTON')))}</button> ${MARK}</div></form></div></details></section>
${r('R-45')}`, leads: [] })
DOOR['M-27.b'] = () => { const p = receiptMain({ key: 'routed', tsuffix: 'in English' }); return { kind: 'api', title: p.title, desc: 'English, because no reviewed version exists in her language: his placeholder says so, first in the page.',
  main: `${his('H-25')}\n${r('R-45')}\n${p.main}`, leads: [] } }
DOOR['M-27.c'] = () => ({ kind: 'api', title: txt('D-DF-HEADING') + ' — two languages', desc: 'The emergency answer in two languages: the numbers before both; each block carries its own lang.',
  main: `<div class="dfh"><h1 tabindex="-1" autofocus>${w('D-DF-HEADING')}</h1> ${MARK}</div>
<section class="one card">
${dp('D-DF-2', { cls: 'said', slab: true })}
</section>
<section lang="en" class="langblock" aria-labelledby="l-en"><p class="kick" id="l-en">${nw('English')}</p>${his('H-26')}</section>
<section lang="es" class="langblock" aria-labelledby="l-es"><p class="kick" id="l-es">Español</p><div lang="en">${his('H-26')}</div></section>
${r('R-45')}`, leads: [] })
DOOR['M-27.d'] = () => { const p = receiptMain({ key: 'routed', tsuffix: 'right to left' }); return { kind: 'api', dir: 'rtl', title: p.title, desc: 'Right to left: the same page mirrored by one attribute on its root. Numbers and links stay left to right.',
  hdrNotes: [r('R-45')], main: p.main, leads: [] } }

// ── the route to a named human (M-28) ───────────────────────────────────
DOOR['M-28.a'] = () => { const p = receiptMain({ key: 'routed', tsuffix: 'the route to ask' }); return { kind: 'api', title: p.title, desc: 'The route to ask, on every member page: last, in the same place, never before the standing line.',
  main: p.main + r('R-43'), leads: ['M-28.b'] } }
DOOR['M-28.b'] = () => ({ kind: 'api', noRoute: true, title: 'Ask a named human', desc: 'Where the route leads, and where this round stops: the request and its answer belong to #528.',
  main: `<h1 class="his-h">${his('H-29', { tag: 'span' })}</h1>
<section class="one card">${r('R-43-b')}${way()}</section>`, leads: ['M-03.b'] })

// M-22.b: the web reporter's question waiting at her own door (as M-25.g)
DOOR['M-22.b'] = () => ({ ...DOOR['M-25.g'](), desc: 'The question waiting at her own door: an entry of her record, with the ride-back page\'s seated words, first.' })
