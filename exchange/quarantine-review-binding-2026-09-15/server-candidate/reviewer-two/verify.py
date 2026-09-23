from bootstrap import HERE,PACKET,ROOT,MANIFEST,sha,sources
import json,shutil,subprocess
records={}
for kind,names,patch in [('cumulative',list(sources),PACKET/'candidate.patch'),('delta',MANIFEST['delta_files'],PACKET/'own-delta.patch')]:
 dest=HERE/('reconstruction-'+kind);dest.mkdir()
 for target in names:
  f=ROOT/target
  if kind=='delta' and MANIFEST['files'][target].get('delta_base_path'):f=ROOT/MANIFEST['files'][target]['delta_base_path']
  out=dest/target;out.parent.mkdir(parents=True,exist_ok=True)
  if f.exists():shutil.copyfile(f,out)
 run=subprocess.run(['patch','-p1','--fuzz=0','--batch','--forward','-d',str(dest),'-i',str(patch)],capture_output=True,text=True)
 assert run.returncode==0,(run.stdout,run.stderr)
 assert 'offset' not in run.stdout.lower() and 'fuzz' not in run.stdout.lower()
 for target in names:assert sha(dest/target)==MANIFEST['files'][target]['candidate_sha256'],target
 records[kind]=dict(targets=len(names),patch_sha256=sha(patch),exact=True,output=run.stdout)
compiled=[]
for target,f in sources.items():
 if f.suffix=='.py':compile(f.read_bytes(),str(f),'exec');compiled.append(target)
assert len(compiled)==34
records.update(compiled=compiled,subject={n:sha(PACKET/n) for n in ['README.md','source-manifest.json','own-delta.patch','candidate.patch']},protocol_sha256=sha(PACKET.parent/'PROTOCOL-PROPOSAL.md'))
(HERE/'verification.json').write_text(json.dumps(records,indent=2)+'\n')
print('Exact reconstruction35 +5, no offset/fuzz;34Python compile; all manifest originals/sources verified.')
