/* ui.js — variant 2, "the owed lanes". One set of pure render functions
   (data -> HTML string), used twice: by build.mjs to write every frame of
   appendix A, and by the live room (index.html) in the browser. One source,
   so a frame and the live room cannot say two different things.

   Every sentence about safety, consent, privacy, a right, an appeal or a
   promise comes from SENT (read out of BRIEF.md at build time, verbatim) or
   is a placeholder H-n. Words written here are BUILDER'S: routine labels,
   confirmations and errors, each inside a card that wears "DRAFT, not locked".
   Fictional data only (appendix C of the brief). */
(function (G) {
  'use strict'
  const SENT = G.SENT
  const ME = { handle: 'dean-rivera', display_name: 'Dean Rivera', seat: 'Meridian Ridge · Dean Rivera' }
  const OTHER = { handle: 'ops-lead', display_name: 'Operations Lead', seat: 'Meridian Ridge · Operations Lead' }

  const esc = (s) => String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;')
  const mono = (s) => `<span class="mono">${esc(s)}</span>`
  const raw = (html) => ({ html })

  // a seated (S) or draft (D) sentence, verbatim, slots filled from the record
  function W(key, vals, tag, attrs) {
    const t = SENT[key]
    if (t == null) throw new Error('no sentence ' + key)
    const parts = t.split(/\$\{[^}]*\}|\{[^}]*\}/)
    let out = esc(parts[0])
    for (let i = 1; i < parts.length; i++) {
      const v = (vals || [])[i - 1]
      out += v && v.html !== undefined ? v.html : esc(v)
      out += esc(parts[i])
    }
    tag = tag || 'span'
    return `<${tag} data-words="${key}"${attrs ? ' ' + attrs : ''}>${out}</${tag}>`
  }
  // a seated value that is one of a code expression's literals (S-18)
  const lit = (key, text, tag, attrs) => `<${tag || 'span'} data-words="${key}"${attrs ? ' ' + attrs : ''}>${esc(text)}</${tag || 'span'}>`
  // his sentence, not yet written: the placeholder exactly, then an optional raw wire word
  function H(n, extra, tag, attrs) {
    const key = 'H-' + n
    const t = SENT[key]
    if (t == null) throw new Error('no placeholder ' + key)
    tag = tag || 'span'
    return `<${tag} data-words="${key}"${attrs ? ' ' + attrs : ''}>${esc(t)}${extra ? ' ' + extra : ''}</${tag}>`
  }
  const MARK = () => `<p class="exportnote" data-words="D-15">${esc(SENT['D-15'])}</p>`
  const SEAL_D16 = () => ` <small data-words="D-16">${esc(SENT['D-16'])}</small>`
  // a register point met in place: one quiet line, or a block that holds what it marks
  const REG = (n, lead) => `<p class="exportnote" data-register="R-${n}">FOR THE FOUNDER'S REGISTER R-${n} · ${lead}</p>`
  const REGBLOCK = (n, lead, inner) => `<div data-register="R-${n}"><p class="exportnote">FOR THE FOUNDER'S REGISTER R-${n} · ${lead}</p>${inner}</div>`
  const NOWIRE = (inner, tag) => `<${tag || 'span'} data-wire="none">${inner}</${tag || 'span'}>`

  // ───────────────────────── the shell ─────────────────────────
  // The member surface's standing line, as the console carries it today
  // (router.tsx renders <SafetyLine/> above every route). Its words are the
  // member's, verbatim from SafetyLine.tsx; its face here is the console's
  // own .safety rule, because a prototype may hold no palette but the
  // console's (R-32).
  function strips() {
    return `<div class="safety" role="note" aria-label="Emergency guidance"><b>Emergency?</b> Call <b><a href="tel:911">911</a></b> now, or Campus Safety at <b><a href="tel:555-0199">555-0199 (demo)</a></b>. This page never waits on AI for an emergency. <a href="emergency-help.html">Is this an emergency?</a></div>
<div class="sandbox">${W('S-01', [], 'span').replace('SANDBOX', '<b>SANDBOX</b>')}</div>`
  }

  // the masthead: wordmark, the seat string the server states, and (R-1) the
  // sign-out control reachable by keyboard from the seat's name
  function mast(seat, o) {
    o = o || {}
    const label = seat === 'error' ? 'the seat could not be read' : seat ? seat.seat : 'no operator signed in'
    const out = seat && seat !== 'error' && o.signout
      ? ` <button type="button" class="ghost" data-signout${o.sending ? ' aria-disabled="true"' : ''} aria-describedby="${o.p || 'm'}-so-note">${o.sending ? 'Signing out…' : 'Sign out'}</button>`
      : ''
    const note = out ? `<p class="escmeta" id="${o.p || 'm'}-so-note">${H(73)}</p>` : ''
    return `<header class="mast"><span class="wordmark">LIBRATION</span><span><span class="meta">${esc(label)}</span>${out}</span></header>${note}`
  }

  // the built sign-in card (ConsoleShell.tsx SignIn), unchanged
  function signin(p, o) {
    o = o || {}
    const st = o.state || 'idle'
    return `<section class="card signin" aria-labelledby="${p}-si-h"><h3 id="${p}-si-h" tabindex="-1">Sign in to the console</h3>
${st === 'refused' ? '<p class="refused" role="status">The handle and password did not match an active seat.</p>' : ''}
${st === 'failed' ? '<p class="refused" role="status">The sign-in could not be sent. Please try again.</p>' : ''}
<form data-signin="${p}"><label for="${p}-handle">Operator handle</label><input id="${p}-handle" name="handle" autocomplete="username" value="${esc(o.handle || '')}"${st === 'sending' ? ' disabled' : ''}>
<label for="${p}-pw">Password</label><input id="${p}-pw" name="password" type="password" autocomplete="current-password"${st === 'sending' ? ' disabled' : ''}>
<button type="submit" class="fill">${st === 'sending' ? 'Signing in…' : 'Sign in'}</button></form></section>`
  }

  // ───────────────────────── the ceremony ─────────────────────────
  // The hold, structured exactly as Escalations.tsx builds it, with one
  // change marked R-30: an unarmed hold is aria-disabled (still focusable)
  // and a line tied to it says, in text, what is missing.
  function hold(o) {
    const wid = `${o.p}-weight`, mid = `${o.p}-miss`
    const unarmed = !o.armed || o.sending
    const desc = [o.whoId, wid, !o.armed && !o.sending ? mid : null].filter(Boolean).join(' ')
    const btn = `<button type="button" class="fill signhold${o.holding ? ' holding' : ''}" data-ceremony="hold" data-hold="${o.p}" aria-describedby="${desc}"${unarmed ? ' aria-disabled="true"' : ''}${o.latchOn ? ' data-latched' : ''}>${o.label}<small>${o.small}</small><span class="holdring" data-safety-motion aria-hidden="true"></span></button>`
    const note = `<p class="wnote" id="${wid}"><b>${o.cons}</b> ${W('S-05b')}<span class="wmeta">${o.wmeta}</span></p>`
    const miss = !o.armed && !o.sending
      ? `<div class="exportnote" data-register="R-30">FOR THE FOUNDER'S REGISTER R-30 · <span id="${mid}">not armed — ${esc(o.missing)}</span></div>`
      : ''
    const latch = o.latchOffer ? latchToggle(o.p, o.latchOn) : ''
    return `<div class="actrow">${btn}${note}</div>${miss}${latch}`
  }
  // R-29: one equally deliberate route for an operator who cannot sustain a
  // press. It never removes the hold: the ring still runs its 900ms, and a
  // second, separate activation is still needed to commit.
  function latchToggle(p, on) {
    return REGBLOCK(29, 'a second route through the same hold, for an operator who cannot keep a key or a pointer pressed',
      `<p><button type="button" class="ghost" data-latch="${p}" aria-pressed="${on ? 'true' : 'false'}" aria-describedby="${p}-latch-how">Hold without keeping a key pressed</button></p>
<p class="escmeta" id="${p}-latch-how">When this is on, one press starts the ring and it fills over the same 900ms on its own. When it is full, the hold asks for one more press to commit. Escape, Tab or a click elsewhere stops it, and nothing is sent.</p>`)
  }
  const status = (p, html, cls) => `<p class="${cls || 'terms'}" role="status" id="${p}-res" tabindex="-1">${html}</p>`
  const refusal = (p, html) => `<p class="refused" role="status" id="${p}-res" tabindex="-1">${html}</p>`

  const SESSION_SENTENCE = 'this seat has no witnessed session — an operator must sign in. This refusal does not say whether a session was absent, expired, or forged, deliberately.'
  function sessionEnded(p) {
    return refusal(p, `${esc(SESSION_SENTENCE)} Your typed words are still here; nothing was recorded.`) + signin(p + '-si')
  }
  function unknownOutcome(p, what, reread) {
    return status(p, `${esc(what)} was sent and no reply came, so this screen does not know whether it was recorded. It does not offer to send it again until the read below says what the record holds.`, 'refused')
      + `<p><button type="button" class="quiet" data-reread="${p}">${esc(reread)}</button></p>`
  }

  // a field: a visible label tied by for, required said in text, refusal tied by describedby
  function field(p, f) {
    const id = `${p}-${f.name}`
    const inv = f.invalid ? ` aria-invalid="true" aria-describedby="${f.invalid}"` : ''
    const dis = f.disabled ? ' disabled' : ''
    const req = f.required === false ? ' (optional)' : ' (required)'
    let ctl
    if (f.type === 'select') {
      ctl = `<select class="reasonin" id="${id}" name="${f.name}" data-field="${f.name}"${inv}${dis}><option value="">${esc(f.empty || 'Choose one')}</option>${f.options.map((o) => `<option value="${esc(o)}"${f.value === o ? ' selected' : ''}>${esc(o)}</option>`).join('')}</select>`
    } else {
      ctl = `<input class="reasonin${f.monoIn ? ' mono' : ''}" id="${id}" name="${f.name}" data-field="${f.name}"${f.type ? ` type="${f.type}"` : ''} value="${esc(f.value || '')}" autocomplete="off"${f.max ? ` maxlength="${f.max}"` : ''}${inv}${dis}>`
    }
    return `<label class="reasonlabel" for="${id}">${f.label}${req}</label>${ctl}${f.after || ''}`
  }
  function radios(p, name, legend, opts, value, disabled) {
    return `<fieldset><legend class="reasonlabel">${legend}</legend>${opts.map((o) => {
      const id = `${p}-${name}-${o.v}`
      return `<div><input type="radio" id="${id}" name="${p}-${name}" value="${esc(o.v)}" data-field="${name}"${value === o.v ? ' checked' : ''}${disabled ? ' disabled' : ''}><label for="${id}">${o.label}</label></div>`
    }).join('')}</fieldset>`
  }

  // what the act's phase does to its fields and its hold
  const sending = (ph) => ph === 'sending'
  const visible = (s) => /\S/.test(s || '')

  // ───────────────────────── FIXTURES (appendix C) ─────────────────────────
  const APPEALS = [
    { id: 'ap-0105', kind: 'coverage', card: 'c-ap-0105', held: 'dean-rivera', state: 'routed', age: '4m', overlay: 'engaged',
      words: 'There is a smell of gas on level 2 of Aspen Hall and no one has warned us.', where: 'Aspen Hall, level 2', when: 'now' },
    { id: 'ap-0104', kind: 'coverage', card: 'c-ap-0104', held: null, state: 'opened', age: '2d', overlay: 'none',
      words: 'I was not warned that Loop Hall was closed.', where: 'Loop Hall', when: 'Thursday' },
    { id: 'ap-0102', kind: 'coverage', card: 'c-ap-0102', held: 'dean-rivera', state: 'routed', age: '1d', overlay: 'none',
      words: 'I live on level 2 of Aspen Hall. The lift was out on Friday evening and nobody told me. Tam on my floor got a text. I did not, and I waited at the lift for an hour.', where: 'Aspen Hall, level 2', when: 'Friday evening' },
    { id: 'ap-0103', kind: 'handling', card: 'c-cedar-stair', report: 'rpt-2188', held: 'r-okafor', state: 'routed', age: '5h', overlay: 'none',
      words: 'Your page says the fix held. The stair light in Cedar Library is still out.' },
    { id: 'ap-0101', kind: 'handling', card: 'c-aspen-north', report: 'rpt-2207', held: 'dean-rivera', state: 'routed', age: '3h', overlay: 'none',
      words: 'The north entrance of Aspen Hall is on campus. I use that ramp every day and the door has been locked since Thursday. Saying this is not the campus’s to fix is wrong.' },
    { id: 'ap-0106', kind: 'handling', card: 'c-aspen-door2', report: 'rpt-2231', held: 'dean-rivera', state: 'routed', age: '2h', overlay: 'none', contestsMe: true,
      words: 'The door was marked fixed and it is not.' },
  ]
  const HANDOFFS = [
    { id: 'he-0203', card: 'c-loop-0203', origin: '50m', due: '01:35', owner: 'loop-night', status: 'disabled', phase: 'awaiting_human', next: '02:20' },
    { id: 'he-0204', card: 'c-loop-0204', origin: '40m', due: '01:46', owner: null, status: 'unassigned', phase: 'manual_required', missed: '12m', page: 'unconfigured_contact' },
    { id: 'he-0202', card: 'c-loop-0202', origin: '31m', due: '01:54', owner: 'r-okafor', status: 'active', phase: 'awaiting_human' },
    { id: 'he-0201', card: 'c-loop-0201', origin: '6m', due: '02:14', owner: null, status: 'unassigned', phase: 'awaiting_human' },
  ]
  const FOLLOWUPS = [
    { ref: 'loop-wren', high: true, reason: 'channel_failed' },
    { ref: 'loop-okafor', reason: 'unreached_timeout', taken: 'ops-lead', since: '25m' },
    { ref: 'loop-nadia', reason: 'endpoint_suppressed' },
    { ref: 'loop-tam', reason: 'unreached_timeout', taken: 'loop-night', since: '30m', left: true },
  ].concat([5, 6, 7, 8, 9, 10, 11, 12].map((n) => ({ ref: `loop-res-${String(n).padStart(2, '0')}`, reason: 'unreached_timeout' })))
  FOLLOWUPS.forEach((f, i) => { f.task = `t-${4101 + i}`; f.age = '40m' })
  const NOTICE = { id: 'n-cadwell-0412', desk: 'seat-loop-desk', urgency: 'urgent' }

  // ───────────────────────── a lane ─────────────────────────
  // a card in the Escalations grammar: the section, its name (visible in this
  // variant: R-2), the mark, its register lines, the count line, its rows.
  function lane(o) {
    const name = o.nameHtml
    let body = ''
    if (o.loading) return '' // LOADING IS NOTHING
    if (o.unreadable) body = `<p class="escrefused" role="status" id="${o.p}-res" tabindex="-1"><b>${o.unreadable.lead}</b> — ${o.unreadable.why}</p>`
    else if (o.calm) body = `<p class="esccalm">${o.calm}</p>`
    else body = `<div class="card esccard">${o.top || ''}<div class="escwhat" id="${o.p}-count" tabindex="-1">${o.count}</div>${o.rows.join('')}</div>`
    return `<section class="escalations" aria-labelledby="${o.p}-name" id="${o.p}"><h3 id="${o.p}-name" tabindex="-1">${name}</h3>${o.bare ? '' : MARK()}${o.bare ? '' : (o.regs || []).join('')}${o.result || ''}${body}</section>`
  }

  // ───────────────────────── (a) THE APPEALS ─────────────────────────
  const OUTCOMES = [['covered', 9, 'D-04', 'D-08'], ['should_have_been', 10, 'D-05', 'D-09'], ['correctly_not_covered', 11, 'D-06', 'D-10'], ['record_expired', 12, 'D-07', 'D-11']]
  function appealCard(o) {
    const regs = [REG(3, 'this card is a screen for the answering seat, decided on 22 November beyond ruling 252; he may strike it'),
      REG(7, 'her words stand whole in a well, with his lead saying whose they are; nothing summarises them'),
      REG(22, 'each row keeps the drawn door, “Open the case-room”, and the ?card= address')]
    return lane({
      p: o.p, nameHtml: H(1), regs, result: o.result, loading: o.loading, unreadable: o.unreadable, bare: o.bare,
      calm: o.calm ? H(2) : null,
      count: `${mono(String(o.rows ? o.rows.length : 0))} ${H(3)} ${mono('· live emergency holds lead, then oldest first')}`,
      rows: o.rows || [],
    })
  }
  function kickFor(a, me) {
    if (!me) return H(6)
    if (a.held === me.handle) return H(4)
    if (a.held) return H(5)
    return H(6)
  }
  function appealRow(a, o) {
    const p = o.p, me = o.me
    const loud = a.overlay !== 'none'
    const who = `<div class="escwho" id="${p}-who">${esc(a.id)} · ${a.kind === 'handling' ? `concerns.report_id ${esc(a.report)}` : 'concerns.uncovered_claim'}</div>`
    const why = `<div class="escwhy">${H(8, '', 'p')}<blockquote class="well"><p>${esc(a.words)}</p></blockquote>${a.kind === 'coverage'
      ? `<div class="kv"><span class="k mono">where</span><span class="v">${esc(a.where)}</span></div><div class="kv"><span class="k mono">when</span><span class="v">${esc(a.when)}</span></div>` : ''}</div>`
    const meta = `<div class="escmeta">${a.held ? `held by ${mono(a.held)}` : `held by nobody · ${mono('held_by: null')}`} · state ${mono(a.state)} ${W('S-22')} ${mono(a.age)}${loud ? ` · ${mono('overlay: ' + a.overlay)}` : ''}</div>`
    const emergency = loud ? H(30, '', 'p', 'class="escwhy"') : ''
    const clock = o.clock || ''
    const door = `<p class="escmeta"><a class="quiet" href="index.html?card=${esc(a.card)}#card">Open the case-room</a> ${mono(a.card)}</p>`
    return `<div class="esc${loud ? ' high' : ''}" id="${p}" tabindex="-1">${`<div class="esckick">${kickFor(a, me)}${loud ? ' · ' + mono('overlay: ' + a.overlay) : ''}</div>`}${who}${why}${emergency}${meta}${clock}${o.extra || ''}${door}${o.act || ''}</div>`
  }

  // her page, quoted as she reads it (R-8), for a coverage outcome
  function herPage(a, outcome, policy) {
    const row = OUTCOMES.find((x) => x[0] === outcome)
    if (!row) return ''
    const first = a.held ? W('D-01') : W('D-02')
    const fillOutcome = row[2] === 'D-07' ? W('D-07', [raw(policy ? mono(policy) : mono('{policy}'))]) : W(row[2])
    return REGBLOCK(8, 'what her page will say for this answer, quoted as her page shows it; the typed reason never appears there',
      `<div class="well herpage"><p>${first}${SEAL_D16()}</p><p>${W('D-03', [raw(fillOutcome)])}${SEAL_D16()}</p><p>${W(row[3])}${SEAL_D16()}</p></div>`)
  }

  // AP-3 · the answer to the coverage question
  function answerAct(a, st) {
    const p = st.p
    if (st.phase === 'noseat') return `<div class="escact">${W('D-17', [raw(H(31))], 'p', 'class="unsigned"')}</div>`
    const ph = st.phase, v = st.values || {}
    const dis = sending(ph)
    const opts = OUTCOMES.map(([w, h]) => ({ v: w, label: H(h, mono(w)) }))
    let html = radios(p, 'outcome', `${mono('outcome')} (required — nothing is chosen for you)`, opts, v.outcome, dis)
    if (v.outcome === 'record_expired') {
      html += field(p, { name: 'policy', label: H(23), value: v.policy, disabled: dis, monoIn: true, invalid: ph === 'refused-policy' ? `${p}-res` : null })
      html += REG(16, `${mono('retention policies · no read lists them on this seat — not yet on the wire')}; the name is typed and the store checks it`)
    }
    if (v.outcome) html += herPage(a, v.outcome, v.policy)
    html += field(p, { name: 'reason', label: H(18), value: v.reason, disabled: dis })
    if (v.outcome) html += `${H(19, '', 'p', 'class="terms"')}${H(20, '', 'p', 'class="terms"')}`
    const missing = !v.outcome && !visible(v.reason) ? 'choose an outcome and type the reason'
      : !v.outcome ? 'choose an outcome' : v.outcome === 'record_expired' && !visible(v.policy) ? (visible(v.reason) ? 'type the policy name' : 'type the policy name and the reason')
        : !visible(v.reason) ? 'type the reason' : null
    if (ph === 'unknown') return `<div class="escact" data-act-root="${p}" data-act="answer" data-appeal="${a.id}">${html}${unknownOutcome(p, 'The answer', 'Read the appeals again')}</div>`
    html += hold({ p, whoId: `${st.rowP}-who`, label: H(24), small: H(25), cons: H(21), wmeta: `${esc('appeal.answered · staged under the session’s seat · the body carries no name')}`,
      armed: !missing, missing, holding: ph === 'holding', sending: dis, latchOffer: st.latchOffer, latchOn: st.latchOn })
    if (ph === 'sending') html += status(p, 'Sending the answer. No reply yet; nothing is shown as recorded until the reply comes.')
    if (ph === 'refused-answered') html += refusal(p, H(32))
    if (ph === 'refused-policy') html += refusal(p, esc(st.msg))
    if (ph === 'refused-list') html += refusal(p, 'the answer was refused (422)')
    if (ph === 'flat-miss') html += refusal(p, esc('no appeal is readable for that id from this seat — it may not exist or may belong to another campus. This refusal does not say which, deliberately.'))
    if (ph === 'session-ended') html += sessionEnded(p)
    return `<div class="escact" data-act-root="${p}" data-act="answer" data-appeal="${a.id}">${html}</div>`
  }

  // AP-4 · a contested handling: three answers decided in substance, not on the wire (R-4)
  function handlingAct(a, st) {
    const p = st.p, v = st.values || {}, ph = st.phase
    if (ph === 'noseat') return `<div class="escact">${W('D-17', [raw(H(31))], 'p', 'class="unsigned"')}</div>`
    const opts = [['stands', 13], ['wrong', 14], ['expired', 15]].map(([w, h]) => ({ v: w, label: H(h) }))
    let inner = NOWIRE(radios(p, 'answer', 'the three answers decided in substance (required — nothing is chosen for you)', opts, v.answer), 'div')
    if (v.answer === 'expired') inner += field(p, { name: 'policy', label: H(23), value: v.policy, monoIn: true })
    if (v.answer) {
      const her = v.answer === 'stands' ? `<p>${H(16)}</p>` : v.answer === 'wrong' ? `<p>${H(17)}</p>`
        : `<p>${W('D-03', [raw(W('D-07', [raw(v.policy ? mono(v.policy) : mono('{policy}'))]))])}${SEAL_D16()}</p><p>${W('D-11')}${SEAL_D16()}</p>`
      inner += REGBLOCK(8, 'what her page will say for this answer, quoted as her page will show it', `<div class="well herpage"><p>${W('D-01')}${SEAL_D16()}</p>${her}</div>`)
    }
    inner += field(p, { name: 'reason', label: H(18), value: v.reason })
    if (v.answer) inner += `${H(19, '', 'p', 'class="terms"')}${H(20, '', 'p', 'class="terms"')}`
    const missing = !v.answer ? (visible(v.reason) ? 'choose an answer' : 'choose an answer and type the reason') : v.answer === 'expired' && !visible(v.policy) ? 'type the policy name' : !visible(v.reason) ? 'type the reason' : null
    inner += hold({ p, whoId: `${st.rowP}-who`, label: H(24), small: H(25), cons: H(21), wmeta: 'appeal.answered · an answer the route does not admit today', armed: !missing, missing, holding: ph === 'holding' })
    return `<div class="escact" data-act-root="${p}" data-act="handling" data-appeal="${a.id}">${REGBLOCK(4, `the route admits the four coverage outcomes and no other (${mono('console_api.py 2930-2931')}); these three are decided in substance and their words are his`, inner)}</div>`
  }

  // AP-5 · taking over an appeal another seat holds (R-5: no route records it)
  function takeoverAct(a, st) {
    const p = st.p, v = st.values || {}, ph = st.phase
    if (ph === 'offered') {
      return `<div class="escact">${REGBLOCK(5, 'no route records a take-over today; any seat’s answer is accepted', `<p><button type="button" class="quiet" aria-expanded="false" aria-controls="${p}-panel" data-disclose="${p}">${H(26, mono('act'))}</button></p>`)}</div>`
    }
    let inner = `<p><button type="button" class="quiet" aria-expanded="true" aria-controls="${p}-panel" data-disclose="${p}">${H(26, mono('act'))}</button></p><div id="${p}-panel">`
    inner += field(p, { name: 'reason', label: H(26, mono('reason question')), value: v.reason, disabled: ph === 'sending' })
    if (visible(v.reason) || ph === 'ready') {
      inner += `<p class="terms">${a.held ? `The seat that holds it now, ${mono(a.held)}, would no longer hold it.` : 'Nobody holds it now.'} Her page names no seat, before or after:</p>`
      inner += REGBLOCK(8, 'her page, as it reads before and after', `<div class="well herpage"><p>${a.held ? W('D-01') : W('D-02')}${SEAL_D16()}</p></div>`)
    }
    const missing = visible(v.reason) ? null : 'type the reason'
    inner += hold({ p, whoId: `${st.rowP}-who`, label: H(26, mono('hold')), small: `taken by ${esc(ME.display_name)} · reason required · sealed`, cons: H(27), wmeta: 'appeal.held_by · not on the wire today', armed: !missing, missing })
    if (ph === 'refused-contested') inner += refusal(p, H(7))
    if (ph === 'refused-meanwhile') inner += refusal(p, 'This appeal was answered while you were typing, so the re-read no longer lists it. Your reason was not sent anywhere.')
    inner += '</div>'
    return `<div class="escact" data-act-root="${p}" data-act="takeover">${REGBLOCK(5, 'no route records a take-over today; any seat’s answer is accepted', NOWIRE(inner, 'div'))}</div>`
  }

  // ───────────────────────── OA-12 · the emergency handoffs ─────────────────────────
  function handoffCard(o) {
    const regs = [REG(17, 'this card, its place in the room, and when a row may be amber, are not ruled; refusals arrive as {code, message} objects and the build needs a reader for them')]
    return lane({
      p: o.p, nameHtml: H(57), regs, result: o.result, loading: o.loading, unreadable: o.unreadable, bare: o.bare,
      calm: o.calm ? H(58) : null,
      top: o.many ? `${H(66, '', 'p', 'class="escwhy"')}<p class="escmeta">${W('S-71')} (ruling 128)</p>` : '',
      count: `${mono(String((o.rows || []).length))} ${H(59)} ${mono(o.more ? '· first page of 50 · next_cursor present · more exist' : '· oldest first · this page holds all')}`,
      rows: (o.rows || []).concat(o.more ? [`<p class="escmeta">The read says there are more than this page holds. ${'<button type="button" class="quiet" data-more>Read the next page</button>'}</p>`] : []),
    })
  }
  function handoffRow(h, o) {
    const p = o.p
    const loud = !!h.missed
    const kick = h.missed ? H(63) : h.status === 'disabled' ? H(62) : h.status === 'active' ? H(61) : H(60)
    const who = `<div class="escwho" id="${p}-who">${esc(h.id)} · ${esc(h.card)}</div>`
    const phase = `<div class="escwhy">${mono('phase: ' + h.phase)}${h.page ? ' · ' + mono('page_status: ' + h.page) : ''}${h.recovery ? ' · ' + mono('recovery_pending: true') : ''}</div>`
    const owner = h.owner ? `owner ${mono(h.owner)} · ${mono('owner_status: ' + h.status)}` : `owner ${mono('owner_status: unassigned')}`
    const meta = `<div class="escmeta">${owner} · origin ${mono(h.origin)} ago · first due ${mono(h.due)}${h.missed ? ` · first deadline missed ${mono(h.missed)} ago` : ''}</div>`
    const recov = h.recovery ? `<p class="escmeta">A human had confirmed this handoff; the record now marks ${mono('recovery_pending: true')}, so it is open again.</p>` : ''
    return `<div class="esc${loud ? ' high' : ''}" id="${p}" tabindex="-1">${`<div class="esckick">${kick}${loud ? ' · ' + mono('first_deadline_missed_at') : ''}</div>`}${who}${phase}${meta}${recov}${o.act || ''}</div>`
  }
  function claimAct(h, st) {
    const p = st.p, ph = st.phase, v = st.values || {}
    if (ph === 'noseat') return `<div class="escact">${W('D-17', [raw(H(67))], 'p', 'class="unsigned"')}</div>`
    const dis = sending(ph)
    let html = field(p, { name: 'reason', label: H(64, mono('reason question')), value: v.reason, disabled: dis, max: 512 })
    const missing = visible(v.reason) ? null : 'type the reason'
    if (ph === 'result-not-confirmed') {
      return `<div class="escact" data-act-root="${p}" data-act="claim" data-episode="${h.id}">${html}${refusal(p, `The claim’s result is not confirmed. The same request, ${mono(st.rid || 'rq-7d41')}, can be sent again: the record applies it once, however many times it arrives.`)}<p><button type="button" class="quiet" data-replay="${p}">Send the same request again</button> <button type="button" class="ghost" data-reread="${p}">Read the handoffs again</button></p></div>`
    }
    html += hold({ p, whoId: `${st.rowP}-who`, label: H(64, mono('hold label')), small: H(64, mono('accountability line')), cons: H(65), wmeta: `emergency_handoff.claim · request id ${esc(st.rid || 'rq-7d41')} kept for a retry`,
      armed: !missing, missing, holding: ph === 'holding', sending: dis })
    if (ph === 'sending') html += status(p, 'Sending the claim. No reply yet.')
    if (ph === 'refused-owned') html += refusal(p, `${esc('This handoff already has an active owner.')} The re-read shows ${mono(st.owner || 'r-okafor')} owns it.`)
    if (ph === 'refused-no-task') html += refusal(p, esc('This handoff no longer has an open task to claim.'))
    if (ph === 'flat-miss') html += refusal(p, esc('No handoff record is available.'))
    if (ph === 'session-ended') html += sessionEnded(p)
    return `<div class="escact" data-act-root="${p}" data-act="claim" data-episode="${h.id}">${html}</div>`
  }

  // ───────────────────────── (c) THE LAST INCH, with taking ─────────────────────────
  // The built surface, unchanged in every sentence it has. What this variant
  // adds (R-18, not on the wire): who has a follow-up and since when, the
  // take act, and its reading that the close stands on a row this seat has
  // taken (so an outage of many is a list of single takes, not many wells).
  function lastInch(o) {
    if (o.loading) return ''
    const p = o.p
    const regs = [REG(18, 'who has a follow-up, since when, and the take act are not on the wire; this variant reads the close as standing on a row the seat has taken')]
    let body
    if (o.unreadable) body = `<p class="escrefused" role="status" id="${p}-res" tabindex="-1"><b>${W('S-24', [], 'span')}</b> — ${o.unreadable}</p>`
    else if (o.calm) body = W('S-29', [], 'p', 'class="esccalm"')
    else body = `<div class="card esccard"><div class="escwhat" id="${p}-count" tabindex="-1">${esc(String(o.rows.length))} ${W('S-23')}</div>${o.rows.join('')}</div>`
    return `<section class="escalations" aria-labelledby="${p}-name" id="${p}">${W('S-28', [], 'h3', `id="${p}-name" tabindex="-1"`)}${o.calm || o.unreadable ? '' : MARK()}${o.calm || o.unreadable ? '' : regs.join('')}${o.result || ''}${body}</section>`
  }
  function fuRow(f, o) {
    const p = o.p
    const whyKey = 'S-' + { unreached_timeout: 31, endpoint_suppressed: 32, channel_failed: 33 }[f.reason]
    let holder
    if (f.taken && f.left) holder = REGBLOCK(18, H(69) + ' ' + NOWIRE(`${mono(f.taken)} · since ${mono(f.since)} · ${mono('left the directory')}`), '<p class="escmeta">The seat that took it has left the directory. Nobody present has it.</p>')
    else if (f.taken) holder = REG(18, H(69) + ' ' + NOWIRE(`${mono(f.taken)} · since ${mono(f.since)}`))
    else if (o.pastTime) holder = REG(18, H(72) + ' ' + NOWIRE(mono('untaken past the campus’s time')))
    else holder = REG(18, H(68))
    return `<div class="esc${f.high ? ' high' : ''}" id="${p}" tabindex="-1">${lit('S-18', f.high ? 'high need · unreached' : 'unreached', 'div', 'class="esckick"')}<div class="escwho" id="${p}-who">${esc(f.ref)}</div>${W(whyKey, [], 'div', 'class="escwhy"')}<div class="escmeta">${W('S-19')} ${mono(NOTICE.desk)} · ${mono(NOTICE.urgency)} ${W('S-22')} ${mono(f.age)}</div>${MARK()}${holder}${o.act || ''}</div>`
  }
  // FU-2 · the take act: one recorded act, the hold alone (the built precedent
  // for an act with no reason: Dispatch.tsx 241-245)
  function takeAct(f, st) {
    const p = st.p, ph = st.phase
    if (ph === 'noseat') return `<div class="escact">${W('S-12', [], 'p', 'class="unsigned"')}</div>`
    let inner = hold({ p, whoId: `${st.rowP}-who`, label: `Hold to ${H(70)}`, small: `taken by ${esc(ME.display_name)} · sealed`, cons: H(71), wmeta: 'a name on the task — not a reach, and not a close',
      armed: true, holding: ph === 'holding', sending: sending(ph) })
    if (ph === 'sending') inner += status(p, 'Sending. No reply yet.')
    if (ph === 'refused-taken') inner += refusal(p, `A colleague took it first: ${mono(st.by || 'ops-lead')}, ${mono('1m')} ago. Nothing was recorded for this seat.`)
    if (ph === 'session-ended') inner += sessionEnded(p)
    if (ph === 'unknown') inner = unknownOutcome(p, 'The take', 'Read the last inch again')
    return `<div class="escact" data-act-root="${p}" data-act="take" data-task="${f.task}">${REGBLOCK(18, 'the take act has no route today', NOWIRE(inner, 'div'))}</div>`
  }
  // FU-3 / the built close act, every word as Escalations.tsx renders it
  function closeAct(f, st) {
    const p = st.p, ph = st.phase, v = st.values || {}
    if (ph === 'noseat') return `<div class="escact">${W('S-12', [], 'p', 'class="unsigned"')}</div>`
    const dis = sending(ph)
    let html = `<label class="reasonlabel" for="${p}-reason">${W('S-13')}</label><input id="${p}-reason" class="reasonin" data-field="reason" value="${esc(v.reason || '')}" autocomplete="off"${dis ? ' disabled' : ''}>`
    const missing = visible(v.reason) ? null : 'type how you reached them'
    html += hold({ p, whoId: `${st.rowP}-who`, label: W('S-14'), small: W('S-15', [ME.display_name]), cons: W('S-16'), wmeta: W('S-17'), armed: !missing, missing, holding: ph === 'holding', sending: dis })
    if (ph === 'refused') html += refusal(p, W('S-30', ['409']))
    return `<div class="escact" data-act-root="${p}" data-act="close" data-task="${f.task}">${html}</div>`
  }

  G.UI = { SENT, ME, OTHER, esc, mono, raw, W, lit, H, MARK, SEAL_D16, REG, REGBLOCK, NOWIRE, strips, mast, signin, hold, status, refusal, sessionEnded, unknownOutcome, field, radios, visible,
    APPEALS, HANDOFFS, FOLLOWUPS, NOTICE, OUTCOMES, lane, appealCard, appealRow, herPage, answerAct, handlingAct, takeoverAct, handoffCard, handoffRow, claimAct, lastInch, fuRow, takeAct, closeAct, SESSION_SENTENCE }
})(typeof window !== 'undefined' ? window : globalThis)
