export default { cacheDir: './.vite-member-record', test: { environment: 'node', include: ['src/memberRecord.test.ts'], pool: 'threads', maxWorkers: 1, fileParallelism: false, testTimeout: 5000 } }
