import {defineConfig} from 'vitest/config'
export default defineConfig({test:{environment:'jsdom',globals:true,include:['src/console/ReviewerOneQuarantine.test.tsx','src/console/ReviewerTwo.test.tsx']}})
