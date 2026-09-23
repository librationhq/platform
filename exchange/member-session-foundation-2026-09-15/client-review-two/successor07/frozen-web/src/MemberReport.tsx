import { useEffect, useState, useSyncExternalStore } from 'react'
import { ReportPage } from './ReportPage'
import { memberReporting } from './memberReporting'
import type { MemberReporting } from './memberReporting'

// The route tree continues to supply the standing emergency-help banner.
// This host owns context visibility; the server owns authentication and receipt scope.
export function MemberReport({ owner = memberReporting }: { owner?: MemberReporting }) {
  const state = useSyncExternalStore(owner.subscribe, owner.getSnapshot)
  const [handle, setHandle] = useState('')
  const [password, setPassword] = useState('')
  useEffect(() => {
    const refresh = () => {
      if (document.visibilityState === 'hidden') owner.pause()
      else void owner.refresh()
    }
    refresh()
    window.addEventListener('focus', refresh)
    window.addEventListener('pageshow', refresh)
    document.addEventListener('visibilitychange', refresh)
    return () => {
      window.removeEventListener('focus', refresh)
      window.removeEventListener('pageshow', refresh)
      document.removeEventListener('visibilitychange', refresh)
      // A route remount reuses the same owner, but may not display its draft
      // until another context check succeeds. Disposal is an identity boundary.
      owner.pause()
    }
  }, [owner])
  const member = state.status === 'ready' ? state.context?.member : null
  return (
    <>
      <section aria-labelledby="member-session-heading">
        <h2 id="member-session-heading">Member session</h2>
        <div role="status" aria-live="polite">
          {state.action === 'login' ? <p>Checking sign-in…</p>
            : state.action === 'logout' ? <p>Checking sign-out…</p>
              : state.error ? <p>{state.error}</p>
                : state.status === 'checking' ? <p>Checking your session…</p>
                  : state.status === 'unavailable' ? <p>Your session could not be checked. Check it again before continuing.</p>
                    : member ? <p>{member.display_name.trim()
                      ? `Signed in as ${member.display_name}.` : 'Signed in with your member session.'}</p> : null}
        </div>
        {!state.action && (state.status !== 'ready' || state.error) && state.status !== 'closed'
          && <button type="button" onClick={() => { void owner.refresh() }}>Check session</button>}
        {state.status !== 'closed' && <p className="dim">
          Signing in or out clears this tab’s current report. A submitted report may already have been received.
        </p>}
        {!state.action && (member || state.status === 'unavailable' || state.error)
          && <button type="button" onClick={() => { void owner.logout() }}>Sign out</button>}
        {!member && state.status !== 'closed' && (
            <form aria-label="Member sign-in" onSubmit={(event) => {
              event.preventDefault()
              const enteredPassword = password
              setPassword('')
              void owner.login(handle, enteredPassword)
            }}>
              <p>Sign-in is optional for reporting.</p>
              <label htmlFor="member-handle">Member handle</label>
              <input id="member-handle" autoComplete="username" value={handle} required disabled={!!state.action}
                onChange={(event) => setHandle(event.target.value)} />
              <label htmlFor="member-password">Password</label>
              <input id="member-password" type="password" autoComplete="current-password" value={password}
                required disabled={!!state.action} onChange={(event) => setPassword(event.target.value)} />
              <button type="submit" disabled={!!state.action}>Sign in</button>
            </form>
          )}
      </section>
      {state.status === 'ready' && state.submission && <ReportPage submission={state.submission}
        reporterDescription={member ? 'Reporting with your member session.' : 'Reporting without a verified member session.'} />}
    </>
  )
}
