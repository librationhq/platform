*Landed copy: 6 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

import {createServer} from "~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules/vite/dist/node/index.js";
import react from "~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules/@vitejs/plugin-react/dist/index.js";
const server=await createServer({root:"/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/ledger-cutoff-browser-r1",configFile:false,envDir:false,plugins:[react()],server:{host:'127.0.0.1',port:4177,strictPort:true,fs:{allow:["/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/ledger-cutoff-browser-r1","~/.codex/worktrees/platform-landing/Libration AI Platform/web","~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules"]}}});
await server.listen();console.log('LEDGER_FIXTURE_READY http://127.0.0.1:4177');
const close=async()=>{await server.close();process.exit(0);};
process.on('SIGTERM',close);process.on('SIGINT',close);
