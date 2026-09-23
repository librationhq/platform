import { sentence } from './lexicon'
import { createContext, useContext, useEffect, useLayoutEffect, useRef, useState } from 'react'
import type { ReactNode } from 'react'
import {validSeat, GUARDED_ADMISSION} from './consoleSession'
import type {SessionBoundary} from './consoleSession'
import { ReviewConfirm } from './ReviewConfirm'
import { isActionRefusal } from './actionResponse'
import type { ConfirmationResult } from './ReviewConfirm'
import { hasVisibleCharacter } from './reason'
import { CHANGED, UNKNOWN, REFUSAL_STATUSES, completion, copyActor, endpoint, intentRevision, isHandle, isId, minutesValue, prepare, proposalBody } from './dispatchReview'
import type { Act, DispatchAssignment, DispatchPage, Intent, Proposal, Review, Seat } from './dispatchReview'
export type { DispatchAssignment, DispatchPage, Seat } from './dispatchReview'
export type OpenDispatch = { pages: DispatchPage[]; assignments: DispatchAssignment[] }

// The five existing Dispatch acts retain their consequence/reason boundaries.
// Native review/confirmation implements approved Q6 labels. Authority and
// final actor/context binding belong to the accompanying server candidate.
// Historical timer/copy commentary remains in the original source manifest.
const LABELS: Record<Act, [string, string, string, string]> = {
  page_ack: ['Review page acknowledgment', 'Acknowledge this page', 'The page stops waiting.', 'an answer by name — never the breach beneath it closed'],
  assignment_ack: ['Review assignment acknowledgment', 'Acknowledge this assignment', 'The work clock starts.', "your own statement, sealed in your name - the guard admits only the assignee's seat"],
  on_behalf: ['Review acknowledgment closure', 'Close acknowledgment on their behalf', 'The ack closes on their behalf.', "your own act, sealed in your name, for the absent assignee — never dressed as their statement"],
  assign: ['Review assignment', 'Assign this case', 'One card lands on a named seat.', 'an assignment recorded — never the work begun'],
  reassign: ['Review reassignment', 'Reassign this case', 'The assignment passes to a new seat.', "the old assignment closes in your name, with your reason — the new seat's clock starts fresh"],
}
type Visit = { readonly identity: string; readonly number: number; readonly version: number; readonly revoked: boolean }
const sessionUnavailable = 'no operator is signed in — pages and assignments answer only to a witnessed seat'
const identityOf = (seat: Seat | null) => JSON.stringify(seat ? [seat.operator_id, seat.handle, seat.display_name, seat.tenant_id, seat.seat] : null)
type Attempt = { token: number; key: string; tenantId: string; visit: Visit; kind: 'pending' | ConfirmationResult['kind']; message: string; context: string; inlineStatus: boolean }
type Ledger = {
  records: Attempt[]
  visit: Visit
  revoke: (visit: Visit) => void
  begin: (key: string, message: string, actor: Seat, context: string) => number | null
  releaseStatus: (token: number) => void
  finish: (key: string, token: number, outcome: ConfirmationResult, detached: boolean) => void
}
const Attempts = createContext<Ledger | null>(null)

function age(iso: string): string {
  const opened = new Date(iso).getTime()
  if (Number.isNaN(opened)) return ''
  const mins = Math.max(0, Math.floor((Date.now() - opened) / 60000))
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  return hours < 24 ? `${hours}h` : `${Math.floor(hours / 24)}d`
}
function ackState(iso: string): string {
  const due = new Date(iso).getTime()
  return Number.isNaN(due) ? '' : due < Date.now() ? 'ack overdue' : 'ack due'
}
function Unsigned({ act }: { act: string }) {
  return <p className="unsigned">Asking is free; acting signs your name. Sign in to {act}.</p>
}
function Fact({ label, children }: { label: string; children: ReactNode }) {
  return <><dt>{label}</dt><dd>{children}</dd></>
}
function ReviewFacts({ review: r }: { review: Review }) {
  const t = r.target, a = t.assignment, p = t.page, c = t.card
  return <>
    <dl className="contactreview">
      <Fact label="Acting as">{r.actor.display_name} ({r.actor.handle}) · {r.actor.seat}</Fact>
      {p && <>
        <Fact label="Page">{p.page_id}</Fact>
        <Fact label="Subject">{p.subject_kind} · {p.subject_id}</Fact>
        {p.card_id && <Fact label="Card">{p.card_id}</Fact>}
        <Fact label="Contact and channel">{p.contact_ref} · {p.channel}</Fact>
        <Fact label="Sent">{p.sent_at}</Fact>
        <Fact label="Acknowledgment deadline">{p.ack_deadline}</Fact>
        <Fact label="Stale mark">{p.stale_sealed_at ?? 'None'}</Fact>
        <Fact label="Acknowledged">No</Fact>
      </>}
      {c && <>
        <Fact label="Card">{c.card_id}</Fact>
        <Fact label="Current card state">{c.base}</Fact>
        <Fact label="Current resolve state">{c.resolve}</Fact>
        {t.resolve_after !== null && <Fact label="Resulting resolve state">{t.resolve_after}</Fact>}
        <Fact label="Protect state">{c.protect}</Fact>
        <Fact label="Emergency overlay">{c.overlay}</Fact>
        <Fact label="Prior terminal state">{c.prior_terminal ?? 'None'}</Fact>
        <Fact label="Stale pending">{c.stale_pending ? 'Yes' : 'No'}</Fact>
      </>}
      {a && <>
        <Fact label="Current assignment">{a.assignment_id} · {a.state}</Fact>
        <Fact label="Current assignee">{a.assignee_ref ?? 'None'}</Fact>
        <Fact label="Assigned">{a.assigned_at ?? 'None'}</Fact>
        <Fact label="Acknowledgment deadline">{a.ack_deadline ?? 'None'}</Fact>
      </>}
      {r.act === 'assign' && !a && <Fact label="Current assignment">None</Fact>}
      {t.assignee && <>
        <Fact label="Proposed assignee">{t.assignee.handle}</Fact>
        <Fact label="Proposed seat active">{t.assignee.active ? 'Yes' : 'No'}</Fact>
        <Fact label="Proposed acknowledgment deadline">Within {r.proposal.ack_minutes} minutes of assignment</Fact>
      </>}
      {r.proposal.reason !== undefined && <Fact label="Your reason">{r.proposal.reason}</Fact>}
    </dl>
    <p className="wnote"><b>{LABELS[r.act][2]}</b><span className="wmeta">{LABELS[r.act][3]}</span></p>
  </>
}

function DispatchAct({ act, seat, page = null, assignment = null }: {
  act: Act; seat: Seat; page?: DispatchPage | null; assignment?: DispatchAssignment | null
}) {
  const ledger = useContext(Attempts)!
  const [card, setCard] = useState(''), [assignee, setAssignee] = useState('')
  const [minutes, setMinutes] = useState('30'), [reason, setReason] = useState('')
  const firstInput = useRef<HTMLInputElement>(null)
  const mounted = useRef(true), ownToken = useRef<number | null>(null)
  useEffect(() => {
    mounted.current = true
    return () => {
      mounted.current = false
      if (ownToken.current !== null) ledger.releaseStatus(ownToken.current)
    }
  }, [])
  const id = act === 'page_ack' ? page!.page_id : act === 'assign' ? card.trim().toLowerCase() : assignment!.assignment_id
  const key = `${act}:${id}`
  const record = ledger.records.find(r => r.key === key)
  const blocked = !!record && record.kind !== 'refused' && record.token !== ownToken.current
  const needsReason = act === 'on_behalf' || act === 'reassign'
  const proposesSeat = act === 'assign' || act === 'reassign'
  const mins = minutesValue(minutes)
  const proposal: Proposal = proposalBody(act, { reason, assignee_ref: assignee.trim(), ack_minutes: mins ?? undefined })
  // Each render copies just the finite observed wire scalars. No React props
  // or opaque object are serialized as an authority token.
  const intent: Intent = { act, id, actor: copyActor(seat), proposal,
    page: page ? { page_id: page.page_id, subject_kind: page.subject_kind, subject_id: page.subject_id, card_id: page.card_id, contact_ref: page.contact_ref, channel: page.channel, sent_at: page.sent_at, ack_deadline: page.ack_deadline, stale_sealed_at: page.stale_sealed_at } : null,
    assignment: assignment ? { assignment_id: assignment.assignment_id, card_id: assignment.card_id, assignee_ref: assignment.assignee_ref, assigned_at: assignment.assigned_at, ack_deadline: assignment.ack_deadline } : null }
  const ready = isId(id) && !blocked && (!needsReason || (reason.length <= 2000 && hasVisibleCharacter(reason) && !/[\r\n\u2028\u2029]/.test(reason)))
    && (!proposesSeat || (mins !== null && isHandle(assignee.trim())))
  // Include raw edit values as well: changing text and returning to the
  // equivalent normalized proposal still invalidates the prior review.
  const revision = JSON.stringify([intentRevision(intent), card, assignee, minutes, reason])
  function reset() { setReason(''); setAssignee(''); setMinutes('30'); if (act === 'assign') setCard('') }
  async function commit(r: Review): Promise<ConfirmationResult> {
    const attemptKey = `${r.act}:${r.act === 'page_ack' ? r.target.page!.page_id : r.act === 'assign' ? r.target.card!.card_id : r.target.assignment!.assignment_id}`
    const context = `${LABELS[r.act][0]} · ${attemptKey.slice(attemptKey.indexOf(':') + 1)} · ${r.actor.display_name} (${r.actor.handle}) · ${r.actor.seat}`
    const pending = `${context} — Waiting for the action result.`
    const token = ledger.begin(attemptKey, pending, r.actor, context)
    if (token === null) return { kind: 'uncertain', message: UNKNOWN }
    ownToken.current = token
    let outcome: ConfirmationResult = { kind: 'uncertain', message: `${context} — ${UNKNOWN}` }
    try {
      const response = await fetch(endpoint(r.act, attemptKey.slice(attemptKey.indexOf(':') + 1)), {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ ...proposalBody(r.act, r.proposal), review_commitment: r.commitment }),
      })
      if (response.status === 401) ledger.revoke(ledger.visit)
      const body: unknown = await response.json().catch(() => null)
      if (response.ok) {
        const message = completion(body, r)
        if (message) outcome = { kind: 'completed', message }
      } else if (REFUSAL_STATUSES.includes(response.status) && isActionRefusal(response.status, body)) {
        outcome = { kind: 'refused', message: `This attempt was refused.${typeof body.detail === 'string' ? ` ${body.detail}` : ''} Return to editing and review the current record before confirming again.` }
      }
    } catch { /* An unreadable response cannot establish whether the act took effect. */ }
    ledger.finish(attemptKey, token, outcome, !mounted.current)
    return outcome
  }
  const inputId = `${act}-${id}`
  const editing = <>
    {act === 'on_behalf' && <p className="escmeta">An acknowledgment is the assignee's own act — and <span className="mono">{assignment!.assignee_ref}</span> is not at this seat.</p>}
    {act === 'assign' && <><label className="reasonlabel" htmlFor={`${inputId}-card`}>The card to assign, by its id</label><input ref={firstInput} id={`${inputId}-card`} className="reasonin" value={card} onChange={e => setCard(e.target.value)} /></>}
    {proposesSeat && <>
      <label className="reasonlabel" htmlFor={`${inputId}-seat`}>{act === 'assign' ? 'The seat that takes it' : 'The seat that takes it now'}</label>
      <input ref={act === 'reassign' ? firstInput : undefined} id={`${inputId}-seat`} className="reasonin" maxLength={64} value={assignee} onChange={e => setAssignee(e.target.value)} />
      <label className="reasonlabel" htmlFor={`${inputId}-minutes`}>Minutes allowed to acknowledge</label>
      <input id={`${inputId}-minutes`} className="reasonin" type="text" inputMode="numeric" value={minutes} onChange={e => setMinutes(e.target.value)} />
    </>}
    {needsReason && <>
      <label className="reasonlabel" htmlFor={`${inputId}-reason`}>{act === 'on_behalf' ? `Why you are closing this for ${assignment!.assignee_ref}, in your words` : 'Why this passes to another seat, in your words'}</label>
      <input ref={act === 'on_behalf' ? firstInput : undefined} id={`${inputId}-reason`} className="reasonin" maxLength={2000} value={reason} onChange={e => setReason(e.target.value)} />
    </>}
  </>
  return <div className="escact">
    <ReviewConfirm proposal={intent} revision={revision} ready={ready}
      openLabel={LABELS[act][0]} confirmLabel={LABELS[act][1]} editing={editing} editFocusRef={firstInput}
      prepareReview={proposal => prepare(proposal, () => ledger.revoke(ledger.visit))} renderReview={r => <ReviewFacts review={r} />}
      confirmDetails={r => <>by {r.actor.display_name} ({r.actor.handle}){needsReason ? ' · reason required' : ''}</>}
      onConfirm={commit} onCancel={reset} changedMessage={CHANGED} uncertainMessage={UNKNOWN}
      preparingMessage="Reading the current record for review." pendingMessage={ledger.records.find(r => r.token === ownToken.current)?.message ?? 'Waiting for the action result.'} />
    {blocked && <p className="refused">This action has an earlier attempt in this view. It cannot be repeated here.</p>}
  </div>
}

function PageRow({ p, seat }: { p: DispatchPage; seat: Seat | null }) {
  const stale = p.stale_sealed_at !== null
  return <div className={`esc${stale ? ' high' : ''}`}>
    <div className="esckick">{stale ? 'stale — its ack clock ran out · unanswered' : 'unanswered'}</div>
    <div className="escwho">{p.subject_kind}</div>
    <div className="escmeta"><span className="mono">{p.subject_id}</span>{p.card_id && <> · card <span className="mono">{p.card_id}</span></>} · <span className="mono">{p.channel}</span> → <span className="mono">{p.contact_ref}</span> · sent <span className="mono">{age(p.sent_at)}</span> · {ackState(p.ack_deadline)}</div>
    {seat ? <DispatchAct act="page_ack" page={p} seat={seat} /> : <Unsigned act="acknowledge this page" />}
  </div>
}
function AssignmentRow({ a, seat }: { a: DispatchAssignment; seat: Seat | null }) {
  return <div className="esc">
    <div className="esckick">assigned · unacknowledged</div><div className="escwho">{a.card_id}</div>
    <div className="escmeta">→ <span className="mono">{a.assignee_ref}</span> · assigned <span className="mono">{age(a.assigned_at)}</span> · {ackState(a.ack_deadline)}</div>
    {seat ? <><DispatchAct act={a.assignee_ref === seat.handle ? 'assignment_ack' : 'on_behalf'} assignment={a} seat={seat} /><DispatchAct act="reassign" assignment={a} seat={seat} /></> : <Unsigned act="acknowledge this assignment" />}
  </div>
}

export function Dispatch({ seat: suppliedSeat = null, sessionVersion = 0, onUnauthorized }: { seat?: Seat | null } & SessionBoundary = {}) {
  const seat = validSeat(suppliedSeat) ? suppliedSeat : null
  const identity = identityOf(seat)
  const visitRef = useRef<Visit>({ identity, number: 0, version: sessionVersion, revoked: false })
  const qualifiedVisit = useRef<Visit | null>(null), focusToken = useRef<number | null>(null)
  if (visitRef.current.identity !== identity || visitRef.current.version !== sessionVersion) {
    visitRef.current = { identity, number: visitRef.current.number + 1, version: sessionVersion, revoked: false }
    qualifiedVisit.current = null; focusToken.current = null
  }
  // Object identity is an ephemeral UI visit boundary, not server authority.
  // A -> B -> A and current-visit revocation never revive an older callback.
  const visit = visitRef.current
  type Read = { visit: Visit | null; state: 'loading' | 'done' | 'failed'; data: OpenDispatch | null; error: string | null }
  const [read, setRead] = useState<Read>({ visit: null, state: 'loading', data: null, error: null })
  const [acted, setActed] = useState(0), [records, setRecords] = useState<Attempt[]>([])
  const recordRef = useRef<Attempt[]>([]), nextToken = useRef(0)
  const statusRefs = useRef(new Map<number, HTMLParagraphElement>())
  const sessionStatus = useRef<HTMLParagraphElement>(null)
  const surface = useRef<HTMLElement>(null), restoreSessionFocus = useRef<Element | null>(null)
  const alive = useRef(true)
  useEffect(() => { alive.current = true; return () => { alive.current = false } }, [])
  function current(origin: Visit) { return alive.current && visitRef.current === origin && !origin.revoked }
  function publish(next: Attempt[]) { recordRef.current = next; if (alive.current) setRecords(next) }
  function revoke(origin: Visit) {
    if (!current(origin)) return
    // Redaction is unconditional; recovery focus belongs only to a removed control here.
    restoreSessionFocus.current = surface.current?.contains(document.activeElement) ? document.activeElement : null
    const revoked = { ...origin, revoked: true }
    visitRef.current = revoked; qualifiedVisit.current = null; focusToken.current = null
    // This also invalidates already-issued GETs before their next await ends.
    // No same-visit read or late success is allowed to clear the revocation.
    setRead({ visit: revoked, state: 'failed', data: null, error: sessionUnavailable })
    onUnauthorized?.()
  }
  const ledger: Ledger = { visit, revoke, records: records.filter(r => r.tenantId === seat?.tenant_id),
    begin(key, message, actor, context) {
      if (!current(visit) || qualifiedVisit.current !== visit || identityOf(actor) !== visit.identity
        || recordRef.current.some(r => r.key === key && r.tenantId === actor.tenant_id && r.kind !== 'refused')) return null
      const token = ++nextToken.current
      publish([...recordRef.current.filter(r => !(r.key === key && r.tenantId === actor.tenant_id)), { key, token, tenantId: actor.tenant_id, visit, kind: 'pending', message, context, inlineStatus: true }])
      return token
    },
    releaseStatus(token) {
      // Display ownership never clears an attempt or grants permission to act.
      // Promotion during a sibling reread does not claim keyboard focus.
      if (!alive.current || !recordRef.current.some(r => r.token === token && r.inlineStatus)) return
      publish(recordRef.current.map(r => r.token === token ? { ...r, inlineStatus: false } : r))
    },
    finish(key, token, outcome, detached) {
      const original = recordRef.current.find(r => r.key === key && r.token === token && r.kind === 'pending')
      if (!alive.current || !original) return
      // Settling old truth is separate from authority to disturb this visit.
      const foreground = current(original.visit) && qualifiedVisit.current === original.visit
      if (foreground && (outcome.kind === 'completed' || detached)) focusToken.current = token
      publish(recordRef.current.map(r => r.token === token ? { ...r, ...outcome, inlineStatus: outcome.kind !== 'completed' && !detached } : r))
      if (foreground && outcome.kind === 'completed') {
        setRead({ visit: original.visit, state: 'loading', data: null, error: null })
        setActed(n => n + 1)
      }
    },
  }
  useLayoutEffect(() => {
    const prior = restoreSessionFocus.current
    restoreSessionFocus.current = null
    if (visit.revoked && prior && !prior.isConnected && document.activeElement === document.body) {
      sessionStatus.current?.focus()
    }
  }, [visit])
  useLayoutEffect(() => {
    if (visit.revoked) return
    if (focusToken.current !== null) {
      const original = recordRef.current.find(r => r.token === focusToken.current)
      if (!original || original.visit !== visit) { focusToken.current = null; return }
      const node = statusRefs.current.get(focusToken.current)
      if (node) { node.focus(); focusToken.current = null }
    }
  }, [records, read.state, visit])
  useEffect(() => {
    if (visit.revoked || !seat) return
    let live = true
    setRead({ visit, state: 'loading', data: null, error: null })
    fetch('/api/console/dispatch').then(async response => {
      if (!live || !current(visit)) return
      if (response.status === 401) { revoke(visit); return }
      if (!response.ok) {
        const parsed = await response.json().catch(() => null)
        throw new Error(typeof parsed?.detail === 'string' ? parsed.detail : `the read failed (${response.status})`)
      }
      const got: unknown = await response.json().catch(() => null)
      if (!live || !current(visit)) return
      if (got && typeof got === 'object' && 'pages' in got && 'assignments' in got && Array.isArray(got.pages) && Array.isArray(got.assignments)) {
        qualifiedVisit.current = visit
        setRead({ visit, state: 'done', data: got as OpenDispatch, error: null })
      } else setRead({ visit, state: 'failed', data: null, error: sentence('read:unverified')! })
    }).catch((error: Error) => {
      if (live && current(visit)) setRead({ visit, state: 'failed', data: null, error: error.message })
    })
    return () => { live = false }
  }, [acted, visit])
  if (visit.revoked || !seat) return <section ref={surface} className="dispatch" aria-label="Dispatch — pages and assignments">
    <p className="escrefused" role="status" tabIndex={-1} ref={sessionStatus}><b>the dispatch lane could not be read</b>{` — ${visit.revoked ? sessionUnavailable : GUARDED_ADMISSION}`}</p>
  </section>
  const data = read.visit === visit ? read.data : null
  const refused = read.visit === visit ? read.error : null
  const shownRecords = qualifiedVisit.current === visit && seat ? records.filter(r => r.visit === visit && !r.inlineStatus) : []
  if (!data && !refused && shownRecords.length === 0) return null
  return <Attempts.Provider value={ledger}><section ref={surface} className="dispatch" aria-label="Dispatch — pages and assignments">
    {shownRecords.map(r => <p key={r.token} ref={node => { if (node) statusRefs.current.set(r.token, node); else statusRefs.current.delete(r.token) }} className="escactstatus" role="status" tabIndex={-1}>
      {r.kind === 'refused' && <><b>{r.context}</b>{' — '}</>}{r.message}{r.kind === 'completed' ? read.state === 'loading' ? ' The dispatch record is being reloaded.' : read.state === 'failed' ? ' The dispatch record could not be reloaded.' : ' The dispatch record was reloaded.' : ''}
    </p>)}
    {refused && <p className="escrefused" role="status"><b>the dispatch lane could not be read</b>{` — ${refused}`}</p>}
    {data && data.pages.length === 0 && data.assignments.length === 0 && !ledger.records.some(r => r.kind === 'pending' || r.kind === 'uncertain') && <p className="esccalm">Nothing waits on this lane — every page answered, every assignment acknowledged.</p>}
    {data && data.pages.length > 0 && <div className="card esccard"><div className="escwhat">{`${data.pages.length} page${data.pages.length === 1 ? '' : 's'} unanswered · a named answer is owed`}</div>{data.pages.map(p => <PageRow key={p.page_id} p={p} seat={seat} />)}</div>}
    {data && data.assignments.length > 0 && <div className="card esccard"><div className="escwhat">{`${data.assignments.length} assigned · awaiting acknowledgment`}</div>{data.assignments.map(a => <AssignmentRow key={a.assignment_id} a={a} seat={seat} />)}</div>}
    {data && <div className="card esccard"><div className="escwhat">assign a case</div>{seat ? <DispatchAct act="assign" seat={seat} /> : <Unsigned act="assign a case" />}</div>}
  </section></Attempts.Provider>
}
