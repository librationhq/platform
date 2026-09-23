import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { CaseRoom } from './CaseRoom'
import { CARD, N1, N2, SEAT, notice, notices, approval, refusal, json, deferred } from './noticeReview.fixtures'

type Choice = 'approve' | 'reject'
const labels = {approve: ['Why this notice, in your words', 'Review notice approval', 'Approve this notice'], reject: ['Why you are refusing, in your words', 'Review notice refusal', 'Refuse this notice']}
const rejection = 'The notice changed while the request waited. This attempt recorded no action.'
function harness(two = false) {
  const rows = two ? [notice(), notice({notice_id: N2})] : [notice()]
  const state = {rows, reads: 0, finals: [] as string[], final: (_url: string): Promise<Response> => Promise.resolve(json({detail: rejection}, 409))}
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (input, init) => {
    const url = String(input)
    if (!init?.method) { state.reads++; return json(notices(state.rows)) }
    const id = url.split('/')[4], n = notice({notice_id: id})
    const reason = JSON.parse(String(init.body)).reason as string
    if (url.endsWith('/approval-review')) return json(approval(reason, n))
    if (url.endsWith('/reject-review')) return json(refusal(reason, n))
    state.finals.push(url); return state.final(url)
  })
  return state
}
async function prepare(row: HTMLElement, choice: Choice) {
  const q=within(row), names=labels[choice]
  fireEvent.change(q.getByLabelText(names[0]), {target:{value:'Independent fictional review reason.'}})
  fireEvent.click(q.getByRole('button',{name:names[1]}))
  return await q.findByRole('button',{name:names[2]})
}
async function rows(v: ReturnType<typeof render>, count: number) {
  await waitFor(()=>expect(v.container.querySelectorAll('.casenote')).toHaveLength(count))
  return Array.from(v.container.querySelectorAll<HTMLElement>('.casenote'))
}
afterEach(()=>{cleanup();vi.restoreAllMocks()})

import {cases} from './independent-reason-cases'
import {recordedReasonMatches,parseReview,finalBody} from './noticeReview'

describe('independent v4 notice-specific cure boundaries',()=>{
  it.each(['approve','reject'] as const)('a consumed %s refusal focus request cannot move an independent draft on a later read',async choice=>{
    const state=harness(),pending=deferred<Response>();state.final=()=>pending.promise
    const v=render(<main><label>Independent draft<input /></label><CaseRoom cardId={CARD} seat={SEAT}/></main>)
    fireEvent.click(await prepare((await rows(v,1))[0],choice));fireEvent.click(v.getByRole('button',{name:'Reload case'}))
    await waitFor(()=>expect(state.reads).toBe(2));await rows(v,1)
    await act(async()=>pending.resolve(json({detail:rejection},409)))
    const result=v.getAllByRole('status').find(n=>n.textContent?.includes(rejection))!
    expect(document.activeElement).toBe(result)
    const draft=v.getByLabelText('Independent draft') as HTMLInputElement
    fireEvent.change(draft,{target:{value:'Do not disturb this draft.'}});draft.focus();state.rows=[]
    fireEvent.click(v.getByRole('button',{name:'Reload case'}));await rows(v,0)
    expect(document.activeElement).toBe(draft);expect(draft.value).toBe('Do not disturb this draft.')
    expect(v.getAllByRole('status').filter(n=>n.textContent?.includes(rejection))).toHaveLength(1)
  })
  it('matches an independently enumerated Python edge-space table and submits unchanged raw reasons',()=>{
    expect(cases).toHaveLength(89)
    for(const c of cases){
      expect(recordedReasonMatches(c.raw,c.recorded)).toBe(c.admitted)
      const r={...refusal(c.raw),recorded_reason:c.recorded},p={act:'reject' as const,cardId:CARD,noticeId:N1,actor:SEAT,reason:c.raw}
      if(c.admitted){
        expect(finalBody(parseReview(r,p)).reason).toBe(c.raw)
        expect(recordedReasonMatches(c.raw,c.recorded+'invented')).toBe(false)
      }else expect(()=>parseReview(r,p)).toThrow()
    }
  })
  it('the notice caller keeps 403 outside its own definite-refusal statuses',async()=>{
    const state=harness();state.final=async()=>json({detail:'A 403 is not declared by this notice route.'},403)
    const v=render(<CaseRoom cardId={CARD} seat={SEAT}/>);fireEvent.click(await prepare((await rows(v,1))[0],'approve'))
    await v.findByText(/The notice action result could not be verified/)
    fireEvent.click(v.getByRole('button',{name:'Back to edit'}))
    expect((v.getByRole('button',{name:labels.approve[1]}) as HTMLButtonElement).disabled).toBe(true)
    expect((v.getByRole('button',{name:labels.reject[1]}) as HTMLButtonElement).disabled).toBe(true)
    expect(state.finals).toHaveLength(1)
  })
})
