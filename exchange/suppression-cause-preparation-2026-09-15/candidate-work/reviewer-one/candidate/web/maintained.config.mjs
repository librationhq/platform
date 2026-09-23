import {defineConfig} from 'vitest/config'
export default defineConfig({cacheDir:'../../maintained-cache',test:{globals:true,environment:'jsdom',include:['src/console/CaseRoom.test.tsx']}})
