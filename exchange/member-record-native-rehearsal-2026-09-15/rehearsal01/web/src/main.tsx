import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { Link, Outlet, RouterProvider, createRootRoute, createRoute, createRouter } from '@tanstack/react-router'
import { MemberReport } from './MemberReport'
import { MemberRecordRoute } from './MemberRecordRoute'
import { memberReporting } from './memberReporting'
import { SafetyLine } from './SafetyLine'
import { EmergencyHelp } from './EmergencyHelp'
import { VisibilityWitness } from './VisibilityWitness'
import './tokens.css'

// Rehearsal composition only: three finite routes share the existing owner.
// Navigation labels are inherited prospective copy, not new product authority.
const rootRoute = createRootRoute({ component: () => <><header className="member-header"><SafetyLine /><nav aria-label="Rehearsal pages"><Link to="/record">Open retained record</Link></nav></header><Outlet /><VisibilityWitness /></> })
const report = createRoute({ getParentRoute: () => rootRoute, path: '/', component: () => <MemberReport owner={memberReporting} /> })
const record = createRoute({ getParentRoute: () => rootRoute, path: '/record', component: () => <MemberRecordRoute owner={memberReporting} /> })
const emergency = createRoute({ getParentRoute: () => rootRoute, path: '/emergency-help', component: EmergencyHelp })
const router = createRouter({ routeTree: rootRoute.addChildren([report, record, emergency]), defaultPreload: false })
createRoot(document.getElementById('root')!).render(<StrictMode><RouterProvider router={router} /></StrictMode>)
