import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'./maintained-cache',test:{environment:'jsdom',include:['candidate/web/src/console/HoldsRecovery.test.tsx','candidate/web/src/console/HoldsReview.test.tsx','candidate/web/src/console/SessionPropagationMatrix.test.tsx']}})
