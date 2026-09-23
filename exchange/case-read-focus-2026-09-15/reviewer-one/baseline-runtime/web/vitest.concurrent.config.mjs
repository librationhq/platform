import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'./.vite-concurrent-reviewer',test:{environment:'jsdom',globals:true,include:['src/console/CaseReadFocusReviewerOne.test.tsx','src/console/ConcurrentVisitReviewerOne.test.tsx'],reporters:['verbose']}})
