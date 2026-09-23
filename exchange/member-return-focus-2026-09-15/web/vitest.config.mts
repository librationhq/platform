import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({ plugins: [react()], cacheDir: './.vite-focus', test: { environment: 'jsdom', include: ['src/MemberReturnFocus.test.tsx'] } })
