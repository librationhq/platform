import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir: './.review-cache', test:{environment:'jsdom',globals:true,include:['src/console/ReviewerOne*.test.tsx','src/console/ReviewerOne*.test.ts']}})
