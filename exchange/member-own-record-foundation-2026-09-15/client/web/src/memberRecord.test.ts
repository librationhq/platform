import { afterEach, describe, expect, it, vi } from 'vitest'
import { createMemberRecordReader } from './memberRecord'

const scope = { tenant_id: 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa',
  member_id: 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb',
  session_id: 'cccccccc-cccc-cccc-cccc-cccccccccccc' }
const id = 'dddddddd-dddd-dddd-dddd-dddddddddddd'
const cutoff = '2026-09-15T12:00:00.123456+00:00'
const observed = '2026-09-15T12:00:02.654321+00:00'
const absent = { availability: 'unavailable', text: null }
const report = () => ({ report_id: id, received_at: cutoff,
  disposition: { state: 'not_recorded', code: null, recorded_at: null, reason: { ...absent } } })
const notice = () => ({ notice_id: id, lifecycle: 'expired', expires_at: cutoff,
  guidance: { availability: 'available', text: 'Use the accessible west entrance.' },
  deliveries: [{ channel: 'sms', state: 'carrier_delivered' }] })
const page = (kind: 'reports' | 'notices' = 'reports'): any => ({ version: 'member-record/v1',
  scope: { ...scope }, pagination_cutoff: cutoff, read_started_at: observed,
  coverage: 'retained_authorized_records', kind, items: [kind === 'reports' ? report() : notice()], next_cursor: null })
const response = (value: unknown, status = 200) => new Response(JSON.stringify(value), {
  status, headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' },
})
const transport = (value: unknown) => vi.fn<typeof fetch>().mockResolvedValue(response(value))
function deferred<T>() {
  let resolve!: (value: T) => void
  const promise = new Promise<T>((done) => { resolve = done })
  return { promise, resolve }
}
afterEach(() => { vi.useRealTimers(); vi.restoreAllMocks(); vi.unstubAllGlobals() })

describe('member retained-record read adapter', () => {
  it('uses only the same-origin read route, cookie, no-store and opaque query', async () => {
    const body = page('notices')
    body.next_cursor = 'opaque_next-1'
    const fetcher = transport(body)
    const result = await createMemberRecordReader(fetcher).readPage(scope, { kind: 'notices', cursor: 'opaque_page-1' })
    expect(fetcher).toHaveBeenCalledTimes(1)
    const [url, init] = fetcher.mock.calls[0]
    expect(url).toBe('/api/member/record?kind=notices&cursor=opaque_page-1')
    expect(init).toMatchObject({ method: 'GET', credentials: 'same-origin', cache: 'no-store', redirect: 'error' })
    expect(init?.body).toBeUndefined()
    expect(init?.headers).toEqual({ Accept: 'application/json' })
    expect(result).toEqual(body)
  })

  it('retains an empty authorized page without inventing completeness or care', async () => {
    const body = page(); body.items = []
    const result = await createMemberRecordReader(transport(body)).readPage(scope)
    expect(result).toEqual(body)
    expect(Object.keys(result).sort()).toEqual(Object.keys(body).sort())
    expect(Object.isFrozen(result)).toBe(true)
    expect(Object.isFrozen(result.scope)).toBe(true)
    expect(Object.isFrozen(result.items)).toBe(true)
  })

  it('keeps recorded, absent and unavailable dispositions distinct', async () => {
    for (const disposition of [
      report().disposition,
      { state: 'recorded', code: 'not_campus', recorded_at: observed, reason: { availability: 'withheld', text: null } },
      { state: 'unavailable', code: null, recorded_at: null, reason: absent },
    ]) {
      const body = page(); body.items[0].disposition = disposition
      expect(await createMemberRecordReader(transport(body)).readPage(scope)).toEqual(body)
    }
  })

  it('keeps live notice state and withheld text separate from creation cutoff', async () => {
    for (const guidance of [notice().guidance, { availability: 'withheld', text: null }, absent]) {
      const body = page('notices'); body.items[0].guidance = guidance
      const result = await createMemberRecordReader(transport(body)).readPage(scope, { kind: 'notices' })
      expect(result.pagination_cutoff).toBe(cutoff)
      expect(result.read_started_at).toBe(observed)
      expect(result).toEqual(body)
    }
  })

  it('rejects each different tenant, member and current session', async () => {
    for (const key of ['tenant_id', 'member_id', 'session_id']) {
      const body = page(); body.scope[key] = id
      await expect(createMemberRecordReader(transport(body)).readPage(scope)).rejects.toMatchObject({ code: 'invalid_response' })
    }
  })

  it('rejects invalid caller scope, kind and cursor before fetching', async () => {
    const fetcher = transport(page()); const reader = createMemberRecordReader(fetcher)
    await expect(reader.readPage({ ...scope, member_id: 'member@example.edu' })).rejects.toMatchObject({ code: 'invalid_request' })
    for (const options of [{ kind: 'all' }, { cursor: '' }, { cursor: 'a'.repeat(1025) }, { cursor: 'x&member_id=y' }]) {
      await expect(reader.readPage(scope, options as any)).rejects.toMatchObject({ code: 'invalid_request' })
    }
    expect(fetcher).not.toHaveBeenCalled()
  })

  it('rejects wrong version, kind, coverage and hidden envelope fields', async () => {
    for (const delta of [{ version: 'member-record/v2' }, { kind: 'notices' },
      { coverage: 'all_records' }, { as_of: cutoff }, { narrative: 'private fixture narrative' },
      { scope: { ...scope, operator: true } }, { next_cursor: 'a'.repeat(1025) }]) {
      await expect(createMemberRecordReader(transport({ ...page(), ...delta })).readPage(scope))
        .rejects.toMatchObject({ code: 'invalid_response' })
    }
  })

  it('rejects overfull pages, duplicate objects and malformed report projections', async () => {
    const invalid = [
      { ...report(), report_id: 'not-an-id' },
      { ...report(), content_text: 'private fixture narrative' },
      { ...report(), disposition: { state: 'recorded', code: 'not_campus', recorded_at: observed, reason: { availability: 'available', text: 'private fixture narrative' } } },
      { ...report(), disposition: { ...report().disposition, code: 'not_campus' } },
      { ...report(), disposition: { ...report().disposition, recorded_at: observed } },
      { ...report(), disposition: { ...report().disposition, state: 'accepted' } },
    ]
    for (const item of invalid) {
      const body = page(); body.items = [item]
      await expect(createMemberRecordReader(transport(body)).readPage(scope)).rejects.toMatchObject({ code: 'invalid_response' })
    }
    for (const items of [Array.from({ length: 21 }, report), [report(), report()]]) {
      await expect(createMemberRecordReader(transport({ ...page(), items })).readPage(scope)).rejects.toMatchObject({ code: 'invalid_response' })
    }
  })

  it('rejects impossible or unzoned timestamps without erasing live-state timing', async () => {
    for (const stamp of ['2026-02-30T12:00:00+00:00', '0000-01-01T00:00:00+00:00',
      '2026-09-15T12:00:00', 'yesterday', '2026-09-15T25:00:00+00:00']) {
      await expect(createMemberRecordReader(transport({ ...page(), read_started_at: stamp })).readPage(scope))
        .rejects.toMatchObject({ code: 'invalid_response' })
    }
    await expect(createMemberRecordReader(transport({ ...page(), pagination_cutoff: observed, read_started_at: cutoff })).readPage(scope))
      .rejects.toMatchObject({ code: 'invalid_response' })
    const body = page(); body.items[0].received_at = observed
    await expect(createMemberRecordReader(transport(body)).readPage(scope)).rejects.toMatchObject({ code: 'invalid_response' })
  })

  it('bounds guidance in Unicode code points and does not truncate signed words', async () => {
    const body = page('notices'); body.items[0].guidance.text = '🟢'.repeat(20000)
    expect(await createMemberRecordReader(transport(body)).readPage(scope, { kind: 'notices' })).toEqual(body)
    for (const guidance of [{ availability: 'available', text: '🟢'.repeat(20001) },
      { availability: 'available', text: '   ' }, { availability: 'withheld', text: 'hidden' },
      { availability: 'unavailable', text: 'hidden' }, { availability: 'available', text: null }]) {
      body.items[0].guidance = guidance
      await expect(createMemberRecordReader(transport(body)).readPage(scope, { kind: 'notices' })).rejects.toMatchObject({ code: 'invalid_response' })
    }
  })

  it('accepts six closed delivery entries and rejects unsupported reach claims', async () => {
    const body = page('notices')
    body.items[0].deliveries = ['in_app', 'sms', 'push', 'email', 'voice', 'unavailable'].map(channel => ({ channel, state: 'unavailable' }))
    expect(await createMemberRecordReader(transport(body)).readPage(scope, { kind: 'notices' })).toEqual(body)
    for (const deliveries of [Array.from({ length: 7 }, () => ({ channel: 'unavailable', state: 'unavailable' })),
      [{ channel: 'sms', state: 'confirmed_read' }], [{ channel: 'email', state: 'confirmed_read' }],
      [{ channel: 'unavailable', state: 'dispatched' }], [{ channel: 'fax', state: 'dispatched' }],
      [{ channel: 'in_app', state: 'comprehended' }], [{ channel: 'voice', state: 'dispatched', recipient: id }]]) {
      body.items[0].deliveries = deliveries
      await expect(createMemberRecordReader(transport(body)).readPage(scope, { kind: 'notices' })).rejects.toMatchObject({ code: 'invalid_response' })
    }
  })

  it('accepts a full bounded page even when JSON escaping expands every guidance item', async () => {
    const body = page('notices')
    body.items = Array.from({ length: 20 }, (_, index) => ({ ...notice(),
      notice_id: `dddddddd-dddd-dddd-dddd-${index.toString().padStart(12, '0')}`,
      guidance: { availability: 'available', text: 'A' + '\u0001'.repeat(19999) } }))
    expect(JSON.stringify(body).length).toBeGreaterThan(2_000_000)
    expect(await createMemberRecordReader(transport(body)).readPage(scope, { kind: 'notices' })).toEqual(body)
  })

  it('rejects draft lifecycle, hidden notice fields and unavailable authority with guidance', async () => {
    for (const delta of [{ lifecycle: 'draft' }, { recipient_ref: id },
      { lifecycle: 'unavailable' }, { expires_at: false }]) {
      const body = page('notices'); Object.assign(body.items[0], delta)
      await expect(createMemberRecordReader(transport(body)).readPage(scope, { kind: 'notices' })).rejects.toMatchObject({ code: 'invalid_response' })
    }
    const body = page('notices'); Object.assign(body.items[0], { lifecycle: 'unavailable', guidance: absent })
    expect(await createMemberRecordReader(transport(body)).readPage(scope, { kind: 'notices' })).toEqual(body)
  })

  it('maps failure statuses without consuming or exposing server error text', async () => {
    for (const [status, code] of [[401, 'session_required'], [409, 'cursor_rejected'], [422, 'invalid_request'], [503, 'unavailable'], [500, 'unavailable']] as const) {
      const failed = response({ detail: 'private fixture narrative' }, status)
      const read = vi.spyOn(failed, 'text')
      const error = await createMemberRecordReader(vi.fn<typeof fetch>().mockResolvedValue(failed)).readPage(scope).catch(e => e)
      expect(error.code).toBe(code)
      expect(String(error)).not.toContain('private fixture')
      expect(read).not.toHaveBeenCalled()
    }
  })

  it('rejects malformed JSON, wrong content type, caching and redirects', async () => {
    for (const candidate of [new Response('{bad', { headers: { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' } }),
      new Response(JSON.stringify(page()), { headers: { 'Content-Type': 'text/html', 'Cache-Control': 'no-store' } }),
      new Response(JSON.stringify(page()), { headers: { 'Content-Type': 'application/json' } })]) {
      await expect(createMemberRecordReader(vi.fn<typeof fetch>().mockResolvedValue(candidate)).readPage(scope)).rejects.toMatchObject({ code: 'invalid_response' })
    }
    const redirected = response(page()); Object.defineProperty(redirected, 'redirected', { value: true })
    await expect(createMemberRecordReader(vi.fn<typeof fetch>().mockResolvedValue(redirected)).readPage(scope)).rejects.toMatchObject({ code: 'invalid_response' })
  })

  it('rejects an already aborted read before transport starts', async () => {
    const controller = new AbortController(); controller.abort('private fixture reason')
    const fetcher = transport(page())
    await expect(createMemberRecordReader(fetcher).readPage(scope, { signal: controller.signal })).rejects.toMatchObject({ code: 'aborted' })
    expect(fetcher).not.toHaveBeenCalled()
  })

  it('settles abort even when transport ignores its signal and resolves late', async () => {
    const pending = deferred<Response>(); const controller = new AbortController()
    const fetcher = vi.fn<typeof fetch>().mockReturnValue(pending.promise)
    const result = createMemberRecordReader(fetcher).readPage(scope, { signal: controller.signal })
    const assertion = expect(result).rejects.toMatchObject({ code: 'aborted' })
    controller.abort(); await assertion
    expect(fetcher.mock.calls[0][1]?.signal?.aborted).toBe(true)
    pending.resolve(response(page())); await Promise.resolve()
  })

  it('rejects a superseded same-scope response instead of publishing it', async () => {
    const old = deferred<Response>()
    const fetcher = vi.fn<typeof fetch>().mockReturnValueOnce(old.promise).mockResolvedValueOnce(response(page()))
    const reader = createMemberRecordReader(fetcher)
    const first = reader.readPage(scope); const assertion = expect(first).rejects.toMatchObject({ code: 'superseded' })
    expect(await reader.readPage(scope)).toEqual(page()); await assertion
    old.resolve(response(page('notices'))); await Promise.resolve()
  })

  it('cancels body decoding and rejects disposed-reader reuse', async () => {
    const body = deferred<string>(); const delayed = response(page())
    vi.spyOn(delayed, 'text').mockReturnValue(body.promise)
    const reader = createMemberRecordReader(vi.fn<typeof fetch>().mockResolvedValue(delayed))
    const pending = reader.readPage(scope); const assertion = expect(pending).rejects.toMatchObject({ code: 'aborted' })
    await Promise.resolve(); reader.dispose(); await assertion
    body.resolve(JSON.stringify(page())); await Promise.resolve()
    await expect(reader.readPage(scope)).rejects.toMatchObject({ code: 'closed' })
  })

  it('times out an ignored request without retrying', async () => {
    vi.useFakeTimers()
    const fetcher = vi.fn<typeof fetch>().mockReturnValue(new Promise(() => {}))
    const pending = createMemberRecordReader(fetcher).readPage(scope)
    const assertion = expect(pending).rejects.toMatchObject({ code: 'unavailable' })
    await vi.advanceTimersByTimeAsync(10000); await assertion
    expect(fetcher).toHaveBeenCalledTimes(1)
    expect(fetcher.mock.calls[0][1]?.signal?.aborted).toBe(true)
  })

  it('checks cancellation again as a decoded result crosses the final async return', async () => {
    const decoded = response(page())
    const reader = createMemberRecordReader(vi.fn<typeof fetch>().mockResolvedValue(decoded))
    vi.spyOn(decoded, 'text').mockImplementation(async () => {
      queueMicrotask(() => queueMicrotask(() => reader.cancel()))
      return JSON.stringify(page())
    })
    await expect(reader.readPage(scope)).rejects.toMatchObject({ code: 'aborted' })
  })

  it('copies request scope and returns an isolated immutable projection without storage or logs', async () => {
    for (const key of ['localStorage', 'sessionStorage']) vi.stubGlobal(key, new Proxy({}, { get() { throw new Error('Storage touched') } }))
    const logging = ['log', 'warn', 'error'].map(key => vi.spyOn(console, key as 'log').mockImplementation(() => {}))
    const source = page(); const caller = { ...scope }; const pending = deferred<Response>()
    const reader = createMemberRecordReader(vi.fn<typeof fetch>().mockReturnValue(pending.promise))
    const result = reader.readPage(caller); caller.member_id = id; pending.resolve(response(source))
    const accepted = await result
    source.items[0].disposition.state = 'accepted'
    expect(accepted).toEqual(page())
    expect(Object.isFrozen(accepted.items[0])).toBe(true)
    for (const spy of logging) expect(spy).not.toHaveBeenCalled()
  })
})
