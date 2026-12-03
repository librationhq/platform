import { useCallback, useEffect, useRef, useState } from 'react'

import { hasVisibleCharacter } from './reason'
import { useAct, useDraft, useInFlight } from './session'

// SEAM 2 (issue 563) — APPROVED-NOTICE RECALL IN THE CASE-ROOM.
//
// `POST /api/console/notices/{notice_id}/withdraw` (safety fork 1, founder
// ruling 2026-08-12) lets a named human end an approved-but-undispatched
// notice before dispatch begins. `Holds.tsx` explicitly points operators to
// the case-room for this recall; until this panel landed, `CaseRoom.tsx`
// rendered no act for `state === 'approved'`.
//
// **UNRATIFIED / DRAFT COPY (APPROVAL.md rule 5):** this file lives beside
// `CaseRoom.tsx` so none of `CaseRoom.tsx`'s 41 founder-ratified sentences
// or its pinned 110 ruled-surface scan count moves. Every rendered sentence
// here is marked DRAFT, carries the `DRAFT, not locked` notice on screen
// (the `Holds.tsx` precedent), and is pinned by `WITHDRAW_PANEL_PENDING` in
// `packages/spine/tests/test_console_panel_sentences.py`.

export type WithdrawNotice = { notice_id: string }
export type Seat = { handle: string; display_name: string }

/** THE HOLD'S DURATION (§7.5) — equal to `--dur-hold-sign` and every sibling's
 *  `HOLD_MS`; held equal by `test_console_design.py`. Reduced motion does not
 *  touch it (`data-safety-motion` on `.holdring`). */
export const HOLD_MS = 900

/** THE CEREMONY — §7.5 exactly: pointer-hold or Space-hold, NEVER Enter, an
 *  early release committing nothing, the 900ms ink ring on the fill face, the
 *  `.fill small` accountability line naming the human, and the weight-note
 *  beside it. Kept in the same file as `WithdrawPanel` so the reason-gate AST
 *  check traces `disabled={!ready}` back to `hasVisibleCharacter(reason)`. */
function HoldToSign(
  { actId, labelledBy, describedBy, ready, label, small, onCommit, children }:
  { actId: string; labelledBy: string; describedBy: string; ready: boolean
    label: string; small: string; onCommit: () => void
    children: React.ReactNode },
) {
  const [holding, setHolding] = useState(false)
  const timer = useRef<ReturnType<typeof setTimeout> | null>(null)
  const stop = useCallback(() => {
    if (timer.current !== null) clearTimeout(timer.current)
    timer.current = null
    setHolding(false)
  }, [])
  useEffect(() => stop, [stop])

  const commit = () => {
    stop()
    onCommit()
  }

  function start() {
    if (!ready || timer.current !== null) return
    setHolding(true)
    timer.current = setTimeout(commit, HOLD_MS)
  }

  return (
    <div className="actrow">
      <button
        type="button"
        id={actId}
        className={`fill signhold${holding ? ' holding' : ''}`}
        disabled={!ready}
        aria-labelledby={labelledBy}
        aria-describedby={describedBy}
        // POINTER-HOLD OR SPACE-HOLD, NEVER ENTER (§7.5's keyboard law).
        onPointerDown={start}
        onPointerUp={stop}
        onPointerLeave={stop}
        onPointerCancel={stop}
        onKeyDown={(e) => {
          if (e.key === 'Enter') e.preventDefault()
          if (e.key === ' ' && !e.repeat) { e.preventDefault(); start() }
        }}
        onKeyUp={(e) => { if (e.key === ' ') stop() }}
        onBlur={stop}
      >
        {label}
        <small>{small}</small>
        <span className="holdring" data-safety-motion aria-hidden="true" />
      </button>
      {children}
    </div>
  )
}

/** **APPROVED-NOTICE RECALL PANEL** — rendered by `CaseRoom.tsx` ONLY when
 *  `n.state === 'approved'`. Posts `{ reason }` (and no actor field — the
 *  withdrawer comes from the signed session cookie) to
 *  `POST /api/console/notices/${n.notice_id}/withdraw`, reloads the case on
 *  success, and preserves the draft while surfacing the server's own sentence
 *  on refusal or error. Every sentence below is DRAFT (unratified). */
export function WithdrawPanel(
  { n, seat, onWithdrawn }:
  { n: WithdrawNotice; seat: Seat | null; onWithdrawn: () => void },
) {
  const [reason, setReason] = useDraft(`withdraw:${n.notice_id}`)
  const answer = useAct(setReason)
  // in flight is the seat's, not this mount's (issue 941, slice 0), keyed
  // by the address the fetch below posts to.
  const [sending, once] = useInFlight(`/api/console/notices/${n.notice_id}/withdraw`)
  const [refused, setRefused] = useState<string | null>(null)

  const ready = hasVisibleCharacter(reason) && !sending

  async function withdraw() {
    setRefused(null)
    try {
      const r = answer(await fetch(`/api/console/notices/${n.notice_id}/withdraw`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        // A REASON AND NOTHING ELSE. `WithdrawIn` forbids extra fields; the
        // withdrawer is the session's witnessed operator.
        body: JSON.stringify({ reason }),
      }))
      if (!r.ok) {
        const body = await r.json().catch(() => null)
        // W-1: only a string detail is the server's own sentence; a 422 list
        // or empty body earns the fallback below.
        const detail = typeof body?.detail === 'string' ? body.detail : null
        throw new Error(detail || `the withdrawal was refused (${r.status})`)
      }
      onWithdrawn()
    } catch (e) {
      const msg = e instanceof Error && e.message
        ? e.message
        : 'the withdrawal could not be sent'
      setRefused(msg)
    }
  }

  const commit = () => { void once(withdraw) }

  // Row-unique (issue 1090) ids keyed by `n.notice_id` so two approved notices on
  // one card never share an id or an accessible name.
  const idSpan = `withdraw-id-${n.notice_id}`
  const termsId = `withdraw-terms-${n.notice_id}`
  const labelId = `withdraw-label-${n.notice_id}`
  const inputId = `withdraw-${n.notice_id}`
  const actId = `withdraw-act-${n.notice_id}`
  const weightId = `weight-withdraw-${n.notice_id}`

  return (
    <div className="theact withdrawact">
      {/* DRAFT — not seated */}
      <h4>Withdraw this notice</h4>
      {/* DRAFT — not seated */}
      <p className="terms" id={termsId}>
        Notice <span className="mono" id={idSpan}>{n.notice_id}</span> is
        approved and not yet dispatching. Withdrawing ends it before dispatch;
        the prior approval stays on the sealed record.
      </p>
      {/* DRAFT mark (APPROVAL.md rule 5; Holds.tsx precedent) */}
      <p className="exportnote">DRAFT, not locked</p>
      {seat ? (
        <>
          {/* DRAFT — not seated */}
          <label className="reasonlabel" id={labelId} htmlFor={inputId}>
            Why you are withdrawing, in your words
          </label>
          <input
            id={inputId}
            className="reasonin"
            aria-labelledby={`${idSpan} ${labelId}`}
            aria-describedby={termsId}
            value={reason}
            disabled={sending}
            onChange={(e) => setReason(e.target.value)}
          />
          <HoldToSign
            actId={actId}
            labelledBy={`${idSpan} ${actId}`}
            describedBy={`${termsId} ${weightId}`}
            ready={ready}
            label="Hold to withdraw"
            small={`withdrawn by ${seat.display_name} · reason required · sealed`}
            onCommit={commit}
          >
            {/* DRAFT — not seated */}
            <p className="wnote" id={weightId}>
              <b>This notice stops before dispatch.</b>{' '}
              The hold is the weight.
              <span className="wmeta">
                your reason is sealed on the record under your name — if
                dispatch has already started, the server refuses this withdrawal
              </span>
            </p>
          </HoldToSign>
          {refused && (
            <p className="refused" role="status">{refused}</p>
          )}
        </>
      ) : (
        /* DRAFT — not seated */
        <p className="unsigned">
          Asking is free; acting signs your name. Sign in to withdraw this
          notice.
        </p>
      )}
    </div>
  )
}
