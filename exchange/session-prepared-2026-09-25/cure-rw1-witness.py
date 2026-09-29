*Landed copy: 3 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
from datetime import datetime, timezone
import ast, hashlib, json, subprocess

s = Path(__file__).parent
c = Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923')
w = Path('~/.codex/worktrees/platform-landing/Libration AI Platform')
prefix = 'exchange/session-prepared-2026-09-25/'
def git(*args):
    return subprocess.check_output(['git', '-C', str(w), *args], text=True).strip()
def copy(p):
    subprocess.run(['python3', str(s/'copy-report.py'), str(p), prefix+str(p.relative_to(s)), str(c)], check=True, capture_output=True)
def identity(p):
    b = p.read_bytes()
    return {'path': str(p), 'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()}

assert git('rev-parse','HEAD') == '538fbb461b0613d078259581279b45e07cf4a7e6'
assert not git('status','--porcelain')
m = s/'doors/governed-cut-b-remaining-witness-ORDINARY-4651.manifest.json'
manifest = json.loads(m.read_text())
for entry in [manifest['output'], *manifest['inputs'], *manifest['package_receipts']]:
    actual = identity(Path(entry['path']))
    assert actual['bytes'] == entry['bytes'] and actual['sha256'] == entry['sha256']
for entry in manifest['git_inputs']:
    b = subprocess.check_output(['git','-C',entry['repository'],'show',entry['git_object']])
    assert len(b) == entry['bytes'] and hashlib.sha256(b).hexdigest() == entry['sha256']
for p in [m, Path(manifest['output']['path'])]: copy(p)
now = datetime.now(timezone.utc).isoformat()
with (c/'exchange/PRESUMED_RULINGS.md').open('a') as f:
    f.write('''\n\n## PR-95 — '''+now+''' — correct the unreachable wrong-link witness

- **Question:** How should RW-1 test incompatible report linkage without bypassing the actual public eligibility gate?
- **Assumed decision:** Keep the real second report unrendered, assert its engaged public control and no_compatible_predecessor, then call both actual lower-level readers under spine_app and require source_incompatible with no predecessor. Preserve complete source snapshots and all preceding waiting-fold/duplicate checks.
- **Reasoning and evidence:** T2 fictional proof-adjacent test correction; no real-use cliff executed. Whole15790-byte independent report a0f4fb01 and its manifest have been read and identities verified. The old public assertion could never reach the source classifier. The correction explicitly separates public gating from lower-level linkage coverage and requires both, without changing product semantics or deleting history.
- **Reversal cost:** One new test method changed in the existing16-path scope;70 other method ASTs and the entire132036-byte earlier prefix remain exact. No schema/product/guard/permission or runtime change. This source correction is not behavioral RED or a passing SQL test.
- **Undo path:** Additive reviewed revert only; preserve original committed538f source and conditional review. Independent cure re-review and actual owned runtime remain necessary. All specific holds and uncompleted B/C obligations persist.
''')
name = 'packages/spine/tests/test_governed_handoff.py'
old = (w/name).read_bytes()
assert len(old) == 178964 and hashlib.sha256(old).hexdigest() == '1ab9925357a5fa00d80bccb5fd1a2c58ef07d849a21eab07e85446d4b065993c'
before = """        self.assertEqual(response.json()['eligibility'],'source_incompatible')
        self.assertEqual(counts(),baseline)
"""
after = """        self.assertEqual(response.json()['overlay'],'engaged')
        self.assertEqual(response.json()['eligibility'],'no_compatible_predecessor')
        self.assertEqual(counts(),baseline)
        # Engaged public reads intentionally stop before source classification.
        # Exercise the deliberately wrong relationship at both actual lower-level
        # readers without rendering, deleting history or weakening that gate.
        from packages.spine.triage.handoff import _source_read
        with self.conn.transaction(), self.conn.cursor() as cur:
            self._app()
            self.assertEqual(_source_read(cur, db_util.TENANT, other_card), ('source_incompatible', None))
            classified = cur.execute('SELECT spine.eh_predecessor(%s,%s)', (db_util.TENANT, other_card)).fetchone()[0]
            self.assertEqual(classified['status'], 'source_incompatible')
            self.assertIsNone(classified['predecessor'])
        self.assertEqual(counts(),baseline)
"""
assert old.count(before.encode()) == 1
new = old.replace(before.encode(), after.encode())
def methods(b):
    return {(cls.name, node.name): ast.dump(node, include_attributes=False) for cls in ast.parse(b).body if isinstance(cls, ast.ClassDef) for node in cls.body if isinstance(node, ast.FunctionDef) and node.name.startswith('test_')}
a, b = methods(old), methods(new)
changed = [k for k in a if a[k] != b[k]]
assert changed == [('GovernedHandoffCutBRemaining','test_awaiting_fold_then_actual_source_and_ambiguous_wrong_link_refusals')]
assert len(a) == len(b) == 71 and old[:132036] == new[:132036]
compile(ast.parse(new), name, 'exec')
(w/name).write_bytes(new)
subprocess.run(['git','-C',str(w),'diff','--check'],check=True,capture_output=True)
patch = s/'rw1-witness-cure.patch'
patch.write_bytes(subprocess.check_output(['git','-C',str(w),'diff','--',name]))
subprocess.run(['git','-C',str(w),'add','--',name],check=True,capture_output=True)
msg = s/'rw1-witness-cure.commit'
msg.write_text('test: separate public eligibility from wrong-link source checks\n\nPreserve the engaged public gate and exercise both actual lower-level readers against the deliberately mismatched report link. No product change or runtime claim.\n\nWork manifest: '+name+' (one fixture subcase; 70 other method ASTs unchanged).\n\nLanding-Basis: founder '+datetime.now(timezone.utc).date().isoformat()+' · PR95 local source witness correction\nCodex-Session: codex://threads/01a0e4cf-a8dd-7192-a269-3dc3f201f094\nCo-Authored-By: Codex <[an address-shaped token the person-data guard refuses, redacted]>\n')
subprocess.run(['git','-C',str(w),'-c','user.name=Codex','-c','user.email=[an address-shaped token the person-data guard refuses, redacted]','commit','--author=Codex <[an address-shaped token the person-data guard refuses, redacted]>','-F',str(msg)],check=True,capture_output=True)
assert not git('status','--porcelain')
result = {'at':datetime.now(timezone.utc).isoformat(),'head':git('rev-parse','HEAD'),'tree':git('rev-parse','HEAD^{tree}'),'file':identity(w/name),'patch':identity(patch),'unchanged_method_ASTs':70,'tests_executed':0,'clean':True}
p = s/'rw1-witness-cure-result.json'; p.write_text(json.dumps(result,indent=2)+'\n')
for artifact in [p, patch, Path(__file__)]: copy(artifact)
with (c/'exchange/DOCKET-2026-09-26.md').open('a') as f:
    f.write('- '+result['at']+' — **Whole remaining-witness review preserved and PR95 source cure committed.** Conditional RW-1 report15790/a0f4fb01 and all manifest identities verified. W2'+result['head']+'/tree'+result['tree']+' retains71 methods/70 unchanged ASTs and132036-byte prefix. Public engaged control and actual Python/SQL wrong-link predicates now have separate assertions. Zero runtime; independent cure re-review next. PR94 maker dispatch previously occurred and is confirmed running at resume; original dispatch time not re-created. No new child/resource/product/authority or external act.\n')
print(json.dumps(result,indent=2))
