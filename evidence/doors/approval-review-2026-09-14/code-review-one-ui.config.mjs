import react from '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/node_modules/@vitejs/plugin-react/dist/index.js'
export default {
  plugins: [react()],
  resolve: { alias: {
    'react/jsx-dev-runtime': '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/node_modules/react/jsx-dev-runtime.js',
    'react/jsx-runtime': '/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/web/node_modules/react/jsx-runtime.js',
  }},
  test: {
    environment: 'jsdom',
    include: ['/Users/deepankerseth/Work/libration-campaign/approval-integrity-2026-09-14/code-review-one-ui.test.tsx'],
  },
}
