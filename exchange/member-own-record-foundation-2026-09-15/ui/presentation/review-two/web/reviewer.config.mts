import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], envDir: false, cacheDir: './.review-two-cache', test: {
  environment: 'jsdom', include: ['src/ReviewerPresentation.test.tsx'],
  pool: 'threads', maxWorkers: 1, fileParallelism: false, testTimeout: 5000,
} })
