import React from 'react'
import ReactDOM from 'react-dom/client'
import { RouterProvider } from '@tanstack/react-router'
import './tokens.css'
import { router } from './router'
import { StandingHelpEnhancement, StandingSafetyPresence } from './SafetyLine'

const standingSafetyPresent = document.getElementById('standing-safety') !== null

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <StandingSafetyPresence.Provider value={standingSafetyPresent}>
      <StandingHelpEnhancement router={router} />
      <RouterProvider router={router} />
    </StandingSafetyPresence.Provider>
  </React.StrictMode>,
)
