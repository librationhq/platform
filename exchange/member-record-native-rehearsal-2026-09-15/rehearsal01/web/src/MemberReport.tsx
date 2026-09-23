import { useEffect, useLayoutEffect, useRef, useState, useSyncExternalStore } from 'react'
import { ReportPage } from './ReportPage'
import { memberReporting } from './memberReporting'
import type { MemberReporting } from './memberReporting'
import type { ReportSubmission } from './reportSubmission'

// The route tree continues to supply the standing emergency-help banner.
// This host owns context visibility; the server owns authentication and receipt scope.
export function MemberReport({ owner = memberReporting }: { owner?: MemberReporting }) {
  const state = useSyncExternalStore(owner.subscribe, owner.getSnapshot)
  const [handle, setHandle] = useState('')
  const [password, setPassword] = useState('')
  useLayoutEffect(() => {
    // Credentials last only within one published owner view. Refresh, pause,
    // auth and closure publish new snapshots, including batched transitions.
    // Clear before paint; ordinary local typing does not change this snapshot.
    setPassword('')
  }, [owner, state])
  const sessionStatus = useRef<HTMLDivElement>(null)
  const reportRegion = useRef<HTMLDivElement>(null)
  const editingPosition = useRef<{ submission: ReportSubmission; start: number; end: number;
    phase: 'editing' | 'preparation_failed'; direction: 'forward' | 'backward' | 'none' } | null>(null)
  useLayoutEffect(() => {
    if (state.action || state.status === 'closed') editingPosition.current = null
    if (state.status !== 'ready') return
    const position = editingPosition.current
    editingPosition.current = null
    if (!position || position.submission !== state.submission
      || state.submission.getSnapshot().phase !== position.phase
      || document.visibilityState === 'hidden' || document.activeElement !== document.body) return
    const input = reportRegion.current?.querySelector<HTMLTextAreaElement>('textarea#content')
    if (input) {
      input.focus({ preventScroll: true })
      input.setSelectionRange(position.start, position.end, position.direction)
    }
  }, [state])
  useEffect(() => {
    const refresh = () => {
      const current = owner.getSnapshot()
      const active = document.activeElement
      if (current.status === 'ready') {
        const phase = current.submission?.getSnapshot().phase
        // Keep only editing coordinates, bound to the exact held owner; never
        // retain the detached textarea or another copy of its narrative.
        editingPosition.current = current.submission && (phase === 'editing' || phase === 'preparation_failed')
          && active instanceof HTMLTextAreaElement && active.id === 'content'
          && reportRegion.current?.contains(active)
          ? { submission: current.submission, phase, start: active.selectionStart,
            end: active.selectionEnd, direction: active.selectionDirection } : null
      }
      if (document.visibilityState === 'hidden') owner.pause()
      else void owner.refresh()
    }
    const choseAnotherControl = (event: FocusEvent) => {
      if (event.target instanceof Node && event.target !== document.body
        && !reportRegion.current?.contains(event.target)) editingPosition.current = null
    }
    refresh()
    window.addEventListener('focus', refresh)
    window.addEventListener('pageshow', refresh)
    document.addEventListener('visibilitychange', refresh)
    document.addEventListener('focusin', choseAnotherControl)
    return () => {
      window.removeEventListener('focus', refresh)
      window.removeEventListener('pageshow', refresh)
      document.removeEventListener('visibilitychange', refresh)
      document.removeEventListener('focusin', choseAnotherControl)
      // A route remount reuses the same owner, but may not display its draft
      // until another context check succeeds. Disposal is an identity boundary.
      owner.pause()
    }
  }, [owner])
  const member = state.status === 'ready' ? state.context?.member : null
  const canSignOut = !state.action && Boolean(member || state.status === 'unavailable' || state.error)
  const clearingWarning = <p className="dim">
    Signing in or out clears this tab’s current report. A submitted report may already have been received.
  </p>
  return (
    <main className="member-report">
      <h1>Report a campus issue</h1>
      <section className="member-session" aria-labelledby="member-session-heading">
        <h2 id="member-session-heading" className="visually-hidden">Member session</h2>
        <div id="member-session-status" ref={sessionStatus} tabIndex={-1} role="status"
          aria-labelledby="member-session-heading" aria-live="polite" aria-atomic="true">
          {state.action === 'login' ? <p>Checking sign-in…</p>
            : state.action === 'logout' ? <p>Checking sign-out…</p>
              : state.error ? <p>{state.error}</p>
                : state.status === 'checking' ? <p>Checking your session…</p>
                  : state.status === 'unavailable' ? <p>Your session could not be checked. Check it again before continuing.</p>
                    : member ? <p>{member.display_name.trim()
                      ? `Signed in as ${member.display_name}.` : 'Signed in with your member session.'}</p> : null}
          {state.status === 'ready' && <p className="dim">
            {member ? 'Reporting with your member session.' : 'Reporting without a verified member session.'}
          </p>}
        </div>
        {!state.action && (state.status !== 'ready' || state.error) && state.status !== 'closed'
          && <button type="button" onClick={() => {
            // Deliberate retry may remove this control. Passive refresh and
            // later completion keep their existing focus behavior.
            sessionStatus.current?.focus({ preventScroll: true })
            void owner.refresh()
          }}>Check session</button>}
        {canSignOut && <>
          {clearingWarning}
          <button className="secondary" type="button" onClick={() => {
            // A deliberate sign-out removes this control. Recover immediately,
            // including browsers where a pointer click does not focus buttons.
            // No completion effect may take a later focus choice.
            sessionStatus.current?.focus({ preventScroll: true })
            void owner.logout()
          }}>Sign out</button>
        </>}
        {!member && state.status !== 'closed' && (
          <>
            <p className="dim">Sign-in is optional for reporting.</p>
            <details className="member-sign-in" onToggle={(event) => {
              if (!event.currentTarget.open) setPassword('')
            }}>
              <summary onClick={(event) => {
                // Native toggle events can coalesce across close/reopen. Clear
                // at the closing activation as well; keep native toggling intact.
                if (event.currentTarget.closest('details')?.open) setPassword('')
              }}>Sign in</summary>
            <form aria-label="Member sign-in" onSubmit={(event) => {
              event.preventDefault()
              const enteredPassword = password
              setPassword('')
              sessionStatus.current?.focus({ preventScroll: true })
              void owner.login(handle, enteredPassword)
            }}>
              {clearingWarning}
              <label htmlFor="member-handle">Member handle</label>
              <input id="member-handle" autoComplete="username" value={handle} required disabled={!!state.action}
                onChange={(event) => setHandle(event.target.value)} />
              <label htmlFor="member-password">Password</label>
              <input id="member-password" type="password" autoComplete="current-password" value={password}
                required disabled={!!state.action} onChange={(event) => setPassword(event.target.value)} />
              <button className="secondary" type="submit" disabled={!!state.action}>Sign in</button>
            </form>
            </details>
          </>
          )}
      </section>
      {/* Session controls remain outside this ref: choosing one cancels saved
          report focus even if context verification subsequently removes it. */}
      <div ref={reportRegion}>
        {state.status === 'ready' && state.submission && <ReportPage submission={state.submission} />}
      </div>
    </main>
  )
}
