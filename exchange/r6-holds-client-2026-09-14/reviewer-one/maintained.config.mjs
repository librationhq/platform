import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'./cache-maintained',test:{environment:'jsdom',include:['candidate/web/src/console/holdsReview.test.ts','candidate/web/src/console/HoldsReview.test.tsx']}})
