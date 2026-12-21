import { useCallback, useEffect, useId, useRef, useState } from 'react'
import type { PointerEvent as ReactPointerEvent } from 'react'

import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, tagAuthError, useAct, useActed, useConsoleRead, useDraft,
  useInFlight, useRefusal,
} from './session'
import { hasGenuinelyVisibleGlyph, visibleOrFallback } from './visibleText'

// Wave P (issue 3748 Group 4) — Campus-Wide Stale Tasks panel.
// Mirrors `GET /api/console/stale` (`packages/spine/escalation.py::read_stale_tasks`)
// and paired `POST /api/console/stale/{task_id}/resolve` (`console_api.py`).
// Mounted collapsed so zero fetches and zero form controls appear until
// expanded. Surfaces HTTP 403 and 5xx/network/malformed JSON honestly inside
// the expanded card via `.escrefused` + Refresh while withholding operational
// rows and acts (DON'T 6, Ruling 140). Rows with `task_id === null` (e.g.
// `kind === "appeal_unanswered"`) render factual guidance pointing to the Open
// appeals panel with NO resolve form or hold button. Carries the single F5
// `DRAFT, not locked` mark while unseated.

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
  | { kind: 'idle'; seat: string | null }
  | { kind: 'ready'; seat: string | null; acted: number; localFiltered?: boolean; data: StaleListing }
  | { kind: 'failed'; seat: string | null; message: string }

type StatusNotice = { seat: string | null; text: string }
type PanelRefusal = { seat: string | null; taskId: string; message: string }

type MutationToken = { seat: string | null; gen: number }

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

function pointerIdOf(ev: { pointerId?: number }): number {
  return typeof ev.pointerId === 'number' ? ev.pointerId : 0
}

function isSecondaryPointer(ev: ReactPointerEvent<HTMLButtonElement>): boolean {
  const isSyntheticDefault = ev.isTrusted === false
    && !ev.pointerType
    && (!ev.pointerId || ev.pointerId === 0)
  return ev.button !== 0
    || (ev.isPrimary === false && !isSyntheticDefault)
    || ev.ctrlKey
    || ev.altKey
    || ev.metaKey
    || ev.shiftKey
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

async function assertResolveOk(
  r: Response,
  fallback: string,
  onStatus?: (status: number) => void,
): Promise<void> {
  if (!r.ok) {
    onStatus?.(r.status)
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
 *  - `onContextMenu={cancelHold}` + modifier-key guards on Space, Enter, Click
 *  - Space key-repeat `preventDefault` + Firefox Space-keyup click drain
 *  - Primary-pointer & `pointerId`-isolated tracking with capture-phase window
 *    release (`Order A`/`Order B`), off-window `blur`/`visibilitychange`, and
 *    dragged-off `pointerLeave` cleanup (zero extra `setTimeout`s)
 *  - Serialized `\u0000`-delimited `draftKey` cancellation (issue 3095)
 *  - Separate `sending` from `ready` so `.confirmstep` stays mounted mid-flight
 *    with Cancel/Escape/blur blocked; focus returns to hold button on 409/422
 *    (including Safari `<input>` focus loss) and moves to top status on 2xx. */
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
  const activePointerIdRef = useRef<number | null>(null)
  const committedPointerIdRef = useRef<number | null>(null)
  const keyHoldActiveRef = useRef(false)
  const keyHoldCommittedRef = useRef(false)
  const suppressClickUntil = useRef<number>(0)
  const windowCleanupRef = useRef<(() => void) | null>(null)
  const holdCancelCleanupRef = useRef<(() => void) | null>(null)
  const readyRef = useRef(ready)
  readyRef.current = ready
  const onCommitRef = useRef(onCommit)
  onCommitRef.current = onCommit
  const lastDraft = useRef(draftKey)
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const returnFocus = useRef(false)

  const detachHoldCancelListeners = useCallback(() => {
    if (holdCancelCleanupRef.current) {
      holdCancelCleanupRef.current()
      holdCancelCleanupRef.current = null
    }
  }, [])

  const detachWindowListeners = useCallback(() => {
    if (windowCleanupRef.current) {
      windowCleanupRef.current()
      windowCleanupRef.current = null
    }
  }, [])

  const maybeDetachWindowListeners = useCallback(() => {
    if (
      activePointerIdRef.current === null
      && committedPointerIdRef.current === null
      && !keyHoldActiveRef.current
      && !keyHoldCommittedRef.current
    ) {
      detachWindowListeners()
    }
  }, [detachWindowListeners])

  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    holdSource.current = null
    detachHoldCancelListeners()
    setHolding(false)
  }, [detachHoldCancelListeners])

  const cancelHold = useCallback(() => {
    const wasPointerHold = holdSource.current === 'pointer' && timer.current !== null
    stop()
    activePointerIdRef.current = null
    keyHoldActiveRef.current = false
    maybeDetachWindowListeners()
    if (wasPointerHold) {
      suppressClickUntil.current = Date.now() + SUPPRESS_CLICK_MS
    }
  }, [stop, maybeDetachWindowListeners])

  const attachHoldCancelListeners = useCallback(() => {
    detachHoldCancelListeners()
    const onHoldNavCancel = () => {
      activePointerIdRef.current = null
      keyHoldActiveRef.current = false
      stop()
      maybeDetachWindowListeners()
    }
    const onHoldVisibility = () => {
      if (document.hidden || document.visibilityState === 'hidden') onHoldNavCancel()
    }
    const onHoldViewportCancel = () => {
      cancelHold()
    }
    document.addEventListener('visibilitychange', onHoldVisibility)
    window.addEventListener('pagehide', onHoldNavCancel)
    window.addEventListener('popstate', onHoldNavCancel)
    window.addEventListener('scroll', onHoldViewportCancel, true)
    window.addEventListener('resize', onHoldViewportCancel)
    holdCancelCleanupRef.current = () => {
      document.removeEventListener('visibilitychange', onHoldVisibility)
      window.removeEventListener('pagehide', onHoldNavCancel)
      window.removeEventListener('popstate', onHoldNavCancel)
      window.removeEventListener('scroll', onHoldViewportCancel, true)
      window.removeEventListener('resize', onHoldViewportCancel)
    }
  }, [detachHoldCancelListeners, stop, maybeDetachWindowListeners, cancelHold])

  const handleCommittedRelease = useCallback((releasedOnControl: boolean) => {
    committedPointerIdRef.current = null
    maybeDetachWindowListeners()
    const isBusyOrDisabled = inFlight.current
      || sendingRef.current
      || !readyRef.current
      || Boolean(control.current?.disabled)
    if (isBusyOrDisabled || !releasedOnControl) {
      // Order A (released while disabled/busy) or off-button release:
      // browser synthesizes no click, so clear suppression immediately.
      suppressClickUntil.current = 0
    } else {
      // Order B (released on re-enabled button after commit settled):
      // arm suppression at release time so trailing compat click is drained.
      suppressClickUntil.current = Date.now() + SUPPRESS_CLICK_MS
    }
  }, [maybeDetachWindowListeners])

  const handleKeySpaceRelease = useCallback((releasedOnControl: boolean) => {
    const wasCommitted = keyHoldCommittedRef.current
    keyHoldActiveRef.current = false
    keyHoldCommittedRef.current = false
    stop()
    maybeDetachWindowListeners()
    if (wasCommitted) {
      const isBusyOrDisabled = inFlight.current
        || sendingRef.current
        || !readyRef.current
        || Boolean(control.current?.disabled)
      suppressClickUntil.current = isBusyOrDisabled || !releasedOnControl
        ? 0
        : Date.now() + SUPPRESS_CLICK_MS
    }
  }, [stop, maybeDetachWindowListeners])

  const attachWindowListeners = useCallback(() => {
    detachWindowListeners()
    const onWinPointerUp = (ev: PointerEvent) => {
      const pid = pointerIdOf(ev)
      if (activePointerIdRef.current !== null) {
        if (pid !== activePointerIdRef.current) return
        activePointerIdRef.current = null
        maybeDetachWindowListeners()
        stop()
        return
      }
      if (committedPointerIdRef.current !== null) {
        if (pid !== committedPointerIdRef.current) return
        const releasedOutside = ev.target instanceof Node
          && control.current !== null
          && !control.current.contains(ev.target)
        handleCommittedRelease(!releasedOutside)
      }
    }
    const onWinPointerCancel = (ev: PointerEvent) => {
      const pid = pointerIdOf(ev)
      if (activePointerIdRef.current !== null) {
        if (pid !== activePointerIdRef.current) return
        cancelHold()
        return
      }
      if (committedPointerIdRef.current !== null) {
        if (pid !== committedPointerIdRef.current) return
        committedPointerIdRef.current = null
        maybeDetachWindowListeners()
        suppressClickUntil.current = 0
      }
    }
    const onWinKeyUp = (ev: KeyboardEvent) => {
      if (ev.key !== ' ') return
      if (!keyHoldActiveRef.current && !keyHoldCommittedRef.current) return
      const releasedOutside = ev.target instanceof Node
        && control.current !== null
        && !control.current.contains(ev.target)
      if (!releasedOutside) ev.preventDefault()
      handleKeySpaceRelease(!releasedOutside)
    }
    const onOffWindow = (ev?: Event) => {
      if (ev && ev.type === 'blur' && ev.target !== ev.currentTarget) return
      keyHoldActiveRef.current = false
      keyHoldCommittedRef.current = false
      if (activePointerIdRef.current !== null) {
        cancelHold()
      }
      committedPointerIdRef.current = null
      suppressClickUntil.current = 0
      detachWindowListeners()
    }
    const onVisibilityChange = () => {
      if (document.hidden || document.visibilityState === 'hidden') onOffWindow()
    }
    window.addEventListener('pointerup', onWinPointerUp, true)
    window.addEventListener('pointercancel', onWinPointerCancel, true)
    window.addEventListener('keyup', onWinKeyUp, true)
    window.addEventListener('blur', onOffWindow)
    window.addEventListener('pagehide', onOffWindow)
    window.addEventListener('popstate', onOffWindow)
    document.addEventListener('visibilitychange', onVisibilityChange)
    windowCleanupRef.current = () => {
      window.removeEventListener('pointerup', onWinPointerUp, true)
      window.removeEventListener('pointercancel', onWinPointerCancel, true)
      window.removeEventListener('keyup', onWinKeyUp, true)
      window.removeEventListener('blur', onOffWindow)
      window.removeEventListener('pagehide', onOffWindow)
      window.removeEventListener('popstate', onOffWindow)
      document.removeEventListener('visibilitychange', onVisibilityChange)
    }
  }, [detachWindowListeners, maybeDetachWindowListeners, stop, cancelHold, handleCommittedRelease, handleKeySpaceRelease])

  useEffect(() => () => {
    detachWindowListeners()
    activePointerIdRef.current = null
    committedPointerIdRef.current = null
    keyHoldActiveRef.current = false
    keyHoldCommittedRef.current = false
    suppressClickUntil.current = 0
    stop()
  }, [stop, detachWindowListeners])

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
      || Boolean(control.current?.closest('.escact')?.contains(atBefore))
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
    const pid = activePointerIdRef.current
    activePointerIdRef.current = null
    stop()
    if (!readyRef.current || inFlight.current || sendingRef.current) {
      maybeDetachWindowListeners()
      return
    }
    if (source === 'pointer') {
      committedPointerIdRef.current = pid !== null ? pid : 0
      suppressClickUntil.current = Date.now() + SUPPRESS_CLICK_MS
    } else if (source === 'key' && keyHoldActiveRef.current) {
      keyHoldCommittedRef.current = true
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
    attachHoldCancelListeners()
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
          if (isSecondaryPointer(ev)) return
          if (timer.current !== null || activePointerIdRef.current !== null) return
          committedPointerIdRef.current = null
          keyHoldActiveRef.current = false
          keyHoldCommittedRef.current = false
          suppressClickUntil.current = 0
          detachWindowListeners()
          if (!readyRef.current || inFlight.current || sendingRef.current) return
          activePointerIdRef.current = pointerIdOf(ev)
          attachWindowListeners()
          start('pointer')
        }}
        onPointerUp={(ev) => {
          const pid = pointerIdOf(ev)
          if (activePointerIdRef.current !== null) {
            if (pid !== activePointerIdRef.current) return
            activePointerIdRef.current = null
            maybeDetachWindowListeners()
            stop()
            return
          }
          if (committedPointerIdRef.current !== null) {
            if (pid !== committedPointerIdRef.current) return
            handleCommittedRelease(true)
          }
        }}
        onPointerLeave={(ev) => {
          const pid = pointerIdOf(ev)
          if (activePointerIdRef.current !== null) {
            if (pid !== activePointerIdRef.current) return
            cancelHold()
            return
          }
          if (committedPointerIdRef.current !== null) {
            if (pid !== committedPointerIdRef.current) return
            committedPointerIdRef.current = null
            maybeDetachWindowListeners()
            suppressClickUntil.current = 0
          }
        }}
        onPointerCancel={(ev) => {
          const pid = pointerIdOf(ev)
          if (activePointerIdRef.current !== null) {
            if (pid !== activePointerIdRef.current) return
            cancelHold()
            return
          }
          if (committedPointerIdRef.current !== null) {
            if (pid !== committedPointerIdRef.current) return
            committedPointerIdRef.current = null
            maybeDetachWindowListeners()
            suppressClickUntil.current = 0
          }
        }}
        onContextMenu={() => {
          if (activePointerIdRef.current !== null) {
            cancelHold()
            return
          }
          if (committedPointerIdRef.current !== null) {
            committedPointerIdRef.current = null
            maybeDetachWindowListeners()
            suppressClickUntil.current = 0
            return
          }
          cancelHold()
        }}
        onClick={(ev) => {
          if (ev.ctrlKey || ev.altKey || ev.metaKey || ev.shiftKey) return
          if (committedPointerIdRef.current !== null) {
            committedPointerIdRef.current = null
            maybeDetachWindowListeners()
            suppressClickUntil.current = 0
            return
          }
          if (keyHoldCommittedRef.current) {
            keyHoldCommittedRef.current = false
            keyHoldActiveRef.current = false
            maybeDetachWindowListeners()
            suppressClickUntil.current = 0
            return
          }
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
          if (ev.key === ' ' && noMod) {
            ev.preventDefault()
            if (!ev.repeat) {
              if (!readyRef.current || inFlight.current || sendingRef.current || timer.current !== null) {
                return
              }
              committedPointerIdRef.current = null
              suppressClickUntil.current = 0
              keyHoldActiveRef.current = true
              keyHoldCommittedRef.current = false
              attachWindowListeners()
              start('key')
            }
          }
        }}
        onKeyUp={(ev) => {
          if (ev.key === ' ') {
            ev.preventDefault()
            if (keyHoldActiveRef.current || keyHoldCommittedRef.current) {
              handleKeySpaceRelease(true)
            } else {
              stop()
            }
          }
        }}
        onBlur={() => {
          const isBusyOrDisabled = inFlight.current
            || sendingRef.current
            || Boolean(control.current?.disabled)
          if (!isBusyOrDisabled) {
            keyHoldActiveRef.current = false
            keyHoldCommittedRef.current = false
          }
          if (timer.current !== null) {
            cancelHold()
          }
        }}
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
  fallbackRefusal,
  onEdit,
  onMutationStart,
  onMutationEnd,
  onResolved,
  onForbidden,
  onStaleConflict,
}: {
  taskId: string
  seat: Seat
  nameIds: string
  metaId: string
  fallbackRefusal: string | null
  onEdit: (taskId: string) => void
  onMutationStart: () => MutationToken
  onMutationEnd: (token: MutationToken) => void
  onResolved: (token: MutationToken, taskId: string, message: string) => void
  onForbidden: (token: MutationToken, taskId: string, message: string) => void
  onStaleConflict: (token: MutationToken, taskId: string, message: string) => void
}) {
  const route = `/api/console/stale/${encodeURIComponent(taskId)}/resolve`
  const [reason, setReason] = useDraft(`stale:resolve:${taskId}`)
  const answer = useAct(setReason)
  const [sending, once] = useInFlight(route)
  const [refused, setRefused] = useRefusal(route)
  const ready = hasVisibleCharacter(reason)
  const ids = staleRowIds(taskId)
  const shownRefusal = refused || fallbackRefusal

  async function submit(): Promise<boolean> {
    setRefused(null)
    onEdit(taskId)
    const token = onMutationStart()
    let status = 0
    try {
      const r = answer(await fetch(
        `/api/console/stale/${encodeURIComponent(taskId)}/resolve`,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ reason }),
        },
      ))
      await assertResolveOk(
        r,
        'the stale task resolution was refused',
        (s) => { status = s },
      )
      onResolved(token, taskId, `Stale clock ${taskId} resolved.`)
      return true
    } catch (err) {
      const raw = err instanceof Error ? err.message : ''
      const msg = visibleOrFallback(raw, 'the stale task resolution was refused')
      setRefused(msg, authEpochOf(err))
      if (status === 403) {
        onForbidden(token, taskId, msg)
      } else if (status === 409 || status === 404) {
        onStaleConflict(token, taskId, msg)
      }
      return false
    } finally {
      onMutationEnd(token)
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
        onChange={(ev) => { setRefused(null); onEdit(taskId); setReason(ev.target.value) }}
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
      {shownRefusal && (
        <p className="refused" role="status">
          {shownRefusal}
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
  fallbackRefusal,
  onEdit,
  onMutationStart,
  onMutationEnd,
  onResolved,
  onForbidden,
  onStaleConflict,
}: {
  row: StaleTaskRow
  taskId: string
  seat: Seat | null
  fallbackRefusal: string | null
  onEdit: (taskId: string) => void
  onMutationStart: () => MutationToken
  onMutationEnd: (token: MutationToken) => void
  onResolved: (token: MutationToken, taskId: string, message: string) => void
  onForbidden: (token: MutationToken, taskId: string, message: string) => void
  onStaleConflict: (token: MutationToken, taskId: string, message: string) => void
}) {
  const ids = staleRowIds(taskId)
  const nameIds = `${ids.who} ${ids.id}`

  return (
    <article className="esc">
      <div className="esckick">
        {row.kind === 'handoff_unconfirmed'
          ? 'open clock · handoff went unconfirmed past cadence'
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
          fallbackRefusal={fallbackRefusal}
          onEdit={onEdit}
          onMutationStart={onMutationStart}
          onMutationEnd={onMutationEnd}
          onResolved={onResolved}
          onForbidden={onForbidden}
          onStaleConflict={onStaleConflict}
        />
      ) : (
        <p className="unsigned">Sign in to answer this clock.</p>
      )}
    </article>
  )
}

export function StaleTasks({ seat = null }: { seat?: Seat | null }) {
  const read = useConsoleRead()
  const seatKey = seat ? seat.handle : null
  const [acted, markActed] = useActed('stale-tasks')
  const [open, setOpen] = useState(false)
  const [state, setState] = useState<StaleState>({ kind: 'idle', seat: seatKey })
  const [loading, setLoading] = useState(false)
  const [reReadPending, setReReadPending] = useState(false)
  const [refreshSeq, setRefreshSeq] = useState(0)
  const [statusNotice, setStatusNotice] = useState<StatusNotice | null>(null)
  const [panelRefusal, setPanelRefusal] = useState<PanelRefusal | null>(null)
  const [activeMutations, setActiveMutations] = useState(0)
  const reqSeq = useRef(0)
  const unmounted = useRef(false)
  const prevSeatRef = useRef<string | null>(seatKey)
  const activeSeatRef = useRef<string | null>(seatKey)
  activeSeatRef.current = seatKey
  const sessionGenRef = useRef(0)
  const actedRef = useRef(acted)
  actedRef.current = acted
  const localExpectedActedRef = useRef<number | null>(null)
  const activeMutationsRef = useRef(0)
  const pendingReReadRef = useRef(false)
  const pendingConflictRefreshRef = useRef(false)
  const pendingForbiddenClearRef = useRef(false)
  const focusTargetRef = useRef<'none' | 'status' | 'refresh' | 'refusal'>('none')
  const statusRef = useRef<HTMLParagraphElement | null>(null)
  const failedRef = useRef<HTMLParagraphElement | null>(null)
  const panelRefusalRef = useRef<HTMLParagraphElement | null>(null)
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
      sessionGenRef.current += 1
      reqSeq.current += 1
      activeMutationsRef.current = 0
      localExpectedActedRef.current = null
      pendingReReadRef.current = false
      pendingConflictRefreshRef.current = false
      pendingForbiddenClearRef.current = false
      focusTargetRef.current = 'none'
      setActiveMutations(0)
      setStatusNotice(null)
      setPanelRefusal(null)
      setReReadPending(false)
      setState({ kind: 'idle', seat: seatKey })
      setLoading(false)
    }
    if (!open) {
      reqSeq.current += 1
      setLoading(false)
      return
    }
    const forSeat = seatKey
    const forGen = sessionGenRef.current
    const forActed = acted
    const seq = ++reqSeq.current
    setLoading(true)
    read('/api/console/stale')
      .then(async (r) => {
        if (
          unmounted.current
          || seq !== reqSeq.current
          || activeSeatRef.current !== forSeat
          || sessionGenRef.current !== forGen
        ) {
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
        if (
          unmounted.current
          || seq !== reqSeq.current
          || activeSeatRef.current !== forSeat
          || sessionGenRef.current !== forGen
        ) {
          return
        }
        if (!isStaleListing(body)) {
          setState({
            kind: 'failed',
            seat: forSeat,
            message: 'the stale tasks read answered with an incomplete record',
          })
          setReReadPending(false)
          setLoading(false)
          return
        }
        if (focusTargetRef.current === 'refresh') {
          setStatusNotice({ seat: forSeat, text: 'Stale tasks refreshed.' })
        }
        if (localExpectedActedRef.current === forActed) {
          localExpectedActedRef.current = null
        }
        setState({ kind: 'ready', seat: forSeat, acted: forActed, data: body })
        setReReadPending(false)
        setLoading(false)
      })
      .catch((err: unknown) => {
        if (
          unmounted.current
          || seq !== reqSeq.current
          || activeSeatRef.current !== forSeat
          || sessionGenRef.current !== forGen
        ) {
          return
        }
        const raw = err instanceof Error ? err.message : ''
        setState({
          kind: 'failed',
          seat: forSeat,
          message: visibleOrFallback(raw, 'the stale tasks read failed'),
        })
        setReReadPending(false)
        setLoading(false)
      })
    return () => {
      if (reqSeq.current === seq) reqSeq.current += 1
    }
  }, [open, seatKey, acted, refreshSeq, read])

  const matchedState: StaleState = state.seat === seatKey
    ? state
    : { kind: 'idle', seat: seatKey }

  useEffect(() => {
    const target = focusTargetRef.current
    if (target === 'none' || loading) return
    if (matchedState.kind !== 'ready' && matchedState.kind !== 'failed') return
    focusTargetRef.current = 'none'
    const at = document.activeElement
    const canMoveFocus = !at || at === document.body || at === refreshBtnRef.current
    if (!canMoveFocus) return
    if (target === 'refusal') {
      if (panelRefusalRef.current) panelRefusalRef.current.focus()
      else if (failedRef.current) failedRef.current.focus()
      else refreshBtnRef.current?.focus()
    } else if (matchedState.kind === 'failed') {
      if (failedRef.current) failedRef.current.focus()
      else refreshBtnRef.current?.focus()
    } else if (statusRef.current && hasGenuinelyVisibleGlyph(statusRef.current.textContent || '')) {
      statusRef.current.focus()
    } else {
      refreshBtnRef.current?.focus()
    }
  }, [matchedState, loading])

  const handleMutationStart = useCallback((): MutationToken => {
    const token: MutationToken = { seat: activeSeatRef.current, gen: sessionGenRef.current }
    activeMutationsRef.current += 1
    setActiveMutations(activeMutationsRef.current)
    return token
  }, [])

  const handleMutationEnd = useCallback((token: MutationToken) => {
    if (token.seat !== activeSeatRef.current || token.gen !== sessionGenRef.current) {
      return
    }
    if (unmounted.current) {
      if (pendingReReadRef.current) {
        pendingReReadRef.current = false
        pendingForbiddenClearRef.current = false
        markActed()
      }
      return
    }
    activeMutationsRef.current = Math.max(0, activeMutationsRef.current - 1)
    setActiveMutations(activeMutationsRef.current)
    if (activeMutationsRef.current === 0) {
      const wasForbiddenClear = pendingForbiddenClearRef.current
      if (pendingForbiddenClearRef.current) {
        pendingForbiddenClearRef.current = false
        setState({ kind: 'idle', seat: token.seat })
      }
      if (pendingReReadRef.current) {
        pendingReReadRef.current = false
        pendingConflictRefreshRef.current = false
        if (!wasForbiddenClear) {
          localExpectedActedRef.current = actedRef.current + 1
        }
        markActed()
      } else if (pendingConflictRefreshRef.current) {
        pendingConflictRefreshRef.current = false
        setRefreshSeq((n) => n + 1)
      }
    }
  }, [markActed])

  const handleResolved = useCallback((token: MutationToken, taskId: string, message: string) => {
    if (token.seat !== activeSeatRef.current || token.gen !== sessionGenRef.current) {
      return
    }
    if (unmounted.current) {
      markActed()
      return
    }
    pendingForbiddenClearRef.current = false
    setPanelRefusal(null)
    setStatusNotice({ seat: token.seat, text: message })
    setReReadPending(true)
    setState((prev) => {
      if (prev.kind !== 'ready' || prev.seat !== token.seat) return prev
      return {
        kind: 'ready',
        seat: prev.seat,
        acted: prev.acted,
        localFiltered: true,
        data: { tasks: prev.data.tasks.filter((row) => row.task_id !== taskId) },
      }
    })
    focusTargetRef.current = 'status'
    pendingReReadRef.current = true
  }, [markActed])

  const handleForbidden = useCallback((token: MutationToken, taskId: string, message: string) => {
    if (token.seat !== activeSeatRef.current || token.gen !== sessionGenRef.current) {
      return
    }
    if (unmounted.current) {
      markActed()
      return
    }
    setPanelRefusal({ seat: token.seat, taskId, message })
    setReReadPending(true)
    focusTargetRef.current = 'refusal'
    pendingReReadRef.current = true
    pendingForbiddenClearRef.current = true
  }, [markActed])

  const handleStaleConflict = useCallback((token: MutationToken, taskId: string, message: string) => {
    if (token.seat !== activeSeatRef.current || token.gen !== sessionGenRef.current) {
      return
    }
    if (unmounted.current) return
    setPanelRefusal({ seat: token.seat, taskId, message })
    pendingConflictRefreshRef.current = true
  }, [])

  const handleRowEdit = useCallback((taskId: string) => {
    setPanelRefusal((prev) => (prev && prev.taskId === taskId ? null : prev))
  }, [])

  const handleRefresh = useCallback(() => {
    if (activeMutationsRef.current > 0) return
    setStatusNotice(null)
    setPanelRefusal(null)
    focusTargetRef.current = 'refresh'
    setRefreshSeq((n) => n + 1)
  }, [])

  const isSettledForActed = matchedState.kind === 'ready' && matchedState.acted === acted
  const isLocalFilteredTransition = matchedState.kind === 'ready'
    && matchedState.localFiltered === true
    && (reReadPending || activeMutations > 0 || localExpectedActedRef.current === acted)
  const tasks = isSettledForActed || isLocalFilteredTransition ? matchedState.data.tasks : null
  const shownStatusNotice = statusNotice !== null && statusNotice.seat === seatKey
    ? statusNotice.text
    : ''
  const matchedPanelRefusal = panelRefusal !== null && panelRefusal.seat === seatKey
    ? panelRefusal
    : null
  const showPanelRefusal = matchedPanelRefusal !== null
    && !(tasks !== null && tasks.some((r) => r.task_id === matchedPanelRefusal.taskId))
    && (matchedState.kind !== 'failed' || !matchedState.message.includes(matchedPanelRefusal.message))

  return (
    <section className="holds" aria-label="Campus-wide stale tasks">
      <details
        className="card esccard"
        open={open}
        onToggle={(ev) => {
          const nextOpen = ev.currentTarget.open
          if (!nextOpen) {
            setStatusNotice(null)
            setPanelRefusal(null)
            focusTargetRef.current = 'none'
            if (reReadPending || pendingReReadRef.current) {
              setReReadPending(false)
              pendingForbiddenClearRef.current = false
              setState({ kind: 'idle', seat: seatKey })
            }
          }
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
                ref={refreshBtnRef}
                disabled={loading || activeMutations > 0}
                onClick={handleRefresh}
              >
                Refresh
              </button>
            </div>
            <p role="status" aria-live="polite" tabIndex={-1} ref={statusRef}>
              {shownStatusNotice}
            </p>
            {showPanelRefusal && (
              <p className="escrefused" role="status" tabIndex={-1} ref={panelRefusalRef}>
                {matchedPanelRefusal.message}
              </p>
            )}
            {matchedState.kind === 'failed' && (
              <p className="escrefused" role="status" tabIndex={-1} ref={failedRef}>
                <b>Stale tasks could not be read</b>
                {` — ${matchedState.message}`}
              </p>
            )}
            {!loading && !reReadPending && isSettledForActed && matchedState.data.tasks.length === 0 && (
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
                      fallbackRefusal={
                        matchedPanelRefusal !== null && matchedPanelRefusal.taskId === row.task_id
                          ? matchedPanelRefusal.message
                          : null
                      }
                      onEdit={handleRowEdit}
                      onMutationStart={handleMutationStart}
                      onMutationEnd={handleMutationEnd}
                      onResolved={handleResolved}
                      onForbidden={handleForbidden}
                      onStaleConflict={handleStaleConflict}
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
