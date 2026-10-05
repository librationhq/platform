import React from 'react'
import ReactDOM from 'react-dom/client'
import { RouterProvider } from '@tanstack/react-router'
import './tokens.css'
import { router } from './router'
import { StandingHelpEnhancement, StandingSafetyPresence } from './SafetyLine'

const standingSafetyPresent = document.getElementById('standing-safety') !== null

// Native member documents retain their original form/help; no optional startup
// replaces them or creates a new attempt. Console SPA mounting stays intact.
const root = document.getElementById('root')
if (root && !document.querySelector('[data-member-attempt-form]')) ReactDOM.createRoot(root).render(
  <React.StrictMode>
    <StandingSafetyPresence.Provider value={standingSafetyPresent}>
      <StandingHelpEnhancement router={router} />
      <RouterProvider router={router} />
    </StandingSafetyPresence.Provider>
  </React.StrictMode>,
)
