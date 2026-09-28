*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 8 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,re
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad')
A=Path(__file__).parent
C='~/Work/.libration-platform-worktrees/claude-continuation-20260923'
B='b2b4b162223345bd0676a5ea6bb5ec2c0860dff9';H='7f2fb42959f71b805ba5778e003b1b386616bc89'
P='exchange/session-prepared-2026-09-25/'
def safe(p):
 assert not any(x in p.lower() for x in ['sealed-lane','founder-lane','/sheets/','dossier','crucible/answers','/.env','libration docs']),p
 return p
def git(*args):return subprocess.check_output(['git','-C',C,*args])
def blob(ref,p):safe(p);return git('show',ref+':'+p)
def sha(b):return hashlib.sha256(b).hexdigest()
def ident(b):return {'bytes':len(b),'sha256':sha(b)}
def red(b):return b.replace(b'~',b'~').replace(b'-Users-<user>',b'-Users-<user>').replace(b'[an address-shaped token the person-data guard refuses, redacted]',b'[an address-shaped token the person-data guard refuses, redacted]')
def tree(r):
 out={}
 for x in git('ls-tree','-rz',r).split(b'\0'):
  if x:
   m,p=x.split(b'\t',1);out[p.decode()]=m.decode()
 return out
old,new=tree(B),tree(H)
changes=[x.split('\t') for x in git('diff','--name-status',B,H).decode().splitlines()]
assert len(changes)==239 and all(st in ['A','M'] for st,p in changes)
rows=[]
for st,p in changes:
 safe(p);cb=blob(H,p)
 if st=='A' and p.startswith(P):
  sp=S/p[len(P):];safe(str(sp));raw=sp.read_bytes();header,body=cb.split(b'\n\n',1) if cb.startswith(b'*Landed copy:') else (b'',cb)
  n=raw.count(b'~')+raw.count(b'-Users-<user>');v=raw.count(b'[an address-shaped token the person-data guard refuses, redacted]')
  countok=(not n or f'{n} occurrence(s)'.encode() in header) and (not v or f'{v} address-shaped token(s)'.encode() in header)
  assert body==red(raw) and countok,p
  rows.append({'path':p,'source_path':str(sp),'copy':ident(cb),'raw':ident(raw),'git_blob':new[p].split()[-1],'comparison_stage':'final exact transform','matches':True,'disclosure_counts_match':countok,'account_occurrences':n,'vendor_occurrences':v,'header':header.decode()})
assert len(rows)==234
prefixes=[]
for st,p in changes:
 if st=='M':
  b=blob(B,p);h=blob(H,p);assert h.startswith(b)
  prefixes.append({'path':p,'old':ident(b),'new':ident(h),'prefix':True,'appended_bytes':len(h)-len(b)})
# Direct handoff is a transformed original plus separately authored validation append.
p='exchange/HANDOFF-2026-09-29-clean-stop.md';raw=(S/Path(p).name).read_bytes();copy=blob(H,p);header,body=copy.split(b'\n\n',1);assert body.startswith(red(raw));tail=body[len(red(raw)):];assert tail.startswith(b'\n\n## Checkpoint validation addendum')
direct={'path':p,'raw_path':str(S/Path(p).name),'raw':ident(raw),'copy':ident(copy),'raw_transformed_prefix':True,'declared_account_count':6,'actual_account_count':raw.count(b'~')+raw.count(b'-Users-<user>'),'validation_append':ident(tail)}
(A/'handoff-validation-append.txt').write_bytes(tail)
commits=git('rev-list','--reverse',B+'..'+H).decode().splitlines();history=[];parent=B
for i,h in enumerate(commits):
 mods=[]
 for line in git('diff','--name-status',parent,h).decode().splitlines():
  st,p=line.split('\t');safe(p)
  if st=='M':assert blob(h,p).startswith(blob(parent,p));mods.append(p)
 q=subprocess.run(['git','-C',C,'diff','--check',parent,h],capture_output=True)
 (A/f'whitespace-{i+1}.txt').write_bytes(q.stdout+q.stderr)
 diag=[]
 for l in q.stdout.decode().splitlines():
  m=re.match(r'^(.*):(\d+): (trailing whitespace\.|new blank line at EOF\.)$',l)
  if m:diag.append({'path':m[1],'line':int(m[2]),'kind':m[3]})
 ds=set(x['path'] for x in diag)
 if i==0:
  summary=json.loads((S/'clean-stop-raw-whitespace-summary.json').read_text());assert len(ds)==8 and len(diag)==1868 and q.returncode==2
  assert sha(q.stdout)==summary['source_diagnostic_sha256']
  assert ds==set(x['path'] for x in summary['paths'])
  for e in summary['paths']:assert ident(blob(h,e['path']))=={'bytes':e['bytes'],'sha256':e['sha256']}
 elif i==1:assert q.returncode==0 and not diag
 else:
  summary=json.loads((S/'resumed-reviews-whitespace-summary.json').read_text());assert len(diag)==3 and ds=={summary['path']} and [x['line'] for x in diag]==summary['lines'] and q.returncode==2
  assert sha(blob(h,summary['path']))==summary['sha256']
 history.append({'commit':h,'parent':parent,'tree':git('rev-parse',h+'^{tree}').decode().strip(),'shortstat':git('diff','--shortstat',parent,h).decode().strip(),'append_only_modified_paths':mods,'diff_check_exit':q.returncode,'diagnostics':len(diag),'diagnostic_paths':sorted(ds),'diagnostic_sha256':sha(q.stdout),'raw_output':str(A/f'whitespace-{i+1}.txt')});parent=h
unchanged=sum(1 for p,v in old.items() if new.get(p)==v)
assert len(old)-unchanged==4
out={'base':B,'head':H,'repository':C,'base_tree':git('rev-parse',B+'^{tree}').decode().strip(),'head_tree':git('rev-parse',H+'^{tree}').decode().strip(),'changed_paths':239,'insertions':56916,'deletions':0,'unchanged_old_paths_metadata_only':unchanged,'copy_pairs':rows,'modified_record_prefixes':prefixes,'direct_handoff':direct,'commit_checks':history,'scope':'Read-only git/stdlib byte checks only. No original referenced forbidden input followed; no product import or runtime.'}
(A/'final-reconciliation.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps({k:v for k,v in out.items() if k not in ['copy_pairs','modified_record_prefixes']},indent=2))
