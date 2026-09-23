import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], cacheDir: './.vite-http', test: { environment: 'jsdom', include: ['src/ReportHttp.test.tsx'], provide: { r3HttpOrigin: process.env.LIBRATION_R3_HTTP_ORIGIN ?? '', r3HttpRunId: process.env.LIBRATION_R3_HTTP_RUN_ID ?? '' } } })
