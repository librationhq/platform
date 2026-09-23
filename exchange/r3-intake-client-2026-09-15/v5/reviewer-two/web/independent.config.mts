import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], cacheDir: './.reviewer-independent-vite', test: { environment: 'jsdom', include: ['src/independent.test.tsx'], maxWorkers: 1 } })
