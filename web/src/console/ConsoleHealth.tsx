import { useCallback, useEffect, useRef, useState } from 'react'

import { useConsoleRead } from './session'
import { hasGenuinelyVisibleGlyph, visibleOrFallback } from './visibleText'

// Wave P (issue 3748 Group 4) — Quiet Cockpit §8.4 Operator Console Health readout.
// Mirrors `ConsoleHealth` in `packages/spine/api/console_api.py`
// (`GET /api/console/health`): factual posture only — no health verdict, no
// invented threshold, zero PII. Mounted collapsed so zero fetches and zero
// controls appear until expanded. Surfaces HTTP 403 and 5xx/network/malformed
// JSON honestly inside the expanded card via `.escrefused` + Refresh without
// unmounting `<summary>` or dropping focus (DON'T 6, Ruling 140). Carries the
// single F5 `DRAFT, not locked` mark while unseated.

export type Seat = { handle: string; display_name?: string }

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
  | { kind: 'idle'; seat: string | null }
  | { kind: 'ready'; seat: string | null; openEpoch: number; refresh: symbol | null; data: ConsoleHealthSnapshot }
  | { kind: 'failed'; seat: string | null; openEpoch: number; refresh: symbol | null; message: string }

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

export function ConsoleHealth({ seat = null }: { seat?: Seat | null } = {}) {
  const read = useConsoleRead()
  const seatKey = seat ? seat.handle : null
  const [open, setOpen] = useState(false)
  const openRef = useRef(open)
  openRef.current = open
  const [openEpoch, setOpenEpoch] = useState(0)
  const [state, setState] = useState<HealthState>({ kind: 'idle', seat: seatKey })
  const [loading, setLoading] = useState(false)
  const [refresh, setRefresh] = useState<symbol | null>(null)
  const pendingRefresh = useRef<symbol | null>(null)
  const reqSeq = useRef(0)
  const unmounted = useRef(false)
  const prevSeatRef = useRef<string | null>(seatKey)
  const activeSeatRef = useRef<string | null>(seatKey)
  activeSeatRef.current = seatKey
  const statusRef = useRef<HTMLParagraphElement | null>(null)
  const failedRef = useRef<HTMLParagraphElement | null>(null)
  const refreshBtnRef = useRef<HTMLButtonElement | null>(null)

  useEffect(() => {
    unmounted.current = false
    return () => {
      unmounted.current = true
      reqSeq.current += 1
    }
  }, [])

  useEffect(() => {
    if (prevSeatRef.current !== seatKey) {
      prevSeatRef.current = seatKey
      reqSeq.current += 1
      pendingRefresh.current = null
      setState({ kind: 'idle', seat: seatKey })
      setLoading(false)
    }
    if (!open) {
      reqSeq.current += 1
      setLoading(false)
      return
    }
    const forSeat = seatKey
    const forOpenEpoch = openEpoch
    const seq = ++reqSeq.current
    // Only this read can carry the click to a result. A replacement read
    // runs after cleanup and cannot inherit that click, even on the same seat.
    const forRefresh = pendingRefresh.current === refresh ? refresh : null
    setLoading(true)
    read('/api/console/health')
      .then(async (r) => {
        if (unmounted.current || seq !== reqSeq.current || activeSeatRef.current !== forSeat) return
        if (!r.ok) {
          try {
            await throwRefusal(r, 'the console health read failed')
          } catch (err) {
            const raw = err instanceof Error ? err.message : ''
            throw new Error(visibleOrFallback(raw, `the console health read failed (${r.status})`))
          }
        }
        const body: unknown = await r.json().catch(() => null)
        if (unmounted.current || seq !== reqSeq.current || activeSeatRef.current !== forSeat) return
        if (!isConsoleHealth(body)) {
          setState({
            kind: 'failed',
            seat: forSeat,
            openEpoch: forOpenEpoch,
            refresh: forRefresh,
            message: 'the console health read answered with an incomplete record',
          })
          setLoading(false)
          return
        }
        setState({ kind: 'ready', seat: forSeat, openEpoch: forOpenEpoch, refresh: forRefresh, data: body })
        setLoading(false)
      })
      .catch((err: unknown) => {
        if (unmounted.current || seq !== reqSeq.current || activeSeatRef.current !== forSeat) return
        const raw = err instanceof Error ? err.message : ''
        setState({
          kind: 'failed',
          seat: forSeat,
          openEpoch: forOpenEpoch,
          refresh: forRefresh,
          message: visibleOrFallback(raw, 'the console health read failed'),
        })
        setLoading(false)
      })
    return () => {
      if (reqSeq.current === seq) reqSeq.current += 1
      if (pendingRefresh.current === forRefresh) pendingRefresh.current = null
    }
  }, [open, openEpoch, seatKey, refresh, read])

  const matchedState: HealthState = state.seat === seatKey
    ? state
    : { kind: 'idle', seat: seatKey }
  const settledForOpen = (matchedState.kind === 'ready' || matchedState.kind === 'failed')
    && matchedState.openEpoch === openEpoch

  useEffect(() => {
    if (loading || matchedState.kind === 'idle' || !settledForOpen) return
    // A previous result's passive effect may run after the next click.
    if (matchedState.refresh === null || matchedState.refresh !== pendingRefresh.current) return
    pendingRefresh.current = null
    const at = document.activeElement
    if (at && at !== document.body && at !== refreshBtnRef.current) return
    if (matchedState.kind === 'failed') {
      if (failedRef.current) failedRef.current.focus()
      else refreshBtnRef.current?.focus()
    } else if (statusRef.current && hasGenuinelyVisibleGlyph(statusRef.current.textContent || '')) {
      statusRef.current.focus()
    } else {
      refreshBtnRef.current?.focus()
    }
  }, [matchedState, loading, settledForOpen])

  const handleRefresh = useCallback(() => {
    const click = Symbol()
    pendingRefresh.current = click
    setRefresh(click)
  }, [])

  const data = settledForOpen && matchedState.kind === 'ready' ? matchedState.data : null
  const shownStatusNotice = !loading && settledForOpen && matchedState.kind === 'ready'
    && matchedState.refresh !== null && matchedState.refresh === refresh
    ? 'Console health refreshed.'
    : ''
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
          if (nextOpen === openRef.current) return
          openRef.current = nextOpen
          reqSeq.current += 1
          pendingRefresh.current = null
          setState({ kind: 'idle', seat: seatKey })
          setLoading(nextOpen)
          if (nextOpen) {
            setOpenEpoch((n) => n + 1)
          }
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
                ref={refreshBtnRef}
                disabled={loading}
                onClick={handleRefresh}
              >
                Refresh
              </button>
            </div>
            <p role="status" aria-live="polite" tabIndex={-1} ref={statusRef}>
              {shownStatusNotice}
            </p>
            {settledForOpen && matchedState.kind === 'failed' && (
              <p className="escrefused" role="status" tabIndex={-1} ref={failedRef}>
                <b>Console health could not be read</b>
                {` — ${matchedState.message}`}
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
