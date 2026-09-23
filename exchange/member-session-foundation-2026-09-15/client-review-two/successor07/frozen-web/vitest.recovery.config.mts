import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({plugins:[react()],cacheDir:'./.vite-recovery',test:{environment:'jsdom',include:['src/RecoveryFailure.test.tsx']}})
