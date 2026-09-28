import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// D-008: the SPA is served as static assets by the platform (one prod
// runtime). In dev, /api proxies to the local FastAPI (uvicorn :8000).
export default defineConfig({
  plugins: [react()],
  server: {
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
})
