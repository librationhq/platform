import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], cacheDir: './.vite-focus-cure', test: { environment: 'jsdom', include: ['src/*.test.ts', 'src/*.test.tsx'], pool: 'threads', maxWorkers: 1, fileParallelism: false } })
