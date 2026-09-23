import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], envDir: false, cacheDir: './.vite-record-ui-http', test: {
  environment: 'jsdom', include: ['src/MemberRecordBody.test.tsx', 'src/MemberRecord.test.tsx', 'src/Presentation.test.tsx', 'src/MemberRecordUiHttp.test.tsx'],
  testTimeout: 5000, hookTimeout: 10000, pool: 'threads', maxWorkers: 1, fileParallelism: false,
  provide: { memberHttpOrigin: process.env.LIBRATION_MEMBER_HTTP_ORIGIN ?? '', memberHttpRunId: process.env.LIBRATION_MEMBER_HTTP_RUN_ID ?? '', memberHttpFixture: process.env.LIBRATION_MEMBER_HTTP_FIXTURE ?? '{}' },
} })
