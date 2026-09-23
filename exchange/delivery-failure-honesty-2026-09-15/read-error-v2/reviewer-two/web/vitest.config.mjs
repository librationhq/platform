import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'.cache-reviewer-two',test:{environment:'jsdom',globals:true,include:['src/console/CaseRoom.test.tsx','src/console/CaseReadFailure.test.tsx','src/console/FailureHonestyIndependent.test.tsx','src/console/FailureReadAbsenceIndependent.test.tsx','src/console/ReadRecoveryIndependent.test.tsx']}})
