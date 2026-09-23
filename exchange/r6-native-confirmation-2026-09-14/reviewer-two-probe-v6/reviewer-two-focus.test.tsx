import { act, cleanup, fireEvent, render, waitFor } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { ResolveAct } from './Escalations'

afterEach(() => { cleanup(); vi.restoreAllMocks() })
const task = { task_id: 'bbbbbbbb-0000-4000-8000-000000000002',
  notice_id: 'aaaaaaaa-0000-4000-8000-000000000002', member_ref: 'fictional-person',
  reason: 'unreached_timeout', high_need: false, opened_at: '2000-02-29T12:34:56.123456+05:30',
  notice_owner_ref: 'fictional-owner', notice_urgency: 'urgent',
  notice_harm_correction: false, notice_state: 'notice_active' }
const actor = { operator_id: 'cccccccc-0000-4000-8000-000000000002',
  tenant_id: 'dddddddd-0000-4000-8000-000000000002', handle: 'fictional-operator',
  display_name: 'Fictional Operator', seat: 'Fictional campus · Fictional Operator' }
const reason = 'Fictional reviewed contact.'
const json = (body: unknown) => new Response(JSON.stringify(body), { status: 200 })
const reviewed = { task, actor, reason, commitment: 'b'.repeat(64) }
const result = { task_id: task.task_id, notice_id: task.notice_id, member_ref: task.member_ref,
  reason: task.reason, high_need: task.high_need, resolved_by: actor.handle,
  resolved_at: '2026-09-14T12:34:56.123456-05:30' }

it('preparation, submission and uncertainty own focus before their recovery controls, preserving the no-retry boundary', async () => {
  let ready!: (value: Response) => void, lost!: (error: Error) => void
  const prepare = new Promise<Response>(resolve => { ready = resolve })
  const submit = new Promise<Response>((_resolve, reject) => { lost = reject })
  const requests = vi.spyOn(globalThis, 'fetch').mockImplementation((url) =>
    String(url).endsWith('/resolve-review') ? prepare : submit)
  const completed = vi.fn()
  const view = render(<ResolveAct e={task} seat={actor} onResolved={completed} />)
  fireEvent.change(view.getByLabelText('How you reached them, in your words'), { target: { value: reason } })
  fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
  const preparing = view.getByRole('status')
  expect(preparing.textContent).toBe('The contact-task review is being prepared.')
  expect(document.activeElement).toBe(preparing)
  expect(preparing.compareDocumentPosition(view.getByRole('button', { name: 'Cancel review' })) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  await act(async () => { ready(json(reviewed)) })
  expect(document.activeElement).toBe(view.getByRole('heading', { name: 'Review contact claim' }))
  const final = view.getByRole('button', { name: 'Close this contact task' })
  final.focus()
  fireEvent.click(final)
  expect(document.activeElement).toBe(view.getByRole('status'))
  expect(view.getByRole('status').textContent).toBe('The close request is in progress.')
  await act(async () => { lost(new Error('Fictional response lost')) })
  const unknown = view.getByRole('status')
  expect(document.activeElement).toBe(unknown)
  expect(unknown.textContent).toContain('outcome is unknown')
  expect(unknown.compareDocumentPosition(view.getByRole('button', { name: 'Back to edit' })) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  expect(unknown.compareDocumentPosition(view.getByRole('button', { name: 'Cancel review' })) & Node.DOCUMENT_POSITION_FOLLOWING).toBeTruthy()
  fireEvent.click(view.getByRole('button', { name: 'Cancel review' }))
  expect((view.getByRole('button', { name: 'Review contact claim' }) as HTMLButtonElement).disabled).toBe(true)
  expect(requests).toHaveBeenCalledTimes(2)
  expect(completed).not.toHaveBeenCalled()
})

it('preserves a valid Gregorian leap day and Python microsecond timestamps with numeric offsets', async () => {
  const completed = vi.fn()
  vi.spyOn(globalThis, 'fetch').mockImplementation(async (url) =>
    json(String(url).endsWith('/resolve-review') ? reviewed : result))
  const view = render(<ResolveAct e={task} seat={actor} onResolved={completed} />)
  fireEvent.change(view.getByLabelText('How you reached them, in your words'), { target: { value: reason } })
  fireEvent.click(view.getByRole('button', { name: 'Review contact claim' }))
  fireEvent.click(await view.findByRole('button', { name: 'Close this contact task' }))
  await waitFor(() => expect(completed).toHaveBeenCalledExactlyOnceWith(actor.display_name))
})
