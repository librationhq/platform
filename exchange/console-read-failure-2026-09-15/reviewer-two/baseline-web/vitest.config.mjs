import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'.cache-baseline-reviewer-two',test:{environment:'jsdom',globals:true,include:['src/console/ConsoleReadIndependent.test.tsx']}})
