import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'.cache-reviewer-two',test:{environment:'jsdom',globals:true,include:['src/console/ReviewerTwo.test.tsx','src/console/SuccessorProbe.test.tsx','src/console/QuarantineGeneration.test.tsx']}})
