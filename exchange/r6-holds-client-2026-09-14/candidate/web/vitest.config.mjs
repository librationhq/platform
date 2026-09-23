import { defineConfig } from 'vitest/config';
export default defineConfig({test:{environment:'jsdom',globals:true,include:['src/console/HoldsReview.test.tsx','src/console/holdsReview.test.ts','src/console/SessionPropagation.test.tsx','src/console/SessionPropagationMatrix.test.tsx','src/console/ReviewConfirm.test.tsx','src/console/actionResponse.test.tsx']}});
