import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], envDir: false, cacheDir: './.presentation-cache', test: {
  environment: 'jsdom', include: ['src/MemberRecordBody.test.tsx', 'src/Presentation.test.tsx'],
  pool: 'threads', maxWorkers: 1, fileParallelism: false, testTimeout: 5000,
} })
