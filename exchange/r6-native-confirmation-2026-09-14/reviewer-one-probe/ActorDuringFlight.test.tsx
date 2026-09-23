import { act, cleanup, fireEvent, render, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { ResolveAct } from './Escalations'
import type { Escalation, Seat } from './Escalations'

const task: Escalation = {
  task_id: 'bbbbbbbb-0000-4000-8000-000000000001',
  notice_id: 'aaaaaaaa-0000-4000-8000-000000000001',
  member_ref: 'fictional-review-one-member', reason: 'unreached_timeout',
  high_need: false, opened_at: '2026-09-14T01:00:00.000Z',
  notice_owner_ref: 'fictional-owner', notice_urgency: 'urgent',
  notice_harm_correction: false, notice_state: 'notice_active',
}
const first: Seat = { operator_id: '00000000-0000-4000-8000-000000000091',
  handle: 'fictional-first', display_name: 'Fictional First',
  tenant_id: '00000000-0000-4000-8000-000000000092',
  seat: 'Fictional Campus · Fictional First' }
const second: Seat = { ...first, operator_id: '00000000-0000-4000-8000-000000000093',
  handle: 'fictional-second', display_name: 'Fictional Second',
  seat: 'Fictional Campus · Fictional Second' }
const reason = 'Fictional contact assertion.'
const commitment = 'd'.repeat(64)
const json = (body: unknown) => new Response(JSON.stringify(body), {
  status: 200, headers: { 'Content-Type': 'application/json' },
})

afterEach(() => { cleanup(); vi.restoreAllMocks() })

it('keeps the submitted review actor when seat props change while the close response is pending', async () => {
  let finish!: (response: Response) => void
  const pending = new Promise<Response>((resolve) => { finish = resolve })
  const closes: Array<{ url: string; body: unknown }> = []
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, init) => {
    if (String(url).endsWith('/resolve-review')) {
      return json({ task, actor: first, reason, commitment })
    }
    closes.push({ url: String(url), body: JSON.parse(String(init?.body)) })
    return pending
  })
  const onResolved = vi.fn()
  const view = render(<main className="console"><ResolveAct e={task} seat={first} onResolved={onResolved} /></main>)
  fireEvent.change(view.getByLabelText('How you reached them, in your words'), { target: { value: reason } })
  fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
  const final = await view.findByRole('button', { name: 'Close this contact task' })
  fireEvent.click(final)
  expect(closes).toEqual([{ url: `/api/console/escalations/${task.task_id}/resolve`, body: { reason, review_commitment: commitment } }])
  expect(onResolved).not.toHaveBeenCalled()
  view.rerender(<main className="console"><ResolveAct e={task} seat={second} onResolved={onResolved} /></main>)
  expect((view.getByRole('button', { name: 'Close this contact task' }) as HTMLButtonElement).disabled).toBe(true)
  fireEvent.click(final)
  expect(closes).toHaveLength(1)
  await act(async () => { finish(json({ task_id: task.task_id, notice_id: task.notice_id,
    member_ref: task.member_ref, reason: task.reason, high_need: task.high_need,
    resolved_by: first.handle, resolved_at: '2026-09-14T02:00:00.123456+00:00' })) })
  await waitFor(() => expect(onResolved).toHaveBeenCalledExactlyOnceWith(first.display_name))
  expect(onResolved).not.toHaveBeenCalledWith(second.display_name)
  expect(closes).toHaveLength(1)
  expect(view.getByText('The record is being reloaded.')).toBeTruthy()
})
