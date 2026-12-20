import { useCallback, useEffect, useId, useRef, useState } from 'react'

import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, tagAuthError, useAct, useActed, useConsoleRead, useDraft,
  useInFlight, useRefusal,
} from './session'
import { visibleOrFallback } from './visibleText'

// Wave P (issue 3748 Group 4) — Campus-Wide Stale Tasks panel.
// Mirrors `GET /api/console/stale` (`packages/spine/escalation.py::read_stale_tasks`)
// and paired `POST /api/console/stale/{task_id}/resolve` (`console_api.py`).
// Mounted collapsed so zero fetches and zero form controls appear until
// expanded. Silently degrades (`return null`) on HTTP 403 for shield seats
// (Ruling 140 / `_forbid_shield_seat`); always renders amber `.escrefused` +
// Refresh on 5xx, network rejection, or malformed JSON (DON'T 6).
// Rows with `task_id === null` (e.g. `kind === "appeal_unanswered"`) render
// factual guidance pointing to the Open appeals panel with NO resolve form or
// hold button. Carries the single F5 `DRAFT, not locked` mark while unseated.

export type Seat = { handle: string; display_name?: string }

export type StaleTaskRow = {
  task_id: string | null
  card_id: string | null
  kind: string
  opened_at: string | null
  age_minutes: number | null
  appeal_id?: string | null
  held_by?: string | null
}

type StaleListing = { tasks: StaleTaskRow[] }

type StaleState =
  | { kind: 'idle' }
  | { kind: 'loading' }
  | { kind: 'forbidden' }
  | { kind: 'ready'; data: StaleListing }
  | { kind: 'failed'; message: string }

/** THE HOLD'S DURATION (§7.5): equal to `--dur-hold-sign` and every sibling's
 *  `HOLD_MS`; `test_console_design.py` holds them all equal to the token. */
export const HOLD_MS = 900

const SUPPRESS_CLICK_MS = 450

const CONFIRM = (label: string) => `Confirm: ${label.replace(/^Hold to /, '')}`
const CANCEL = 'Cancel'
const WEIGHT_RESOLVE = 'Closes this open stale clock and seals your reason under your name.'

type Named = { act: string; name: string; description: string }

const by = (seat: Seat) => seat.display_name || seat.handle

function safeId(v: unknown): v is string {
  if (typeof v !== 'string') return false
  const trimmed = v.trim()
  return trimmed.length > 0 && trimmed !== '.' && trimmed !== '..'
}

function isStaleTaskRow(v: unknown): v is StaleTaskRow {
  if (v === null || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  if (
    !Object.hasOwn(o, 'task_id')
    || !Object.hasOwn(o, 'card_id')
    || !Object.hasOwn(o, 'kind')
    || !Object.hasOwn(o, 'opened_at')
    || !Object.hasOwn(o, 'age_minutes')
  ) {
    return false
  }
  if (o.task_id !== null && !safeId(o.task_id)) return false
  if (o.card_id !== null && !safeId(o.card_id)) return false
  if (typeof o.kind !== 'string' || o.kind.trim().length === 0) return false
  if (
    o.opened_at !== null
    && (typeof o.opened_at !== 'string' || o.opened_at.trim().length === 0 || Number.isNaN(Date.parse(o.opened_at)))
  ) {
    return false
  }
  if (
    o.age_minutes !== null
    && (typeof o.age_minutes !== 'number' || !Number.isInteger(o.age_minutes))
  ) {
    return false
  }
  if (o.appeal_id !== undefined && o.appeal_id !== null && !safeId(o.appeal_id)) return false
  if (o.held_by !== undefined && o.held_by !== null && (typeof o.held_by !== 'string' || o.held_by.trim().length === 0)) {
    return false
  }
  return true
}

function isStaleListing(v: unknown): v is StaleListing {
  if (v === null || typeof v !== 'object' || Array.isArray(v)) return false
  const o = v as Record<string, unknown>
  if (!Array.isArray(o.tasks) || !o.tasks.every(isStaleTaskRow)) return false
  const seen = new Set<string>()
  for (const row of o.tasks) {
    if (row.task_id !== null) {
      if (seen.has(row.task_id)) return false
      seen.add(row.task_id)
    }
  }
  return true
}

function formatAgeMinutes(minutes: number): string {
  const mins = Math.max(0, minutes)
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  return `${Math.floor(hours / 24)}d`
}

const staleRowIds = (taskId: string) => ({
  who: `stale-task-who-${taskId}`,
  id: `stale-task-id-${taskId}`,
  meta: `stale-task-meta-${taskId}`,
  input: `stale-task-reason-${taskId}`,
  label: `stale-task-reason-label-${taskId}`,
  act: `stale-task-act-${taskId}`,
})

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

async function postResolve(
  url: string,
  payload: { reason: string },
  fallback: string,
  answer: (r: Response) => Response,
): Promise<void> {
  const r = answer(await fetch(url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  }))
  if (!r.ok) {
    try {
      await throwRefusal(r, fallback)
    } catch (err) {
      const raw = err instanceof Error ? err.message : ''
      const next = new Error(visibleOrFallback(raw, `${fallback} (${r.status})`))
      tagAuthError(next, r)
      throw next
    }
  }
}

/** Hardened hold + Issue 961 accessible confirm-step ceremony:
 *  - `onContextMenu={cancelHold}` + modifier-key guards on Space and Enter
 *  - Serialized `\u0000`-delimited `draftKey` cancellation (issue 3095)
 *  - Separate `sending` from `ready` so `.confirmstep` stays mounted mid-flight
 *    with Cancel/Escape/blur blocked; focus returns to hold button on 409/422
 *    and moves to top `<p role="status" tabIndex={-1}>` on 2xx
 *  - Time-bounded `SUPPRESS_CLICK_MS = 450` timestamp guard (zero extra
 *    `setTimeout`s) set on pointer commit & aborted pointer hold, cleared on
 *    fresh `pointerDown` and unmount. */
function HoldToSign({
  ready,
  sending,
  draftKey,
  label,
  small,
  weight,
  named,
  onCommit,
}: {
  ready: boolean
  sending: boolean
  draftKey?: string
  label: string
  small: string
  weight: string
  named: Named
  onCommit: () => Promise<boolean>
}) {
  const weightId = useId()
  const [holding, setHolding] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [localSending, setLocalSending] = useState(false)
  const busy = sending || localSending
  const confirmingRef = useRef(false)
  const inFlight = useRef(false)
  const sendingRef = useRef(busy)
  sendingRef.current = busy
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const holdSource = useRef<'pointer' | 'key' | null>(null)
  const suppressClickUntil = useRef<number>(0)
  const readyRef = useRef(ready)
  readyRef.current = ready
  const onCommitRef = useRef(onCommit)
  onCommitRef.current = onCommit
  const lastDraft = useRef(draftKey)
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const returnFocus = useRef(false)

  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    holdSource.current = null
    setHolding(false)
  }, [])

  const cancelHold = useCallback(() => {
    const wasPointerHold = holdSource.current === 'pointer' && timer.current !== null
    stop()
    if (wasPointerHold) {
      suppressClickUntil.current = Date.now() + SUPPRESS_CLICK_MS
    }
  }, [stop])

  useEffect(() => () => {
    suppressClickUntil.current = 0
    stop()
  }, [stop])

  useEffect(() => {
    if (!ready) {
      cancelHold()
      if (!inFlight.current && !sendingRef.current) {
        confirmingRef.current = false
        setConfirming(false)
      }
    }
  }, [ready, cancelHold])

  useEffect(() => {
    if (busy) stop()
  }, [busy, stop])

  useEffect(() => {
    if (lastDraft.current !== draftKey) {
      lastDraft.current = draftKey
      cancelHold()
      if (!inFlight.current && !sendingRef.current) {
        confirmingRef.current = false
        setConfirming(false)
      }
    }
  }, [draftKey, cancelHold])

  useEffect(() => {
    if (confirming) stepRef.current?.focus()
  }, [confirming])

  useEffect(() => {
    if (!busy && !ready) returnFocus.current = false
  }, [busy, ready])

  useEffect(() => {
    if (!returnFocus.current || confirming || busy || !ready) return
    returnFocus.current = false
    const at = document.activeElement
    if (at && at !== document.body && at !== control.current) return
    control.current?.focus()
  }, [ready, confirming, busy])

  function close(dismissed: boolean) {
    confirmingRef.current = false
    setConfirming(false)
    if (dismissed) {
      if (control.current && !control.current.disabled) {
        returnFocus.current = false
        control.current.focus()
      } else {
        returnFocus.current = true
      }
    } else {
      returnFocus.current = false
    }
  }

  async function send(fromConfirm: boolean): Promise<boolean> {
    if (inFlight.current || sendingRef.current) return false
    const atBefore = document.activeElement
    const hadFocusBefore = atBefore === control.current
      || Boolean(stepRef.current?.contains(atBefore))
    inFlight.current = true
    setLocalSending(true)
    let accepted = false
    try {
      accepted = await onCommitRef.current()
      return accepted
    } finally {
      inFlight.current = false
      setLocalSending(false)
      if (accepted) {
        if (confirmingRef.current) close(false)
        else returnFocus.current = false
      } else if (fromConfirm || confirmingRef.current) {
        const at = document.activeElement
        const stillHere = hadFocusBefore
          && (!at || at === document.body || stepRef.current?.contains(at) === true)
        if (confirmingRef.current) close(stillHere)
        else if (stillHere) returnFocus.current = true
      } else if (hadFocusBefore) {
        const at = document.activeElement
        if (!at || at === document.body || at === control.current) {
          returnFocus.current = true
        }
      }
    }
  }

  const commit = () => {
    const source = holdSource.current
    stop()
    if (!readyRef.current || inFlight.current || sendingRef.current) return
    if (source === 'pointer') {
      suppressClickUntil.current = Date.now() + SUPPRESS_CLICK_MS
    }
    void send(false)
  }

  function start(source: 'pointer' | 'key') {
    if (!readyRef.current || inFlight.current || sendingRef.current || timer.current !== null) {
      return
    }
    holdSource.current = source
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
  }

  function openStep() {
    if (!ready || confirming || inFlight.current || busy) return
    confirmingRef.current = true
    setConfirming(true)
  }

  async function confirm() {
    if (!readyRef.current || inFlight.current || sendingRef.current) return
    await send(true)
  }

  const confirmId = `${named.act}-confirm`
  const cancelId = `${named.act}-cancel`

  return (
    <div className="actrow">
      <button
        type="button"
        ref={control}
        id={named.act}
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready || busy}
        aria-labelledby={`${named.name} ${named.act}`}
        aria-describedby={`${named.description} ${weightId}`}
        onPointerDown={(ev) => {
          if (ev.button !== 0) return
          suppressClickUntil.current = 0
          start('pointer')
        }}
        onPointerUp={stop}
        onPointerLeave={cancelHold}
        onPointerCancel={cancelHold}
        onContextMenu={cancelHold}
        onClick={() => {
          if (suppressClickUntil.current > 0) {
            const suppressed = Date.now() <= suppressClickUntil.current
            suppressClickUntil.current = 0
            if (suppressed) return
          }
          openStep()
        }}
        onKeyDown={(ev) => {
          const noMod = !ev.ctrlKey && !ev.altKey && !ev.metaKey && !ev.shiftKey
          if (ev.key === 'Enter' && noMod) {
            ev.preventDefault()
            if (!ev.repeat) openStep()
          }
          if (ev.key === ' ' && !ev.repeat && noMod) {
            ev.preventDefault()
            start('key')
          }
        }}
        onKeyUp={(ev) => { if (ev.key === ' ') stop() }}
        onBlur={cancelHold}
      >
        {label}
        <small>{small}</small>
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      <p className="wnote" id={weightId}>{weight}</p>
      {confirming && (
        <div
          role="group"
          aria-labelledby={`${named.name} ${confirmId}`}
          aria-describedby={`${named.description} ${weightId}`}
          tabIndex={-1}
          ref={stepRef}
          className="confirmstep"
          onKeyDown={(ev) => {
            if (ev.key === 'Escape') {
              ev.preventDefault()
              if (!inFlight.current && !sendingRef.current) close(true)
            }
          }}
          onBlur={(ev) => {
            const next = ev.relatedTarget as Node | null
            if (inFlight.current || sendingRef.current) return
            if (!next || !stepRef.current?.contains(next)) close(false)
          }}
        >
          <small>{small}</small>{' '}
          <button
            type="button"
            className="fill"
            id={confirmId}
            aria-labelledby={`${named.name} ${confirmId}`}
            aria-describedby={`${named.description} ${weightId}`}
            disabled={!ready || busy}
            onClick={() => { void confirm() }}
          >
            {CONFIRM(label)}
          </button>{' '}
          <button
            type="button"
            className="quiet"
            id={cancelId}
            aria-labelledby={`${named.name} ${cancelId}`}
            disabled={busy}
            onClick={() => { if (!inFlight.current && !sendingRef.current) close(true) }}
          >
            {CANCEL}
          </button>
        </div>
      )}
    </div>
  )
}

function ResolveStaleAct({
  taskId,
  seat,
  nameIds,
  metaId,
  onMutationStart,
  onMutationEnd,
  onResolved,
}: {
  taskId: string
  seat: Seat
  nameIds: string
  metaId: string
  onMutationStart: () => void
  onMutationEnd: () => void
  onResolved: (taskId: string, message: string) => void
}) {
  const url = `/api/console/stale/${encodeURIComponent(taskId)}/resolve`
  const [reason, setReason] = useDraft(`stale:resolve:${taskId}`)
  const answer = useAct(setReason)
  const [sending, once] = useInFlight(url)
  const [refused, setRefused] = useRefusal(url)
  const ready = hasVisibleCharacter(reason)
  const ids = staleRowIds(taskId)

  async function submit(): Promise<boolean> {
    setRefused(null)
    onMutationStart()
    try {
      await postResolve(
        `/api/console/stale/${encodeURIComponent(taskId)}/resolve`,
        { reason },
        'the stale task resolution was refused',
        answer,
      )
      onResolved(taskId, `Stale clock ${taskId} resolved.`)
      return true
    } catch (err) {
      const raw = err instanceof Error ? err.message : ''
      const msg = visibleOrFallback(raw, 'the stale task resolution was refused')
      setRefused(msg, authEpochOf(err))
      return false
    } finally {
      onMutationEnd()
    }
  }

  async function commitOnce(): Promise<boolean> {
    let accepted = false
    await once(async () => {
      accepted = await submit()
    })
    return accepted
  }

  return (
    <div className="escact">
      <label className="reasonlabel" htmlFor={ids.input} id={ids.label}>
        What you did to answer this clock, in your words
      </label>
      <input
        id={ids.input}
        className="reasonin"
        value={reason}
        disabled={sending}
        aria-labelledby={`${nameIds} ${ids.label}`}
        aria-describedby={metaId}
        onChange={(ev) => { setRefused(null); setReason(ev.target.value) }}
      />
      <HoldToSign
        ready={ready}
        sending={sending}
        draftKey={`${taskId}\u0000${reason}`}
        label="Hold to answer this clock"
        small={`answered by ${by(seat)} · reason required · sealed`}
        weight={WEIGHT_RESOLVE}
        named={{ act: ids.act, name: nameIds, description: metaId }}
        onCommit={commitOnce}
      />
      {refused && (
        <p className="refused" role="status">
          {refused}
        </p>
      )}
    </div>
  )
}

function NonResolvableStaleRow({ row }: { row: StaleTaskRow }) {
  const isAppeal = row.kind === 'appeal_unanswered'
  return (
    <article className="esc">
      <div className="esckick">
        {isAppeal
          ? 'open appeal escalation · handle in Open appeals'
          : 'open clock · cannot be resolved here'}
      </div>
      <div className="escwho">{row.kind}</div>
      <div className="escmeta">
        {row.appeal_id && (
          <>
            appeal <span className="mono">{row.appeal_id}</span>
            {' · '}
          </>
        )}
        {row.card_id !== null
          ? <>card <span className="mono">{row.card_id}</span></>
          : 'no card'}
        {' · '}
        {row.held_by
          ? <>held by <span className="mono">{row.held_by}</span></>
          : 'unheld'}
        {' · '}
        {row.age_minutes !== null
          ? <>open <span className="mono">{formatAgeMinutes(row.age_minutes)}</span></>
          : 'age unknown'}
      </div>
      <p className="unsigned">
        {isAppeal
          ? 'This escalated appeal has no stale task to resolve here. Answer or take it over in the Open appeals panel.'
          : 'This entry has no stale task identifier and cannot be resolved through stale-task resolution.'}
      </p>
    </article>
  )
}

function ResolvableStaleRow({
  row,
  taskId,
  seat,
  onMutationStart,
  onMutationEnd,
  onResolved,
}: {
  row: StaleTaskRow
  taskId: string
  seat: Seat | null
  onMutationStart: () => void
  onMutationEnd: () => void
  onResolved: (taskId: string, message: string) => void
}) {
  const ids = staleRowIds(taskId)
  const nameIds = `${ids.who} ${ids.id}`

  return (
    <article className="esc">
      <div className="esckick">
        {row.kind === 'handoff_unconfirmed'
          ? 'open clock · handoff unconfirmed past cadence'
          : 'open clock · stale task'}
      </div>
      <div className="escwho" id={ids.who}>{row.kind}</div>
      <div className="escmeta" id={ids.meta}>
        <span className="mono" id={ids.id}>{taskId}</span>
        {' · '}
        {row.card_id !== null
          ? <>card <span className="mono">{row.card_id}</span></>
          : 'no card'}
        {' · '}
        {row.age_minutes !== null
          ? <>open <span className="mono">{formatAgeMinutes(row.age_minutes)}</span></>
          : 'age unknown'}
      </div>
      {seat ? (
        <ResolveStaleAct
          taskId={taskId}
          seat={seat}
          nameIds={nameIds}
          metaId={ids.meta}
          onMutationStart={onMutationStart}
          onMutationEnd={onMutationEnd}
          onResolved={onResolved}
        />
      ) : (
        <p className="unsigned">Sign in to answer this clock.</p>
      )}
    </article>
  )
}

export function StaleTasks({ seat = null }: { seat?: Seat | null }) {
  const read = useConsoleRead()
  const [acted, markActed] = useActed('stale-tasks')
  const [open, setOpen] = useState(false)
  const [state, setState] = useState<StaleState>({ kind: 'idle' })
  const [refreshSeq, setRefreshSeq] = useState(0)
  const [statusNotice, setStatusNotice] = useState('')
  const [activeMutations, setActiveMutations] = useState(0)
  const reqSeq = useRef(0)
  const unmounted = useRef(false)
  const focusTargetRef = useRef<'none' | 'status' | 'refresh'>('none')
  const sectionRef = useRef<HTMLElement | null>(null)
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
    read('/api/console/stale')
      .then(async (r) => {
        if (unmounted.current || seq !== reqSeq.current) return
        if (r.status === 403) {
          focusTargetRef.current = 'none'
          setState({ kind: 'forbidden' })
          return
        }
        if (!r.ok) {
          try {
            await throwRefusal(r, 'the stale tasks read failed')
          } catch (err) {
            const raw = err instanceof Error ? err.message : ''
            throw new Error(visibleOrFallback(raw, `the stale tasks read failed (${r.status})`))
          }
        }
        const body: unknown = await r.json().catch(() => null)
        if (unmounted.current || seq !== reqSeq.current) return
        if (!isStaleListing(body)) {
          setState({ kind: 'failed', message: 'the stale tasks read answered with an incomplete record' })
          return
        }
        setState({ kind: 'ready', data: body })
      })
      .catch((err: unknown) => {
        if (unmounted.current || seq !== reqSeq.current) return
        const raw = err instanceof Error ? err.message : ''
        setState({
          kind: 'failed',
          message: visibleOrFallback(raw, 'the stale tasks read failed'),
        })
      })
    return () => {
      if (reqSeq.current === seq) reqSeq.current += 1
    }
  }, [open, acted, refreshSeq, read])

  useEffect(() => {
    const target = focusTargetRef.current
    if (target === 'none') return
    if (state.kind !== 'ready' && state.kind !== 'failed') return
    focusTargetRef.current = 'none'
    const at = document.activeElement
    const insideOrLost = !at || at === document.body || Boolean(sectionRef.current?.contains(at))
    if (!insideOrLost) return
    if (target === 'status') {
      statusRef.current?.focus()
    } else if (state.kind === 'failed') {
      failedRef.current?.focus()
    } else {
      statusRef.current?.focus()
    }
  }, [state])

  const handleMutationStart = useCallback(() => {
    setActiveMutations((n) => n + 1)
  }, [])

  const handleMutationEnd = useCallback(() => {
    setActiveMutations((n) => Math.max(0, n - 1))
  }, [])

  const handleResolved = useCallback((_taskId: string, message: string) => {
    setStatusNotice(message)
    focusTargetRef.current = 'status'
    markActed()
  }, [markActed])

  const handleRefresh = useCallback(() => {
    if (activeMutations > 0) return
    setStatusNotice('')
    focusTargetRef.current = 'refresh'
    setRefreshSeq((n) => n + 1)
  }, [activeMutations])

  if (state.kind === 'forbidden') return null

  const loading = state.kind === 'loading'
  const tasks = state.kind === 'ready' ? state.data.tasks : null

  return (
    <section className="holds" aria-label="Campus-wide stale tasks" ref={sectionRef}>
      <details
        className="card esccard"
        open={open}
        onToggle={(ev) => {
          const nextOpen = ev.currentTarget.open
          if (!nextOpen) setStatusNotice('')
          setOpen(nextOpen)
        }}
      >
        <summary>Stale tasks</summary>
        {open && (
          <>
            <p className="exportnote">DRAFT, not locked</p>
            <div className="actrow">
              <button
                type="button"
                className="quiet"
                disabled={loading || activeMutations > 0}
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
                <b>Stale tasks could not be read</b>
                {` — ${state.message}`}
              </p>
            )}
            {tasks !== null && tasks.length === 0 && (
              <p className="esccalm">No open stale tasks across the campus.</p>
            )}
            {tasks !== null && tasks.length > 0 && (
              <div>
                <div className="escwhat">
                  {`${tasks.length} open stale ${tasks.length === 1 ? 'clock' : 'clocks'}`}
                </div>
                {tasks.map((row, idx) => (
                  row.task_id !== null ? (
                    <ResolvableStaleRow
                      key={`task:${row.task_id}`}
                      row={row}
                      taskId={row.task_id}
                      seat={seat}
                      onMutationStart={handleMutationStart}
                      onMutationEnd={handleMutationEnd}
                      onResolved={handleResolved}
                    />
                  ) : (
                    <NonResolvableStaleRow
                      key={row.appeal_id ? `appeal:${row.appeal_id}` : `unresolvable:${idx}`}
                      row={row}
                    />
                  )
                ))}
              </div>
            )}
          </>
        )}
      </details>
    </section>
  )
}
