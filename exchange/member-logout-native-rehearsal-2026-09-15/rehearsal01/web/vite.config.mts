import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Build only. No dev server, HMR, proxy, external URL or environment loading.
export default defineConfig({
  plugins: [react()],
  publicDir: false,
  envDir: false,
  build: { outDir: 'dist', emptyOutDir: false, sourcemap: false, manifest: true },
})
