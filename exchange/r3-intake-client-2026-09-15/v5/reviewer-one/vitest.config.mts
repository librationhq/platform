import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ root: import.meta.dirname, plugins: [react()], cacheDir: './cache', test: { environment: 'jsdom', include: ['../files/web/src/ReportPage.test.tsx', './independent.test.tsx'], maxWorkers: 1, fileParallelism: false } })
