import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'./maintained-cache',test:{environment:'jsdom',include:['candidate/web/src/console/PublicSessionRevocation.test.tsx','candidate/web/src/console/CampusSends.test.tsx']}})
