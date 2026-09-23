import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { Outlet, RouterProvider, createRootRoute, createRoute, createRouter } from '@tanstack/react-router'
import { MemberReport } from './MemberReport'
import { SafetyLine } from './SafetyLine'
import { EmergencyHelp } from './EmergencyHelp'
import { VisibilityWitness } from './VisibilityWitness'
import './tokens.css'

// Rehearsal composition only: actual components, two finite routes. This is
// not the product router and establishes no console or full-route acceptance.
const rootRoute = createRootRoute({ component: () => <><header className="member-header"><SafetyLine /></header><Outlet /><VisibilityWitness /></> })
const report = createRoute({ getParentRoute: () => rootRoute, path: '/', component: MemberReport })
const emergency = createRoute({ getParentRoute: () => rootRoute, path: '/emergency-help', component: EmergencyHelp })
const router = createRouter({ routeTree: rootRoute.addChildren([report, emergency]) })
createRoot(document.getElementById('root')!).render(<StrictMode><RouterProvider router={router} /></StrictMode>)
