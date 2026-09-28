*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

"""Read exact Git objects and save source-only evidence. No project imports/runtime."""
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess
from datetime import datetime, timezone
R = '~/.codex/worktrees/percard-sort-door/Libration AI Platform'
H = '66325fbbc8fe63315f4b5d1f0b1a435d8de3d5c1'
A = Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/makers/delivery-matrix-INVESTIGATE-4650-artifacts')
A.mkdir(exist_ok=False)
def git(*args):
    return subprocess.check_output(['git', '-C', R, *args])
def obj(p):
    return git('show', H+':'+p)
spans = {
 'exchange/CAPABILITY_LEDGER.md': [(1,118),(139,139),(164,164)],
 'exchange/MERGED_FLOORS_PROPOSAL.md': [(1,55)],
 'exchange/RULINGS_2026-09-24.md': [(390,424)],
 'GROUNDWORK.md': [(206,236)],
 'ARCHITECTURE.md': [(810,890)],
 'fix_plan.md': [(9451,9495)],
 'db/migrations/0006_approvals_and_projections.sql': [(111,145)],
 'db/migrations/0070_one_delivery_truth_with_its_guards.sql': [(1,150)],
 'db/migrations/0071_the_whole_tuple_and_the_members_withdrawal.sql': [(1,70)],
 'db/migrations/0072_the_whole_tuple_means_the_whole_tuple.sql': [(1,120)],
 'db/migrations/0088_the_one_inbound_edge_an_esp_accept_needs.sql': [(1,39)],
 'db/migrations/0089_the_accept_moment_stops_moving.sql': [(1,163)],
 'packages/spine/notify/send.py': [(1,105),(130,251),(1009,1046),(1408,1501),(1504,1731)],
 'packages/spine/notify/provider.py': [(1,31)],
 'packages/spine/notify/email.py': [(1,100)],
 'packages/spine/notify/sms.py': [(1,100)],
 'packages/spine/api/app.py': [(824,908),(1164,1218)],
 'packages/spine/tests/test_send_worker.py': [(220,303),(596,641)],
 'packages/spine/tests/test_cascade_cancel.py': [(388,531),(586,723),(893,940)],
 'packages/spine/tests/db_util.py': [(1,82)],
}
identities=[]; output=[]
for p, ranges in spans.items():
    b=obj(p); lines=b.decode().splitlines(); identities.append({'path':p,'git_blob':git('rev-parse',H+':'+p).decode().strip(),'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'selected_lines':ranges})
    output.append('\nFILE '+p+' AT '+H)
    for start,end in ranges:
        output.extend(f'{n}: {lines[n-1]}' for n in range(start,min(end,len(lines))+1))
(A/'source-excerpts.txt').write_text('\n'.join(output)+'\n')
(A/'source-identities.json').write_text(json.dumps(identities,indent=2)+'\n')
paths=['DECISIONS.md','FORKS.md','GROUNDWORK.md','ARCHITECTURE.md','fix_plan.md','exchange/CAPABILITY_LEDGER.md','exchange/MERGED_FLOORS_PROPOSAL.md','exchange/MERGED_DRAFTS_PROPOSAL.md','exchange/PRESUMED_RULINGS.md','exchange/FOUNDER-DECISIONS-2026-09-24.md','exchange/DECISION-BRIEF-2026-09-24.md','exchange/investigations/capability-map-INV-4526.md','exchange/investigations/testing-inventory-INV-4507.md']
paths += ['exchange/'+p for p in git('ls-tree','--name-only',H+':exchange').decode().splitlines() if p.startswith('RULINGS_') and p.endswith('.md')]
pat=re.compile(r'AC[- ]?3|G-A3|12.{0,40}(?:conditions?|channel)|twelve.{0,40}(?:conditions?|channel)',re.I)
search={'commit':H,'pattern':pat.pattern,'scope':paths,'results':[],'claim':'Scoped public text search only; not proof of global absence; forbidden lane files not opened.'}
for p in paths:
    lines=obj(p).decode().splitlines()
    search['results'] += [{'path':p,'line':n,'text':line} for n,line in enumerate(lines,1) if pat.search(line)]
(A/'condition-search.json').write_text(json.dumps(search,indent=2)+'\n')
mod=ast.parse(obj('packages/spine/notify/send.py'))
values={}
for node in mod.body:
    if isinstance(node,ast.Assign):
        for t in node.targets:
            if isinstance(t,ast.Name) and t.id in ('_DLR_MOVE','_ACCEPT_STATE','_DLR_ATTEMPTS'):
                values[t.id]=ast.literal_eval(node.value)
sql=obj('db/migrations/0089_the_accept_moment_stops_moving.sql').decode()
edgepart=sql.split('IF (OLD.state, NEW.state) IN (',1)[1].split(') OR OLD.state = NEW.state',1)[0]
edges=re.findall(r"\('([^']+)','([^']+)'\)",edgepart)
states=['queued','sending','dispatched','gateway_accepted','carrier_delivered','confirmed_read','outcome_ambiguous','endpoint_suppressed','failed']
valid=[s for s in states if s!='confirmed_read']
legal={(a,b) for a,b in edges if a in valid and b in valid}|{(s,s) for s in valid}
methods={}
for p in ('packages/spine/tests/test_send_worker.py','packages/spine/tests/test_cascade_cancel.py'):
    t=ast.parse(obj(p)); methods[p]=[{'class':c.name,'method':n.name,'line':n.lineno} for c in t.body if isinstance(c,ast.ClassDef) for n in c.body if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)) and n.name.startswith('test_')]
census={'kind':'static source census, NOT executed tests or independent expected oracle','commit':H,'states':states,'nonidentity_store_edges':edges,'nonidentity_store_edge_count':len(edges),'channels_from_0006':['in_app','sms','push','email','voice'],'phase1_channels_from_ruling71':['sms','email'],'admissible_sms_email_states':valid,'store_valid_ordered_pairs_per_channel':len(valid)**2,'store_legal_pairs_per_channel':len(legal),'store_refused_valid_pairs_per_channel':len(valid)**2-len(legal),'confirmed_read_update_attempts_per_channel':len(valid),'confirmed_read_illegal_origin_grid_cells_per_channel':len(states),'accept_state':values['_ACCEPT_STATE'],'dlr_moves':[{'channel':k[0],'event':k[1],'from':k[2],'to':v} for k,v in values['_DLR_MOVE'].items()],'dlr_attempt_bound':values['_DLR_ATTEMPTS'],'old_dlr_nonidentity_cells':sum(k[2]!=v for k,v in values['_DLR_MOVE'].items()),'old_dlr_identity_cells':sum(k[2]==v for k,v in values['_DLR_MOVE'].items()),'old_test_methods':methods}
(A/'static-census.json').write_text(json.dumps(census,indent=2)+'\n')
(A/'workspace-state.json').write_text(json.dumps({'captured_utc':datetime.now(timezone.utc).isoformat(),'source_read_commit':H,'workspace_head':git('rev-parse','HEAD').decode().strip(),'workspace_tree':git('rev-parse','HEAD^{tree}').decode().strip(),'branch':git('branch','--show-current').decode().strip(),'status_porcelain':git('status','--porcelain').decode(),'no_project_imports':True,'no_db_runtime':True,'dependency_files_not_accessed_or_mutated':True},indent=2)+'\n')
print(json.dumps({'artifacts':str(A),'edge_count':len(edges),'store_legal_per_channel':len(legal),'old_dlr_count':len(values['_DLR_MOVE']),'search_hits':len(search['results'])}))
