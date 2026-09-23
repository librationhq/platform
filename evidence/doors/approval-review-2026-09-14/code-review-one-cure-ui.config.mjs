import react from '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/node_modules/@vitejs/plugin-react/dist/index.js'
export default {
  plugins: [react()],
  cacheDir: '/Users/deepankerseth/Work/libration-campaign/approval-integrity-2026-09-14/code-review-one-vite-cure-cache',
  resolve: { alias: {
    'react/jsx-dev-runtime': '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/node_modules/react/jsx-dev-runtime.js',
    'react/jsx-runtime': '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/node_modules/react/jsx-runtime.js',
  }},
  test: {
    environment: 'jsdom',
    globals: true,
    css: { include: [/console-(shell|tokens)\.css/] },
    include: ['/Users/deepankerseth/Work/libration-campaign/approval-integrity-2026-09-14/code-review-one-cure-ui.test.tsx', '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/src/console/ApprovalReview.test.tsx', '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/src/console/CaseRoom.test.tsx'],
  },
}
