import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'./maker-cache',test:{environment:'jsdom',include:['candidate/web/src/console/HoldsPreparationOwnership.test.tsx']}})
