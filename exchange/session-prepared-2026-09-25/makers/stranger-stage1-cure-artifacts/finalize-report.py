*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,json,hashlib
E=Path(__file__).parent;S=E.parents[1];W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');B='3a1c4021734d4eb02f7c47e78657bf5be7237631';H='cc50e961636cac641338655e141c9eab8302ec02'
def git(*args):return subprocess.check_output(['git','-C',str(W),*args])
def sha(b):return hashlib.sha256(b).hexdigest()
assert git('rev-parse','HEAD').decode().strip()==H;assert git('status','--porcelain')==b''
freeze={'head':H,'tree':git('rev-parse','HEAD^{tree}').decode().strip(),'branch':git('branch','--show-current').decode().strip(),'base':B,'status_porcelain':'','commits':git('log','--format=fuller',B+'..HEAD').decode(),'numstat':git('diff','--numstat',B,H).decode(),'changed_paths':git('diff','--name-only',B,H).decode().splitlines()}
(E/'freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
controls=json.loads((E/'final-maker-phase-controls/observations.json').read_text());assert [r['outcome'] for r in controls['cases']]==['ACCEPTED']+['REFUSED']*9
assert max(len(r['error'] or '') for r in controls['cases'])<10000
(E/'final-maker-phase-command.json').write_text(json.dumps({'argv':['python3',str(S/'doors/stranger-stage1-phase-bypass.py'),'--repo',str(W),'--head',H,'--output',str(E/'final-maker-phase-controls')],'environment_override':{'PYTHONDONTWRITEBYTECODE':'1'},'classification':'Synthetic NamedCase cases with fake connection/verifier results; no real selectors, database, TSA or network. Parent-authored script executed by maker: NOT independent re-review.','exit':0,'maximum_error_characters':max(len(r['error'] or '') for r in controls['cases'])},indent=2)+'\n')
files={}
for p in sorted(E.rglob('*')):
 if p.is_file() and p.name!='artifact-manifest.json':
  b=p.read_bytes();files[p.relative_to(E).as_posix()]={'bytes':len(b),'sha256':sha(b)}
manifest={'source':H,'files':files,'note':'Includes immutable intermediate amplification raw data retained in scratch. Original 59-file manifest is unchanged; its historical byte copy is included.'}
mp=E/'artifact-manifest.json';mp.write_text(json.dumps(manifest,indent=2)+'\n')
report=S/'makers/stranger-stage1-MAKER-4651.md';prefix=report.read_bytes();history=(E/'history/original-maker-52813.md').read_bytes();assert prefix==history and len(prefix)==52813 and sha(prefix)=='283cd0c22288aad7366ff0e97013f876d2a458f38b83dc0127100ad55dc01763'
assert sha((S/'makers/stranger-stage1-artifacts/artifact-manifest.json').read_bytes())=='1d43fb74d9dd482f67d2d6415cb7693bb20e52a2d0c263668fbeeec974c09455'
add=f'''

## PR43 additive cure — frozen 2026-09-28, maker4651

This is a T2 correction near evidence truth, prepared for independent re-review, not a self-SAFE or a landing. Original candidate `{B}` remains **REFUSED** by parent bypass and ordinary4645. The preceding 52,813 bytes are unchanged (SHA256 `283cd0c22288aad7366ff0e97013f876d2a458f38b83dc0127100ad55dc01763`), including its original claims, approval history and tenancy-command scope error. The original 59-file manifest is unchanged; exact copies of both are in this cure's `history/`. Earlier frozen/source claims in the prefix describe the original candidate only.

Final source is `{H}` (tree `{freeze['tree']}`), clean on `codex/stranger-replay-stage1` in W2. The two additive commits are `0f714acfc320f50d2660b77162d66d196e4d62cf` (lifecycle/phase cure) and `{H}` (measured diagnostic amplification correction). Neither original commit nor intermediate commit was amended. Each carries explicit Codex authorship and a PR43 unattended landing-basis declaration with independent rechecks/full gate pending. The exact git metadata is `freeze.json` below. W2 is released after this handback; no source process remains.

### Finding, red, and boundary

I read the complete parent BYPASS-HAND account/script, all five retained event sets and blobs, the complete 27,667-byte ordinary4645 report (SHA256 `86a296315230018dc3532b567a8d8bd8cd3c17d138ccdcfa6f7feb50ad899ae9`), and the later parent `stranger-stage1-phase-bypass.py` plus its ten-case original-source observations. Parent's later lawful positive emits capture inside matching active tests. Its source-3a red accepted the ordinary control and eight invalid variants: early run stop, success before start, capture before run, capture under another active story, each of three contradictory summary fields, and an unknown event. Missing success refused. Those independent original REFUSED findings remain historical evidence, not replaced by this maker result.

My original baseline also reproduced four accepted/one refused variants, preserving the fact that their old positive prepopulated 38 original records before `startTestRun`; it was not proof of lawful phase association. New regression execution against unchanged original helper/driver produced actual red: three selected tests, eight failing subtests plus one error. That last error was `AttributeError` on a synthetic object's absent connection when capture before an active test reached the connection; it was not another measured false acceptance. Full output is `regression-red.log`, with preparation script and exact regression source retained. These findings concern retained semantic validation and a synthetic positive. They do not demonstrate that the stock real fixtures emitted the impossible ordering.

### Narrow correction

One `ReplayLifecycle` now checks setup provenance, one run start, exact ordered unique tests, matching start/subtest/success/stop, one run stop, no unknown or post-run callbacks, and a structured ordinary summary agreeing with the stream. All negative/skip/expected-failure/unexpected-success/subtest/fixture callbacks remain incomplete. Public unittest callbacks still call their normal superclass exactly once. Observation latches errors instead of throwing into unittest control flow. A prior test failure does not prevent a later matching active test from executing; a dedicated witness records two executed tests, one failure, zero errors and the later success while keeping completion false.

Original-response, cli-start and original-cli records require the currently active matching story before its outcome. Metadata provenance is setup-only. Additional verification records require a successfully finished suite. The producer's active check and retained parent validation use that same lifecycle implementation; arbitrary human output is not parsed as authority. Existing export count, source/CA/head/mode and exact-byte audits remain. The synthetic positive now captures each story inside its matching normal test; the old head-refusal controls retain their specific assertions and cannot pass merely on a phase error. Rehashed semantic controls pass byte integrity before checking refusal, including duplicate run/test/success/stop callbacks, each contradictory summary field, unknown and post-run callbacks, early completion/late provenance, and capture before run/after success/after stop/in another story.

Only five paths changed relative to3a: `packages/spine/tests/stranger_capture.py`, `packages/spine/tests/test_stranger.py`, `tools/stranger.py`, `tools/stranger_sources.json`, and `tools/STRANGER_STAGE1.md` (344 additions, 77 deletions). All six prior fixture/plumbing files are byte-identical to3a; reversing their original plumbing still restores their complete ac bytes and conserves assertion, subprocess, HTTP-call and test-name ASTs. Exactly two of the14 contract hashes changed: capture helper and driver. No guard, sealed file, actual admissions/register/revert/digest, source selector or fixture assertion was changed. The later combined R6 binding is explicitly not established: R6 changes journey3 and LivingLoop; that adaptation still requires its separately recorded review before a real replay.

### Intermediate measured diagnostic correction

The first cure commit gave the expected one accepted/nine refused result when I ran the parent's lawful-phase synthetic script, but repeatedly calling completion validation on an already-invalid lifecycle appended the full prior joined error each time. This amplified error text, up to9,961,479 characters for a case. Full raw stdout is retained at `maker-phase-controls.log`:28,050,550 bytes SHA256 `75b3e848422b7fc94c4a5c13034c3bbeecc6a8ffb16365879b4e0835bf755b2c`; its observations JSON is28,050,903 bytes SHA256 `b6f3c14f799fa7f849b6fd44d898fba9e2750f94223d12a3ea63b4e0d7e20fca`. `diagnostic-failure-account.json` preserves the exact command/environment, source, an exact bounded512-character excerpt and both hashes; `diagnostic-amplification-summary.json` retains per-case lengths/outcomes. These repeated strings are scratch working output; the unique events/outcomes remain preserved, but copying redundant amplification into campaign evidence adds no evidentiary detail. Root authorized the additive same-scope correction. Completion now latches a constant error on an already-invalid lifecycle, and regressions assert bounded diagnostics. The intermediate source and its passing semantic checks remain preserved under intermediate artifact names.

### Final measured checks and remaining doors

Final focused command ran30 instrument tests, the whole unchanged six-test suite-integrity module and exact two-test static `CensusDetectionTest`: **38 tests in29.756s, OK, exit0**. Python3.12 independently ran the30 synthetic tests in3.052s, OK, exit0. Source preservation, archmap check and diff whitespace check all exited0. The final all-five check used base3a and head `{H}`, saw both additive commits/five paths, and passed all five. These are source/synthetic checks, not the full platform oracle. Exact argv/environment classifications and raw outputs are in the companion logs. Whole tenancy was not run in this cure; neither SPINE_TEST_WORKER nor SPINE_WORKER was set in these classified source-only launches, as recorded, and this makes no database isolation claim.

My final execution of the parent-authored lawful-phase synthetic script accepted its ordinary control and refused all nine negative cases, with maximum error length {max(len(r['error'] or '') for r in controls['cases'])} characters. The complete new event/blob/result sets and observations live under `final-maker-phase-controls/`, with a raw log and exact command record. This is maker execution of a parent-authored script, **not** the independent parent recheck; ordinary4645 and a distinct parent bypass still must judge this exact frozen source. No real six-story run, DB/Docker/TSA, fresh clone, installation, full oracle or external action occurred during this cure. `ceremony_complete=False` and `resource_cleanup=unmeasured` remain required. Stage2 environment/acquisition/resource-closure work and the later measured replay remain owed under separate leases. The original scope-error account remains unchanged, including uncertainty about the ignored earlier removal return; this cure does not recast that history as no impact.

If this prepared cure is refused, an additive revert of the newest cure commit followed by0f714acf restores original3a; no revert was executed. No merge, promotion or admission was performed. This handback is the explicit stop for this bounded maker unit, awaiting independent rechecks and parent scheduling.

### Companion identity

Artifact root: `{E}`. Manifest: `artifact-manifest.json`, {len(mp.read_bytes())} bytes, SHA256 `{sha(mp.read_bytes())}`, indexing {len(files)} files. It includes both intermediate and final retained variants, source snapshots/diff, historical copies, raw checks and scripts. The original59-file index was not rewritten. Load-bearing small companions follow (hashes are SHA256; full raw logs remain separate):

'''
for n in ('baseline.log','regression-red.log','source-boundaries.json','focused.log','python312.log','source-preservation.log','archmap.log','all-five.log','diagnostic-failure-account.json','diagnostic-amplification-summary.json','final-maker-phase-controls/observations.json','final-maker-phase-command.json','freeze.json','cure.diff'):
 b=(E/n).read_bytes();add+=f'- `{n}` — {len(b)} bytes, `{sha(b)}`.\n'
with report.open('ab') as f:f.write(add.encode())
assert report.read_bytes()[:52813]==history
b=report.read_bytes();print(json.dumps({'head':H,'report':str(report),'report_bytes':len(b),'report_sha256':sha(b),'append_bytes':len(add.encode()),'manifest':str(mp),'manifest_bytes':len(mp.read_bytes()),'manifest_sha256':sha(mp.read_bytes()),'artifact_files':len(files)},indent=2))
