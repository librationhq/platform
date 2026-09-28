*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,re,hashlib,collections
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');A=S/'doors/ac3-public-condition-source-4651-artifacts'
W='~/.codex/worktrees/percard-sort-door/Libration AI Platform';H='25b48aef2bdf9ff39e5f97ef9dab211c354ff136'
def git(*a):return subprocess.check_output(['git','-C',W,*a])
def dump(n,v):(A/n).write_text(json.dumps(v,indent=2)+'\n')
paths=git('ls-tree','-r','--name-only',H).decode().splitlines()
roots={'ARCHITECTURE.md','DECISIONS.md','FORKS.md','FORK_INVENTORY.md','GROUNDWORK.md','GROUNDWORK_VERIFICATION.md','RESEARCH.md','README.md','CAMPAIGN_CONTRACT.md','fix_plan.md','A35_RATIFICATION.md','A43_PANEL_SENTENCES.md','A44_PANEL_SENTENCES_2.md','A45_NOTICE_TEMPLATES.md','WIRE_GATE_CHECKLIST.md'}
def classify(p):
 l=p.lower()
 if any(x in l for x in ('.env','dossier','answers','founder-lane','sealed-lane','sealed15','sealed-15','sealed_15','transcript','credentials','private','vault','node_modules','runtime','capture','_raw','letter-drafts','enacting-','section22','sealed_workflow')):return 'excluded-sensitive-or-runtime-marker'
 if p.startswith(('sheets/','crucible/','evidence/doors/','evidence/runs/','exchange/inference-')):return 'excluded-held-or-capture-tree'
 if p in roots:return 'read-public-canon'
 if p.startswith('exchange/') and p.count('/')==1 and p.endswith('.md') and not any(x in l for x in ('handoff','codex_boot','program_','stems','seating_drafts','questions_for','letter_forks')):return 'read-public-exchange-top-level'
 if p.startswith('exchange/investigations/') and p.endswith('.md'):return 'read-public-investigation'
 if p.startswith('evidence/maps/') and p.endswith('.md'):return 'read-public-map'
 if p.startswith(('design/','research/','specs/')) and p.endswith('.md'):return 'read-public-design-research-spec'
 if p.startswith('packages/spine/tests/') and p.endswith('.py'):return 'read-acceptance-test-source'
 if p.startswith('packages/spine/notify/') and p.endswith('.py'):return 'read-delivery-producer-source'
 if p.startswith('db/migrations/') and p.endswith('.sql'):return 'read-schema-source'
 return 'outside-deliberate-public-scope'
inv=[{'path':p,'classification':classify(p)} for p in paths]
# Inventory and filters are persisted before the first content read.
dump('candidate-inventory.json',{'head':H,'tree':git('rev-parse',H+'^{tree}').decode().strip(),'policy_source':str(S/'briefs/ac3-public-condition-source-4651.md'),'path_count':len(paths),'paths':inv})
patterns={
 'ac3_and_mandated_conditions':r'\bAC[\s_\-–‑]?0?3\b|\bG[\-–]A3\b|(?:12|twelve).{0,65}(?:condition|per.channel)|condition.{0,65}(?:12|twelve)|D-058',
 'delivery_condition_categories':r'out.of.order|forged.{0,35}(?:state|higher)|honesty.ceiling|ordered.state.pair|\bdemotion\b',
}
compiled={k:re.compile(v,re.I) for k,v in patterns.items()};ids=[];matches=[]
for e in inv:
 if not e['classification'].startswith('read-'):continue
 p=e['path'];b=git('show',H+':'+p);t=b.decode('utf-8')
 ids.append({'path':p,'blob':git('rev-parse',H+':'+p).decode().strip(),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
 for n,line in enumerate(t.splitlines(),1):
  groups=[k for k,rx in compiled.items() if rx.search(line)]
  if groups:matches.append({'path':p,'line':n,'patterns':groups,'line_sha256':hashlib.sha256(line.encode()).hexdigest()})
dump('search-results.json',{'head':H,'patterns':patterns,'searched_paths':len(ids),'matches':matches,'limits':'Read only classified admitted paths. Not global absence; no forbidden blob or history content read.'})
dump('source-identities.json',{'head':H,'sources':ids})
print(json.dumps({'classified':dict(collections.Counter(x['classification'] for x in inv)),'searched':len(ids),'match_count':len(matches),'match_paths':dict(collections.Counter(x['path'] for x in matches))},indent=2))
