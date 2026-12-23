// THE ROUTE TREE, SPLIT OUT SO A TEST CAN ASSERT THE REAL ONE.
// `main.tsx` mounts at import time, so a render test could only
// have rebuilt an equivalent router — a copy that happens to
// agree, which is exactly what §IX.10 forbids. The artifact is
// here; the mount stays there.
import { useEffect, type ReactNode } from 'react'
import {
  Outlet,
  createRootRoute,
  createRoute,
  createRouter,
  useRouter,
} from '@tanstack/react-router'
import './tokens.css'
import { ReportPage } from './ReportPage'
import { EmergencyHelp } from './EmergencyHelp'
import { SafetyFrame } from './SafetyLine'
import { ConsoleShell } from './console/ConsoleShell'
import { SeatMemoryScope } from './console/session'

const ROUTE_TITLES = {
  '/': 'Report a campus issue · Libration (dev)',
  '/emergency-help': 'Emergency help · Libration (dev)',
  '/console': 'Operator console · Libration (dev)',
} as const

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

function RootLayout() {
  return (
    <SafetyFrame>
      <SeatMemoryScope><Outlet /></SeatMemoryScope>
    </SafetyFrame>
  )
}

function RouteBoundary(
  { pathname, title, children }: { pathname: string; title: string; children: ReactNode },
) {
  const appRouter = useRouter()
  useEffect(() => {
    applyRouteEffects(appRouter.history, pathname, title)
  }, [appRouter.history, pathname, title])
  return <>{children}</>
}

// The permanent document banner survives startup and route failures. A frame
// supplies one native banner when this actual router is rendered standalone.
function Stranded({ missing = false }: { missing?: boolean }) {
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
        <a href="/">Go to the report form</a>
      </main>
    </SafetyFrame>
  )
}

const rootRoute = createRootRoute({
  component: RootLayout,
  notFoundComponent: () => <Stranded missing />,
  errorComponent: () => <Stranded />,
})

const indexRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/',
  component: () => (
    <RouteBoundary pathname="/" title={ROUTE_TITLES['/']}>
      <ReportPage />
    </RouteBoundary>
  ),
})

const emergencyRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/emergency-help',
  component: () => (
    <RouteBoundary pathname="/emergency-help" title={ROUTE_TITLES['/emergency-help']}>
      <EmergencyHelp />
    </RouteBoundary>
  ),
})

// PILOT ARC A · phase 1B — the operator console's shell. A CHILD of the
// root, deliberately: the root component is what renders the standing
// safety line, and DESIGN.md §6 names that exact render ("router.tsx:51,
// 66") as the console's own first permanent strip. A sibling tree, or a
// route that replaced the root's component, would take the line away from
// the surface whose law requires it above everything.
const consoleRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/console',
  component: () => (
    <RouteBoundary pathname="/console" title={ROUTE_TITLES['/console']}>
      <ConsoleShell />
    </RouteBoundary>
  ),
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
