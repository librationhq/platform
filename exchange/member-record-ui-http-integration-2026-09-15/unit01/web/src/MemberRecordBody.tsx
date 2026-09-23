import { useEffect, useId, useMemo, useRef, useState } from 'react'
import { createMemberRecordReader, MemberRecordReadError } from './memberRecord'
import type { MemberRecordPage, MemberRecordScope, NoticeItem, RecordKind, ReportItem } from './memberRecord'

type Props = { scope: MemberRecordScope; transport?: typeof fetch }
type Query = { kind: RecordKind; cursor?: string }
type Result = { query: Query; page: MemberRecordPage } | { query: Query; error: MemberRecordReadError['code'] }

// Prospective body only. The authenticated host must unmount on every context
// pause/uncertainty, not just on a changed identity. No host authority is added.
// All interface wording below awaits its applicable review/enactment.
export function MemberRecordBody({ scope, transport }: Props) {
  const key = JSON.stringify([scope.tenant_id, scope.member_id, scope.session_id])
  return <MountedRecord key={key} scope={scope} transport={transport} />
}

function MountedRecord({ scope, transport }: Props) {
  const expected = useMemo(() => Object.freeze({ tenant_id: scope.tenant_id,
    member_id: scope.member_id, session_id: scope.session_id }),
  [scope.tenant_id, scope.member_id, scope.session_id])
  const reader = useRef<ReturnType<typeof createMemberRecordReader> | null>(null)
  const [query, setQuery] = useState<Query>({ kind: 'reports' })
  const [result, setResult] = useState<Result | null>(null)
  const headingId = useId()
  const status = useRef<HTMLDivElement>(null)

  useEffect(() => {
    // Create during effect setup so StrictMode cleanup/replay owns a fresh
    // reader; a disposed render-time singleton could never resume safely.
    const owned = createMemberRecordReader(transport)
    reader.current = owned
    return () => {
      owned.dispose()
      if (reader.current === owned) reader.current = null
    }
  }, [transport])

  useEffect(() => {
    const owned = reader.current!
    let active = true
    setResult(null)
    void owned.readPage(expected, query).then(page => {
      if (!active) return
      const matches = (['tenant_id', 'member_id', 'session_id'] as const)
        .every(key => page.scope[key] === expected[key].toLowerCase())
      setResult(matches && page.kind === query.kind
        ? { query, page } : { query, error: 'invalid_response' })
    }, error => {
      if (active) setResult({ query, error: error instanceof MemberRecordReadError ? error.code : 'unavailable' })
    })
    return () => { active = false; owned.cancel() }
  }, [expected, query, transport])

  // A changed query removes old records during render, before its read effect.
  // Scope replacement remounts this whole owner before any old page can render.
  const current = result?.query === query ? result : null
  const page = current && 'page' in current ? current.page : null
  const error = current && 'error' in current ? current.error : null
  const loading = current === null
  const count = page?.items.length ?? 0
  const message = loading ? `Loading ${query.kind}…` : error ? errorMessage(error)
    : count === 0 ? `No ${query.kind} on this page.`
      : `${count} ${count === 1 ? query.kind.slice(0, -1) : query.kind} on this page.`
  function recoverRemovedControl(button: HTMLButtonElement) {
    // Synchronous recovery for a control this action removes. Completion never
    // moves focus, so later choices elsewhere in the page remain the person's.
    if (document.activeElement === button) status.current?.focus({ preventScroll: true })
  }
  return (
    <section aria-labelledby={headingId}>
      <h1 id={headingId}>Your retained record</h1>
      <div role="group" aria-label="Record type">
        <button type="button" aria-pressed={query.kind === 'reports'} onClick={() => setQuery({ kind: 'reports' })}>Reports</button>
        <button type="button" aria-pressed={query.kind === 'notices'} onClick={() => setQuery({ kind: 'notices' })}>Notices</button>
      </div>
      <button type="button" onClick={() => setQuery({ kind: query.kind })}>Refresh newest</button>
      <div ref={status} tabIndex={-1} role="status" aria-live="polite" aria-atomic="true">{message}</div>
      {error && !['session_required', 'cursor_rejected', 'invalid_request', 'closed'].includes(error) && (
        <button type="button" onClick={event => {
          recoverRemovedControl(event.currentTarget)
          setQuery({ ...query })
        }}>Try again</button>
      )}
      <div aria-busy={loading}>
        {page && <>
          <details>
            <summary>About this page</summary>
            <p>The entry cutoff limits which received reports or created notices are included in this page sequence.</p>
            <p>Entry cutoff: <RecordedTime value={page.pagination_cutoff} />.</p>
            <p>Exact entry cutoff: <code>{page.pagination_cutoff}</code>.</p>
            <p>Read started: <RecordedTime value={page.read_started_at} />. Later status can change between pages.</p>
            <p>Exact read start: <code>{page.read_started_at}</code>.</p>
            <p>Refresh newest starts again from the newest available page.</p>
          </details>
          {page.kind === 'reports' ? <ol aria-label="Reports on this page">
            {page.items.map(item => <ReportEntry key={item.report_id} item={item} />)}
          </ol> : <ol aria-label="Notices on this page">
            {page.items.map(item => <NoticeEntry key={item.notice_id} item={item} />)}
          </ol>}
          {page.next_cursor !== null && <button type="button" onClick={event => {
            recoverRemovedControl(event.currentTarget)
            setQuery({ kind: query.kind, cursor: page.next_cursor! })
          }}>Next page</button>}
        </>}
      </div>
    </section>
  )
}

// The current interface is English. Use an explicit locale and UTC so a
// browser's language or timezone never changes the displayed calendar date.
// Exact API precision remains in dateTime attributes and optional details.
const dateFormat = new Intl.DateTimeFormat('en-GB', {
  day: 'numeric', month: 'long', year: 'numeric', timeZone: 'UTC',
})
const clockFormat = new Intl.DateTimeFormat('en-GB', {
  hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23', timeZone: 'UTC',
})
function RecordedTime({ value, dateOnly = false }: { value: string; dateOnly?: boolean }) {
  const date = new Date(value)
  return <time dateTime={value}>{dateFormat.format(date)}{!dateOnly && ` at ${clockFormat.format(date)} UTC`}</time>
}

function ReportEntry({ item }: { item: ReportItem }) {
  const disposition = item.disposition
  return <li>
    <h2>Report received <RecordedTime value={item.received_at} dateOnly /></h2>
    <p>Received: <RecordedTime value={item.received_at} />.</p>
    <p><strong>Disposition: </strong><span>{disposition.state === 'recorded' ? 'Not campus-related.'
      : disposition.state === 'not_recorded' ? 'No disposition recorded.' : 'Disposition unavailable.'}</span></p>
    {disposition.state === 'recorded' && <p>Disposition recorded: <RecordedTime value={disposition.recorded_at} />.</p>}
    <p>{disposition.reason.availability === 'withheld' ? 'Reason withheld.' : 'Reason unavailable.'}</p>
    <details>
      <summary>Report details</summary>
      <p>Report reference: <code>{item.report_id}</code>.</p>
      <p>Exact received time: <code>{item.received_at}</code>.</p>
      {disposition.state === 'recorded' && <p>Exact disposition time: <code>{disposition.recorded_at}</code>.</p>}
    </details>
  </li>
}

const lifecycleLabels: Record<NoticeItem['lifecycle'], string> = {
  dispatching: 'dispatching', notice_active: 'active', withdrawn: 'withdrawn', rejected: 'rejected',
  expired: 'expired', notice_resolved: 'resolved', unavailable: 'unavailable',
}
const channelLabels: Record<NoticeItem['deliveries'][number]['channel'], string> = {
  in_app: 'In-app', sms: 'SMS', push: 'Push', email: 'Email', voice: 'Voice', unavailable: 'Channel unavailable',
}
const deliveryLabels: Record<NoticeItem['deliveries'][number]['state'], string> = {
  queued: 'Queued', sending: 'Sending', dispatched: 'Dispatched', gateway_accepted: 'Accepted by gateway',
  carrier_delivered: 'Carrier delivery recorded', confirmed_read: 'Read confirmation recorded',
  outcome_ambiguous: 'Outcome unclear', endpoint_suppressed: 'Delivery suppressed', failed: 'Failed', unavailable: 'Unavailable',
}
function NoticeEntry({ item }: { item: NoticeItem }) {
  const lifecycle = lifecycleLabels[item.lifecycle]
  return <li>
    <h2>Recorded notice — {lifecycle}</h2>
    <p>Recorded lifecycle: {lifecycle}.</p>
    <p>{item.expires_at ? <>Recorded expiry: <RecordedTime value={item.expires_at} />.</> : 'No expiry recorded.'}</p>
    <h3>Recorded guidance — {lifecycle}</h3>
    {item.guidance.availability === 'available'
      ? <p style={{ whiteSpace: 'pre-wrap' }}>{item.guidance.text}</p>
      : <p>{item.guidance.availability === 'withheld' ? 'Guidance withheld.' : 'Guidance unavailable.'}</p>}
    <h3>Delivery states</h3>
    {item.deliveries.length === 0 ? <p>No delivery state is available on this page.</p>
      : <ul>{item.deliveries.map((delivery, index) => <li key={index}>
        {channelLabels[delivery.channel]}: {deliveryLabels[delivery.state]}
      </li>)}</ul>}
    <details>
      <summary>Notice details</summary>
      <p>Notice reference: <code>{item.notice_id}</code>.</p>
      {item.expires_at && <p>Exact recorded expiry: <code>{item.expires_at}</code>.</p>}
    </details>
  </li>
}

function errorMessage(code: MemberRecordReadError['code']): string {
  if (code === 'session_required') return 'Records require a current member session.'
  if (code === 'cursor_rejected') return 'This record page is unavailable. Refresh to load the newest page.'
  if (code === 'invalid_request') return 'This record view could not be requested.'
  if (code === 'invalid_response') return 'This record view could not be verified.'
  if (code === 'closed') return 'This record view is closed.'
  return 'Records are unavailable. Try again.'
}
