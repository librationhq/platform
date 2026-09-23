import {defineConfig} from 'vitest/config';
export default defineConfig({cacheDir:'.vitest-cache',test:{environment:'jsdom',include:['src/console/*.test.tsx'],maxWorkers:1,fileParallelism:false}});
