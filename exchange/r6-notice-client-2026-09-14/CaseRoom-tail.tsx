// Q6 replaces the duration requirement; the original source and its timer
// witnesses remain in the frozen input manifest. No approval/send authority
// or refusal-state expansion is introduced by this interaction.
const APPROVABLE = ['draft', 'pending_approval']
const REFUSABLE = APPROVABLE
type Visit = { identity: string; cardId: string; revoked: boolean }
type Attempt = { token: number; noticeId: string; tenantId: string; cardId: string;
  visit: Visit; act: NoticeAct; kind: 'pending' | ConfirmationResult['kind']; message: string }
type Ledger = {
  visit: Visit; records: Attempt[]; revoke: (visit: Visit) => void;
  begin: (review: NoticeReview, act: NoticeAct) => number | null;
  finish: (token: number, outcome: ConfirmationResult, detached: boolean) => void
}
const Attempts = createContext<Ledger | null>(null)
const identityOf = (s: Seat | null) => JSON.stringify(s ? actorValues(s) : null)

function DraftWords({ w }: { w: NoticeWords }) {
  return w.body !== null ? <div className="well draftwell">“{w.body}”</div>
    : <p className="terms"><b className="warn">{w.refusal}</b></p>
}
function AudienceTerms({ count, expiry }: { count: number | null; expiry: string | null }) {
  return <p className="terms">{count === null ? <b className="warn">
    no sealed assessment in this notice’s lineage — the consequence cannot be stated,
    so this notice cannot be signed here
  </b> : <><b>{count}</b>{count === 1 ? ' person' : ' people'} in the bound audience ·
    {expiry ? ` valid until ${clock(expiry)}` : ' no expiry set yet'}</>}</p>
}
function ReviewFacts({ r }: { r: NoticeReview }) {
  const n = noticeTerms(r)
  return <>
    <dl className="contactreview">
      <dt>Notice</dt><dd className="mono">{n.notice_id}</dd>
      <dt>Card</dt><dd className="mono">{n.card_id}</dd>
      <dt>State</dt><dd>{sentence(`notice_state:${n.state}`) ?? n.state}</dd>
      <dt>Notice owner</dt><dd>{n.owner_ref}</dd>
      <dt>Urgency</dt><dd>{n.urgency ?? 'None recorded'}</dd>
      <dt>Harm correction</dt><dd>{n.harm_correction ? 'Yes' : 'No'}</dd>
      <dt>Expiry</dt><dd>{n.expiry ?? 'None recorded'}</dd>
      {n.correction_event_id && <><dt>Correction event</dt><dd className="mono">{n.correction_event_id}</dd></>}
      <dt>Acting operator</dt><dd>{r.actor.display_name} ({r.actor.handle})</dd>
      <dt>Seat</dt><dd>{r.actor.seat}</dd>
      <dt>{r.format === 'notice-refusal-review/v1' ? 'Reason to be recorded' : 'Your reason'}</dt>
      <dd className="reasonin">{r.format === 'notice-refusal-review/v1' ? r.recorded_reason : r.reason}</dd>
    </dl>
    {r.format === 'notice-approval-action-review/v1' ? <>
      <DraftWords w={{ source: 'notice_columns', body: r.approval.view.rendered_body,
        refusal: null, instruction: r.approval.view.instruction }} />
      <AudienceTerms count={r.approval.view.recipient_count} expiry={r.approval.expiry} />
      <details className="terms">
        {/* COPY review:summary / attribution / limit · D10-RAT 2026-09-14 */}
        <summary>Audience summary</summary>
        <p>Notice owner: {r.approval.owner_ref}. Criteria version: {r.approval.view.criteria_version}.</p>
        <p>This view does not show restricted audience details.</p>
      </details>
      <p className="wnote"><b>{r.approval.view.recipient_count}
        {r.approval.view.recipient_count === 1 ? ' person' : ' people'} in the bound audience.</b>
        <span className="wmeta">a to-be-reached count — the audience this signature binds, never a delivery</span>
      </p>
    </> : <>
      <DraftWords w={r.words} />
      <p className="terms">A refusal ends this notice. It can never be signed or sent afterwards.</p>
      <p className="wnote"><b>Nobody is reached.</b>
        <span className="wmeta">your reason is sealed on the record under your name — nothing carries it to the drafter</span>
      </p>
    </>}
  </>
}

function NoticeAction({ n, cardId, seat, act, ownToken }: {
  n: CardNotice; cardId: string; seat: Seat; act: NoticeAct;
  ownToken: { current: number | null }
}) {
  const ledger = useContext(Attempts)!
  const [reason, setReason] = useState('')
  const reasonInput = useRef<HTMLInputElement>(null)
  const mounted = useRef(true)
  useEffect(() => { mounted.current = true; return () => { mounted.current = false } }, [])
  const prior = ledger.records.find(r => r.noticeId === n.notice_id)
  const blocked = !!prior && prior.kind !== 'refused'
  const proposal: Proposal = Object.freeze({ act, cardId, noticeId: n.notice_id,
    actor: copyActor(seat), reason })
  const revision = JSON.stringify([act, cardId, noticeRevision(n), actorValues(seat), reason])
  const approving = act === 'approve'
  const ready = !blocked && validReason(reason) && (approving
    ? n.recipient_count !== null && n.words.body !== null : true)
  async function send(r: NoticeReview): Promise<ConfirmationResult> {
    let response: Response
    try {
      response = await fetch(`/api/console/notices/${noticeTerms(r).notice_id}/${act}`, {
        method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(finalBody(r)),
      })
    } catch { return { kind: 'uncertain', message: UNKNOWN } }
    if (response.status === 401) ledger.revoke(ledger.visit)
    const body: unknown = await response.json().catch(() => null)
    if (!response.ok) {
      if (!REFUSAL_STATUSES.includes(response.status) || !refusalBody(body)) return { kind: 'uncertain', message: UNKNOWN }
      return { kind: 'refused', message: typeof body.detail === 'string' ? body.detail
        : approving ? `the approval was refused (${response.status})` : `the refusal was refused (${response.status})` }
    }
    const message = completion(body, r)
    return message ? { kind: 'completed', message } : { kind: 'uncertain', message: UNKNOWN }
  }
  async function confirm(r: NoticeReview): Promise<ConfirmationResult> {
    const token = ledger.begin(r, act)
    if (token === null) return { kind: 'uncertain', message: PRIOR_ATTEMPT }
    ownToken.current = token
    const outcome = await send(r)
    ledger.finish(token, outcome, !mounted.current)
    return outcome
  }
  return <div className={`theact${approving ? '' : ' refuseact'}`}>
    <ReviewConfirm proposal={proposal} revision={revision} ready={ready}
      openLabel={approving ? 'Review notice approval' : 'Review notice refusal'}
      confirmLabel={approving ? 'Approve this notice' : 'Refuse this notice'}
      editFocusRef={reasonInput} onCancel={() => setReason('')}
      prepareReview={p => prepare(p, () => ledger.revoke(ledger.visit))}
      onConfirm={confirm} renderReview={r => <ReviewFacts r={r} />}
      confirmDetails={r => <>{approving ? 'approved' : 'refused'} by {r.actor.display_name} · reason required</>}
      changedMessage={CHANGED} uncertainMessage={UNKNOWN}
      preparingMessage={approving ? 'The notice approval review is being prepared.' : 'The notice refusal review is being prepared.'}
      pendingMessage={approving ? 'The notice approval request is in progress.' : 'The notice refusal request is in progress.'}
      editing={<>
        {approving && <Kicker n={n} />}
        <h4>{approving ? 'Approve this notice' : 'Refuse this notice'}</h4>
        {approving ? <><DraftWords w={n.words} /><AudienceTerms count={n.recipient_count} expiry={n.expiry} />
          <p className="termsmeta">cap · channel order withheld from this read — not yet on the wire</p></>
          : <p className="terms">A refusal ends this notice. It can never be signed or sent afterwards.</p>}
        <label className="reasonlabel" htmlFor={`${act}-${n.notice_id}`}>
          {approving ? 'Why this notice, in your words' : 'Why you are refusing, in your words'}
        </label>
        <input ref={reasonInput} id={`${act}-${n.notice_id}`} className="reasonin" value={reason}
          disabled={blocked} onChange={e => setReason(e.target.value)} />
      </>} />
  </div>
}

function NoticeActions({ n, cardId, seat, statusRef }: {
  n: CardNotice; cardId: string; seat: Seat | null;
  statusRef: (token: number, node: HTMLParagraphElement | null) => void
}) {
  const ledger = useContext(Attempts)!
  const ownToken = useRef<number | null>(null)
  const prior = ledger.records.find(r => r.noticeId === n.notice_id)
  if (seat && prior && prior.kind !== 'refused' && prior.token !== ownToken.current) {
    return <p className="refused" role="status" tabIndex={-1} ref={node => statusRef(prior.token, node)}>
      {prior.visit === ledger.visit ? prior.message : PRIOR_ATTEMPT}
    </p>
  }
  if (!seat) return <>
    <div className="theact"><Kicker n={n} /><h4>Approve this notice</h4>
      <DraftWords w={n.words} /><AudienceTerms count={n.recipient_count} expiry={n.expiry} />
      <p className="unsigned">Asking is free; acting signs your name. Sign in to approve this notice.</p>
    </div>
    <div className="theact refuseact"><h4>Refuse this notice</h4>
      <p className="terms">A refusal ends this notice. It can never be signed or sent afterwards.</p>
      <p className="unsigned">Asking is free; acting signs your name. Sign in to refuse this notice.</p>
    </div>
  </>
  return <><NoticeAction n={n} cardId={cardId} seat={seat} act="approve" ownToken={ownToken} />
    <NoticeAction n={n} cardId={cardId} seat={seat} act="reject" ownToken={ownToken} /></>
}

export function CaseRoom({ cardId, seat: suppliedSeat = null }: { cardId: string; seat?: Seat | null }) {
  const seat = validSeat(suppliedSeat) ? suppliedSeat : null
  const identity = identityOf(seat)
  const visitRef = useRef<Visit>({ identity, cardId, revoked: false })
  if (visitRef.current.identity !== identity || visitRef.current.cardId !== cardId) {
    visitRef.current = { identity, cardId, revoked: false }
  }
  const visit = visitRef.current
  type Read = { visit: Visit | null; data: CardNotices | null; error: string | null; state: 'loading' | 'done' | 'failed' }
  const [read, setRead] = useState<Read>({ visit: null, data: null, error: null, state: 'loading' })
  const [generation, setGeneration] = useState(0), [records, setRecords] = useState<Attempt[]>([])
  const readVisit = useRef<Visit | null>(null), recordsRef = useRef<Attempt[]>([]), nextToken = useRef(0)
  const alive = useRef(true), focusToken = useRef<number | null>(null)
  const statusRefs = useRef(new Map<number, HTMLParagraphElement>())
  const sessionStatus = useRef<HTMLParagraphElement>(null)
  useEffect(() => { alive.current = true; return () => { alive.current = false } }, [])
  function current(origin: Visit) { return alive.current && visitRef.current === origin }
  function publish(next: Attempt[]) { recordsRef.current = next; if (alive.current) setRecords(next) }
  function revoke(origin: Visit) {
    if (!current(origin) || origin.revoked) return
    const revoked = { ...origin, revoked: true }
    visitRef.current = revoked; readVisit.current = null; focusToken.current = null
    setRead({ visit: revoked, data: null, error: null, state: 'failed' })
    // No automatic GET requalifies an acting session. The new visit is
    // revoked; explicit public rereading remains possible below.
  }
  const activeRecords = records.filter(r => r.tenantId === seat?.tenant_id && r.cardId === cardId)
  const ledger: Ledger = { visit, records: activeRecords, revoke,
    begin(review, act) {
      const n = noticeTerms(review)
      if (!current(visit) || visit.revoked || readVisit.current !== visit
        || n.card_id !== cardId || identityOf(review.actor) !== visit.identity
        || recordsRef.current.some(r => r.tenantId === n.tenant_id && r.noticeId === n.notice_id && r.kind !== 'refused')) return null
      const token = ++nextToken.current
      const message = act === 'approve' ? 'The notice approval request is in progress.' : 'The notice refusal request is in progress.'
      publish([...recordsRef.current.filter(r => !(r.tenantId === n.tenant_id && r.noticeId === n.notice_id)),
        { token, noticeId: n.notice_id, tenantId: n.tenant_id, cardId, visit, act, kind: 'pending', message }])
      return token
    },
    finish(token, outcome, detached) {
      const original = recordsRef.current.find(r => r.token === token && r.kind === 'pending')
      if (!alive.current || !original) return
      const foreground = current(original.visit) && !original.visit.revoked
      publish(recordsRef.current.map(r => r.token === token ? { ...r, ...outcome } : r))
      if (foreground && (outcome.kind === 'completed' || detached)) focusToken.current = token
      if (foreground && outcome.kind === 'completed') {
        setRead({ visit, data: null, error: null, state: 'loading' })
        setGeneration(n => n + 1)
      }
    },
  }
  useLayoutEffect(() => { if (visit.revoked) sessionStatus.current?.focus() }, [visit])
  useLayoutEffect(() => {
    if (visit.revoked || focusToken.current === null) return
    const record = recordsRef.current.find(r => r.token === focusToken.current)
    if (!record || record.visit !== visit) { focusToken.current = null; return }
    const node = statusRefs.current.get(record.token)
    if (node) { node.focus(); focusToken.current = null }
  }, [visit, records, read])
  useEffect(() => {
    if (visit.revoked && generation === 0) return
    let live = true
    // Revocation changes the visit but does not itself authorize a reread.
    if (visit.revoked && read.visit === visit && read.state === 'failed' && read.error === null) return
    setRead({ visit, data: null, error: null, state: 'loading' })
    fetch(`/api/console/cards/${cardId}/notices`).then(async response => {
      if (!live || !current(visit)) return
      if (response.status === 401) {
        if (!visit.revoked) revoke(visit)
        else setRead({ visit, data: null, error: SESSION_REQUIRED, state: 'failed' })
        return
      }
      const body: unknown = await response.json().catch(() => null)
      if (!live || !current(visit)) return
      if (!response.ok) throw new Error(refusalBody(body) && typeof body.detail === 'string'
        ? body.detail : `the read failed (${response.status})`)
      const data = parseNotices(body, cardId)
      if (!data) throw new Error('the read answered with no record')
      readVisit.current = visit
      setRead({ visit, data, error: null, state: 'done' })
    }).catch((error: Error) => {
      if (live && current(visit)) setRead({ visit, data: null, error: error.message, state: 'failed' })
    })
    return () => { live = false }
  }, [cardId, generation, visit])
  const data = read.visit === visit ? read.data : null
  const error = read.visit === visit ? read.error : null
  const visibleRecords = !visit.revoked && readVisit.current === visit ? activeRecords.filter(r => r.visit === visit) : []
  function statusRef(token: number, node: HTMLParagraphElement | null) {
    if (node) statusRefs.current.set(token, node); else statusRefs.current.delete(token)
  }
  if (!data && !error && !visit.revoked && visibleRecords.length === 0) return null
  return <Attempts.Provider value={ledger}><section className="caseroom">
    {visit.revoked && <p className="refused" role="status" tabIndex={-1} ref={sessionStatus}>{SESSION_REQUIRED}</p>}
    {visibleRecords.filter(r => !data?.notices.some(n => n.notice_id === r.noticeId && APPROVABLE.includes(n.state))).map(r =>
      <p key={r.token} className="refused" role="status" tabIndex={-1} ref={node => statusRef(r.token, node)}>
        {r.message}{r.kind === 'completed' ? read.state === 'loading' ? ' The notice record is being reloaded.'
          : read.state === 'failed' ? ' The notice record could not be reloaded.' : ' The notice record was reloaded.' : ''}
      </p>)}
    {error && <div className="who" role="status"><b>✕ no case</b>{` — ${error}`}</div>}
    <button type="button" className="ghost" onClick={() => {
      setRead({ visit, data: null, error: null, state: 'loading' }); setGeneration(n => n + 1)
    }}>Reload case</button>
    {data && data.notices.length === 0 && !activeRecords.some(r => r.kind === 'pending' || r.kind === 'uncertain')
      && <p>No notice has been drafted on this card yet.</p>}
    {data?.notices.map(n => <article className="card casenote" key={n.notice_id}>
      <Kicker n={n} /><h3>Notice</h3><Triad n={n} /><Delivery n={n} />
      {n.confession && <ConfessionLine c={n.confession} />}
      {APPROVABLE.includes(n.state) && REFUSABLE.includes(n.state) && <NoticeActions
        key={`${identity}:${cardId}:${visit.revoked}:${generation}:${n.notice_id}`}
        n={n} cardId={cardId} seat={visit.revoked ? null : seat} statusRef={statusRef} />}
    </article>)}
  </section></Attempts.Provider>
}
