import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], envDir: false, cacheDir: './.vite-reviewer',
  test: { environment: 'jsdom', include: ['src/ReviewerSessionRetry.test.tsx'], pool: 'threads',
    maxWorkers: 1, fileParallelism: false } })
