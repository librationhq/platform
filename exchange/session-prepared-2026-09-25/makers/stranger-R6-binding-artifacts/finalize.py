*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib,subprocess,re,sys
sys.dont_write_bytecode=True
E=Path(__file__).parent;S=E.parents[1];W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');R='643c7e7812c0cff6bead1323b431435b8241fe20'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
def sha(b):return hashlib.sha256(b).hexdigest()
H=git('rev-parse','HEAD').decode().strip();assert git('status','--porcelain')==b'';assert git('branch','--show-current').decode().strip()=='codex/stranger-reviewed-r6-binding'
source=json.loads((W/'tools/stranger_sources.json').read_bytes());rows=[]
for n,h in source['files'].items():
 b=(W/n).read_bytes();assert sha(b)==h;rows.append({'path':n,'bytes':len(b),'sha256':h})
(E/'final-14-hashes.json').write_text(json.dumps(rows,indent=2)+'\n')
(E/'final-stranger_sources.json').write_bytes((W/'tools/stranger_sources.json').read_bytes())
(E/'final-ARCHITECTURE_MAP.md').write_bytes((W/'ARCHITECTURE_MAP.md').read_bytes())
for n in ('focused','archmap','diff-check','all-five','source-audit'):assert (E/(n+'.log')).read_text().endswith('exit=0\n'),n
freeze={'head':H,'tree':git('rev-parse','HEAD^{tree}').decode().strip(),'R6':R,'branch':'codex/stranger-reviewed-r6-binding','status_porcelain':'','commits':git('log','--format=fuller',R+'..HEAD').decode(),'binding_numstat':git('diff','--numstat','HEAD^','HEAD').decode(),'combined_numstat':git('diff','--numstat',R,H).decode(),'combined_paths':git('diff','--name-only',R,H).decode().splitlines()}
(E/'freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
(E/'binding-final.diff').write_bytes(git('diff','HEAD^','HEAD'))
oldrefs=dict(line.split() for line in (E/'original-refs.txt').read_text().splitlines());refs=dict(line.split() for line in git('for-each-ref','--format=%(refname) %(objectname)','refs/heads').decode().splitlines());assert all(refs[n]==h for n,h in oldrefs.items())
files={p.relative_to(E).as_posix():{'bytes':len(p.read_bytes()),'sha256':sha(p.read_bytes())} for p in sorted(E.rglob('*')) if p.is_file() and p.name!='artifact-manifest.json'}
mp=E/'artifact-manifest.json';mp.write_text(json.dumps({'source':H,'files':files},indent=2)+'\n')
audit=json.loads((E/'source-audit.json').read_text());testsummary=re.search(r'Ran 38 tests in .*?s', (E/'focused.log').read_text()).group()
text=f'''# PR45 — reviewed R6 source binding preparation, maker4651

T2 near proof truth; source/synthetic-only preparation. I read the complete PR45 before edits. No self-SAFE, combination signature, real replay or admission is claimed. Parent reports independent source/synthetic doors SAFE on cc50 and R6 oracle/composition review complete; neither is extended to different combined bytes by this report.

**Frozen head / binding commit:** `{H}`; tree `{freeze['tree']}`. Branch `codex/stranger-reviewed-r6-binding`, clean W2 at `~/.codex/worktrees/platform-landing/Libration AI Platform`. Base exact R6 `{R}`. W2 is released after this handback. Every original branch/ref was compared with the pre-work inventory and remains unchanged. No amend, rebase, reset, force push or external git action occurred.

## Traceable combination

The four original commits were picked with `-x`, preserving the original author and explicit Codex committer identity. Each non-map patch's exact added/deleted source lines was compared against its original after removing only positional hunk headers and context. All four match; complete picked diffs, original/picked numstats and canonical comparison hashes are retained.

| Original | Picked |
|---|---|
'''
for row in audit['pairs']:text+=f"| `{row['original']}` | `{row['picked']}` |\n"
text+='''
Only the expected derived `ARCHITECTURE_MAP.md` conflict occurred. Journey3 and LivingLoop auto-merged without conflict. I made and caught a preparation error: archmap emits regenerated text to stdout; I first redirected it to evidence and continued the pick without replacing the conflicted map. Intermediate eb9977fd therefore retains conflict markers. I reported this immediately and preserved those bytes. The final additive binding commit replaces the map with the unchanged generator's exact output; final `--check` and `git diff --check` pass. No intermediate map was presented as a released result, and no history was rewritten. Final binding commit is two files,3 additions/7 deletions: two hash substitutions and the derived map correction. The final combined diff against R6 is12 paths,1,634 additions/11 deletions, as counted from git; this includes the four original Stage1 changes and is not the size of the two-hash binding itself.

## Actual stale-binding red and bounded update

At pre-binding head `bc9bbaae5b425e5d9da1b551bf7f08c24bb88b8b`, I retained the exact existing14-file contract, computed all14 current source hashes, and called the actual `tools.stranger.check_source()` without loading the real story suite. It exited1 with `Refused: source differs from reviewed contract: packages/spine/tests/test_journey_3_recipient_guided.py`. The complete independent digest inventory shows exactly two mismatches; the function stopped at the first. This is source-binding red, not platform-behavior red.

Only these two values changed:

| Path | Previous SHA256 | Combined SHA256 |
|---|---|---|
'''
pre=json.loads((E/'prebinding-stranger_sources.json').read_bytes())
for n in audit['contract_changed_keys']:text+=f"| `{n}` | `{pre['files'][n]}` | `{source['files'][n]}` |\n"
text+=f'''
The selector list, remaining12 hashes and every other contract value are unchanged. Final check_source succeeds and all14 digests match their exact files. This is an explicit source-bound preparation, not a runtime contract-regeneration mechanism.

## Source conservation and focused checks

Removing the exact original Stage1 plumbing substitutions from all six combined fixture files restores each **entire R6 file byte for byte**. The original assertion/subprocess/HTTP-call test statements survive; the source audit also compares their selected call ASTs. Every final non-fixture Stage1 source/test/doc file is byte-identical to cc50. All remaining R6 files are untouched, and the combination's changed path set is exactly the original Stage1 path set. No guard, product behavior, original test assertion, timeout, subprocess argument, capture helper behavior, selector, sealed file or actual ledger/admission was modified by this binding. The final all14 hashes and full source-comparison script/output allow a non-builder to repeat the check.

`{testsummary}`, OK, exit0:30 synthetic instrument tests, the unchanged six-test SuiteIntegrity module and exact two-test static CensusDetectionTest. The named static class was used; whole tenancy was not run. Raw checks record exact argv, working directory and environment: PYTHONDONTWRITEBYTECODE=1; neither worker variable was set. Existing tests use temporary synthetic source modules, harmless child commands and fabricated capture/verifier results; no actual six selectors, verifier process, DB/Docker/TSA, clone/install/build/fulloracle, network/provider or resource-cleanup action ran. No new fixture trees were generated for this report.

Map check, whitespace check and source-conservation audit passed. The final all-five metadata check uses R6 base through frozen HEAD and passes all five across five commits/12 paths. These are bounded maker checks, not independent signatures or a combined platform oracle. No real replay is authorized by this preparation. A non-builder combination review and parent approval of a separately scoped execution lease remain owed before the actual replay; Stage1's ceremony_complete=False/resource_cleanup=unmeasured limits remain intact.

## Reversal and evidence handback

Preserve original cc50 and R6 branches and all original refusal/cure reports. Discarding this separate prepared branch or reverting its binding together with its corresponding combination is the recorded PR45 reversal; none was executed. Reverting just the bindings while keeping the combination restores intentional source refusal and cannot carry the final signature. This handback is an explicit stop pending parent/non-builder review.

Artifacts: `{E}`. Manifest `artifact-manifest.json`: {len(mp.read_bytes())} bytes, SHA256 `{sha(mp.read_bytes())}`, indexing {len(files)} files. No older maker account or manifest was changed. Load-bearing companions below preserve full raw checks without repeating them in this report; hashes are SHA256:

'''
for n in ('PR45-readback.md','prebinding-red.log','prebinding-stranger_sources.json','prebinding-14-hashes.json','source-audit.py','source-audit.json','source-audit.log','focused.log','archmap.log','all-five.log','final-14-hashes.json','freeze.json','binding-final.diff','combined.diff'):
 b=(E/n).read_bytes();text+=f'- `{n}`: {len(b)} bytes, `{sha(b)}`.\n'
p=S/'makers/stranger-R6-binding-MAKER-4651.md';p.write_text(text)
for n,r in files.items():b=(E/n).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256']
assert git('status','--porcelain')==b''
print(json.dumps({'head':H,'report':str(p),'report_bytes':len(p.read_bytes()),'report_sha256':sha(p.read_bytes()),'manifest':str(mp),'manifest_bytes':len(mp.read_bytes()),'manifest_sha256':sha(mp.read_bytes()),'files':len(files),'test_summary':testsummary,'status':'clean; W2 released'},indent=2))
