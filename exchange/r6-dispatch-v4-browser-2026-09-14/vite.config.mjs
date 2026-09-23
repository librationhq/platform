import path from 'node:path'
import {fileURLToPath} from 'node:url'
import react from '../../web/node_modules/@vitejs/plugin-react/dist/index.js'
const fixture=path.dirname(fileURLToPath(import.meta.url))
const repo=path.resolve(fixture,'../..')
export default {root:fixture,cacheDir:path.join(fixture,'.vite-cache'),plugins:[react()],
  resolve:{alias:{react:path.join(repo,'web/node_modules/react'),'react-dom':path.join(repo,'web/node_modules/react-dom')}},
  server:{host:'127.0.0.1',port:4178,strictPort:true,fs:{strict:true,allow:[fixture,path.join(repo,'web/node_modules')]}}}
