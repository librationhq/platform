import { defineConfig } from '../../../web/node_modules/vitest/dist/config.js'
import original from '../../../web/vitest.config'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
const owned = path.dirname(fileURLToPath(import.meta.url))
const here = path.resolve(owned, '..')
const repo = path.resolve(here, '../..')
const consoleDir = path.join(repo, 'web/src/console')
const candidate = process.env.D10_PRODUCT === 'candidate'
export default defineConfig({
  ...original,
  root: path.join(repo, 'web'),
  plugins: [{
    name: 'candidate-only-read-overlay', enforce: 'pre',
    async resolveId(source, importer) {
      if (!importer) return null
      const importing = importer.split('?')[0]
      const overlay = importing === path.join(here, 'ConsoleShell.tsx')
        || importing === path.join(here, 'ConsoleShell.test.tsx')
      if (!source.startsWith('.')) {
        return overlay ? this.resolve(source, path.join(consoleDir, path.basename(importing)), { skipSelf: true }) : null
      }
      const target = path.resolve(overlay ? consoleDir : path.dirname(importing), source)
      if (candidate && target.replace(/\.tsx$/, '') === path.join(consoleDir, 'ConsoleShell')) {
        return path.join(here, 'ConsoleShell.tsx')
      }
      if (overlay) return this.resolve(target, importer, { skipSelf: true })
      return null
    },
  }, ...original.plugins || []],
  cacheDir: path.join(owned, 'review-one-vite-cache'),
  test: { ...original.test, include: [path.join(here, 'ConsoleShell.test.tsx')] },
})
