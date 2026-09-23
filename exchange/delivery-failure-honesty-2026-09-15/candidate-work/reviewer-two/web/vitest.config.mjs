import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'.cache-reviewer-two',test:{environment:'jsdom',globals:true,include:['src/console/DeliveryFailure.test.tsx','src/console/CaseRoom.test.tsx','src/console/SuppressionCauses.test.tsx','src/console/FailureHonestyIndependent.test.tsx']}})
