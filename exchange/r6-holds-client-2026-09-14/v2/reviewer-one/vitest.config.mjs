import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'./cache',test:{environment:'jsdom',include:['probes/*.test.tsx'],testTimeout:5000}})
