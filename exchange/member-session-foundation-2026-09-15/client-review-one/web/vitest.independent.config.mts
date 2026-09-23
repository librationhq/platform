import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], cacheDir: './.vite-independent',
  test: { environment: 'jsdom', include: ['src/IndependentReview.test.tsx'] } })
