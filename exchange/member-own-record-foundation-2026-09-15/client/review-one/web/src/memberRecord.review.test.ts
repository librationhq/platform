import { afterEach, expect, it, vi } from 'vitest'
import { createMemberRecordReader } from './memberRecord'

const scope = { tenant_id: 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
  member_id: 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb',
  session_id: 'cccccccc-cccc-cccc-cccc-cccccccccccc' }
const nextScope = { ...scope, session_id: 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee' }
const time = '2026-09-15T12:00:00.123456+00:00'
const page = (owner = scope): any => ({ version: 'member-record/v1', scope: { ...owner },
  pagination_cutoff: time, read_started_at: time, coverage: 'retained_authorized_records',
  kind: 'reports', items: [], next_cursor: null })
const response = (value: unknown) => new Response(JSON.stringify(value), {
  headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
})
afterEach(() => { vi.restoreAllMocks() })

it('supersedes a decoded old-scope page and retains cancellation ownership for its pending successor', async () => {
  const old = response(page())
  const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(old)
    .mockReturnValueOnce(new Promise<Response>(() => {})).mockResolvedValueOnce(response(page(nextScope)))
  const reader = createMemberRecordReader(transport)
  let successor!: Promise<unknown>
  vi.spyOn(old, 'text').mockImplementation(async () => {
    queueMicrotask(() => queueMicrotask(() => {
      // Handle rejection immediately while retaining its outcome for assertions.
      successor = reader.readPage(nextScope).then(value => ({ value }), error => ({ error }))
    }))
    return JSON.stringify(page())
  })
  await expect(reader.readPage(scope)).rejects.toMatchObject({ code: 'superseded' })
  expect(transport).toHaveBeenCalledTimes(2)
  // The old read's finally block must not clear the newer cancellation handle.
  reader.cancel()
  await expect(successor).resolves.toMatchObject({ error: { code: 'aborted' } })
  expect(transport.mock.calls[1][1]?.signal?.aborted).toBe(true)
  expect(await reader.readPage(nextScope)).toEqual(page(nextScope))
})

it('observes caller abort at the decoded page final-return boundary without exposing its reason', async () => {
  const decoded = response(page())
  const controller = new AbortController()
  const reader = createMemberRecordReader(vi.fn<typeof fetch>().mockResolvedValue(decoded))
  vi.spyOn(decoded, 'text').mockImplementation(async () => {
    queueMicrotask(() => queueMicrotask(() => controller.abort('Fictional private cancellation detail')))
    return JSON.stringify(page())
  })
  const error = await reader.readPage(scope, { signal: controller.signal }).catch(value => value)
  expect(error.code).toBe('aborted')
  expect(String(error)).not.toContain('Fictional private')
})

it('keeps one-microsecond ordering while allowing a disposition read later than the read-start clock', async () => {
  const body = page()
  body.items = [{ report_id: 'dddddddd-dddd-dddd-dddd-dddddddddddd', received_at: time,
    disposition: { state: 'recorded', code: 'not_campus',
      recorded_at: '2026-09-15T12:00:00.123457+00:00', reason: { availability: 'withheld', text: null } } }]
  const reader = createMemberRecordReader(vi.fn<typeof fetch>()
    .mockImplementation(async () => response(body)))
  expect(await reader.readPage(scope)).toEqual(body)
  body.items[0].received_at = '2026-09-15T12:00:00.123457+00:00'
  await expect(reader.readPage(scope)).rejects.toMatchObject({ code: 'invalid_response' })
  body.items[0].received_at = time
  body.read_started_at = '2026-09-15T12:00:00.123455+00:00'
  await expect(reader.readPage(scope)).rejects.toMatchObject({ code: 'invalid_response' })
})
