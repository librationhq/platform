import { defineConfig } from '../../web/node_modules/vitest/dist/config.js'
import react from '../../web/node_modules/@vitejs/plugin-react/dist/index.js'
import { fileURLToPath } from 'node:url'

const local = (path) => fileURLToPath(new URL(path, import.meta.url))
export default defineConfig({
  root: local('../../web/'),
  cacheDir: local('./.probe-cache/'),
  plugins: [react()],
  resolve: { alias: {
    react: local('../../web/node_modules/react'),
    'react-dom': local('../../web/node_modules/react-dom'),
  } },
  test: {
    environment: 'jsdom', globals: true,
    include: [local('./probe.test.tsx')],
    reporters: ['verbose'],
  },
})
