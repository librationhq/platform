import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'.cache-recorded-reviewer-two',test:{environment:'jsdom',globals:true,include:['src/console/RecordedReasonTruth.test.tsx']}})
