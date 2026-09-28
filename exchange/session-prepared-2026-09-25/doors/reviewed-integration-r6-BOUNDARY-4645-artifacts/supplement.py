*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib,ast
w='~/.codex/worktrees/records-part14/Libration AI Platform';s=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');o=Path(__file__).parent;a=json.loads((o/'audit.json').read_text());B=a['base'];H=a['head'];R=a['r5']
def g(*args):return subprocess.check_output(['git','-C',w,*args])
for item in a['per_pick']:assert len(g('rev-list','--parents','-n','1',item['source']).split())==2
assert g('show',H+':session/HANDOFF_LOG.md').startswith(g('show',B+':session/HANDOFF_LOG.md'))
old=g('show',B+':packages/spine/tests/test_lifecycle.py').decode();new=g('show',H+':packages/spine/tests/test_lifecycle.py').decode();ot=ast.parse(old);nt=ast.parse(new)
oc=next(n for n in ot.body if isinstance(n,ast.ClassDef) and n.name=='Lifecycle');setup=next(n for n in oc.body if isinstance(n,ast.FunctionDef) and n.name=='setUpClass');helper=next(n for n in nt.body if isinstance(n,ast.FunctionDef) and n.name=='initialize_lifecycle')
oldlines=old.splitlines(True)[setup.body[1].lineno-1:setup.end_lineno];newlines=new.splitlines(True)[helper.body[0].lineno-1:helper.end_lineno]
# Earlier one-off check sliced every line, deleting an empty line's newline.
# Record its exact failing expression/result, then use indentation-only removal.
assert ''.join(x[4:] for x in oldlines)!=''.join(newlines)
assert ''.join(x[4:] if x.startswith('    ') else x for x in oldlines)==''.join(newlines)
(o/'supplement-initial-error.txt').write_text('Initial one-off supplemental command exited 1 at the byte comparison:\nAssertionError\nExpression: join(x[4:] for x in oldlines) == join(newlines)\nCause reproduced: unconditional [4:] removes the newline of a blank line. AST equality had already passed. Correct indentation-only removal preserves that newline; all 53 initialization lines then compare equal. No source, test, or expected source bytes changed.\n')
inputs=['local-integration-inventory-r6.json','local-integration-inventory-r5.json','prepare-reviewed-integration-r6.py','cut-local-integration-r6.sh','cut-unit-codex.sh','reviewed-local-integration-r6-cut.log','blobs-reviewed-local-integration-r6.txt','check-landing-reviewed-local-integration-r6.txt','check-picked-reviewed-local-integration-r6.txt','cherry-pick-reviewed-local-integration-r6.err','local-integration-r6-cutter-difference.json','makers/store-writer-order-MAKER-4650.md','doors/accessibility-matrix-DOOR-HAND.md','doors/store-writer-order-DOOR-HAND.md','doors/server-document-language-DOOR-4645.md']
manifest={p:{'bytes':(s/p).stat().st_size,'sha256':hashlib.sha256((s/p).read_bytes()).hexdigest()} for p in inputs};(o/'input-hashes.json').write_text(json.dumps(manifest,indent=2)+'\n')
summary={'original_sources_all_single_parent':True,'r6_handoff_starts_with_base_bytes':True,'r5_r6_merge_base':g('merge-base',R,H).decode().strip(),'lifecycle_initialization_bytes_equal_after_indentation_only_dedent':True,'lifecycle_initialization_lines':len(newlines),'source_head':g('rev-parse','HEAD').decode().strip(),'source_status':g('status','--porcelain').decode(),'card_line':[x for x in g('show',H+':3_Engineering.md').decode().splitlines() if x.startswith('CARD_SHA256 =')],'vision_sha256':hashlib.sha256(g('show',H+':1_Vision.md')).hexdigest(),'cut_log_explicit_conflict_markers':(s/'reviewed-local-integration-r6-cut.log').read_text().count('a conflict in the generated map alone: regenerated')}
(o/'supplement.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2));print('HASHED_INPUTS',len(inputs))
