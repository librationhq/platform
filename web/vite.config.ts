import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// D-008: the SPA is served as static assets by the platform (one prod
// runtime). In dev, /api proxies to the local FastAPI (uvicorn :8000).
export default defineConfig({
  plugins: [react()],
  // No preload links: when a preloaded script has failed, WebKit (Safari) does not ask for it again, not even after a
  // reload, and the button on the page could not bring the console back.
  build: { modulePreload: false },
  server: {
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
})
