import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'

// G-15 piece 4 — the render harness `web/` has never had.
//
// **`environment: 'jsdom'` IS ALSO THIS HARNESS'S CEILING, and it is
// declared here rather than discovered later.** jsdom has NO layout
// engine: every element measures 0×0. So AC-7's zoom/reflow leg (320 CSS
// px, no horizontal scroll) and E15.3's degraded profile (400 kbps /
// 400 ms RTT) CANNOT be checked here — an assertion about reflow under
// jsdom is a guaranteed green that means nothing, which is the exact
// "axe-clean tick mistaken for a floor" failure AC-7's negative test
// names. Those legs need a real browser and are recorded as owed, with
// a tripwire that fails the day this environment can measure layout.
export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    globals: true,
    include: ['src/**/*.test.tsx'],
  },
})
