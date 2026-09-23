import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir: './.reviewer-cache',test:{environment:'jsdom',globals:true,include:['src/console/ReviewerOneV2.test.tsx','src/console/ReviewerOneQuarantine.test.tsx']}})
