import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'.cache-absence-reviewer-two',test:{environment:'jsdom',globals:true,include:['src/console/FailureReadAbsenceIndependent.test.tsx']}})
