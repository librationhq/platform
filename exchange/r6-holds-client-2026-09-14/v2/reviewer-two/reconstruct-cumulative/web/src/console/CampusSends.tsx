import { useEffect, useId, useLayoutEffect, useRef, useState } from 'react'
import './campus-sends.css'
import { ReviewConfirm } from './ReviewConfirm'
import type { ConfirmationResult } from './ReviewConfirm'
import { isActionRefusal } from './actionResponse'
import { actorKey, CHANGED, consequence, copyActor, finalUrl, parsePosture, parseResult,
  parseReview, PENDING, postureKey, PRIOR, REFUSAL_STATUSES, reviewUrl, SESSION_REQUIRED,
  UNAVAILABLE, UNKNOWN, validReason, validSeat } from './freezeReview'
import type { Posture, Proposal, Seat, SendResult, SendReview } from './freezeReview'

type Visit = { key: string; version: number; revoked: boolean }
type Draft = { visit: Visit; act: 'freeze' | 'lift'; reason: string }
type ReadRecovery = { visit: Visit; serial: number; owner: Element }
type Attempt = { id: number; visit: Visit; review: SendReview; kind: 'pending' | ConfirmationResult['kind']; message: string; result: SendResult | null }
type Props = { seat: Seat | null; sessionVersion?: number; onUnauthorized?: () => void }
function Field({ label, children }: { label: string; children: React.ReactNode }) {
  return <dl className="contactreview"><dt>{label}</dt><dd>{children}</dd></dl>
}
function State({ stopped }: { stopped: boolean }) { return <>{stopped ? 'stopped' : 'not stopped'}</> }
function Actor({ actor }: { actor: Seat }) { return <>{actor.display_name} ({actor.handle}) · {actor.seat}</> }
function ReviewFacts({ review: r }: { review: SendReview }) {
  return <div className="contactreview">
    <Field label="Campus">{r.target.campus_name}</Field>
    <Field label="Campus reference"><span className="mono">{r.target.tenant_id}</span></Field>
    <Field label="Current campus stop"><State stopped={r.current.frozen_for_campus}/></Field>
    <Field label="Current platform stop"><State stopped={r.current.frozen_globally}/></Field>
    <Field label="Proposed campus stop"><State stopped={r.proposal.frozen_for_campus}/></Field>
    <Field label="Proposed send posture">{r.proposal.sends_open ? 'open' : 'stopped'}</Field>
    {r.current.campus_stop && <div>
      <p>Current campus switch record</p>
      <Field label="Recorded by">{r.current.campus_stop.actor_ref}</Field>
      <Field label="Recorded reason"><span className="review-reason">{r.current.campus_stop.reason}</span></Field>
      <Field label="Record timestamp"><time dateTime={r.current.campus_stop.at}>{r.current.campus_stop.at}</time></Field>
    </div>}
    <Field label="Acting operator"><Actor actor={r.actor}/></Field>
    <Field label="Your reason"><span className="review-reason">{r.proposal.reason}</span></Field>
    <p className="wnote">{consequence(r.act, r.current.frozen_globally)}</p>
  </div>
}
function PostureFacts({ posture: p }: { posture: Posture }) {
  const age = p.last_beat_at === null ? null : Math.max(0, Math.floor((Date.now() - Date.parse(p.last_beat_at)) / 60000))
  const beat = age === null ? 'no heartbeat recorded' : age < 60 ? `${age}m ago` : age < 1440 ? `${Math.floor(age / 60)}h ago` : `${Math.floor(age / 1440)}d ago`
  return <>
    <Field label="Sends"><span className={p.sends_open ? 'seal' : 'warn'}>{p.sends_open ? 'open' : 'frozen'}</span></Field>
    <Field label="Campus stop"><State stopped={p.frozen_for_campus}/></Field>
    <Field label="Platform stop"><State stopped={p.frozen_globally}/></Field>
    {p.attribution_source === 'unavailable' && <p>Platform sends are stopped. Attribution is unavailable in this record.</p>}
    {(p.attribution_source === 'episode' || p.attribution_source === 'campus_record') && <>
      <Field label="Attribution source">{p.attribution_source === 'episode' ? 'Current recorded episode' : 'Current campus switch record; episode attribution is not established.'}</Field>
      <Field label="Controlling scope">{p.scope === 'global' ? 'platform' : 'campus'}</Field>
      <Field label="Recorded by">{p.thrown_by}</Field>
      <Field label="Recorded reason"><span className="review-reason">{p.reason}</span></Field>
      <Field label="Record timestamp"><time dateTime={p.at!}>{p.at}</time></Field>
    </>}
    <Field label="Last beat">{beat}</Field>
  </>
}
function SendEditor({ seat, posture, reason, onReasonChange, prepare, confirm }: {
  seat: Seat; posture: Posture; reason: string; onReasonChange: (reason: string) => void; prepare: (p: Proposal) => Promise<SendReview>;
  confirm: (r: SendReview) => Promise<ConfirmationResult>
}) {
  const field = useRef<HTMLInputElement>(null)
  const id = useId(), act = posture.frozen_for_campus ? 'lift' : 'freeze'
  const proposal: Proposal = { act, actor: copyActor(seat), reason, current: posture }
  return <div className={`freezebox${act === 'freeze' ? ' campus-send-stop' : ''}`}>
    <ReviewConfirm proposal={proposal} revision={JSON.stringify([actorKey(seat), reason, act, postureKey(posture)])}
      ready={validReason(reason)}
      openLabel={act === 'freeze' ? 'Review campus send stop' : 'Review campus send resumption'}
      confirmLabel={act === 'freeze' ? 'Stop campus sends' : 'Resume campus sends'}
      editing={<>
        <p className="wnote">{consequence(act, posture.frozen_globally)}</p>
        <label className="reasonlabel" htmlFor={id}>{act === 'freeze'
          ? 'Why this campus stops, in your words' : 'Why this campus’s send stop is being removed, in your words'}</label>
        <input id={id} ref={field} className="reasonin" value={reason} onChange={e => onReasonChange(e.target.value)}/>
        {reason && !validReason(reason) && <p className="refused">Use one visible line of plain text, up to 512 characters.</p>}
      </>}
      editFocusRef={field} prepareReview={prepare} renderReview={r => <ReviewFacts review={r}/>}
      confirmDetails={r => <>signs {r.actor.display_name} ({r.actor.handle}) · reason required · recorded as an episode</>}
      onConfirm={confirm} onCancel={() => {}} changedMessage={CHANGED} uncertainMessage={UNKNOWN}
      preparingMessage="The campus send review is being read." pendingMessage={PENDING}/>
  </div>
}

/** One mounted campus surface owns attempts; public reads never reconcile them.
 * Identity visits own private context and focus, while a same-campus latch
 * survives those visits. Full navigation/remount durability remains unbuilt. */
export function CampusSends({ seat: suppliedSeat, sessionVersion = 0, onUnauthorized }: Props) {
  const seat = validSeat(suppliedSeat) ? suppliedSeat : null
  const key = actorKey(seat)
  const scope = useRef<Visit>({ key, version: sessionVersion, revoked: false })
  if (scope.current.key !== key || scope.current.version !== sessionVersion) {
    scope.current = { key, version: sessionVersion, revoked: false }
  }
  const visit = scope.current
  const [read, setRead] = useState<{ visit: Visit; posture: Posture | null; failed: boolean }>({ visit, posture: null, failed: false })
  const [tick, setTick] = useState(0)
  const [records, setRecords] = useState<Attempt[]>([])
  const [draft, setDraft] = useState<Draft | null>(null)
  useEffect(() => { setDraft(null) }, [visit])
  const attempts = useRef<Attempt[]>([])
  const serial = useRef(0), readSerial = useRef(0)
  const focusRequest = useRef<number | 'session' | null>(null)
  const nodes = useRef(new Map<number, HTMLDivElement>())
  const admission = useRef<HTMLParagraphElement>(null)
  const surface = useRef<HTMLElement>(null), sessionFocus = useRef<Element | null>(null)
  const denied = useRef(false)
  const editorBoundary = useRef<HTMLDivElement>(null)
  const reloadButton = useRef<HTMLButtonElement>(null)
  const readRecovery = useRef<ReadRecovery | null>(null)
  const mounted = useRef(true)
  useEffect(() => { mounted.current = true; return () => { mounted.current = false; readSerial.current++ } }, [])
  const current = (v: Visit) => mounted.current && scope.current === v && !v.revoked
  function publish() { if (mounted.current) setRecords([...attempts.current]) }
  function revoke(v: Visit) {
    if (!current(v)) return
    v.revoked = true
    denied.current = true
    setDraft(null)
    readSerial.current++
    sessionFocus.current = surface.current?.contains(document.activeElement) ? document.activeElement : null
    focusRequest.current = 'session'
    setRead({ visit: v, posture: null, failed: false })
    onUnauthorized?.()
  }
  useEffect(() => {
    // An explicit public reread remains available after revocation. It may
    // display posture, but does not restore this visit's action permission.
    const id = ++readSerial.current
    setRead(previous => previous.visit === visit ? previous : { visit, posture: null, failed: false })
    void (async () => {
      let posture: Posture | null = null
      try {
        const response = await fetch('/api/console/send-posture')
        if (response.status === 401 && id === readSerial.current) revoke(visit)
        if (response.status === 200) posture = parsePosture(await response.json())
      } catch { /* A failed public read establishes no posture or permission. */ }
      if (mounted.current && scope.current === visit && id === readSerial.current) {
        const owner = document.activeElement
        // Recover only focus this failed read is about to remove. An outside
        // draft or retained result/session status still owns its own focus.
        if (!posture && owner && editorBoundary.current?.contains(owner)
          && focusRequest.current === null) readRecovery.current = { visit, serial: id, owner }
        if (posture) {
          const nextAct = posture.frozen_for_campus ? 'lift' : 'freeze'
          setDraft(previous => previous?.visit === visit && previous.act !== nextAct ? null : previous)
        }
        setRead({ visit, posture, failed: !posture })
      }
    })()
    // A reload explicitly refreshes posture only, never a session or attempt.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [visit, tick])
  useLayoutEffect(() => {
    const request = focusRequest.current
    const recovery = readRecovery.current
    focusRequest.current = null
    readRecovery.current = null
    const previousFocus = sessionFocus.current
    sessionFocus.current = null
    if (request === 'session') {
      if (previousFocus && !previousFocus.isConnected && document.activeElement === document.body) admission.current?.focus()
    }
    else if (request !== null) nodes.current.get(request)?.focus()
    else if (recovery && current(recovery.visit) && read.visit === recovery.visit
      && read.failed && readSerial.current === recovery.serial && !recovery.owner.isConnected
      && document.activeElement === document.body) reloadButton.current?.focus()
  }, [records, read, visit])
  const posture = read.visit === visit ? read.posture : null
  const tenant = seat?.tenant_id.toLowerCase()
  const locked = tenant !== undefined && records.some(a => a.review.target.tenant_id.toLowerCase() === tenant
    && (a.kind === 'pending' || a.kind === 'uncertain'))
  const visible = seat && !visit.revoked ? records.filter(a => a.visit === visit) : []
  const hiddenLock = locked && !visible.some(a => a.kind === 'pending' || a.kind === 'uncertain')
  async function prepare(p: Proposal) {
    const v = visit
    if (!current(v) || !seat || actorKey(p.actor) !== key || locked) throw new Error(CHANGED)
    let response: Response
    try { response = await fetch(reviewUrl(p.act), { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ reason: p.reason }) }) }
    catch { throw new Error(UNAVAILABLE) }
    if (response.status === 401) revoke(v)
    const body: unknown = await response.json().catch(() => null)
    if (!current(v)) throw new Error(SESSION_REQUIRED)
    if (response.status !== 200) throw new Error(REFUSAL_STATUSES.includes(response.status) && isActionRefusal(response.status, body)
      && typeof body.detail === 'string' ? body.detail : UNAVAILABLE)
    return parseReview(body, p)
  }
  async function confirm(r: SendReview): Promise<ConfirmationResult> {
    const v = visit
    if (!current(v) || !seat || actorKey(r.actor) !== key || attempts.current.some(a =>
      a.review.target.tenant_id.toLowerCase() === r.target.tenant_id.toLowerCase()
      && (a.kind === 'pending' || a.kind === 'uncertain'))) return { kind: 'refused', message: PRIOR }
    const attempt: Attempt = { id: ++serial.current, visit: v, review: r, kind: 'pending', message: PENDING, result: null }
    attempts.current.push(attempt)
    focusRequest.current = attempt.id
    publish()
    let outcome: ConfirmationResult = { kind: 'uncertain', message: UNKNOWN }
    let result: SendResult | null = null
    try {
      const response = await fetch(finalUrl(r.act), { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reason: r.proposal.reason, review_commitment: r.commitment }) })
      if (response.status === 401) revoke(v)
      const body: unknown = await response.json().catch(() => null)
      if (response.status === 200) {
        result = parseResult(body, r)
        if (result) outcome = { kind: 'completed', message: r.act === 'freeze'
          ? 'The campus send stop was recorded as an episode.' : 'The campus send resumption was recorded as an episode.' }
      } else if (REFUSAL_STATUSES.includes(response.status) && isActionRefusal(response.status, body)) {
        outcome = { kind: 'refused', message: typeof body.detail === 'string' ? body.detail : 'The campus send change was refused. Check the reason and review it again.' }
      }
    } catch { /* The server may have acted; leave the same-campus latch set. */ }
    attempt.kind = outcome.kind; attempt.message = outcome.message; attempt.result = result
    if (current(v)) {
      focusRequest.current = attempt.id
      if (result) {
        // A pending older public response cannot replace the committed snapshot.
        readSerial.current++
        setDraft(null)
        setRead({ visit: v, posture: result.posture, failed: false })
      }
    }
    publish()
    return outcome
  }
  return <aside className="rail" ref={surface}><div className="card railcard campus-sends">
    <h4>This seat</h4>
    {read.visit === visit && read.failed && <Field label="Sends"><span className="warn">could not read</span></Field>}
    {posture && <PostureFacts posture={posture}/>}
    <button ref={reloadButton} type="button" className="ghost" onClick={() => setTick(n => n + 1)}>Reload send posture</button>
    {(!seat || visit.revoked) && <p className="unsigned" role="status" tabIndex={-1} ref={admission}>
      {visit.revoked || denied.current ? SESSION_REQUIRED : 'Asking is free; acting signs your name. Sign in to move this switch.'}
    </p>}
    {visible.map(a => <div key={a.id} className="freezebox" role="status" tabIndex={-1}
      ref={node => { if (node) nodes.current.set(a.id, node); else nodes.current.delete(a.id) }}>
      <p className="refused">{a.message}</p>
      <ReviewFacts review={a.review}/>
      {a.result && <div className="contactreview">
        <Field label="Recorded episode"><span className="mono">{a.result.episode.episode_id}</span></Field>
        <Field label="Recorded action">{a.result.episode.action}</Field>
        <Field label="Episode timestamp"><time dateTime={a.result.episode.at}>{a.result.episode.at}</time></Field>
        <p>This timestamp is the database transaction’s start time. It is not the exact time the switch changed.</p>
      </div>}
    </div>)}
    {hiddenLock && <p className="refused" role="status">{PRIOR}</p>}
    {seat && !visit.revoked && posture && !locked && <div ref={editorBoundary}>
      <SendEditor key={`${key}:${sessionVersion}:${records.filter(a => a.visit === visit).length}`}
        seat={seat} posture={posture}
        reason={draft?.visit === visit && draft.act === (posture.frozen_for_campus ? 'lift' : 'freeze') ? draft.reason : ''}
        onReasonChange={reason => { if (current(visit)) setDraft({ visit, act: posture.frozen_for_campus ? 'lift' : 'freeze', reason }) }}
        prepare={prepare} confirm={confirm}/>
    </div>}
  </div></aside>
}
