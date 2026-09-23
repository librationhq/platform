"""Bind one immutable, finite first-unit iteration. Never starts a runtime."""
import ast
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
base=ROOT/'exchange/r3-source-composition-2026-09-15/source-manifest.json'
assert sha(base)=='72eaec6fb879b0e8fd4a3d081147b4247d3bd597f85aa431e6c3daf344e7e136'
parent=json.loads(base.read_text())
selection={k:dict(v) for k,v in parent['files'].items()}
for target,entry in selection.items():
 assert sha(ROOT/entry['candidate_path'])==entry['candidate_sha256'],target
iteration=HERE/'iterations'/sys.argv[1]
assert not iteration.exists()
iteration.mkdir(parents=True)
changed={}
for path in sorted((HERE/'files').rglob('*.py')):
 target=str(path.relative_to(HERE/'files'))
 entry=selection.get(target)
 original=ROOT/entry['candidate_path'] if entry else ROOT/target
 original_sha=sha(original) if original.is_file() else None
 if original_sha==sha(path):continue
 ast.parse(path.read_text(),filename=str(path))
 saved=iteration/'files'/target;saved.parent.mkdir(parents=True,exist_ok=True);saved.write_bytes(path.read_bytes())
 selection[target]={'candidate_path':str(saved.relative_to(ROOT)),'candidate_sha256':sha(saved),
                    'original_path':str(original.relative_to(ROOT)) if original.is_file() else None,
                    'original_sha256':original_sha}
 changed[target]=selection[target]
source=HERE/'prospective/receipt_engagement.sql'
saved=iteration/'prospective/receipt_engagement.sql';saved.parent.mkdir();saved.write_bytes(source.read_bytes())
selection['prospective/receipt_engagement.sql']={'candidate_path':str(saved.relative_to(ROOT)),
 'candidate_sha256':sha(saved),'original_path':None,'original_sha256':None}
changed['prospective/receipt_engagement.sql']=selection['prospective/receipt_engagement.sql']
record={'status':'Frozen inputs for one prospective component test iteration; not reviewed or executed',
 'tier':'T0','cliff':'off-cliff','base_manifest':str(base.relative_to(ROOT)),'base_sha256':sha(base),
 'files':selection,'own_targets':list(changed),'selection_count':len(selection),
 'migration_limit':'historical127 + selected fold128 + origin131 + unnumbered prospective SQL; no current gapless/P0 claim'}
manifest=iteration/'source-manifest.json';manifest.write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({'manifest':str(manifest.relative_to(ROOT)),'sha256':sha(manifest),
                  'selected':len(selection),'own_targets':list(changed)},indent=2))
