*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import subprocess,hashlib,json,sys,re
sys.dont_write_bytecode=True
E=Path(__file__).parent;S=E.parents[1];W=Path('~/.codex/worktrees/platform-landing/Libration AI Platform');B='0ae8471493caf1601b450aa4cb9a6fc67549a374'
def git(*a):return subprocess.check_output(['git','-C',str(W),*a])
sha=lambda b:hashlib.sha256(b).hexdigest()
H=git('rev-parse','HEAD').decode().strip();assert git('status','--porcelain')==b''
freeze={'head':H,'tree':git('rev-parse','HEAD^{tree}').decode().strip(),'base':B,'branch':git('branch','--show-current').decode().strip(),'status_porcelain':'','commit':git('show','-s','--format=fuller','HEAD').decode(),'numstat':git('diff','--numstat',B,H).decode()};(E/'freeze.json').write_text(json.dumps(freeze,indent=2)+'\n')
for n in ('focused','python312','archmap','diff-check','all-five'):assert (E/(n+'.log')).read_text().endswith('exit=0\n')
raw=S/'reviewed-r8-stage1-replay';prior=json.loads((E/'original-failed-replay-file-identities.json').read_text());assert prior=={p.relative_to(raw).as_posix():{'bytes':len(p.read_bytes()),'sha256':sha(p.read_bytes())} for p in raw.rglob('*') if p.is_file()}
sys.path.insert(0,str(W));from packages.spine.tests import stranger_capture as capture
recognized=[]
for p in sorted((raw/'capture').glob('event-*.json')):
 v=json.loads(p.read_bytes())
 if v['kind']=='original-cli':
  d=v['data'];recognized.append(capture.verifier_verdict(d['stdout'],d['returncode'],d['expected_returncode']))
for name,code in [('published-honest-ess',0),('published-planted',1)]:capture.verifier_verdict((E/name/'stdout.txt').read_text(),code,code)
(E/'frozen-output-revalidation.json').write_text(json.dumps({'head':H,'helper_sha256':sha((W/'packages/spine/tests/stranger_capture.py').read_bytes()),'original_stdout_controls_recognized':len(recognized),'two_new_published_outputs_recognized':True,'original_83_files_unchanged':True,'scope':'output parsing only; not replay completeness or new cryptographic process execution'},indent=2)+'\n')
pr=Path('~/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/PRESUMED_RULINGS.md').read_text();part=pr[pr.index('## PR-51 —'):];part=part.split('\n## PR-',1)[0];(E/'PR51-readback.md').write_text(part)
(E/'register-revert-DRAFT.md').write_text(f'''# PR51 register/revert draft — NOT ADMITTED\n\nCandidate {H}, base {B}. T2 Stage1 verifier explanation compatibility. Trigger: actual first replay retained ten responses/fourteen controls and six ordinary passes but falsely refused explanation-prefixed output. Scope: helper, additive instrument tests, helper hash only. New parser accepts one correctly shaped anchored verdict matching the exact expected return code; missing/contradictory/malformed/duplicate/UNUSABLE conclusions refuse. Raw evidence unchanged.\n\nMaker checks: synthetic red then42 focused tests, Python3.12's34 instrument tests, two new published-verifier calls using retained fictional public bytes, source conservation, map/allfive. Ordinary reviewer: PENDING. Independent root bypass: PENDING. Fresh integrated full oracle and actual replay: PENDING. No source signature transferred; no ceremony completion, resource-closure or ledger admission.\n\nUndo proposal: additive git revert {H}; original source and failed attempt remain. This would restore the known false refusal. No revert executed. Parent owns actual register/revert/digest and admission under the recorded instrument procedure.\n''')
files={p.relative_to(E).as_posix():{'bytes':len(p.read_bytes()),'sha256':sha(p.read_bytes())} for p in sorted(E.rglob('*')) if p.is_file() and p.name!='artifact-manifest.json'}
mp=E/'artifact-manifest.json';mp.write_text(json.dumps({'source':H,'files':files},indent=2)+'\n')
focused=re.search(r'Ran 42 tests in [^\n]+',(E/'focused.log').read_text()).group();py312=re.search(r'Ran 34 tests in [^\n]+',(E/'python312.log').read_text()).group();helper=sha((W/'packages/spine/tests/stranger_capture.py').read_bytes())
report=f'''# PR51 explanation-verdict cure — maker4651

T2 instrument work near proof truth. Read recorded PR51 before edits. Frozen candidate **`{H}`**, tree `{freeze['tree']}`, base `{B}`, on `codex/stranger-explain-verdict-cure-4651`. Clean W2 is released. Explicit Codex author and committer, additive commit only; old branches/refusals retained. No self-SAFE or signature transfer. Ordinary review, separate root bypass, register/revert/digest, fresh full integration gate and actual Stage1 replay remain pending.

## Actual failure and source reason

The parent-provided actual first replay remains **failed**, with evidence_complete=false and error `Refused: original CLI outcome does not match control`. Its ordinary six methods ran107.685sOK; that is not artifact completion. I independently read the original result and14 original CLI records, verified all79 partial artifact digests, and indexed all83 original files. The entire83-file identity inventory was compared again after this unit and is unchanged. No event/report was edited or rehashed. Parent's reported five-container/five-volume closure is historical parent evidence; I acquired no DB resource and make no new Docker closure claim.

The unchanged published verifier documents `--explain` as per-layer transcript before the verdict and emits it that way: `verify_libration_export.py:125,374–378,651–656`. Its returned verdict can itself have anchored/unverified detail lines after its first line (`:520–597`). The old capture checked stdout.startswith at completion and repeated it in retained validation. Actual honest-ess.json returns0 with explanatory lines before GREEN; planted.json returns1 with explanatory lines before RED[timestamp]. Their existing argv, mode, assertions and expected codes are correct and remain untouched.

## Cure and grammar boundary

One20-line `verifier_verdict` helper recognizes exactly one line beginning with the published conclusion vocabulary and checks exact return code0/1 against the expected control. Candidate lines are detected case-insensitively after left-space inspection so indented or lowercased counterfeit conclusions cannot be silently ignored; acceptance uses the exact uppercase anchored grammar with a nonempty body. GREEN uses `GREEN: ...`; RED requires one of the bound verifier's six layers: canonical, chain, truncation, merkle, timestamp or coverage. UNUSABLE is never success or an expected negative-control substitute. Missing, duplicated, opposite, malformed, invented-layer and conflicting conclusions refuse. An embedded diagnostic mention is not a verdict. Explanation and per-artifact detail lines remain raw and unchanged.

Both original-control completion and final retained export validation call that helper. Additional original verification uses it too; `head pinned and reached` must occur on its GREEN conclusion rather than being borrowed from a diagnostic elsewhere in stdout. The helper validates conclusion framing and expected status; it does not infer cryptographic truth from English or reimplement every variable message body. Exact source/run/artifact/CA/head/mode/argv and verifier identity checks remain their existing independent predicates. All stdout/stderr is retained without normalization.

Source scope is exactly3 paths,126 additions/9 deletions: `packages/spine/tests/stranger_capture.py`, `packages/spine/tests/test_stranger.py`, `tools/stranger_sources.json`. Only the capture helper binding changed, to SHA256 `{helper}`. All other13 bound files are byte-identical to0ae, including five stories, LivingLoop, driver and published verifier. Removing the strictly additive test block restores the entire original test file byte for byte; every old method/decorator/body AST also compares equal. No existing assertion, request, pin, mode, timeout or CLI argument changed. No docs/map change was needed; unchanged archmap regeneration matches.

## Red-first and final measurements

Before helper or contract edits, four new synthetic test methods ran against unchanged production bytes: **4 tests in2.201s; FAILED(failures=26, errors=2), exit1**. The two errors are the intended lawful explanation-positive cases at completion and final validation, refused by the old prefix checks. The failing subtests expose bad conclusions or borrowed diagnostic head text that old checks admitted; some completion negatives deliberately fail immediately if additional verification is reached. Full output and the exact red test-source snapshot are preserved. A later additive lowercase-conflict variant strengthens malformed-conclusion coverage; the red snapshot remains the exact earlier input. Root separately supplied its independent old-source24-case baseline; I read the full observations. It had8/24 desired outcomes and remains independent historical evidence; I did not run or edit that probe.

Final **{focused}**, OK, exit0:34 synthetic instrument cases, whole unchanged six-test SuiteIntegrity and exact two-test static CensusDetectionTest. Python3.12: **{py312}**, OK, exit0. Four new tests cover lawful explained controls at both boundaries, rehashed negative semantic variants after integrity checks, unchanged raw stdout, and additional-verifier contradiction/head-claim controls. Whole tenancy, real story selectors and the platform oracle were not run by this unit. Exact argv/environment classifications are retained; no worker variable was set for source/synthetic checks.

The brief also allowed bounded separate-process published-verifier checks over retained fictional public material. I made exactly two new calls, copying the original J5 control input, public CA and137-byte ESS shim byte-identically to new scratch paths and invoking the unchanged published verifier with --explain and the retained head. Honest-ess produced exit0/GREEN with the pinned-head sentence; planted produced exit1/RED[timestamp]. Each had a30-second bound; neither call generated a TSA, installed a dependency or touched Docker/DB/network. These are new observations at new paths, not rewrites of the failed original replay. Full argv, limited environment, stdout/stderr and public-input digests are retained. The final frozen helper recognizes all14 original recorded stdout/status pairs and both new output files; that parsing check does not complete the old failed replay.

Source conservation, whitespace, map and final all-five checks pass. All-five uses exact0ae through this single commit,3 paths. Source snapshots, full diff and numeric scope are retained. No real replay success, M5 ceremony completion, universal cleanup, independent SAFE, ledger promotion or admission is claimed. The active runtime lease was never acquired. No DB/Docker/TSA/fulloracle/install/actualstoryreplay/provider/external-git action occurred.

## Handback and reversal

The scratch `register-revert-DRAFT.md` is explicitly unadmitted and names pending doors and runtime stages. An additive revert of `{H}` restores the known prefix false refusal; none was executed. Parent owns the actual admission/register/digest. The prior failed attempt and all historical accounts remain intact. Explicit stop: W2 released clean, await parent and separate checkers; no background work armed.

Artifact root: `{E}`. Verified manifest `artifact-manifest.json`: {len(mp.read_bytes())} bytes, SHA256 `{sha(mp.read_bytes())}`, {len(files)} indexed files. Load-bearing companions (full raw outputs separate; SHA256):

'''
for n in ('synthetic-red.log','red-test-source.py','focused.log','python312.log','retained-material-check.log','retained-material-results.json','original-failed-replay-file-identities.json','frozen-output-revalidation.json','source-audit.json','final.diff','numstat.txt','all-five.log','archmap.log','freeze.json','register-revert-DRAFT.md'):
 b=(E/n).read_bytes();report+=f'- `{n}` — {len(b)} bytes, `{sha(b)}`.\n'
p=S/'makers/stranger-explain-verdict-CURE-4651.md';p.write_text(report)
for n,r in files.items():b=(E/n).read_bytes();assert len(b)==r['bytes'] and sha(b)==r['sha256']
print(json.dumps({'head':H,'report':str(p),'bytes':len(p.read_bytes()),'sha256':sha(p.read_bytes()),'manifest_bytes':len(mp.read_bytes()),'manifest_sha256':sha(mp.read_bytes()),'artifacts':len(files)},indent=2))
