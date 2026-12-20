import { useCallback, useEffect, useRef, useState } from 'react'

import { useConsoleRead } from './session'
import { visibleOrFallback } from './visibleText'

// Wave P (issue 3748 Group 4) — Quiet Cockpit §8.4 Operator Console Health readout.
// Mirrors `ConsoleHealth` in `packages/spine/api/console_api.py`
// (`GET /api/console/health`): factual posture only — no health verdict, no
// invented threshold, zero PII. Mounted collapsed so zero fetches and zero
// controls appear until expanded. Silently degrades (`return null`) on HTTP
// 403 for shield seats (Ruling 140 / `_forbid_shield_seat`); always renders
// amber `.escrefused` + Refresh on 5xx, network rejection, or malformed JSON
// (DON'T 6). Carries the single F5 `DRAFT, not locked` mark while unseated.

export type ConsoleHealthSnapshot = {
  db_reachable: boolean
  last_beat_at: string | null
  last_beat_age_seconds: number | null
  provider_breaker_open: boolean | null
  spend_ceiling_reached: boolean | null
  spend_this_month_usd: number | null
  mind: 'configured' | 'unconfigured'
}

type HealthState =
  | { kind: 'idle' }
  | { kind: 'loading' }
  | { kind: 'forbidden' }
  | { kind: 'ready'; data: ConsoleHealthSnapshot }
  | { kind: 'failed'; message: string }

const REQUIRED_KEYS = [
  'db_reachable',
  'last_beat_at',
  'last_beat_age_seconds',
  'provider_breaker_open',
  'spend_ceiling_reached',
  'spend_this_month_usd',
  'mind',
] as const

function isValidIsoTimestamp(v: unknown): v is string {
  return typeof v === 'string' && v.trim().length > 0 && !Number.isNaN(Date.parse(v))
}

function isConsoleHealth(v: unknown): v is ConsoleHealthSnapshot {
  if (v === null || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  for (const key of REQUIRED_KEYS) {
    if (!Object.hasOwn(o, key)) return false
  }
  if (typeof o.db_reachable !== 'boolean') return false
  if (o.mind !== 'configured' && o.mind !== 'unconfigured') return false
  if (o.last_beat_at !== null && !isValidIsoTimestamp(o.last_beat_at)) return false
  if (
    o.last_beat_age_seconds !== null
    && (typeof o.last_beat_age_seconds !== 'number' || !Number.isFinite(o.last_beat_age_seconds))
  ) {
    return false
  }
  if ((o.last_beat_at === null) !== (o.last_beat_age_seconds === null)) return false
  if (o.provider_breaker_open !== null && typeof o.provider_breaker_open !== 'boolean') return false
  if (o.spend_ceiling_reached !== null && typeof o.spend_ceiling_reached !== 'boolean') return false
  if (
    o.spend_this_month_usd !== null
    && (
      typeof o.spend_this_month_usd !== 'number'
      || !Number.isFinite(o.spend_this_month_usd)
      || o.spend_this_month_usd < 0
    )
  ) {
    return false
  }
  if (!o.db_reachable) {
    return (
      o.last_beat_at === null
      && o.last_beat_age_seconds === null
      && o.provider_breaker_open === null
      && o.spend_ceiling_reached === null
      && o.spend_this_month_usd === null
    )
  }
  return true
}

function formatBeatAge(seconds: number): string {
  const secs = Math.max(0, Math.round(seconds))
  if (secs < 60) return `${secs}s ago`
  const mins = Math.floor(secs / 60)
  if (mins < 60) return `${mins}m ago`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h ago`
  return `${Math.floor(hours / 24)}d ago`
}

async function throwRefusal(r: Response, fallback: string): Promise<never> {
  const parsed = await r.json().catch(() => null)
  const detail = typeof parsed?.detail === 'string'
    ? parsed.detail
    : parsed?.detail !== null
      && typeof parsed?.detail === 'object'
      && !Array.isArray(parsed.detail)
      && typeof (parsed.detail as { message?: unknown }).message === 'string'
      ? (parsed.detail as { message: string }).message
      : null
  throw new Error(detail || `${fallback} (${r.status})`)
}

export function ConsoleHealth() {
  const read = useConsoleRead()
  const [open, setOpen] = useState(false)
  const [state, setState] = useState<HealthState>({ kind: 'idle' })
  const [refreshSeq, setRefreshSeq] = useState(0)
  const [statusNotice, setStatusNotice] = useState('')
  const reqSeq = useRef(0)
  const unmounted = useRef(false)
  const refreshedByUser = useRef(false)
  const statusRef = useRef<HTMLParagraphElement | null>(null)
  const failedRef = useRef<HTMLParagraphElement | null>(null)

  useEffect(() => {
    unmounted.current = false
    return () => {
      unmounted.current = true
      reqSeq.current += 1
    }
  }, [])

  useEffect(() => {
    if (!open) {
      reqSeq.current += 1
      return
    }
    const seq = ++reqSeq.current
    setState({ kind: 'loading' })
    read('/api/console/health')
      .then(async (r) => {
        if (unmounted.current || seq !== reqSeq.current) return
        if (r.status === 403) {
          refreshedByUser.current = false
          setState({ kind: 'forbidden' })
          return
        }
        if (!r.ok) {
          try {
            await throwRefusal(r, 'the console health read failed')
          } catch (err) {
            const raw = err instanceof Error ? err.message : ''
            throw new Error(visibleOrFallback(raw, `the console health read failed (${r.status})`))
          }
        }
        const body: unknown = await r.json().catch(() => null)
        if (unmounted.current || seq !== reqSeq.current) return
        if (!isConsoleHealth(body)) {
          setStatusNotice('')
          setState({ kind: 'failed', message: 'the console health read answered with an incomplete record' })
          return
        }
        if (refreshedByUser.current) {
          setStatusNotice('Console health refreshed.')
        }
        setState({ kind: 'ready', data: body })
      })
      .catch((err: unknown) => {
        if (unmounted.current || seq !== reqSeq.current) return
        const raw = err instanceof Error ? err.message : ''
        setStatusNotice('')
        setState({
          kind: 'failed',
          message: visibleOrFallback(raw, 'the console health read failed'),
        })
      })
    return () => {
      if (reqSeq.current === seq) reqSeq.current += 1
    }
  }, [open, refreshSeq, read])

  useEffect(() => {
    if (!refreshedByUser.current) return
    if (state.kind !== 'ready' && state.kind !== 'failed') return
    refreshedByUser.current = false
    const at = document.activeElement
    if (at && at !== document.body) return
    if (state.kind === 'failed') {
      failedRef.current?.focus()
    } else {
      statusRef.current?.focus()
    }
  }, [state])

  const handleRefresh = useCallback(() => {
    refreshedByUser.current = true
    setRefreshSeq((n) => n + 1)
  }, [])

  if (state.kind === 'forbidden') return null

  const loading = state.kind === 'loading'
  const data = state.kind === 'ready' ? state.data : null
  const spendNotRead = data !== null
    && data.spend_this_month_usd === null
    && data.spend_ceiling_reached === null
  const spendWarn = data !== null && (
    spendNotRead
    || data.spend_ceiling_reached === true
    || data.spend_ceiling_reached === null
    || data.spend_this_month_usd === null
  )

  return (
    <section className="holds" aria-label="Console health">
      <details
        className="card esccard"
        open={open}
        onToggle={(ev) => {
          const nextOpen = ev.currentTarget.open
          if (!nextOpen) setStatusNotice('')
          setOpen(nextOpen)
        }}
      >
        <summary>Console health</summary>
        {open && (
          <>
            <p className="exportnote">DRAFT, not locked</p>
            <div className="actrow">
              <button
                type="button"
                className="quiet"
                disabled={loading}
                onClick={handleRefresh}
              >
                Refresh
              </button>
            </div>
            <p role="status" aria-live="polite" tabIndex={-1} ref={statusRef}>
              {statusNotice}
            </p>
            {state.kind === 'failed' && (
              <p className="escrefused" role="status" tabIndex={-1} ref={failedRef}>
                <b>Console health could not be read</b>
                {` — ${state.message}`}
              </p>
            )}
            {data && (
              <div>
                <div className="kv">
                  <span className="k">Database</span>
                  <span className={data.db_reachable ? 'v mono' : 'v mono warn'}>
                    {data.db_reachable ? 'reachable' : 'not reachable'}
                  </span>
                </div>
                <div className="kv">
                  <span className="k">Last worker beat</span>
                  {!data.db_reachable ? (
                    <span className="v warn">not read</span>
                  ) : data.last_beat_at === null || data.last_beat_age_seconds === null ? (
                    <span className="v">none recorded</span>
                  ) : (
                    <span className="v mono">
                      {`${formatBeatAge(data.last_beat_age_seconds)} · ${data.last_beat_at}`}
                    </span>
                  )}
                </div>
                <div className="kv">
                  <span className="k">Provider breaker</span>
                  {data.provider_breaker_open === null ? (
                    <span className="v warn">not read</span>
                  ) : data.provider_breaker_open ? (
                    <span className="v warn">open (understanding degraded)</span>
                  ) : (
                    <span className="v mono">closed</span>
                  )}
                </div>
                <div className="kv">
                  <span className="k">Model spend (UTC month)</span>
                  {spendNotRead ? (
                    <span className="v warn">not read</span>
                  ) : (
                    <span className={spendWarn ? 'v warn' : 'v mono'}>
                      {data.spend_this_month_usd !== null
                        ? `$${data.spend_this_month_usd.toFixed(2)} token-priced estimate`
                        : 'amount not read'}
                      {' · '}
                      {data.spend_ceiling_reached === true
                        ? 'ceiling reached (abstaining)'
                        : data.spend_ceiling_reached === false
                          ? 'under ceiling'
                          : 'ceiling not read'}
                    </span>
                  )}
                </div>
                <div className="kv">
                  <span className="k">Understanding mind</span>
                  <span className="v mono">{data.mind}</span>
                </div>
                <p className="escmeta">
                  Factual posture only — no health verdict or threshold is computed here. Token-priced spend is an estimate from recorded token counts, never an invoice.
                </p>
              </div>
            )}
          </>
        )}
      </details>
    </section>
  )
}
