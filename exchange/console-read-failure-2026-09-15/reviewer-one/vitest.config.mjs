import {fileURLToPath} from 'node:url'
import {defineConfig} from '../../../web/node_modules/vitest/dist/config.js'
import react from '../../../web/node_modules/@vitejs/plugin-react/dist/index.js'
export default defineConfig({root:fileURLToPath(new URL('./candidate/web',import.meta.url)),cacheDir:fileURLToPath(new URL('./cache',import.meta.url)),plugins:[react()],test:{environment:'jsdom',globals:true,css:true,include:['src/console/ConsoleReadFailure.test.tsx','src/console/IndependentReadErrors.test.tsx'],reporters:['verbose']}})
