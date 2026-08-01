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

type Result = { card_id: string; report_id: string; emergency_redirect: boolean }

export function ReportPage() {
  const [text, setText] = useState('')
  const [state, setState] = useState<'idle' | 'sending' | 'done' | 'failed'>(
    'idle',
  )
  const [result, setResult] = useState<Result | null>(null)
  const statusRef = useRef<HTMLDivElement>(null)

  async function submit(e: React.FormEvent) {
    e.preventDefault()
    setState('sending')
    try {
      const r = await fetch('/api/reports', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        // The channel and the tier are the SERVER's facts, never ours to
        // assert — the edge refuses a body that claims either.
        body: JSON.stringify({
          reporter_ref: DEV_MEMBER,
          content_text: text,
          provenance: { source: 'member_web', chain: 'direct' },
        }),
      })
      if (!r.ok) throw new Error(await r.text())
      setResult(await r.json())
      setState('done')
    } catch {
      setState('failed')
    }
  }

  useEffect(() => {
    if (state === 'done' || state === 'failed') statusRef.current?.focus()
  }, [state])

  if (state === 'done' && result?.emergency_redirect) {
    return <Deflection reportId={result.report_id} />
  }

  return (
    <main>
      <SafetyLine />
      <h1>Report a campus issue</h1>
      <p className="dim">
        Reporting as {DEV_MEMBER} (local dev session — fictional).
      </p>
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
        {state === 'sending' && (
          <div className="banner banner--pending">
            <strong>Not yet received.</strong> If this page closes before
            confirmation, your report is NOT saved — call or use the manual
            path: Campus Facilities <strong>555-0100 (demo)</strong>.
          </div>
        )}
        {state === 'failed' && (
          <div className="banner banner--pending">
            <strong>Not received.</strong> The send failed and this page
            cannot retry for you durably. Please try again, or call Campus
            Facilities <strong>555-0100 (demo)</strong>.
          </div>
        )}
        {state === 'done' && result && !result.emergency_redirect && (
          <div className="banner banner--ok">
            <strong>Received.</strong> Your report is on the record —
            reference <code>{result.card_id.slice(0, 8)}</code>. A named
            person owns what happens next; you can ask about this report
            with that reference.
          </div>
        )}
      </div>
    </main>
  )
}

function Deflection({ reportId }: { reportId: string }) {
  // §5.8: the deflection RENDERED — seal it now, exactly once. The seal
  // fires from the render effect, never from the submit path: a seal for
  // an unshown surface would be a false event.
  const sealed = useRef(false)
  useEffect(() => {
    if (sealed.current) return
    sealed.current = true
    void fetch(`/api/reports/${reportId}/deflection-rendered`, {
      method: 'POST',
    })
  }, [reportId])

  return (
    <main className="deflection">
      <h1>If someone may be in danger, call 911 now</h1>
      <p>
        Your words suggest this could be an emergency. <strong>Call 911</strong>,
        or Campus Safety at <strong>555-0199 (demo)</strong> — a person
        answers, immediately.
      </p>
      <p>
        Your report was <strong>not discarded</strong> — it continues on
        the normal path too, and the campus team will see it. Redirecting
        you to people is a step we record, not an exit.
      </p>
      <p className="dim">
        This screen is shown by a fixed rule, before any AI reads your
        report. It errs toward showing you this — a false alarm here is
        cheap; a missed emergency is not.
      </p>
    </main>
  )
}
