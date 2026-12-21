import { useCallback, useEffect, useRef, useState } from 'react'

import { hasVisibleCharacter } from './reason'
import {
  authEpochOf, useAct, useActed, useConsoleRead, useDraft, useInFlight,
  useRefusal, useSeatFlag,
} from './session'
import { hasGenuinelyVisibleGlyph, visibleOrFallback } from './visibleText'

// WHAT THE MACHINE DESTROYED — the OPEN `spine.staging_quarantine` rows for
// this campus, and the named human who can put one back. Read from
// `GET /api/console/quarantine` (`console/quarantine_read.py`), acted on
// through `POST /api/console/quarantine/{id}/readmit`
// (`intake/damper.py::readmit_quarantined`). Nothing here is a fixture:
// every field arrives on the wire from the record the machine wrote.
//
// **FOUNDER RULING C5-8 (THE FIFTH COUNCIL, 2026-08-14), verbatim: *"§11-A42:
// the quarantine gets A CARD IN THE ESCALATIONS GRAMMAR"* — reusing the
// last-inch surface's exact shape, inventing no visual language he did not
// draw.** §11-A42 had left three questions inside one silence (is there a
// screen at all; a card here or its own surface; every word on it would be
// mine) and he answered the first two in a line. This file is that line,
// built to the letter: it declares NO STYLED class of its own. The section, the
// card, the row, the amber loud row, the kicker, the mono headline, the meta
// line, the act well, the 900ms hold, the `.fill small` accountability line
// and the weight-note are all `Escalations.tsx`'s atoms, taken byte for byte
// — because §7.5's ceremony is ONE ceremony, and a second dialect of it is
// one more thing for an operator to learn while a campus is flooding.
//
// **THE ONE THING THIS SURFACE MUST GET RIGHT: THE REASON IS RENDERED
// VERBATIM, IN THE MACHINE VOICE — AND THE ARGUMENT THAT SETTLES IT IS
// ABOUT EVIDENCE, NOT ABOUT TOTALITY.**
//
// The operator's whole job on this card is to judge whether the machine's
// recorded sentence is TRUE about the payload it filed. That is not an
// abstraction: it is the P1. A lawful emergency SMS was dead-lettered under
// *"queue row names no usable source_channel"* — a sentence FALSE about the
// report it destroyed — and the only way anybody catches that is by reading
// what the machine actually claimed. **A mapped sentence replaces the
// evidence the judgment rests on.** `quarantine_read.py` already refuses to
// re-word it for exactly this reason, and a surface that re-worded it would
// undo that refusal one layer up.
//
// A HALF-mapped one is worse than either extreme, and this is the measured
// part. There are exactly FIVE composition sites in the repo:
// `damper.py`'s `undrainable intake_overflow row: <ExceptionType>` and
// `fold.py`'s `unfoldable staging row: <Type>`, both carrying an UNBOUNDED
// `type(exc).__name__` tail; `damper.py`'s fixed `queue row names no
// usable source_channel`; and `fold.py`'s `human-act literal without its
// human: <literal>` and `_actor is not {type, ref}: <literal>` (the F5
// cure, 2026-08-15), whose tails are BOUNDED — a member of 0002's closed
// literal table. So a map over the two unbounded
// PREFIXES plus the fixed string plus the bounded family is buildable — "no
// lexicon can be total over it" alone does NOT close this, and saying so
// would be a premise doing work it cannot do. What such a map would drop is
// precisely the TAIL: the exception class, or the literal naming WHICH act
// lost its human — the most diagnostic token on the row either way, gone
// while the mapped stem reads authoritative. The evidence argument closes
// it; the unboundedness only says the map could never even be finished.
//
// So it is rendered raw, in the `.escwho` atom — the same slot the last inch
// gives the member ref, under §3.1's own law: *"JetBrains Mono speaks only
// what the machine produced."* And no gloss beside it either: a gloss would
// be MY prose about a member's destroyed report (§11-A20's own objection),
// one inch from the T1 question he reserved — *what the person is TOLD*.
// `test_console_design.py::test_the_MACHINE_COMPOSED_reason_stays_in_the_
// MACHINE_VOICE` holds both halves — the mono slot, and no lexicon read.
//
// **⚑ FLAGGED, NOT SMUGGLED (§11-A42, the freeze switch's §11-A32
// precedent): every HUMAN sentence on this card is mine.** The count line,
// the act's label and button, the weight-note, the calm, the un-readmittable
// line. They are chrome in the drawn grammar — not wire words, so R8's map
// does not reach them — and they are listed in §11-A42 for his hand. They
// are written to say only what happened to the RECORD, and never what any
// person was or was not told: that question is his, reserved at C4-3, and
// this surface answers it in neither direction.
//
// **NO PERSON-DATA REACHES THIS FILE AT ALL**, and that is the read's
// decision, not this one: `quarantine_read.py` serves no reporter ref, no
// contact and no words, and its `extra="forbid"` model is what makes their
// absence a contract. So unlike the last inch, this surface names nobody —
// and it is still gated, because a list of every safety report a campus
// destroyed is operational intelligence about that campus's failures. A 401
// is therefore an ORDINARY answer here, handled as an amber admission.

/** The wire contract, mirroring `console/quarantine_read.py`'s
 *  `QuarantinedRow` — typed so a field the read renames breaks this file
 *  rather than blanking the surface. */
export type Quarantined = {
  /** WHAT THE RE-ADMIT ACT IS PERFORMED AGAINST. 0002's primary key. */
  quarantine_id: string
  /** THE MACHINE'S OWN RECORDED SENTENCE. Rendered verbatim, in mono — see
   *  the note above. It is never re-worded, mapped or glossed. */
  reason: string
  /** WHEN THE MACHINE DESTROYED IT — NOT when the person reported. The
   *  enqueue moment is not in the record at all (`quarantine_read.py`), so
   *  this is an upper bound and the surface says `destroyed` and never
   *  `reported`. */
  quarantined_at: string
  source: string | null
  /** WHETHER THE ACT WILL TAKE THIS ROW — derived by the read, never taste.
   *  A false here means the row is `store/fold.py`'s unfoldable staged
   *  EVENT, which was never a report; offering the act on it would tease a
   *  recovery that cannot happen. */
  readmittable: boolean
  claimed_channel: string | null
  claimed_tier: string | null
  claimed_lane: string | null
}
export type OpenQuarantine = { quarantined: Quarantined[] }

function optionalNullableVisibleString(v: unknown): v is string | null | undefined {
  return v === undefined || v === null || (typeof v === 'string' && hasGenuinelyVisibleGlyph(v))
}

/** Validate each row from `GET /api/console/quarantine` before rendering so a
 *  malformed, blank, path-traversal, or duplicate-id contract fails closed to
 *  the surface's own admission rather than crashing or rendering a broken act. */
function validQuarantined(raw: unknown): raw is Quarantined {
  if (raw === null || typeof raw !== 'object' || Array.isArray(raw)) return false
  const o = raw as Record<string, unknown>
  if (
    typeof o.quarantine_id !== 'string'
    || !hasGenuinelyVisibleGlyph(o.quarantine_id)
    || o.quarantine_id.trim() === '.'
    || o.quarantine_id.trim() === '..'
    || o.quarantine_id.includes('/')
    || o.quarantine_id.includes('\\')
  ) {
    return false
  }
  if (typeof o.reason !== 'string' || !hasGenuinelyVisibleGlyph(o.reason)) return false
  if (typeof o.quarantined_at !== 'string' || Number.isNaN(Date.parse(o.quarantined_at))) {
    return false
  }
  if (typeof o.readmittable !== 'boolean') return false
  if (!optionalNullableVisibleString(o.source)) return false
  if (!optionalNullableVisibleString(o.claimed_channel)) return false
  if (!optionalNullableVisibleString(o.claimed_tier)) return false
  if (!optionalNullableVisibleString(o.claimed_lane)) return false
  return true
}

function validOpenQuarantine(raw: unknown): raw is OpenQuarantine {
  if (raw === null || typeof raw !== 'object' || Array.isArray(raw)) return false
  const list = (raw as { quarantined?: unknown }).quarantined
  if (!Array.isArray(list)) return false
  const seen = new Set<string>()
  for (const item of list) {
    if (!validQuarantined(item) || seen.has(item.quarantine_id)) return false
    seen.add(item.quarantine_id)
  }
  return true
}

/** WHO IS AT THE SEAT — the server's own answer (`session/whoami`), passed
 *  down rather than re-fetched. Structurally identical to `Escalations.tsx`'s
 *  `Seat` and deliberately NOT imported from it: reaching into a sibling
 *  component for a type is the coupling the house declines (the same call
 *  `age()` makes one file over). It is a LABEL ONLY — the operator the
 *  server records comes from the signed cookie, and nothing in this file can
 *  name one. */
export type Seat = { handle: string; display_name: string }

/** THE ELAPSED AGE, `Escalations.tsx`'s helper for its own reason: a bare
 *  HH:MM clock on a standing queue reads like a time TODAY, so a three-day-old
 *  destruction looks minutes old. Coarse on purpose (largest unit only), so it
 *  is right whether read now or five minutes on and the surface needs no live
 *  tick. Kept local, not imported — the house rule. */
function age(iso: string): string {
  const at = new Date(iso).getTime()
  if (Number.isNaN(at)) return ''
  const mins = Math.max(0, Math.floor((Date.now() - at) / 60000))
  if (mins < 60) return `${mins}m`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h`
  return `${Math.floor(hours / 24)}d`
}

/** THE HOLD'S DURATION (§7.5) — the SAME number as `--dur-hold-sign` in
 *  `console-tokens.css`, as `CaseRoom.tsx`'s and as `Escalations.tsx`'s.
 *  Declared locally for the reason above, and it CANNOT drift:
 *  `test_console_design.py::test_the_CLOCK_THAT_COMMITS_matches_the_ring_it_
 *  draws` collects EVERY `const HOLD_MS` in every console component and holds
 *  them all equal to the token. Reduced motion does not touch it — it is
 *  deliberation time, not decoration. */
export const HOLD_MS = 900

/** WHICH DESTROYED ROW THE ACT PUTS BACK, in the accessibility tree (issue
 *  1090): a screen-reader user moving by control hears its name and its
 *  description, never the row above it. Each control is NAMED by the row's
 *  headline (the machine's own sentence) and DESCRIBED by the row's claims
 *  line, then the weight-note it already named. Ids only, keyed by the row's
 *  own `quarantine_id`: no new words. Two rows that read the same still hear
 *  the same (issue 1128). */
const rowIds = (id: string) => ({ who: `q-who-${id}`, meta: `q-meta-${id}` })

/** **THE RE-ADMIT ACT — a named human overrules the machine's destruction**
 *  (founder ruling C4-3, built at that arc; given its card by C5-8). The
 *  `SignPanel` ceremony on a queue row, the `ResolveAct` shape exactly.
 *
 *  **THE CONSEQUENCE, STATED (§5.2's action-row law), AND IT IS NOT THE LAST
 *  INCH'S.** Closing a last inch takes a person OFF a queue; this puts a
 *  destroyed report BACK INTO the intake path, where every law decides again
 *  — the cap, the lexicon, the validation. So the weight-note says what the
 *  act actually does and refuses the one flattering reading available: a
 *  re-admitted report does not jump the queue, and the operator is told when
 *  it did not land.
 *
 *  **AND IT CLAIMS NOTHING ABOUT THE PERSON.** Nothing here notifies,
 *  corrects or reaches anybody. What a person is told about a report that was
 *  destroyed and then restored is the T1 question the founder reserved. */
function ReadmitAct(
  { q, seat, onStart, onReadmitted }:
  { q: Quarantined; seat: Seat | null
    onStart?: () => void
    onReadmitted: (disposition: string) => void },
) {
  const [reason, setReason] = useDraft(`readmit:${q.quarantine_id}`)
  const answer = useAct(setReason)
  const route = `/api/console/quarantine/${q.quarantine_id}/readmit`
  // in flight is the seat's, not this mount's (issue 941, slice 0)
  const [sending, once] = useInFlight(route)
  const [holding, setHolding] = useState(false)
  const [confirming, setConfirming] = useState(false)
  const [refused, setRefused] = useRefusal(route)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const detachHoldGuards = useRef<(() => void) | null>(null)
  const confirmingRef = useRef(false)
  const inFlightRef = useRef(false)
  const flightIdRef = useRef(0)
  const stepGenRef = useRef(0)
  const held = useRef(false)
  const heldReleaseCleanup = useRef<(() => void) | null>(null)
  const pointerHold = useRef(false)
  const readyRef = useRef(false)
  const sendingRef = useRef(sending)
  const control = useRef<HTMLButtonElement | null>(null)
  const stepRef = useRef<HTMLDivElement | null>(null)
  const returnFocus = useRef(false)
  const seatHandle = seat ? seat.handle : null
  const lastSeat = useRef<string | null>(seatHandle)
  const lastReason = useRef(reason)

  const ready = hasVisibleCharacter(reason) && !sending
  readyRef.current = ready
  sendingRef.current = sending
  const row = rowIds(q.quarantine_id)
  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    if (detachHoldGuards.current !== null) {
      detachHoldGuards.current()
      detachHoldGuards.current = null
    }
    pointerHold.current = false
    setHolding(false)
  }, [])
  const clearHeldWatcher = useCallback(() => {
    if (heldReleaseCleanup.current) {
      heldReleaseCleanup.current()
      heldReleaseCleanup.current = null
    }
  }, [])
  const clearHeld = useCallback(() => {
    clearHeldWatcher()
    held.current = false
  }, [clearHeldWatcher])
  const armHeldWatcher = useCallback(() => {
    clearHeldWatcher()
    held.current = true
    let rafId: number | null = null
    let detached = false
    const detach = () => {
      if (detached) return
      detached = true
      window.removeEventListener('pointerup', onRelease, true)
      window.removeEventListener('pointercancel', onRelease, true)
    }
    const onRelease = (ev: PointerEvent) => {
      detach()
      const btn = control.current
      const noClickExpected =
        ev.type === 'pointercancel'
        || inFlightRef.current
        || sendingRef.current
        || !btn
        || btn.disabled
        || !btn.contains(ev.target as Node | null)
      if (noClickExpected) {
        held.current = false
        heldReleaseCleanup.current = null
        return
      }
      if (typeof requestAnimationFrame === 'function') {
        rafId = requestAnimationFrame(() => {
          rafId = null
          held.current = false
          heldReleaseCleanup.current = null
        })
      } else {
        queueMicrotask(() => {
          held.current = false
          heldReleaseCleanup.current = null
        })
      }
    }
    window.addEventListener('pointerup', onRelease, true)
    window.addEventListener('pointercancel', onRelease, true)
    heldReleaseCleanup.current = () => {
      detach()
      if (rafId !== null && typeof cancelAnimationFrame === 'function') {
        cancelAnimationFrame(rafId)
        rafId = null
      }
    }
  }, [clearHeldWatcher])
  const cancelHold = useCallback(() => {
    clearHeld()
    stop()
  }, [clearHeld, stop])
  const attachHoldGuards = useCallback(() => {
    if (detachHoldGuards.current !== null) {
      detachHoldGuards.current()
      detachHoldGuards.current = null
    }
    const onGestureCancel = () => {
      const wasPointer = pointerHold.current
      stop()
      if (wasPointer) armHeldWatcher()
    }
    const onHideCancel = () => {
      cancelHold()
    }
    const onVisibilityCancel = () => {
      if (document.hidden || document.visibilityState === 'hidden') {
        cancelHold()
      }
    }
    document.addEventListener('visibilitychange', onVisibilityCancel)
    window.addEventListener('pagehide', onHideCancel)
    window.addEventListener('popstate', onGestureCancel)
    window.addEventListener('scroll', onGestureCancel, { capture: true, passive: true })
    window.addEventListener('resize', onGestureCancel, { passive: true })
    detachHoldGuards.current = () => {
      document.removeEventListener('visibilitychange', onVisibilityCancel)
      window.removeEventListener('pagehide', onHideCancel)
      window.removeEventListener('popstate', onGestureCancel)
      window.removeEventListener('scroll', onGestureCancel, { capture: true })
      window.removeEventListener('resize', onGestureCancel)
    }
  }, [stop, cancelHold, armHeldWatcher])
  const closeStep = useCallback((dismissed: boolean) => {
    stepGenRef.current += 1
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
  }, [])

  useEffect(() => () => {
    stop()
    clearHeld()
  }, [stop, clearHeld])
  useEffect(() => {
    if (lastReason.current !== reason) {
      lastReason.current = reason
      stop()
      if (!inFlightRef.current && !sendingRef.current && confirmingRef.current) {
        closeStep(false)
      }
    }
  }, [reason, stop, closeStep])
  useEffect(() => {
    if (lastSeat.current !== seatHandle) {
      lastSeat.current = seatHandle
      stepGenRef.current += 1
      flightIdRef.current += 1
      inFlightRef.current = false
      stop()
      clearHeld()
      if (confirmingRef.current) closeStep(false)
      else returnFocus.current = false
    }
  }, [seatHandle, stop, clearHeld, closeStep])
  useEffect(() => {
    if (!ready) {
      stop()
      if (!inFlightRef.current && !sendingRef.current && confirmingRef.current) {
        closeStep(false)
      }
    }
  }, [ready, stop, closeStep])
  useEffect(() => {
    if (sending) stop()
  }, [sending, stop])
  useEffect(() => {
    if (!sending && !ready) returnFocus.current = false
  }, [sending, ready])
  useEffect(() => {
    if (confirming) stepRef.current?.focus()
  }, [confirming])
  useEffect(() => {
    if (!returnFocus.current || confirming || !ready) return
    returnFocus.current = false
    const at = document.activeElement
    if (at && at !== document.body && at !== control.current) return
    control.current?.focus()
  }, [ready, confirming])
  useEffect(() => {
    if (!confirming) return
    const onLeave = () => {
      if (!inFlightRef.current && !sendingRef.current) closeStep(false)
    }
    window.addEventListener('popstate', onLeave)
    window.addEventListener('pagehide', onLeave)
    return () => {
      window.removeEventListener('popstate', onLeave)
      window.removeEventListener('pagehide', onLeave)
    }
  }, [confirming, closeStep])

  async function commit() {
    const wasPointer = pointerHold.current
    stop()
    if (
      !readyRef.current
      || inFlightRef.current
      || sendingRef.current
      || confirmingRef.current
    ) {
      return
    }
    if (wasPointer) armHeldWatcher()
    const flightId = ++flightIdRef.current
    inFlightRef.current = true
    try {
      await once(async () => { await readmit(flightId) })
    } finally {
      if (flightIdRef.current === flightId) {
        inFlightRef.current = false
      }
    }
  }

  async function readmit(flightId: number): Promise<boolean> {
    setRefused(null)
    onStart?.()
    let res: Response | null = null
    try {
      const r = answer(await fetch(
        route,
        {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          // A REASON AND NOTHING ELSE. There is no operator field here and
          // the server FORBIDS one (`ReadmitIn`, extra=forbid) — the name
          // comes from the session or the request is refused.
          body: JSON.stringify({ reason }),
        },
      ))
      res = r
      if (!r.ok) {
        const body = await r.json().catch(() => null)
        try {
          const detail = typeof body?.detail === 'string'
            ? body.detail
            : body?.detail !== null
              && typeof body?.detail === 'object'
              && !Array.isArray(body.detail)
              && typeof (body.detail as { message?: unknown }).message === 'string'
              ? (body.detail as { message: string }).message
              : null
          // The server's own sentence, never narrowed (§7.3: mark + reason).
          // A 409 telling this operator that a colleague already put this row
          // back, or that the arrival path refuses the payload, is the most
          // useful thing this surface can say.
          // The FALLBACK only, ruled as one class with its five siblings.
          // A43 readmit:fallback · A43-RAT 2026-08-15
          throw new Error(detail || `the re-admission was refused (${r.status})`)
        } catch (err) {
          throw new Error(visibleOrFallback((err as Error).message, `the re-admission was refused (${r.status})`))
        }
      }
      const body = await r.json().catch(() => null)
      // **THE DISPOSITION IS NOT SWALLOWED.** `submit_report` answers
      // `admitted` or `overflowed` and the route deliberately returns the
      // word rather than smoothing it into success — because "landed on the
      // desk" and "went back into the queue" are two different facts. The
      // row drops off this surface either way, so the answer travels UP to
      // the section, which is the only thing that survives the re-read.
      if (flightIdRef.current === flightId) {
        onReadmitted(typeof body?.disposition === 'string'
          ? body.disposition : '')
      }
      return true
    } catch (err) {
      if (flightIdRef.current === flightId) {
        setRefused((err as Error).message, authEpochOf(res))
      }
      return false
    }
  }

  function start(fromPointer: boolean) {
    if (
      !readyRef.current
      || inFlightRef.current
      || sendingRef.current
      || timer.current !== null
    ) {
      return
    }
    if (confirmingRef.current) closeStep(false)
    clearHeld()
    pointerHold.current = fromPointer
    setHolding(true)
    attachHoldGuards()
    timer.current = setTimeout(commit, HOLD_MS)
  }

  function openStep() {
    stop()
    if (
      !readyRef.current
      || inFlightRef.current
      || sendingRef.current
      || confirmingRef.current
    ) {
      return
    }
    stepGenRef.current += 1
    confirmingRef.current = true
    setConfirming(true)
  }

  async function confirm() {
    if (!readyRef.current || inFlightRef.current || sendingRef.current) return
    const token = stepGenRef.current
    const flightId = ++flightIdRef.current
    inFlightRef.current = true
    let accepted = false
    try {
      await once(async () => {
        accepted = await readmit(flightId)
      })
    } finally {
      if (flightIdRef.current === flightId) {
        inFlightRef.current = false
      }
      if (stepGenRef.current === token) {
        if (accepted) {
          if (confirmingRef.current) closeStep(false)
          else returnFocus.current = false
        } else if (confirmingRef.current) {
          const at = document.activeElement
          const stillHere = !at || at === document.body
            || stepRef.current?.contains(at) === true
          closeStep(stillHere)
        }
      }
    }
  }

  // DON'T 11 / §5.9 — no name, no act. Not a disabled button teasing a
  // recovery nobody could be held to.
  if (!seat) {
    return (
      // A43 noseat:readmit · L280 · A43-RAT 2026-08-15
      <p className="unsigned">
        Asking is free; acting signs your name. Sign in to put this back.
      </p>
    )
  }

  return (
    <div className="escact">
      {/* A43 ask:readmit · A43-RAT 2026-08-15 */}
      <label className="reasonlabel" htmlFor={`put-${q.quarantine_id}`}
             id={`put-label-${q.quarantine_id}`}>
        Why this should not have been destroyed, in your words
      </label>
      <input
        id={`put-${q.quarantine_id}`}
        className="reasonin"
        aria-labelledby={`${row.who} put-label-${q.quarantine_id}`}
        aria-describedby={row.meta}
        value={reason}
        disabled={sending}
        onChange={(ev) => { setRefused(null); setReason(ev.target.value) }}
      />
      <div className="actrow">
        <button
          type="button"
          ref={control}
          id={`readmit-${q.quarantine_id}`}
          className={`fill signhold${holding ? ' holding' : ''}`}
          disabled={!ready}
          aria-labelledby={`${row.who} readmit-${q.quarantine_id}`}
          aria-describedby={`${row.meta} weight-q-${q.quarantine_id}`}
          // POINTER-HOLD OR SPACE-HOLD (§7.5) PLUS TWO-SEPARATE-PRESSES (ruling 961):
          // a single Enter or short click opens an inline confirm step focused
          // on the group (never on Confirm) and commits nothing; Confirm or a
          // full 900ms hold commits through the single shared in-flight guard.
          onPointerDown={(ev) => {
            if (ev.button !== 0) return
            start(true)
          }}
          onPointerUp={() => {
            if (pointerHold.current) stop()
          }}
          onPointerLeave={() => {
            if (pointerHold.current) {
              stop()
              armHeldWatcher()
            }
          }}
          onPointerCancel={() => {
            if (pointerHold.current) cancelHold()
          }}
          onClick={() => {
            if (held.current) { clearHeld(); return }
            openStep()
          }}
          onKeyDown={(ev) => {
            if (ev.key === 'Enter') {
              ev.preventDefault()
              if (!ev.repeat && !ev.altKey && !ev.ctrlKey && !ev.metaKey && !ev.shiftKey) {
                openStep()
              }
            }
            if (ev.key === ' ' && !ev.altKey && !ev.ctrlKey && !ev.metaKey && !ev.shiftKey) {
              ev.preventDefault()
              if (!ev.repeat) start(false)
            }
          }}
          onKeyUp={(ev) => { if (ev.key === ' ') stop() }}
          onBlur={stop}
        >
          {/* A43 hold:readmit · A43-RAT 2026-08-15 */}
          Hold to put it back
          {/* §5.1's `.fill small` — the accountability line, never optional,
              naming the human the SERVER will record. Round 1 ruled this the
              shape for all three acts he did not draw; it was already in it.
              A43 act:readmit.small · A43-RAT 2026-08-15 */}
          <small>
            re-admitted by {seat.display_name} · reason required · sealed
          </small>
          {/* THE INK RING. `data-safety-motion` is §11-A10's hook: the
              reduced-motion block does not reach it, so the 900ms stands for
              the operator who most needs the deliberation. */}
          <span className="holdring" data-safety-motion aria-hidden="true" />
        </button>
        {/* §5.2's LAW in the weight-note's voice — the consequence beside the
            button, and what the record will and will not say. */}
        {/* A43 readmit:wnote · L306 · A43-RAT 2026-08-15 */}
        <p className="wnote" id={`weight-q-${q.quarantine_id}`}>
          <b>It goes back through the real intake door.</b>{' '}
          The hold is the weight.
          {/* A43 readmit:wmeta · A43-RAT 2026-08-15 */}
          <span className="wmeta">
            the cap and the lexicon decide again — it does not jump the queue
          </span>
        </p>
        {confirming && (
          <div
            role="group"
            aria-labelledby={`${row.who} readmit-${q.quarantine_id}-confirm`}
            aria-describedby={row.meta}
            tabIndex={-1}
            ref={stepRef}
            className="confirmstep"
            onKeyDown={(ev) => {
              if (ev.key === 'Escape') {
                ev.preventDefault()
                if (!inFlightRef.current && !sendingRef.current) closeStep(true)
              }
            }}
            onBlur={(ev) => {
              const next = ev.relatedTarget as Node | null
              if (!next) {
                if (inFlightRef.current || sendingRef.current) return
                closeStep(false)
                return
              }
              if (
                !stepRef.current?.contains(next)
                && !inFlightRef.current
                && !sendingRef.current
              ) {
                closeStep(false)
              }
            }}
          >
            {/* DRAFT, not locked (Founder Ruling 961 / F5) — two-separate-presses
                accessible confirm step sharing the accountability line and
                single-flight guard with the hold control above. */}
            <small>
              re-admitted by {seat.display_name} · reason required · sealed
            </small>{' '}
            <button
              type="button"
              id={`readmit-${q.quarantine_id}-confirm`}
              className="fill"
              aria-labelledby={`${row.who} readmit-${q.quarantine_id}-confirm`}
              aria-describedby={row.meta}
              disabled={!ready}
              onClick={() => { void confirm() }}
            >
              Confirm: put it back
            </button>{' '}
            <button
              type="button"
              className="quiet"
              disabled={sending}
              onClick={() => {
                if (!inFlightRef.current && !sendingRef.current) closeStep(true)
              }}
            >
              Cancel
            </button>
          </div>
        )}
      </div>
      {refused && (
        // §7.3 / DON'T 2 — amber ATTENTION carrying the server's sentence,
        // never alarm, and the row STAYS: a refused re-admission must leave
        // the destroyed report exactly where it was, visible.
        <p className="refused" role="status">{refused}</p>
      )}
    </div>
  )
}

/** One thing the machine destroyed. Ordinary is quiet ink; a row whose LANE
 *  is `tripwire_lexicon` earns the amber attention register — an EMERGENCY
 *  was destroyed, which is the loudest fact this surface can carry (§2.3 /
 *  §7.3: attention, never alarm; nothing is broken NOW, a human is owed a
 *  judgment, so it is amber and never red — DON'T 2/7). The predicate is the
 *  wire's own recomputed lane, never taste. */
function QRow(
  { q, seat, onStart, onReadmitted }:
  { q: Quarantined; seat: Seat | null
    onStart?: () => void
    onReadmitted: (disposition: string) => void },
) {
  const loud = q.claimed_lane === 'tripwire_lexicon'
  return (
    <div className={`esc${loud ? ' high' : ''}`}>
      {/* the machine's classification — amber when the lane earns it. The
          words are the build's and the mono face is the machine's: F3 ruled
          THE MONO VOICE SPEAKS THE MACHINE'S CLASSIFICATION, WHOEVER WORDED
          IT.
          A43 quarantine:kick · A43-RAT 2026-08-15 */}
      <div className="esckick">
        {loud ? 'emergency lane · destroyed' : 'destroyed'}
      </div>
      {/* THE MACHINE'S OWN SENTENCE, VERBATIM, IN THE MACHINE VOICE (§3.1) —
          the row's headline, in the same mono slot the last inch gives the
          member ref. It is not mapped and not glossed: no lexicon can be
          total over free text the machine composes from an exception class
          name, and the operator's whole job is to judge whether this claim is
          TRUE about the payload it filed. See the file note. */}
      <div id={rowIds(q.quarantine_id).who} className="escwho">{q.reason}</div>
      {/* what the payload CLAIMS about itself — claims, never facts, and the
          word is chosen: the P1 happened precisely because a payload's
          claimed channel and the column derived from it disagreed. A missing
          claim is SAID, never faked. And the age says *destroyed*, never
          *reported*: the enqueue moment is not in the record.
          A43 quarantine:nochannel · A43-RAT 2026-08-15
          A43 quarantine:age · A43-RAT 2026-08-15 */}
      <div className="escmeta" id={rowIds(q.quarantine_id).meta}>
        {q.claimed_channel
          ? <span className="mono">{q.claimed_channel}</span>
          : <>the payload names no channel</>}
        {q.claimed_tier && (
          <> {'·'} <span className="mono">{q.claimed_tier}</span></>
        )}
        {q.claimed_lane && (
          <> {'·'} <span className="mono">{q.claimed_lane}</span></>
        )}
        {' · destroyed '}
        <span className="mono">{age(q.quarantined_at)}</span>
        {' ago'}
      </div>
      {/* THE ACT SITS BELOW THE EVIDENCE — the case-room's own order. And it
          is offered ONLY where it can be taken: a fold-shaped row is not a
          report, so putting it through intake would FABRICATE one. The row
          still stands here (it is equally invisible everywhere else and
          equally a human's problem); what it does not get is a button that
          would refuse. */}
      {q.readmittable
        ? <ReadmitAct q={q} seat={seat} onStart={onStart}
                      onReadmitted={onReadmitted} />
        : (
          // A43 readmit:noreport · A43-RAT 2026-08-15
          <p className="unsigned">
            Not a queued report — this is a staged event the record could not
            fold, so there is nothing here to put back through intake.
          </p>
        )}
    </div>
  )
}

export function Quarantine({ seat = null }: { seat?: Seat | null } = {}) {
  const read = useConsoleRead()
  const [rawData, setData] = useState<OpenQuarantine | null>(null)
  const [rawRefused, setRefused] = useState<string | null>(null)
  // Tracks which `done` epoch the current read answer belongs to so stale rows
  // from an earlier epoch never render beneath a post-act overflowed notice
  // while the follow-up re-read is in flight (issue 3812 F1/F2).
  const [settled, setSettled] = useState<number | null>(null)
  // A RE-READ AFTER THE ACT, not a local state patch (the `Escalations.tsx`
  // precedent): the list the surface then shows is the RECORD's answer to
  // "what is still destroyed and unreconciled", read back from the wire.
  const [done, markDone] = useActed('quarantine')
  // …and the WORD the act answered with, kept across that re-read because the
  // row it belongs to is gone by then. Only `overflowed` is shown: it is the
  // fact the operator would otherwise have to assume away.
  const [queued, setQueued] = useSeatFlag('quarantine:overflowed')
  const seatHandle = seat ? seat.handle : null
  const lastSeat = useRef<string | null>(seatHandle)
  useEffect(() => {
    if (lastSeat.current !== seatHandle) {
      lastSeat.current = seatHandle
      setQueued(false)
    }
  }, [seatHandle, setQueued])
  const onStart = useCallback(() => setQueued(false), [setQueued])
  const onReadmitted = useCallback((disposition: string) => {
    setQueued(disposition === 'overflowed')
    markDone()
  }, [setQueued, markDone])

  useEffect(() => {
    let live = true
    // Cleared before the re-read so an act that lands and a re-read that then
    // FAILS cannot render the old list beside an admission that it could not
    // be read (the `Escalations.tsx` precedent).
    setData(null)
    setRefused(null)
    setSettled(null)
    read('/api/console/quarantine')
      .then(async (r) => {
        if (r.ok) return r.json()
        // C4-3 gated this read (*"behind require_operator"*), so 401 is an
        // expected answer and it means something specific: not that the read
        // broke, but that this browser has no witnessed seat. Said in the
        // surface's own words rather than echoing the guard's flat server
        // sentence, because what a reader must know is what to DO. It rides
        // the amber admission branch below — NEVER the calm, which here would
        // report an unreadable dead-letter as "nothing was destroyed".
        // A43 quarantine:401 · A43-RAT 2026-08-15
        if (r.status === 401) {
          throw new Error('no operator is signed in — what a campus '
            + 'destroyed answers only to a witnessed seat')
        }
        const body = await r.json().catch(() => null)
        try {
          const detail = typeof body?.detail === 'string' ? body.detail : null
          // A43 quarantine:readfail · A43-RAT 2026-08-15
          throw new Error(detail || `the read failed (${r.status})`)
        } catch (err) {
          throw new Error(visibleOrFallback((err as Error).message, `the read failed (${r.status})`))
        }
      })
      // A 200 must carry the contract's array. A body that parses but is NOT
      // that shape — a falsy body, a proxy/cache page, any 200 that did not
      // come from this API — answered nothing in the contract, and `r.ok` is
      // true for all of them. Admit it rather than crash on `.length`: a
      // silent blank is DON'T 6 on a surface whose whole job is to stop a
      // destroyed report being invisible.
      .then((d) => {
        if (!live) return
        if (validOpenQuarantine(d)) {
          setData(d)
          setSettled(done)
        } else {
          // A43 quarantine:norecord · A43-RAT 2026-08-15
          setRefused('the read answered with no record')
          setSettled(done)
        }
      })
      .catch((err: Error) => {
        if (live) {
          setRefused(err.message)
          setSettled(done)
        }
      })
    return () => { live = false }
  }, [done, read])

  const data = settled === done ? rawData : null
  const refused = settled === done ? rawRefused : null

  // LOADING IS NOTHING (§7.2, DON'T 10) — the shell is painted and this
  // materializes when the read lands. No spinner, no skeleton. An already-
  // accepted `overflowed` disposition survives the in-flight follow-up read
  // without ever showing stale rows beneath it.
  if (!data && !refused && !queued) return null

  return (
    // THE SURFACE'S NAME to a screen-reader user, and a sighted reader
    // never meets it. Ratified in Round 3 — no register had ever carried it.
    // A43 quarantine:aria · A43-RAT 2026-08-15
    <section className="quarantine" aria-label="Destroyed — what the machine could not process">
      {refused && (
        // §7.3 / DON'T 2 — an amber admission (Voice 3 limit), NEVER the calm
        // and NEVER alarm. A surface that showed calm because the read failed
        // would be saying "nothing was destroyed", the most dangerous
        // possible lie about a dead-letter.
        // A43 quarantine:unreadable · A43-RAT 2026-08-15
        <p className="escrefused" role="status">
          <b>what the machine destroyed could not be read from this seat</b>
          {` — ${refused}`}
        </p>
      )}

      {queued && (
        // THE ACT'S OWN ANSWER, KEPT HONEST. `qqueued` is the ONE class this
        // file adds and it is deliberately UNSTYLED — every pixel comes from
        // `escrefused`, the section's own amber admission. It exists so this
        // note can be told apart from a failed read in the DOM (its witness
        // asserts on it) without minting a second visual dialect: a class
        // with no rule cannot fork the grammar.
        // `overflowed` means the cap had
        // no room: the report is visibly queued and will land when the queue
        // drains — it is NOT on the desk. Amber, because it is a limit
        // admitted (Voice 3) and not a failure.
        // A43 quarantine:overflowed · A43-RAT 2026-08-15
        <p className="escrefused qqueued" role="status">
          <b>it went back into the queue, not onto the desk</b>
          {' — the window was full, so it waits its turn in the law’s own '
           + 'order. It is not lost and it did not jump the queue.'}
        </p>
      )}

      {data && data.quarantined.length === 0 && (
        // §7.1 — THE BEST STATE. Near-dark calm, never a zero-state card, and
        // only ever shown on a read that ANSWERED (the branch above owns a
        // failed read), so a calm here is a true calm.
        // A43 quarantine:calm · A43-RAT 2026-08-15
        <p className="esccalm">
          The machine has destroyed nothing that is still unreconciled.
        </p>
      )}

      {data && data.quarantined.length > 0 && (
        <div className="card esccard">
          {/* the count carries its basis (DON'T 5) — never a bare number.
              A43 quarantine:count · A43-RAT 2026-08-15 */}
          <div className="escwhat">
            {`${data.quarantined.length} destroyed · never became a report`}
          </div>
          {data.quarantined.map((q) => (
            <QRow key={q.quarantine_id} q={q} seat={seat} onStart={onStart}
                  onReadmitted={onReadmitted} />
          ))}
        </div>
      )}
    </section>
  )
}
