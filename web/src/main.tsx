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

const rootRoute = createRootRoute({ component: () => <Outlet /> })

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
