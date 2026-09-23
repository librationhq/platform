import {act, fireEvent, render, waitFor, within} from '@testing-library/react'
import {afterEach, describe, expect, it, vi} from 'vitest'
import {Escalations} from './Escalations'
import type {Escalation, Seat} from './Escalations'

const actor: Seat = {operator_id:'cccccccc-0000-4000-8000-000000000001',
  tenant_id:'dddddddd-0000-4000-8000-000000000001', handle:'example-operator',
  display_name:'Example Operator',seat:'Example Campus · Example Operator'}
const tasks: Escalation[] = [1,2].map(n => ({
  task_id:`bbbbbbbb-0000-4000-8000-00000000000${n}`,
  notice_id:`aaaaaaaa-0000-4000-8000-00000000000${n}`,
  member_ref:`example-member-${n}`,reason:'unreached_timeout',high_need:false,
  opened_at:'2026-09-14T08:00:00Z',notice_owner_ref:'example-owner',
  notice_urgency:'urgent',notice_harm_correction:false,notice_state:'notice_active',
}))
const json = (body: unknown) => new Response(JSON.stringify(body), {
  headers:{'Content-Type':'application/json'},
})
function closed(task: Escalation) {
  return {task_id:task.task_id,notice_id:task.notice_id,member_ref:task.member_ref,
    reason:task.reason,high_need:task.high_need,resolved_by:actor.handle,
    resolved_at:'2026-09-14T10:00:00Z'}
}
afterEach(() => vi.restoreAllMocks())

function cannotReviewAgain(row: ReturnType<typeof within>) {
  const field = row.queryByLabelText('How you reached them, in your words')
  if (field) fireEvent.change(field,{target:{value:'A new fictional reason must not unlock this attempt'}})
  const opener = row.queryByRole('button',{name:'Review contact claim'}) as HTMLButtonElement | null
  expect(opener === null || opener.disabled).toBe(true)
}

async function setup(readFails = false, holdRead = false, readEmpty = false) {
  let finishFirst!: (response: Response) => void
  let loseFirst!: (reason: Error) => void
  const first = new Promise<Response>((resolve,reject) => {
    finishFirst = resolve; loseFirst = reject
  })
  let secondClosed = false
  let readDenied = false
  let actionDenied: 'review' | 'final' | null = null
  let releaseRead!: () => void
  const calls: string[] = []
  vi.spyOn(globalThis,'fetch').mockImplementation(async (input,init) => {
    const url = String(input)
    calls.push(url)
    if (!init?.method) {
      if (readDenied) return new Response('{}',{status:401})
      if (secondClosed && readFails) return new Response('unavailable',{status:503})
      if (secondClosed && holdRead) return new Promise<Response>(resolve => {
        releaseRead = () => resolve(json({escalations:[tasks[0]]}))
      })
      return json({escalations:secondClosed ? (readEmpty ? [] : [tasks[0]]) : tasks})
    }
    if (actionDenied === (url.endsWith('/resolve-review') ? 'review' : 'final')) {
      return new Response('{}',{status:401})
    }
    const task = tasks.find(t => url.includes(t.task_id))!
    if (url.endsWith('/resolve-review')) return json({task,actor,
      reason:JSON.parse(String(init.body)).reason,commitment:'a'.repeat(64)})
    if (task === tasks[0]) return first
    secondClosed = true
    return json(closed(task))
  })
  const view = render(<Escalations seat={actor}/>)
  await view.findByText('example-member-1')
  const row = (n:number) => within(view.getByText(`example-member-${n}`,{selector:'.escwho'}).closest('.esc') as HTMLElement)
  async function review(n:number) {
    const target = row(n)
    fireEvent.change(target.getByLabelText('How you reached them, in your words'),
      {target:{value:`Fictional contact account ${n}`}})
    fireEvent.click(target.getByRole('button',{name:'Review contact claim'}))
    return target.findByRole('button',{name:'Close this contact task'})
  }
  async function submit(n:number) {
    fireEvent.click(await review(n))
  }
  const firstPosts = () => calls.filter(u => u === `/api/console/escalations/${tasks[0].task_id}/resolve`)
  return {view,row,review,submit,finishFirst,loseFirst,firstPosts,
    reads:() => calls.filter(url => url === '/api/console/escalations').length,
    releaseRead:() => releaseRead(),
    denyAction:(stage:'review'|'final') => {actionDenied = stage},
    denyRead:() => {readDenied = true}}
}

describe('contact attempts survive a sibling closure and lane reread', () => {
  it.each([false,true])('retains an unknown result when the later reread fails=%s',async readFails => {
    const f = await setup(readFails)
    await f.submit(1)
    await act(async () => f.loseFirst(new TypeError('fictional response lost')))
    await f.view.findByText(/The close request’s outcome is unknown/)
    await f.submit(2)
    await waitFor(() => expect(f.view.container.querySelector('.escactstatus')?.textContent)
      .toContain(readFails ? 'could not be reloaded' : 'has been reloaded'))
    expect(f.view.queryAllByText(/The close request’s outcome is unknown/)).toHaveLength(1)
    if (!readFails) cannotReviewAgain(f.row(1))
    expect(f.firstPosts()).toHaveLength(1)
  })

  it('keeps the pending act locked through an immediately answered reread and late uncertainty',async () => {
    const f = await setup()
    await f.submit(1)
    await f.view.findByText('The close request is in progress.')
    await f.submit(2)
    await waitFor(() => expect(f.view.container.querySelector('.escactstatus')?.textContent)
      .toContain('has been reloaded'))
    cannotReviewAgain(f.row(1))
    expect(f.row(1).getByText('The close request is in progress.')).toBeTruthy()
    await act(async () => f.loseFirst(new TypeError('fictional late loss')))
    expect(f.row(1).getByText(/The close request’s outcome is unknown/)).toBeTruthy()
    expect(f.firstPosts()).toHaveLength(1)
  })

  it('keeps a late accepted act closed even if the reread returns its stale open row',async () => {
    const f = await setup()
    await f.submit(1)
    await f.submit(2)
    await waitFor(() => expect(f.view.container.querySelector('.escactstatus')?.textContent)
      .toContain('has been reloaded'))
    await act(async () => f.finishFirst(json(closed(tasks[0]))))
    await waitFor(() => cannotReviewAgain(f.row(1)))
    expect(f.row(1).getByText(/The contact task was closed by Example Operator/)).toBeTruthy()
    expect(f.firstPosts()).toHaveLength(1)
  })

  it('retains the attempt through an actually unmounted row and a held reread',async () => {
    const f = await setup(false,true)
    const original = f.view.getByText('example-member-1',{selector:'.escwho'})
    await f.submit(1)
    await f.submit(2)
    await waitFor(() => expect(original.isConnected).toBe(false))
    expect(f.view.getByText(/The close request is in progress\./)).toBeTruthy()
    await act(async () => f.releaseRead())
    await f.view.findByText('example-member-1',{selector:'.escwho'})
    cannotReviewAgain(f.row(1))
    await act(async () => f.loseFirst(new TypeError('fictional late loss')))
    expect(f.row(1).getByText(/The close request’s outcome is unknown/)).toBeTruthy()
    expect(f.firstPosts()).toHaveLength(1)
  })

  it('does not present an empty queue as settled while an attempt remains uncertain',async () => {
    const f = await setup(false,false,true)
    await f.submit(1)
    await act(async () => f.loseFirst(new TypeError('fictional loss')))
    await f.submit(2)
    await waitFor(() => expect(f.view.container.querySelector('.escactstatus')?.textContent)
      .toContain('has been reloaded'))
    expect(f.view.getByText(/The close request’s outcome is unknown/)).toBeTruthy()
    expect(f.view.queryByText(/No one is unreached/)).toBeNull()
    expect(f.firstPosts()).toHaveLength(1)
  })
})

describe('read identity changes invalidate cached contact data', () => {
  it('refreshes an initially signed-out read after the witnessed seat arrives',async () => {
    let signedIn = false
    const fetcher = vi.spyOn(globalThis,'fetch').mockImplementation(async () =>
      signedIn ? json({escalations:tasks}) : new Response('{}',{status:401}))
    const view = render(<Escalations seat={null}/>)
    await view.findByText(/the last inch could not be read from this seat/)
    signedIn = true
    view.rerender(<Escalations seat={actor}/>)
    await view.findByText('example-member-1',{selector:'.escwho'})
    expect(fetcher).toHaveBeenCalledTimes(2)
  })

  it('hides cached task identity and late attempt results when the seat signs out',async () => {
    const f = await setup()
    await f.submit(1)
    await f.view.findByText('The close request is in progress.')
    f.denyRead()
    f.view.rerender(<Escalations seat={null}/>)
    expect(f.view.queryByText('example-member-1',{selector:'.escwho'})).toBeNull()
    await act(async () => f.loseFirst(new TypeError('fictional late loss')))
    await f.view.findByText(/the last inch could not be read from this seat/)
    expect(f.view.container.textContent).not.toContain('example-member-1')
    expect(f.view.container.textContent).not.toContain('Fictional contact account 1')
  })

  it('ignores a former campus read that arrives after the new campus response',async () => {
    let finishOld!: (response: Response) => void
    const oldRead = new Promise<Response>(resolve => {finishOld = resolve})
    vi.spyOn(globalThis,'fetch').mockReturnValueOnce(oldRead)
      .mockResolvedValue(json({escalations:[{...tasks[1],member_ref:'example-new-campus'}]}))
    const view = render(<Escalations seat={actor}/>)
    const nextActor = {...actor,tenant_id:'dddddddd-0000-4000-8000-000000000002'}
    view.rerender(<Escalations seat={nextActor}/>)
    await view.findByText('example-new-campus',{selector:'.escwho'})
    await act(async () => finishOld(json({escalations:[tasks[0]]})))
    expect(view.queryByText('example-member-1')).toBeNull()
    expect(view.getByText('example-new-campus',{selector:'.escwho'})).toBeTruthy()
  })

  it('redacts retained person context after a real read refusal with an unchanged seat label',async () => {
    const f = await setup()
    await f.submit(1)
    await f.view.findByText('The close request is in progress.')
    f.denyRead()
    await f.submit(2)
    await f.view.findByText(/the last inch could not be read from this seat/)
    expect(f.view.container.textContent).not.toContain('example-member-1')
    expect(f.view.container.textContent).not.toContain('Example Operator')
    await act(async () => f.loseFirst(new TypeError('fictional late loss')))
    expect(f.view.container.textContent).not.toContain('example-member-1')
  })

  it('keeps the same-campus attempt locked for another operator without exposing the first review',async () => {
    const f = await setup()
    await f.submit(1)
    await f.view.findByText('The close request is in progress.')
    const other = {...actor,operator_id:'cccccccc-0000-4000-8000-000000000002',
      handle:'example-other',display_name:'Example Other',seat:'Example Campus · Other'}
    f.view.rerender(<Escalations seat={other}/>)
    await f.view.findByText('example-member-1',{selector:'.escwho'})
    cannotReviewAgain(f.row(1))
    expect(f.view.container.textContent).not.toContain('Fictional contact account 1')
    expect(f.view.container.textContent).not.toContain('Example Operator')
    const draft = f.row(2).getByLabelText('How you reached them, in your words') as HTMLInputElement
    fireEvent.change(draft,{target:{value:'Other operator unfinished fictional account'}})
    draft.focus()
    await act(async () => f.finishFirst(json(closed(tasks[0]))))
    expect(draft.isConnected).toBe(true)
    expect(draft.value).toBe('Other operator unfinished fictional account')
    expect(document.activeElement).toBe(draft)
    cannotReviewAgain(f.row(1))
    expect(f.view.container.textContent).not.toContain('Example Operator')
    expect(f.view.container.querySelector('.escactstatus')).toBeNull()
    f.view.rerender(<Escalations seat={actor}/>)
    await f.view.findByText('example-member-1',{selector:'.escwho'})
    cannotReviewAgain(f.row(1))
    expect(f.row(1).getByText(/The contact task was closed by Example Operator/)).toBeTruthy()
    expect(f.firstPosts()).toHaveLength(1)
  })

  it('does not revive an old read after leaving and returning to the same identity',async () => {
    let finishOld!: (response: Response) => void
    const oldRead = new Promise<Response>(resolve => {finishOld = resolve})
    const fetcher = vi.spyOn(globalThis,'fetch').mockReturnValueOnce(oldRead)
      .mockResolvedValueOnce(new Response('{}',{status:401}))
      .mockResolvedValue(json({escalations:[tasks[1]]}))
    const view = render(<Escalations seat={actor}/>)
    view.rerender(<Escalations seat={null}/>)
    await view.findByText(/the last inch could not be read from this seat/)
    view.rerender(<Escalations seat={actor}/>)
    await view.findByText('example-member-2',{selector:'.escwho'})
    await act(async () => finishOld(json({escalations:[tasks[0]]})))
    expect(view.queryByText('example-member-1')).toBeNull()
    expect(view.getByText('example-member-2',{selector:'.escwho'})).toBeTruthy()
    expect(fetcher).toHaveBeenCalledTimes(3)
  })

  it.each(['review','final'] as const)('redacts all cached task context after an action %s returns 401',async stage => {
    const f = await setup()
    const oldFinal = await f.review(2)
    f.denyAction(stage)
    if (stage === 'final') fireEvent.click(oldFinal)
    else {
      fireEvent.change(f.row(1).getByLabelText('How you reached them, in your words'),
        {target:{value:'Fictional account awaiting review'}})
      fireEvent.click(f.row(1).getByRole('button',{name:'Review contact claim'}))
    }
    await f.view.findByText(/the last inch could not be read from this seat/)
    expect(f.view.container.textContent).not.toContain('example-member-')
    expect(f.view.container.textContent).not.toContain('Fictional contact account')
    expect(document.activeElement).toBe(f.view.getByText(/the last inch could not be read from this seat/).closest('p'))
    expect(f.view.queryByRole('button',{name:'Close this contact task'})).toBeNull()
    fireEvent.click(oldFinal)
    expect(f.firstPosts()).toHaveLength(0)
  })

  it('a late open-queue response cannot restore access after an action revoked the visit',async () => {
    const f = await setup(false,true)
    await f.submit(1)
    await f.submit(2)
    await waitFor(() => expect(f.view.queryByText('example-member-1',{selector:'.escwho'})).toBeNull())
    await act(async () => f.finishFirst(new Response('{}',{status:401})))
    await f.view.findByText(/the last inch could not be read from this seat/)
    await act(async () => f.releaseRead())
    expect(f.view.container.textContent).not.toContain('example-member-')
    expect(f.view.getByText(/the last inch could not be read from this seat/)).toBeTruthy()
    expect(f.reads()).toBe(2)
  })

  it('an old action refusal cannot revoke another operator’s current visit or erase their draft',async () => {
    const f = await setup()
    await f.submit(1)
    const other = {...actor,operator_id:'cccccccc-0000-4000-8000-000000000002'}
    f.view.rerender(<Escalations seat={other}/>)
    await f.view.findByText('example-member-2',{selector:'.escwho'})
    const draft = f.row(2).getByLabelText('How you reached them, in your words') as HTMLInputElement
    fireEvent.change(draft,{target:{value:'Unfinished fictional draft'}})
    draft.focus()
    await act(async () => f.finishFirst(new Response('{}',{status:401})))
    expect(draft.isConnected).toBe(true)
    expect(draft.value).toBe('Unfinished fictional draft')
    expect(document.activeElement).toBe(draft)
    expect(f.view.queryByText(/the last inch could not be read from this seat/)).toBeNull()
    expect(f.reads()).toBe(2)
  })

  it('an old successful action cannot requalify a revoked visit or start another read',async () => {
    const f = await setup()
    await f.submit(1)
    f.denyAction('final')
    await f.submit(2)
    await f.view.findByText(/the last inch could not be read from this seat/)
    await act(async () => f.finishFirst(json(closed(tasks[0]))))
    expect(f.view.container.textContent).not.toContain('example-member-')
    expect(f.view.container.textContent).not.toContain('Example Operator')
    expect(f.reads()).toBe(1)
    expect(f.view.getByText(/the last inch could not be read from this seat/)).toBeTruthy()
  })
})
