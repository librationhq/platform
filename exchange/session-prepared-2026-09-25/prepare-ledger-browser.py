*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json
s=Path(__file__).parent; h=s/'ledger-cutoff-browser-r1';assert not h.exists();h.mkdir()
w=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');dep=Path('~/.codex/worktrees/percard-sort-door/Libration AI Platform/web/node_modules')
(h/'index.html').write_text('<!doctype html><html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Fictional Ledger browser verification</title></head><body><div id="root"></div><script type="module" src="/main.tsx"></script></body></html>\n')
entry='''import React from 'react';
import {createRoot} from 'react-dom/client';
import {Ledger} from SOURCE;
import TOKENS;
import SHELL;
const card='11111111-2222-4333-8444-555555555555';
const entries=[
{event_id:'aaaaaaaa-0000-4000-8000-000000000001',seq:1,literal:'notice.drafted',actor_type:'system_job',actor_ref:'notify.compose',recorded_at:'2026-08-12T20:12:03.123456+00:00'},
{event_id:'aaaaaaaa-0000-4000-8000-000000000002',seq:2,literal:'notice.approved',actor_type:'human',actor_ref:'operator-example',recorded_at:'2026-08-12T20:14:41+00:00'}];
const chain={entries:41,breaks:0,first_break:null,at:'2026-09-28T17:00:00+00:00',checked:['canonical','chain'],unchecked:['merkle','timestamp','coverage']};
window.__ledgerRequests=[];window.__ledgerErrors=[];
window.addEventListener('error',e=>window.__ledgerErrors.push(e.message));
window.addEventListener('unhandledrejection',e=>window.__ledgerErrors.push(String(e.reason)));
window.fetch=async(input)=>{
const url=String(input);window.__ledgerRequests.push(url);
if(url===`/api/console/cards/${card}/ledger`) return Response.json({card_id:card,entries,chain});
const parsed=new URL(url,location.origin);
if(parsed.pathname===`/api/console/cards/${card}/ledger/as-recorded`){
const cutoff=parsed.searchParams.get('recorded_before');
if(cutoff==='2026-99-12T20:13:03Z')return Response.json({detail:'the requested cutoff is invalid'},{status:422});
const empty=cutoff==='2026-08-12T19:00:00Z';
return Response.json({card_id:card,recorded_before:empty?'2026-08-12T19:00:00+00:00':'2026-08-12T20:13:03.123456+00:00',observed_at:chain.at,basis:'stored sealed-event recorded_at',selection:empty?'no matching sealed entries':'matching sealed entries',entries:empty?[]:entries.slice(0,1),chain_at_read:chain,chain_scope:'tenant chain at read time; not a historical prefix proof',not_established:['commit-time visibility','pending or unsealed facts','graph or membership history','past or current card state','externally authenticated event time']});
}
return Response.json({detail:'fictional harness has no response for this request'},{status:503});
};
createRoot(document.getElementById('root')!).render(<main className="console"><div className="sandbox"><b>Fictional browser verification.</b> Canned API responses; authentication and database are not exercised.</div><div className="surface"><div className="mast"><span className="wordmark">LIBRATION</span><span className="meta">Example campus · Operator Example</span></div><h1>Ledger</h1><Ledger cardId={card} seat={{handle:'operator-example',display_name:'Operator Example'}} /></div></main>);
'''
for key,rel in [('SOURCE','Ledger.tsx'),('TOKENS','console-tokens.css'),('SHELL','console-shell.css')]:entry=entry.replace(key,json.dumps('/@fs'+str(w/'web/src/console'/rel)))
(h/'main.tsx').write_text(entry)
server=f'''import {{createServer}} from {json.dumps(str(dep/'vite/dist/node/index.js'))};
import react from {json.dumps(str(dep/'@vitejs/plugin-react/dist/index.js'))};
const server=await createServer({{root:{json.dumps(str(h))},configFile:false,envDir:false,plugins:[react()],server:{{host:'127.0.0.1',port:4177,strictPort:true,fs:{{allow:[{json.dumps(str(h))},{json.dumps(str(w/'web'))},{json.dumps(str(dep))}]}}}}}});
await server.listen();console.log('LEDGER_FIXTURE_READY http://127.0.0.1:4177');
const close=async()=>{{await server.close();process.exit(0);}};
process.on('SIGTERM',close);process.on('SIGINT',close);
'''
(h/'server.mjs').write_text(server)
print(json.dumps({'harness':str(h),'fixture_only':True,'env_loading':False,'port':4177}))
