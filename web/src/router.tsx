// THE ROUTE TREE, SPLIT OUT SO A TEST CAN ASSERT THE REAL ONE.
// `main.tsx` mounts at import time, so a render test could only
// have rebuilt an equivalent router — a copy that happens to
// agree, which is exactly what §IX.10 forbids. The artifact is
// here; the mount stays there.
import { useEffect } from 'react'
import {
  Outlet,
  createRootRoute,
  createRoute,
  createRouter,
  lazyRouteComponent,
  useRouter,
} from '@tanstack/react-router'
import './tokens.css'
import { ReportPage } from './ReportPage'
import { EmergencyHelp } from './EmergencyHelp'
import { SafetyFrame } from './SafetyLine'
import { SeatMemoryScope } from './console/session'

const ROUTE_TITLES: Record<string, string> = {
  '/': 'Report a campus issue · Libration (dev)',
  '/emergency-help': 'Emergency help · Libration (dev)',
  '/console': 'Operator console · Libration (dev)',
}

function titleForPath(pathname: string): string {
  return ROUTE_TITLES[pathname] ?? 'Page not found · Libration (dev)'
}

// Tracks the last committed route key per router.history instance so state
// survives root 404/error unmounts within one session while staying isolated
// across tests that install a fresh memory history (and StrictMode remounts).
const transitionByHistory = new WeakMap<object, { key: string | null }>()

function applyRouteEffects(
  historyKey: object,
  routeKey: string,
  title: string,
  fallback = false,
) {
  document.title = title
  let state = transitionByHistory.get(historyKey)
  if (!state) {
    state = { key: null }
    transitionByHistory.set(historyKey, state)
  }
  if (state.key === null) {
    state.key = routeKey
    return
  }
  if (state.key === routeKey) return
  state.key = routeKey

  const active = document.activeElement
  // Never pull focus away from the standing emergency banner (911, Campus Safety,
  // or the standing "Is this an emergency?" link).
  if (
    active instanceof Element
    && active.closest('#standing-safety, [role="note"][aria-label="Emergency guidance"]')
  ) {
    return
  }

  const scope = document.getElementById('root') ?? document.body
  const target = fallback
    ? (scope.querySelector<HTMLElement>('main[data-standing-safety-fallback] h1')
      ?? scope.querySelector<HTMLElement>('main[data-standing-safety-fallback]'))
    : (scope.querySelector<HTMLElement>('main h1')
      ?? scope.querySelector<HTMLElement>('main'))
  if (!target) return
  if (!target.hasAttribute('tabindex')) {
    target.setAttribute('tabindex', '-1')
    target.addEventListener(
      'blur',
      () => {
        if (target.getAttribute('tabindex') === '-1') {
          target.removeAttribute('tabindex')
        }
      },
      { once: true },
    )
  }
  target.focus({ preventScroll: false })
}

function RouteEffects() {
  const appRouter = useRouter({ warn: false })
  useEffect(() => {
    if (!appRouter) return
    let active = true
    // Record the initial route immediately on mount so the first client-side
    // navigation is never mistaken for the initial load if initial load settles
    // without emitting onRendered.
    let tracker = transitionByHistory.get(appRouter.history)
    if (!tracker) {
      tracker = { key: null }
      transitionByHistory.set(appRouter.history, tracker)
    }
    const initScope = document.getElementById('root') ?? document.body
    const initNotFound = appRouter.state.matches.some((m) => m.globalNotFound)
    const initHasFallback = initScope.querySelector('main[data-standing-safety-fallback]') !== null
    if (tracker.key === null && !(initHasFallback && !initNotFound)) {
      tracker.key = initNotFound ? '__not_found__' : appRouter.state.location.pathname
      document.title = initNotFound
        ? 'Page not found · Libration (dev)'
        : titleForPath(appRouter.state.location.pathname)
    }
    const sync = () => {
      if (!active) return
      const state = appRouter.state
      const scope = document.getElementById('root') ?? document.body
      const ready = state.status === 'idle'
        && !state.isLoading
        && (!state.resolvedLocation || state.resolvedLocation.pathname === state.location.pathname)
      const globalNotFound = state.matches.some((m) => m.globalNotFound)
      const hasFallbackDom = scope.querySelector('main[data-standing-safety-fallback]') !== null
      // A render error draws Stranded without globalNotFound; yield entirely to Stranded's effect.
      if (hasFallbackDom && !globalNotFound) return
      if (!ready) {
        document.title = titleForPath(state.location.pathname)
        return
      }
      const pathname = (state.resolvedLocation ?? state.location).pathname
      const routeKey = globalNotFound ? '__not_found__' : pathname
      const title = globalNotFound ? 'Page not found · Libration (dev)' : titleForPath(pathname)
      applyRouteEffects(appRouter.history, routeKey, title, globalNotFound)
    }
    sync()
    // onRendered fires in Match's own useLayoutEffect after the new route DOM commits.
    const offRendered = appRouter.subscribe('onRendered', sync)
    // onResolved precedes TanStack's idle/resolvedLocation store batch; re-check next microtask.
    const offResolved = appRouter.subscribe('onResolved', () => {
      queueMicrotask(() => { if (active) sync() })
    })
    return () => {
      active = false
      offRendered()
      offResolved()
    }
  }, [appRouter])
  return null
}

// The reload an operator asks for, once the page can be had: with the server away the browser would put its own error
// page where the 911 line and the button stand. One question at a time, and it has an end: after 10 s, with a click on
// anything else, above all on 911 or the emergency link, or with the browser's Back or Forward. A late answer must not
// undo any of them, nor reload a page on which nobody pressed.
let asking = false
function askAgain({ currentTarget: button }: { currentTarget: HTMLButtonElement }) {
  if (asking) return
  asking = true
  const question = new AbortController()
  const limit = setTimeout(() => { question.abort() }, 10_000)
  const leave = (event: Event) => { if (event.target !== button) question.abort() }
  window.addEventListener('click', leave, true)
  window.addEventListener('popstate', leave, true)
  fetch(window.location.href, { cache: 'no-store', signal: question.signal })
    .then((page) => { if (page.ok) window.location.reload() }, () => {})
    .finally(() => {
      asking = false
      clearTimeout(limit)
      window.removeEventListener('click', leave, true)
      window.removeEventListener('popstate', leave, true)
    })
}

// The permanent document banner survives startup and route failures. A frame
// supplies one native banner when this actual router is rendered standalone.
function Stranded({ missing = false, consoleMissing = false }: { missing?: boolean; consoleMissing?: boolean }) {
  // Default error/not-found components can be rendered standalone without a RouterProvider.
  const appRouter = useRouter({ warn: false })
  useEffect(() => {
    const title = missing
      ? 'Page not found · Libration (dev)'
      : 'Something went wrong · Libration (dev)'
    if (!appRouter) {
      document.title = title
      return
    }
    applyRouteEffects(
      appRouter.history,
      missing ? '__not_found__' : '__error__',
      title,
      true,
    )
  }, [appRouter, missing])
  return (
    <SafetyFrame>
      {/* PR284: render failure need not change a loader match's status. */}
      <main data-standing-safety-fallback>
        <h1>{missing ? 'That page does not exist' : 'Something went wrong here'}</h1>
        {missing && (
          <p>
            The page you asked for is not here — but the numbers above are,
            and a person answers them.
          </p>
        )}
        {consoleMissing && (
          <p>
            The console could not be loaded.{' '}
            <button type="button" onClick={askAgain}>Refresh</button>
          </p>
        )}
        <a href="/">Go to the report form</a>
      </main>
    </SafetyFrame>
  )
}

const rootRoute = createRootRoute({
  component: () => <SafetyFrame><RouteEffects /><SeatMemoryScope><Outlet /></SeatMemoryScope></SafetyFrame>,
  notFoundComponent: () => <Stranded missing />,
  errorComponent: () => <Stranded />,
})

const indexRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/',
  component: ReportPage,
})

const emergencyRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/emergency-help',
  component: EmergencyHelp,
})

// The console is its own download, made when /console is opened: a member's page
// does not carry it. When it does not arrive the operator gets a button at once,
// and only a press on it asks the network again. The scope that keeps unsent
// words, `SeatMemoryScope`, stays in the page itself.
let consoleMissing = false
const ConsoleShell = lazyRouteComponent(
  () => import('./console/ConsoleShell').catch((cause: unknown) => {
    consoleMissing = true
    // In words of our own: for the browser's own the router reloads the page without being asked, and when that
    // reload fails, an error page stands where the 911 line stood.
    throw new Error('The console did not arrive', { cause })
  }),
  'ConsoleShell',
)

// PILOT ARC A · phase 1B — the operator console's shell. A CHILD of the
// root, deliberately: the root component is what renders the standing
// safety line, and DESIGN.md §6 names that exact render ("router.tsx:51,
// 66") as the console's own first permanent strip. A sibling tree, or a
// route that replaced the root's component, would take the line away from
// the surface whose law requires it above everything.
const consoleRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/console',
  component: ConsoleShell,
  errorComponent: () => <Stranded consoleMissing={consoleMissing} />,
})

const router = createRouter({
  routeTree: rootRoute.addChildren([indexRoute, emergencyRoute, consoleRoute]),
  // Child failures retain the same native fallback and inherited ownership.
  defaultNotFoundComponent: () => <Stranded missing />,
  defaultErrorComponent: () => <Stranded />,
})

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router
  }
}

export { router }
