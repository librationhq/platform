"""Apply only the finite submitted paths in removed owned temporary folders."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=ROOT/'exchange/r6-notice-review-binding-2026-09-14'
manifest=json.loads((HERE/'source-manifest.json').read_text())
for mode in ('cumulative','delta'):
    folder=Path(tempfile.mkdtemp(prefix='libration-freeze-4284-compose-'))
    try:
        for name,record in manifest['files'].items():
            original=BASE/'files'/name if mode=='delta' and (BASE/'files'/name).exists() else ROOT/name
            if original.exists():
                target=folder/name
                target.parent.mkdir(parents=True,exist_ok=True)
                target.write_bytes(original.read_bytes())
        patch=HERE/('candidate.patch' if mode=='cumulative' else 'freeze-only.patch')
        result=subprocess.run(['patch','-p1','--batch'],input=patch.read_bytes(),cwd=folder,capture_output=True)
        assert result.returncode==0,result.stdout.decode()+result.stderr.decode()
        for name,record in manifest['files'].items():
            assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==record['candidate_sha256'],name
        print(mode,'patch applies and exactly reproduces all',len(manifest['files']),'target bytes')
    finally:
        shutil.rmtree(folder)
for name in manifest['files']:
    compile((HERE/'files'/name).read_text(),name,'exec')
print('All finite candidate Python sources compile; owned temporary folders removed.')
