import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'../../cache',test:{globals:true,environment:'jsdom',include:['src/console/SuppressionCauses.test.tsx','src/console/IndependentCauses.test.tsx']}})
