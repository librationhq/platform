import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'.cache-label-review-two',test:{environment:'jsdom',globals:true,include:['src/console/RecordedReasonTruth.test.tsx','src/console/ProposedReasonProbe.test.tsx']}})
