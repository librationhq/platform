"""Reconstruct both finite patches in memory; never touch the product tree."""
from pathlib import Path
import hashlib,json,re
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
m=json.loads((HERE/'source-manifest.json').read_text())
base=json.loads((ROOT/'exchange/r6-holds-review-binding-2026-09-14/source-manifest.json').read_text())
def sha(data):return hashlib.sha256(data).hexdigest()
for group in ('dependencies','migration_bootstrap','frozen_originals'):
    for path,digest in m[group].items():assert sha((ROOT/path).read_bytes())==digest,path
for path,item in m['files'].items():
    assert sha((ROOT/item['candidate_path']).read_bytes())==item['candidate_sha256'],path
    assert (sha((ROOT/path).read_bytes()) if (ROOT/path).exists() else None)==item['source_sha256'],path
def reconstruct(patch,delta):
    lines=patch.read_text().splitlines(True);i=0;seen=[]
    while i<len(lines):
        assert lines[i].startswith('--- ');i+=1
        assert lines[i].startswith('+++ b/');key=lines[i][6:].rstrip('\n');i+=1
        source=ROOT/base['files'][key]['candidate_path'] if delta and key in base['files'] else ROOT/key
        old=source.read_text().splitlines(True) if source.exists() else []
        result=[];pos=0
        while i<len(lines) and not lines[i].startswith('--- '):
            match=re.match(r'@@ -(\d+)(?:,\d+)? \+\d+(?:,\d+)? @@',lines[i]);assert match,lines[i]
            start=max(int(match.group(1))-1,0);result.extend(old[pos:start]);pos=start;i+=1
            while i<len(lines) and lines[i][:1] in (' ','+','-') and not lines[i].startswith('--- '):
                sign=lines[i][0];body=lines[i][1:]
                if sign in (' ','-'):assert old[pos]==body,(key,pos);pos+=1
                if sign in (' ','+'):result.append(body)
                i+=1
        result.extend(old[pos:])
        assert sha(''.join(result).encode())==m['files'][key]['candidate_sha256'],key
        seen.append(key)
    expected=set(m['own_targets'] if delta else m['files'])
    assert set(seen)==expected and len(seen)==len(expected)
    return len(seen)
out=dict(own_targets_reconstructed=reconstruct(HERE/'own-delta.patch',True),
    cumulative_targets_reconstructed=reconstruct(HERE/'candidate.patch',False),
    all_source_dependencies_verified=True,product_writes=False)
(HERE/'reconstruction.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
