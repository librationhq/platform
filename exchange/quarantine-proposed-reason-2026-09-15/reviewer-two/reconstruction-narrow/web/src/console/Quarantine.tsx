import {useEffect, useLayoutEffect, useRef, useState} from 'react'
import type {ReactNode} from 'react'
import {sentence} from './lexicon'
import {GUARDED_ADMISSION, useGuardedSession} from './consoleSession'
import type {Seat, SessionBoundary} from './consoleSession'
import {ReviewConfirm} from './ReviewConfirm'
import {isActionRefusal} from './actionResponse'
import {actorKey, copyActor, copyRow, rowRevision, attemptKey, endpoint, validReason,
  parseReview, parseResult, parseQuarantine, CHANGED, UNAVAILABLE, UNKNOWN, PRIOR, PENDING, REFUSAL_STATUSES} from './quarantineReview'
import type {Quarantined, Proposal, Review, Result} from './quarantineReview'
export type {Quarantined, Seat}
export type OpenQuarantine = {quarantined: Quarantined[]}

// Candidate Q6 native review. Historical timer and copy commentary is preserved
// in the predecessor snapshot. Existing machine reason/claims remain verbatim;
// the exact server review never reveals the underlying reporter or words.
function age(iso: string): string {
  const mins = Math.max(0,Math.floor((Date.now()-new Date(iso).getTime())/60000))
  if (mins<60) return `${mins}m`
  const hours=Math.floor(mins/60)
  return hours<24 ? `${hours}h` : `${Math.floor(hours/24)}d`
}
function Fact({label, children}: {label:string; children:ReactNode}) {
  return <><dt>{label}</dt><dd>{children}</dd></>
}
function ReviewFacts({review:r,historical=false}: {review:Review;historical?:boolean}) {
  return <><dl className="contactreview">
    <Fact label="Report reference">{r.target.quarantine_id}</Fact>
    <Fact label="Actor">{r.actor.display_name} ({r.actor.handle}) · {r.actor.seat}</Fact>
    <Fact label="Machine reason"><span className="mono">{r.target.reason}</span></Fact>
    <Fact label="Source">{r.target.source}</Fact>
    <Fact label="Claimed channel">{r.target.claimed_channel ?? 'the payload names no channel'}</Fact>
    <Fact label="Claimed tier">{r.target.claimed_tier ?? 'None'}</Fact>
    <Fact label={historical ? "Lane at review" : "Current lane"}>{r.target.claimed_lane ?? 'None'}</Fact>
    <Fact label="Quarantined at">{r.target.quarantined_at}</Fact>
    <Fact label="Your reason">{r.proposal.reason}</Fact>
    {r.proposal.reason!==r.proposal.recorded_reason && <Fact label="Proposed stored reason">{r.proposal.recorded_reason}</Fact>}
  </dl>{!historical&&<p className="wnote"><b>It goes back through the real intake door.</b>
    <span className="wmeta">the cap and the lexicon decide again — it does not jump the queue</span>
  </p>}</>
}
type PreparedReview={review:Review;generation:number}
function ReadmitAct({q,seat,reason,setReason,locked,owned,generation,canReview,begin,unauthorized}: {
  q:Quarantined; seat:Seat; reason:string; setReason:(value:string)=>void;
  locked:boolean; owned:boolean; generation:number;canReview:boolean; begin:(r:PreparedReview)=>void; unauthorized:()=>void
}) {
  const input=useRef<HTMLInputElement>(null),host=useRef<HTMLDivElement>(null)
  const preparing=useRef(false),preparation=useRef(0),instance=useRef(0),seenGeneration=useRef(generation)
  const displaced=useRef<Element|null>(null)
  // Retain an ordinary editor during refresh. An obsolete in-flight read must
  // lose its shared presentation instance, so a late answer cannot focus it.
  if(seenGeneration.current!==generation){
    seenGeneration.current=generation
    if(preparing.current){
      const owner=document.activeElement
      if(owner&&host.current?.contains(owner))displaced.current=owner
      preparing.current=false;preparation.current+=1;instance.current+=1
    }
  }
  useLayoutEffect(()=>{
    const owner=displaced.current;displaced.current=null
    if(owner&&!owner.isConnected&&document.activeElement===document.body)input.current?.focus()
  },[generation])
  const proposal:Proposal&{generation:number}={target:copyRow(q),actor:copyActor(seat),reason,generation}
  async function prepare(p:Proposal&{generation:number}) {
    const token=++preparation.current;preparing.current=true
    try{
    let response:Response
    try { response=await fetch(`${endpoint(p.target.quarantine_id)}-review`,{
      method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({reason:p.reason})}) }
    catch {throw new Error(UNAVAILABLE)}
    if(response.status===401){unauthorized();throw new Error(GUARDED_ADMISSION)}
    const body:unknown=await response.json().catch(()=>null)
    if(!response.ok) throw new Error(REFUSAL_STATUSES.includes(response.status)
      && isActionRefusal(response.status,body) && typeof body.detail==='string' ? body.detail : UNAVAILABLE)
    return {review:parseReview(body,p),generation:p.generation}
    }finally{if(preparation.current===token)preparing.current=false}
  }
  if(locked)return owned?null:<p className="unsigned">{PRIOR}</p>
  return <div className="escact" ref={host}><ReviewConfirm key={instance.current} proposal={proposal}
    revision={JSON.stringify([rowRevision(q),actorKey(seat),reason,generation])} ready={canReview&&validReason(reason)}
    openLabel="Review re-admission" confirmLabel="Re-admit this report"
    editing={<><label className="reasonlabel" htmlFor={`put-${q.quarantine_id}`}>
      Why this should not have been destroyed, in your words</label>
      <input ref={input} className="reasonin" id={`put-${q.quarantine_id}`} value={reason} onChange={e=>setReason(e.target.value)}/></>}
    editFocusRef={input} prepareReview={prepare} renderReview={r=><ReviewFacts review={r.review}/>}
    confirmDetails={r=><>Acting as {r.review.actor.display_name} ({r.review.actor.handle}) · reason required</>}
    onConfirm={async r=>{begin(r);return {kind:'uncertain',message:UNKNOWN}}}
    onCancel={()=>{preparing.current=false;preparation.current+=1;setReason('')}} changedMessage={CHANGED} uncertainMessage={UNKNOWN}
    preparingMessage="Reading the current record for review." pendingMessage={PENDING}/></div>
}
function QRow(
  { q, seat, reason, setReason, locked, owned, generation, canReview, begin, unauthorized }:
  { q: Quarantined; seat: Seat | null
    reason: string; setReason: (value: string) => void; locked: boolean; owned: boolean;generation:number;canReview:boolean;
    begin: (review: PreparedReview) => void; unauthorized: () => void },
) {
  const loud = q.claimed_lane === 'tripwire_lexicon'
  return (
    <div className={`esc${loud ? ' high' : ''}`}>
      {/* the machine's classification — amber when the lane earns it. The
          words are the build's and the mono face is the machine's: F3 ruled
          THE MONO VOICE SPEAKS THE MACHINE'S CLASSIFICATION, WHOEVER WORDED
          IT.
          A43 quarantine:kick · A43-RAT 2026-08-15 */}
      <div className="esckick">
        {loud ? 'emergency lane · destroyed' : 'destroyed'}
      </div>
      {/* THE MACHINE'S OWN SENTENCE, VERBATIM, IN THE MACHINE VOICE (§3.1) —
          the row's headline, in the same mono slot the last inch gives the
          member ref. It is not mapped and not glossed: no lexicon can be
          total over free text the machine composes from an exception class
          name, and the operator's whole job is to judge whether this claim is
          TRUE about the payload it filed. See the file note. */}
      <div className="escwho">{q.reason}</div>
      {/* what the payload CLAIMS about itself — claims, never facts, and the
          word is chosen: the P1 happened precisely because a payload's
          claimed channel and the column derived from it disagreed. A missing
          claim is SAID, never faked. And the age says *destroyed*, never
          *reported*: the enqueue moment is not in the record.
          A43 quarantine:nochannel · A43-RAT 2026-08-15
          A43 quarantine:age · A43-RAT 2026-08-15 */}
      <div className="escmeta">
        {q.claimed_channel
          ? <span className="mono">{q.claimed_channel}</span>
          : <>the payload names no channel</>}
        {q.claimed_tier && (
          <> {'·'} <span className="mono">{q.claimed_tier}</span></>
        )}
        {q.claimed_lane && (
          <> {'·'} <span className="mono">{q.claimed_lane}</span></>
        )}
        {' · destroyed '}
        <span className="mono">{age(q.quarantined_at)}</span>
        {' ago'}
      </div>
      {/* THE ACT SITS BELOW THE EVIDENCE — the case-room's own order. And it
          is offered ONLY where it can be taken: a fold-shaped row is not a
          report, so putting it through intake would FABRICATE one. The row
          still stands here (it is equally invisible everywhere else and
          equally a human's problem); what it does not get is a button that
          would refuse. */}
      {q.readmittable
        ? <ReadmitAct q={q} seat={seat!} reason={reason} setReason={setReason} locked={locked} owned={owned} generation={generation} canReview={canReview} begin={begin} unauthorized={unauthorized} />
        : (
          // A43 readmit:noreport · A43-RAT 2026-08-15
          <p className="unsigned">
            Not a queued report — this is a staged event the record could not
            fold, so there is nothing here to put back through intake.
          </p>
        )}
    </div>
  )
}


type Visit=ReturnType<typeof useGuardedSession>['visit']
type Attempt={token:number;key:string;visit:Visit;review:Review;kind:'pending'|'uncertain'|'refused'|'completed';message:string;result:Result|null;details:boolean}
type Read={visit:Visit|null;state:'loading'|'done'|'failed';data:OpenQuarantine|null;error:string|null}

// One owner for every submitted attempt: the parent takes its immutable review
// before POST. Row refresh/unmount cannot forget it, duplicate it or steal focus.
// This memory is not a durable receipt across a whole application unmount.
export function Quarantine({seat:suppliedSeat=null,sessionVersion=0,onUnauthorized}: {seat?:Seat|null}&SessionBoundary={}) {
  const {seat,visit,current,revoke}=useGuardedSession(suppliedSeat,sessionVersion,onUnauthorized)
  const visitRef=useRef(visit), visitNumber=useRef(0)
  if(visitRef.current!==visit){visitRef.current=visit;visitNumber.current+=1}
  const [read,setRead]=useState<Read>({visit:null,state:'loading',data:null,error:null})
  const [reload,setReload]=useState(0),serial=useRef(0),qualified=useRef<Visit|null>(null),readValid=useRef(false),controlEpoch=useRef(0)
  const [attempts,setAttempts]=useState<Attempt[]>([]),records=useRef<Attempt[]>([]),next=useRef(0)
  const [drafts,setDrafts]=useState<{visit:Visit;values:Record<string,string>}>({visit,values:{}})
  const surface=useRef<HTMLElement>(null),reloadButton=useRef<HTMLButtonElement>(null),admission=useRef<HTMLParagraphElement>(null)
  const statuses=useRef(new Map<number,HTMLParagraphElement>()),rows=useRef(new Map<string,HTMLDivElement>())
  const focus=useRef<{visit:Visit;owner:Element;token?:number;key?:string;admission?:boolean}|null>(null)
  const materialized=useRef<Visit|null>(null),alive=useRef(true)
  useEffect(()=>{alive.current=true;return()=>{alive.current=false}},[])
  const data=seat&&read.visit===visit ? read.data:null
  const visibleAttempts=seat&&qualified.current===visit ? attempts.filter(a=>a.visit===visit):[]
  const campusAttempts=seat ? attempts.filter(a=>a.key.startsWith(`${seat.tenant_id.toLowerCase()}:`)):[]
  function publish(value:Attempt[]){records.current=value;if(alive.current)setAttempts(value)}
  function unauthorized(){
    if(!current())return
    const owner=document.activeElement
    if(owner&&surface.current?.contains(owner))focus.current={visit,owner,admission:true}
    qualified.current=null;readValid.current=false;serial.current+=1;controlEpoch.current+=1
    setDrafts({visit,values:{}});setRead({visit,state:'failed',data:null,error:GUARDED_ADMISSION});revoke()
  }
  function reloadCurrent(){
    if(!current())return
    readValid.current=false;serial.current+=1;controlEpoch.current+=1;setReload(n=>n+1)
  }
  function setReason(key:string,value:string){
    if(!current())return
    setDrafts(d=>({visit,values:{...(d.visit===visit?d.values:{}),[key]:value}}))
  }
  async function begin(prepared:PreparedReview){
    const {review,generation}=prepared
    const key=attemptKey(review.actor.tenant_id,review.target.quarantine_id)
    if(!current()||!readValid.current||controlEpoch.current!==generation||qualified.current!==visit||actorKey(seat)!==actorKey(review.actor)
      ||records.current.some(a=>a.key===key&&a.kind!=='refused'))return
    const token=++next.current,owner=document.activeElement
    if(owner&&surface.current?.contains(owner))focus.current={visit,owner,token}
    publish([...records.current.filter(a=>a.key!==key),{key,token,visit,review,kind:'pending',message:PENDING,result:null,details:true}])
    let kind:Attempt['kind']='uncertain',message=UNKNOWN,result:Result|null=null
    try{
      const response=await fetch(endpoint(review.target.quarantine_id),{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({reason:review.proposal.reason,review_commitment:review.commitment})})
      if(response.status===401)unauthorized()
      const body:unknown=await response.json().catch(()=>null)
      if(response.status===200){result=parseResult(body,review);if(result){kind='completed';message='Re-admission recorded.'}}
      else if(REFUSAL_STATUSES.includes(response.status)&&isActionRefusal(response.status,body)){
        kind='refused';message=typeof body.detail==='string'?body.detail:'the re-admission was refused (422)'
      }
    }catch{/* Transport/decoding uncertainty cannot authorize a second attempt. */}
    const original=records.current.find(a=>a.token===token)
    if(!original||original.kind!=='pending')return
    publish(records.current.map(a=>a.token===token?{...a,kind,message,result}:a))
    if(current()&&kind==='completed'){
      setReason(key,'');reloadCurrent()
    }
  }
  function leave(a:Attempt,cancel:boolean){
    if(!current()||a.visit!==visit||a.kind==='pending')return
    const owner=document.activeElement
    if(owner)focus.current={visit,owner,key:a.key,token:a.kind==='refused'?undefined:a.token}
    if(a.kind==='refused'){
      setReason(a.key,cancel?'':a.review.proposal.reason)
      publish(records.current.filter(r=>r.token!==a.token))
    }else publish(records.current.map(r=>r.token===a.token?{...r,details:false}:r))
  }
  function failRead(error:string){
    const owner=document.activeElement
    if(owner&&surface.current?.contains(owner))focus.current={visit,owner}
    setRead({visit,state:'failed',data:null,error})
  }
  useEffect(()=>{
    if(!seat||!current())return
    const request=++serial.current;let live=true;readValid.current=false
    setRead(previous=>({visit,state:'loading',data:previous.visit===visit?previous.data:null,error:null}))
    fetch('/api/console/quarantine').then(async response=>{
      if(!live||!current()||serial.current!==request)return
      if(response.status===401){unauthorized();return}
      const body:unknown=await response.json().catch(()=>null)
      if(!live||!current()||serial.current!==request)return
      if(response.ok){const parsed=parseQuarantine(body)
        if(parsed){qualified.current=visit;readValid.current=true;setRead({visit,state:'done',data:parsed,error:null})}
        else failRead(sentence('read:unverified')!)
      }else{
        const detail=body&&typeof body==='object'&&!Array.isArray(body)&&'detail'in body&&typeof body.detail==='string'?body.detail:`the read failed (${response.status})`
        failRead(detail)
      }
    }).catch(()=>{if(live&&current()&&serial.current===request)failRead('the read failed')})
    return()=>{live=false}
  },[visit,reload])
  useLayoutEffect(()=>{
    if(surface.current&&seat)materialized.current=visit
    const request=focus.current
    if(!request)return
    if(request.visit!==visit){focus.current=null;return}
    if(request.owner.isConnected||document.activeElement!==document.body){focus.current=null;return}
    const target=request.admission?admission.current:request.token!==undefined?statuses.current.get(request.token)
      :rows.current.get(request.key!)?.querySelector<HTMLInputElement>('input')??reloadButton.current
    target?.focus();focus.current=null
  },[visit,seat,read,attempts])
  if(!seat)return <section ref={surface} className="quarantine" aria-label="Destroyed — what the machine could not process">
    <p ref={admission} className="escrefused" role="status" tabIndex={-1}><b>what the machine destroyed could not be read from this seat</b>{` — ${GUARDED_ADMISSION}`}</p></section>
  if(!data&&!(read.visit===visit&&read.state==='failed')&&!visibleAttempts.length&&materialized.current!==visit)return null
  const currentRead=read.visit===visit?read:null
  return <section ref={surface} className="quarantine" aria-label="Destroyed — what the machine could not process">
    <button ref={reloadButton} type="button" className="ghost" aria-busy={currentRead?.state==='loading'||undefined} onClick={reloadCurrent}>Reload quarantine</button>
    {currentRead?.state==='failed'&&<p className="escrefused" role="status"><b>what the machine destroyed could not be read from this seat</b>{` — ${currentRead.error}`}</p>}
    {visibleAttempts.map(a=><div className="escact" key={a.token}>
      <p className="refused" role="status" tabIndex={-1} ref={node=>{if(node)statuses.current.set(a.token,node);else statuses.current.delete(a.token)}}>
        {a.message}{' '}{a.review.target.quarantine_id}{' · '}{a.review.actor.display_name} ({a.review.actor.handle}) · {a.review.actor.seat}
        {a.result?.disposition==='overflowed'&&<> — Queued at re-admission; current processing status has not been checked.</>}
        {a.result?.disposition==='admitted'&&<> — admitted · {a.result.card_id} · {a.result.report_id}</>}
        {a.result&&<> · {a.result.readmitted_at}</>}
      </p>
      {a.details&&<><details><summary>Reviewed details</summary><ReviewFacts review={a.review} historical/></details>{(a.kind==='refused'||a.kind==='uncertain')&&<div className="actrow">
        <button type="button" className="ghost" onClick={()=>leave(a,false)}>Back to edit</button>
        <button type="button" className="ghost" onClick={()=>leave(a,true)}>Cancel review</button>
      </div>}</>}
    </div>)}
    {currentRead?.state==='loading'&&data&&<p className="unsigned">Refreshing quarantine. These records may have changed.</p>}
    {currentRead?.state!=='loading'&&data&&data.quarantined.length===0&&!campusAttempts.some(a=>a.kind==='pending'||a.kind==='uncertain')&&<p className="esccalm">The machine has destroyed nothing that is still unreconciled.</p>}
    {data&&data.quarantined.length>0&&<div className="card esccard"><div className="escwhat">{`${data.quarantined.length} destroyed · never became a report`}</div>
      {data.quarantined.map(q=>{const key=attemptKey(seat.tenant_id,q.quarantine_id),existing=campusAttempts.find(a=>a.key===key)
        const blocked=!!existing&&(existing.kind!=='refused'||existing.visit===visit)
        return <div key={`${visitNumber.current}:${key}`} ref={node=>{if(node)rows.current.set(key,node);else rows.current.delete(key)}}>
          <QRow q={q} seat={seat} reason={drafts.visit===visit?drafts.values[key]??'':''} setReason={v=>setReason(key,v)} locked={blocked} owned={!!existing&&existing.visit===visit} generation={controlEpoch.current} canReview={readValid.current} begin={begin} unauthorized={unauthorized}/>
        </div>})}
    </div>}
  </section>
}
