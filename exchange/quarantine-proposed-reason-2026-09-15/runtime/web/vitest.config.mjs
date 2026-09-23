import {defineConfig} from 'vitest/config'
export default defineConfig({test:{environment:'jsdom',globals:true,include:['src/console/RecordedReasonTruth.test.tsx','src/console/QuarantineGeneration.test.tsx']}})
