// frames-correct.mjs — OA-10 (the drawn correction fold, a reference ceremony) and OA-11 (the apology's clock).
import { W, H, M, DRAFT, D16, REG, NW, SEAT, esc, back, brief, doors, hold, input, select, refused, result, SERVER401, signin, NEEDS } from './parts.mjs'
import { fold } from './frames-oa.mjs'

const F = []
const add = (id, desc, o) => F.push({ id, desc, ...o })
const N = SEAT.name
const REASON = 'The notice of 01:12 sent people to the north entrance of Aspen Hall while that door was locked; it should have named the west door.'
const REFS = 'loop-wren\nloop-okafor'

const crRow = `<div class="esckick">${M('notice_active')} · ${M('urgent')}</div><h2 class="escwho" id="h-row">C-2196 · notice N-3290 · Aspen Hall entrances</h2>
<div class="well draftwell">“Aspen Hall is open tonight by the north entrance only. — Meridian Ridge Facilities”</div>
<p class="escmeta">sent ${M('01:13')} · ${M('38 in the bound audience')}</p>`

/** the drawn fold: summary S-06, S-07 inside the R-11 mark, S-08 as the visible label (R-12), the drawn
 *  `.quiet` S-09 — which in this reading opens the hold rather than committing (R-10). */
function crInner(st = {}) {
  if (st.seat === 'out') return `${REG('R-11', 'the drawn sentence is shown where it is drawn and not edited; the act sends to the people a human names, not the same audience', W('S-07', undefined, 'p'))}<p class="unsigned">Asking is free; acting signs your name. Sign in to issue a correction.</p>`
  const refs = st.refs != null ? st.refs : ''
  const named = refs.trim().length > 0
  const ready = !!st.reason
  const missing = ready ? '' : 'what changed'
  const shown = st.open || ready
  const holdHtml = hold({ id: 'cr', label: H('H-52'), small: H('H-52', N), b: H('H-50'), wmeta: 'stages correction.issued · not sealed until the next beat folds it', armed: ready && !st.locked, missing, next: 'OA-10--sending.html', holding: st.holding, locked: st.locked, note: st.note })
  return `${REG('R-11', 'the drawn sentence is shown where it is drawn and not edited; the act sends to the people a human names, and nothing through a live STOP', W('S-07', undefined, 'p'))}
<div class="escact" data-act data-state="${st.locked ? 'locked' : 'open'}">
${REG('R-10', 'which sealed event this corrects is chosen from this card’s ledger; no chooser is drawn', select({ id: 'cr-e', label: `The event it corrects · ${M('corrects_event_id')}`, need: 'the event it corrects', value: 'e-a1f3', preview: false, echo: false, locked: st.locked, options: [{ v: 'e-a1f3', t: 'e-a1f3 · Notice signed · 01:12' }, { v: 'e-a1f9', t: 'e-a1f9 · notice.dispatched · 01:13' }, { v: 'e-a1e0', t: 'e-a1e0 · Case opened · 00:58' }] }))}
${select({ id: 'cr-n', label: `The notice · ${M('corrects_notice_id')}`, need: 'the notice', value: 'N-3290', preview: false, echo: false, locked: st.locked, options: [{ v: 'N-3290', t: 'N-3290' }] })}
${REG('R-12', 'his drawn placeholder, made the visible label', input({ id: 'cr-r', label: W('S-08'), said: true, need: 'what changed', value: st.reason || '', locked: st.locked }))}
${input({ id: 'cr-h', label: H('H-49'), need: 'member refs, one per line', value: refs, optional: true, area: true, shape: '^[!-~]{1,64}$', locked: st.locked })}
<p class="termsmeta">member refs · one per line · 1 to 64 printable characters, no space · checked before the hold arms · typed by a human, never proposed</p>
<p class="escmeta" aria-live="polite">${named ? `${M('harm_correction: true')} · ${refs.trim().split('\n').length} named · an apology will be owed` : `${M('harm_correction: false')} · nobody named · a routine correction, no apology follows`}</p>
${REG('R-10', 'the drawn commit is a quiet button and the decided commit is the hold; read here as: the quiet button opens the hold, and the hold commits', `<p><button type="button" class="quiet" data-reveal="cr-ceremony"${shown ? ' disabled' : ''}>${W('S-09')}</button></p><div id="cr-ceremony"${shown ? '' : ' hidden'}>${holdHtml}</div>`)}
${st.after || ''}</div>`
}
const crFocus = (inner, { open = true, seat } = {}) => back + brief(NEEDS.correct, 'C-2196 · N-3290 · composed from the card’s ledger and notices · a claim until you act')
  + `<div class="card esccard"><div class="escwhat" id="count" tabindex="-1">card C-2196 · the grave acts, lowest</div><div class="esc">${crRow}</div>${fold(W('S-06'), inner, open)}${DRAFT}</div>` + doors()
add('OA-10/folded-shut', 'The fold is closed, lower than everything else in the room.', { html: crFocus(crInner(), { open: false }) })
add('OA-10/noseat', 'The fold opens to the no-seat sentence.', { seat: 'out', html: crFocus(crInner({ seat: 'out' })) + signin('OA-10--rest.html') })
add('OA-10/rest', 'Opened: the event chosen from this card’s ledger; his drawn words as the label; nobody named yet.', { html: crFocus(crInner()) })
add('OA-10/harmed-named', 'Two refs typed, each checked for shape: an apology will be owed.', { html: crFocus(crInner({ refs: REFS })) })
add('OA-10/nobody-harmed', 'No ref typed: a routine correction; no apology follows; the frame says which.', { html: crFocus(crInner({ refs: '' , open: true })) })
add('OA-10/ready', 'Before the act: beside the original, never over it; under this seat’s name; that name will stand as the apology’s approver.', { html: crFocus(crInner({ refs: REFS, reason: REASON })) })
add('OA-10/holding', 'Space is held; the ring fills.', { html: crFocus(crInner({ refs: REFS, reason: REASON, holding: true })) })
add('OA-10/released-early', 'Released early: nothing sent; the words remain.', { html: crFocus(crInner({ refs: REFS, reason: REASON })) })
add('OA-10/sending', 'Sent; no answer; the fields locked.', { focusAfter: 'cr-m', html: crFocus(crInner({ refs: REFS, reason: REASON, locked: true })) })
add('OA-10/done-staged', '{staged: true}: not sealed; the ledger does not show it until the beat folds it.', {
  focusAfter: 'result',
  html: crFocus(`${result(`Staged: ${M('staged true')} · ${M('harm_correction true')} · ${M('issued_by dean-rivera')}.`)}<p class="escmeta">${H('H-51')}</p><p class="termsmeta">ledger headline once folded · ${W('S-39')}</p>
<p><button type="button" class="quiet" data-go="OA-10--second.html">Stage another correction</button></p>`),
})
add('OA-10/refused-list', 'A ref of the wrong shape reached the server: the fallback class.', { focusAfter: 'result', html: crFocus(crInner({ refs: REFS, reason: REASON, after: refused('the correction was refused (422)') })) })
add('OA-10/flat-miss', 'A 404: the server’s flat miss, shown whole.', { focusAfter: 'result', html: crFocus(crInner({ refs: REFS, reason: REASON, after: refused('no sealed correction is readable for that id on that card from this seat — it may not exist, may belong to another campus, may not be a correction, or may still be staged and unfolded. This refusal does not say which, deliberately.') })) })
add('OA-10/session-ended', 'A 401: the typed refs and reason kept; the sign-in offered.', { seat: 'out', focusAfter: 'result', html: crFocus(crInner({ refs: REFS, reason: REASON, locked: true, note: 'Not sent. Your words are kept here.', after: refused(esc(SERVER401)) })) + signin('SE-1--signed-in-again.html') })
add('OA-10/outcome-unknown', 'No reply: not said done, not said failed; the ledger and holds are read again before any second press.', {
  focusAfter: 'result',
  html: crFocus(crInner({ refs: REFS, reason: REASON, locked: true, note: 'No reply came. The fields stay as you left them.', after: refused('<b>No reply came, so this screen does not know whether the correction was staged.</b> A staged correction is not in the ledger until it is folded, so this screen reads the card’s holds again before it offers the act a second time.') + '<p><button type="button" class="quiet" data-go="OA-10--done-staged.html">Read the card’s holds again</button></p>' })),
})
add('OA-10/second', 'A second press after staging: made deliberate — the fields must be opened again on purpose, and the re-read is shown first.', {
  focusAfter: 'result',
  html: crFocus(`${result(`The re-read: one correction is staged on this card by ${M('dean-rivera')}, not yet folded. A second correction is a new act: open the fields again only if you mean another one.`)}${fold('▸ Stage a second, separate correction', crInner({ refs: '', open: false }), false)}`),
})

// ── OA-11 · authorize the apology and set its clock ────────────────────────
const holdsRow = (st = 'folded') => `<div class="esckick">${M('correction_holds')}</div><h2 class="escwho" id="h-row">correction ${M('e-a20c')} · notice ${M('N-3290')}</h2>
<p class="escmeta">${M('reason confession_owed')} · ${M('people 2')} — named on the correction · named by ${M('ops-lead')} · ${M(st)}</p>`
const which = REG('R-15', 'which of his three seated lines this reason calls for is for the landing to read from ruling 267; it is not assigned here',
  `<ul>${['S-60', 'S-61', 'S-62'].map((k) => `<li class="escmeta">${W(k)}</li>`).join('')}</ul>`)
function apAct(st = {}) {
  const missing = st.expiry ? '' : 'an end time'
  return actBox(`<p class="escmeta">${H('H-53')}</p>
${input({ id: 'cf-x', label: `${H('H-54')} · campus time, UTC−05:00`, need: 'an end time', type: 'datetime-local', value: st.expiry || '', invalid: st.invalid ? 'result' : null })}
<p class="termsmeta">${M('expiry')} · required · no default</p>
${REG('R-26', 'two names: the approver is the human who named the harm; this seat sets only how long it stands', `<p class="escmeta">${H('H-55')}</p><p class="escmeta">approver ${M('ops-lead')} · clock set by ${M('dean-rivera')}</p>`)}
${REG('R-16', 'the apology’s words are created by this act; no read serves them before it', '<p class="termsmeta">the apology’s words · not readable before the act — the notice is created by it</p>')}
${hold({ id: 'cf', label: H('H-53'), small: `clock set by ${N} · approved by ops-lead · sealed`, b: H('H-56'), wmeta: 'approved is not sent · a harm correction never transmits through a live STOP', armed: !missing, missing, next: 'OA-11--done.html' })}${st.after || ''}`)
}
function actBox(inner) { return `<div class="escact" data-act data-state="open">${inner}</div>` }
const cfFocus = (row, act = '') => back + brief(NEEDS.correct, 'C-2196 · a folded correction waits for its apology · composed from the card’s holds read · a claim until you act')
  + `<div class="card esccard"><div class="escwhat" id="count" tabindex="-1">card C-2196 · the holds</div><div class="esc">${row}${act}</div>${DRAFT}</div>` + doors()
add('OA-11/absent', 'No correction with harmed people on this card: nothing here.', { inherits: 'OA-10', html: back + brief(NEEDS.correct, 'C-2196 · no correction holds') + `<div class="card esccard"><p class="termsmeta">${M('correction_holds')} · none on this card</p></div>` + doors() })
add('OA-11/waiting-fold', 'Staged, not yet folded: the apology cannot be authorized yet.', { inherits: 'OA-10', html: cfFocus(holdsRow('staged') + `<p class="escmeta">${H('H-51')}</p>`) })
add('OA-11/rest', 'Folded: his seated lines, the count with its basis, the name on the correction; no end time set.', { inherits: 'OA-10', html: cfFocus(holdsRow() + which, apAct()) })
add('OA-11/ready', 'An end time set: under whose name it goes, how many people, who under a live STOP is not sent it.', { inherits: 'OA-10', html: cfFocus(holdsRow() + which, apAct({ expiry: '2026-11-29T12:00' })) })
add('OA-11/done', 'Both names returned and a notice approved — approved is not sent.', {
  inherits: 'OA-10', focusAfter: 'result',
  html: cfFocus(holdsRow() + result(`Authorized: ${M('notice_id N-3312')} · ${M('state approved')} — ${W('S-34')} · ${M('approved_by ops-lead')} · ${M('authorized_by dean-rivera')}. The apology goes out under ${M('ops-lead')}’s name; you set its clock.`)),
})
add('OA-11/refused-already-confessed', 'This correction already has its apology.', { inherits: 'OA-10', focusAfter: 'result', html: cfFocus(holdsRow(), apAct({ expiry: '2026-11-29T12:00', after: refused('<b>Not authorized.</b> This correction already has its apology.') })) })
add('OA-11/refused-freeze', 'Sends are frozen on this campus.', { inherits: 'OA-10', focusAfter: 'result', html: cfFocus(holdsRow(), apAct({ expiry: '2026-11-29T12:00', after: refused('<b>Not authorized.</b> Sends are frozen on this campus, so the apology cannot be authorized until the freeze is lifted.') })) })
add('OA-11/refused-card-closed', 'The server names a route path; the screen says plainly the case must be reopened first, and leads there.', { inherits: 'OA-10', focusAfter: 'result', html: cfFocus(holdsRow(), apAct({ expiry: '2026-11-29T12:00', after: refused('<b>Not authorized.</b> The case is closed. Reopen it for correction first; then the apology can be authorized.') + '<a class="quiet" href="OA-9--rest.html">Open the reopen act</a>' })) })
add('OA-11/refused-expiry-past', 'The end time has passed: said plainly, beside the field.', { inherits: 'OA-10', focusAfter: 'result', html: cfFocus(holdsRow(), apAct({ expiry: '2026-11-21T12:00', invalid: true, after: refused('<b>Not authorized.</b> The end time you set has already passed. An apology’s end time is a promise about the future: set a later one.') })) })

export default F
