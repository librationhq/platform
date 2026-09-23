import {fileURLToPath} from 'node:url'
import {defineConfig} from '../../../web/node_modules/vitest/dist/config.js'
import react from '../../../web/node_modules/@vitejs/plugin-react/dist/index.js'
export default defineConfig({
  root:fileURLToPath(new URL('../',import.meta.url)),
  cacheDir:fileURLToPath(new URL('./.cache',import.meta.url)),plugins:[react()],
  test:{css:true,environment:'jsdom',globals:true,include:['integration/CuredBoundaries.test.tsx','integration/OwnershipControls.test.tsx','integration/cure/web/src/console/Dispatch.test.tsx','integration/cure/web/src/console/Quarantine.test.tsx'],reporters:['verbose']}
})
