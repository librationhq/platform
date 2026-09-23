import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'./.vite-reviewer',test:{environment:'jsdom',globals:true,include:['src/console/CaseReadFocusReviewerOne.test.tsx'],reporters:['verbose']}})
