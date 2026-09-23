import { defineConfig } from 'vitest/config';
export default defineConfig({test:{environment:'jsdom',globals:true,include:['src/console/HoldsReview.test.tsx','src/console/holdsReview.test.ts','src/console/HoldsRecovery.test.tsx','src/console/SessionPropagation.test.tsx','src/console/SessionPropagationMatrix.test.tsx','src/console/HoldsRemovalProbe.test.tsx']}});
