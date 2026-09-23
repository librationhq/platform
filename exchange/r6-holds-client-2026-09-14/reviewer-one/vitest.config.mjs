import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'./cache',esbuild:{jsx:'automatic'},test:{environment:'jsdom',include:['probes/*.test.tsx'],testTimeout:5000}})
