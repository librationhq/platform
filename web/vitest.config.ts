import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
import { availableParallelism } from 'node:os'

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
  envDir: false,
  cacheDir: '.cache/vitest',
  css: { postcss: { plugins: [] } },
  plugins: [react()],
  test: {
    // At 7 CPUs or fewer (CI's runners) vitest's own default holds. Above that, half the CPUs up to 6: never more
    // than vitest's own default in watch mode, and beyond 6 a whole run is bound by its longest file.
    maxWorkers: availableParallelism() > 7 ? Math.min(6, Math.floor(availableParallelism() / 2)) : undefined,
    environment: 'jsdom',
    globals: true,
    include: ['src/**/*.test.tsx'],
    // **THE TWO CONSOLE SHEETS ARE READABLE FROM A TEST, AND NOTHING ELSE
    // IS.** vitest stubs every CSS import to an empty string by default —
    // including `?raw`, which is how `Ledger.test.tsx`'s cascade witness gets
    // the bytes the browser is served. That witness exists because DESIGN.md
    // §5.7's law about the ledger headline's FACE was inert in the cascade
    // while three className assertions passed, so it has to read the real
    // rules and compute the real winner. NARROW on purpose: opening this to
    // every sheet would process and inject CSS for every suite for the
    // benefit of one, and `@types/node` is not a dependency of this
    // workspace — this is the platform's own text import instead of a new one.
    css: { include: [/console-(shell|tokens)\.css/] },
  },
})
