import { act, cleanup, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, expect, it, vi } from 'vitest'
import { MemberRecordBody } from './MemberRecordBody'

const scope = { tenant_id: 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
  member_id: 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', session_id: 'cccccccc-cccc-cccc-cccc-cccccccccccc' }
const oldId = 'dddddddd-dddd-dddd-dddd-dddddddddddd'
const newId = 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee'
const stamp = '2026-09-15T12:00:00.123456+00:00'
const page = (owner = scope, id = oldId) => ({ version: 'member-record/v1', scope: { ...owner },
  pagination_cutoff: stamp, read_started_at: stamp, coverage: 'retained_authorized_records', kind: 'reports',
  items: [{ report_id: id, received_at: stamp, disposition: { state: 'not_recorded', code: null,
    recorded_at: null, reason: { availability: 'unavailable', text: null } } }], next_cursor: null })
const response = (body: unknown, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
})
function deferred<T>() {
  let resolve!: (value: T) => void
  const promise = new Promise<T>(done => { resolve = done })
  return { promise, resolve }
}
afterEach(() => { cleanup(); vi.useRealTimers(); vi.restoreAllMocks() })

it('never renders a delayed old response body after session replacement and a new accepted page', async () => {
  const body = deferred<string>()
  const oldResponse = response({})
  vi.spyOn(oldResponse, 'text').mockReturnValue(body.promise)
  const replacement = { ...scope, session_id: newId }
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(oldResponse)
    .mockResolvedValueOnce(response(page(replacement, newId)))
  const ui = render(<MemberRecordBody scope={scope} transport={transport} />)
  await act(async () => {})
  expect(oldResponse.text).toHaveBeenCalledTimes(1)
  ui.rerender(<MemberRecordBody scope={replacement} transport={transport} />)
  await screen.findByText(newId)
  expect(transport.mock.calls[0][1]?.signal?.aborted).toBe(true)
  await act(async () => { body.resolve(JSON.stringify(page())) })
  expect(screen.queryByText(oldId)).toBeNull()
  expect(screen.getByText(newId)).toBeTruthy()
})

it('settles an ignored abort at the deadline and ignores it after a successful retry', async () => {
  vi.useFakeTimers()
  const waiting = deferred<Response>()
  const transport = vi.fn<typeof fetch>().mockReturnValueOnce(waiting.promise)
    .mockResolvedValueOnce(response(page(scope, newId)))
  render(<MemberRecordBody scope={scope} transport={transport} />)
  await act(async () => { await vi.advanceTimersByTimeAsync(10_000) })
  expect(screen.getByRole('status').textContent).toBe('Records are unavailable. Try again.')
  expect(transport.mock.calls[0][1]?.signal?.aborted).toBe(true)
  const retry = screen.getByRole('button', { name: 'Try again' })
  retry.focus()
  await act(async () => { fireEvent.click(retry) })
  expect(screen.getByText(newId)).toBeTruthy()
  expect(document.activeElement).toBe(screen.getByRole('status'))
  await act(async () => { waiting.resolve(response(page())) })
  expect(screen.queryByText(oldId)).toBeNull()
  expect(screen.getByText(newId)).toBeTruthy()
})

it('recovers focus from a disappearing retry without taking a later chosen control', async () => {
  const waiting = deferred<Response>()
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(response({}, 503)).mockReturnValueOnce(waiting.promise)
  render(<><button>Outside control</button><MemberRecordBody scope={scope} transport={transport} /></>)
  const retry = await screen.findByRole('button', { name: 'Try again' })
  retry.focus()
  fireEvent.click(retry)
  expect(document.activeElement).toBe(screen.getByRole('status'))
  const outside = screen.getByRole('button', { name: 'Outside control' })
  outside.focus()
  await act(async () => { waiting.resolve(response(page())) })
  expect(screen.getByText(oldId)).toBeTruthy()
  expect(document.activeElement).toBe(outside)
})
