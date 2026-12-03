// THE ROUTE TREE, SPLIT OUT SO A TEST CAN ASSERT THE REAL ONE.
// `main.tsx` mounts at import time, so a render test could only
// have rebuilt an equivalent router — a copy that happens to
// agree, which is exactly what §IX.10 forbids. The artifact is
// here; the mount stays there.
import { useEffect, useRef } from 'react'
import {
  Outlet,
  createRootRoute,
  createRoute,
  createRouter,
  useRouterState,
} from '@tanstack/react-router'
import './tokens.css'
import { ReportPage } from './ReportPage'
import { EmergencyHelp } from './EmergencyHelp'
import { EMERGENCY_HELP_TITLE, SafetyFrame, focusPrimaryTarget } from './SafetyLine'
import { ConsoleShell } from './console/ConsoleShell'

const TITLE_SUFFIX = ' · Libration (dev)'
const ROUTE_TITLES: Record<string, string> = {
  '/': `Report a campus issue${TITLE_SUFFIX}`,
  '/emergency-help': EMERGENCY_HELP_TITLE,
  '/console': `Operator console${TITLE_SUFFIX}`,
}

function titleForRoute(pathname: string, scope: ParentNode = document): string {
  const fallback = scope.querySelector('main[data-standing-safety-fallback] h1')?.textContent?.trim()
  if (fallback) return `${fallback}${TITLE_SUFFIX}`
  const named = ROUTE_TITLES[pathname]
  if (named) return named
  const heading = scope.querySelector('main h1')?.textContent?.trim()
  return heading ? `${heading}${TITLE_SUFFIX}` : 'Libration (dev)'
}

function RouteFocus() {
  const pathname = useRouterState({ select: (state) => state.location.pathname })
  const settled = useRouterState({
    select: (state) => state.status === 'idle' && !state.isLoading,
  })
  const previousPath = useRef(pathname)
  useEffect(() => {
    if (!settled) return
    const scope = document.getElementById('root') ?? document
    document.title = titleForRoute(pathname, scope)
    if (previousPath.current === pathname) return
    previousPath.current = pathname
    focusPrimaryTarget(scope)
  }, [pathname, settled])
  return null
}

// The permanent document banner survives startup and route failures. A frame
// supplies one native banner when this actual router is rendered standalone.
function Stranded({ what }: { what: string }) {
  useEffect(() => {
    document.title = `${what}${TITLE_SUFFIX}`
  }, [what])
  return (
    <SafetyFrame>
      {/* PR284: render failure need not change a loader match's status. */}
      <main data-standing-safety-fallback>
        <h1 tabIndex={-1}>{what}</h1>
        <p>
          The page you asked for is not here — but the numbers above are,
          and a person answers them.
        </p>
        <a href="/">Go to the report form</a>
      </main>
    </SafetyFrame>
  )
}

const rootRoute = createRootRoute({
  component: () => <SafetyFrame><RouteFocus /><Outlet /></SafetyFrame>,
  notFoundComponent: () => <Stranded what="That page does not exist" />,
  errorComponent: () => <Stranded what="Something went wrong here" />,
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
})

const router = createRouter({
  routeTree: rootRoute.addChildren([indexRoute, emergencyRoute, consoleRoute]),
  // Child failures retain the same native fallback and inherited ownership.
  defaultNotFoundComponent: () => <Stranded what="That page does not exist" />,
  defaultErrorComponent: () => <Stranded what="Something went wrong here" />,
})

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router
  }
}

export { router }
