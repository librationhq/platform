import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'

// THE END-TO-END LEG of the operator screens: the real components against the
// real API. Only `packages/spine/tests/test_operator_screens_e2e.py` runs this,
// with a real server up and the ids in its environment. `include` is this one
// tree, so `npx vitest run` and `vitest.config.ts` never meet it.
export default defineConfig({
  plugins: [react()],
  test: {
    environment: 'jsdom',
    globals: true,
    include: ['e2e/**/*.e2e.tsx'],
    // a thread starts where a forked worker timed out on a loaded host
    pool: 'threads',
    // a real server, real holds and a loaded host; a stuck read still fails
    testTimeout: 300000,
    hookTimeout: 60000,
  },
})
