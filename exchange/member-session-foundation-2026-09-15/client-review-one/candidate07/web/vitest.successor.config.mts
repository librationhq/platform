import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], cacheDir: './.vite-successor',
  test: { environment: 'jsdom', include: ['src/SuccessorRace.test.ts'] } })
