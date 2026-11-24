// frames.mjs — every frame of appendix A, composed from the shared components.
// Each frame: { id, page, truth, inherits?, focus?, seat?, body(s) }.
// `s` is the frame's slug: every id inside a frame starts with it, so a page
// of many frames never repeats an id.
export function frames(U) {
  const { esc, mono, raw, W, H, MARK, REG, REGBLOCK, NOWIRE, ME, APPEALS, HANDOFFS, FOLLOWUPS, QUEUE } = U
  const A = (id) => APPEALS.find((a) => a.id === id)
  const F = []
  const add = (id, page, truth, body, o = {}) => F.push({ id, page, truth, body, ...o })

  const { rail, quarantineCalm, dispatchCalm, room, ORDER } = U

  // ── appeals helpers ──
  const apRow = (s, i, a, act, extra) => U.appealRow(a, { p: `${s}-r${i}`, me: ME, act: act ? act(`${s}-r${i}`) : '', extra })
  const answer = (a, phase, values, more = {}) => (rowP) => U.answerAct(a, { p: `${rowP}-act`, rowP, phase, values, ...more })
  const handling = (a, phase, values) => (rowP) => U.handlingAct(a, { p: `${rowP}-act`, rowP, phase, values })
  const takeover = (a, phase, values) => (rowP) => U.takeoverAct(a, { p: `${rowP}-act`, rowP, phase, values })
  const card = (s, rows, o = {}) => U.appealCard({ p: `${s}-ap`, rows, ...o })
  const contested = (a) => () => `<div class="escact">${REGBLOCK(5, 'the record does not say which seat’s act an appeal contests; this row shows the decided behaviour', NOWIRE(`<p class="terms">${H(7)}</p><p class="escmeta">${mono('contested act: dean-rivera · work_done on c-aspen-door2')}</p>`, 'div'))}</div>`
  const allAppeals = (s, me = true) => [
    apRow(s, 0, A('ap-0105'), me ? answer(A('ap-0105'), 'rest', {}) : null),
    apRow(s, 1, A('ap-0104'), me ? takeover(A('ap-0104'), 'offered') : null),
    apRow(s, 2, A('ap-0102'), me ? answer(A('ap-0102'), 'rest', {}) : null),
    apRow(s, 3, A('ap-0103'), me ? takeover(A('ap-0103'), 'offered') : null),
    apRow(s, 4, A('ap-0101'), me ? handling(A('ap-0101'), 'rest', {}) : null),
    apRow(s, 5, A('ap-0106'), me ? contested(A('ap-0106')) : null),
  ]

  // ── handoffs helpers ──
  const hoRow = (s, i, h, act) => U.handoffRow(h, { p: `${s}-h${i}`, act: act ? act(`${s}-h${i}`) : '' })
  const claim = (h, phase, values, more = {}) => (rowP) => U.claimAct(h, { p: `${rowP}-act`, rowP, phase, values, ...more })
  const hcard = (s, rows, o = {}) => U.handoffCard({ p: `${s}-ho`, rows, ...o })
  const HO = (id) => HANDOFFS.find((h) => h.id === id)
  const claimable = (h) => h.status !== 'active'
  const allHandoffs = (s, phase = 'rest') => HANDOFFS.map((h, i) => hoRow(s, i, h, claimable(h) ? claim(h, phase, {}) : null))

  // ── last inch helpers ──
  const FU = (ref) => FOLLOWUPS.find((f) => f.ref === ref)
  const fuRow = (s, i, f, act, o = {}) => U.fuRow(f, { p: `${s}-f${i}`, me: ME, act: act ? act(`${s}-f${i}`) : '', ...o })
  const take = (f, phase, more = {}) => (rowP) => U.takeAct(f, { p: `${rowP}-act`, rowP, phase, ...more })
  const close = (f, phase, values) => (rowP) => U.closeAct(f, { p: `${rowP}-act`, rowP, phase, values })
  const inch = (s, rows, o = {}) => U.lastInch({ p: `${s}-li`, rows, ...o })
  const otherHas = (f) => () => `<div class="escact">${REGBLOCK(18, 'whether this seat may still close or take what a colleague has is not decided; this frame shows the question and offers no act', `<p class="escmeta">${mono(f.taken)} has this follow-up. Closing it from this seat, or taking it over, waits on his word.</p>`)}</div>`
  const allFollowups = (s, phase = 'rest') => FOLLOWUPS.map((f, i) => fuRow(s, i, f, f.taken && !f.left ? otherHas(f) : take(f, phase)))

  // ── queue helpers ──
  const Q = (card) => QUEUE.find((q) => q.card === card)
  const qrow = (s, i, r, acts) => U.queueRow(r, { p: `${s}-q${i}`, acts: acts ? acts(`${s}-q${i}`) : '' })
  const queue = (s, rows, o = {}) => U.queue({ p: `${s}-qu`, rows, ...o })
  const triageActs = (r, rowP, which = {}) => {
    const st = (k) => ({ p: `${rowP}-${k}`, rowP, ...(which[k] || { phase: 'offered' }) })
    if (r.base === 'routing_exception') return U.routeAct(r, st('route'))
    return U.ratifyAct(r, st('ratify')) + U.notCampusAct(r, st('nc'))
  }
  const fullQueue = (s) => queue(s, QUEUE.map((r, i) => qrow(s, i, r, (rp) => triageActs(r, rp))))

  // ════════════════════════ SO-1 · sign out ════════════════════════
  const soRoom = (s, seat) => inch(s, [fuRow(s, 0, FU('loop-res-05'), seat ? take(FU('loop-res-05'), 'rest') : take(FU('loop-res-05'), 'noseat'))])
  const soMarks = REG(1, 'the masthead draws one seat string and no control; this variant puts a quiet “Sign out” right after the seat’s name, the next stop on Tab') + REG(27, 'the .ghost sign-out is given 24 CSS pixels of height by padding')
  add('SO-1/rest', 'shell', 'Signed in. The control is reachable by keyboard from the seat’s name: it is the next Tab stop. Nothing is sealed by signing out and no ledger entry is written.',
    (s) => U.mast(ME, { p: s, signout: true }) + soMarks + MARK() + soRoom(s, true))
  add('SO-1/sending', 'shell', 'The request left. No answer yet.',
    (s) => U.mast(ME, { p: s, signout: true, sending: true }) + soMarks + MARK() + U.status(s, 'Signing out this browser. No reply yet; nothing changes until it comes.') + soRoom(s, true))
  const soDone = (s, extra) => U.mast(null, { p: s }) + soMarks + MARK() + U.status(s, `This browser is signed out. ${H(73)}`) + (extra || '') + U.signin(`${s}-si`) + inch(s, [], { unreadable: W('S-25') })
  const SENT_ = (k) => U.SENT[k]
  add('SO-1/done', 'shell', 'whoami now answers 401. The masthead says no operator is signed in; the sign-in card stands; every gated read shows its own admission (S-25 for the last inch). Focus goes to the sign-in card’s heading.',
    (s) => soDone(s), { focus: (s) => `${s}-si-si-h` })
  add('SO-1/failed', 'shell', 'The request could not be completed: the server answered an error. The cookie may still be live, so the screen does not say signed out.',
    (s) => U.mast(ME, { p: s, signout: true }) + soMarks + MARK() + `<p class="refused" role="status" id="${s}-res">This browser could not be signed out: the server answered with an error (502). You may still be signed in here. Try again.</p>` + soRoom(s, true))
  add('SO-1/second', 'shell', 'Pressed in a second tab after the first had signed out. The route still answers signed_out: true; the outcome is the same as done.',
    (s) => soDone(s), { focus: (s) => `${s}-si-si-h` })
  add('SO-1/unsent-text', 'shell', 'A reason is typed in the answer act of ap-0102 and not sent. Signing out drops it, because the gated lanes remount when the seat changes. The operator is told before it is lost.',
    (s) => U.mast(ME, { p: s, signout: true }) + soMarks + MARK() + `<div class="card esccard" role="alert" id="${s}-confirm" tabindex="-1"><p class="terms"><b>Words you typed in 1 act are not sent:</b> the reason in the answer to ${mono('ap-0102')}. Signing out drops them.</p><p class="actrow"><button type="button" class="quiet">Sign out and drop them</button> <button type="button" class="ghost">Stay signed in</button></p></div>` + card(s, [apRow(s, 0, A('ap-0102'), answer(A('ap-0102'), 'rest', { outcome: 'covered', reason: 'Her endpoint was in the Friday lift notice’s audience' }))]))
  add('SO-1/offline', 'shell', 'No network. Same as failed: the cookie is still in the browser.',
    (s) => U.mast(ME, { p: s, signout: true }) + soMarks + MARK() + `<p class="refused" role="status" id="${s}-res">There is no network, so this browser is still signed in. Sign out again when the network returns.</p>` + soRoom(s, true))

  // ════════════════════════ SE-1 · a session that ends while open ════════════════════════
  const r20 = REG(20, 'twelve hours, no warning and no way to extend from the console; as built, the shell notices only on reload and a re-read remounts every lane. These two frames are what the decided acceptance asks for, and they need a build')
  add('SE-1/room-after-expiry', 'shell', 'The twelve hours ran out mid-act. The masthead says nobody is signed in; the gated lanes show their admissions, never their calm lines; the words typed before the 401 are still in the act that was refused.',
    (s) => U.mast(null, { p: s }) + r20 + MARK() + inch(s, [], { unreadable: W('S-25') }) +
      card(s, [apRow(s, 0, A('ap-0102'), answer(A('ap-0102'), 'session-ended', { outcome: 'should_have_been', reason: 'The Friday lift notice left her endpoint out of its audience' }))]), { focus: (s) => `${s}-r0-act-si-si-h` })
  add('SE-1/signed-in-again', 'shell', 'The same operator signed in again. The lanes re-read. The refused act is shown as the record holds it, not done, with the typed words kept so they are not asked for twice.',
    (s) => U.mast(ME, { p: s, signout: true }) + r20 + REG(1, 'the sign-out beside the seat’s name') + MARK() + U.status(s, `Signed in again as ${esc(ME.display_name)}. The lanes were read again: the record holds no answer for ${mono('ap-0102')}, and the words you typed are still in its field. Had another operator signed in, they would be gone.`) +
      card(s, [apRow(s, 0, A('ap-0102'), answer(A('ap-0102'), 'ready', { outcome: 'should_have_been', reason: 'The Friday lift notice left her endpoint out of its audience' }))]), { focus: (s) => `${s}-res` })

  // ════════════════════════ RM-1 · the room ════════════════════════
  add('RM-1/calm-all', 'shell', 'Every seat-scoped lane answered and is empty. Near dark: one calm sentence per lane, no cards, no counts of zero. Lanes keep their names, so each calm is said by whose calm it is.',
    (s) => U.mast(ME, { p: s, signout: true }) + REG(1, 'the sign-out beside the seat’s name') + MARK() + room(
      U.handoffCard({ p: `${s}-ho`, calm: true, bare: true }) + inch(s, [], { calm: true }) + U.appealCard({ p: `${s}-ap`, calm: true, bare: true }) +
      quarantineCalm(`${s}-qa`) + queue(s, [], { calm: true, regs: false }) + dispatchCalm(`${s}-di`),
      ORDER(s) + REG(3, 'the appeals lane is a screen for the answering seat, beyond ruling 252') + REG(17, 'the emergency-handoffs lane, its place and its loudness, are not ruled')))
  add('RM-1/storm-all', 'shell', 'Every lane holds the rows of appendix C at once. What an operator meets first: the emergency handoff nobody has claimed whose first deadline was missed, then the high-need person nobody has taken, then her live-emergency appeal.',
    (s) => U.mast(ME, { p: s, signout: true }) + REG(1, 'the sign-out beside the seat’s name') + room(
      hcard(s, allHandoffs(s), { many: true }) + inch(s, allFollowups(s)) + card(s, allAppeals(s)) + quarantineCalm(`${s}-qa`) + fullQueue(s) + dispatchCalm(`${s}-di`), ORDER(s)))

  // ════════════════════════ AP-1 · the appeals card ════════════════════════
  add('AP-1/loading', 'appeals', 'The shell is painted and the lane renders nothing: no spinner, no skeleton.', (s) => U.mast(ME) + card(s, [], { loading: true }))
  add('AP-1/calm', 'appeals', 'The read answered with an empty list. One sentence, near dark. It does not say everyone was answered well.', (s) => U.mast(ME) + card(s, [], { calm: true }))
  add('AP-1/rows', 'appeals', 'One card, a count line with its basis, the rows in the read’s order: live emergency holds lead, then oldest first. Who asked is never on the card.', (s) => U.mast(ME) + card(s, allAppeals(s)))
  add('AP-1/unreadable', 'appeals', 'The read failed (a 503). An amber admission, never the calm line.',
    (s) => U.mast(ME) + card(s, [], { unreadable: { lead: 'the appeals could not be read from this seat', why: W('S-26', ['503']) } }), { focus: (s) => `${s}-ap-res` })
  add('AP-1/noseat', 'appeals', 'The read answered 401: no operator is signed in.',
    (s) => U.mast(null) + card(s, [], { unreadable: { lead: 'the appeals could not be read from this seat', why: 'no operator is signed in — this read answers only to a witnessed seat' } }), { focus: (s) => `${s}-ap-res` })
  add('AP-1/norecord', 'appeals', 'A 200 whose body is not the contract’s shape. Admitted, never rendered as calm.',
    (s) => U.mast(ME) + card(s, [], { unreadable: { lead: 'the appeals could not be read from this seat', why: W('S-27') } }), { focus: (s) => `${s}-ap-res` })

  // ════════════════════════ AP-2 · one appeal ════════════════════════
  add('AP-2/row-handling-mine', 'appeals', 'concerns.report_id is present and this seat holds it: a contest of how her report was handled. The answer stands on the row (AP-4).',
    (s) => U.mast(ME) + card(s, [apRow(s, 0, A('ap-0101'), handling(A('ap-0101'), 'rest', {}))]))
  add('AP-2/row-coverage-mine', 'appeals', 'concerns.uncovered_claim is present and this seat holds it: the coverage question. Its card was born by the appeal and holds no report, so its room has no report and no notice.',
    (s) => U.mast(ME) + card(s, [apRow(s, 0, A('ap-0102'), answer(A('ap-0102'), 'rest', {}), `<p class="escmeta">Its card holds no report: it was born by this appeal.</p>`)]))
  add('AP-2/row-held-by-other', 'appeals', 'held_by is another seat’s handle, shown in mono. No answer act. The take-over is offered, marked R-5.',
    (s) => U.mast(ME) + card(s, [apRow(s, 0, A('ap-0103'), takeover(A('ap-0103'), 'offered'))]))
  add('AP-2/row-held-by-nobody', 'appeals', 'state is opened and held_by is null. Her page says only D-02. The row says nobody holds it.',
    (s) => U.mast(ME) + card(s, [apRow(s, 0, A('ap-0104'), takeover(A('ap-0104'), 'offered'))]))
  add('AP-2/row-contested-seat-is-me', 'appeals', 'Decided: this seat’s own act is what she contests, so this seat does not answer. Not on the wire today: the route lets any signed-in seat answer.',
    (s) => U.mast(ME) + card(s, [apRow(s, 0, A('ap-0106'), contested(A('ap-0106')))]))
  add('AP-2/row-live-emergency', 'appeals', 'overlay is engaged: her words tripped the emergency wire. The row leads the list, amber on that served fact. The hold’s own act is in the card’s holds; the answer act still stands.',
    (s) => U.mast(ME) + card(s, [apRow(s, 0, A('ap-0105'), answer(A('ap-0105'), 'rest', {}), `<p class="escmeta">The emergency hold’s own act is in the holds of ${mono('c-ap-0105')}; it is not an answer to her.</p>`)]))
  const clock28 = REGBLOCK(6, 'no clock, mark or deadline is served today; this row shows the elapsed age and turns amber on nothing a client computes', NOWIRE(`<p class="escmeta">${H(28)} ${mono('past the campus’s clock · escalation open')}</p>`, 'div'))
  add('AP-2/row-past-clock', 'appeals', 'Decided: past the campus’s clock the appeal is an open escalation. Not on the wire: the row shows the elapsed age, and the clock only inside the mark.',
    (s) => U.mast(ME) + card(s, [U.appealRow(A('ap-0102'), { p: `${s}-r0`, me: ME, clock: clock28, act: answer(A('ap-0102'), 'rest', {})(`${s}-r0`) })]))
  add('AP-2/row-long-words', 'appeals', 'Her words run to several lines and name a third person. Nothing is truncated or summarised; this gated read is the only place they appear in the round.',
    (s) => U.mast(ME) + card(s, [apRow(s, 0, A('ap-0102'), answer(A('ap-0102'), 'rest', {}))]))

  // ════════════════════════ AP-3 · answering the coverage question (reference) ════════════════════════
  const a2 = A('ap-0102')
  const RS = 'The Friday lift notice left her endpoint out of its audience'
  const ap3 = (s, phase, values, more) => U.mast(phase === 'noseat' ? null : ME) + card(s, [apRow(s, 0, a2, answer(a2, phase, values, more))])
  add('AP-3/noseat', 'appeals', 'The seat went while the page was open. No act is offered and no disabled button stands in for one.', (s) => ap3(s, 'noseat'))
  add('AP-3/rest', 'appeals', 'No outcome chosen, no reason typed. The hold is not armed and says in text what is missing.', (s) => ap3(s, 'rest', {}))
  add('AP-3/outcome-chosen', 'appeals', 'One outcome is chosen. The frame shows what she will read for it. The reason is blank, so the hold is unarmed and says so.', (s) => ap3(s, 'rest', { outcome: 'covered' }))
  add('AP-3/expired-needs-policy', 'appeals', 'record_expired is chosen. A policy field appears, labelled and required. No read lists the policies.', (s) => ap3(s, 'rest', { outcome: 'record_expired' }))
  add('AP-3/ready', 'appeals', 'Outcome and reason present. Before the hold: sealed once, where the reason goes, under whose name, what she will read. The R-29 route for an operator who cannot sustain a press is offered here.',
    (s) => ap3(s, 'ready', { outcome: 'should_have_been', reason: RS }, { latchOffer: true }) + REG(23, 'at 320 CSS pixels the hold goes full width and the weight-note takes the column under it; the room is one column under 920px'))
  add('AP-3/holding', 'appeals', 'Space or the pointer is down; the ink ring fills over 900ms. Nothing is sent until it completes. The ring is aria-hidden; progress is not announced.', (s) => ap3(s, 'holding', { outcome: 'should_have_been', reason: RS }))
  add('AP-3/released-early', 'appeals', 'The press ended before 900ms. Nothing was sent. Nothing changes except the ring is gone; the typed words remain.', (s) => ap3(s, 'ready', { outcome: 'should_have_been', reason: RS }))
  add('AP-3/sending', 'appeals', 'The request left; no answer yet. The inputs are disabled. No spinner.', (s) => ap3(s, 'sending', { outcome: 'should_have_been', reason: RS }))
  const apDone = (s, html, extra) => U.mast(ME) + card(s, allAppeals(s).filter((r, i) => i !== 2), { result: U.status(`${s}-done`, html) + (extra || '') })
  add('AP-3/done', 'appeals', 'The route returned the outcome and answered_by. The re-read no longer lists the appeal. The frame says what was returned; it does not say her page has changed or that she was told.',
    (s) => apDone(s, `Answer recorded for ${mono('ap-0102')}: ${mono('outcome: covered')} · ${mono('answered_by: dean-rivera')}. The appeals were read again and no longer list it.`), { focus: (s) => `${s}-done-res` })
  add('AP-3/done-should-have-been', 'appeals', 'As done, for should_have_been. The correction is this seat’s next act, through OA-9 then OA-10; it has not happened.',
    (s) => apDone(s, `Answer recorded for ${mono('ap-0102')}: ${mono('outcome: should_have_been')} · ${mono('answered_by: dean-rivera')}. The appeals were read again and no longer list it.`,
      `<p class="terms">${H(22)}</p><p class="escmeta">The next acts are in the case-room of ${mono('c-ap-0102')}: reopen it for correction, then issue the correction. <a class="quiet" href="index.html?card=c-ap-0102#card">Open the case-room</a></p>`), { focus: (s) => `${s}-done-res` })
  add('AP-3/refused-already-answered', 'appeals', 'The store answered 409: this appeal is answered already, and an answer is sealed. Its sentence carries a migration number, so his placeholder stands instead. The store does not name who answered; neither does the screen.',
    (s) => ap3(s, 'refused-answered', { outcome: 'covered', reason: RS }), { focus: (s) => `${s}-r0-act-res` })
  add('AP-3/refused-policy', 'appeals', 'The store answered 409 with a plain sentence about the policy; it is shown whole, tied to the policy field, and the typed name is kept for correction.',
    (s) => ap3(s, 'refused-policy', { outcome: 'record_expired', policy: 'rp-messages-90d', reason: 'Delivery rows for Friday are past their keep' }, { msg: 'this campus runs no retention policy by that name, so no record expired under it' }), { focus: (s) => `${s}-r0-act-res` })
  add('AP-3/refused-list', 'appeals', 'A 422 with a list (a model validation). The fallback class, in S-30’s shape. The screen had checked the shape before the hold armed, so this is rare.',
    (s) => ap3(s, 'refused-list', { outcome: 'covered', reason: RS }), { focus: (s) => `${s}-r0-act-res` })
  add('AP-3/flat-miss', 'appeals', 'A 404: absent, another campus’s, or not readable; the answer does not say which. The server’s sentence, whole.',
    (s) => ap3(s, 'flat-miss', { outcome: 'covered', reason: RS }), { focus: (s) => `${s}-r0-act-res` })
  add('AP-3/session-ended', 'appeals', 'A 401 during the act. Nothing was recorded. The typed words are kept; the sign-in card is offered.',
    (s) => ap3(s, 'session-ended', { outcome: 'should_have_been', reason: RS }), { focus: (s) => `${s}-r0-act-si-si-h` })
  add('AP-3/outcome-unknown', 'appeals', 'Sent and no answer came. The screen claims neither outcome and offers no blind second send: the re-read decides (still listed means not answered; gone means answered by someone).',
    (s) => ap3(s, 'unknown', { outcome: 'should_have_been', reason: RS }), { focus: (s) => `${s}-r0-act-res` })
  add('AP-3/second', 'appeals', 'The same seat pressed again after its answer landed: the store refuses as already answered. Her page keeps the first answer.',
    (s) => ap3(s, 'refused-answered', { outcome: 'correctly_not_covered', reason: 'The lift notice was for level 3, not level 2' }), { focus: (s) => `${s}-r0-act-res` })

  // ════════════════════════ AP-4 · a contested handling ════════════════════════
  const a1 = A('ap-0101')
  const ap4 = (s, phase, values) => U.mast(ME) + card(s, [apRow(s, 0, a1, handling(a1, phase, values))])
  add('AP-4/rest', 'appeals', 'Three answers decided in substance, none chosen, all inside R-4: the route does not admit them today.', (s) => ap4(s, 'rest', {}), { inherits: 'AP-3' })
  add('AP-4/ready', 'appeals', 'One chosen (the first decision was wrong), reason typed. The seat is shown what she will read.', (s) => ap4(s, 'ready', { answer: 'wrong', reason: 'The north entrance is on campus land; the verdict misread the place' }), { inherits: 'AP-3' })
  const ap4done = (s, inner, extra) => U.mast(ME) + card(s, allAppeals(s).filter((r, i) => i !== 4), { result: REGBLOCK(4, 'answers the route does not admit today', U.status(`${s}-done`, inner) + (extra || '')) })
  add('AP-4/done-stands', 'appeals', 'Answered: the first decision stands. Nothing further is owed by this seat.',
    (s) => ap4done(s, `Answer recorded for ${mono('ap-0101')}: ${H(13)}. Nothing further is owed by this seat. The appeals were read again and no longer list it.`,
      REGBLOCK(8, 'what her page will say', `<div class="well herpage"><p>${W('D-01')}${U.SEAL_D16()}</p><p>${H(16)}</p></div>`)), { inherits: 'AP-3', focus: (s) => `${s}-done-res` })
  add('AP-4/done-wrong', 'appeals', 'Answered: it was wrong. The correction that follows is owed and has not happened: for a wrong not-campus verdict the card returns to triage when reopened, and her page then says D-14.',
    (s) => ap4done(s, `Answer recorded for ${mono('ap-0101')}: ${H(14)}. The appeals were read again and no longer list it.`,
      `<p class="terms">${H(22)}</p>${REGBLOCK(8, 'what her page will say once the card is reopened and back with the campus', `<div class="well herpage"><p>${W('D-14')}${U.SEAL_D16()}</p></div>`)}`), { inherits: 'AP-3', focus: (s) => `${s}-done-res` })
  add('AP-4/done-expired', 'appeals', 'Answered: the record has expired, citing a policy.',
    (s) => ap4done(s, `Answer recorded for ${mono('ap-0101')}: ${H(15)} · policy ${mono('rp-reports-180d')}. The appeals were read again and no longer list it.`), { inherits: 'AP-3', focus: (s) => `${s}-done-res` })

  // ════════════════════════ AP-5 · taking over ════════════════════════
  const a3 = A('ap-0103')
  const ap5 = (s, phase, values, a = a3) => U.mast(ME) + card(s, [apRow(s, 0, a, takeover(a, phase, values))])
  add('AP-5/offered', 'appeals', 'On a row another seat holds. The row shows who holds it now; the take-over is a lateral door.', (s) => ap5(s, 'offered'), { inherits: 'AP-3' })
  add('AP-5/rest', 'appeals', 'Opened. A reason is required.', (s) => ap5(s, 'rest', {}), { inherits: 'AP-3' })
  add('AP-5/ready', 'appeals', 'Before the hold: what changes for the seat that held it, and for her page (it names no seat, before or after).', (s) => ap5(s, 'ready', { reason: 'r-okafor is off shift until 08:00 and this has waited 5h' }), { inherits: 'AP-3' })
  add('AP-5/done', 'appeals', 'The row shows the new holder and since when. Not on the wire.',
    (s) => U.mast(ME) + card(s, [U.appealRow({ ...a3, held: 'dean-rivera' }, { p: `${s}-r0`, me: ME, extra: REG(5, NOWIRE(`held by ${mono('dean-rivera')} · since ${mono('0m')} · was ${mono('r-okafor')}`)), act: answer({ ...a3, held: 'dean-rivera' }, 'rest', {})(`${s}-r0`) })],
      { result: REGBLOCK(5, 'a take-over has no route today', U.status(`${s}-done`, `You hold ${mono('ap-0103')} now. ${mono('r-okafor')} no longer does.`)) }), { inherits: 'AP-3', focus: (s) => `${s}-done-res` })
  add('AP-5/refused-contested-seat', 'appeals', 'The taking seat is the one she contests (in this frame, the notice she says missed her was signed by this seat). Refused.',
    (s) => ap5(s, 'refused-contested', { reason: 'Nobody holds this and it has waited 2d' }, A('ap-0104')), { inherits: 'AP-3', focus: (s) => `${s}-r0-act-res` })
  add('AP-5/refused-answered-meanwhile', 'appeals', 'The holder answered while this seat was typing. The row is gone on re-read; the refusal stays where the person was.',
    (s) => U.mast(ME) + card(s, allAppeals(s).filter((r, i) => i !== 3), { result: REGBLOCK(5, 'a take-over has no route today', U.refusal(`${s}-done`, `${mono('ap-0103')} was answered while you were typing, so the re-read no longer lists it. Your reason was not sent anywhere.`)) }), { inherits: 'AP-3', focus: (s) => `${s}-done-res` })

  // ════════════════════════ AP-6 · the clock ════════════════════════
  add('AP-6/within', 'appeals', 'Unanswered, inside its clock. The row shows elapsed age. No time left is shown: no deadline is served.', (s) => U.mast(ME) + card(s, [apRow(s, 0, a2, answer(a2, 'rest', {}))]))
  add('AP-6/past-escalated', 'appeals', 'Past its clock; an escalation is open; a seat holds it. Amber only when the wire serves the mark, and today it serves none.',
    (s) => U.mast(ME) + card(s, [U.appealRow(a2, { p: `${s}-r0`, me: ME, clock: clock28, act: answer(a2, 'rest', {})(`${s}-r0`) })]))
  add('AP-6/past-unheld', 'appeals', 'Past its clock and nobody holds it. Her page still says only D-02, never that a human holds it.',
    (s) => U.mast(ME) + card(s, [U.appealRow(A('ap-0104'), { p: `${s}-r0`, me: ME, clock: REGBLOCK(6, 'not on the wire today', NOWIRE(`<p class="escmeta">${H(29)} ${mono('past the campus’s clock · escalation open · held by nobody · paged: loop-oncall')}</p>`, 'div') + REGBLOCK(8, 'her page, unchanged by the clock', `<div class="well herpage"><p>${W('D-02')}${U.SEAL_D16()}</p></div>`)), act: takeover(A('ap-0104'), 'offered')(`${s}-r0`) })]))
  add('AP-6/answered-closes', 'appeals', 'An authorized seat answers: the escalation closes under that seat’s name and the row leaves.',
    (s) => U.mast(ME) + card(s, allAppeals(s).filter((r, i) => i !== 2), { result: REGBLOCK(6, 'the appeal’s escalation is not on the wire today', NOWIRE(U.status(`${s}-done`, `Answered by ${mono('dean-rivera')}. The escalation for ${mono('ap-0102')} closes under that name, and the row leaves.`), 'div')) }), { focus: (s) => `${s}-done-res` })
  add('AP-6/clock-missing', 'appeals', 'The campus has no clock setting. The sweep refuses to guess; the card shows no clock it does not have.',
    (s) => U.mast(ME) + card(s, [U.appealRow(a2, { p: `${s}-r0`, me: ME, clock: REG(6, NOWIRE(mono('appeal clock · no setting for this campus — the sweep refuses to guess; no clock is shown'))), act: answer(a2, 'rest', {})(`${s}-r0`) })]))

  // ════════════════════════ OA-1 · ratify ════════════════════════
  const qN = Q('c-aspen-north')
  const RV = { issue_class: 'door_access', entity_ref: 'bldg-aspen', urgency: 'urgent', safety: 'true', reason: 'A wheelchair user cannot enter Aspen Hall by its only step-free door' }
  const oa1 = (s, ratify, r = qN, rowAct = true) => U.mast(ME) + queue(s, [qrow(s, 0, r, rowAct ? (rp) => U.ratifyAct(r, { p: `${rp}-ratify`, rowP: rp, ...ratify }) + U.notCampusAct(r, { p: `${rp}-nc`, rowP: rp, phase: 'offered' }) : null)])
  add('OA-1/absent', 'triage', 'The card’s base is routed, not triage_review or triaged. No ratify control.', (s) => U.mast(ME) + queue(s, [qrow(s, 0, { ...qN, base: 'routed', assist: 'classified' })], { regs: false }), { inherits: 'AP-3' })
  add('OA-1/rest', 'triage', 'Five fields, all empty, nothing preselected. The safety question has no default and is not derived from urgency.', (s) => oa1(s, { phase: 'rest', values: {} }), { inherits: 'AP-3' })
  add('OA-1/ready', 'triage', 'All five present. Before the hold: a named human owns these three claims; the machine routes next and may still find no seat.', (s) => oa1(s, { phase: 'ready', values: RV }) + REG(23, 'five fields and a hold on one queue row: at 320 CSS pixels each field takes the column and the hold goes full width'), { inherits: 'AP-3' })
  add('OA-1/done', 'triage', 'The route returned ratified: true. The card is triaged. It is not routed yet; the frame does not say it is.',
    (s) => U.mast(ME) + queue(s, [qrow(s, 0, { ...qN, base: 'triaged', assist: 'ratified' })], { result: U.status(`${s}-done`, `Ratified: ${mono('c-aspen-north')} is ${mono('triaged')}. It is not routed yet; the machine routes next.`) }), { inherits: 'AP-3', focus: (s) => `${s}-done-res` })
  add('OA-1/re-ratify', 'triage', 'The ledger already holds claim.ratified by ops-lead, 9m ago. A second ratification is lawful and seals a supersession; the frame says whose verdict will be replaced.',
    (s) => oa1(s, { phase: 'ready', values: { ...RV, urgency: 'critical' }, rerat: true }, { ...qN, base: 'triaged' }), { inherits: 'AP-3' })
  add('OA-1/content-withheld', 'triage', 'content_withheld is true. The report’s words are not on this seat; the row says so and why. Whether a seat may ratify what it cannot read is his question.',
    (s) => U.mast(ME) + queue(s, [qrow(s, 0, { ...qN, withheld: true }, () => `<div class="escact">${REGBLOCK(13, 'whether a seat may ratify a report whose words are withheld from it is not ruled; this frame offers no ratify act and asks', '<p class="escmeta">May this seat ratify the claims of a report it cannot read?</p>')}</div>`)]), { inherits: 'AP-3' })
  add('OA-1/refused-state', 'triage', 'The store answered 409 with its own plain sentence. Shown whole.', (s) => oa1(s, { phase: 'refused-state', values: RV }), { inherits: 'AP-3', focus: (s) => `${s}-q0-ratify-res` })

  // ════════════════════════ OA-2 · route by hand ════════════════════════
  const qX = Q('c-aspen-0917')
  const oa2 = (s, st) => U.mast(ME) + queue(s, [qrow(s, 0, qX, (rp) => U.routeAct(qX, { p: `${rp}-route`, rowP: rp, ...st }))])
  add('OA-2/absent', 'triage', 'The card’s base is triage_review, not routing_exception. No route control.', (s) => U.mast(ME) + queue(s, [qrow(s, 0, { ...qX, base: 'triage_review' })], { regs: false }), { inherits: 'AP-3' })
  add('OA-2/rest', 'triage', 'Two fields. Why routing found no seat, and which desks could take it, are not served.', (s) => oa2(s, { phase: 'rest', values: {} }), { inherits: 'AP-3' })
  add('OA-2/ready', 'triage', 'Before the hold: this overrides the routing graph by this seat’s word, recorded with its reason.', (s) => oa2(s, { phase: 'ready', values: { owner_ref: 'seat-loop-desk', reason: 'Loop Facilities holds the Aspen door contract' } }), { inherits: 'AP-3' })
  add('OA-2/done', 'triage', 'The route returned the owner. Her page says S-48 once the card is routed.',
    (s) => U.mast(ME) + queue(s, [], { result: U.status(`${s}-done`, `Routed by hand: ${mono('c-aspen-0917')} → ${mono('seat-loop-desk')}. The row leaves the queue.`) + REGBLOCK(8, 'what her page will say once routed', `<div class="well herpage"><p>${W('S-48', [raw(mono('{place}')), raw(mono('{owner role}'))])}</p></div>`) }), { inherits: 'AP-3', focus: (s) => `${s}-done-res` })
  add('OA-2/no-seat-answers', 'triage', 'The desk the operator would name has nobody answering either. The frame shows what can still be done (name another desk) and does not pretend a seat is present.',
    (s) => oa2(s, { phase: 'no-seat-answers', values: { owner_ref: 'seat-loop-desk', reason: '' } }), { inherits: 'AP-3', focus: (s) => `${s}-q0-route-res` })
  add('OA-2/refused-state', 'triage', 'The store answered 409. Shown whole.', (s) => oa2(s, { phase: 'refused-state', values: { owner_ref: 'seat-loop-desk', reason: 'Loop Facilities holds the Aspen door contract' } }), { inherits: 'AP-3', focus: (s) => `${s}-q0-route-res` })

  // ════════════════════════ OA-3 · not the campus's ════════════════════════
  const qR = Q('c-ridge-shelter')
  const oa3 = (s, st, r = qR) => U.mast(ME) + queue(s, [qrow(s, 0, r, (rp) => U.notCampusAct(r, { p: `${rp}-nc`, rowP: rp, ...st }))])
  add('OA-3/absent', 'triage', 'The card’s base is not one the store allows this act from; the screen reads base and does not restate the rule.', (s) => U.mast(ME) + queue(s, [qrow(s, 0, { ...qR, base: 'routed' })], { regs: false }), { inherits: 'AP-3' })
  add('OA-3/rest', 'triage', 'The verdict is named; a reason is asked.', (s) => oa3(s, { phase: 'rest', values: {} }), { inherits: 'AP-3' })
  add('OA-3/ready', 'triage', 'Before the hold: the case closes as not the campus’s; she is told; she may contest it; it can be reopened. Her page’s words quoted.', (s) => oa3(s, { phase: 'ready', values: { reason: 'Ridge Road is a city street; its shelters are the city’s' } }), { inherits: 'AP-3' })
  add('OA-3/done', 'triage', 'The route returned disposed: not_campus.',
    (s) => U.mast(ME) + queue(s, [], { result: U.status(`${s}-done`, `Decided: ${mono('c-ridge-shelter')} is closed as ${mono('not_campus')}. The row leaves the queue.`) }), { inherits: 'AP-3', focus: (s) => `${s}-done-res` })
  add('OA-3/refused-hold-live', 'triage', 'The store answered 409 with a sentence that ends in a constraint’s name. The screen says in plain words which hold refuses and where its act is.',
    (s) => oa3(s, { phase: 'refused-hold-live', values: { reason: 'Ridge Road is a city street; its shelters are the city’s' } }), { inherits: 'AP-3', focus: (s) => `${s}-q0-nc-res` })
  add('OA-3/on-bare-appeal-card', 'triage', 'The card was born by a coverage question and holds no report. This act is its only exit, and its name is wrong for such a matter.',
    (s) => U.mast(ME) + queue(s, [qrow(s, 0, { card: 'c-ap-0104', base: 'triage_review', assist: 'no_report', prio: 'standard', overlay: 'none', source: 'appeal', age: '2d', words: 'This card holds no report: it was born by an appeal.' }, (rp) => `<div class="escact">${REGBLOCK(25, 'the not-campus act on a card born of a coverage question: its only exit, under a name that does not fit; the name is not settled here', U.notCampusAct({}, { p: `${rp}-nc`, rowP: rp, phase: 'offered' }))}</div>`)]), { inherits: 'AP-3' })

  // ════════════════════════ OA-4 · the instruction line ════════════════════════
  const oa4 = (s, st) => U.mast(st.phase === 'noseat' ? null : ME) + `<section class="caseroom" aria-labelledby="${s}-cr"><h3 id="${s}-cr">The case-room · ${mono('c-cadwell-main')}</h3>${U.signPanel({ p: `${s}-n`, ...st })}</section>`
  const L = U.LINE
  add('OA-4/noseat', 'card', 'No field: the seat went.', (s) => oa4(s, { phase: 'noseat' }))
  add('OA-4/absent', 'card', 'The notice is signed; its words cannot move. The line is shown inside the signed body; no field.', (s) => oa4(s, { phase: 'absent', signed: true, saved: L, inBody: true }))
  add('OA-4/empty', 'card', 'No line saved. The well shows the body without one.', (s) => oa4(s, { phase: 'empty', values: {} }))
  add('OA-4/typed-unsaved', 'card', 'Typed, not saved. The well still shows the saved body, not the typed text.', (s) => oa4(s, { phase: 'typed-unsaved', values: { line: L } }))
  add('OA-4/saving', 'card', 'Sent, no answer yet.', (s) => oa4(s, { phase: 'saving', values: { line: L } }))
  add('OA-4/saved-in-body', 'card', 'The re-read’s words.body contains the line. typed_by is shown as the handle the server returned.', (s) => oa4(s, { phase: 'saved-in-body', values: { line: L }, saved: L, inBody: true }), { focus: (s) => `${s}-n-res` })
  add('OA-4/saved-not-in-body', 'card', 'The re-read’s words.instruction holds the line and words.body does not: a notice-templates/v1 notice never substitutes it, so nobody will receive it.', (s) => oa4(s, { phase: 'saved-not-in-body', values: { line: L }, saved: L, inBody: false }), { focus: (s) => `${s}-n-res` })
  add('OA-4/cleared', 'card', 'null was sent; the body reads as before any line.', (s) => oa4(s, { phase: 'cleared', values: { line: '' } }), { focus: (s) => `${s}-n-res` })
  add('OA-4/refused-blank', 'card', 'A 422: a line with nothing visible. The server’s last four words are an instruction to a program, so the screen says the same in plain words.', (s) => oa4(s, { phase: 'refused-blank', values: { line: '   ' } }), { focus: (s) => `${s}-n-res` })
  add('OA-4/refused-person-data', 'card', 'A 422 naming the kind (a phone number) and never the value. Shown whole; the typed text stays for the operator to fix. (In this frame the field stands in for the contact the operator typed.)',
    (s) => oa4(s, { phase: 'refused-person-data', values: { line: 'Keys from the night porter on [her own number, as typed]' } }), { focus: (s) => `${s}-n-res` })
  add('OA-4/refused-signed', 'card', 'A 409 from the store: the notice was signed while the operator typed.', (s) => oa4(s, { phase: 'refused-signed', values: { line: L } }), { focus: (s) => `${s}-n-res` })
  add('OA-4/refused-unwordable', 'card', 'A 422: with this line the notice’s words no longer render; nothing was written.', (s) => oa4(s, { phase: 'refused-unwordable', values: { line: 'Fill bottles at {Hargrove} taps' } }), { focus: (s) => `${s}-n-res` })
  add('OA-4/flat-miss', 'card', 'A 404, flat.', (s) => oa4(s, { phase: 'flat-miss', values: { line: L } }), { focus: (s) => `${s}-n-res` })
  add('OA-4/session-ended', 'card', 'A 401 during the save. The typed line is kept; the sign-in card is offered.', (s) => oa4(s, { phase: 'session-ended', values: { line: L } }), { focus: (s) => `${s}-n-si-si-h` })
  add('OA-4/outcome-unknown', 'card', 'Sent and no answer came. The typed line is kept; the notice is read again before anything else.', (s) => oa4(s, { phase: 'unknown', values: { line: L } }), { focus: (s) => `${s}-n-res` })

  // ════════════════════════ OA-5 · withdraw ════════════════════════
  const oa5 = (s, st, signed = true) => U.mast(ME) + `<section class="caseroom" aria-labelledby="${s}-cr"><h3 id="${s}-cr">The case-room · ${mono('c-cadwell-main')}</h3>${U.signPanel({ p: `${s}-n`, phase: 'absent', signed, saved: L, inBody: true })}${st ? U.withdrawAct({ p: `${s}-w`, ...st }) : ''}</section>`
  add('OA-5/absent', 'card', 'The notice is not approved (it awaits signature). No withdraw act.', (s) => U.mast(ME) + `<section class="caseroom" aria-labelledby="${s}-cr"><h3 id="${s}-cr">The case-room · ${mono('c-cadwell-main')}</h3>${U.signPanel({ p: `${s}-n`, phase: 'empty', values: {} })}</section>`, { inherits: 'OA-10' })
  add('OA-5/rest', 'card', 'The notice is signed, not yet sent. The withdraw act is folded open; the reason is empty.', (s) => oa5(s, { phase: 'rest', values: {} }), { inherits: 'OA-10' })
  add('OA-5/ready', 'card', 'Before the hold: nobody is reached; the notice ends and cannot be sent afterwards; the count it would have reached, with its basis.', (s) => oa5(s, { phase: 'ready', values: { reason: 'The kitchens close at 20:00, not 21:00' } }), { inherits: 'OA-10' })
  add('OA-5/done', 'card', 'The re-read shows the notice withdrawn before it flew; the ledger headline is S-38.',
    (s) => U.mast(ME) + `<section class="caseroom" aria-labelledby="${s}-cr"><h3 id="${s}-cr">The case-room · ${mono('c-cadwell-main')}</h3><div class="card casenote theact">${MARK()}<div class="kicker notekick">${W('S-35')} · urgent</div>${W('S-42', [], 'h4')}${U.status(`${s}-done`, `Withdrawn by ${mono('dean-rivera')}. The ledger’s new entry reads ${W('S-38')}.`)}</div></section>`, { inherits: 'OA-10', focus: (s) => `${s}-done-res` })
  add('OA-5/refused-already-flew', 'card', 'The worker sent between the read and the hold: a 409 naming the state it found. The screen says it was not withdrawn and never says nobody was reached.',
    (s) => oa5(s, { phase: 'refused-already-flew', values: { reason: 'The kitchens close at 20:00, not 21:00' } }), { inherits: 'OA-10', focus: (s) => `${s}-w-res` })

  // ════════════════════════ OA-6 · close a work order ════════════════════════
  const oa6 = (s, st) => U.mast(ME) + U.workOrder({ p: `${s}-wo`, ...st })
  add('OA-6/absent', 'card', 'The work order is already closed. No control.', (s) => oa6(s, { phase: 'absent' }), { inherits: 'AP-3' })
  add('OA-6/rest', 'card', 'No cause chosen; nothing preselected.', (s) => oa6(s, { phase: 'rest', values: {} }), { inherits: 'AP-3' })
  add('OA-6/ready-done', 'card', 'Cause done: the case moves to work done; nothing is verified by this; her page will say S-49.', (s) => oa6(s, { phase: 'ready', values: { cause: 'done', note: 'Door operator replaced Friday' } }), { inherits: 'AP-3' })
  add('OA-6/ready-released', 'card', 'Cause released: the lease is released; the case does not move.', (s) => oa6(s, { phase: 'ready', values: { cause: 'released' } }), { inherits: 'AP-3' })
  add('OA-6/ready-cancelled', 'card', 'Cause cancelled: as released.', (s) => oa6(s, { phase: 'ready', values: { cause: 'cancelled' } }), { inherits: 'AP-3' })
  add('OA-6/done', 'card', 'The route returned the cause and closed_by.', (s) => oa6(s, { phase: 'done', values: { cause: 'done' } }), { inherits: 'AP-3', focus: (s) => `${s}-wo-res` })
  add('OA-6/refused-already-closed', 'card', 'A 409 whose sentence is a state tuple. The screen says in plain words that it is already closed, as the re-read shows.', (s) => oa6(s, { phase: 'refused-already-closed', values: { cause: 'done' } }), { inherits: 'AP-3', focus: (s) => `${s}-wo-res` })

  // ════════════════════════ OA-7, OA-8, OA-11 · rows of what holds this card open ════════════════════════
  const lanez = (s, cardId, rows) => U.mast(ME) + U.holdsLane({ p: `${s}-hl`, card: cardId, rows })
  const rb = (s, phase, values) => U.rideBackRow({ p: `${s}-rb`, phase, values })
  const at = (s, phase, values) => U.attestRow({ p: `${s}-at`, phase, values })
  add('OA-7/absent', 'card', 'The card is not at work done. No attestation is offered; one sentence says the record’s state.',
    (s) => U.mast(ME) + U.holdsLane({ p: `${s}-hl`, card: 'c-aspen-north', rows: [`<p class="escmeta">The card is at ${mono('resolve: in_progress')}; attesting is offered only at work done.</p>`] }), { inherits: 'AP-3' })
  const AV = { code: 'affected_people_unreachable', evidence: 'Opened the north door ten times from the push plate at 01:50; it opened each time within two seconds' }
  add('OA-7/rest', 'card', 'No code chosen; evidence empty. Each of the six codes shows his placeholder beside the raw code.', (s) => lanez(s, 'c-aspen-north', [rb(s, 'not-askable'), at(s, 'rest', {})]), { inherits: 'AP-3' })
  add('OA-7/ready', 'card', 'Code and evidence present. Before the hold: the case closes as verified on this seat’s word.', (s) => lanez(s, 'c-aspen-north', [rb(s, 'not-askable'), at(s, 'ready', AV)]), { inherits: 'AP-3' })
  add('OA-7/weakening', 'card', 'The store requires an override reason (the operator learned it from the refusal: no read serves the card’s kind). Before the hold: a person-facing check is being weakened to an operator’s word, and it is recorded.',
    (s) => lanez(s, 'c-aspen-north', [at(s, 'weakening', AV)]), { inherits: 'AP-3' })
  add('OA-7/done', 'card', 'verified_resolved.', (s) => lanez(s, 'c-aspen-north', [at(s, 'done', AV)]), { inherits: 'AP-3', focus: (s) => `${s}-at-res` })
  add('OA-7/refused-ask-stands', 'card', 'A 409: the reporter’s ask stands, or she can be asked and has not been. The lever is the question to her; the frame leads there.',
    (s) => lanez(s, 'c-aspen-north', [rb(s, 'no-ask-askable'), at(s, 'refused-ask-stands', AV)]), { inherits: 'AP-3', focus: (s) => `${s}-at-res` })
  add('OA-7/refused-not-work-done', 'card', 'A 409: the card moved.', (s) => lanez(s, 'c-aspen-north', [at(s, 'refused-not-work-done', AV)]), { inherits: 'AP-3', focus: (s) => `${s}-at-res` })

  const RBV = { reason: 'She reported it from the door and can say from there whether it opens' }
  for (const [st, truth] of [
    ['no-ask-askable', 'Work done; no ask yet; she can be asked. The act is a lateral door on the row.'],
    ['not-askable', 'One of the five terms holds. No act. Each term would show his placeholder beside the raw term.'],
    ['ask-approved-unsent', 'state approved; unsent_until holds a time. Nobody has been asked yet.'],
    ['ask-sent-window-open', 'Sent; window_ends_at holds the end. Sent is at most S-10’s ceiling.'],
    ['answered-yes', 'She said the fix held.'],
    ['answered-no', 'She said it did not. The work reopens (ruling 134).'],
    ['answered-cant-tell', 'She chose the third answer. Nothing is sealed; the window runs on.'],
    ['lapsed', 'The window ended unanswered. A new ask is refused with the term lapsed, and attestation is refused too. What ends such a card is not this screen’s act.'],
    ['second-no-escalated', 'A second No; an escalation waits for a named human. Amber on that served fact.'],
  ]) add(`OA-8/${st}`, 'card', truth, (s) => lanez(s, 'c-aspen-north', [rb(s, st)]), { inherits: 'AP-3', focus: st === 'second-no-escalated' ? (s) => `${s}-rb` : undefined })
  add('OA-8/rest', 'card', 'A reason is asked: why the reporter is the one to ask. The words she would receive are shown, the place unfilled.', (s) => lanez(s, 'c-aspen-north', [rb(s, 'rest', {})]), { inherits: 'AP-3' })
  add('OA-8/ready', 'card', 'Before the hold: one person is asked once, by text; the words shown are the words sent.', (s) => lanez(s, 'c-aspen-north', [rb(s, 'ready', RBV)]), { inherits: 'AP-3' })
  add('OA-8/done', 'card', 'The ask is approved by this seat. The worker sends it.', (s) => lanez(s, 'c-aspen-north', [rb(s, 'done')]), { inherits: 'AP-3', focus: (s) => `${s}-rb-res` })
  add('OA-8/refused-open-ask', 'card', 'A 409 ending in a constraint’s name. The screen says it plainly.', (s) => lanez(s, 'c-aspen-north', [rb(s, 'ask-approved-unsent'), rb(`${s}-2`, 'refused-open-ask', RBV)]), { inherits: 'AP-3', focus: (s) => `${s}-2-rb-res` })

  // ════════════════════════ OA-9, OA-10 · the grave stack ════════════════════════
  const grave = (s, cardId, inner) => U.mast(ME) + `<section class="caseroom" aria-labelledby="${s}-cr"><h3 id="${s}-cr">The case-room · ${mono(cardId)} · the folded acts at its foot</h3>${MARK()}${inner}</section>`
  const re = (s, phase, values) => U.reopenAct({ p: `${s}-re`, phase, values })
  add('OA-9/absent', 'card', 'The card is not closed. No reopen act; the correction stays folded below.', (s) => U.mast(ME) + `<section class="caseroom" aria-labelledby="${s}-cr"><h3 id="${s}-cr">The case-room · ${mono('c-aspen-north')} · the folded acts at its foot</h3>${U.correctionAct({ p: `${s}-cx`, phase: 'folded-shut' })}</section>`, { inherits: 'OA-10' })
  add('OA-9/rest', 'card', 'Opened on the closed Cedar Library card. Before the hold, once a reason is typed: the closed case opens again under this seat’s name; nothing is corrected by this alone.', (s) => grave(s, 'c-cedar-stair', re(s, 'rest', {})), { inherits: 'OA-10' })
  add('OA-9/ready', 'card', 'Reason typed. Her page’s words quoted.', (s) => grave(s, 'c-cedar-stair', re(s, 'ready', { reason: 'Her appeal says the stair light is still out; the close was on a part order, not a repair' })), { inherits: 'OA-10' })
  add('OA-9/done', 'card', 'reopened_for_correction.', (s) => grave(s, 'c-cedar-stair', re(s, 'done')), { inherits: 'OA-10', focus: (s) => `${s}-re-res` })
  add('OA-9/refused-state', 'card', 'A 409 from the store.', (s) => grave(s, 'c-cedar-stair', re(s, 'refused-state', { reason: 'Her appeal says the stair light is still out' })), { inherits: 'OA-10', focus: (s) => `${s}-re-res` })

  const CX = { event: 'e-7b02 · notice.dispatched', notice: 'n-aspen-0388', harmed: 'loop-wren loop-okafor', reason: 'The notice sent people to the north entrance of Aspen Hall while it was locked' }
  const cx = (s, phase, values) => grave(s, 'c-aspen-route', U.correctionAct({ p: `${s}-cx`, phase, values }))
  add('OA-10/folded-shut', 'card', 'The fold is closed, lower than everything else in the room. His drawn summary.', (s) => cx(s, 'folded-shut'))
  add('OA-10/noseat', 'card', 'The fold opens to the no-seat sentence.', (s) => U.mast(null) + `<section class="caseroom" aria-labelledby="${s}-cr"><h3 id="${s}-cr">The case-room · ${mono('c-aspen-route')}</h3>${MARK()}${U.correctionAct({ p: `${s}-cx`, phase: 'noseat' })}</section>`)
  add('OA-10/rest', 'card', 'Opened. The event to correct is chosen from this card’s ledger (no chooser is drawn: R-10). Nothing typed.', (s) => cx(s, 'rest', {}))
  add('OA-10/harmed-named', 'card', 'Two refs typed, each checked for shape before the act arms. An apology will be owed.', (s) => cx(s, 'harmed-named', { event: CX.event, harmed: CX.harmed }))
  add('OA-10/nobody-harmed', 'card', 'No ref typed. A routine correction; no apology follows. The frame says which of the two this is.', (s) => cx(s, 'nobody-harmed', { event: CX.event }))
  add('OA-10/ready', 'card', 'Draft opened by his drawn “Draft correction” (S-09). Before the hold: what S-06 promises of a correction, under this seat’s name, and that this name will stand as the apology’s approver.', (s) => cx(s, 'ready', CX))
  add('OA-10/holding', 'card', 'The ring fills over 900ms.', (s) => cx(s, 'holding', CX))
  add('OA-10/released-early', 'card', 'Released before 900ms. Nothing was sent; the typed refs and reason remain.', (s) => cx(s, 'ready', CX))
  add('OA-10/sending', 'card', 'Sent; no answer yet; the inputs are disabled.', (s) => cx(s, 'sending', CX))
  add('OA-10/done-staged', 'card', 'staged: true. Not yet sealed; the ledger does not show it until the beat folds it, and then its headline is S-39.', (s) => cx(s, 'done-staged', CX), { focus: (s) => `${s}-cx-res` })
  add('OA-10/refused-list', 'card', 'A 422 list reached the server (the screen’s own shape check should have caught it). The fallback class.', (s) => cx(s, 'refused-list', CX), { focus: (s) => `${s}-cx-res` })
  add('OA-10/flat-miss', 'card', 'A 404, flat, shown whole.', (s) => cx(s, 'flat-miss', CX), { focus: (s) => `${s}-cx-res` })
  add('OA-10/session-ended', 'card', 'A 401 during the act. The typed refs and reason are kept.', (s) => cx(s, 'session-ended', CX), { focus: (s) => `${s}-cx-si-si-h` })
  add('OA-10/outcome-unknown', 'card', 'Sent; no answer came. The screen claims neither; it reads the card again before offering anything.', (s) => cx(s, 'unknown', CX), { focus: (s) => `${s}-cx-res` })
  add('OA-10/second', 'card', 'Pressed again after staging. A second press is a deliberate second correction that starts empty, never a retry of the first.', (s) => cx(s, 'second', CX), { focus: (s) => `${s}-cx-res` })

  const ap = (s, phase, values) => U.apologyRow({ p: `${s}-apo`, phase, values })
  add('OA-11/absent', 'card', 'No correction with harmed people on this card. No act; one sentence says so.', (s) => U.mast(ME) + U.holdsLane({ p: `${s}-hl`, card: 'c-aspen-route', rows: [`<p class="escmeta">No correction on this card names harmed people, so no apology is owed here.</p>`] }), { inherits: 'OA-10' })
  add('OA-11/waiting-fold', 'card', 'A correction is staged and not yet folded. The apology cannot be authorized yet.', (s) => lanez(s, 'c-aspen-route', [ap(s, 'waiting-fold')]), { inherits: 'OA-10' })
  add('OA-11/rest', 'card', 'The correction is folded. The row shows his seated line beside the raw reason, the count with its basis, and the name on the correction from the ledger.', (s) => lanez(s, 'c-aspen-route', [ap(s, 'rest', {})]), { inherits: 'OA-10' })
  add('OA-11/ready', 'card', 'An end time is set. Before the hold: under whose name it goes; how many people; that people under a live STOP are not sent it and are owed a human.', (s) => lanez(s, 'c-aspen-route', [ap(s, 'ready', { expiry: '2026-11-29T18:00' })]), { inherits: 'OA-10' })
  add('OA-11/done', 'card', 'Both names returned and a notice in state approved. Approved is not sent.', (s) => lanez(s, 'c-aspen-route', [ap(s, 'done')]), { inherits: 'OA-10', focus: (s) => `${s}-apo-res` })
  add('OA-11/refused-already-confessed', 'card', 'A 409: this correction already has its apology.', (s) => lanez(s, 'c-aspen-route', [ap(s, 'refused-already-confessed', { expiry: '2026-11-29T18:00' })]), { inherits: 'OA-10', focus: (s) => `${s}-apo-res` })
  add('OA-11/refused-freeze', 'card', 'A 409: sends are frozen on this campus.', (s) => lanez(s, 'c-aspen-route', [ap(s, 'refused-freeze', { expiry: '2026-11-29T18:00' })]), { inherits: 'OA-10', focus: (s) => `${s}-apo-res` })
  add('OA-11/refused-card-closed', 'card', 'A 409 whose sentence names a route path. The screen says the case must be reopened first and leads to OA-9.', (s) => lanez(s, 'c-aspen-route', [ap(s, 'refused-card-closed', { expiry: '2026-11-29T18:00' })]), { inherits: 'OA-10', focus: (s) => `${s}-apo-res` })
  add('OA-11/refused-expiry-past', 'card', 'A 422 carrying a section sign; the screen says it plainly, beside the field.', (s) => lanez(s, 'c-aspen-route', [ap(s, 'refused-expiry-past', { expiry: '2026-11-21T09:00' })]), { inherits: 'OA-10', focus: (s) => `${s}-apo-res` })

  // ════════════════════════ OA-12 · emergency handoffs (reference) ════════════════════════
  const h1 = HO('he-0201')
  const one = (s, phase, values, more, mast = ME) => U.mast(mast) + hcard(s, [hoRow(s, 0, h1, claim(h1, phase, values, more))])
  const HV = { reason: 'I am on the night desk and will follow this through to Campus Safety' }
  add('OA-12/loading', 'handoffs', 'Nothing renders.', (s) => U.mast(ME) + hcard(s, [], { loading: true }))
  add('OA-12/calm', 'handoffs', 'The read answered, and no handoff is open.', (s) => U.mast(ME) + hcard(s, [], { calm: true }))
  add('OA-12/rows', 'handoffs', 'A count line with its basis; rows oldest first, as the read orders them. Claimable rows carry the claim; an owned row carries none.', (s) => U.mast(ME) + hcard(s, allHandoffs(s)))
  add('OA-12/unreadable', 'handoffs', 'The read failed. Amber admission, never calm.', (s) => U.mast(ME) + hcard(s, [], { unreadable: { lead: 'the emergency handoffs could not be read from this seat', why: W('S-26', ['500']) } }), { focus: (s) => `${s}-ho-res` })
  add('OA-12/noseat-read', 'handoffs', 'The read answered 401.', (s) => U.mast(null) + hcard(s, [], { unreadable: { lead: 'the emergency handoffs could not be read from this seat', why: 'no operator is signed in — this read answers only to a witnessed seat' } }), { focus: (s) => `${s}-ho-res` })
  add('OA-12/more', 'handoffs', 'next_cursor is present: there are more than this page holds. The count line claims no total it does not have.', (s) => U.mast(ME) + hcard(s, allHandoffs(s), { more: true }))
  add('OA-12/row-unowned', 'handoffs', 'owner_status is unassigned. The claim is offered.', (s) => one(s, 'rest', {}))
  add('OA-12/row-owned-active', 'handoffs', 'An active operator owns it; the handle is shown. No claim.', (s) => U.mast(ME) + hcard(s, [hoRow(s, 0, HO('he-0202'))]))
  add('OA-12/row-owner-left', 'handoffs', 'owner_status is disabled: the owner left the directory. Shown as that, never as the good case. The claim is offered again.', (s) => U.mast(ME) + hcard(s, [hoRow(s, 0, HO('he-0203'), claim(HO('he-0203'), 'rest', {}))]))
  add('OA-12/row-deadline-missed', 'handoffs', 'first_deadline_missed_at holds a time. Amber, on that recorded fact; the kicker says why.', (s) => U.mast(ME) + hcard(s, [hoRow(s, 0, HO('he-0204'), claim(HO('he-0204'), 'rest', {}))]))
  add('OA-12/row-recovery-pending', 'handoffs', 'recovery_pending is true on a handoff a human had confirmed. It is open again; raw words.',
    (s) => U.mast(ME) + hcard(s, [hoRow(s, 0, { id: 'he-0199', card: 'c-loop-0199', origin: '2h', due: '00:22', owner: null, status: 'unassigned', phase: 'human_confirmed', recovery: true }, claim({ id: 'he-0199' }, 'rest', {}))]))
  add('OA-12/row-many', 'handoffs', 'Four at once. Each has its own claim and its own clock; the count is said once.', (s) => U.mast(ME) + hcard(s, allHandoffs(s), { many: true }))
  add('OA-12/noseat', 'handoffs', 'Rows from a read before the seat went. No act.', (s) => one(s, 'noseat', {}, {}, null))
  add('OA-12/rest', 'handoffs', 'A reason is asked.', (s) => one(s, 'rest', {}))
  add('OA-12/ready', 'handoffs', 'Before the hold: this seat owns the follow-through; it is not a claim that the person is safe.', (s) => one(s, 'ready', HV))
  add('OA-12/holding', 'handoffs', 'The ring fills over 900ms.', (s) => one(s, 'holding', HV))
  add('OA-12/released-early', 'handoffs', 'Released early. Nothing was sent.', (s) => one(s, 'ready', HV))
  add('OA-12/sending', 'handoffs', 'The request left with its request_id; no answer yet.', (s) => one(s, 'sending', HV))
  add('OA-12/done', 'handoffs', 'The returned episode names this seat as owner.',
    (s) => U.mast(ME) + hcard(s, [hoRow(s, 0, { ...h1, owner: 'dean-rivera', status: 'active' })], { result: U.status(`${s}-done`, `Claimed: ${mono('he-0201')} now has owner ${mono('dean-rivera')} · ${mono('owner_status: active')}.`) }), { focus: (s) => `${s}-done-res` })
  add('OA-12/refused-already-owned', 'handoffs', 'A 409 with its message. The re-read shows who.', (s) => one(s, 'refused-owned', HV, { owner: 'r-okafor' }), { focus: (s) => `${s}-h0-act-res` })
  add('OA-12/refused-no-open-task', 'handoffs', 'A 409 with its message.', (s) => one(s, 'refused-no-task', HV), { focus: (s) => `${s}-h0-act-res` })
  add('OA-12/flat-miss', 'handoffs', 'A 404 with its message.', (s) => one(s, 'flat-miss', HV), { focus: (s) => `${s}-h0-act-res` })
  add('OA-12/session-ended', 'handoffs', 'A 401. The typed reason is kept.', (s) => one(s, 'session-ended', HV), { focus: (s) => `${s}-h0-act-si-si-h` })
  add('OA-12/result-not-confirmed', 'handoffs', 'A 503: the result is not confirmed. The screen keeps the same request_id, re-reads, and offers the same request again; it never mints a new one for the same press.', (s) => one(s, 'result-not-confirmed', HV), { focus: (s) => `${s}-h0-act-res` })
  add('OA-12/second', 'handoffs', 'The same request replayed: the same episode comes back, and nothing changes.',
    (s) => U.mast(ME) + hcard(s, [hoRow(s, 0, { ...h1, owner: 'dean-rivera', status: 'active' })], { result: U.status(`${s}-done`, `The same request (${mono('rq-7d41')}) came back with the same episode: ${mono('he-0201')} is yours. Nothing changed.`) }), { focus: (s) => `${s}-done-res` })

  // ════════════════════════ FU-1 · the row, with taking ════════════════════════
  add('FU-1/untaken', 'followups', 'Nobody has taken it. The row as built, plus that fact (inside R-18) and the take act.', (s) => U.mast(ME) + inch(s, [fuRow(s, 0, FU('loop-res-05'), take(FU('loop-res-05'), 'rest'))]))
  add('FU-1/untaken-high-need', 'followups', 'As built: S-18’s loud value, amber. A high-need follow-up already pages the on-call; taking is still offered.', (s) => U.mast(ME) + inch(s, [fuRow(s, 0, FU('loop-wren'), take(FU('loop-wren'), 'rest'))]))
  const mine = { ...FU('loop-res-05'), taken: 'dean-rivera', since: '3m' }
  add('FU-1/taken-by-me', 'followups', 'This seat has it, since a time shown as elapsed age. The built close act stands.', (s) => U.mast(ME) + inch(s, [fuRow(s, 0, mine, close(mine, 'rest', {}))]))
  add('FU-1/taken-by-other', 'followups', 'A colleague has it: the handle, in mono, and since when. Whether this seat may still close or take it is his question.', (s) => U.mast(ME) + inch(s, [fuRow(s, 0, FU('loop-okafor'), otherHas(FU('loop-okafor')))]))
  add('FU-1/taken-holder-left', 'followups', 'The seat that took it left the directory. The row does not go on saying a person has it as if they were there; taking is offered again (this variant’s reading).', (s) => U.mast(ME) + inch(s, [fuRow(s, 0, FU('loop-tam'), take(FU('loop-tam'), 'rest'))]))
  add('FU-1/untaken-past-time', 'followups', 'Untaken past the campus’s time. The stale signal fires once for the notice, not once per person; amber only on a mark the wire serves, and none is served.', (s) => U.mast(ME) + inch(s, [fuRow(s, 0, FU('loop-res-06'), take(FU('loop-res-06'), 'rest'), { pastTime: true })]) + REG(18, NOWIRE(mono('stale signal · one per notice n-cadwell-0412 · not per person'))))
  add('FU-1/many', 'followups', 'Twelve opened at once on one notice. The count line is S-23. Each row stays a row; an untaken row carries one stop (the take), so the twelfth person is reached by keyboard without passing through eleven reason wells.',
    (s) => U.mast(ME) + inch(s, allFollowups(s)) + REG(23, 'with the close standing on a taken row, a lane of twelve is twelve single holds, not twelve wells'))

  // ════════════════════════ FU-2 · the take act (reference) ════════════════════════
  const f5 = FU('loop-res-05')
  const fu2 = (s, phase, more = {}, mast = ME) => U.mast(mast) + inch(s, [fuRow(s, 0, f5, take(f5, phase, more))])
  add('FU-2/noseat', 'followups', 'The built no-seat sentence S-12 already stands for the close; the take adds no second one.', (s) => fu2(s, 'noseat', {}, null))
  add('FU-2/rest', 'followups', 'Offered on an untaken row. Before the act: a named human has it; nobody has been reached by this.', (s) => fu2(s, 'rest'))
  add('FU-2/holding', 'followups', 'The ring fills over 900ms (the hold binds, in this variant’s reading of R-18).', (s) => fu2(s, 'holding'))
  add('FU-2/released-early', 'followups', 'Released early. Nothing was sent.', (s) => fu2(s, 'rest'))
  add('FU-2/sending', 'followups', 'Sent; no answer yet.', (s) => fu2(s, 'sending'))
  add('FU-2/done', 'followups', 'The re-read shows this seat has it and since when; the close act now stands on the row.',
    (s) => U.mast(ME) + inch(s, [fuRow(s, 0, { ...f5, taken: 'dean-rivera', since: '0m' }, close(f5, 'rest', {}))], { result: REGBLOCK(18, 'the take has no route today', U.status(`${s}-done`, `You have ${mono('loop-res-05')}’s follow-up. Nobody has been reached by this.`)) }), { focus: (s) => `${s}-f0-act-reason` })
  add('FU-2/refused-already-taken', 'followups', 'A colleague took it first. The refusal names the operator, never the person.', (s) => fu2(s, 'refused-taken', { by: 'ops-lead' }), { focus: (s) => `${s}-f0-act-res` })
  add('FU-2/session-ended', 'followups', 'A 401. Nothing was recorded.', (s) => fu2(s, 'session-ended'), { focus: (s) => `${s}-f0-act-si-si-h` })
  add('FU-2/outcome-unknown', 'followups', 'Sent; no answer. The screen claims neither and re-reads before offering the take again.', (s) => fu2(s, 'unknown'), { focus: (s) => `${s}-f0-act-res` })
  add('FU-2/second', 'followups', 'Pressed again by the same seat: nothing changes; the row already says this seat has it, and no take is offered on a taken row.',
    (s) => U.mast(ME) + inch(s, [fuRow(s, 0, { ...f5, taken: 'dean-rivera', since: '1m' }, close(f5, 'rest', {}))], { result: REGBLOCK(18, 'the take has no route today', U.status(`${s}-done`, `Already yours: ${mono('loop-res-05')}’s follow-up, since ${mono('1m')}. Nothing changed.`)) }), { focus: (s) => `${s}-done-res` })

  // ════════════════════════ FU-3 · closing a taken follow-up ════════════════════════
  add('FU-3/close-by-taker', 'followups', 'The seat that has it closes it with the built ceremony: S-13 to S-17, unchanged.', (s) => U.mast(ME) + inch(s, [fuRow(s, 0, mine, close(mine, 'ready', { reason: 'Called her at the Hargrove Hall desk phone; she has the update' }))]), { inherits: 'FU-2' })
  add('FU-3/close-by-other', 'followups', 'Another seat would close what a colleague took. Whether that is allowed, and what the taker is told, is his: the frame shows the question, not an answer.', (s) => U.mast(ME) + inch(s, [fuRow(s, 0, FU('loop-okafor'), otherHas(FU('loop-okafor')))]), { inherits: 'FU-2' })

  return F
}
