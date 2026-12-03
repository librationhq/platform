import { createContext, useContext, useEffect, type ReactNode } from 'react'
import { Link } from '@tanstack/react-router'
import type { router as appRouter } from './router'

// Presence is inherited from the permanent document banner or the nearest frame.
// A standalone failure page supplies native help without requiring a router.
export const StandingSafetyPresence = createContext(false)

export function SafetyFrame({ children }: { children: ReactNode }) {
  const present = useContext(StandingSafetyPresence)
  return (
    <StandingSafetyPresence.Provider value={true}>
      {!present && (
        <header>
          <SafetyLine nativeHelp />
          <small>DRAFT, not locked</small>
        </header>
      )}
      {children}
    </StandingSafetyPresence.Provider>
  )
}

// The fictional demo words remain immediate; native links work without scripts.
export function SafetyLine({ nativeHelp = false }: { nativeHelp?: boolean }) {
  return (
    <div className="safety-line" role="note" aria-label="Emergency guidance">
      <strong>Emergency?</strong> Call <strong><a href="tel:911">911</a></strong> now, or Campus
      Safety at <strong><a href="tel:555-0199">555-0199 (demo)</a></strong>. This page never waits on
      AI for an emergency.{' '}
      {nativeHelp
        ? <a href="/emergency-help">Is this an emergency?</a>
        : <Link to="/emergency-help">Is this an emergency?</Link>}
    </div>
  )
}

// DRAFT under the reviewed-language/seating mechanism; no receipt claim here.
const OPENING_HELP = 'Opening emergency guidance. If it does not open, use this link again to open it as a page. Unsaved report text may be lost.'
const UNCONFIRMED_HELP = 'Emergency guidance has not opened here. Use this link to open it as a page. Unsaved report text may be lost.'
export const EMERGENCY_HELP_TITLE = 'If someone may be in danger · Libration (dev)'

export function focusPrimaryTarget(scope: ParentNode): HTMLElement | null {
  // Never pull a person off a dialable phone link if focus moved there during navigation.
  if (document.activeElement?.closest('a[href^="tel:"]')) return null
  const main = scope instanceof HTMLElement && scope.matches('main')
    ? scope
    : scope.querySelector<HTMLElement>('main')
  if (!main) return null
  const target = main.querySelector<HTMLElement>('h1') ?? main
  if (!target.hasAttribute('tabindex')) target.tabIndex = -1
  if (document.activeElement !== target) target.focus()
  return target
}

export function StandingHelpEnhancement({ router }: { router: typeof appRouter }) {
  useEffect(() => {
    const header = document.getElementById('standing-safety')
    const anchor = header?.querySelector<HTMLAnchorElement>('a[href="/emergency-help"]')
    const status = header?.querySelector<HTMLElement>('[data-standing-help-status]')
    const root = document.getElementById('root')
    if (!header || !anchor || !status || !root) return

    let active = true
    let sequence = 0
    let attempt: { id: number } | null = null
    const writeStatus = (words: string) => { if (active) status.textContent = words }
    const ready = () => {
      const state = router.state
      // A React catch boundary can show Stranded with successful loader matches.
      return header.isConnected && anchor.isConnected
        && state.status === 'idle' && !state.isLoading
        && state.matches.length > 0
        && state.matches.every((match) => match.status === 'success')
        && root.querySelector('main') !== null
        && root.querySelector('main[data-standing-safety-fallback]') === null
    }
    const helpCommitted = () => {
      const state = router.state
      return ready()
        && state.location.pathname === '/emergency-help'
        && state.resolvedLocation?.pathname === '/emergency-help'
        && state.matches.some((match) => match.routeId === '/emergency-help'
          && match.status === 'success')
        && root.querySelector('main[data-emergency-help]') !== null
    }
    const completeCommit = () => {
      attempt = null
      writeStatus('')
      const helpMain = root.querySelector<HTMLElement>('main[data-emergency-help]')
      if (helpMain) {
        document.title = EMERGENCY_HELP_TITLE
        if (!helpMain.contains(document.activeElement)) {
          focusPrimaryTarget(helpMain)
        }
      }
    }
    const inspect = (destinationSettled: boolean) => {
      if (!active || !attempt) return
      if (helpCommitted()) {
        completeCommit()
      } else if (destinationSettled && router.state.status === 'idle'
        && !router.state.isLoading) {
        writeStatus(UNCONFIRMED_HELP)
      }
    }
    const scheduleInspection = (destinationSettled: boolean) => {
      const id = attempt?.id
      if (id === undefined) return
      // onResolved precedes TanStack's idle/resolvedLocation store updates.
      queueMicrotask(() => {
        if (active && attempt?.id === id) inspect(destinationSettled)
      })
    }
    const rejectAttempt = (id: number) => {
      if (!active || attempt?.id !== id) return
      if (helpCommitted()) {
        completeCommit()
      } else {
        writeStatus(UNCONFIRMED_HELP)
      }
    }
    const activate = (event: MouseEvent) => {
      const target = anchor.getAttribute('target')
      if (event.defaultPrevented || !event.cancelable || event.button !== 0
        || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey
        || anchor.hasAttribute('download') || (target && target !== '_self')
        || anchor.getAttribute('href') !== '/emergency-help'
        || attempt !== null || !ready()) return
      event.preventDefault()
      const id = ++sequence
      attempt = { id }
      writeStatus(OPENING_HELP)
      try {
        // Fulfillment alone is neither a rendered page nor a blocker receipt.
        void router.navigate({ to: '/emergency-help' }).then(
          () => { if (active && attempt?.id === id) scheduleInspection(false) },
          () => rejectAttempt(id),
        )
      } catch {
        rejectAttempt(id)
      }
    }
    const offResolved = router.subscribe('onResolved', () => scheduleInspection(true))
    const offRendered = router.subscribe('onRendered', () => scheduleInspection(true))
    const observer = new MutationObserver(() => scheduleInspection(false))
    observer.observe(root, { childList: true, subtree: true, attributes: true })
    anchor.addEventListener('click', activate)
    return () => {
      active = false
      attempt = null
      anchor.removeEventListener('click', activate)
      offResolved()
      offRendered()
      observer.disconnect()
      status.textContent = ''
    }
  }, [router])
  return null
}
