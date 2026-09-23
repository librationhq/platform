import {fileURLToPath} from 'node:url'
import {defineConfig} from '../../../web/node_modules/vitest/dist/config.js'
import react from '../../../web/node_modules/@vitejs/plugin-react/dist/index.js'
export default defineConfig({root:fileURLToPath(new URL('./candidate/web',import.meta.url)),cacheDir:fileURLToPath(new URL('./cache-candidate',import.meta.url)),plugins:[react()],test:{css:true,environment:'jsdom',globals:true,include:['src/console/*.test.ts','src/console/*.test.tsx','../reviewer-probes/*.test.tsx'],reporters:['verbose']}})
