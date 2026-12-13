// THE ROUTE TREE, SPLIT OUT SO A TEST CAN ASSERT THE REAL ONE.
// `main.tsx` mounts at import time, so a render test could only
// have rebuilt an equivalent router — a copy that happens to
// agree, which is exactly what §IX.10 forbids. The artifact is
// here; the mount stays there.
import {
  Outlet,
  createRootRoute,
  createRoute,
  createRouter,
} from '@tanstack/react-router'
import './tokens.css'
import { ReportPage } from './ReportPage'
import { EmergencyHelp } from './EmergencyHelp'
import { SafetyFrame } from './SafetyLine'
import { ConsoleShell } from './console/ConsoleShell'
import { SeatMemoryScope } from './console/session'

// The permanent document banner survives startup and route failures. A frame
// supplies one native banner when this actual router is rendered standalone.
function Stranded({ missing = false }: { missing?: boolean }) {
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
  component: () => <SafetyFrame><SeatMemoryScope><Outlet /></SeatMemoryScope></SafetyFrame>,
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
  defaultNotFoundComponent: () => <Stranded missing />,
  defaultErrorComponent: () => <Stranded />,
})

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router
  }
}

export { router }
