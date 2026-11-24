/* app.js — the live room (index.html). A small state machine over the same
   components the frames use, with a pretend server whose next reply the
   reviewer chooses. After every act the lane re-reads from that pretend
   record and never patches its own memory; typed words live in state, so a
   re-read never takes a word from an act the operator has not sent. */
(function () {
  'use strict'
  const U = window.UI
  const { esc, mono, H, W, MARK, REG, REGBLOCK, NOWIRE, ME, OTHER } = U
  const params = new URLSearchParams(location.search)
  const S = {
    seat: ME, signout: 'idle', confirm: false, shellNote: '',
    appeals: U.APPEALS.map((a) => ({ ...a })),
    handoffs: U.HANDOFFS.map((h) => ({ ...h })),
    followups: U.FOLLOWUPS.map((f) => ({ ...f })),
    queue: U.QUEUE.map((q) => ({ ...q })),
    acts: {}, results: {}, card: params.get('card'),
    notice: { signed: false, saved: null, inBody: true, withdrawn: false },
  }
  const act = (p, init) => (S.acts[p] = S.acts[p] || { phase: init || 'rest', values: {} })
  const REPLY = () => document.getElementById('reply').value
  const builders = {} // act root id -> () => html, filled at render

  // ── one act, registered so it can re-render alone ──
  function A(p, fn, init) { const st = act(p, init); builders[p] = () => fn(st); return fn(st) }

  function lanes() {
    const seat = S.seat
    const out = []
    if (!seat) {
      const admit = (lead) => ({ lead, why: 'no operator is signed in — this read answers only to a witnessed seat' })
      out.push(U.handoffCard({ p: 'L-ho', unreadable: admit('the emergency handoffs could not be read from this seat') }))
      out.push(U.lastInch({ p: 'L-li', rows: [], unreadable: W('S-25') }))
      out.push(U.appealCard({ p: 'L-ap', unreadable: admit('the appeals could not be read from this seat') }))
    } else {
      // OA-12
      const hrows = S.handoffs.map((h) => U.handoffRow(h, { p: `L-${h.id}`, act: h.status === 'active' ? '' : A(`L-${h.id}-act`, (st) => U.claimAct(h, { ...st, p: `L-${h.id}-act`, rowP: `L-${h.id}`, rid: st.rid || (st.rid = 'rq-' + h.id.slice(3) + 'a') })) }))
      out.push(U.handoffCard({ p: 'L-ho', rows: hrows, many: hrows.length > 1, calm: !hrows.length, result: S.results.ho }))
      // the last inch
      const frows = S.followups.map((f) => {
        let a = ''
        if (f.taken === seat.handle) a = A(`L-${f.task}-close`, (st) => U.closeAct(f, { ...st, p: `L-${f.task}-close`, rowP: `L-${f.task}` }))
        else if (f.taken && !f.left) a = `<div class="escact">${REGBLOCK(18, 'whether this seat may still close or take what a colleague has is not decided; no act is offered', `<p class="escmeta">${mono(f.taken)} has this follow-up.</p>`)}</div>`
        else a = A(`L-${f.task}-take`, (st) => U.takeAct(f, { ...st, p: `L-${f.task}-take`, rowP: `L-${f.task}` }))
        return U.fuRow(f, { p: `L-${f.task}`, me: seat, act: a })
      })
      out.push(U.lastInch({ p: 'L-li', rows: frows, calm: !frows.length, result: S.results.li }))
      // the appeals
      const arows = S.appeals.map((a) => {
        let x = ''
        if (a.contestsMe) x = `<div class="escact">${REGBLOCK(5, 'the record does not say which seat’s act an appeal contests', NOWIRE(`<p class="terms">${H(7)}</p>`, 'div'))}</div>`
        else if (a.held === seat.handle && a.kind === 'coverage') x = A(`L-${a.id}-act`, (st) => U.answerAct(a, { ...st, p: `L-${a.id}-act`, rowP: `L-${a.id}`, latchOffer: true, latchOn: !!S.latch }))
        else if (a.held === seat.handle) x = A(`L-${a.id}-act`, (st) => U.handlingAct(a, { ...st, p: `L-${a.id}-act`, rowP: `L-${a.id}` }))
        else x = A(`L-${a.id}-act`, (st) => U.takeoverAct(a, { ...st, p: `L-${a.id}-act`, rowP: `L-${a.id}` }), 'offered')
        const extra = a.takenNow ? REG(5, NOWIRE(`held by ${mono(a.held)} · since ${mono('0m')}`)) : ''
        return U.appealRow(a, { p: `L-${a.id}`, me: seat, act: x, extra })
      })
      out.push(U.appealCard({ p: 'L-ap', rows: arows, calm: !arows.length, result: S.results.ap }))
    }
    out.push(U.quarantineCalm('L-qa'))
    if (seat) {
      const qrows = S.queue.map((r) => U.queueRow(r, { p: `L-${r.card}`, acts: r.base === 'routing_exception'
        ? A(`L-${r.card}-route`, (st) => U.routeAct(r, { ...st, p: `L-${r.card}-route`, rowP: `L-${r.card}` }), 'offered')
        : r.base === 'triage_review' ? A(`L-${r.card}-ratify`, (st) => U.ratifyAct(r, { ...st, p: `L-${r.card}-ratify`, rowP: `L-${r.card}` }), 'offered') + A(`L-${r.card}-nc`, (st) => U.notCampusAct(r, { ...st, p: `L-${r.card}-nc`, rowP: `L-${r.card}` }), 'offered') : '' }))
      out.push(U.queue({ p: 'L-qu', rows: qrows, calm: !qrows.length, result: S.results.qu }))
      out.push(U.dispatchCalm('L-di'))
    } else {
      out.push(U.queue({ p: 'L-qu', rows: S.queue.map((r) => U.queueRow(r, { p: `L-${r.card}` })), regs: false }))
      out.push(`<section class="dispatch" aria-label="Dispatch — pages and assignments"><p class="escrefused" role="status"><b>the dispatcher lane could not be read from this seat</b> — no operator is signed in</p></section>`)
      out.push(U.signin('L-si', { state: S.signinState }))
    }
    if (S.card) out.push(cardArea())
    return out.join('')
  }

  function cardArea() {
    const c = S.card
    let inner = ''
    const n = S.notice
    if (!S.seat) inner = `<p class="escrefused" role="status"><b>this card could not be read from this seat</b> — no operator is signed in</p>`
    else if (c === 'c-cadwell-main') {
      inner = n.withdrawn
        ? `<div class="card casenote theact">${MARK()}<div class="kicker notekick">${W('S-35')} · urgent</div>${W('S-42', [], 'h4')}<p class="terms">The ledger’s new entry reads ${W('S-38')}.</p></div>`
        : A('L-n', (st) => U.signPanel({ ...st, p: 'L-n', signed: n.signed, saved: n.saved, inBody: n.inBody }), 'empty') + (n.signed ? A('L-w', (st) => U.withdrawAct({ ...st, p: 'L-w' })) : '')
    } else if (c === 'c-aspen-north') {
      inner = U.holdsLane({ p: 'L-hl', card: c, rows: [A('L-rb', (st) => U.rideBackRow({ ...st, p: 'L-rb' }), 'no-ask-askable'), A('L-at', (st) => U.attestRow({ ...st, p: 'L-at' }), 'offered')] }) +
        A('L-wo', (st) => U.workOrder({ ...st, p: 'L-wo' })) + A('L-cx', (st) => U.correctionAct({ ...st, p: 'L-cx' }), 'folded-shut')
    } else if (c === 'c-aspen-route') {
      inner = U.holdsLane({ p: 'L-hl', card: c, rows: [A('L-apo', (st) => U.apologyRow({ ...st, p: 'L-apo' }), 'offered')] }) + A('L-cx', (st) => U.correctionAct({ ...st, p: 'L-cx' }), 'folded-shut')
    } else if (c === 'c-cedar-stair') {
      inner = A('L-re', (st) => U.reopenAct({ ...st, p: 'L-re' })) + A('L-cx', (st) => U.correctionAct({ ...st, p: 'L-cx' }), 'folded-shut')
    } else {
      inner = `<p class="esccalm">This prototype draws no case-room for ${mono(c)}. Every card act is drawn in its frames: <a href="states.html">the list of states</a>.</p>`
    }
    return `<section class="caseroom" aria-labelledby="card-h" id="card"><h3 id="card-h" tabindex="-1">The case-room · ${mono(c)}</h3>${REG(22, 'reached by the ?card= address and the drawn door; no picker')}${inner}</section>`
  }

  function shell() {
    const so = S.signout
    let note = ''
    if (S.confirm) {
      const n = Object.values(S.acts).filter((a) => Object.values(a.values || {}).some((v) => /\S/.test(v || ''))).length
      note = `<div class="card esccard" role="alert" id="L-confirm" tabindex="-1"><p class="terms"><b>Words you typed in ${n} act${n === 1 ? '' : 's'} are not sent.</b> Signing out drops them.</p><p class="actrow"><button type="button" class="quiet" data-so-drop>Sign out and drop them</button> <button type="button" class="ghost" data-so-stay>Stay signed in</button></p></div>`
    }
    return U.mast(S.seat, { p: 'L', signout: true, sending: so === 'sending' }) + note + (S.shellNote || '')
  }

  function render(focusSel) {
    for (const k in builders) delete builders[k]
    document.getElementById('shell').innerHTML = shell()
    document.getElementById('lanes').innerHTML = lanes()
    if (focusSel) { const el = document.querySelector(focusSel); if (el) el.focus() }
  }
  function rerenderAct(p, focusId, sel) {
    if (!builders[p]) return render(focusId ? '#' + CSS.escape(focusId) : null)
    const wrap = document.createElement('div')
    wrap.innerHTML = builders[p]()
    const fresh = wrap.firstElementChild
    const target = fresh.id ? document.getElementById(fresh.id) : document.querySelector(`[data-act-root="${CSS.escape(p)}"]`)
    if (!target) return render(focusId ? '#' + CSS.escape(focusId) : null)
    target.replaceWith(fresh)
    if (focusId) {
      const f = document.getElementById(focusId) || document.querySelector(`[data-hold="${CSS.escape(p)}"]`)
      if (f) { f.focus(); if (sel && f.setSelectionRange) try { f.setSelectionRange(sel[0], sel[1]) } catch (e) { /* not a text field */ } }
    }
  }

  // ── typing and choosing: state first, then the act alone ──
  document.addEventListener('input', (e) => {
    const f = e.target.closest('[data-field]'); if (!f) return
    const root = f.closest('[data-act-root]'); if (!root) return
    const p = root.getAttribute('data-act-root')
    const st = act(p)
    st.values[f.getAttribute('data-field')] = f.value
    if (p === 'L-n' && f.getAttribute('data-field') === 'line' && st.phase !== 'saving') st.phase = 'typed-unsaved'
    if (f.type === 'radio' || f.tagName === 'SELECT') rerenderAct(p, f.id)
    else rerenderAct(p, f.id, [f.selectionStart, f.selectionEnd])
  })

  // ── the pretend server ──
  const wait = (ms) => new Promise((r) => setTimeout(r, ms))
  async function reply() { await wait(700); return REPLY() }

  async function commit(p) {
    const st = act(p)
    const rootEl = document.querySelector(`[data-act-root="${CSS.escape(p)}"]`)
    const kind = rootEl ? rootEl.getAttribute('data-act') : null
    if (p === 'L-n-sign') { HOLD.say(document.querySelector('[data-hold="L-n-sign"]'), 'The signature is not one of this round’s acts; nothing was signed in this prototype.'); return }
    st.phase = 'sending'
    rerenderAct(p, null)
    const r = await reply()
    const ok = r === 'ok'
    const at = (id) => ({ ap: () => S.appeals.find((a) => `L-${a.id}-act` === p), fu: () => S.followups.find((f) => p.startsWith(`L-${f.task}-`)), ho: () => S.handoffs.find((h) => `L-${h.id}-act` === p), q: () => S.queue.find((q) => p.startsWith(`L-${q.card}-`)) })[id]()
    if (r === 'session') {
      st.phase = 'session-ended'; S.seatLost = true
      rerenderAct(p, `${p}-si-si-h`)
      if (!document.getElementById(`${p}-si-si-h`)) return generic(p, st, r)
      return
    }
    switch (kind) {
      case 'answer': {
        const a = at('ap')
        if (ok) { S.appeals = S.appeals.filter((x) => x !== a); S.results.ap = U.status('L-ap-done', `Answer recorded for ${mono(a.id)}: ${mono('outcome: ' + st.values.outcome)} · ${mono('answered_by: ' + S.seat.handle)}. The appeals were read again and no longer list it.` + (st.values.outcome === 'should_have_been' ? `</p><p class="terms">${H(22)}` : '')); delete S.acts[p]; return render('#L-ap-done-res') }
        st.phase = r === '409' ? (st.values.outcome === 'record_expired' ? 'refused-policy' : 'refused-answered') : r === '422' ? 'refused-list' : r === '404' ? 'flat-miss' : 'unknown'
        st.msg = 'this campus runs no retention policy by that name, so no record expired under it'
        return rerenderAct(p, `${p}-res`)
      }
      case 'handling': {
        const a = at('ap')
        if (!ok) return generic(p, st, r)
        S.appeals = S.appeals.filter((x) => x !== a)
        S.results.ap = REGBLOCK(4, 'answers the route does not admit today', U.status('L-ap-done', `Answer recorded for ${mono(a.id)}: ${H({ stands: 13, wrong: 14, expired: 15 }[st.values.answer])}. The appeals were read again and no longer list it.`))
        delete S.acts[p]; return render('#L-ap-done-res')
      }
      case 'takeover': {
        const a = at('ap')
        if (r === '409') { st.phase = 'refused-contested'; return rerenderAct(p, `${p}-res`) }
        if (!ok) return generic(p, st, r)
        const from = a.held; a.held = S.seat.handle; a.takenNow = true; a.state = 'routed'
        delete S.acts[p]
        S.results.ap = REGBLOCK(5, 'a take-over has no route today', U.status('L-ap-done', `You hold ${mono(a.id)} now.${from ? ` ${mono(from)} no longer does.` : ''}`))
        return render('#L-ap-done-res')
      }
      case 'claim': {
        const h = at('ho')
        if (ok) { h.owner = S.seat.handle; h.status = 'active'; h.missed = null; delete S.acts[p]; S.results.ho = U.status('L-ho-done', `Claimed: ${mono(h.id)} now has owner ${mono(h.owner)} · ${mono('owner_status: active')}.`); return render('#L-ho-done-res') }
        st.phase = r === '409' ? 'refused-owned' : r === '404' ? 'flat-miss' : 'result-not-confirmed'
        return rerenderAct(p, `${p}-res`)
      }
      case 'take': {
        const f = at('fu')
        if (ok) { f.taken = S.seat.handle; f.since = '0m'; f.left = false; delete S.acts[p]; S.results.li = REGBLOCK(18, 'the take has no route today', U.status('L-li-done', `You have ${mono(f.ref)}’s follow-up. Nobody has been reached by this.`)); return render(`#L-${f.task}-close-reason`) }
        st.phase = r === '409' ? 'refused-taken' : 'unknown'
        return rerenderAct(p, `${p}-res`)
      }
      case 'close': {
        const f = at('fu')
        if (ok) { S.followups = S.followups.filter((x) => x !== f); delete S.acts[p]; S.results.li = U.status('L-li-done', `Closed by ${mono(S.seat.handle)}: ${mono(f.ref)}’s follow-up. The last inch was read again.`); return render('#L-li-done-res') }
        st.phase = 'refused'; return rerenderAct(p, `${p}-res`)
      }
      case 'ratify': {
        const q = at('q')
        if (ok) { q.base = 'triaged'; q.assist = 'ratified'; delete S.acts[p]; S.results.qu = U.status('L-qu-done', `Ratified: ${mono(q.card)} is ${mono('triaged')}. It is not routed yet; the machine routes next.`); return render('#L-qu-done-res') }
        st.phase = 'refused-state'; return rerenderAct(p, `${p}-res`)
      }
      case 'route': case 'notcampus': {
        const q = at('q')
        if (ok) { S.queue = S.queue.filter((x) => x !== q); delete S.acts[p]; S.results.qu = U.status('L-qu-done', kind === 'route' ? `Routed by hand: ${mono(q.card)} → ${mono(st.values.owner_ref)}. The row leaves the queue.` : `Decided: ${mono(q.card)} is closed as ${mono('not_campus')}. The row leaves the queue.`); return render('#L-qu-done-res') }
        st.phase = kind === 'route' ? 'refused-state' : 'refused-hold-live'; return rerenderAct(p, `${p}-res`)
      }
      case 'attest': if (r === '409' || ok) { st.phase = ok ? 'done' : 'refused-ask-stands'; return rerenderAct(p, `${p}-res`) } return generic(p, st, r)
      case 'rideback': if (r === '409' || ok) { st.phase = ok ? 'done' : 'refused-open-ask'; return rerenderAct(p, `${p}-res`) } return generic(p, st, r)
      case 'apology': if (r === '409' || ok) { st.phase = ok ? 'done' : 'refused-freeze'; return rerenderAct(p, `${p}-res`) } return generic(p, st, r)
      case 'wo': if (r === '409' || ok) { st.phase = ok ? 'done' : 'refused-already-closed'; return rerenderAct(p, `${p}-res`) } return generic(p, st, r)
      default: {
        // the folded grave acts: the fold is the act root
        if (p === 'L-w') { if (ok) { S.notice.withdrawn = true; return render('#card-h') } if (r !== '409') return generic(p, st, r); st.phase = 'refused-already-flew'; return render(`#${p}-res`) }
        if (p === 'L-re') { if (!ok && r !== '409') return generic(p, st, r); st.phase = ok ? 'done' : 'refused-state'; return render(`#${p}-res`) }
        if (p === 'L-cx') { if (r === '409') return generic(p, st, r); st.phase = ok ? 'done-staged' : r === '404' ? 'flat-miss' : r === '422' ? 'refused-list' : 'unknown'; return render(`#${p}-res`) }
        return render()
      }
    }
  }

  // an act whose own renderer draws no frame for this reply: the 2.0 shared
  // states, said under the act, the typed words kept
  function generic(p, st, r) {
    st.phase = st.phase === 'sending' ? 'rest' : st.phase
    rerenderAct(p, null)
    const root = document.querySelector(`[data-act-root="${CSS.escape(p)}"]`)
    if (!root) return
    const html = r === 'session' ? U.sessionEnded(p) : r === 'lost' ? U.unknownOutcome(p, 'The act', 'Read this card again') : U.refusal(p, `the act was refused (${r})`)
    root.insertAdjacentHTML('beforeend', html)
    const f = document.getElementById(r === 'session' ? `${p}-si-si-h` : `${p}-res`); if (f) f.focus()
  }

  // ── doors, drafts, the line, the latch, sign-out, sign-in, re-reads ──
  document.addEventListener('click', async (e) => {
    const t = e.target.closest('button'); if (!t) return
    if (t.hasAttribute('data-disclose')) {
      const p = t.getAttribute('data-disclose')
      const st = act(p)
      st.phase = t.getAttribute('aria-expanded') === 'true' ? 'offered' : (p === 'L-at' ? 'rest' : 'rest')
      if (p === 'L-rb') st.phase = st.phase === 'offered' ? 'no-ask-askable' : 'rest'
      if (builders[p]) rerenderAct(p, null)
      else render()
      const again = document.querySelector(`[data-disclose="${CSS.escape(p)}"]`); if (again) again.focus()
      return
    }
    if (t.hasAttribute('data-draft')) { const p = t.getAttribute('data-draft'); act(p).phase = 'ready'; render(`[data-hold="${p}"]`); return }
    if (t.hasAttribute('data-latch')) { S.latch = !S.latch; const p = t.getAttribute('data-latch'); rerenderAct(p, null); const b = document.querySelector(`[data-latch="${p}"]`); if (b) b.focus(); return }
    if (t.hasAttribute('data-reread')) { const p = t.getAttribute('data-reread'); act(p).phase = 'rest'; rerenderAct(p, null); const h = document.querySelector(`[data-hold="${p}"]`) || document.getElementById(`${p}-reason`); if (h) h.focus(); return }
    if (t.hasAttribute('data-replay')) { const p = t.getAttribute('data-replay'); commit(p); return }
    if (t.hasAttribute('data-saveline')) {
      const st = act('L-n'); const v = st.values.line
      if (!/\S/.test(v || '')) { st.phase = 'refused-blank'; return rerenderAct('L-n', 'L-n-res') }
      st.phase = 'saving'; rerenderAct('L-n', null)
      const r = await reply()
      if (r === 'ok') { S.notice.saved = v; S.notice.inBody = true; st.phase = 'saved-in-body' } else if (r === '409') st.phase = 'refused-signed'; else if (r === '422') st.phase = 'refused-unwordable'; else if (r === '404') st.phase = 'flat-miss'; else if (r === 'session') st.phase = 'session-ended'; else st.phase = 'unknown'
      return render('#L-n-res')
    }
    if (t.hasAttribute('data-clearline')) { S.notice.saved = null; const st = act('L-n'); st.values.line = ''; st.phase = 'cleared'; return render('#L-n-res') }
    if (t.hasAttribute('data-signout')) {
      const unsent = Object.values(S.acts).some((a) => Object.values(a.values || {}).some((v) => /\S/.test(v || '')))
      if (unsent && !S.confirm) { S.confirm = true; return render('#L-confirm') }
      return signOut()
    }
    if (t.hasAttribute('data-so-drop')) return signOut()
    if (t.hasAttribute('data-so-stay')) { S.confirm = false; return render('[data-signout]') }
    if (t.hasAttribute('data-more')) return
  })
  async function signOut() {
    S.confirm = false; S.signout = 'sending'; S.shellNote = U.status('L-so', 'Signing out this browser. No reply yet; nothing changes until it comes.'); render('[data-signout]')
    const r = await reply()
    S.signout = 'idle'
    if (r === 'ok' || r === '401' || r === 'session') {
      S.prevSeat = S.seat; S.seat = null
      S.shellNote = U.status('L-so', `This browser is signed out. ${H(73)}`)
      return render('#L-si-si-h')
    }
    S.shellNote = `<p class="refused" role="status" id="L-so-res" tabindex="-1">${r === 'lost' ? 'There is no network, so this browser is still signed in. Sign out again when the network returns.' : `This browser could not be signed out: the server answered with an error (${r}). You may still be signed in here. Try again.`}</p>`
    render('#L-so-res')
  }
  document.addEventListener('submit', async (e) => {
    const f = e.target.closest('[data-signin]'); if (!f) return
    e.preventDefault()
    const handle = f.querySelector('[name=handle]').value.trim(), pw = f.querySelector('[name=password]').value
    if (!handle || !pw) { S.signinState = 'refused'; return render('#L-si-si-h') }
    S.signinState = 'sending'; render()
    await wait(500)
    const who = handle === ME.handle ? ME : handle === OTHER.handle ? OTHER : null
    if (!who) { S.signinState = 'refused'; return render('#L-si-si-h') }
    S.signinState = 'idle'
    // SE-1: the same operator keeps their typed words; another operator never inherits them
    const same = (S.prevSeat || ME).handle === who.handle
    if (!same) for (const k in S.acts) S.acts[k].values = {}
    for (const k in S.acts) if (S.acts[k].phase === 'session-ended') S.acts[k].phase = 'rest'
    S.seat = who; S.seatLost = false
    S.shellNote = U.status('L-so', `Signed in as ${esc(who.display_name)}. The lanes were read again.${same ? ' Words you had typed and not sent are still in their fields.' : ''}`)
    render('#L-so-res')
  })

  window.HOLD.wire(document, (p) => commit(p))
  render()
  if (S.card) { const c = document.getElementById('card-h'); if (c) c.focus() }
})()
