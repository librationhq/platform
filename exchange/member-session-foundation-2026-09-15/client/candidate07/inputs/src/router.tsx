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
import { MemberReport } from './MemberReport'
import { EmergencyHelp } from './EmergencyHelp'
import { SafetyLine } from './SafetyLine'
import { ConsoleShell } from './console/ConsoleShell'

// §5.1a leg (i): "every intake surface renders a STANDING
// 911/campus-safety line, ALWAYS, before any classification."
//
// **THE PREVIOUS FIX HERE CLAIMED TO BE STRUCTURAL AND WAS NOT.** It
// said "both fixed at the ROOT so a future route inherits it" — but the
// root's component was `() => <Outlet />`, which renders no line at all,
// so only the two failure paths were covered and every route that
// MATCHES inherited nothing. A door proved it: a new `/new-intake` route
// with a form and no line survived every gate, 0/2.
//
// Now the root itself renders it, so every matched route — including
// ones that do not exist yet — carries the line BY CONSTRUCTION. That is
// what "always" has to mean; a guarantee that must be remembered is the
// thing that already failed once.
//
// **IT IS A `<header>`, WHICH IS THE `banner` LANDMARK.** In the leaves
// this line sat inside `<main>`; hoisting it out of every `<main>` would
// have dropped it out of landmark navigation, which is the opposite of
// what AC-7 wants for the one region a frightened person needs. As a
// page-level banner it is MORE reachable, not less — but that is an
// assertion about assistive technology, and `web/` has no render harness
// to check it (Q-15). Piece 4's AC-7 work owes the check.
function Stranded({ what }: { what: string }) {
  return (
    <main>
      {/* KEPT, deliberately, even though the root now renders one too.
          The root's `errorComponent` REPLACES the root component, so a
          root-level crash would otherwise strand a person with no
          number; the not-found path renders inside the root's Outlet and
          may therefore show the line twice. **Without a render harness I
          cannot verify which, so this fails toward the number appearing
          TWICE rather than toward it going missing.** For a life-safety
          floor that is the only defensible direction to be wrong in. */}
      <SafetyLine />
      <h1>{what}</h1>
      <p>
        The page you asked for is not here — but the numbers above are,
        and a person answers them.
      </p>
      <a href="/">Go to the report form</a>
    </main>
  )
}

const rootRoute = createRootRoute({
  component: () => (
    <>
      <header>
        <SafetyLine />
      </header>
      <Outlet />
    </>
  ),
  notFoundComponent: () => <Stranded what="That page does not exist" />,
  errorComponent: () => <Stranded what="Something went wrong here" />,
})

const indexRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: '/',
  component: MemberReport,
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
  // REDUNDANCY, not the primary cure — the root's own component is what
  // makes the line structural. These cover a CHILD match that errors or
  // 404s: without them the router falls to its own built-ins
  // (`ErrorComponent`, `<p>Not Found</p>`), which are pages nobody here
  // designed. Cheap, and one fewer branch that depends on my reading of
  // a vendored router I cannot exercise.
  defaultNotFoundComponent: () => <Stranded what="That page does not exist" />,
  defaultErrorComponent: () => <Stranded what="Something went wrong here" />,
})

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router
  }
}

export { router }
