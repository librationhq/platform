import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  cacheDir: './.vite-candidate',
  test: { environment: 'jsdom', include: ['src/ReportPage.test.tsx', 'src/ReportLifecycle.test.ts', 'src/ReportSession.test.ts', 'src/MemberReporting.test.ts', 'src/MemberReport.test.tsx'] },
})
