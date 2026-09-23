import {fileURLToPath} from 'node:url'
import {defineConfig} from '../../../web/node_modules/vitest/dist/config.js'
import react from '../../../web/node_modules/@vitejs/plugin-react/dist/index.js'
export default defineConfig({root:fileURLToPath(new URL('../candidate/web',import.meta.url)),cacheDir:fileURLToPath(new URL('./cache',import.meta.url)),plugins:[react()],test:{css:true,environment:'jsdom',globals:true,include:['src/console/freezeReview.test.ts','src/console/CampusSends.test.tsx','src/console/ConsoleShell.test.tsx','src/console/ReviewConfirm.test.tsx','../../reviewer-one/independent.test.tsx'],reporters:['verbose'],fileParallelism:false,maxWorkers:1}})
