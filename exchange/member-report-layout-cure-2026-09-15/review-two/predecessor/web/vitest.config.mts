import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], cacheDir: './.vite-review-two-predecessor', test: { environment: 'jsdom', include: ['src/ReviewerLayout.test.tsx'], pool: 'threads', maxWorkers: 1, fileParallelism: false } })
