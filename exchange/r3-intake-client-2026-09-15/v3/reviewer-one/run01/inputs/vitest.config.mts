import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({
  plugins: [react()], cacheDir: './.vite-reviewer-one',
  test: { environment: 'jsdom', include: ['src/ReportPage.test.tsx', 'independent.test.tsx', 'focus-retry.test.tsx', 'timeout.test.tsx'], maxWorkers: 1, fileParallelism: false },
})
