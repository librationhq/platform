import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], cacheDir: './.vite-reviewer',
  test: { environment: 'jsdom', include: ['src/ReviewerLayout.test.tsx', 'src/ReviewerCredentialFocus.test.tsx'],
    pool: 'threads', maxWorkers: 1, fileParallelism: false } })
