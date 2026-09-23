from pathlib import Path
import hashlib,json,shutil,subprocess

ROOT=Path('/Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform')
PACKET=ROOT/'exchange/quarantine-review-binding-2026-09-15/client-v2'
OUT=PACKET/'reviewer-one'
COMPOSE=ROOT/'exchange/quarantine-row-composition-v2-2026-09-15'
OLD=ROOT/'exchange/quarantine-review-binding-2026-09-15/client-candidate'
PRIOR=ROOT/'exchange/quarantine-row-composition-2026-09-15'
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def safe(rel):
    p=Path(rel)
    assert not p.is_absolute() and '..' not in p.parts
    assert rel.startswith(('web/','packages/spine/'))
    assert not any(x in rel for x in ['.env','DOSSIER','ANSWERS','corpus/','fixtures/'])
    return p
def checked(p,h):
    actual=digest(p);assert actual==h,(str(p),actual,h);return actual
v=json.loads((PACKET/'source-manifest.json').read_text())
c=json.loads((COMPOSE/'source-manifest.json').read_text())
old=json.loads((OLD/'source-manifest.json').read_text())
prior=json.loads((PRIOR/'source-manifest.json').read_text())
assert checked(PACKET/'source-manifest.json','ce1732a6f8002d351c5474e98ab3a69b2b52a7bd6128826735ed7ef3a94a7ac1')
assert checked(COMPOSE/'source-manifest.json','1542910b541fc1d799b60017733365ea2488fffcde8bf1a6d9fbb3ef18e0f176')
records={}
for rel,e in v['files'].items():
    safe(rel);checked(PACKET/'candidate'/rel,e['candidate_sha256'])
    if e['predecessor_sha256'] is not None:checked(OLD/'candidate'/rel,e['predecessor_sha256'])
    if e['actual_original_sha256'] is not None:checked(ROOT/rel,e['actual_original_sha256'])
    records[rel]={'v2':e['candidate_sha256'],'predecessor':e['predecessor_sha256']}
composition={}
for rel,e in c['submitted_files'].items():
    safe(rel);checked(COMPOSE/'candidate'/rel,e['candidate_sha256'])
    source=Path(e['source_path']);assert str(source).startswith(('exchange/console-row-validation-2026-09-15/','exchange/quarantine-review-binding-2026-09-15/client-v2/'))
    checked(ROOT/source,e['source_sha256']);assert e['source_sha256']==e['candidate_sha256']
    if e['actual_original_sha256'] is not None:checked(ROOT/rel,e['actual_original_sha256'])
    composition[rel]=e['candidate_sha256']
changed=[rel for rel,e in c['submitted_files'].items() if rel not in prior['submitted_files'] or e['candidate_sha256']!=prior['submitted_files'][rel]['candidate_sha256']]
assert sorted(changed)==sorted(v['v2_changed_files'])
assert [r for r,e in v['files'].items() if e['candidate_sha256']!=e['predecessor_sha256']]==v['v2_changed_files']

reconstructed={}
for name,packet,patch,entries,start,kind in [
 ('v2',PACKET,'v2-delta.patch',v['files'],OLD/'candidate','predecessor_sha256'),
 ('composition-cumulative',COMPOSE,'candidate.patch',c['submitted_files'],ROOT,'actual_original_sha256'),
]:
    target=OUT/'reconstruction'/name;target.mkdir(parents=True,exist_ok=False)
    for rel,e in entries.items():
        if e[kind] is not None:
            dst=target/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(start/rel,dst)
    process=subprocess.run(['patch','-p1','--fuzz=0','-i',str(packet/patch)],cwd=target,text=True,capture_output=True)
    capture=process.stdout+process.stderr;(OUT/f'reconstruct-{name}.txt').write_text(capture)
    assert process.returncode==0,capture
    assert not any(x in capture for x in ['offset','fuzz','FAILED'])
    for rel,e in entries.items():checked(target/rel,e['candidate_sha256'])
    reconstructed[name]={'patch_sha256':digest(packet/patch),'count':len(entries),'capture_sha256':digest(OUT/f'reconstruct-{name}.txt')}

for label in ['runtime','predecessor-runtime']:
    runtime=OUT/label
    for rel in c['submitted_files']:
        if not rel.startswith('web/'):continue
        dst=runtime/rel;dst.parent.mkdir(parents=True,exist_ok=True)
        src=COMPOSE/'candidate'/rel
        if label=='predecessor-runtime' and rel=='web/src/console/Quarantine.tsx':src=OLD/'candidate'/rel
        shutil.copyfile(src,dst)
    for name in ['tsconfig.json']:
        shutil.copyfile(COMPOSE/'candidate/web'/name,runtime/'web'/name)
    (runtime/'web/node_modules').symlink_to(ROOT/'web/node_modules',target_is_directory=True)
    (runtime/'web/vitest.config.mjs').write_text("import {defineConfig} from 'vitest/config'\nexport default defineConfig({cacheDir: './.reviewer-cache',test:{environment:'jsdom',globals:true,include:['src/console/ReviewerOneV2.test.tsx','src/console/ReviewerOneQuarantine.test.tsx']}})\n")
    old_probe=PRIOR/'reviewer-one/runtime/web/src/console/ReviewerOneQuarantine.test.tsx'
    shutil.copyfile(old_probe,runtime/'web/src/console/ReviewerOneQuarantine.test.tsx')

(OUT/'source-verification.json').write_text(json.dumps({'status':'independently checked finite sources; no code enactment','v2_manifest':digest(PACKET/'source-manifest.json'),'composition_manifest':digest(COMPOSE/'source-manifest.json'),'v2_files':records,'composition':composition,'changed_from_69':changed,'reconstructions':reconstructed,'copied_old_probe':digest(old_probe),'node':str(Path('/private/tmp/libration-node22-20260914-eydpgbgg/node-v22.23.2-darwin-arm64/bin/node'))},indent=2)+'\n')
print(json.dumps({'v2_sources':len(records),'composed_sources':len(composition),'changed_from_69':changed,'reconstructed':reconstructed},indent=2))
