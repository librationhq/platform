import {fileURLToPath} from 'node:url'
import {defineConfig} from '../../../web/node_modules/vitest/dist/config.js'
import react from '../../../web/node_modules/@vitejs/plugin-react/dist/index.js'
export default defineConfig({root:fileURLToPath(new URL('./baseline/candidate/web',import.meta.url)),cacheDir:fileURLToPath(new URL('./cache-red',import.meta.url)),plugins:[react()],test:{css:true,environment:'jsdom',globals:true,include:['../../reviewer-one/independent.test.tsx','../../reviewer-one/read-recovery.test.tsx'],reporters:['verbose'],fileParallelism:false,maxWorkers:1}})
