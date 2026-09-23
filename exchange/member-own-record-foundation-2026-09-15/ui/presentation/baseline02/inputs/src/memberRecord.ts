import type { MemberContext } from './reportSession'

export type MemberRecordScope = Readonly<Pick<NonNullable<MemberContext['member']>,
  'tenant_id' | 'member_id' | 'session_id'>>
export type RecordKind = 'reports' | 'notices'
export type SafeText = Readonly<{ availability: 'available'; text: string }
  | { availability: 'withheld' | 'unavailable'; text: null }>
export type ReportItem = Readonly<{
  report_id: string; received_at: string
  disposition: Readonly<{ state: 'recorded'; code: 'not_campus'; recorded_at: string; reason: SafeText }
    | { state: 'not_recorded' | 'unavailable'; code: null; recorded_at: null; reason: SafeText }>
}>
const lifecycles = ['dispatching', 'notice_active', 'withdrawn', 'rejected', 'expired', 'notice_resolved', 'unavailable'] as const
const channels = ['in_app', 'sms', 'push', 'email', 'voice', 'unavailable'] as const
const deliveryStates = ['queued', 'sending', 'dispatched', 'gateway_accepted', 'carrier_delivered',
  'confirmed_read', 'outcome_ambiguous', 'endpoint_suppressed', 'failed', 'unavailable'] as const
export type NoticeItem = Readonly<{
  notice_id: string; lifecycle: typeof lifecycles[number]; expires_at: string | null
  guidance: SafeText
  deliveries: readonly Readonly<{ channel: typeof channels[number]; state: typeof deliveryStates[number] }>[]
}>
type Envelope = Readonly<{
  version: 'member-record/v1'; scope: MemberRecordScope
  /** Entry creation/acceptance cutoff only; later state is read live. */
  pagination_cutoff: string
  /** Database clock before the page reads; not a simultaneous snapshot. */
  read_started_at: string
  coverage: 'retained_authorized_records'; next_cursor: string | null
}>
export type MemberRecordPage = Envelope & Readonly<
  { kind: 'reports'; items: readonly ReportItem[] } | { kind: 'notices'; items: readonly NoticeItem[] }>
export type ReadOptions = Readonly<{ kind?: RecordKind; cursor?: string; signal?: AbortSignal }>
type ErrorCode = 'session_required' | 'cursor_rejected' | 'invalid_request' | 'invalid_response'
  | 'unavailable' | 'aborted' | 'superseded' | 'closed'
export class MemberRecordReadError extends Error {
  constructor(readonly code: ErrorCode) { super('Member record read unavailable'); this.name = 'MemberRecordReadError' }
}
const uuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/
const cursorPattern = /^[A-Za-z0-9_-]{1,1024}$/
function fail(code: ErrorCode = 'invalid_response'): never { throw new MemberRecordReadError(code) }
function identity(value: unknown): string {
  if (typeof value !== 'string' || !uuid.test(value)) fail()
  return value
}
function object(value: unknown, keys: readonly string[]): Record<string, unknown> {
  if (!value || typeof value !== 'object' || Array.isArray(value)) fail()
  const entries = Object.keys(value)
  if (entries.length !== keys.length || entries.some(key => !keys.includes(key))) fail()
  return value as Record<string, unknown>
}
function oneOf<const T extends readonly string[]>(value: unknown, values: T): T[number] {
  if (typeof value !== 'string' || !values.includes(value)) fail()
  return value as T[number]
}
function timestamp(value: unknown): string {
  if (typeof value !== 'string') fail()
  const match = /^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2}):(\d{2})(?:\.(\d{1,6}))?(?:Z|\+00:00)$/.exec(value)
  if (!match) fail()
  const [year, month, day, hour, minute, second] = match.slice(1, 7).map(Number)
  const date = new Date(0)
  date.setUTCFullYear(year, month - 1, day)
  date.setUTCHours(hour, minute, second, 0)
  if (year < 1 || date.getUTCFullYear() !== year || date.getUTCMonth() !== month - 1
      || date.getUTCDate() !== day || date.getUTCHours() !== hour
      || date.getUTCMinutes() !== minute || date.getUTCSeconds() !== second) fail()
  // Compare UTC timestamps without losing the API's microseconds.
  return `${match.slice(1, 7).join('')}${(match[7] ?? '').padEnd(6, '0')}`
}
function safeText(value: unknown): SafeText {
  const v = object(value, ['availability', 'text'])
  const availability = oneOf(v.availability, ['available', 'withheld', 'unavailable'])
  if (availability !== 'available') {
    if (v.text !== null) fail()
    return Object.freeze({ availability, text: null })
  }
  if (typeof v.text !== 'string' || !v.text.trim()) fail()
  let points = 0
  for (const _ of v.text) if (++points > 20000) fail()
  return Object.freeze({ availability, text: v.text })
}
function reportItem(value: unknown, cutoff: string): ReportItem {
  const v = object(value, ['report_id', 'received_at', 'disposition'])
  const report_id = identity(v.report_id)
  if (timestamp(v.received_at) > cutoff) fail()
  const d = object(v.disposition, ['state', 'code', 'recorded_at', 'reason'])
  const state = oneOf(d.state, ['recorded', 'not_recorded', 'unavailable'])
  const reason = safeText(d.reason)
  let disposition: ReportItem['disposition']
  if (state === 'recorded') {
    if (d.code !== 'not_campus' || reason.availability !== 'withheld') fail()
    timestamp(d.recorded_at)
    disposition = Object.freeze({ state, code: 'not_campus', recorded_at: d.recorded_at as string, reason })
  } else {
    if (d.code !== null || d.recorded_at !== null || reason.availability !== 'unavailable') fail()
    disposition = Object.freeze({ state, code: null, recorded_at: null, reason })
  }
  return Object.freeze({ report_id, received_at: v.received_at as string, disposition })
}
function noticeItem(value: unknown): NoticeItem {
  const v = object(value, ['notice_id', 'lifecycle', 'expires_at', 'guidance', 'deliveries'])
  const notice_id = identity(v.notice_id)
  const lifecycle = oneOf(v.lifecycle, lifecycles)
  if (v.expires_at !== null) timestamp(v.expires_at)
  const guidance = safeText(v.guidance)
  if (lifecycle === 'unavailable' && guidance.availability !== 'unavailable') fail()
  if (!Array.isArray(v.deliveries) || v.deliveries.length > 6) fail()
  const deliveries = v.deliveries.map(value => {
    const d = object(value, ['channel', 'state'])
    const channel = oneOf(d.channel, channels), state = oneOf(d.state, deliveryStates)
    if ((channel === 'unavailable' && state !== 'unavailable')
        || (state === 'confirmed_read' && !['in_app', 'push', 'voice'].includes(channel))) fail()
    return Object.freeze({ channel, state })
  })
  return Object.freeze({ notice_id, lifecycle, expires_at: v.expires_at as string | null,
    guidance, deliveries: Object.freeze(deliveries) })
}
function readProjection(value: unknown, expected: MemberRecordScope, kind: RecordKind): MemberRecordPage {
  const v = object(value, ['version', 'scope', 'pagination_cutoff', 'read_started_at', 'coverage', 'kind', 'items', 'next_cursor'])
  if (v.version !== 'member-record/v1' || v.coverage !== 'retained_authorized_records' || v.kind !== kind) fail()
  const s = object(v.scope, ['tenant_id', 'member_id', 'session_id'])
  for (const key of ['tenant_id', 'member_id', 'session_id'] as const) if (identity(s[key]) !== expected[key]) fail()
  const cutoff = timestamp(v.pagination_cutoff)
  if (cutoff > timestamp(v.read_started_at)) fail()
  if (!Array.isArray(v.items) || v.items.length > 20) fail()
  if (v.next_cursor !== null && (typeof v.next_cursor !== 'string' || !cursorPattern.test(v.next_cursor))) fail()
  const envelope: Envelope = { version: 'member-record/v1', scope: expected,
    pagination_cutoff: v.pagination_cutoff as string, read_started_at: v.read_started_at as string,
    coverage: 'retained_authorized_records', next_cursor: v.next_cursor as string | null }
  if (kind === 'reports') {
    const items = v.items.map(value => reportItem(value, cutoff))
    if (new Set(items.map(i => i.report_id)).size !== items.length) fail()
    return Object.freeze({ ...envelope, kind, items: Object.freeze(items) })
  }
  const items = v.items.map(noticeItem)
  if (new Set(items.map(i => i.notice_id)).size !== items.length) fail()
  return Object.freeze({ ...envelope, kind, items: Object.freeze(items) })
}

/** Read-only transport, not authentication. Obtain expected scope from the
 * existing ready memberReporting context. The host must cancel on its pause or
 * scope change, discard old displayed data, and never reuse cursors across scope.
 * No records or identity are cached. Aborting cannot undo server-side auditing.
 */
export function createMemberRecordReader(transport: typeof fetch = (...args) => fetch(...args)) {
  let generation = 0
  let closed = false
  let cancelPending: ((code: ErrorCode) => void) | undefined
  function cancel() { ++generation; cancelPending?.('aborted') }
  return {
    cancel,
    dispose() { closed = true; cancel() },
    async readPage(expectedScope: MemberRecordScope, options: ReadOptions = {}): Promise<MemberRecordPage> {
      if (closed) fail('closed')
      const mine = ++generation
      cancelPending?.('superseded')
      let scope: MemberRecordScope
      const kind = options.kind ?? 'reports', cursor = options.cursor
      try {
        scope = Object.freeze({ tenant_id: identity(expectedScope.tenant_id.toLowerCase()),
          member_id: identity(expectedScope.member_id.toLowerCase()), session_id: identity(expectedScope.session_id.toLowerCase()) })
        if (!['reports', 'notices'].includes(kind)
            || (cursor !== undefined && (typeof cursor !== 'string' || !cursorPattern.test(cursor)))) fail()
      } catch { fail('invalid_request') }
      if (options.signal?.aborted) fail('aborted')
      const controller = new AbortController()
      let stop!: (code: ErrorCode) => void
      let stopped: ErrorCode | undefined
      const cancelled = new Promise<never>((_, reject) => {
        stop = code => {
          if (stopped) return
          stopped = code
          reject(new MemberRecordReadError(code))
          controller.abort()
        }
      })
      cancelPending = stop
      const abort = () => stop('aborted')
      options.signal?.addEventListener('abort', abort, { once: true })
      const timer = setTimeout(() => stop('unavailable'), 10000)
      function current() {
        if (stopped) fail(stopped)
        if (closed || mine !== generation) fail('superseded')
      }
      try {
        const work = (async () => {
          const query = new URLSearchParams({ kind })
          if (cursor !== undefined) query.set('cursor', cursor)
          const response = await transport(`/api/member/record?${query}`, {
            method: 'GET', credentials: 'same-origin', cache: 'no-store', redirect: 'error',
            headers: { Accept: 'application/json' }, signal: controller.signal,
          })
          current()
          if (response.redirected) fail()
          if (response.status !== 200) {
            const code = response.status === 401 ? 'session_required' : response.status === 409 ? 'cursor_rejected'
              : response.status === 422 ? 'invalid_request' : 'unavailable'
            fail(code)
          }
          if (response.headers.get('content-type')?.split(';')[0].trim().toLowerCase() !== 'application/json'
              || !response.headers.get('cache-control')?.split(',').some(part => part.trim().toLowerCase() === 'no-store')) fail()
          const body = await response.text()
          current()
          // Covers 20 × 20,000 code points even with six-character JSON
          // escapes, plus the closed envelope. Not a streaming memory bound.
          if (body.length > 3_000_000) fail()
          let value: unknown
          try { value = JSON.parse(body) } catch { fail() }
          const page = readProjection(value, scope, kind)
          current()
          return page
        })()
        const page = await Promise.race([work, cancelled])
        current()
        return page
      } catch (error) {
        if (error instanceof MemberRecordReadError) throw error
        fail('unavailable')
      } finally {
        clearTimeout(timer)
        options.signal?.removeEventListener('abort', abort)
        if (cancelPending === stop) cancelPending = undefined
      }
    },
  }
}
