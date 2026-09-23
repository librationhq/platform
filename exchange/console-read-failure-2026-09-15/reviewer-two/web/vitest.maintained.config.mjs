import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'.cache-maintained-reviewer-two',test:{environment:'jsdom',globals:true,include:['src/console/Dispatch.test.tsx','src/console/Quarantine.test.tsx','src/console/Escalations.test.tsx']}})
