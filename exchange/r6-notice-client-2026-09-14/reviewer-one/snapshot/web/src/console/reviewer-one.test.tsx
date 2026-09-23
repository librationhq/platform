import { act, cleanup, fireEvent, render, waitFor, within } from '@testing-library/react'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { CaseRoom } from './CaseRoom'
import { CARD, N1, N2, SEAT, notice, notices, approval, refusal, json, deferred } from './noticeReview.fixtures'
import type { Seat } from './noticeReview'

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

describe('independent notice-result ownership and visit witnesses',()=>{
  it.each([['approve','remounted'],['reject','remounted'],['approve','absent'],['reject','absent']] as const)(
    'a late definite %s refusal remains visible and named when its row is %s', async(choice,rowState)=>{
      const state=harness(), pending=deferred<Response>(); state.final=()=>pending.promise
      const v=render(<CaseRoom cardId={CARD} seat={SEAT}/>), [row]=await rows(v,1)
      fireEvent.click(await prepare(row,choice))
      if(rowState==='absent')state.rows=[]
      fireEvent.click(v.getByRole('button',{name:'Reload case'}))
      await waitFor(()=>expect(state.reads).toBe(2))
      await rows(v,rowState==='absent'?0:1)
      expect(v.queryByRole('button',{name:labels[choice][2]})).toBeNull()
      await act(async()=>pending.resolve(json({detail:rejection},409)))
      expect(state.finals).toHaveLength(1)
      const result=v.queryAllByRole('status').filter(node=>node.textContent?.includes(rejection))
      expect(result).toHaveLength(1)
      expect(result[0].textContent).toContain(N1);expect(result[0].textContent).toContain(SEAT.handle)
      expect(document.activeElement).toBe(result[0])
    })
  it.each(['operator_id','handle','display_name','tenant_id','seat'] as const)(
    'late completion after %s changes cannot replace or focus a current sibling draft',async field=>{
      const state=harness(true), pending=deferred<Response>();state.final=()=>pending.promise
      const view=(seat:Seat)=><CaseRoom cardId={CARD} seat={seat}/>
      const v=render(view(SEAT));fireEvent.click(await prepare((await rows(v,2))[0],'approve'))
      const next={...SEAT,[field]:field.endsWith('_id')?N2:'Independent new seat'}
      v.rerender(view(next));const second=(await rows(v,2))[1]
      const draft=within(second).getByLabelText(labels.reject[0]) as HTMLInputElement
      fireEvent.change(draft,{target:{value:'Current draft must remain.'}});draft.focus()
      await act(async()=>pending.resolve(json({approval_id:N2,state:'approved',approved_by:SEAT.handle})))
      expect(draft.isConnected).toBe(true);expect(draft.value).toBe('Current draft must remain.')
      expect(document.activeElement).toBe(draft);expect(state.reads).toBe(2)
      expect(v.container.textContent).not.toContain(`Notice approval recorded by ${SEAT.display_name}`)
      expect(state.finals).toHaveLength(1)
    })
  it('refusal first excludes an already prepared approval within the same native event turn',async()=>{
    const state=harness(),pending=deferred<Response>();state.final=()=>pending.promise
    const v=render(<CaseRoom cardId={CARD} seat={SEAT}/>),[row]=await rows(v,1)
    const approve=await prepare(row,'approve'),reject=await prepare(row,'reject')
    act(()=>{reject.click();approve.click();reject.click()})
    expect(state.finals).toEqual([`/api/console/notices/${N1}/reject`])
    await act(async()=>pending.resolve(json({detail:rejection},409)))
    expect((approve as HTMLButtonElement).disabled).toBe(true)
    approve.click();expect(state.finals).toHaveLength(1)
  })
})
