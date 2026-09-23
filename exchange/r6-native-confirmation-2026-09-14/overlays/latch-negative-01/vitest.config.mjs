import { defineConfig } from "/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/node_modules/vitest/dist/config.js"
import react from "/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/node_modules/@vitejs/plugin-react/dist/index.js"
export default defineConfig({
  root: "/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r6-native-confirmation-2026-09-14/overlays/latch-negative-01/web", cacheDir: "/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r6-native-confirmation-2026-09-14/overlays/latch-negative-01/.cache", plugins: [react()],
  test: { environment: 'jsdom', globals: true, include: ['src/console/Escalations.test.tsx', 'src/console/ReviewConfirm.test.tsx'], reporters: ['verbose'] }
})
