import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'.cache-reviewer-two',test:{environment:'jsdom',globals:true,include:['src/console/ReviewerTwo.test.tsx','src/console/ConsoleRows.test.ts','src/console/quarantineReview.test.ts','src/console/WireAndRowsIndependent.test.ts']}})
