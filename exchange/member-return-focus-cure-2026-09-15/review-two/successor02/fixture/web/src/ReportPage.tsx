import { useEffect, useRef, useSyncExternalStore } from 'react'
import { reportTextTooLong } from './reportSubmission'
import type { ReportSubmission } from './reportSubmission'

// Prospective R3 surface. New affirmative/help wording requires its reserved
// enactment; this candidate is not authority to send or a claim of staffing.
export function ReportPage({ submission,
  reporterDescription = 'Reporting without a verified member session.',
}: { submission: ReportSubmission; reporterDescription?: string }) {
  const state = useSyncExternalStore(submission.subscribe, submission.getSnapshot)
  const statusRef = useRef<HTMLDivElement>(null)
  const formRef = useRef<HTMLFormElement>(null)
  const contentRef = useRef<HTMLTextAreaElement>(null)
  const previousPhase = useRef(state.phase)
  const canEdit = state.phase === 'editing' || state.phase === 'preparation_failed'
  const tooLong = reportTextTooLong(state.text)
  const receipt = state.receipt
  useEffect(() => {
    const previous = previousPhase.current
    previousPhase.current = state.phase
    const active = document.activeElement
    const ownsFocus = active === document.body
      || statusRef.current?.contains(active) || formRef.current?.contains(active)
    if (!ownsFocus) return
    // A new failure needs its status announced; returning to an existing
    // failure must preserve the editable field restored by the session host.
    if (state.phase === 'preparation_failed' && previous === state.phase
      && formRef.current?.contains(active)) return
    if (state.phase === 'editing' && (previous === 'received' || previous === 'uncertain')) {
      contentRef.current?.focus()
    } else if (['sending', 'received', 'uncertain', 'preparation_failed'].includes(state.phase)) {
      statusRef.current?.focus()
    }
  }, [state.phase])

  return (
    <main>
      <h1>Report a campus issue</h1>
      <p className="dim">{reporterDescription}</p>
      {state.earlierUnconfirmed && (
        <p className="banner">An earlier submission remains unconfirmed. It may already have been received.</p>
      )}
      {state.phase !== 'received' && (
        <form ref={formRef} onSubmit={(event) => { event.preventDefault(); void submission.send() }}
          aria-describedby="report-status">
          <label htmlFor="content">What is happening, and where?</label>
          <textarea id="content" ref={contentRef} rows={5}
            required={!state.affirmative} value={state.text} readOnly={!canEdit}
            aria-invalid={tooLong || undefined}
            aria-describedby={tooLong ? 'report-length-error' : undefined}
            onChange={(event) => submission.edit(event.target.value, state.affirmative)} />
          {tooLong && <p id="report-length-error">The report is too long. Shorten it before sending.</p>}
          <label>
            <input type="checkbox" checked={state.affirmative} disabled={!canEdit}
              onChange={(event) => submission.edit(state.text, event.target.checked)} />
            I am asking for emergency help with this report.
          </label>
          <p className="dim">AI helps organize reports. People remain responsible for decisions.</p>
          {canEdit && (
            <button type="submit" disabled={tooLong || (!state.text.trim() && !state.affirmative)}>Send report</button>
          )}
          {state.phase === 'sending' && <button type="submit" disabled>Sending…</button>}
        </form>
      )}
      <div id="report-status" ref={statusRef} tabIndex={-1} role="status" aria-live="polite">
        {state.phase === 'preparation_failed' && (
          <p className="banner banner--pending">The report could not be prepared. No request was sent. Try again.</p>
        )}
        {state.phase === 'sending' && (
          <p className="banner banner--pending">Waiting for confirmation. Receipt has not been confirmed on this page.</p>
        )}
        {state.phase === 'uncertain' && (
          <>
            <p className="banner banner--pending">
              Receipt is unconfirmed. Your report may already have been received.
              Try again to check the same submission.
            </p>
            {state.inputRejected && (
              <p>The server could not validate this submission. Starting a separate report keeps this text so you can edit it.</p>
            )}
            <button type="button" onClick={() => { void submission.send() }}>Try again</button>
            <p>Starting a separate report leaves this submission unconfirmed and may create another report.</p>
            <button type="button" onClick={submission.startAnother}>Start a separate report</button>
          </>
        )}
        {state.phase === 'received' && receipt && (
          <>
            <p className="banner banner--ok"><strong>Received.</strong> Reference <code>{receipt.receipt_id}</code>.</p>
            {receipt.admission_state === 'admitted' && <p>The report has been admitted for processing.</p>}
            {receipt.admission_state === 'overflowed' && <p>The report is saved and waiting for admission.</p>}
            {receipt.admission_state === 'pending' && <p>The report is saved. Admission is pending.</p>}
            {receipt.admission_state === 'unavailable' && <p>The report is saved. Its admission status is unavailable.</p>}
            <p>This receipt does not confirm that a person has read the report or accepted responsibility.</p>
            <button type="button" onClick={submission.startAnother}>Start another report</button>
          </>
        )}
      </div>
      {state.phase !== 'received' && (
        <p className="dim">This page keeps the current submission only while this tab remains open.
          Reloading or closing it loses this page’s retry information.</p>
      )}
      {(state.affirmative || receipt?.emergency_redirect) && <EmergencyGuidance />}
    </main>
  )
}

function EmergencyGuidance() {
  // Guidance performs no contact, dispatch or render-attestation request.
  return (
    <section className="deflection" aria-labelledby="emergency-guidance">
      <h2 id="emergency-guidance">If someone may be in danger, call 911 now</h2>
      <p>Call 911, or Campus Safety at <strong>555-0199 (demo)</strong>.</p>
      <p>Submitting this report does not confirm that someone has responded. Do not wait for a receipt to seek emergency help.</p>
    </section>
  )
}
