import path from 'node:path'
import {fileURLToPath} from 'node:url'
import react from '../../../web/node_modules/@vitejs/plugin-react/dist/index.js'
const fixture = path.dirname(fileURLToPath(import.meta.url))
const repo = path.resolve(fixture, '../../..')
const snapshot = path.resolve(fixture, '../read-error-v2/candidate')
export default {
  root: fixture, cacheDir: path.join(fixture, '.live-vite-v2-cache'), plugins: [react()],
  resolve: {alias: {'@candidate': path.join(snapshot, 'web/src/console'),
    react: path.join(repo, 'web/node_modules/react'),
    'react-dom': path.join(repo, 'web/node_modules/react-dom')}},
  server: {host: '127.0.0.1', port: 4178, strictPort: true,
    proxy: {'/api/': 'http://127.0.0.1:4181', '/fixture/': 'http://127.0.0.1:4181'},
    fs: {strict: true, allow: [fixture, snapshot, path.join(repo, 'web/node_modules')]}}
}
