import {readFileSync} from 'node:fs'
import {test,expect} from 'vitest'
import {parseHolds,parseReview,parseResult} from '../../r6-holds-client-2026-09-14/candidate/web/src/console/holdsReview'
import type {Act,Proposal} from '../../r6-holds-client-2026-09-14/candidate/web/src/console/holdsReview'
const read=(name:string)=>JSON.parse(readFileSync(new URL('../controls/'+name,import.meta.url),'utf8'))
const captured=read('preflight-preparations.json'), initial=read('initial-database.json'), observations=read('control-observations.json')
const current=parseHolds(initial.holds,initial.card_id)
const proposal=(act:Act):Proposal=>({act,actor:captured.actor,reason:captured.reviews[act].proposal.reason,
  cardId:initial.card_id,targetId:act==='audience_discharge'?initial.card_id:act==='notice_resolve'?initial.notice_id:initial.task_id,
  audienceIdx:act==='audience_discharge'?-1:undefined,current})
for(const act of ['audience_discharge','notice_resolve','stale_resolve'] as const) {
  test('accepts actual API/PG preparation: '+act,()=>{
    expect(current).not.toBeNull()
    const result=parseReview(captured.reviews[act],proposal(act))
    expect(result).toEqual(captured.reviews[act])
    expect(Object.isFrozen(result)).toBe(true)
  })
}
test('validates actual direct discharge receipt against its exact captured review',()=>{
  const reviewed=parseReview(captured.reviews.audience_discharge,proposal('audience_discharge'))
  const wire=observations.find((o:any)=>o.control==='ordinary negative-index discharge').receipt
  const receipt=parseResult(wire,reviewed)
  expect(receipt).not.toBeNull()
  expect(receipt?.record).toEqual(wire.record)
  expect(receipt?.message).toBe('The obligation discharge was recorded.')
})
test('does not manufacture final notice/task binding from mismatched older captures',()=>{
  for(const act of ['notice_resolve','stale_resolve'] as const) {
    const reviewed=parseReview(captured.reviews[act],proposal(act))
    const wire=observations.find((o:any)=>o.receipt?.act===act).receipt
    expect(wire.reason).not.toEqual(reviewed.proposal.reason)
    expect(parseResult(wire,reviewed)).toBeNull()
  }
})
