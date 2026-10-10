import { useEffect, useRef, useState } from 'react'
import { SafetyLine } from './SafetyLine'

// The member report surface — §6 step 1's daylight half. Laws carried
// here: the standing safety line above everything (SafetyLine) · the
// queued-banner mortality honesty (W2-A1: a browser tab is not durable
// storage and pretending otherwise is a silent-loss path) · on
// emergency_redirect the §5.8 deflection renders and the seal stages AT
// that render (Deflection's effect) · fictional registers only (the dev
// session member is @example.edu).

// Phase-1: no session layer exists yet, so this is a SELF-ASSERTED
// contact, not an authenticated identity — the server records the
// report at the `unverified` tier and says so. The local-auth session
// layer replaces this constant and raises the tier honestly.
const DEV_MEMBER = 'member-demo@example.edu'

type Result = {
  disposition: 'admitted' | 'queued'
  card_id: string | null
  report_id: string | null
  emergency_redirect: boolean
  safety_line_elevated?: unknown
}

export function ReportPage() {
  const [text, setText] = useState('')
  const [state, setState] = useState<'idle' | 'sending' | 'done' | 'failed'>(
    'idle',
  )
  const [result, setResult] = useState<Result | null>(null)
  const statusRef = useRef<HTMLDivElement>(null)
  const [completion, setCompletion] = useState(0)
  const responseLatch = useRef(false)
  const [responseElevated, setResponseElevated] = useState(false)
  const live = useRef(false)
  const submissionGeneration = useRef(0)
  const submissionController = useRef<AbortController | null>(null)
  useEffect(() => {
    live.current = true
    return () => {
      live.current = false
      ++submissionGeneration.current
      submissionController.current?.abort()
      submissionController.current = null
    }
  }, [])
  // §5.1a(iv): uncertainty keeps help prominent. Only a successful,
  // explicit false can reduce it to the permanent root safety strip.
  const [elevateSafetyLine, setElevateSafetyLine] = useState(true)
  const [guidanceFocused, setGuidanceFocused] = useState(false)
  useEffect(() => {
    const controller = new AbortController()
    let active = true
    async function readPosture() {
      try {
        const response = await fetch('/api/intake/safety-posture', {
          signal: controller.signal,
        })
        if (!response.ok) return
        const posture: unknown = await response.json()
        if (active && typeof posture === 'object' && posture !== null
            && !Array.isArray(posture) && 'elevate_safety_line' in posture
            && posture.elevate_safety_line === false && !responseLatch.current) {
          setElevateSafetyLine(false)
        }
      } catch {
        // A failed read cannot lower the posture or block the form/help.
      }
    }
    void readPosture()
    return () => {
      active = false
      controller.abort()
    }
  }, [])

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    if (!live.current || submissionController.current) return
    const controller = new AbortController()
    submissionController.current = controller
    const generation = ++submissionGeneration.current
    const current = () => live.current
      && submissionGeneration.current === generation && !controller.signal.aborted
    setState('sending')
    try {
      const r = await fetch('/api/reports', {
        method: 'POST',
        signal: controller.signal,
        headers: { 'Content-Type': 'application/json' },
        // The channel, tier and provenance remain the SERVER's facts.
        body: JSON.stringify({
          reporter_ref: DEV_MEMBER,
          content_text: text,
        }),
      })
      if (!r.ok) throw new Error(r.statusText)
      const body: unknown = await r.json()
      if (!current()) return
      if (typeof body !== 'object' || body === null || Array.isArray(body)) {
        throw new Error('Invalid report response')
      }
      const received = body as Result
      if (received.safety_line_elevated === true) {
        responseLatch.current = true
        setResponseElevated(true)
      }
      setResult(received)
      setState('done')
      setCompletion((value) => value + 1)
    } catch {
      // Client abort/departure is not evidence of server cancellation/nonreceipt.
      if (current()) {
        setState('failed')
        setCompletion((value) => value + 1)
      }
    } finally {
      if (submissionController.current === controller) submissionController.current = null
    }
  }

  useEffect(() => {
    if (completion > 0 && (state === 'done' || state === 'failed')) {
      statusRef.current?.focus()
    }
  }, [completion, state])

  if (state === 'done' && result?.emergency_redirect) {
    // A queued submission has no report_id yet — the deflection still
    // renders (guidance to a person never waits on a queue), but its
    // seal needs a report to attach to, so it seals only when there is
    // one. Claiming a seal for a record that does not exist would be
    // the false event the whole seal-at-render rule exists to prevent.
    return (
      <Deflection
        reportId={result.report_id}
        queued={result.disposition === 'queued'}
      />
    )
  }

  const showGuidance = elevateSafetyLine || responseElevated || guidanceFocused
  const completedGuidance = state === 'done' && result !== null
  const guidance = (
    <section
      className="intake-emergency-guidance"
      aria-labelledby="intake-emergency-heading"
      onFocus={() => setGuidanceFocused(true)}
      onBlur={(event) => {
        // A safe reply must not remove the link someone is using.
        if (!event.currentTarget.contains(event.relatedTarget)) {
          setGuidanceFocused(false)
        }
      }}
    >
      <h2 id="intake-emergency-heading">If someone may be in danger</h2>
      <SafetyLine />
    </section>
  )

  return (
    <main>
      <h1>Report a campus issue</h1>
      <p className="dim">
        Reporting as {DEV_MEMBER} (local dev session — fictional).
      </p>
      {showGuidance && !completedGuidance && guidance}
      <form onSubmit={submit} aria-describedby="report-status">
        <label htmlFor="content">What is happening, and where?</label>
        <textarea
          id="content"
          required
          rows={5}
          maxLength={20000}
          value={text}
          onChange={(e) => setText(e.target.value)}
          disabled={state === 'sending'}
        />
        <button type="submit" disabled={state === 'sending' || !text.trim()}>
          {state === 'sending' ? 'Sending…' : 'Send report'}
        </button>
      </form>
      <div
        id="report-status"
        ref={statusRef}
        tabIndex={-1}
        role="status"
        aria-live="polite"
      >
        {/* Identity changes on every completion; the live status node stays. */}
        <div key={completion}>
          {showGuidance && completedGuidance && guidance}
          {state === 'sending' && (
            <div className="banner banner--pending">
              <strong>Not yet received.</strong> If this page closes before
              confirmation, your report is NOT saved. Call Campus Facilities{' '}
              <strong>555-0100 (demo)</strong>, or use the manual path.
            </div>
          )}
          {/* Ruling 201: unseated words render under the DRAFT mark.
              ponytail: a static mark; WS-1's instrument refuses them on a
              real campus, and until it lands this page is fictional only. */}
          {state === 'failed' && (
            <div className="banner banner--pending">
              {/* A failed reply is not proof the server did not commit. */}
              <strong>We could not confirm that your report was
              received.</strong> Your words are still in the form. You can
              send them again. To reach someone by phone, call Campus
              Facilities at <a href="tel:555-0100">555-0100 (demo)</a>. If
              anyone is in danger, call <a href="tel:911">911</a> now.{' '}
              <small>DRAFT — not seated</small>
            </div>
          )}
          {state === 'done' && result && !result.emergency_redirect &&
            result.disposition === 'admitted' && result.card_id && (
            <div className="banner banner--ok">
              <strong>Received.</strong> Your report is on the record under
              reference <code>{result.card_id.slice(0, 8)}</code>. Keep this
              reference. Use it if you ask about this report.{' '}
              <small>DRAFT — not seated</small>
            </div>
          )}
          {state === 'done' && result && !result.emergency_redirect &&
            result.disposition === 'queued' && (
            <div className="banner">
              <strong>Received, and waiting in line.</strong> Campus is
              getting an unusual number of reports right now, so yours is
              queued rather than opened yet — it is saved, it is not lost,
              and it will be picked up. It does not have a reference
              number until then.{' '}
              <strong>If this is urgent, do not wait for us.</strong> Call
              Campus Facilities <strong>555-0100 (demo)</strong>, or 911 if
              anyone is in danger.
            </div>
          )}
        </div>
      </div>
    </main>
  )
}

function Deflection({
  reportId,
  queued,
}: {
  reportId: string | null
  queued: boolean
}) {
  // §5.8: the deflection RENDERED — seal it now, exactly once. The seal
  // fires from the render effect, never from the submit path: a seal for
  // an unshown surface would be a false event.
  const sealed = useRef(false)
  const headingRef = useRef<HTMLHeadingElement>(null)
  const focused = useRef(false)
  useEffect(() => {
    if (!focused.current && headingRef.current) {
      focused.current = true
      headingRef.current.focus()
    }
  }, [])
  useEffect(() => {
    // No reportId means the submission is QUEUED: the guidance below is
    // shown regardless (it is for the person, not the record), but there
    // is no report to seal against yet. Sealing anyway would attest a
    // deflection on a record that does not exist.
    if (reportId === null || sealed.current) return
    sealed.current = true
    void fetch(`/api/reports/${reportId}/deflection-rendered`, {
      method: 'POST',
    })
  }, [reportId])

  return (
    <main className="deflection">
      <h1 ref={headingRef} tabIndex={-1}>If someone may be in danger, call 911 now</h1>
      <p>
        Your words suggest this could be an emergency. <strong>Call 911</strong>,
        or Campus Safety at <strong>555-0199 (demo)</strong> — a person
        answers, immediately.
      </p>
      {queued ? (
        <p>
          Your report is <strong>saved but still waiting in line</strong> —
          campus is receiving an unusual number of reports right now, so
          it has not been opened yet and has no reference number.{' '}
          <strong>Do not wait for it.</strong> Call the numbers above.
        </p>
      ) : (
        <p>
          Your report was <strong>not discarded</strong> — it continues on
          the normal path too, and the campus team will see it.
          Redirecting you to people is a step we record, not an exit.
        </p>
      )}
      <p className="dim">
        This screen is shown by a fixed rule, before any AI reads your
        report. It errs toward showing you this — a false alarm here is
        cheap; a missed emergency is not.
      </p>
    </main>
  )
}
