import { readFileSync, renameSync, rmSync, statSync, utimesSync, writeFileSync } from 'node:fs'
import { join } from 'node:path'
import { gzipSync } from 'node:zlib'
import { defineConfig, mergeConfig, type Plugin } from 'vite'
import react from '@vitejs/plugin-react'

// The server compresses nothing: it sends `<name>.gz` in the place of a script or style to a browser that takes gzip
// (packages/spine/api/asset_delivery.py). So every build that is written makes them, from the bytes on the disk. The
// server takes a form only if it is smaller than its file and has its file's date, to the second. So both get one whole
// second (the server rounds up a date just before the next one), the form when it is whole, and then its name.
const gzipForms: Plugin = {
  name: 'gzip-forms',
  writeBundle({ dir = '.' }, bundle) {
    for (const name of Object.keys(bundle).filter((name) => /\.(js|css)$/.test(name))) {
      const file = join(dir, name), raw = readFileSync(file), gz = gzipSync(raw, { level: 9 })
      if (gz.length >= raw.length) {
        rmSync(`${file}.gz`, { force: true }) // one of an older build
        continue
      }
      const date = Number(statSync(file, { bigint: true }).mtimeNs / 1_000_000_000n)
      writeFileSync(`${file}.part`, gz)
      for (const path of [file, `${file}.part`]) utimesSync(path, date, date)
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
