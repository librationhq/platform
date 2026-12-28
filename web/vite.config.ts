import { readFileSync, renameSync, statSync, utimesSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { gzipSync } from 'node:zlib'
import { defineConfig, mergeConfig, type Plugin } from 'vite'
import react from '@vitejs/plugin-react'

// The server compresses nothing: it sends `<name>.gz` in the place of a script or style to a browser that takes gzip
// (packages/spine/api/asset_delivery.py). So every build that is written makes them, from the bytes on the disk. The
// server takes a form only if it has its file's date, to the second; it gets the date and its name when it is whole.
const gzipForms: Plugin = {
  name: 'gzip-forms',
  writeBundle({ dir = '.' }, bundle) {
    for (const name of Object.keys(bundle).filter((name) => /\.(js|css)$/.test(name))) {
      const file = join(dir, name)
      const date = Math.floor(statSync(file).mtimeMs / 1000)
      writeFileSync(`${file}.part`, gzipSync(readFileSync(file), { level: 9 }))
      utimesSync(`${file}.part`, date, date)
      renameSync(`${file}.part`, `${file}.gz`)
    }
  },
}

// D-008: the SPA is served as static assets by the platform (one prod
// runtime). In dev, /api proxies to the local FastAPI (uvicorn :8000).
export default mergeConfig(defineConfig({
  plugins: [react()],
  server: {
    proxy: { '/api': 'http://127.0.0.1:8000' },
  },
}), { plugins: [gzipForms] })
