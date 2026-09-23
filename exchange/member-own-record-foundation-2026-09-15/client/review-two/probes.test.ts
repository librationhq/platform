import { afterEach, describe, expect, it, vi } from 'vitest'
import { createMemberRecordReader } from './memberRecord'

const scope = { tenant_id: 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', member_id: 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', session_id: 'cccccccc-cccc-cccc-cccc-cccccccccccc' }
const other = { ...scope, session_id: 'eeeeeeee-eeee-eeee-eeee-eeeeeeeeeeee' }
const stamp = '2026-09-15T12:00:00.123456+00:00'
function page(owner = scope): any {
  return { version: 'member-record/v1', scope: { ...owner }, pagination_cutoff: stamp, read_started_at: stamp,
    coverage: 'retained_authorized_records', kind: 'reports', next_cursor: null,
    items: [{ report_id: 'dddddddd-dddd-dddd-dddd-dddddddddddd', received_at: stamp,
      disposition: { state: 'not_recorded', code: null, recorded_at: null, reason: { availability: 'unavailable', text: null } } }] }
}
function reply(value: unknown) { return new Response(JSON.stringify(value), { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } }) }
function deferred<T>() { let resolve!: (value: T) => void; const promise = new Promise<T>(yes => { resolve = yes }); return { promise, resolve } }
const fetcher = (value: unknown) => vi.fn<typeof fetch>().mockResolvedValue(reply(value))
afterEach(() => { vi.restoreAllMocks(); vi.useRealTimers() })

describe('independent second-review probes', () => {
  it('distinguishes adjacent microseconds and normalizes equivalent fractional spelling', async () => {
    const invalid = page(); invalid.items[0].received_at = '2026-09-15T12:00:00.123457Z'
    await expect(createMemberRecordReader(fetcher(invalid)).readPage(scope)).rejects.toMatchObject({ code: 'invalid_response' })
    const valid = page(); valid.pagination_cutoff = '2026-09-15T12:00:00.1Z'; valid.items[0].received_at = '2026-09-15T12:00:00.100000+00:00'
    expect(await createMemberRecordReader(fetcher(valid)).readPage(scope)).toEqual(valid)
  })

  it('handles Python UTC year bounds and Gregorian century leap rules', async () => {
    for (const date of ['0001-01-01', '0099-12-31', '2000-02-29', '9999-12-31']) {
      const body = page(); body.pagination_cutoff = body.read_started_at = body.items[0].received_at = date + 'T23:59:59.999999+00:00'
      expect(await createMemberRecordReader(fetcher(body)).readPage(scope)).toEqual(body)
    }
    for (const date of ['1900-02-29', '2100-02-29']) {
      const body = page(); body.read_started_at = date + 'T00:00:00+00:00'
      await expect(createMemberRecordReader(fetcher(body)).readPage(scope)).rejects.toMatchObject({ code: 'invalid_response' })
    }
  })

  it('preserves later live dispositions without claiming a frozen snapshot', async () => {
    const body = page(); body.items[0].disposition = { state: 'recorded', code: 'not_campus',
      recorded_at: '2026-09-15T12:00:01.123456+00:00', reason: { availability: 'withheld', text: null } }
    expect(await createMemberRecordReader(fetcher(body)).readPage(scope)).toEqual(body)
  })

  it('accepts a full page of astral guidance as emitted without ASCII escaping', async () => {
    const body = page(); body.kind = 'notices'; body.items = Array.from({ length: 20 }, (_, n) => ({
      notice_id: `dddddddd-dddd-dddd-dddd-${String(n).padStart(12, '0')}`, lifecycle: 'notice_active', expires_at: null,
      guidance: { availability: 'available', text: '🟢'.repeat(20000) }, deliveries: [] }))
    expect(await createMemberRecordReader(fetcher(body)).readPage(scope, { kind: 'notices' })).toEqual(body)
  })

  it('keeps the newer read cancellable after an old scope finishes late', async () => {
    const old = deferred<Response>(), newer = deferred<Response>()
    const transport = vi.fn<typeof fetch>().mockReturnValueOnce(old.promise).mockReturnValueOnce(newer.promise)
    const reader = createMemberRecordReader(transport)
    const first = reader.readPage(scope); const firstCheck = expect(first).rejects.toMatchObject({ code: 'superseded' })
    const second = reader.readPage(other); const secondCheck = expect(second).rejects.toMatchObject({ code: 'aborted' })
    await firstCheck; old.resolve(reply(page())); await Promise.resolve(); await Promise.resolve()
    reader.cancel(); await secondCheck
    expect(transport.mock.calls[1][1]?.signal?.aborted).toBe(true)
    newer.resolve(reply(page(other))); await Promise.resolve()
  })

  it('may reuse a cancelled reader but cannot reuse a disposed reader', async () => {
    const transport = fetcher(page()); const reader = createMemberRecordReader(transport)
    reader.cancel(); expect(await reader.readPage(scope)).toEqual(page())
    reader.dispose(); await expect(reader.readPage(scope)).rejects.toMatchObject({ code: 'closed' })
    expect(transport).toHaveBeenCalledTimes(1)
  })

  it('rejects supersession at the final async boundary while returning only the newer scope', async () => {
    const old = reply(page()); const transport = vi.fn<typeof fetch>().mockResolvedValueOnce(old).mockResolvedValueOnce(reply(page(other)))
    const reader = createMemberRecordReader(transport); let newer: ReturnType<typeof reader.readPage> | undefined
    vi.spyOn(old, 'text').mockImplementation(async () => {
      queueMicrotask(() => queueMicrotask(() => { newer = reader.readPage(other) }))
      return JSON.stringify(page())
    })
    await expect(reader.readPage(scope)).rejects.toMatchObject({ code: 'superseded' })
    expect(await newer).toEqual(page(other))
  })

  it('sanitizes a rejected body promise and rejects nested unexpected keys', async () => {
    const broken = reply(page()); vi.spyOn(broken, 'text').mockRejectedValue(new Error('fictional private body'))
    const err = await createMemberRecordReader(vi.fn<typeof fetch>().mockResolvedValue(broken)).readPage(scope).catch(e => e)
    expect(err.code).toBe('unavailable'); expect(String(err)).not.toContain('fictional private')
    const body = page(); body.items[0].disposition.reason.extra = 'fictional private body'
    await expect(createMemberRecordReader(fetcher(body)).readPage(scope)).rejects.toMatchObject({ code: 'invalid_response' })
  })
})
