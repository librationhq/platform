import { defineConfig } from 'vitest/config'
import react from '@vitejs/plugin-react'
export default defineConfig({plugins:[react()],cacheDir:'./.vite-reviewer',
  test:{environment:'jsdom',include:['src/ReviewerTwo.test.tsx']}})
