import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], cacheDir: './.vite-layout', test: { environment: 'jsdom', include: ["src/ReportPage.test.tsx", "src/ReportLifecycle.test.ts", "src/ReportSession.test.ts", "src/MemberReporting.test.ts", "src/MemberReport.test.tsx", "src/MemberReturnFocus.test.tsx", "src/MemberEditingPosition.test.tsx", "src/FocusReviewOne.test.tsx", "src/ReviewerFailureFocus.test.tsx", "src/MemberReportLayout.test.tsx"], pool: 'threads', maxWorkers: 1, fileParallelism: false } })
