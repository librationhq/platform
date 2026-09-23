import path from 'node:path'
import {fileURLToPath} from 'node:url'
import react from '../../web/node_modules/@vitejs/plugin-react/dist/index.js'
const fixture = path.dirname(fileURLToPath(import.meta.url))
const repo = path.resolve(fixture, '../..')
const candidate = path.resolve(fixture, '../r6-browser-verification-2026-09-14/snapshot-v6')
export default {
  root:fixture, cacheDir:path.join(fixture,'.vite-cache'), plugins:[react()],
  resolve:{alias:{'@candidate':path.join(candidate,'web/src/console'),
    react:path.join(repo,'web/node_modules/react'),
    'react-dom':path.join(repo,'web/node_modules/react-dom')}},
  server:{host:'127.0.0.1', port:4177, strictPort:true,
    proxy:{'/api/':'http://127.0.0.1:4180','/fixture/':'http://127.0.0.1:4180'},
    fs:{strict:true,allow:[fixture,candidate,path.join(repo,'web/node_modules')]}},
}
