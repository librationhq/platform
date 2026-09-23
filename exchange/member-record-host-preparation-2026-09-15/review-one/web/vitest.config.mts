import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], cacheDir: './.vite-host-review-one', test: {
  environment: 'jsdom', include: ["src/HostReviewOne.test.tsx", 'src/MemberRecordBody.test.tsx', 'src/MemberRecord.test.tsx'],
  pool: 'threads', maxWorkers: 1, fileParallelism: false, testTimeout: 5000,
} })
