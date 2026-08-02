import React from 'react'
import ReactDOM from 'react-dom/client'
import {
  Outlet,
  RouterProvider,
  createRootRoute,
  createRoute,
  createRouter,
} from '@tanstack/react-router'
import './tokens.css'
import { ReportPage } from './ReportPage'
import { EmergencyHelp } from './EmergencyHelp'
import { SafetyLine } from './SafetyLine'

// §5.1a leg (i): "every intake surface renders a STANDING
// 911/campus-safety line, ALWAYS, before any classification." A door
// found the one branch where that was false — an unmatched path fell
// through to the router's built-in Not Found, which renders no 911 line
// at all. The guarantee was four hand-repeated leaves, not a structural
// one, and a member who mistypes a link is exactly the person who should
// not lose the number.
//
// Both fixed at the ROOT so a future route inherits it: the not-found
// component carries the line, and an error boundary does too — a crash
// is the other way a person ends up on a page nobody designed.
function Stranded({ what }: { what: string }) {
  return (
    <main>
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
  component: () => <Outlet />,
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

const router = createRouter({
  routeTree: rootRoute.addChildren([indexRoute, emergencyRoute]),
})

declare module '@tanstack/react-router' {
  interface Register {
    router: typeof router
  }
}

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>,
)
