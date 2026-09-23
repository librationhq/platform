import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins:[react()], cacheDir:'./.vite-reviewer-two', test:{environment:'jsdom',include:['src/ReportPage.test.tsx','src/TimeoutRaces.test.tsx']} })
