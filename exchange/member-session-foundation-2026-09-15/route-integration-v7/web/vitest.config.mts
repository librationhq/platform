import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
import { fileURLToPath } from 'node:url'
export default defineConfig({
  plugins: [react()],
  resolve: { alias: [{ find: './console/ConsoleShell', replacement: fileURLToPath(new URL('./src/ConsoleStub.tsx', import.meta.url)) }] },
  test: { environment: 'jsdom', include: ['src/MemberRoute.test.tsx'] },
})
