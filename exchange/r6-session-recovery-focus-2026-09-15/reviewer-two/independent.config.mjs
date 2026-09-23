import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'./independent-cache',test:{globals:true,environment:'jsdom',include:['probes/*.test.tsx']}})
