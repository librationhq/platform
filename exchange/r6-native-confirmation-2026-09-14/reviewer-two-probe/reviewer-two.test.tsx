import { act, cleanup, fireEvent, render, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { ResolveAct } from './Escalations'
import { ReviewConfirm } from './ReviewConfirm'

afterEach(() => { cleanup(); vi.restoreAllMocks() })
const task = { task_id: 'bbbbbbbb-0000-4000-8000-000000000001',
  notice_id: 'aaaaaaaa-0000-4000-8000-000000000001', member_ref: 'fictional-person',
  reason: 'unreached_timeout', high_need: false, opened_at: '2026-09-14T00:00:00Z',
  notice_owner_ref: 'fictional-owner', notice_urgency: 'urgent',
  notice_harm_correction: false, notice_state: 'notice_active' }
const actor = { operator_id: 'cccccccc-0000-4000-8000-000000000001',
  tenant_id: 'dddddddd-0000-4000-8000-000000000001', handle: 'fictional-operator',
  display_name: 'Fictional Operator', seat: 'Fictional campus · Fictional Operator' }
const reason = 'Fictional reviewer contact claim.'
const json = (body: unknown) => new Response(JSON.stringify(body), { status: 200 })

it.each(['2026-02-30T00:00:00Z', '2026-02-29T00:00:00Z'])('does not call an impossible calendar timestamp an established closure: %s', async (resolved_at) => {
  const completed = vi.fn()
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (url) => String(url).endsWith('/resolve-review')
    ? json({ task, actor, reason, commitment: 'a'.repeat(64) })
    : json({ task_id: task.task_id, notice_id: task.notice_id, member_ref: task.member_ref,
        reason: task.reason, high_need: task.high_need, resolved_by: actor.handle, resolved_at }))
  const view = render(<ResolveAct e={task} seat={actor} onResolved={completed} />)
  fireEvent.change(view.getByLabelText('How you reached them, in your words'), { target: { value: reason } })
  fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
  fireEvent.click(await view.findByRole('button', { name: 'Close this contact task' }))
  await waitFor(() => expect(view.getByRole('status').textContent).toContain('outcome is unknown'))
  expect(completed).not.toHaveBeenCalled()
})

it('a rejected cancelled preparation cannot clear the current preparation latch or provide a final button', async () => {
  let rejectOld!: (e: Error) => void, resolveCurrent!: (s: string) => void
  const old = new Promise<string>((_yes, no) => { rejectOld = no })
  const current = new Promise<string>((yes) => { resolveCurrent = yes })
  const prepare = vi.fn().mockReturnValueOnce(old).mockReturnValueOnce(current)
  const confirm = vi.fn(async () => ({ kind: 'completed' as const, message: 'Fictional completion.' }))
  const view = render(<ReviewConfirm proposal="fictional" revision="first" ready
    openLabel="Review contact claim" confirmLabel="Close this contact task"
    editing={<input aria-label="Fictional reason" />} prepareReview={prepare}
    renderReview={(v) => <p>{String(v)}</p>} onConfirm={confirm} onCancel={() => {}}
    changedMessage="Proposal changed." uncertainMessage="Outcome unknown." />)
  fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
  fireEvent.click(view.getByRole('button', { name: 'Cancel review' }))
  fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
  await act(async () => { rejectOld(new Error('Old preparation failed.')) })
  expect((view.getByRole('button', { name: 'Review contact claim' }) as HTMLButtonElement).disabled).toBe(true)
  expect(view.queryByRole('button', { name: 'Close this contact task' })).toBeNull()
  fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
  expect(prepare).toHaveBeenCalledTimes(2)
  await act(async () => { resolveCurrent('Only this fictional review') })
  expect(view.getByText('Only this fictional review')).toBeTruthy()
  expect(view.queryByText('Old preparation failed.')).toBeNull()
  expect(confirm).not.toHaveBeenCalled()
})
