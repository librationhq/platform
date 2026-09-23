import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'./cache',test:{globals:true,environment:'jsdom',include:['probes/*.test.tsx','candidate/web/src/console/SessionRecoveryCommitGap.test.tsx'],testTimeout:5000}})
