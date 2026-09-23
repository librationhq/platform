import {defineConfig} from 'vitest/config';
export default defineConfig({cacheDir:'.vitest-cache',test:{globals:true,environment:'jsdom',include:['src/console/*.test.tsx'],maxWorkers:1,fileParallelism:false}});
