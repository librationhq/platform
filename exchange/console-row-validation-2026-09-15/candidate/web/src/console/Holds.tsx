import { createContext, useContext, useCallback, useEffect, useId, useLayoutEffect, useRef, useState } from 'react'
import { hasVisibleCharacter } from './reason'
import { GUARDED_ADMISSION, useGuardedSession } from './consoleSession'
import type { Seat, SessionBoundary } from './consoleSession'
import { ReviewConfirm } from './ReviewConfirm'
import type { ConfirmationResult } from './ReviewConfirm'
import { isActionRefusal } from './actionResponse'
import { actorKey, copyActor } from './freezeReview'
import { CHANGED, INVALID, UNAVAILABLE, UNKNOWN, PRIOR, PENDING, REFUSAL_STATUSES,
  consequence, finalBody, finalUrl, labels, parseHolds, parseResult, parseReview,
  recordedActor, reviewCard, reviewTarget, reviewUrl, sameId, targetKey, validReason } from './holdsReview'
import type { Act, CardHolds, HoldsReview, Proposal, Result } from './holdsReview'
const SessionRefusal = createContext<(() => void) | undefined>(undefined)
const RELEASABLE_OVERLAY = 'contact_attempted'
// Legacy handoff remains outside the three R6 consumers; selected R3 is still owed.
export const HOLD_MS = 900
function HoldToSign(
  { ready, label, small, weightId, onCommit, children }:
  { ready: boolean; label: string; small: string; weightId: string
    onCommit: () => void; children: React.ReactNode },
) {
  const [holding, setHolding] = useState(false)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    setHolding(false)
  }, [])
  useEffect(() => stop, [stop])
  const commit = () => {
    stop()
    onCommit()
  }
  function start() {
    if (!ready || timer.current !== null) return
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
  }
  return (
    <div className="actrow">
      <button
        type="button"
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready}
        aria-describedby={weightId}
        // POINTER-HOLD OR SPACE-HOLD, NEVER ENTER (§7.5's keyboard law): an
        // act on the record must not land on a keypress that happens to be
        // where the focus was. Enter is swallowed.
        onPointerDown={start}
        onPointerUp={stop}
        onPointerLeave={stop}
        onPointerCancel={stop}
        onKeyDown={(ev) => {
          if (ev.key === 'Enter') ev.preventDefault()
          if (ev.key === ' ' && !ev.repeat) { ev.preventDefault(); start() }
        }}
        onKeyUp={(ev) => { if (ev.key === ' ') stop() }}
        onBlur={stop}
      >
        {label}
        {/* the accountability line, never optional — it names the human
            whose act this is at the console. ⚑ build-authored. */}
        <small>{small}</small>
        {/* THE INK RING. `data-safety-motion` is §11-A10's hook: the
            reduced-motion block does not reach it, so the 900ms stands for
            the operator who most needs the deliberation. */}
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      {/* §5.2's law — the consequence beside the button, and what the record
          will and will not say. ⚑ build-authored, per act. */}
      {children}
    </div>
  )
}

/** One act's POST, the siblings' wire shape: the server's own `detail`
 *  surfaced whole (§7.3 — never narrowed), a machine fallback only when a
 *  response carries no sentence at all (⚑ build-authored fallbacks). */
async function post(url: string, body: unknown, fallback: string, onUnauthorized?: () => void) {
  const r = await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (r.status === 401) onUnauthorized?.()
  if (!r.ok) {
    const parsed = await r.json().catch(() => null)
    // A validation 422's detail is a LIST, not a sentence — only a string
    // detail is the server's own words; anything else earns the fallback.
    const detail = typeof parsed?.detail === 'string' ? parsed.detail : null
    throw new Error(detail || `${fallback} (${r.status})`)
  }
}

/** DON'T 11 / §5.9's atom, the ruled CLASS: the drawn lead clause, then one
 *  imperative naming the act being withheld. ⚑ build-authored imperatives. */
function Unsigned({ act }: { act: string }) {
  return (
    <p className="unsigned">
      Asking is free; acting signs your name. Sign in to {act}.
    </p>
  )
}

/** THE SHARED SHAPE OF ALL FOUR ACTS — a typed reason, then the ceremony.
 *  Every one of these holds is released by a NAMED HUMAN WITH A REASON: the
 *  four stores each refuse a blank one in their own words, and the button
 *  arms on `hasVisibleCharacter` so it can never arm where the server would
 *  refuse. The reason travels AS TYPED — this posts `reason`, never a
 *  cleaned copy of it. */
function ReleaseAct(
  { id, url, well, label, small, lead, meta, seat, onActed }:
  { id: string; url: string; well: string; label: string; small: string
    lead: React.ReactNode; meta: string; seat: Seat
    onActed: () => void },
) {
  const [reason, setReason] = useState('')
  const [sending, setSending] = useState(false)
  const [refused, setRefused] = useState<string | null>(null)
  const ready = hasVisibleCharacter(reason) && !sending
  const onUnauthorized = useContext(SessionRefusal)
  async function commit() {
    setSending(true)
    setRefused(null)
    try {
      // The reason is the body's ONE fact — the human is the session's
      // witnessed operator, and every one of these bodies FORBIDS extras.
      await post(url, { reason }, 'the act was refused', onUnauthorized)
      onActed()
    } catch (err) {
      setRefused((err as Error).message)
    } finally {
      setSending(false)
    }
  }
  return (
    <div className="escact">
      {/* ⚑ the reason well's question, the A43 ask-class shape. */}
      <label className="reasonlabel" htmlFor={`hold-${id}`}>{well}</label>
      <input
        id={`hold-${id}`}
        className="reasonin"
        value={reason}
        disabled={sending}
        onChange={(ev) => setReason(ev.target.value)}
      />
      <HoldToSign
        ready={ready}
        label={label}
        small={`${small} by ${seat.display_name} · reason required · sealed`}
        weightId={`weight-${id}`}
        onCommit={commit}
      >
        <p className="wnote" id={`weight-${id}`}>
          <b>{lead}</b>{' '}
          The hold is the weight.
          <span className="wmeta">{meta}</span>
        </p>
      </HoldToSign>
      {refused && (
        // §7.3 / DON'T 2 — amber ATTENTION carrying the server's sentence,
        // never alarm, and the row STAYS OPEN: a refused act must leave the
        // hold exactly where it was.
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

/** HOLD 1 · THE EMERGENCY OVERLAY (§5.8, M5a's ruling ④). The machine's
 *  half advances `engaged` to `contact attempted` when the deflection is
 *  actually rendered to the person; THIS is the human's half — a named
 *  operator acknowledging the person reached the emergency channel. From
 *  `engaged` there is no human act at all and the row says so instead of
 *  offering a ceremony `confirm_handoff`'s CAS would refuse. */
function OverlayRow(
  { cardId, overlay, seat, onActed }:
  { cardId: string; overlay: string; seat: Seat | null; onActed: () => void },
) {
  const releasable = overlay === RELEASABLE_OVERLAY
  return (
    <div className="esc high">
      {/* ⚑ */}
      <div className="esckick">emergency overlay · the hold is live</div>
      <div className="escwho">{overlay}</div>
      <div className="escmeta">
        {/* ⚑ THE ROW DOES NOT CLEAR — IT GROWS A BUTTON. This said "this
            row clears when the member surface records the attempt" for the
            few hours between its writing and the door that read it (F5),
            and it is false: `OVERLAY_LIVE` is `{engaged,
            contact_attempted}`, so the member surface's write moves
            `engaged → contact_attempted` and the overlay is STILL a hold.
            An operator who read the old words concluded there was nothing
            to do here and left — the abandonment this lane was built to
            end. */}
        {releasable
          ? 'the deflection was rendered — a named human confirms the '
            + 'person reached the emergency channel'
          : 'the deflection has not been rendered to the person yet. '
            + 'Nothing here can confirm a handoff that has not been '
            + 'attempted; this row will offer its act once the member '
            + 'surface records the attempt.'}
      </div>
      {releasable && (seat
        ? (
          <ReleaseAct
            id={`overlay-${cardId}`}
            url={`/api/console/cards/${cardId}/handoff-confirmed`}
            well="How you know the person was handed off, in your words"
            label="Hold to confirm the handoff"
            small="confirmed"
            lead="The emergency hold releases."
            meta={'your acknowledgment that the person reached the '
              + 'channel — never a claim that anyone answered them'}
            seat={seat}
            onActed={onActed}
          />
        )
        : <Unsigned act="confirm this handoff" />)}
    </div>
  )
}

function Field({ label, children }: {label:string;children:React.ReactNode}) {
  return <dl className="contactreview"><dt>{label}</dt><dd>{children}</dd></dl>
}
function ReviewFacts({review:r}:{review:HoldsReview}) {
  const card=reviewCard(r)
  return <div className="contactreview">
    {card!==null && <Field label="Card reference"><span className="mono">{card}</span></Field>}
    {r.act==='audience_discharge' && <>
      <Field label="Audience slot">{r.target.audience.audience_idx}</Field>
      <Field label="Reviewed obligation status">{r.target.audience.status}</Field>
      <Field label="Proposed obligation status">{r.proposal.audience_status}</Field>
      <Field label="In-flight notices on this slot">{r.target.in_flight.length}</Field>
    </>}
    {r.act==='notice_resolve' && <>
      <Field label="Notice reference"><span className="mono">{r.target.notice.notice_id}</span></Field>
      <Field label="Audience slot">{r.target.notice.audience_idx}</Field>
      <Field label="Reviewed notice state">{r.target.notice.state}</Field>
      <Field label="Proposed notice state">{r.proposal.notice_state}</Field>
      <Field label="Reviewed audience status">{r.target.audience.status}</Field>
      <Field label="Proposed audience status">{r.proposal.audience_status}</Field>
      <Field label="Proposed queued deliveries to withdraw">{r.target.queued_rows_to_withdraw}</Field>
      <Field label="Notice content source">{r.target.words.source}</Field>
      {r.target.words.body!==null ? <Field label="Notice content"><span className="review-reason">{r.target.words.body}</span></Field>
        : <Field label="Notice content unavailable">{r.target.words.refusal}</Field>}
      <Field label="Instruction"><span className="review-reason">{r.target.words.instruction??'No instruction recorded.'}</span></Field>
    </>}
    {r.act==='stale_resolve' && <>
      <Field label="Task reference"><span className="mono">{r.target.task.task_id}</span></Field>
      <Field label="Task kind">{r.target.task.kind}</Field>
      <Field label="Opened at"><time dateTime={r.target.task.opened_at}>{r.target.task.opened_at}</time></Field>
      <Field label="Proposed task state">resolved</Field>
      {r.target.task.card_id!==null && <>
        <Field label="Reviewed card escalation hold">{r.target.stale_pending?'present':'not present'}</Field>
        <Field label="Proposed card escalation hold">{r.proposal.stale_pending?'present':'not present'}</Field>
      </>}
      <Field label="Open tasks in this review">{r.target.open_tasks.map(t=><div key={t.task_id}>
        <span className="mono">{t.task_id}</span>{' · '}{t.kind}{' · '}<time dateTime={t.opened_at}>{t.opened_at}</time>
      </div>)}</Field>
    </>}
    <Field label="Acting operator">{r.actor.display_name} ({r.actor.handle}) · {r.actor.seat}</Field>
    <Field label="Operator reference"><span className="mono">{r.actor.operator_id}</span></Field>
    <Field label="Campus reference"><span className="mono">{r.actor.tenant_id}</span></Field>
    <Field label="Your reason"><span className="review-reason">{r.proposal.reason}</span></Field>
    {r.act!=='stale_resolve' && <>
      <Field label="Proposed recorded reason"><span className="review-reason">{r.proposal.recorded_reason}</span></Field>
      {recordedActor(r.actor.handle)!==r.actor.handle && <Field label="Proposed recorded operator handle"><span className="review-reason">{recordedActor(r.actor.handle)}</span></Field>}
    </>}
    <Field label="Proposed effect"><p className="wnote">{consequence(r)}</p></Field>
  </div>
}
function HoldEditor({proposal:p,reason,onReason,prepare,confirm,needsReload,onReload}:{proposal:Proposal;reason:string;onReason:(v:string)=>void;needsReload:boolean;onReload:()=>void;
  prepare:(p:Proposal,owns:()=>boolean)=>Promise<HoldsReview>;confirm:(r:HoldsReview,p:Proposal)=>Promise<ConfirmationResult>}) {
  const input=useRef<HTMLInputElement & HTMLTextAreaElement>(null),id=useId()
  const caption=labels[p.act]
  const revision=JSON.stringify([actorKey(p.actor),p.act,p.targetId,p.audienceIdx,reason,p.current])
  const ready=validReason(p.act,reason)&&!needsReload
  // The shared component owns its snapshot; this token also fences the
  // parent's recovery side effect after cancellation or a superseded draft.
  const preparation=useRef({revision,ready,serial:0})
  if(preparation.current.revision!==revision||preparation.current.ready!==ready) {
    preparation.current={revision,ready,serial:preparation.current.serial+1}
  }
  useEffect(()=>()=>{preparation.current.serial++},[])
  const prepareOwned=(snapshot:Proposal)=>{
    const serial=++preparation.current.serial
    return prepare(snapshot,()=>preparation.current.serial===serial)
  }
  const editing=<><label className="reasonlabel" htmlFor={id}>{caption[2]}</label>
    {p.act==='stale_resolve'?<textarea ref={input} id={id} className="reasonin" value={reason} onChange={e=>onReason(e.target.value)}/>
      :<input ref={input} id={id} className="reasonin" value={reason} onChange={e=>onReason(e.target.value)}/>}
    {reason&&!validReason(p.act,reason)&&<p className="refused">{p.act==='stale_resolve'
      ?'Use a visible reason, up to 512 characters.':'Use one visible line of plain text, up to 2000 characters.'}</p>}
  </>
  return <div><ReviewConfirm proposal={p} revision={revision}
    ready={ready} openLabel={caption[0]} confirmLabel={caption[1]}
    editing={editing} editFocusRef={input} prepareReview={prepareOwned} renderReview={r=><ReviewFacts review={r}/>}
    confirmDetails={r=><>signs {r.actor.display_name} ({r.actor.handle}) · reason required</>}
    onConfirm={r=>confirm(r,p)} onCancel={()=>{preparation.current.serial++}} changedMessage={CHANGED} uncertainMessage={UNKNOWN}
    preparingMessage="The action review is being read." pendingMessage={PENDING}/>
    {needsReload&&<><p className="refused">{RELOAD_REQUIRED}</p><button type="button" className="ghost" onClick={onReload}>Reload holds for a new review</button></>}
  </div>
}
type Visit=ReturnType<typeof useGuardedSession>['visit']
type Origin={visit:Visit;card:string;sequence:number}
type ReadState={origin:Origin;data:CardHolds|null;failed:boolean}
type ReviewRecovery={origin:Origin;key:string;read:ReadState}
const RELOAD_REQUIRED='Reload holds before preparing this action again.'
type Attempt={id:number;origin:Origin;review:HoldsReview;kind:'pending'|ConfirmationResult['kind'];message:string;result:Result|null}
type Draft={origin:Origin;key:string;reason:string}
/** Stable parent ownership is deliberate: a read is never a receipt, and an
 * identity change redacts context without clearing a same-tenant target latch.
 * Navigation/remount durability and historical review proof remain separate. */
export function Holds({cardId,seat:suppliedSeat=null,sessionVersion=0,onUnauthorized}:
  {cardId:string;seat?:Seat|null}&SessionBoundary) {
  const session=useGuardedSession(suppliedSeat,sessionVersion,onUnauthorized,cardId)
  const {seat,visit}=session
  const originRef=useRef<Origin>({visit,card:cardId,sequence:0})
  if(originRef.current.visit!==visit||originRef.current.card!==cardId)originRef.current={visit,card:cardId,sequence:originRef.current.sequence+1}
  const origin=originRef.current
  const current=()=>session.current()&&originRef.current===origin
  const revoke=()=>{if(current()) {const owner=document.activeElement;if(owner&&surface.current?.contains(owner))focusRequest.current={origin,owner,denied:true};session.revoke()}}
  const [read,setRead]=useState<ReadState>({origin,data:null,failed:false})
  const [tick,setTick]=useState(0),[drafts,setDrafts]=useState<Draft[]>([]),[records,setRecords]=useState<Attempt[]>([])
  const [recoveries,setRecoveries]=useState<ReviewRecovery[]>([])
  const attempts=useRef<Attempt[]>([]),serial=useRef(0),readSerial=useRef(0),mounted=useRef(true)
  const surface=useRef<HTMLElement>(null),admission=useRef<HTMLParagraphElement>(null)
  const nodes=useRef(new Map<number,HTMLDivElement>()),editorBoundary=useRef<HTMLDivElement>(null),reload=useRef<HTMLButtonElement>(null)
  const focusRequest=useRef<{origin:Origin;owner:Element;attempt?:number;denied?:boolean}|null>(null)
  useEffect(()=>{mounted.current=true;return()=>{mounted.current=false;readSerial.current++}},[])
  useEffect(()=>{setDrafts(previous=>previous.filter(d=>d.origin===origin));setRecoveries(previous=>previous.filter(r=>r.origin===origin))},[origin])
  const publish=()=>{if(mounted.current)setRecords([...attempts.current])}
  const onActed=()=>{if(current())setTick(n=>n+1)}
  useEffect(()=>{
    if(!seat)return
    const id=++readSerial.current
    void(async()=>{
      let data:CardHolds|null=null
      try {
        const response=await fetch(`/api/console/cards/${cardId}/holds`)
        if(!current()||id!==readSerial.current)return
        if(response.status===401)revoke()
        if(response.status===200)data=parseHolds(await response.json(),cardId)
      } catch { /* Failed reads cannot reconcile a consequential attempt. */ }
      if(!current()||id!==readSerial.current)return
      const owner=document.activeElement
      if(owner&&editorBoundary.current?.contains(owner)&&focusRequest.current===null)focusRequest.current={origin,owner}
      if(data)setDrafts(previous=>previous.filter(d=>d.origin!==origin||available(d.key,data)))
      setRead({origin,data,failed:data===null})
    })()
    // Origin captures exact identity, generation and card; late callbacks use it.
    // eslint-disable-next-line react-hooks/exhaustive-deps
  },[origin,tick,seat===null])
  useLayoutEffect(()=>{
    const request=focusRequest.current;focusRequest.current=null
    if(!request||request.origin!==origin||(!request.denied&&!current()))return
    if(!request.owner.isConnected&&document.activeElement===document.body) {
      if(request.denied)admission.current?.focus()
      else if(request.attempt!==undefined)nodes.current.get(request.attempt)?.focus()
      else reload.current?.focus()
    }
  },[read,records,origin,seat])
  const data=seat&&read.origin===origin?read.data:null
  const tenant=seat?.tenant_id
  const locked=(key:string)=>attempts.current.some(a=>sameId(a.review.actor.tenant_id,tenant)&&targetKey(reviewTarget(a.review))===key
    &&a.kind!=='refused')
  const visible=seat?records.filter(a=>a.origin.visit===visit&&sameId(reviewCard(a.review),cardId)):[]
  const hidden=seat&&records.some(a=>sameId(a.review.actor.tenant_id,tenant)&&sameId(reviewCard(a.review),cardId)
    &&a.origin.visit!==visit&&a.kind!=='refused')
  const needsRead=(key:string)=>recoveries.some(r=>r.origin===origin&&r.key===key&&r.read===read)
  function requireRead(p:Proposal) {
    if(!current())return
    const key=targetKey(p)
    setRecoveries(previous=>[...previous.filter(r=>r.origin!==origin||r.key!==key),{origin,key,read}])
  }
  async function prepare(p:Proposal,owns:()=>boolean) {
    if(!current()||!owns()||!seat||actorKey(p.actor)!==actorKey(seat)||locked(targetKey(p))||needsRead(targetKey(p)))throw new Error(CHANGED)
    let response:Response
    try {response=await fetch(reviewUrl(p),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({reason:p.reason})})}
    catch {throw new Error(UNAVAILABLE)}
    // A same-visit401 still revokes session authority before decoding.
    // Other preparation effects belong to this specific uncancelled request.
    if(response.status===401)revoke()
    if(!current()||!owns())throw new Error(CHANGED)
    const body:unknown=await response.json().catch(()=>null)
    if(!current()||!owns())throw new Error(CHANGED)
    if(response.status!==200) {
      const refused=REFUSAL_STATUSES.includes(response.status)&&isActionRefusal(response.status,body)
      if(refused&&[404,409].includes(response.status))requireRead(p)
      throw new Error(refused&&typeof body.detail==='string'?body.detail:UNAVAILABLE)
    }
    try {return parseReview(body,p)}catch {requireRead(p);throw new Error(INVALID)}
  }
  async function confirm(r:HoldsReview,p:Proposal):Promise<ConfirmationResult> {
    if(!current()||!seat||actorKey(r.actor)!==actorKey(seat)||locked(targetKey(p))||needsRead(targetKey(p)))return {kind:'refused',message:PRIOR}
    try {parseReview(r,p)}catch{requireRead(p);return {kind:'refused',message:INVALID}}
    const a:Attempt={id:++serial.current,origin,review:r,kind:'pending',message:PENDING,result:null}
    attempts.current.push(a)
    const owner=document.activeElement
    if(owner&&editorBoundary.current?.contains(owner))focusRequest.current={origin,owner,attempt:a.id}
    publish()
    let outcome:ConfirmationResult={kind:'uncertain',message:UNKNOWN},result:Result|null=null
    try {
      const response=await fetch(finalUrl(reviewTarget(r)),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(finalBody(r))})
      if(response.status===401)revoke()
      const body:unknown=await response.json().catch(()=>null)
      if(response.status===200) {result=parseResult(body,r);if(result)outcome={kind:'completed',message:result.message}}
      else if(REFUSAL_STATUSES.includes(response.status)&&isActionRefusal(response.status,body)) {
        if([404,409].includes(response.status))requireRead(p)
        outcome={kind:'refused',message:typeof body.detail==='string'?body.detail:'This request was refused. Check the reason and review it again.'}
      }
    }catch { /* A request may have committed; never offer a blind retry. */ }
    a.kind=outcome.kind;a.message=outcome.message;a.result=result
    publish()
    if(current()&&result){readSerial.current++;setDrafts(previous=>previous.filter(d=>d.origin!==origin||d.key!==targetKey(p)));onActed()}
    return outcome
  }
  function editor(act:Act,targetId:string,audienceIdx?:number) {
    if(!seat||!data)return null
    const key=targetKey({act,targetId,audienceIdx})
    if(locked(key))return null
    const reason=drafts.find(d=>d.origin===origin&&d.key===key)?.reason??''
    const p:Proposal={act,targetId,audienceIdx,cardId,actor:copyActor(seat),reason,current:data}
    return <HoldEditor key={`${origin.sequence}:${key}:${records.filter(a=>a.origin===origin&&targetKey(reviewTarget(a.review))===key).length}`}
      proposal={p} reason={reason} prepare={prepare} confirm={confirm} needsReload={needsRead(key)} onReload={onActed}
      onReason={value=>setDrafts(previous=>[...previous.filter(d=>d.origin!==origin||d.key!==key),{origin,key,reason:value}])}/>
  }
  const overlayHolds=!!data&&data.live_overlays.includes(data.overlay)
  const empty=!!data&&!overlayHolds&&!data.unserved.length&&!data.in_flight.length&&!data.open_tasks.length
  return <SessionRefusal.Provider value={revoke}><section ref={surface} className="holds" aria-label="What holds this card open">
    {!seat?<p ref={admission} tabIndex={-1} className="escrefused" role="status"><b>what holds this card open could not be read</b>{` — ${GUARDED_ADMISSION}`}</p>:<>
      <button ref={reload} type="button" className="ghost" onClick={onActed}>Reload holds</button>
      {read.origin===origin&&read.failed&&<p className="escrefused" role="status"><b>what holds this card open could not be read</b>{' — reload the current record before reviewing an action'}</p>}
      {visible.map(a=><div key={a.id} className="esc" role="status" tabIndex={-1} ref={node=>{if(node)nodes.current.set(a.id,node);else nodes.current.delete(a.id)}}>
        <p className="refused">{a.message}</p><h4>Facts and proposal reviewed before this request</h4><ReviewFacts review={a.review}/>
        {a.result&&<>
          <h4>Record returned for this request</h4>
          <Field label="Recorded by"><span className="review-reason">{a.result.actor}</span></Field>
          <Field label={a.result.record.kind==='event_staging'?'Staging record reference':'Task record reference'}><span className="mono">{a.result.record.kind==='event_staging'?a.result.record.staging_id:a.result.record.task_id}</span></Field>
          <Field label="Record timestamp"><time dateTime={a.result.at}>{a.result.at}</time></Field>
          {a.result.record.kind==='event_staging'&&<p>This receipt identifies an event staging record. It does not establish that the event has been folded into sealed evidence.</p>}
        </>}
      </div>)}
      {hidden&&<p className="refused" role="status">{PRIOR}</p>}
      {empty&&<p className="esccalm">The current read lists no emergency hold, outstanding obligation, in-flight notice or open escalation task. This read does not establish the outcome of a previous request.</p>}
      <div ref={editorBoundary}>
        {data&&overlayHolds&&<div className="card esccard"><div className="escwhat">emergency hold · blocks every terminal</div><OverlayRow cardId={data.card_id} overlay={data.overlay} seat={seat} onActed={onActed}/></div>}
        {data?.unserved.map(a=>{
          const live=data.in_flight.some(n=>n.audience_idx===a.audience_idx)
          return <div key={`audience:${a.audience_idx}`} className="esc"><div className="esckick">obligation</div><div className="escwho">audience {a.audience_idx}</div>
            <p className="escmeta">Current obligation status: <span className="mono">{a.status}</span>. This status does not establish whether anyone was told.</p>
            {live?<p>A notice on this slot is still in flight. Discharge is unavailable while it remains in flight.</p>:editor('audience_discharge',data.card_id,a.audience_idx)}
          </div>
        })}
        {data?.in_flight.map(n=><div key={n.notice_id} className="esc"><div className="esckick">notice · still in flight</div><div className="escwho">{n.state}</div><div className="escmeta mono">{n.notice_id}</div>
          {n.state==='notice_active'?editor('notice_resolve',n.notice_id):<p>This notice state has no ending action here.</p>}
        </div>)}
        {data?.open_tasks.map(t=><div key={t.task_id} className="esc"><div className="esckick">escalation · open task</div><div className="escwho">{t.kind}</div><div className="escmeta"><span className="mono">{t.task_id}</span>{' · '}<time dateTime={t.opened_at}>{t.opened_at}</time></div>{editor('stale_resolve',t.task_id)}</div>)}
      </div>
    </>}
  </section></SessionRefusal.Provider>
}
function available(key:string,data:CardHolds) {
  return data.unserved.some(a=>targetKey({act:'audience_discharge',targetId:data.card_id,audienceIdx:a.audience_idx})===key&&!data.in_flight.some(n=>n.audience_idx===a.audience_idx))
    ||data.in_flight.some(n=>n.state==='notice_active'&&targetKey({act:'notice_resolve',targetId:n.notice_id})===key)
    ||data.open_tasks.some(t=>targetKey({act:'stale_resolve',targetId:t.task_id})===key)
}
