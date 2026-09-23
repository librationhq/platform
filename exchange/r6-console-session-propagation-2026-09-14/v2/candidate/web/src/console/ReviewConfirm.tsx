import { useEffect, useId, useLayoutEffect, useRef, useState } from 'react'
import type { ReactNode, RefObject } from 'react'

export type ConfirmationResult =
  | { kind: 'completed'; message: string }
  | { kind: 'refused'; message: string }
  | { kind: 'uncertain'; message: string }

type Props<T, R> = {
  /** An action adapter explicitly copies immutable scalar values. This
   * component neither serializes arbitrary props nor invents server binding. */
  proposal: T
  revision: string
  ready: boolean
  openLabel: string
  confirmLabel: string
  editing: ReactNode
  editFocusRef?: RefObject<HTMLElement | null>
  prepareReview: (proposal: T) => Promise<R>
  renderReview: (snapshot: R) => ReactNode
  confirmDetails?: (snapshot: R) => ReactNode
  onConfirm: (snapshot: R) => Promise<ConfirmationResult>
  onCancel: () => void
  changedMessage: string
  uncertainMessage: string
  preparingMessage: string
  pendingMessage: string
}

/** Native, untimed review before a distinct explicit act. Adapters own wire
 * authority, exact server binding, outcome classification and reconciliation.
 * An uncertain attempt stays locked for this mounted action; dismissing its
 * review does not clear it. A new prop value does not authorize another try. */
export function ReviewConfirm<T, R>({ proposal, revision, ready, openLabel,
  confirmLabel, editing, editFocusRef, prepareReview, renderReview, confirmDetails, onConfirm, onCancel,
  changedMessage, uncertainMessage, preparingMessage, pendingMessage }: Props<T, R>) {
  const [review, setReview] = useState<{ snapshot: R; revision: string; epoch: number } | null>(null)
  const [opening, setOpening] = useState(false)
  const preparing = useRef(false)
  const openingAttempt = useRef(0)
  const [sending, setSending] = useState(false)
  const [result, setResult] = useState<ConfirmationResult | null>(null)
  const started = useRef(false)
  const attempt = useRef<ConfirmationResult | null>(null)
  const current = useRef({ revision, ready, epoch: 0 })
  if (current.current.revision !== revision || current.current.ready !== ready) {
    current.current = { revision, ready, epoch: current.current.epoch + 1 }
  }
  const opener = useRef<HTMLButtonElement>(null)
  const heading = useRef<HTMLHeadingElement>(null)
  const statusNode = useRef<HTMLParagraphElement>(null)
  const restoreFocus = useRef(false)
  const id = useId()
  const changed = !!review && (review.epoch !== current.current.epoch || !ready)
  const locked = started.current || result?.kind === 'uncertain'
    || result?.kind === 'completed'

  useEffect(() => {
    if (review) heading.current?.focus()
    else if (restoreFocus.current && !opening) {
      if (opener.current?.disabled) {
        const edit = editFocusRef?.current
        if (edit?.isConnected && !edit.matches(':disabled, [aria-disabled="true"]')
          && !edit.closest('[hidden], [inert]')) edit.focus()
        // An unknown result can keep an action with no edit field locked.
        // Only this explicit leave restores focus; late results do not set it.
        if (!edit || document.activeElement !== edit) statusNode.current?.focus()
      } else opener.current?.focus()
      restoreFocus.current = false
    }
  }, [review, opening, editFocusRef])

  // Native disabling can drop focus from the control that was activated.
  // Establish its truthful status as the next focus target before paint;
  // recovery controls follow that status in document order.
  useLayoutEffect(() => {
    if (opening || sending || result) statusNode.current?.focus()
  }, [opening, sending, result])

  async function open() {
    if (review || locked || started.current || preparing.current || !ready
      || attempt.current?.kind === 'completed'
      || attempt.current?.kind === 'uncertain') return
    const openingEpoch = current.current.epoch
    const attemptId = ++openingAttempt.current
    preparing.current = true
    setOpening(true)
    setResult(null)
    attempt.current = null
    try {
      const snapshot = await prepareReview(proposal)
      if (attemptId !== openingAttempt.current) return
      if (current.current.epoch !== openingEpoch || !current.current.ready) {
        setResult({ kind: 'refused', message: changedMessage })
      } else {
        setReview({ snapshot, revision, epoch: openingEpoch })
      }
    } catch (error) {
      if (attemptId !== openingAttempt.current) return
      setResult({ kind: 'refused', message: error instanceof Error
        ? error.message : changedMessage })
    } finally {
      if (attemptId === openingAttempt.current) {
        preparing.current = false
        setOpening(false)
      }
    }
  }

  function cancelOpening() {
    openingAttempt.current += 1
    preparing.current = false
    restoreFocus.current = true
    setOpening(false)
    onCancel()
  }

  function leave(cancel: boolean) {
    if (started.current) return
    // Retain an unknown/completed result, including its no-retry boundary.
    if (result?.kind === 'refused') setResult(null)
    restoreFocus.current = true
    setReview(null)
    if (cancel) onCancel()
  }

  async function confirm() {
    if (!review || locked || started.current || attempt.current || review.epoch !== current.current.epoch
      || !current.current.ready) return
    // Synchronous latch: a second event cannot outrun a React state update.
    started.current = true
    setSending(true)
    let outcome: ConfirmationResult
    try {
      outcome = await onConfirm(review.snapshot)
    } catch {
      outcome = { kind: 'uncertain', message: uncertainMessage }
    }
    // Even a definite refusal requires returning to editing and opening a
    // fresh review. The final button cannot simply be pressed a second time.
    attempt.current = outcome
    setResult(outcome)
    setSending(false)
    started.current = false
  }

  const attemptStatus = (sending || result) && <p className="refused"
    ref={statusNode} role="status" tabIndex={-1}>
    {sending ? pendingMessage : result?.message}
  </p>

  return <div className="reviewconfirm">
    <div hidden={!!review}>{editing}</div>
    {!review && !opening && attemptStatus}
    {/* Keep the opener's actual DOM node distinct from the final button.
        Its click can only open; the newly rendered final control receives
        neither that event nor automatic focus. */}
    <button ref={opener} type="button" className="fill"
      hidden={!!review} disabled={!ready || locked || opening}
      aria-busy={opening || undefined} onClick={open}>
      {openLabel}
    </button>
    {opening && <>
      <p className="refused" ref={statusNode} role="status" tabIndex={-1}>
        {preparingMessage}
      </p>
      <button type="button" className="ghost" onClick={cancelOpening}>
        Cancel review
      </button>
    </>}
    {review && <section aria-labelledby={`${id}-title`}
      aria-busy={sending || undefined}>
      <h3 id={`${id}-title`} ref={heading} tabIndex={-1}>{openLabel}</h3>
      {renderReview(review.snapshot)}
      {changed && <p className="refused" role="status">{changedMessage}</p>}
      {attemptStatus}
      <div className="actrow">
        <button type="button" className="ghost" onClick={() => leave(false)} disabled={sending}>
          Back to edit
        </button>
        <button type="button" className="ghost" onClick={() => leave(true)} disabled={sending}>
          Cancel review
        </button>
        <button type="button" className="fill" onClick={confirm}
          aria-label={confirmLabel}
          aria-describedby={confirmDetails ? `${id}-actor` : undefined}
          disabled={changed || sending || !!result || locked}>
          {confirmLabel}
          {confirmDetails && <small id={`${id}-actor`}>{confirmDetails(review.snapshot)}</small>}
        </button>
      </div>
    </section>}
  </div>
}
