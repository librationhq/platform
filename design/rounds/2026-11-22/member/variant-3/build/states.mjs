// Every state of the brief's inventory (part 2), in its order. Each is one standalone page.
import { W, P, H, R, V, N, mark, esc, slot, CAST, HER_WORDS, HER_DANGER_WORDS, HER_CONTEST, WORDS, text } from './lib.mjs'
import { rpHead, guidance, reportForm, standingLink, wayBack, herWordsEntry, rpContestForm, entry, account,
  receiptBody, receiptForm, contestEntry, notHere, answerBlock, toReport, message } from './parts.mjs'

const S = []
// entries under a section that has its own h2 take h3
const sub = (html) => html.replace(/<(\/?)h2>/g, '<$1h3>')
const def = (id, o) => S.push({ id, ...o })
const PL = { place: CAST.place }
const PLR = { place: CAST.place, 'owner role': CAST.owner }
const DHEAD = R('R-14', 'her own door\'s pages would be written by the API (member_code.py, not in the tree); they take his seated S-SAFE first')

// ── M-01 · the standing line ──────────────────────────────────────────────
const reportAtRest = (o = {}) => () => `${rpHead()}
${o.raised ? guidance() + '\n' : ''}${o.notes || ''}${reportForm({ value: o.value || '', state: o.state })}
<div id="report-status" class="result" role="status" aria-live="polite" tabindex="-1">${o.status || ''}</div>
${standingLink()}`

def('M-01.a', { family: 'web', title: 'Report a campus issue', build: 'served today (web/index.html, SafetyLine.tsx)',
  go: [['M-08.a', 'Is this an emergency? (the link in the line)'], ['M-01.c', 'the same link, opening in place']],
  main: reportAtRest({ notes: R('R-04', 'the standing line in the sealed safety voice: the warn wash and a hairline, no box, no red; today it is a bordered red box') + '\n' + R('R-05', 'each number is set on a ladder rung, in mono, and made a large target by space, never by type') + '\n' + R('R-14', 'the web pages keep their own standing sentence, first, every number a link') + '\n' + R('R-01', 'this variant holds every member page to the console\'s five laws, voices and DON\'Ts, which were drawn for the operator') + '\n' + R('R-02', 'the sealed palette in both themes, scoped to the member page, in place of the member sheet\'s blue accent') + '\n' + R('R-03', 'the theme follows the device, as the candidate\'s does; no variant picks dark or light for her') + '\n' + R('R-07', 'the two sealed stacks are declared and no font file is loaded: a capability page fetches nothing') + '\n' + R('R-10', 'the product\'s own three non-production signs stand as they are: (demo) after each number, the dev line, the page mark; no sandbox strip') + '\n' + R('R-11', 'no wordmark and no campus name; the campus is named only where a seated or present sentence carries {campus}') + '\n' + R('R-12', 'mono for the two marks, the numbers, the code and machine labels; every sentence in the human face') + '\n' }) })
def('M-01.b', { family: 'api', title: 'Report status', build: 'served today (receipt_door.py, ride_back.py)',
  headNotes: R('R-14', 'the pages the API writes keep his seated S-SAFE first; 911 and "campus safety" are made links (the words unchanged), so both dial'),
  go: [['M-11.d', 'the same page, as her receipt shows it']],
  main: () => receiptBody({ state: { ids: ['S-ST-routed'], slots: PLR, open: true } }) })
def('M-01.c', { family: 'web', title: 'Report a campus issue — opening emergency guidance', build: 'served today (SafetyLine.tsx:39)',
  help: W('P-HELP-OPENING'), go: [['M-08.a', 'the guidance, opened'], ['M-01.d', 'it did not open in place']],
  main: reportAtRest({ value: HER_WORDS }) })
def('M-01.d', { family: 'web', title: 'Report a campus issue — emergency guidance did not open here', build: 'served today (SafetyLine.tsx:40)',
  help: W('P-HELP-UNCONFIRMED'), go: [['M-08.a', 'open it as a page']], main: reportAtRest({ value: HER_WORDS }) })
def('M-01.e', { family: 'web', title: 'Report a campus issue', noScript: true, build: 'served today (web/index.html:9-17)',
  what: 'This page is served with no script: the link is an ordinary link and both numbers dial.',
  go: [['M-08.a', 'the emergency page, as an ordinary link']], main: reportAtRest() })

// ── M-02 · the page before any script ────────────────────────────────────
// one mark stands for both sentences today (web/index.html:35), so both stand in one block with it
function fallbackPage() {
  return `<section class="band" aria-labelledby="fb-h">
  ${W('P-DANGER-H', {}, { tag: 'h1', attrs: 'id="fb-h"' })}
  <div class="fbpair">${W('D-FB-1', {}, { cls: 'para' })} ${W('D-FB-2', {}, { cls: 'para' })} <small class="mark">${esc(WORDS['MARK-SENTENCE'].text)}</small></div>
</section>`
}
def('M-02.a', { family: 'web', title: 'If someone may be in danger', noScript: true, build: 'served today (web/index.html:19-36)',
  go: [['M-03.a', 'the report form, once its script loads']],
  main: () => fallbackPage() })
def('M-02.b', { family: 'web', title: 'Something went wrong here', noScript: true, build: 'served today as the header alone; a server-written page is the upgrade (web/index.html:21-22)',
  go: [['M-08.a', 'the emergency page'], ['M-03.b', 'the report form']],
  main: () => `${W('B-STR-500', {}, { tag: 'h1' })}
${V('V-05', 'the product leaves only the standing line here; a page needs a name, so this variant adds the builder\'s heading of a failed page and nothing else', 'When the report page mounts and then fails at its root, the product leaves the standing header alone (web/index.html:21-22): a page with no heading and no main. This variant gives that page the builder\'s heading of a failed page (B-STR-500) and nothing else, because no words exist for it and a page needs a name. It needs a server-written fallback to exist at all.')}` })

// ── M-03 · the report page ────────────────────────────────────────────────
def('M-03.a', { family: 'web', title: 'Report a campus issue — emergency guidance raised', build: 'served today (ReportPage.tsx:74-75)',
  go: [['M-03.b', 'the posture read said "not elevated"'], ['M-03.c', 'the read failed or said "elevated"'], ['M-03.f', 'send']],
  main: reportAtRest({ raised: true }) })
def('M-03.b', { family: 'web', title: 'Report a campus issue', build: 'served today',
  go: [['M-03.f', 'send'], ['M-26.a', 'the standing question\'s link'], ['M-08.a', 'Is this an emergency?']], main: reportAtRest() })
def('M-03.c', { family: 'web', title: 'Report a campus issue — emergency guidance stays raised', build: 'served today',
  go: [['M-03.f', 'send']], main: reportAtRest({ raised: true }) })
def('M-03.d', { family: 'web', title: 'Report a campus issue — the form', build: 'served today; the empty-field words are new (R-16)',
  go: [['M-03.f', 'send'], ['M-03.e', 'the limit reached'], ['M-03.j', 'words refused']],
  what: 'The send button is never disabled: pressed with no words, the page says so in words tied to the field (with script), or the browser does (without).',
  main: reportAtRest({ notes: R('R-06', 'her report is a plain press on the act\'s fill, with no hold and no second line: nobody is named to sign it') + '\n' + R('R-08', 'the field has a visible label above it in ink, an edge in --ink-muted (6.2:1 dark, 6.9:1 light against the page), and its error in words, in ink, never red') + '\n' + R('R-16', 'the page reports as one constant and says so; what it says about who is reporting once a report has its real author is H-28') + '\n' + H('H-28') + '\n' }) })
const longWords = (HER_WORDS + ' ').repeat(200).slice(0, 20000)
def('M-03.e', { family: 'web', title: 'Report a campus issue — the limit of 20,000 characters', build: 'served today; the limit\'s words are new',
  go: [['M-03.f', 'send']], main: reportAtRest({ value: longWords, state: 'limit' }) })
def('M-03.f', { family: 'web', title: 'Report a campus issue — sending', build: 'served today (ReportPage.tsx:269-271)',
  go: [['M-04.a', 'received'], ['M-05.a', 'received, waiting in line'], ['M-03.g', 'slow'], ['M-03.h', 'no reply confirmed it'], ['M-06.a', 'her words named danger']],
  main: reportAtRest({ value: HER_WORDS, state: 'sending', status: `<div class="state-banner unknown"><span class="lbl">${N('not yet received')}</span>${P('P-RP-PENDING')}</div>` }) })
def('M-03.g', { family: 'web', title: 'Report a campus issue — still sending', build: 'needs a client timer: today the page waits with no bound (ReportPage.tsx:104-148)',
  go: [['M-04.a', 'received'], ['M-03.h', 'no reply confirmed it']],
  main: reportAtRest({ value: HER_WORDS, state: 'slow', status: `<div class="state-banner unknown"><span class="lbl">${N('not yet received')}</span>${P('P-RP-PENDING')}<p>${N('Still trying to send.')}</p></div>` }) })
def('M-03.h', { family: 'web', title: 'Report a campus issue — not confirmed', build: 'served today (ReportPage.tsx:280-284)',
  go: [['M-03.f', 'send again']],
  main: reportAtRest({ value: HER_WORDS, status: `<div class="state-banner unknown" tabindex="-1" data-focus-on-load><span class="lbl">${N('not confirmed')}</span>${P('D-RP-FAILED')}</div>
${V('V-06', 'sending again may make a second report, and nothing says so; that sentence would be his', 'After "We could not confirm that your report was received" the page invites her to send again, and a second send may make a second report (ReportPage.tsx:279). Nothing says so. That sentence is about what becomes of her report and is his; the variant writes none.')}` }) })
def('M-03.i', { family: 'web', title: 'Report a campus issue', build: 'served today: nothing survives a closed page',
  what: 'She closed or reloaded the page while it was sending. The page she reopens is the form at rest; whether her report was saved cannot be shown after the fact, and the sending page said so before (M-03.f).',
  go: [['M-03.f', 'what the sending page said before']], main: reportAtRest() })
def('M-03.j', { family: 'web', title: 'Report a campus issue — words refused', build: 'needs the page to tell a refused body (Invalid report input., app.py:80-81) from a lost reply',
  go: [['M-03.f', 'send the changed words']], main: reportAtRest({ value: HER_WORDS + '\u0000', state: 'refused' }) })

// ── M-04 · received ──────────────────────────────────────────────────────
const received = (o = {}) => () => `${rpHead()}
${o.raised ? guidance() + '\n' : ''}<section class="result arrive" aria-labelledby="acct-h" tabindex="-1"${o.formOpts && o.formOpts.state ? '' : ' data-focus-on-load'}>
${N('Your report', { tag: 'h2', attrs: 'id="acct-h"' })}
${sub(account([herWordsEntry('P-RP-ADMITTED'), ...(o.link === false ? [] : [wayBack()]), ...(o.extra || [])]))}
${R('R-09', '"Received. Your report is on the record." is set in ink: no seal-teal, no chip, no tick, because her page offers her no way to verify it')}
</section>
${o.form === false ? '' : rpContestForm(o.formOpts || {})}`
def('M-04.a', { family: 'web', title: 'Report a campus issue — received', build: 'served today; her words shown back and the copy control are new (V-04, R-17)',
  go: [['M-11.a', 'Your report\'s status (her link)'], ['M-07.b', 'say this is wrong'], ['M-04.d', 'she leaves without keeping it']], main: received() })
def('M-04.b', { family: 'web', title: 'Report a campus issue — received, no link', build: 'served today (app.py:844-850)',
  main: received({ link: false, form: false }) })
def('M-04.c', { family: 'web', title: 'Report a campus issue — received, guidance stays', build: 'served today (ReportPage.tsx:132-135)',
  go: [['M-11.a', 'her link']], main: received({ raised: true }) })
def('M-04.d', { family: 'web', title: 'Report a campus issue', build: 'served today; her own door (#504) is the way back once built',
  what: 'She left the received page without keeping her link. It cannot be shown again. She can make a new report; once her own door exists (M-24), her record holds her reports.',
  go: [['M-15.a', 'a link that opens nothing says "make a new report"'], ['M-24.a', 'her own door, once built']],
  main: reportAtRest({ notes: R('R-17', 'her link was shown once and is gone; no page gives it again; her own door (M-24) is the only other way back, and no link to it from here is ruled') + '\n' }) })

// ── M-05 · waiting in line ───────────────────────────────────────────────
const queued = (extra = []) => () => `${rpHead()}
<section class="result arrive" aria-labelledby="acct-h" tabindex="-1" data-focus-on-load>
${N('Your report', { tag: 'h2', attrs: 'id="acct-h"' })}
${sub(account([herWordsEntry('P-RP-QUEUED'), ...extra]))}
${R('R-18', 'the reporter whose report waits in line holds nothing: no link, no reference; issue #485 owes her one (H-27)')}
</section>`
def('M-05.a', { family: 'web', title: 'Report a campus issue — received, waiting in line', build: 'served today (ReportPage.tsx:298-305)',
  go: [['M-18.a', 'once #485 gives her a reference']], main: queued() })

def('M-05.b', { family: 'web', title: 'If someone may be in danger, call 911 now — waiting in line', build: 'served today (ReportPage.tsx:458-461)',
  what: 'Queued, and her words named danger: the emergency answer (M-06.e). Guidance does not wait for the queue.',
  go: [['M-06.e', 'the same answer']], main: () => deflect({ queued: true })() })

// ── M-06 · the emergency answer ──────────────────────────────────────────
const deflect = (o = {}) => () => {
  const entries = []
  if (o.contest) {
    entries.push(entry({ h: N('What you said'), body: `${P(o.queued ? 'P-DF-QUEUED' : 'P-DF-KEPT', { pcls: 'now' })}${o.r20 ? '\n' + R('R-20', 'reached from a contest: it says the report continues on the normal path even when her contest waits in line; the code names this as owed') : ''}` }))
  } else {
    entries.push(herWordsEntry(o.queued ? 'P-DF-QUEUED' : 'P-DF-KEPT', { words: HER_DANGER_WORDS, noVNote: true }))
  }
  if (o.link !== false && !o.queued) entries.push(wayBack('M-11.a.html'))
  let rec = ''
  if (o.rec === 'sealed') rec = entry({ h: N('This guidance'), body: `${P('P-DF-STEP')}\n    ${P('S-325-23')}` })
  if (o.rec === 'failed') rec = entry({ h: N('This guidance'), cls: 'unknown', prov: N('not confirmed'), body: `${P('S-325-24', { pcls: 'said' })}
    <form method="post" action="M-06.d.html"><button class="quiet" type="submit" data-w="S-325-25">${esc(WORDS['S-325-25'].text)}</button></form>` })
  if (o.rec === 'retrying') rec = entry({ h: N('This guidance'), cls: 'unknown', prov: N('not confirmed'), body: `${P('S-325-24', { pcls: 'said' })}
    <p><button class="quiet" type="button" aria-disabled="true" data-w="S-325-25" data-focus-on-load>${esc(WORDS['S-325-25'].text)}</button></p>` })
  return `<section class="band" aria-labelledby="df-h">
  ${W('P-DF-H', {}, { tag: 'h1', attrs: `id="df-h" tabindex="-1"${o.rec === 'retrying' ? '' : ' data-focus-on-load'}` })}
  ${P('P-DF-1')}
</section>
${o.notes || ''}${N('Your report', { tag: 'h2' })}
${sub(account(entries))}
<div role="status" aria-live="polite" class="result">${rec ? sub(`<ol class="account">${rec}</ol>`) : ''}</div>
${P('P-DF-RULE', { pcls: 'dim' })}`
}
def('M-06.a', { family: 'web', title: 'If someone may be in danger, call 911 now', build: 'served today (ReportPage.tsx:387-494)',
  go: [['M-06.b', 'the record confirmed the guidance'], ['M-06.c', 'not confirmed within ten seconds'], ['M-08.a', 'the emergency page']],
  main: deflect({ notes: R('R-04', 'the emergency answer is the sealed safety voice: a band of warn wash with a hairline; nothing red, nothing larger') + '\n' + R('R-05', 'the numbers keep their rung and are made large targets by space') + '\n' }) })
def('M-06.b', { family: 'web', title: 'If someone may be in danger, call 911 now — guidance recorded', build: 'served today (app.py:479-492)',
  main: deflect({ rec: 'sealed' }) })
def('M-06.c', { family: 'web', title: 'If someone may be in danger, call 911 now — not confirmed', build: 'served today (ReportPage.tsx:361)',
  go: [['M-06.d', 'try recording it again']], main: deflect({ rec: 'failed' }) })
def('M-06.d', { family: 'web', title: 'If someone may be in danger, call 911 now — trying again', build: 'served today (ReportPage.tsx:482-486)',
  what: 'The retry cannot be pressed while it runs; it keeps focus and says so to a screen reader (aria-disabled), rather than vanishing.',
  go: [['M-06.b', 'recorded'], ['M-06.c', 'not confirmed again']], main: deflect({ rec: 'retrying' }) })
def('M-06.e', { family: 'web', title: 'If someone may be in danger, call 911 now — waiting in line', build: 'served today (ReportPage.tsx:437-438, :458-461)',
  main: deflect({ queued: true }) })
def('M-06.f', { family: 'web', title: 'If someone may be in danger, call 911 now — no link', build: 'served today (ReportPage.tsx:472-476)',
  main: deflect({ link: false }) })
def('M-06.g', { family: 'web', title: 'If someone may be in danger, call 911 now — from your contest', build: 'served today; the queued contest\'s words are owed (ReportPage.tsx:190-192)',
  main: deflect({ contest: true, r20: true, link: false }) })
def('M-06.h', { family: 'web', title: 'If someone may be in danger', noScript: true, build: 'served today: without script the web page cannot show the answer',
  what: 'Scripts are off. The web page cannot show the emergency answer without script; what she has is the standing line and the page before any script (M-02).',
  go: [['M-02.a', 'the page before any script']],
  main: () => fallbackPage() })

// ── M-07 · the contest control on the report page ────────────────────────
def('M-07.a', { family: 'web', title: 'Report a campus issue — received', build: 'served today (ReportPage.tsx:320-338)',
  go: [['M-07.b', 'say this is wrong']], main: received() })
def('M-07.b', { family: 'web', title: 'Report a campus issue — sending your contest', build: 'needs #604: today the form leaves the page and focus falls to nothing',
  what: 'Focus stays on the locked button, which reads "Sending…"; the form does not leave the page while it sends.',
  go: [['M-07.c', 'taken, a named human holds it'], ['M-07.d', 'taken, nobody named holds it'], ['M-07.e', 'the reply was lost'], ['M-07.f', 'words refused'], ['M-07.g', 'the words named danger']],
  main: received({ formOpts: { state: 'sending', value: HER_CONTEST } }) })
const contestTaken = (held, o = {}) => received({ form: false, extra: [entry({ h: N('Your contest'), prov: N('not answered'), attrs: o.focus === false ? '' : 'tabindex="-1" data-focus-on-load', body: `${P(held ? 'D-AP-HELD' : 'D-AP-UNHELD', { pcls: 'said' })}${held ? '\n    ' + R('R-23', 'a named human holds it; no published name exists (#536, #548): no name, no role, no initial') : ''}${o.after || ''}` })] })
def('M-07.c', { family: 'web', title: 'Report a campus issue — your contest was taken', build: 'served today (appeal.py:238)', go: [['M-11.a', 'her receipt page']], main: contestTaken(true) })
def('M-07.d', { family: 'web', title: 'Report a campus issue — your contest was taken', build: 'served today (appeal.py:239)', go: [['M-11.a', 'her receipt page']], main: contestTaken(false) })
def('M-07.e', { family: 'web', title: 'Report a campus issue — your contest was not confirmed', build: 'his sentence (#445, 21 Nov 2026) is on another branch, not in this tree',
  go: [['M-07.b', 'send again']], main: received({ formOpts: { state: 'lost', value: HER_CONTEST } }) })
def('M-07.f', { family: 'web', title: 'Report a campus issue — your contest\'s words were refused', build: 'needs the page to tell a refused body from a lost reply',
  go: [['M-07.b', 'send the changed words']], main: received({ formOpts: { state: 'refused', value: HER_CONTEST + '\u0000' } }) })
def('M-07.g', { family: 'web', title: 'If someone may be in danger, call 911 now — from your contest', build: 'served today',
  go: [['M-06.g', 'the same answer']], main: deflect({ contest: true, link: false }) })
def('M-07.h', { family: 'web', title: 'Report a campus issue — your contest stands', build: 'served today (ReportPage.tsx:320-321)',
  what: 'After it was taken the form is not offered again on this page; a further contest is made from her receipt page, by her link.',
  go: [['M-13.a', 'her receipt page, where a further contest is made']], main: contestTaken(true, { focus: false }) })

// ── M-08 · the emergency page ─────────────────────────────────────────────
const emergencyPage = (o = {}) => () => `<section class="band" aria-labelledby="eh-h">
  ${W('P-DANGER-H', {}, { tag: 'h1', attrs: 'id="eh-h"' })}
  ${P('P-EH-1')}
  ${P('P-EH-2')}
</section>
${o.notes || ''}${account([entry({ h: N('A campus resource'), body: `${H('H-30')}\n    <p><span class="slot">⟨the resource's name and number, from the campus's values⟩</span></p>\n    ${R('R-44', 'ruled (218), owed by #538: the campus resource beside emergency help is drawn as a slot; its words and values are his')}` })])}
<p>${W('P-EH-BACK', {}, { tag: 'a', cls: 'ghost', attrs: 'href="M-03.b.html"' })}</p>`
def('M-08.a', { family: 'web', title: 'If someone may be in danger', build: 'served today (EmergencyHelp.tsx); the resource is owed (#538)',
  go: [['M-03.b', 'back to reporting']], main: emergencyPage() })
def('M-08.b', { family: 'web', title: 'If someone may be in danger — your words may be gone', build: 'served today',
  what: 'She came here with words typed in the report form. They may be gone when she returns; the header said so before she left (M-01.c).',
  go: [['M-03.b', 'back to reporting, where her words may be gone']], main: emergencyPage() })

// ── M-09 · not there, and failed ─────────────────────────────────────────
const stranded = (h, o = {}) => () => `${W(h, {}, { tag: 'h1' })}
${P('P-STR-BODY')}
${o.notes || ''}<p>${W('B-STR-LINK', {}, { tag: 'a', cls: 'ghost', attrs: 'href="M-03.b.html"' })}</p>`
def('M-09.a', { family: 'web', title: 'That page does not exist', build: 'served today (router.tsx)', go: [['M-03.b', 'the report form']], main: stranded('B-STR-404') })
def('M-09.b', { family: 'web', title: 'Something went wrong here', build: 'served today; its body sentence is untrue here (#445)', go: [['M-03.b', 'the report form']],
  main: stranded('B-STR-500', { notes: V('V-07', 'the body sentence says the page is not here; for a page that failed, it may well exist (#445): shown as the product shows it, not repaired', 'On a page that failed to render, the product shows "The page you asked for is not here", which is untrue: the page may well exist (issue #445). The variant shows the sentence as the product does and does not repair it.') + '\n' }) })
def('M-09.c', { family: 'web', title: 'That page does not exist', build: 'served today (app.py:1877-1885)',
  what: 'A malformed notice link (/n/, /n/a/b) lands here on purpose, so a frightened person gets the numbers and not a machine\'s error.', go: [['M-03.b', 'the report form']], main: stranded('B-STR-404') })

// ── M-10 · a machine's answer that reaches a person ──────────────────────
const machinePage = (head, why) => () => `${head}
${R('R-46', why)}
${toReport()}`
def('M-10.a', { family: 'api', title: 'That page does not exist', build: 'needs a page (#445): today raw "Not Found"',
  main: machinePage(W('B-STR-404', {}, { tag: 'h1' }), 'today a raw "Not Found" with no safety line; meanwhile the standing line, a builder\'s heading and the way to report; what else a refusal says is his by kind') })
def('M-10.b', { family: 'api', title: 'That cannot be done at this address', build: 'needs a page (#445): today raw "Method Not Allowed"',
  main: machinePage(N('That cannot be done at this address.', { tag: 'h1' }), 'today a raw "Method Not Allowed"; meanwhile the standing line, a builder\'s heading and the way to report') })
def('M-10.c', { family: 'api', title: 'Something went wrong here', build: 'needs a page (#445): today raw "Internal Server Error"',
  main: machinePage(W('B-STR-500', {}, { tag: 'h1' }), 'today a raw "Internal Server Error", also for the notice page, the follow-up question and the opt-out when the database cannot answer; meanwhile the standing line, a heading and the way to report') })
const oneRefusal = (notes = '') => () => `${H('H-08', { tag: 'h1' })}
<p class="machine">${W('P-NF-JSON')}</p>
${R('R-35', 'a link that opens nothing gets one page for every cause, with the safety line; today raw JSON holding the machine\'s words above, which stay as the machine\'s, in mono')}
${notes}${toReport()}`
def('M-10.d', { family: 'api', title: 'This link opens nothing', build: 'needs a page (#445, R-35): today a raw validation list',
  what: 'A notice link whose token is not a well-formed id gets the same one page as every other notice link that opens nothing (M-19.k).',
  main: oneRefusal(R('R-46', 'today a raw list ending "Invalid input."; it is drawn as the one refusal page, because a refusal that differed by cause would tell a link\'s holder why') + '\n') })

// ── M-11 · her receipt page ──────────────────────────────────────────────
const rc = (state, o = {}) => () => receiptBody({ state, ...o })
const routedPage = rc({ ids: ['S-ST-routed'], slots: PLR, open: true })
const alt = (title, ids, slots = {}) => `<aside class="proto-alt" aria-label="Prototype: ${esc(title)}"><p class="prov">${N(title)}</p>${P(ids, { pcls: 'now', slots })}</aside>`
const withAlt = (fn, a) => () => fn() + '\n' + a
def('M-11.a', { family: 'api', title: 'Report status: received', build: 'served today (receipt_door.py:359-376)',
  go: [['M-13.b', 'say this is wrong'], ['M-11.d', 'later: given to an owner']], main: rc({ ids: ['S-ST-received'], slots: PL, open: true }) })
def('M-11.b', { family: 'api', title: 'Report status: received', build: 'served today', main: rc({ ids: ['D-ST-received'], open: true }) })
def('M-11.c', { family: 'api', title: 'Report status: not yet given to anyone', build: 'served today', main: rc({ ids: ['D-ST-unrouted'], open: true, kind: 'unknown' }) })
def('M-11.d', { family: 'api', title: 'Report status: given to an owner', build: 'served today', go: [['M-13.b', 'say this is wrong']], main: routedPage })
def('M-11.e', { family: 'api', title: 'Report status: given to the people responsible', build: 'served today', main: rc({ ids: ['D-ST-routed'], open: true }) })
def('M-11.f', { family: 'api', title: 'Report status: recorded as done', build: 'served today',
  main: withAlt(rc({ ids: ['S-ST-done'], slots: PL }), alt('the same state, when no place can be named', ['D-ST-done'])) })
def('M-11.g', { family: 'api', title: 'Report status: closed, the fix held', build: 'served today',
  main: withAlt(rc({ ids: ['S-ST-closed_verified'], slots: PL }), alt('the same state, when no place can be named', ['D-ST-closed_verified'])) })
def('M-11.h', { family: 'api', title: 'Report status: closed, not confirmed', build: 'served today', go: [['M-13.a', 'say this is wrong']],
  main: withAlt(rc({ ids: ['S-ST-closed_unverified'], slots: PL }), alt('the same state, when no place can be named', ['D-ST-closed_unverified'])) })
def('M-11.i', { family: 'api', title: 'Report status: not something the campus can act on', build: 'served today (receipt_door.py:132-134)',
  main: rc({ ids: ['S-ST-not_campus', 'D-ST-not_campus'], extra: R('R-13', 'his second seated sentence for this moment, "If you think that is wrong, you can ask for it to be looked at again.", is withheld by the code; the product shows its draft, so this page does') }, { form: { r13: false } }) })
def('M-11.j', { family: 'api', title: 'Report status: back with the campus', build: 'served today (receipt_door.py:117)', main: rc({ ids: ['P-RC-REENTERED'], kind: 'unknown' }) })
def('M-11.k', { family: 'api', title: 'Report status: opened again', build: 'served today', main: rc({ ids: ['D-ST-reopened'], open: true, kind: 'unknown' }) })
def('M-11.l', { family: 'api', title: 'Report status: this page cannot say', build: 'served today', main: rc({ ids: ['D-ST-unknown'], kind: 'unknown' }) })
def('M-11.m', { family: 'api', title: 'Report status: given to an owner', build: 'served today: the page arrives whole or not at all',
  what: 'On one bar the page arrives whole or not at all, and the safety sentence is its first bytes. There is no loading state to draw, and none is drawn: nothing shows a status before the status is known (TR-10).',
  main: routedPage })

// ── M-12 · her contests, each with its own state ─────────────────────────
const withContests = (contests, o = {}) => () => receiptBody({ state: o.state || { ids: ['S-ST-closed_unverified'], slots: PL }, contests, ...o })
def('M-12.a', { family: 'api', title: 'Report status: given to an owner', build: 'served today', what: 'No contest: nothing is shown, and nothing is put in its place.', main: routedPage })
def('M-12.b', { family: 'api', title: 'Report status: your contest is held', build: 'served today, one contest (appeal.py:721-763)', main: withContests([{ held: true }]) })
def('M-12.c', { family: 'api', title: 'Report status: your contest is not held by a named person', build: 'served today', main: withContests([{ held: false }]) })
def('M-12.d', { family: 'api', title: 'Report status: your contest was answered — covered', build: 'served today', main: withContests([{ answer: 'covered' }]) })
def('M-12.e', { family: 'api', title: 'Report status: your contest was answered — should have been covered', build: 'served today', main: withContests([{ answer: 'should_have_been' }]) })
def('M-12.f', { family: 'api', title: 'Report status: your contest was answered — correctly not covered', build: 'served today', main: withContests([{ answer: 'correctly_not_covered' }]) })
def('M-12.g', { family: 'api', title: 'Report status: your contest was answered — the record has expired', build: 'served today', main: withContests([{ answer: 'record_expired' }]) })
def('M-12.h', { family: 'api', title: 'Report status: your contest about how it was handled was answered', build: 'owed: #627 (his answers), #635',
  main: withContests([{ handling: true }], { state: { ids: ['S-ST-not_campus', 'D-ST-not_campus'] } }) })
def('M-12.i', { family: 'api', title: 'Report status: your three contests', build: 'owed: #624 (every contest on her receipt)',
  what: 'Three contests on one receipt, each its own entry in stored order: an earlier one answered, a later one held, a third that nobody named holds. Nothing is merged or hidden; an answered entry never reads as held.',
  main: withContests([{ answer: 'should_have_been' }, { held: true, noNote: true }, { held: false }], { before: R('R-21', 'entries are told apart by order and a plain ordinal ("first", "second"), a builder\'s label that only tells them apart') }) })
def('M-12.j', { family: 'api', title: 'Report status: your contest is held', build: 'owed: #634 (the clock)', main: withContests([{ held: true, clock: true }]) })
def('M-12.k', { family: 'api', title: 'Report status: your contest is held', build: 'owed: #548 (the published name)', main: withContests([{ held: true, named: true }]) })

// ── M-13 · saying "this is wrong" ────────────────────────────────────────
const closedU = { ids: ['S-ST-closed_unverified'], slots: PL }
def('M-13.a', { family: 'api', title: 'Report status: closed, not confirmed', build: 'served today (receipt_door.py:348-356)',
  go: [['M-13.b', 'say this is wrong'], ['M-13.c', 'words refused'], ['M-13.e', 'words named danger']],
  main: rc(closedU, { form: { r13: true, notes: R('R-06', 'her contest is a plain press, no hold, no second line naming a signer') + '\n' + R('R-08', 'the contest field: a visible label, an edge of 3:1 or more, its error in words tied to it') } }) })
def('M-13.b', { family: 'api', title: 'Report status: your contest was taken', build: 'served today; her contest is an entry after her report, and focus rests on it',
  go: [['M-12.b', 'later: held'], ['M-12.d', 'later: answered'], ['M-13.d', 'she contests again'], ['M-13.g', 'she reloads']],
  main: withContests([{ held: true, focus: true }]) })
def('M-13.c', { family: 'api', title: 'Report status: your words were refused', build: 'needs a reply: today the page returns unchanged with nothing said (app.py:744-746)',
  main: rc(closedU, { form: { state: 'refused', value: HER_CONTEST + '\u0000' } }) })
def('M-13.d', { family: 'api', title: 'Report status: your contest is still open', build: 'served today in silence; H-05 is his',
  main: withContests([{ held: true }], { before: `<div class="result" role="status" tabindex="-1" data-focus-on-load>${H('H-05')}</div>\n${R('R-26', 'her new words are not kept and nothing new is written; the form stays, because words that name danger are never folded away')}` }) })
def('M-13.e', { family: 'api', title: 'If someone may be in danger, call 911 now', build: 'served today (receipt_door.py:171-177)', go: [['M-14.a', 'the same answer']],
  main: () => dfReceipt({})() })
def('M-13.f', { family: 'api', title: 'Report status: this page cannot be shown right now', build: 'served today (receipt_door.py:110); his sentence is new here',
  main: () => `${W('B-RC-TITLE', {}, { tag: 'h1' })}
${P('B-RC-UNAVAILABLE')}
${P('S-445-LOST')}
${R('R-27', 'his sentence for a contest that may not have arrived, seated for the report page\'s form, used on a second page: she cannot tell whether her contest was taken')}
${toReport()}` })
def('M-13.g', { family: 'api', title: 'Report status: your contest was taken', build: 'needs a page between (send, then show): engineering',
  what: 'She reloads after sending. The page she holds is the answer to her sending, so her browser offers to send again. A page between (send, then show this page at its own address) is engineering.',
  main: withContests([{ held: true }], { before: R('R-28', 'the page she holds is the answer to her POST; a reload offers to send again; a page between is engineering, the words and the way back are design') }) })
def('M-13.h', { family: 'api', title: 'Report status: your contest was not confirmed', build: 'needs script on a page the API writes (V-08); without it she sees her browser\'s own error',
  main: rc(closedU, { form: { state: 'lost', value: HER_CONTEST, notes: R('R-27', 'the network failed on the way; without script she sees her browser\'s own error page, with no safety line') + '\n' + V('V-08', 'with a script, her contest is sent from the page and a lost reply is said in place, his sentence, with her words kept; without a script the page posts as today', 'On her receipt page a contest lost to the network today shows her browser\'s own error page: no safety line, no way to report (M-13.h). This variant draws the page as it would be with a small script: the contest is sent from the page, and a lost reply is said in place in his seated sentence for the report page (S-445-LOST), with her words kept. Without a script the page posts as today (M16). That is new behaviour on a page the API writes.') } }) })

// ── M-14 · the emergency answer to a contest, at her receipt's address ────
const dfReceipt = (o = {}) => () => `<section class="band" aria-labelledby="dfr-h">
  ${W('D-DF-HEADING', {}, { tag: 'h1', attrs: 'id="dfr-h" tabindex="-1" data-focus-on-load' })}
  <p class="markline">${mark()}</p>
  ${P('D-DF-1')}
  ${P('D-DF-2')}
</section>
${account([entry({ h: N(o.question ? 'Your question' : 'What you said'), body: `${P(o.queued ? 'D-DF-QUEUED' : 'D-DF-RECEIVED', { pcls: 'said' })}` })])}
<p><a class="ghost" href="${o.back || 'M-13.b.html'}">${o.backWords ? N(o.backWords) : W('B-RP-LINK')}</a></p>
${o.notes || R('R-28', 'the emergency answer at her receipt\'s address: numbers as links (M3); a link back to the same address; a reload would send again')}`
def('M-14.a', { family: 'api', title: 'If someone may be in danger, call 911 now', build: 'served today (receipt_door.py:171-177); its numbers become links',
  go: [['M-13.b', 'back to her report\'s status']], main: dfReceipt({}) })
def('M-14.b', { family: 'api', title: 'If someone may be in danger, call 911 now — waiting in line', build: 'served today', main: dfReceipt({ queued: true }) })

// ── M-15 · the receipt door's refusals ───────────────────────────────────
def('M-15.a', { family: 'api', title: 'Report status', build: 'served today (receipt_door.py:107)', go: [['M-03.b', 'make a new report']],
  main: () => `${W('B-RC-TITLE', {}, { tag: 'h1' })}
<p data-w="B-RC-REFUSED">${text('B-RC-REFUSED').replace('make a new report', '<a href="M-03.b.html">make a new report</a>')}</p>
${R('R-30', 'one page for every cause; for a true link signed under a key since changed, "check that the whole link was copied" is not what went wrong, and the page may not say what did')}` })
def('M-15.b', { family: 'api', title: 'Report status: this page cannot be shown right now', build: 'served today (receipt_door.py:110)',
  main: () => `${W('B-RC-TITLE', {}, { tag: 'h1' })}
${P('B-RC-UNAVAILABLE')}
${toReport()}` })
def('M-15.c', { family: 'api', title: 'Report status: please wait', build: 'owed: #630 (decision framed, not decided)',
  main: () => `${W('B-RC-TITLE', {}, { tag: 'h1' })}
${H('H-02')}
${R('R-29', 'the throttle at the receipt door is framed for him (#630); the page keeps the safety line and the way to report, delays neither, and the route to a named human stays below')}
${toReport()}` })

// ── M-16 · the page of a question that names no report ───────────────────
const qPage = (c) => () => {
  return `${W('B-RC-TITLE', {}, { tag: 'h1' })}
${account([contestEntry({ ...c, question: true }, 0, 1), entry({ h: N('Not on this page'), cls: 'withheld', prov: N('withheld'), body: `<ul class="gaps"><li>${N('Your own words.')}</li><li>${N('Any date or time.')}</li></ul>` })])}
${N('This link', { tag: 'h2' })}
${P('D-12A')}`
}
def('M-16.a', { family: 'api', title: 'Report status: your question is held', build: 'served today (app.py:622-646)', main: qPage({ held: true }) })
def('M-16.b', { family: 'api', title: 'Report status: your question is not held by a named person', build: 'served today', main: qPage({ held: false }) })
def('M-16.c', { family: 'api', title: 'Report status: your question was answered — covered', build: 'served today', main: qPage({ answer: 'covered' }) })
def('M-16.d', { family: 'api', title: 'Report status: your question was answered — should have been covered', build: 'served today', main: qPage({ answer: 'should_have_been' }) })
def('M-16.e', { family: 'api', title: 'Report status: your question was answered — correctly not covered', build: 'served today', main: qPage({ answer: 'correctly_not_covered' }) })
def('M-16.f', { family: 'api', title: 'Report status: your question was answered — the record has expired', build: 'served today', main: qPage({ answer: 'record_expired' }) })

// ── M-17 · a texted reporter's way back ──────────────────────────────────
const textReply = (inner, o = {}) => () => `${N(o.h || 'The reply to her text', { tag: 'h1' })}
<p class="dim">${N('A text message, not a page. Shown as her phone receives it.')}</p>
${message('text message', inner)}
${o.after || ''}`
def('M-17.a', { family: 'api', title: 'The reply to her text', build: 'owed: #637; H-01 is his',
  go: [['M-17.b', 'she opens her link']],
  main: textReply(`${P('P-SMS-SAFETY')}\n${P('P-SMS-RECEIVED')}\n${H('H-01')}\n<p><a class="ghost" href="M-17.b.html"><span class="slot">⟨her link⟩</span></a></p>`,
    { after: R('R-31', 'the sentence in her reply is his; her thread may come to hold two links (her report, the follow-up question), two capabilities, and neither page opens the other') }) })
def('M-17.b', { family: 'api', title: 'Report status: given to an owner', build: 'owed: #637 (the page itself is served today)',
  what: 'Her receipt page, opened from a text on her phone, with nothing before it: the account says what it holds without assuming she saw the report page.',
  go: [['M-13.b', 'say this is wrong'], ['M-20.a', 'later, the follow-up question (another link)']], main: routedPage })
def('M-17.c', { family: 'api', title: 'The reply to her text — waiting in line', build: 'served today (app.py:1112)',
  main: textReply(`${P('P-SMS-SAFETY')}\n${P('P-SMS-QUEUED')}`, { after: '' }) })
def('M-17.d', { family: 'api', title: 'The reply to her text — emergency', build: 'served today (app.py:297); the way back is owed (#637)',
  main: textReply(`${P('P-SMS-REDIRECT')}\n${H('H-01')}\n<p><a class="ghost" href="M-17.b.html"><span class="slot">⟨her link⟩</span></a></p>`) })
def('M-17.e', { family: 'api', title: 'The reply to her text', build: 'reserved to him (#637)',
  what: 'Her phone cannot open a link. Whether she is owed the contest by text alone is his; nothing is drawn that says she has it.',
  main: textReply(`${P('P-SMS-SAFETY')}\n${P('P-SMS-RECEIVED')}\n${H('H-01')}`, { after: R('R-31', 'whether a person whose phone cannot open a link is owed the contest by text alone is reserved to him (#637); nothing here says she has it') }) })

// ── M-18 · a queued report's reference ───────────────────────────────────
def('M-18.a', { family: 'web', title: 'Report a campus issue — received, waiting in line', build: 'owed: #485',
  go: [['M-18.b', 'the page her reference opens']],
  main: queued([entry({ h: N('Your reference'), body: H('H-27') })]) })
def('M-18.b', { family: 'api', title: 'Report status: waiting in line', build: 'owed: #485',
  main: () => `${W('B-RC-TITLE', {}, { tag: 'h1' })}
${account([entry({ h: N('Your report'), cls: 'unknown', prov: N('waiting in line'), body: H('H-27', { cls: 'said' }) })])}
${toReport()}` })
def('M-18.c', { family: 'api', title: 'Report status: received', build: 'owed: #485; then served today', main: rc({ ids: ['S-ST-received'], slots: PL, open: true }) })

// ── M-19 · the notice page ───────────────────────────────────────────────
const NHEAD = R('R-14', 'the notice page\'s own sentence, P-NP-911, moved from last to first, with 911 a link') + R('R-34', 'today it stands last, with no link') + R('R-15', 'the page mark is added here: the notice page carries no mark of either kind today')
const bodyU = () => text('S-NT-ordinary.urgent', { place: CAST.place3, instruction: slot("a named human's typed line, or nothing"), campus: CAST.campus })
const notice = (o = {}) => () => {
  const e = []
  if (o.correction) {
    e.push(entry({ h: N('What is true now'), body: `${H('H-11', { cls: 'said' })}\n    <blockquote class="well">${W('S-NT-correction.urgent', { instruction: slot("a named human's typed line, or nothing"), campus: CAST.campus })}</blockquote>` }))
    e.push(entry({ h: N('What you were sent first'), cls: 'withheld', body: `${H('H-12')}\n    <blockquote class="well was">${W('S-NT-ordinary.urgent', { place: CAST.place3, instruction: slot("a named human's typed line, or nothing"), campus: CAST.campus })}</blockquote>\n    ${R('R-32', 'ruling 216: the page leads with what is true now; the original is shown beneath under his mark only once the people it harmed have been told first; until then the correction stands alone')}` }))
  } else if (o.content) {
    e.push(entry({ h: N('What you were sent'), body: `<blockquote class="well">${W('S-NT-ordinary.urgent', { place: CAST.place3, instruction: slot("a named human's typed line, or nothing"), campus: CAST.campus })}</blockquote>\n    ${R('R-32', 'ruled onto the page (216), not built: the signed words as she received them; what else "what is known" holds is not established, so nothing is drawn around them')}` }))
  } else {
    e.push(entry({ h: N('What you were sent'), cls: 'withheld', prov: N('not published here'), body: P('P-NP-NOCONTENT', { pcls: 'said' }) }))
  }
  e.push(entry({ h: N('Who owns it'), body: `${P({ id: 'P-NP-OWNER', slots: { owner_ref: slot('published name of the owning seat') } })}\n    ${R('R-33', 'today the page prints owner_ref and approver_ref raw and the database\'s times; drawn as slots for a published name and a date, never a handle')}` }))
  if (o.noApproval) {
    e.push(entry({ h: N('Who approved it'), body: `<div class="state-banner breakage"><span class="lbl">${N('no approval on record')}</span>${P('P-NP-NOAPPROVAL')}</div>` }))
  } else {
    e.push(entry({ h: N('Who approved it'), body: P({ id: 'P-NP-APPROVED', slots: { approver_ref: slot('published name'), approved_at: slot('date and time') } }) }))
  }
  if (o.valid !== null) {
    const v = o.valid || 'P-NP-IS-VALID'
    e.push(entry({ h: N('How long it holds'), body: v === 'P-NP-NOEXPIRY' ? P(v) : P({ id: v, slots: { expiry: slot('date and time') } }) }))
  }
  e.push(entry({ h: N('This opening'), body: `${P([o.counted === false ? 'P-NP-NOTCOUNTED' : 'P-NP-COUNTED', 'P-NP-DEVICE'])}` }))
  return `${W('B-NP-TITLE', {}, { tag: 'h1' })}
${o.banner || ''}
${account(e)}${o.after ? '\n' + o.after : ''}`
}
const banner = (label, ids, cls = '') => `<div class="state-banner ${cls}"><span class="lbl">${N(label)}</span>${ids.map((id) => P(id.id ? id : id)).join('')}</div>`
def('M-19.a', { family: 'notice', headNotes: NHEAD, title: 'Campus notice', build: 'served today (app.py:1590-1631)',
  go: [['M-19.b', 'with the notice\'s own words (ruled)'], ['M-19.j', 'later, corrected']],
  main: withAlt(notice({}), `<aside class="proto-alt" aria-label="Prototype: when this opening was not counted"><p class="prov">${N('the same page, when this opening was not counted')}</p>${P(['P-NP-NOTCOUNTED', 'P-NP-DEVICE'])}</aside>`) })
def('M-19.b', { family: 'notice', headNotes: NHEAD, title: 'Campus notice: what you were sent', build: 'ruled (216), not built', main: notice({ content: true }) })
def('M-19.c', { family: 'notice', headNotes: NHEAD, title: 'Campus notice: resolved', build: 'served today',
  main: notice({ banner: banner('ended', ['P-NP-OVER-resolved', 'P-NP-KEPT']), valid: 'P-NP-WAS-RECORDED', counted: false }) })
def('M-19.d', { family: 'notice', headNotes: NHEAD, title: 'Campus notice: expired', build: 'served today',
  main: notice({ banner: banner('ended', ['P-NP-OVER-expired', 'P-NP-KEPT']), valid: 'P-NP-WAS-RECORDED', counted: false }) })
def('M-19.e', { family: 'notice', headNotes: NHEAD, title: 'Campus notice: its time ran out', build: 'served today',
  main: notice({ banner: `<div class="state-banner"><span class="lbl">${N('ended')}</span><p>${W('P-NP-CLOCK', { expiry: slot('date and time') })}</p>${P('P-NP-KEPT')}</div>`, valid: 'P-NP-WAS-VALID', counted: false }) })
def('M-19.f', { family: 'notice', headNotes: NHEAD, title: 'Campus notice: withdrawn before approval', build: 'served today',
  main: withAlt(notice({ banner: banner('never in effect', ['P-NP-OVER-withdrawn', 'P-NP-KEPT'], 'breakage'), counted: false }),
    `<aside class="proto-alt" aria-label="Prototype: when the notice was not approved"><p class="prov">${N('the same banner, when the notice was not approved')}</p><div class="state-banner breakage"><span class="lbl">${N('never in effect')}</span>${P('P-NP-OVER-rejected')}${P('P-NP-KEPT')}</div></aside>`) })
def('M-19.g', { family: 'notice', headNotes: NHEAD, title: 'Campus notice: status not known', build: 'served today (app.py:942, :974)',
  main: notice({ banner: banner('not known', ['P-NP-UNKNOWN'], 'unknown'), valid: null }) })
def('M-19.h', { family: 'notice', headNotes: NHEAD, title: 'Campus notice: no approval on record', build: 'served today', main: notice({ noApproval: true }) })
def('M-19.i', { family: 'notice', headNotes: NHEAD, title: 'Campus notice: no expiry recorded', build: 'served today', main: notice({ valid: 'P-NP-NOEXPIRY' }) })
def('M-19.j', { family: 'notice', headNotes: NHEAD, title: 'Campus notice: corrected', build: 'ruled (216), not built; H-11 and H-12 are his',
  what: 'Drawn as it reads once the people the notice harmed have been told first: the correction leads, the original stands beneath under his mark. Before that, the correction stands alone.',
  main: notice({ correction: true }) })
def('M-19.k', { family: 'api', title: 'This link opens nothing', build: 'needs a page (R-35): today raw JSON',
  headNotes: R('R-14', 'one page answers every dead notice and follow-up link, so it takes one standing sentence: his seated S-SAFE'),
  main: oneRefusal() })

// ── M-20 · the follow-up question ────────────────────────────────────────
const qEntrance = 'S-RB-Q-access.entrance'
const rideBack = (o = {}) => () => `${P({ id: 'S-RB-LEAD', slots: PL })}
<form class="act" method="post" action="M-20.b.html">
  <fieldset>
    <legend>${W(qEntrance, {}, { tag: 'h1' })}</legend>
    ${H('H-09')}
    ${R('R-37', 'nothing says before she answers that it is recorded against her report, or that a No opens the work again')}
    <div class="answers">
      ${W('S-RB-A-YES', {}, { tag: 'button', cls: 'fill', attrs: `type="submit" name="answer" value="yes" formaction="${o.yes || 'M-20.b.html'}"` })}
      ${W('S-RB-A-NO', {}, { tag: 'button', cls: 'fill', attrs: 'type="submit" name="answer" value="no" formaction="M-20.c.html"' })}
      ${W('S-RB-A-UNSURE', {}, { tag: 'button', cls: 'fill', attrs: 'type="submit" name="answer" value="unsure" formaction="M-20.e.html"' })}
    </div>
  </fieldset>
</form>
${o.notes || ''}`
const thanks = (ans, o = {}) => () => `${W('S-RB-THANKS', {}, { tag: 'h1', attrs: 'tabindex="-1" data-focus-on-load' })}
${account([
  entry({ h: N('You were asked'), body: `${P({ id: 'S-RB-LEAD', slots: PL })}\n    ${P(qEntrance, { pcls: 'said' })}` }),
  entry({ h: N('Your answer'), body: `<p class="now">${W(ans)}</p>${o.second ? `\n    <p class="prov">${N('your second answer, after a second fix')}</p>` : ''}${o.his ? '\n    ' + H('H-10') + '\n    ' + R('R-37', o.note) : ''}` }),
])}
${V('V-09', 'the page that thanks her shows her the question and the answer she pressed, as her copy; it is the reply to her press and the link is then spent', 'The page that thanks her (M-20.b to M-20.e) shows the question she was asked and the answer she pressed, as her copy of what she said. It is the reply to her press, and the link is spent once answered, so a stranger opening the link later meets the one refusal page, not her answer. Whether her answer may be shown back at all is his.')}`
def('M-20.a', { family: 'api', title: 'You reported a door or entrance that could not be used. Can it be used now?', build: 'served today (ride_back.py)',
  go: [['M-20.b', 'Yes'], ['M-20.c', 'No'], ['M-20.e', 'I can\'t tell from here']], main: rideBack({ notes: R('R-06', 'her answer is one press on one of three equal fills: none is set apart, so the page leans on no answer') }) })
def('M-20.b', { family: 'api', title: 'Thank you — you answered Yes', build: 'served today (ride_back.py:113)', main: thanks('S-RB-A-YES') })
def('M-20.c', { family: 'api', title: 'Thank you — you answered No', build: 'served today; H-10 is his',
  main: thanks('S-RB-A-NO', { his: true, note: 'after a No the work opens again (ruling 134) and the page does not say so' }) })
def('M-20.d', { family: 'api', title: 'Thank you — you answered No a second time', build: 'served today; H-10 is his',
  main: thanks('S-RB-A-NO', { his: true, second: true, note: 'after a second No the card escalates to a named human, and the page does not say so' }) })
def('M-20.e', { family: 'api', title: 'Thank you — you answered that you cannot tell from here', build: 'served today; H-10 is his',
  main: thanks('S-RB-A-UNSURE', { his: true, note: 'nothing is sealed and the question stays open until its window ends; she may come back and answer, and nothing says so or until when' }) })
def('M-20.f', { family: 'api', title: 'This link opens nothing', build: 'served today as a dead link (ride_back.py:855-859)',
  what: 'A Yes cannot be taken now. The page offered three answers, always, and answers her Yes with the one page every dead link gets, so that answers that differ by state never tell a link\'s holder about the case.',
  main: oneRefusal(R('R-36', 'three answers always; a refused Yes shows the one refusal page, because buttons that differ by state would tell a link\'s holder about the case') + '\n') })
def('M-20.g', { family: 'api', title: 'This link opens nothing', build: 'needs a page (R-35): today raw JSON', main: oneRefusal() })
def('M-20.h', { family: 'api', title: 'You reported a door or entrance that could not be used. Can it be used now?', build: 'served today; H-09 is his',
  what: 'Before she answers: nothing on the page says what her answer does. The placeholder stands where that sentence would.', main: rideBack() })
def('M-20.i', { family: 'api', title: 'You reported a door or entrance that could not be used. Can it be used now?', build: 'served today (M14: a GET writes nothing)',
  what: 'Her phone or her carrier fetched the link before she did. Nothing changed: the page reads and writes nothing until an answer is pressed.', main: rideBack() })

// ── M-21 · the same question, to people beyond the reporter ──────────────
const affected = (o = {}) => () => `<form class="act" method="post" action="M-21.c.html">
  <fieldset>
    <legend>${W('S-AS-LEAD', { place: CAST.place, 'leaf phrase': slot('leaf phrase') }, { tag: 'h1' })}</legend>
    ${P('S-AS-ANSWERS', { pcls: 'dim' })}
    <div class="answers">
      ${W('S-RB-A-YES', {}, { tag: 'button', cls: 'fill', attrs: 'type="submit" name="answer" value="yes"' })}
      ${W('S-RB-A-NO', {}, { tag: 'button', cls: 'fill', attrs: 'type="submit" name="answer" value="no"' })}
      <button class="fill" type="submit" name="answer" value="not_used"><span class="slot">⟨his third answer, as he splits his line⟩</span></button>
    </div>
  </fieldset>
</form>
${V('V-10', 'the exact bytes of each of the three buttons are not established; "Yes" and "No" are his seated words for the reporter\'s question, reused here; the third is drawn as a slot', 'The question to people beyond the reporter (M-21) has one seated line for its answers, "Answers: Yes · No · I don\'t use that place." No code splits it, and splitting a seated sentence is not the variant\'s to do. The page shows his line whole, and the buttons reuse his seated "Yes" and "No" from the reporter\'s question (a second page for them) with the third drawn as a slot.')}`
def('M-21.a', { family: 'api', title: 'Has it been put right?', build: 'seated, not built (ride_back.askable refuses people_beyond_the_reporter)', go: [['M-21.c', 'an answer']], main: affected() })
def('M-21.b', { family: 'api', title: 'Has it been put right? — the answers', build: 'seated, not built', go: [['M-21.c', 'an answer']], main: affected() })
def('M-21.c', { family: 'api', title: 'Your answer was recorded', build: 'not built; H-31 is his',
  main: () => `${H('H-31', { tag: 'h1', attrs: 'tabindex="-1" data-focus-on-load' })}
${R('R-38', 'the reporter\'s thanks speaks of "your report", and she made none; the after-sentence is his')}` })

// ── M-22 · the web reporter's follow-up ──────────────────────────────────
def('M-22.a', { family: 'api', title: 'The email that asks whether the fix held', build: 'ruled (207), not built; H-13 is his',
  go: [['M-20.a', 'the one-tap answer page (opening it changes nothing)']],
  main: textReply(`${H('H-13')}\n<p><a class="ghost" href="M-20.a.html"><span class="slot">⟨the link to the question⟩</span></a></p>`, { h: 'The email that asks her', after: R('R-38', 'ruling 207: the ask goes by email with the same one-tap answer, and waits at her door too; opening its link changes nothing') }) })

def('M-22.b', { family: 'api', headNotes: DHEAD, title: 'Your record: a question for you', build: 'ruled (207), owed: #504',
  what: 'The question waiting at her own door: an entry of her record, with the reporter\'s question words (M-20.a).',
  main: () => byIdLater('M-25.g')() })

// ── M-23 · the email opt-out ─────────────────────────────────────────────
const OHEAD = R('R-14', 'the opt-out\'s own sentence, P-NP-911, moved from last to first, with 911 a link') + R('R-15', 'the page mark is added here: the opt-out carries no mark of either kind today')
def('M-23.a', { family: 'notice', headNotes: OHEAD, title: 'Stop routine email', build: 'served today (app.py:1755-1759)',
  go: [['M-23.b', 'press the button'], ['M-23.d', 'press it twice']],
  main: () => `${W('P-OPT-TITLE', {}, { tag: 'h1' })}
${account([
  entry({ h: N('What this stops'), body: P('P-OPT-WHAT') }),
  entry({ h: N('What opening it did'), body: P('P-OPT-NOTHING-YET') }),
  entry({ h: N('Afterwards'), body: `${P('P-OPT-NOUNDO')}\n    ${R('R-39', 'the product says it cannot be undone only after it is done; this page says the same sentence before the button as well')}` }),
])}
<form class="act" method="post" action="M-23.b.html">${W('P-OPT-TITLE', {}, { tag: 'button', cls: 'fill', attrs: 'type="submit"' })}</form>
${R('R-06', 'stopping email is a plain press; nothing is held, nothing names a signer')}` })
def('M-23.b', { family: 'notice', headNotes: OHEAD, title: 'Routine email stopped', build: 'served today (app.py:1773-1778)',
  main: () => `${W('P-OPT-TITLE-DONE', {}, { tag: 'h1', attrs: 'tabindex="-1" data-focus-on-load' })}
${account([
  entry({ h: N('Stopped'), body: P('P-OPT-DONE') }),
  entry({ h: N('Text messages'), body: P('P-OPT-TEXTS') }),
  entry({ h: N('Afterwards'), body: `${P('P-OPT-NOUNDO')}\n    ${R('R-39', 'said here after the act, as the product says it, and before the act on the page before')}` }),
])}` })
const optRefused = () => () => `${W('P-OPT-TITLE', {}, { tag: 'h1' })}
${P('P-OPT-REFUSED')}
${R('R-35', 'today this sentence arrives inside raw JSON; one page for every cause (ruling 116)')}`
def('M-23.c', { family: 'notice', headNotes: OHEAD, title: 'Stop routine email: this link stops nothing', build: 'needs a page (R-35): today JSON', main: optRefused() })
def('M-23.d', { family: 'notice', headNotes: OHEAD, title: 'Stop routine email: this link stops nothing', build: 'served today as the one refusal (app.py:1712-1717)',
  what: 'The button was pressed twice. The second press is refused exactly as any link that stops nothing, though the first one worked.', main: optRefused() })

// ── M-24 · the one-time code door ────────────────────────────────────────
const contactField = (value = '', o = {}) => `${W('S-325-03', {}, { tag: 'label', attrs: 'for="contact"' })}
  <input class="field" id="contact" name="contact" type="text" autocomplete="username" spellcheck="false" value="${esc(value)}"${o.ro ? '' : ''}>`
const codeField = (o = {}) => `${W('S-325-07', {}, { tag: 'label', attrs: 'for="code"' })}
  ${o.err || ''}<input class="field code" id="code" name="code" type="text" inputmode="numeric" autocomplete="one-time-code" maxlength="6" value="${esc(o.value || '')}"${o.err ? ' aria-invalid="true" aria-describedby="code-err"' : ''}${o.focus ? ' data-focus-on-load' : ''}>`
def('M-24.a', { family: 'api', headNotes: DHEAD, title: 'Get a sign-in code', build: 'owed: #504, #559 (member_code.py)',
  go: [['M-24.b', 'send a code']],
  main: () => `${W('S-325-01', {}, { tag: 'h1' })}
${P('S-325-02')}
<form class="act" method="post" action="M-24.b.html">
  ${contactField()}
  ${W('S-325-04', {}, { tag: 'button', cls: 'fill', attrs: 'type="submit"' })}
</form>` })
const codePage = (o = {}) => () => `${W('S-325-05', {}, { tag: 'h1', attrs: o.err ? '' : 'tabindex="-1" data-focus-on-load' })}
${P('S-325-06')}
<form class="act" method="post" action="M-24.f.html">
  ${contactField(CAST.contact)}
  ${R('R-40', 'row 6 asks for the same contact again (WCAG 2.2, 3.3.7 redundant entry); the field is filled with what she typed, which keeps row 6 true; it shows her contact back on a page a second person may see')}
  ${codeField(o)}
  ${W('S-325-08', {}, { tag: 'button', cls: 'fill', attrs: 'type="submit"' })}
</form>
${o.resend ? `<form class="act" method="post" action="M-24.b.html"><input type="hidden" name="contact" value="${esc(CAST.contact)}">${W('S-325-04', {}, { tag: 'button', cls: 'quiet', attrs: 'type="submit"' })}</form>` : ''}`
def('M-24.b', { family: 'api', headNotes: DHEAD, title: 'Check your phone or email', build: 'owed: #504',
  go: [['M-24.c', 'the message she receives'], ['M-24.f', 'sign in'], ['M-24.d', 'a wrong or expired code'], ['M-24.e', 'too many tries']], main: () => codePage()() + '\n' + R('R-08', 'one code field that accepts paste and names itself a one-time code (autocomplete, numeric keypad); labels above in ink; edges of 3:1 or more') })
def('M-24.c', { family: 'api', headNotes: DHEAD, title: 'Your sign-in code', build: 'owed: #504',
  what: 'A message, not a page: the code travels on the fictional wires. The message carries no safety line; the band above is this prototype\'s frame.',
  go: [['M-24.b', 'back to the page that takes the code']],
  main: () => `${N('The message she receives', { tag: 'h1' })}
${message('email or text message', `${W('S-325-09', {}, { tag: 'p', cls: 'prov' })}\n${P({ id: 'S-325-10', slots: { code: CAST.code, minutes: CAST.minutes } })}`)}` })
def('M-24.d', { family: 'api', headNotes: DHEAD, title: 'Check your phone or email — the code was not accepted', build: 'owed: #504; H-14 is his',
  main: codePage({ value: '480216', err: H('H-14', { attrs: 'id="code-err"' }), resend: true, focus: true }) })
def('M-24.e', { family: 'api', headNotes: DHEAD, title: 'Check your phone or email — please wait', build: 'owed: #504; H-15 is his',
  main: () => `${W('S-325-05', {}, { tag: 'h1' })}
${H('H-15')}
${R('R-40', 'too many tries: the safety line and the way to report stay, and neither waits (M19)')}
${toReport()}` })
const signOut = () => `<form method="post" action="M-24.h.html">${W('S-325-16', {}, { tag: 'button', cls: 'quiet', attrs: 'type="submit"' })}</form>`
def('M-24.f', { family: 'api', headNotes: DHEAD, title: 'You are signed in', build: 'owed: #504',
  go: [['M-25.a', 'See your record'], ['M-24.h', 'Sign out']],
  main: () => `${W('S-325-11', {}, { tag: 'h1', attrs: 'tabindex="-1" data-focus-on-load' })}
${P('S-325-12')}
<div class="actrow act"><a class="fill" href="M-25.a.html" data-w="S-325-15">${esc(WORDS['S-325-15'].text)}</a>${signOut()}</div>` })
def('M-24.g', { family: 'api', headNotes: DHEAD, title: 'One more step needed', build: 'owed: #504 (the stricter door does not exist yet)',
  main: () => `${W('S-325-13', {}, { tag: 'h1' })}
${P('S-325-14')}
${R('R-40', 'row 14 names a second check that does not exist yet (the stricter door for a member who has left)')}` })
def('M-24.h', { family: 'api', headNotes: DHEAD, title: 'Signed out', build: 'owed: #504',
  main: () => `${W('S-325-21', {}, { tag: 'h1', attrs: 'tabindex="-1" data-focus-on-load' })}
${P('S-325-22')}
${toReport()}` })
def('M-24.i', { family: 'api', headNotes: DHEAD, title: 'Your sign-in has ended', build: 'owed: #504; H-16 is his',
  main: () => `${H('H-16', { tag: 'h1', attrs: 'tabindex="-1" data-focus-on-load' })}
${R('R-40', 'her sign-in ended while she was writing her question: nothing she typed is thrown away without her being told; reporting never requires signing in')}
<form class="act" method="post" action="M-24.a.html">
  <label for="kept"><span class="slot">⟨his words: what happened⟩</span></label>
  <textarea class="field" id="kept" name="kept" rows="4">${esc('I was in the Cedar Library reading room when the lights went out and no notice reached me.')}</textarea>
  ${N('Sign in again', { tag: 'button', cls: 'fill', attrs: 'type="submit"' })}
</form>
${toReport()}` })

// ── M-25 · her own record ────────────────────────────────────────────────
const recHead = (extra = '') => `${W('S-325-17', {}, { tag: 'h1' })}
<div class="actrow">${signOut()}</div>
${extra}${R('R-41', 'the fields her record\'s pages will serve are not established (member_record.py is not in the tree); entries show only what the architecture names')}`
const eNotice = (o = {}) => entry({ h: W('S-325-19'), prov: N('a notice'), body: `<blockquote class="well">${W('S-NT-ordinary.elevated', { place: CAST.place2, instruction: slot("a named human's typed line, or nothing"), campus: CAST.campus })}</blockquote>${o.delivery ? '\n    ' + H('H-20') : ''}` })
const eNeed = () => entry({ h: W('S-325-20'), prov: N('a need'), body: `<p><span class="slot">⟨what the record holds for this need: its fields are not established⟩</span></p>` })
const eReport = () => entry({ h: H('H-17', { tag: 'span' }), prov: N('where it stands as this page opened'), body: P({ id: 'S-ST-routed', slots: PLR }, { pcls: 'now' }) })
const eWithheld = () => entry({ h: N('Not shown'), cls: 'withheld', prov: N('withheld'), body: P('S-325-18', { pcls: 'said' }) })
def('M-25.a', { family: 'api', headNotes: DHEAD, title: 'Your record', build: 'owed: #504, #559, #496', go: [['M-24.h', 'Sign out']],
  main: () => `${recHead()}
${account([eNotice(), eNeed(), eWithheld()])}` })
def('M-25.b', { family: 'api', headNotes: DHEAD, title: 'Your record: a report you made', build: 'owed: #504 (no web report is recorded as hers today)',
  main: () => `${recHead()}
${account([eReport(), eNotice(), eNeed(), eWithheld()])}
${R('R-41', 'no label is seated for a report she made (H-17); its status reads as her receipt page does; today every web report is filed under one constant')}` })
def('M-25.c', { family: 'api', headNotes: DHEAD, title: 'Your record: a notice sent to you', build: 'owed: #504; H-20 is his',
  main: () => `${recHead()}
${account([eNotice({ delivery: true }), eWithheld()])}
${R('R-41', 'how far a notice got may not be said beyond the record\'s ceiling: never read, seen or delivered')}` })
def('M-25.d', { family: 'api', headNotes: DHEAD, title: 'Your record: nothing to show', build: 'owed: #504; H-18 is his',
  main: () => `${recHead()}
${H('H-18')}` })
def('M-25.e', { family: 'api', headNotes: DHEAD, title: 'Your record: what is withheld', build: 'owed: #504; H-21 is his',
  main: () => `${recHead()}
${account([eNotice(), eWithheld(), entry({ h: N('Not shown'), cls: 'withheld', prov: N('withheld'), body: H('H-21', { cls: 'said' }) })])}` })
def('M-25.f', { family: 'api', headNotes: DHEAD, title: 'Your record', build: 'owed: #504 (access.member_view); H-19 is his',
  main: () => `${recHead(H('H-19') + '\n')}
${account([eNotice(), eNeed(), eWithheld()])}` })
def('M-25.g', { family: 'api', headNotes: DHEAD, title: 'Your record: a question for you', build: 'owed: ruling 207, #504',
  main: () => `${recHead()}
${account([entry({ h: N('A question for you'), prov: N('not answered'), body: `${P({ id: 'S-RB-LEAD', slots: PL })}
    <form method="post" action="M-20.b.html"><fieldset class="act"><legend>${W(qEntrance)}</legend>
    <div class="answers">
      ${W('S-RB-A-YES', {}, { tag: 'button', cls: 'fill', attrs: 'type="submit" name="answer" value="yes"' })}
      ${W('S-RB-A-NO', {}, { tag: 'button', cls: 'fill', attrs: 'type="submit" name="answer" value="no" formaction="M-20.c.html"' })}
      ${W('S-RB-A-UNSURE', {}, { tag: 'button', cls: 'fill', attrs: 'type="submit" name="answer" value="unsure" formaction="M-20.e.html"' })}
    </div></fieldset></form>` }), eReport(), eWithheld()])}` })
def('M-25.h', { family: 'api', headNotes: DHEAD, title: 'Your record: your contests and your question', build: 'owed: #496, #504, #624',
  main: () => `${recHead()}
${account([eReport(), contestEntry({ answer: 'should_have_been' }, 0, 1), contestEntry({ held: true, question: true }, 0, 1), eWithheld()])}` })

// ── M-26 · the standing question ─────────────────────────────────────────
def('M-26.a', { family: 'web', title: 'Report a campus issue', build: 'owed: #631 (framed), #504; H-22 is his',
  go: [['M-24.a', 'the link leads to her own door']], main: reportAtRest() })
def('M-26.b', { family: 'api', headNotes: DHEAD, title: 'Your record: ask whether you should have been told', build: 'owed: #631, #504; H-23 is his',
  go: [['M-26.c', 'taken'], ['M-26.d', 'asked again inside 24 hours'], ['M-26.e', 'waits in line'], ['M-26.f', 'words named danger']],
  main: () => `${H('H-23', { tag: 'h1' })}
${R('R-42', 'every sentence that offers the question or says what an answer means is his; what she is asked (what happened, where, when) and the button are drawn as slots')}
<form class="act" method="post" action="M-26.c.html" data-needs-words>
  <label for="q-what"><span class="slot">⟨his words: what happened⟩</span></label>
  <p class="fielderr" id="q-empty" data-empty-error hidden>${N('Write what happened, then send.')}</p>
  <textarea class="field" id="q-what" name="content_text" rows="4" maxlength="20000" required></textarea>
  <label for="q-where"><span class="slot">⟨his words: where⟩</span></label>
  <input class="field" id="q-where" name="where" type="text" maxlength="500">
  <label for="q-when"><span class="slot">⟨his words: when⟩</span></label>
  <input class="field" id="q-when" name="when" type="text" maxlength="200">
  <button class="fill" type="submit"><span class="slot">⟨his words: the button⟩</span></button>
</form>` })
const eQuestion = (o) => contestEntry({ ...o, question: true }, 0, 1)
def('M-26.c', { family: 'api', headNotes: DHEAD, title: 'Your record: your question was taken', build: 'owed: #631, #504 (the route exists: app.py:204-230)',
  go: [['M-16.a', 'the question\'s own page']],
  main: () => `${recHead()}
${account([entry({ h: N('Your question'), prov: N('not answered'), attrs: 'tabindex="-1" data-focus-on-load', body: `${P('D-AP-HELD', { pcls: 'said' })}
    <p><a class="ghost" href="M-16.a.html">${N('This question\'s own page')}</a></p>
    ${R('R-42', 'the product\'s reply to her question is the contest\'s sentence, "You said this was wrong.", which she did not say')}` }), eWithheld()])}` })
def('M-26.d', { family: 'api', headNotes: DHEAD, title: 'Your record: your question is still open', build: 'served today in silence (appeal.py:510-527); H-05 is his',
  main: () => `${recHead(`<div class="result" role="status" tabindex="-1" data-focus-on-load>${H('H-05')}</div>\n${R('R-26', 'asked again inside 24 hours while her first question is open: it folds into the first, her new words are not kept, and no new link is given')}\n`)}
${account([eQuestion({ held: true }), eWithheld()])}` })
def('M-26.e', { family: 'api', headNotes: DHEAD, title: 'Your record: your question waits in line', build: 'owed: #631; H-24 is his',
  main: () => `${recHead(`<div class="result" role="status" tabindex="-1" data-focus-on-load>${H('H-24')}</div>\n${R('R-42', 'a queued question gets no appeal id, so she is given nothing by which to read the answer later (appeal.py:667-669)')}\n`)}
${account([eWithheld()])}` })
def('M-26.f', { family: 'api', headNotes: DHEAD, title: 'If someone may be in danger, call 911 now', build: 'owed: #631; the emergency answer exists at the receipt door',
  main: dfReceipt({ question: true, back: 'M-25.a.html', backWords: 'Back to your record', notes: V('V-11', 'the emergency answer at her own door borrows the receipt door\'s words (D-DF-*), drawn for a contest from her receipt', 'Her standing question, asked at her own door, may name danger (M-26.f). No emergency answer is drawn for that door; this variant borrows the receipt door\'s (D-DF-HEADING, D-DF-1, D-DF-2, D-DF-RECEIVED), whose words were written for a contest from her receipt. Whether they serve here is his.') }) })
def('M-26.g', { family: 'api', headNotes: DHEAD, title: 'Your record: your question was answered', build: 'owed: #631, #504; served today at the question\'s own page (M-16)',
  main: () => `${recHead()}
${account([eQuestion({ answer: 'should_have_been' }), eWithheld()])}` })

// ── M-27 · her language and its direction ────────────────────────────────
def('M-27.a', { family: 'api', title: 'Report status: given to an owner', build: 'owed: #522, #535', lang: 'en-XA', pseudo: true,
  headNotes: V('V-12', 'in a reviewed language the standing line is hers too, so it is pseudo-localised here; the floor tool cannot recognise a pseudo-localised registered sentence and reports A-13 on this page', 'M-27.a draws a page in a reviewed language with pseudo-localised text, the standing line included, because the safety sentences are rendered in her language where a reviewed version exists (rulings 187, 214, 348) and the line must be shown to reflow at 140 per cent of its length. The floor tool compares the first words with the English register and so reports A-13 on this one page. The line is first, its numbers dial; the failure is the instrument\'s, and it is carried here rather than hidden by keeping the line in English.'),
  what: 'Pseudo-localised: every sentence of M-11.d, each letter marked and the length padded by 40 per cent, so that nothing a reviewed translation does can clip at 320 pixels. No translation is written.',
  main: routedPage })
def('M-27.b', { family: 'api', title: 'Report status: given to an owner', build: 'owed: #522, #535; H-25 is his',
  main: () => `${H('H-25', { attrs: 'lang="en"' })}
${R('R-45', 'how a link\'s holder comes to her language is not ruled; no language control is drawn; this page is in English for want of a reviewed version')}
${routedPage()}` })
def('M-27.c', { family: 'web', title: 'If someone may be in danger, call 911 now', build: 'ruled (348), not built; H-26 is his',
  main: () => `<section class="band" aria-labelledby="df2-h">
  ${W('P-DF-H', {}, { tag: 'h1', attrs: 'id="df2-h" tabindex="-1" data-focus-on-load' })}
  <div lang="en">${H('H-26')}</div>
  <div lang="en-XA" data-pseudo-block>${esc('[his sentence: the emergency message shown in two languages]')}</div>
  <p class="markline">${mark()}</p>
</section>
${R('R-45', 'ruling 348: a word in another language that trips the tripwire brings up the message in both languages, under a DRAFT mark; each block carries its own lang; the numbers come before both')}
${P('P-DF-RULE', { pcls: 'dim' })}` })
def('M-27.d', { family: 'api', title: 'Report status: given to an owner', build: 'owed: #522', dir: 'rtl',
  what: 'Right to left: the same page mirrored by one attribute on its root (dir="rtl"); the sheet has no second copy. Numbers stay left to right. The words are English here, because no right-to-left text may be written by a designer.',
  main: routedPage })

// ── M-28 · the route to a named human ────────────────────────────────────
def('M-28.a', { family: 'api', title: 'Report status: given to an owner', build: 'ruled (206), owed: #528; H-29 is his', routeFocus: true,
  routeNote: R('R-43', 'ruling 206: every member page carries a route to ask; the placeholder stands once, in the same place on every page of this variant, after the page and never before the standing line'),
  what: 'The route to a named human stands at the foot of every page of this variant, in the same place. Focus is placed on it here so it can be seen.',
  go: [['M-28.b', 'where it leads']], main: routedPage })
def('M-28.b', { family: 'api', title: 'Ask a named human', build: 'owed: #528 (not drawn in this round)',
  main: () => `${H('H-29', { tag: 'h1' })}
${R('R-43', 'the request itself and its answer belong to issue #528 and are not drawn in this round: the route stops here')}` })

export const STATES = S
function byIdLater(id) { return S.find((x) => x.id === id).main }
