import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'.cache-reviewer-two',test:{environment:'jsdom',globals:true,include:['src/console/ConsoleReadFailure.test.tsx','src/console/ConsoleReadIndependent.test.tsx']}})
