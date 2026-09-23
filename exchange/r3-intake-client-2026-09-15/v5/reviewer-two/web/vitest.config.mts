import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], cacheDir: './.reviewer-vite', test: { environment: 'jsdom', include: ['src/ReportPage.test.tsx'], maxWorkers: 1 } })
