"""Finite patch application; no Git and no whole-repository copying."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
CORE=HERE.parents[1]
manifest=json.loads((HERE/'source-manifest.json').read_text())
core=json.loads((CORE/'source-manifest.json').read_text())
for mode in ('posture','cumulative'):
    entries=manifest['files'] if mode=='posture' else {**core['files'],**manifest['files']}
    folder=Path(tempfile.mkdtemp(prefix='libration-posture-4286-compose-'))
    try:
        for name in entries:
            source=ROOT/name
            if source.exists():
                target=folder/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(source.read_bytes())
        patch=HERE/('candidate.patch' if mode=='posture' else 'cumulative-core-v1.patch')
        result=subprocess.run(['patch','-p1','--batch'],input=patch.read_bytes(),cwd=folder,capture_output=True)
        assert result.returncode==0,result.stdout.decode()+result.stderr.decode()
        for name,record in entries.items():assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==record['candidate_sha256'],name
        print(mode,'patch exactly reproduces',len(entries),'targets; temporary copy removed')
    finally:shutil.rmtree(folder)
for path in (HERE/'files').rglob('*.py'):compile(path.read_text(),str(path),'exec')
print('Finite Python sources compile. SQL executed in the owned real-PG tests.')
