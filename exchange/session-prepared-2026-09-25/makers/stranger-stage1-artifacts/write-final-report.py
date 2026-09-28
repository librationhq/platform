*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

from pathlib import Path
import json,hashlib
S=Path('/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad');E=S/'makers/stranger-stage1-artifacts';P=S/'makers/stranger-stage1-MAKER-4651.md'
freeze=json.loads((E/'git-freeze.json').read_text());head=freeze[0]['stdout'].strip();first=freeze[1]['stdout'].strip();base='ac26388c7d8173a6d0942dbbfb351a58ace913b3'
manifest=[]
for p in sorted(E.rglob('*')):
 if p.is_file() and p.name!='artifact-manifest.json':
  b=p.read_bytes();manifest.append({'path':str(p.relative_to(E)),'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
(E/'artifact-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
t=f'''

## Final Stage 1 handback — source frozen, independent review pending

This section is the current handback. Earlier block and interim reports remain history, followed by their explicit corrections. The renewed identical source-write approval succeeded; Stage 1 is now implemented and committed. I do not provide a SAFE verdict over my own implementation. An independent ordinary checker and a distinct bypass checker must judge it. No actual six-selector replay or complete M5 ceremony has been executed.

Exact source range: `{base}` → `{head}` on `codex/stranger-replay-stage1` in W2. Two local source commits, read from Git:

1. `{first}` — initial synthetic expectations committed after the absent-instrument baseline.
2. `{head}` — driver, capture helper, disclosed fixture plumbing, completed synthetic witnesses, source contract, usage/limits documentation and generated map.

Both commits carry explicit Codex author/committer identity and one parsed prepared/unattended Landing-Basis trailer, with independent review/full gate still pending. No push, remote operation, PR creation, merge, register edit, ledger delta, E* admission, sealed-source edit or canon rewrite occurred. The generated architecture map update is the expressly permitted derived inventory change. Final Git porcelain is empty. The older 67b51cf branch and all earlier refusals are preserved.

### What is implemented

`tools/stranger.py` provides the internal development replay command and its child. The normal unittest loader loads exactly the five existing story methods plus `CapabilityLedger.test_the_LEDGER_tells_the_truth`; the required IDs are enumerated in the helper and contract. The suite owns class/module setup, teardown and cleanup. No direct method calls, new LivingLoop subclass, discovery hook, result forwarding facade, collection change or global monkeypatch is used. Synthetic fixtures are separate temporary modules loaded by the standard loader; the guard sources are unchanged.

A normal TextTestResult subclass calls every overridden public superclass callback once and records the event. The required selection must be exact, unique and ordered. Success is finalized after the complete runner returns; class/module cleanup errors, runtime/decorator/class skips, expected failures, unexpected successes, failed/skipped subtests and incomplete start/stop/success sequences cannot fill a required success. Fixture errors need no fragile private ErrorHolder attribution: any such error prevents completion. The child's complete output is checked again by its parent, including retained source identity, event sequence, named outcomes, hashes and export bindings. Exit zero alone, malformed/missing/wrong-run report or incomplete output is insufficient.

`stranger_capture.py` is stdlib fixture support. Only the dedicated child's explicit context activates it; no environment variable silently enables oracle capture. Disabled calls return without inspecting their inputs, reading a DB or filesystem, making requests, launching subprocesses, creating directories or changing environment. The helper import itself only defines constants/classes/functions. The six changed fixtures call it explicitly, using `self.id()` so borrowed LivingLoop helpers bind to the actual story. Calls outside the five stable story IDs refuse when enabled.

For each original response, capture-only DB head reads bracket the unchanged request, and the retained response must reach the independently read head. The original bytes are retained before `.json()` or tampering. Original subprocess inputs and argv are retained BEFORE invocation, then matched to completion input/argv/public CA/source identity and the returned status/stdout/stderr. A timeout can leave a start/input artifact and normal error result but cannot complete the fourteen-call contract. No original verifier argv, timeout or expected behavior changed. The two intentionally unpinned negatives remain unpinned and negative-only.

The finite contract requires ten successful original responses and fourteen original CLI completions: six expected positive results, eight expected refusals, twelve head-pinned and two unpinned. These are required coverage counts, not observed real-journey results in this task. Existing successful verification may be reused only when exact bytes, CA, head, source/verifier identity and ordinary mode match. Otherwise the retained raw secondary originals receive explicit additional pinned separate-process checks, at most five under this source census. Additional refusal/unusable output cannot be read as a successful original verification. The synthetic suite exercises five needed extras with a harmless fake result function, never the published verifier's real cryptographic path.

Public CA bytes, head source, observation time, verifier and interpreter/binary identities, original/transformed inputs, actual argv and text outputs are retained. J5's original control head remains derived from its earlier DB-pinned verified tail; extra capture head reads are labelled extra. ESS controls retain shim source and are explicitly emulation. No private key, cookie, whole TSA tree or full environment is copied. Local test authority remains fictional and time-limited; the public CA bytes permit inspection of its certificate validity, but a later replay after expiry is not promised to produce the same current-time verification outcome.

`tools/stranger_sources.json` binds fourteen specific test/support/verifier/instrument files and the six named IDs. It is reviewed source, not independent trust or a complete product-tree provenance claim. All source-contract bytes must still match at child entry and completion. The manifest intentionally does not pretend to acquire or authenticate the entire product tree; Stage 2 fresh acquisition and fuller provenance remain owed. The contract itself must be reviewed when source changes, not silently regenerated by the runtime to excuse drift.

The supervisor creates a fresh output directory/run identity, retains stdout/stderr and incomplete evidence, and owns only the child process group it starts. A timeout kills/reaps that group, not a generic host process-name set. It cannot prove Docker/volume closure or discover every escaped descendant. `resource_cleanup` always remains `unmeasured`; `ceremony_complete` always remains false. A successful `evidence_complete` is only the bounded Stage 1 result/artifact claim. The external parent must reserve the actual `SPINE_TEST_WORKER` and execution window before a real replay. Stage 1 makes no reservation itself, and none was granted for an actual replay here.

### Scope actually changed

The following table is generated directly from Git numstat over the exact base-to-head range; it is not counted from patch marker lines.

| Path | Added | Deleted |
|---|---:|---:|
'''
adds=dels=0
for line in freeze[4]['stdout'].splitlines():
 a,d,path=line.split('\t',2);adds+=int(a);dels+=int(d);t+=f'| {path} | {a} | {d} |\n'
t+=f'\nTotal: {len(freeze[4]["stdout"].splitlines())} paths, +{adds}/−{dels}. The complete source patch is `source-diff.patch`; final file bytes/digests are in `final-source-manifest.json`, and exact frozen bytes are copied under `source-snapshot/`. Earlier draft files/scripts in the artifact directory are working history, not the final source.\n'
t+='''

### Mechanical fixture-preservation evidence

`compare-source.py` removes the disclosed exact insertion/replacement pairs in reverse order and requires every one of the six entire fixture files to equal its ac26388 original bytes. It separately compares source-ordered ASTs of every existing assertion call, subprocess.run call (including argv and keyword timeouts), HTTP-client call and test method name. Both checks pass at the frozen source. `plumbing-edits.json` retains all pairs; `frozen-source-comparison.json` retains exact counts and hashes. This is a mechanical maker claim for the independent reader to reproduce, not a substitute for that review or real capture-disabled runtime parity.

The first version of this comparison used ast.walk's breadth-first order for its call list. Introducing a local response variable changed that traversal order and produced a false mismatch on J1, despite full reverse-byte restoration already passing. The script was corrected to compare lexical source order by lineno/col_offset, not to remove any assertion/call from comparison. This exploratory failure and its cause are disclosed; the final script/output is retained. No original fixture assertion, HTTP request, verifier call, timeout or test ID was weakened to make the check pass.

The generated architecture map changed only its test-support inventory: two new Python files, one of which matches the test glob. Regeneration is byte-equal and whitespace diff checking passes. No manual map doctrine or product architecture change was introduced.

### Verification: exact limits and raw outputs

Initial baseline: the test file existed after approval, but `tools.stranger` did not; import failed. That is absence of the new instrument, not a red platform capability. The initial eight expectations were then committed. Further synthetic cases were added as implementation developed; I do not claim that all final 26 cases were individually executed red before implementation. One intermediate synthetic run exposed incorrect ESS argv ordering in the synthetic fixture generator. I corrected that generator to the existing story's actual `--openssl … --explain --head …` order, preserving all result assertions. Later full synthetic runs passed.

At the frozen source:

- Default Python: 34 focused tests in 29.021s, exit zero — 26 synthetic instrument cases, six unchanged whole suite-integrity cases and two unchanged static tenancy CensusDetectionTest cases.
- Explicit `/opt/homebrew/bin/python3.12`: the same 26 synthetic cases in 0.772s, exit zero. This does not establish the full platform's Python 3.12 dependency/runtime readiness.
- Unchanged architecture generator: `ARCHITECTURE_MAP.md is byte-equal to regeneration`; diff whitespace check exit zero.
- Full reverse fixture-byte comparison and separate existing-call/test AST comparison: exit zero.
- All-five landing checker over the two-commit range: exit zero, all five checks clean. This checks source boundaries/trailers/etc.; it is not the full oracle or an independent ordinary/bypass verdict.

The earlier failed aggregate tenancy attempt is not replaced or reclassified by these later passes. Its complete raw output and exact uncertainty appear below and in the incident companions. No Docker access was retried, escalated or inspected afterward. No actual six-selector replay, real TSA or verifier ceremony, fresh clone, dependency install, web build or full oracle was run. The parent remains owner of the reserved runtime and its resource observations.

The whole final synthetic test inventory is retained in `synthetic-test-inventory.json`; it covers normal fixture/result semantics, raw versus reserialized input identity, exact trust/head/source/mode reuse, missing/duplicate/corrupt/wrong-run records, original head mismatch, inactive helper, extra verifier failure, child EOF/exit-zero/timeout/partial evidence, actual worker/environment contract, and late cleanup failure. Source classification now explicitly separates the static CensusDetectionTest from the database-owning whole tenancy module.

#### Baseline command and complete output

`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_stranger -v` — exit 1:

```
'''+(E/'baseline.log').read_text()+'''```

#### The scope-error aggregate: complete output, exit 1

`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_stranger packages.spine.tests.test_suite_integrity packages.spine.tests.test_tenancy_guard -v`

```
'''+(E/'synthetic-and-guards.log').read_text()+'''```

#### Frozen permitted focused selection: complete output, exit 0

`PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_stranger packages.spine.tests.test_suite_integrity packages.spine.tests.test_tenancy_guard.CensusDetectionTest -v`

```
'''+(E/'frozen-focused.log').read_text()+'''```

#### Frozen Python 3.12 synthetic selection: complete output, exit 0

`PYTHONDONTWRITEBYTECODE=1 /opt/homebrew/bin/python3.12 -m unittest packages.spine.tests.test_stranger -v`

```
'''+(E/'frozen-python312.log').read_text()+'''```

#### All-five command and complete output, exit 0

`PYTHONDONTWRITEBYTECODE=1 python3 evals/check_landing.py --base ac26388c7d8173a6d0942dbbfb351a58ace913b3 --head HEAD`

```
'''+(E/'all-five.log').read_text()+'''```

### Owed work, checker handoff and revert preparation

The independent ordinary reviewer must inspect actual source and retained raw evidence, including the rejected-write/resolution and mistaken runtime-class invocation. My earlier independent review was of the design, not this implementation; it cannot sign the code I then built. A distinct bypass reviewer must judge the instrument conclusions. No new verifier sabotage families, held verifier probes or global test hooks were added by this unit.

Useful ordinary/bypass targets are the exact six-ID and late-fixture result contract, disabled-helper inertness, raw-byte versus control identity, both unpinned negatives, completed-stream reconstruction, source drift, missing CLI starts/completions, wrong pins/mode, duplicate original verification and failed extra checks. Direct synthetic helper/result witnesses do not all depend on the source-contract checker; a bypass review should distinguish semantic failures from merely triggering a source-hash mismatch. The retained source comparisons permit independent confirmation of the six fixture files' only differences.

The register/revert/digest work is prepared only. Proposed register scope is the new named replay/result/artifact instrument and its 26 synthetic witnesses, with the six fixture seams and generated map explicitly disclosed. Actual register entry/admission/digest belongs to the parent after the required independent doors. No actual register file was changed.

Revert scope is BOTH commits, newest first, as one reviewed reversal. Reverting only implementation would leave the initial test-only commit importing an absent instrument. Parent can prepare a reversal of implementation then test-prelude together; no revert command has been executed here. Stage 2 must still implement and validate fresh source acquisition, private dependencies, build/full oracle, cooperative resource reservation and exact closure, source/toolchain provenance, and the 212-row claim transcript. All other 163 named selectors remain unmeasured, all ledger states and AMBER residues remain unchanged, and examination readiness/real-use authorization remain separate.

### Final artifacts and release

`artifact-manifest.json` enumerates all saved artifact files, including raw logs, command/source scripts, exact frozen source copies, both rejection/authorization records, runtime-scope companions, source contract/comparison and Git freeze. It excludes itself to avoid recursion. Its byte/digest binding below is independently computable. The final report is outside that artifact directory; its digest is returned to the parent separately.

'''
m=(E/'artifact-manifest.json').read_bytes();t+=f'Artifact manifest: {len(manifest)} files enumerated, {len(m)} bytes, SHA256 `{hashlib.sha256(m).hexdigest()}`.\n\n'
review=S/'doors/stranger-reproduction-REVIEW-4651.md';b=review.read_bytes();t+=f'The earlier design review now includes the requested append-only SPINE_TEST_WORKER correction: {len(b)} bytes, SHA256 `{hashlib.sha256(b).hexdigest()}`. Its original no-runtime scope applies to that earlier review, not to the later maker scope error.\n\n'
t+=f'Final source HEAD is `{head}`, branch `codex/stranger-replay-stage1`, with empty Git porcelain as recorded in `git-freeze.json`. No synthetic child remains running; those subprocesses were waited/reaped by their tests. I claim no current Docker resource absence because I did not observe it. The parent retains runtime ownership. W2 source is frozen and released for the independent reader; no new work continues in it. Explicit stop: await independent review or a specifically assigned cure. No background work or automation is armed.\n'
with P.open('a') as handle:handle.write(t)
b=P.read_bytes();print('REPORT_BYTES',len(b));print('REPORT_SHA256',hashlib.sha256(b).hexdigest());print('ARTIFACT_MANIFEST',len(m),hashlib.sha256(m).hexdigest());print('DESIGN_REVIEW',len(review.read_bytes()),hashlib.sha256(review.read_bytes()).hexdigest())
