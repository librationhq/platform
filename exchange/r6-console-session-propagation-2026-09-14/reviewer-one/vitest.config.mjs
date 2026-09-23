import {fileURLToPath} from 'node:url'
import {defineConfig} from './node_modules/vitest/dist/config.js'
import react from './node_modules/@vitejs/plugin-react/dist/index.js'
export default defineConfig({root:fileURLToPath(new URL('./candidate/web',import.meta.url)),cacheDir:fileURLToPath(new URL('./cache',import.meta.url)),plugins:[react()],test:{css:true,environment:'jsdom',globals:true,include:['../../probes/*.test.tsx'],reporters:['verbose'],fileParallelism:false,maxWorkers:1}})
