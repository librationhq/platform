import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], cacheDir: './.vite-member-record-body', test: {
  environment: 'jsdom', include: ['src/MemberRecordBody.test.tsx'], pool: 'threads', maxWorkers: 1,
  fileParallelism: false, testTimeout: 5000,
} })
