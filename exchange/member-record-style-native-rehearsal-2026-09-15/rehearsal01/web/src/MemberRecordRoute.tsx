import { useEffect, useRef, useState, useSyncExternalStore } from 'react'
import { Link } from '@tanstack/react-router'
import { MemberRecordBody } from './MemberRecordBody'
import { memberReporting } from './memberReporting'
import type { MemberReporting } from './memberReporting'

type CheckedView = { owner: MemberReporting; view: ReturnType<MemberReporting['getSnapshot']>; visit: number }
const hidden = () => document.visibilityState === 'hidden'

// The route supplies standing emergency help. One shared controller owns the
// session; this component only limits when its retained-record reader may exist.
export function MemberRecordRoute({ owner = memberReporting, transport }: {
  owner?: MemberReporting; transport?: typeof fetch
}) {
  const state = useSyncExternalStore(owner.subscribe, owner.getSnapshot)
  const [checked, setChecked] = useState<CheckedView | null>(null)
  const refresh = useRef<() => void>(() => {})
  const visits = useRef(0)
  const status = useRef<HTMLDivElement>(null)
  useEffect(() => {
    let active = true
    let generation = 0
    const check = async () => {
      const mine = ++generation
      setChecked(null)
      if (hidden()) { owner.pause(); return }
      await owner.refresh()
      const view = owner.getSnapshot()
      if (active && mine === generation && !hidden()
        && view.status === 'ready' && !view.action) {
        setChecked({ owner, view, visit: ++visits.current })
      }
    }
    const request = () => { void check() }
    refresh.current = request
    request()
    window.addEventListener('focus', request)
    window.addEventListener('pageshow', request)
    document.addEventListener('visibilitychange', request)
    return () => {
      active = false
      ++generation
      window.removeEventListener('focus', request)
      window.removeEventListener('pageshow', request)
      document.removeEventListener('visibilitychange', request)
      if (refresh.current === request) refresh.current = () => {}
      owner.pause()
    }
  }, [owner])

  // Identity equality alone would preserve an old page through a batched pause
  // and same-session return. Require this visit's exact verified view instead.
  const ready = checked?.owner === owner && checked.view === state && state.status === 'ready' && !state.action
  const member = ready ? state.context?.member : null
  const message = state.action === 'logout' ? 'Checking sign-out…'
    : state.action === 'login' ? 'Checking sign-in…'
      : state.error ? state.error
        : state.status === 'closed' ? 'This record view is closed.'
          : state.status === 'unavailable' ? 'Your session could not be checked. Check it again before continuing.'
            : !ready ? state.status === 'checking' ? 'Checking your session…' : 'Check your session before continuing.'
              : !member ? 'Records require a current member session.' : ''
  return <main className="member-record">
    <nav aria-label="Member pages"><Link to="/">Go to the report form</Link></nav>
    {!member && <h1>Your retained record</h1>}
    <div ref={status} tabIndex={-1} role="status" aria-live="polite">{message}</div>
    {state.status !== 'closed' && <div className="member-session">
      <button type="button" disabled={!!state.action} onClick={() => refresh.current()}>Check session</button>
      {(state.context?.member || state.error || state.status === 'unavailable') && <>
        <p className="dim">Signing in or out clears this tab’s current report. A submitted report may already have been received.</p>
        <button className="secondary" type="button" disabled={!!state.action} onClick={event => {
          if (document.activeElement === event.currentTarget) status.current?.focus({ preventScroll: true })
          void owner.logout()
        }}>Sign out</button>
      </>}
    </div>}
    {member && checked && <MemberRecordBody key={checked.visit} scope={member} transport={transport} />}
  </main>
}
