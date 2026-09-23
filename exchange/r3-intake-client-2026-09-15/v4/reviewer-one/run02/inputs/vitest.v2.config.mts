import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({
  plugins: [react()], cacheDir: './.vite-reviewer-one-v2',
  test: { environment: 'jsdom', include: ['src/ReportPage.test.tsx', 'whitespace-v2.test.tsx'],
    maxWorkers: 1, fileParallelism: false },
})
