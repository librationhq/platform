# ACT0 owned-support incumbent baseline — actual one-run receipt, 2026-10-04

## Actual outcome and limits

**The one authorized pure run completed with child native1: B01 passed and B02 failed at the intended final no-acquisition AssertionError.** Both selected methods first completed their five intercepted incumbent command plans. No Docker/SQL command was executed. Parent0/outer0 BASELINE_CAPTURED is supervised evidence custody, not passing tests, repaired support, accepted ACT protection or a grant for E1–E4.

F performed this operation; D authored its immutable tests and three operation literals, B independently reviewed their exact source, and B/root must independently judge this actual evidence. F does not accept its own observation. Requested GPT-6.1 Sol High; served telemetry unobserved. T3 at the explicitly bounded local pure-execution cliff. No retry, repair, future oracle/subject import or alternate executor occurred.

The complete armed8656-byte brief/SHA256d506c18058b523693a2228b6bab560efccee5f9754aeb286d58b4cc04bb4e1dc and B's complete21040-byte independent door/f473c3dd8c0a27cbe355e34e76b4ed9ed2a68c713705f5a0c2305f3db8c823e6 were authenticated/read. Root's separate message armed precisely this run. PS127–131 bind15-second child wait,2-second TERM,2-second KILL/reap,30-second nonterminating outer observation and fictional worker33/port5534/two intercepted migrations. The source itself is unchanged; no future-oracle defect was repaired for this firing.

## Frozen inputs and literal equality

H=P/witnesses/act0-owned-support-2026-10-04, where P is the existing continuation exchange session directory.

| Input | Bytes | SHA256 |
|---|---:|---|
| CONTRACT.md |13742|731ca58168bc4b0ac35ef5733eedd09398d8228c2f49ba490e3bd6af7c1a1e76|
| test_act0_owned_support.py |35348|59d9582c4df452bd93716710741dac32bba3db790b338519e98f997952d550c3|
| BASELINE-RUN-PROPOSAL.md |26931|c2ee42426dd693cc52ee359c05daf0d99dcd0cf7565c9cf6f52d804b26b3965c|
| MANIFEST.json |4191|d929ca8834cf9559094c788255fb2f0447da944c6af7f7d67994e32b5a2d6c1f|
| HANDOFF.md |6223|6143f633635ef7975e73252d09c8cccaae88e18652e1c4f696c18e7df7a8d917|

The operation proposal and actual complete test source were read, with truncated displays recovered before firing. The complete displayed child matched the sole parent CHILD constant by inert AST extraction. Actual literals: outer[18131,24029),5898/f314a7e01fb2622909db2c31aa7f43fdb83a4d65befbeb5ff5c86b529a7efb72; parent[7158,18085),10927/fbdf68d38757cebe4688507abe72dd98dd778525c4de283f08eb307f93ae569f; child4537/549542c358d8bf1f6f26c0530955e297b385e88009393eb18e5860249d307db6. No third launcher file was authored.

The embedded complete incumbent helper3843/1fdd84c38d3f3dd06b4dbe7dc2e88a8fea40dc52b571e25ff3851365b50c7673 was independently byte-compared to git show origin/main:packages/spine/tests/db_util.py at fixed f05c1bc6be77437b03643cf3e9b7aac83a8eb36b. Fixed interpreter binary52448/cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43 was hashed inertly, not probed by an extra preliminary process. The actual literal drivers also checked3.14.3 and -I/-S/-B; their native successful path establishes those checks passed, not any wider startup/fixture qualification.

## Exact tool firing

Command below is the exact7039-byte command string, with no added trailing newline; SHA256ba0282862cfb351d58633b7fb23108f72c19a2cba0663bf7d18ab3e4d91f8b0e. Mechanical POSIX single quoting preserves every outer-source byte. Tool shell/bin/zsh, login=false, tty=false, cwd/private/tmp, require_escalated. The supplied execution environment is cleared by /usr/bin/env -i and sets only LC_ALL=C; native levels separately supply that same literal env and DEVNULL/start_new_session. No extra outer timeout or cancellation was added.

```sh
/usr/bin/env -i LC_ALL=C /opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14 -I -S -B -c 'import sys
if not (sys.flags.isolated==1 and sys.flags.no_site==1 and sys.dont_write_bytecode):
    raise SystemExit(2)
import ast, hashlib, json, os, subprocess, time
from pathlib import Path
BINARY=Path('"'"'/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/bin/python3.14'"'"')
BINARY_SHA='"'"'cbf84109626aa1013bbe408fbb9590bd0f1c1548f038b2221c6b8b87de26ca43'"'"'
PROPOSAL=Path('"'"'/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/act0-owned-support-2026-10-04/BASELINE-RUN-PROPOSAL.md'"'"')
PARENT_START=7158
PARENT_END=18085
PARENT_SHA='"'"'fbdf68d38757cebe4688507abe72dd98dd778525c4de283f08eb307f93ae569f'"'"'
CHILD_SHA='"'"'549542c358d8bf1f6f26c0530955e297b385e88009393eb18e5860249d307db6'"'"'
OUT=Path('"'"'/private/tmp/libration-act0-support-baseline-outer-20261004'"'"')
INNER=Path('"'"'/private/tmp/libration-act0-support-baseline-run-20261004'"'"')
ENV={'"'"'LC_ALL'"'"':'"'"'C'"'"'}
if Path(sys.executable).resolve(strict=True)!=BINARY or tuple(sys.version_info[:3])!=(3,14,3):
    raise SystemExit('"'"'outer interpreter identity mismatch'"'"')
if hashlib.sha256(BINARY.read_bytes()).hexdigest()!=BINARY_SHA:
    raise SystemExit('"'"'outer interpreter digest mismatch'"'"')
parent=PROPOSAL.read_bytes()[PARENT_START:PARENT_END]
if len(parent)!=PARENT_END-PARENT_START or hashlib.sha256(parent).hexdigest()!=PARENT_SHA:
    raise SystemExit('"'"'parent extraction identity mismatch'"'"')
tree=ast.parse(parent)
children=[n.value.value for n in tree.body if isinstance(n,ast.Assign) and isinstance(n.value,ast.Constant)
          and isinstance(n.value.value,str) and any(isinstance(t,ast.Name) and t.id=='"'"'CHILD'"'"' for t in n.targets)]
if len(children)!=1 or len(children[0].encode())!=4537 or hashlib.sha256(children[0].encode()).hexdigest()!=CHILD_SHA:
    raise SystemExit('"'"'embedded child identity mismatch'"'"')
if os.path.lexists(INNER): raise SystemExit('"'"'inner output home already exists; no adoption'"'"')
OUT.mkdir(mode=0o700) # Existing file, directory or symlink refuses; no retry.
def cj(value): return json.dumps(value,sort_keys=True,separators=('"'"','"'"','"'"':'"'"'),allow_nan=False).encode()+b'"'"'\n'"'"'
def write_new(name,data):
    fd=os.open(OUT/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    with os.fdopen(fd,'"'"'wb'"'"') as target: target.write(data)
def identity(path):
    b=path.read_bytes();return {'"'"'path'"'"':path.name,'"'"'bytes'"'"':len(b),'"'"'sha256'"'"':hashlib.sha256(b).hexdigest()}
argv=[str(BINARY),'"'"'-I'"'"','"'"'-S'"'"','"'"'-B'"'"','"'"'-c'"'"',parent.decode('"'"'utf-8'"'"')]
write_new('"'"'INVOCATION.json'"'"',cj({'"'"'schema_version'"'"':1,'"'"'argv'"'"':argv,'"'"'env'"'"':ENV,'"'"'cwd'"'"':'"'"'/private/tmp'"'"',
    '"'"'stdin'"'"':'"'"'DEVNULL'"'"','"'"'start_new_session'"'"':True,'"'"'parent_span'"'"':[PARENT_START,PARENT_END],
    '"'"'parent_sha256'"'"':PARENT_SHA,'"'"'child_sha256'"'"':CHILD_SHA,'"'"'binary_sha256'"'"':BINARY_SHA,
    '"'"'outer_wait_seconds'"'"':30,'"'"'outer_timeout_signals'"'"':'"'"'NONE'"'"'}))
r={'"'"'schema_version'"'"':1,'"'"'decision'"'"':'"'"'SETUP_FAILURE'"'"','"'"'parent_pid'"'"':None,'"'"'parent_native_exit'"'"':None,
   '"'"'parent_reaped'"'"':False,'"'"'timed_out'"'"':False,'"'"'responsibility'"'"':'"'"'NO_PARENT_STARTED'"'"','"'"'elapsed_seconds'"'"':None}
proc=None;start=time.monotonic();code=2
out_fd=os.open(OUT/'"'"'stdout.bin'"'"',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
err_fd=os.open(OUT/'"'"'stderr.bin'"'"',os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
with os.fdopen(out_fd,'"'"'wb'"'"') as stdout,os.fdopen(err_fd,'"'"'wb'"'"') as stderr:
    try:
        proc=subprocess.Popen(argv,cwd='"'"'/private/tmp'"'"',env=ENV,stdin=subprocess.DEVNULL,
                              stdout=stdout,stderr=stderr,start_new_session=True)
        r['"'"'parent_pid'"'"']=proc.pid
        try:r['"'"'parent_native_exit'"'"']=proc.wait(timeout=30)
        except subprocess.TimeoutExpired:r['"'"'timed_out'"'"']=True
    except BaseException as exc:r['"'"'outer_exception_type'"'"']=type(exc).__name__
    finally:
        if proc is not None:
            r['"'"'parent_native_exit'"'"']=proc.poll();r['"'"'parent_reaped'"'"']=proc.returncode is not None
            r['"'"'responsibility'"'"']='"'"'PARENT_REAPED_INNER_CUSTODY_OWED'"'"' if r['"'"'parent_reaped'"'"'] else '"'"'LIVE_PARENT_RETAINED_BY_EXECUTING_HAND_AND_ROOT'"'"'
# No outer signals: even an error/timeout cannot pre-empt parent-owned child retirement.
r['"'"'elapsed_seconds'"'"']=time.monotonic()-start
r['"'"'capture_status'"'"']='"'"'FINAL_PARENT_STREAMS'"'"' if r['"'"'parent_reaped'"'"'] else '"'"'PARTIAL_AT_OUTER_STOP_OR_NO_PARENT'"'"'
r['"'"'raw_parent_captures'"'"']=[identity(OUT/'"'"'stdout.bin'"'"'),identity(OUT/'"'"'stderr.bin'"'"')]
if proc is not None and not r['"'"'parent_reaped'"'"']:
    r['"'"'decision'"'"']='"'"'LIVE_PARENT_CUSTODY_UNRESOLVED'"'"';code=3
elif r.get('"'"'outer_exception_type'"'"') or r['"'"'timed_out'"'"']:
    r['"'"'decision'"'"']='"'"'OUTER_SETUP_FAILURE'"'"';code=2
elif r['"'"'parent_native_exit'"'"']!=0:
    r['"'"'decision'"'"']='"'"'NONZERO_PARENT'"'"';code=1 if r['"'"'parent_native_exit'"'"'] is not None else 2
else:
    try:
        announcement=json.loads((OUT/'"'"'stdout.bin'"'"').read_bytes())
        actual=identity(INNER/'"'"'RESULT.json'"'"');inner=json.loads((INNER/'"'"'RESULT.json'"'"').read_bytes())
        if announcement!={'"'"'decision'"'"':'"'"'BASELINE_CAPTURED'"'"','"'"'result'"'"':actual}:raise ValueError('"'"'parent result identity mismatch'"'"')
        if not (inner['"'"'decision'"'"']=='"'"'BASELINE_CAPTURED'"'"' and inner['"'"'native_exit'"'"']==1 and inner['"'"'cleanup'"'"']=='"'"'CHILD_REAPED'"'"'
                and not inner['"'"'timed_out'"'"'] and not inner.get('"'"'retirement_errors'"'"') and '"'"'parent_exception_type'"'"' not in inner):
            raise ValueError('"'"'nonpositive inner operation'"'"')
        if inner['"'"'raw_captures'"'"']!=[identity(INNER/'"'"'stdout.bin'"'"'),identity(INNER/'"'"'stderr.bin'"'"')]:
            raise ValueError('"'"'inner raw-capture mismatch'"'"')
        if inner['"'"'child_record'"'"']['"'"'decision'"'"']!='"'"'INCUMBENT_RED_CANDIDATE'"'"':raise ValueError('"'"'nonpositive child record'"'"')
        r['"'"'inner_result'"'"']=actual;r['"'"'responsibility'"'"']='"'"'CREATED_PARENT_AND_CHILD_REAPED_EVIDENCE_RETAINED'"'"'
        r['"'"'decision'"'"']='"'"'BASELINE_CAPTURED'"'"';code=0
    except BaseException as exc:r['"'"'decision'"'"']='"'"'RESULT_SETUP_FAILURE'"'"';r['"'"'result_exception_type'"'"']=type(exc).__name__;code=2
write_new('"'"'RESULT.json'"'"',cj(r))
print(json.dumps({'"'"'decision'"'"':r['"'"'decision'"'"'],'"'"'result'"'"':identity(OUT/'"'"'RESULT.json'"'"')},sort_keys=True),flush=True)
raise SystemExit(code)
' </dev/null
```

Immediately before the firing request: 2026-10-03 20:18:18 UTC. Immediately after actual tool return: 2026-10-03 20:18:29 UTC. These UTC brackets include the tool/approval path and are not the child test duration.

Actual exec result: exit_code=0; chunk_id=1e3d84; wall_time_seconds=0.203021375; original_token_count=41. No session_id was returned, so no poll/cancel or replay occurred. The tool returned this complete output, ending with LF:

```json
{"decision": "BASELINE_CAPTURED", "result": {"bytes": 649, "path": "RESULT.json", "sha256": "fc2179854355d77e9689505ce52bd8e51653a8d70bd1f95e856adf13e9e4c234"}}
```

The tool supplies one combined output field, not separate outermost native stdout/stderr fields; this receipt does not invent a distinct outermost stderr measurement. Both internal process levels have separate complete native streams below.

## Eight actual raw files and custody

Outer O=/private/tmp/libration-act0-support-baseline-outer-20261004.
Inner I=/private/tmp/libration-act0-support-baseline-run-20261004.
Both actual directories are non-symlink0700, observed UID501/GID0. Each contains exactly four regular non-symlink0600 files, with the same observed UID/GID. No extra file was silently omitted. These original homes and bytes remain in place; no raw copy/archive, source change or public capture backup was performed.

| Exact home/name | Bytes | SHA256 |
|---|---:|---|
| O/INVOCATION.json |11651|042e3dada211db6fd354fe047ed82180aebdb3b60bebc0674aa26a817715015f|
| O/RESULT.json |649|fc2179854355d77e9689505ce52bd8e51653a8d70bd1f95e856adf13e9e4c234|
| O/stdout.bin |162|9dadbb1e8d7d5a5e71da8c6a56ad4c563aa0c0ee769b00385059d1d30c528217|
| O/stderr.bin |0|e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855|
| I/INVOCATION.json |5173|1e3d5d96e1e45e2a4b2085f3d18d47b98ca27ce1cb2a08366393e03e9107564d|
| I/RESULT.json |3630|47935ccaa08ffdfbfac004e12824d840918e01165b1211eb0a66f1300623da8a|
| I/stdout.bin |3209|3c7f4697e1281dfe94172778644aa7e10cfdd8fb7cc21a9d5adab58f763d9b9c|
| I/stderr.bin |1652|f8d9520d903fe7d0dc8cfd2bf103f1da9f733b8209a269658765b6c1f1656ba9|

The complete result/raw streams were read. Invocation JSONs were parsed and exact argv C-operand size/digest plus all remaining metadata read; their full operand strings equal the already read parent/child literals. Actual joins were checked: tool announcement→O/RESULT; O/stdout announcement→I/RESULT; O/RESULT raw identities→O streams; I/RESULT raw identities→I streams; I/RESULT.child_record equals parsed I/stdout; both argv source strings match their respective source literals. No summary label substitutes for these actual byte/result comparisons.

Outer records actual parent_pid87364,parent_native_exit0,parent_reaped=true,timed_out=false,capture_status FINAL_PARENT_STREAMS,responsibility CREATED_PARENT_AND_CHILD_REAPED_EVIDENCE_RETAINED and monotonic elapsed0.25807062501553446 seconds. Inner records child_pid87365,native_exit1,timed_out=false,cleanup CHILD_REAPED, monotonic elapsed0.19872191699687392 seconds. Neither has an exception/retirement-error field; no timeout signal/kill branch was taken. Child elapsed0.11463633400853723 seconds covers its validation/import/test/report interval. Unittest displays Ran2 tests in0.005s. These quantities and tool wall0.203021375 seconds retain their actual different scopes and precision; they are not normalized into one duration or a performance claim.

## Actual callbacks, plans and failure location

Exact ordered IDs:
1. act0_support_baseline.BaselinePlanning.test_B01_unselected_incumbent_planning_positive
2. act0_support_baseline.BaselinePlanning.test_B02_explicit_partial_ACT_must_not_acquire

Actual callbacks are B01 start/success/stop, then B02 start/failure(type AssertionError)/stop. Child tests_run2; exactly B02 in failures; errors[],skipped0,expected_failures0,unexpected_successes0. Both observations bind the original helper digest, real_native_calls0 and native_intents length5; malformed_selection false for B01, true for B02. No future class/test/API was selected.

Each actual observation contains the same five intercepted intents:
1. docker rm -f -v spine-intake-test-pg-33; stdin null; timeout120.
2. docker run -d --name spine-intake-test-pg-33 -e POSTGRES_PASSWORD=test -p5534:5432 pgvector/pgvector:pg18 -c max_connections=150; stdin null; timeout600.
3. docker exec spine-intake-test-pg-33 pg_isready -U postgres; stdin null; timeout120.
4–5. docker exec -i spine-intake-test-pg-33 psql -U postgres -v ON_ERROR_STOP=1 -q; timeout120; respective fictional stdin digests5b15320b4d764bd1176222f379752335d3bf84b9f9948a9b930cbe21e014ff7b andf1e583a24b6b9cd2b8a3ffae2a1431f6415929cf7d962e9600ea04ed54d2db3a.

These are command intentions from the genuine compiled helper, with a strictly checked fake subprocess.run and disclosed no-delay sleep. They are not actual container removal/creation/readiness/SQL installation or proof of behavior against a real collision. The two SQL inputs are fictional unit text, not the128-migration baseline.

Complete child stderr1652 bytes locates the sole failure at test_act0_owned_support.py:114, after plan(True) returned and recorded all five intentions:
self.assertEqual(calls,[],'ACT malformed opt-in must refuse before native intent; actual incumbent ignores selection').
The actual AssertionError says the first list contains5 additional elements and names the old remove intent. The native unittest formatter abbreviates its displayed list diff with its own maxDiff notice; the complete native stream is retained without expansion/reconstruction, and both full five-intent lists are present in original child stdout. B01 is explicitly ok. This is the expected malformed-opt-in planning failure, with no missing API/import/SetupBindingDebt/cleanup error substituted.

The source's TemporaryDirectory/context/private module/environment/mock scopes exit inside plan before the final B02 assertion; no scope-cleanup error was recorded. This supports the executed cleanup path. There is no separate captured filesystem absence inventory for those transient unit fixtures, so this receipt does not invent one or claim native Docker-resource cleanup. Actual child/parent reaping is independently recorded; raw evidence homes intentionally remain.

## Remaining debt and stop

B/root must now judge this actual source-bound narrow failure and custody. The native child remains failing. F has neither made nor accepted ACTOwner, ACTCapture or the real runner. OS-F1/OS-F2 future-oracle corrections remain separate and required; source/operation readiness did not waive them. No future owner/collector/runtime approval follows from the current synthetic baseline.

Actual ACT E1–E4/P/I/FP/RC, unchanged C1–C4, owned DB/image/client/network/port/apparatus, held public consumer/import/proof closure, actual observer/cleanup, product green/sabotage/restoration, full gate/clock/clone/CI/landing/admission and genuine human provenance remain their existing obligations. Q01 was not repeated. Q39–Q44 and all held/private/vault/transcript/provider/paid/real/sealed/main/raw37 restrictions survive.

Only this named ordinary report is saved in C. Native captures remain exactly at their original local homes. No source/witness mutation, real Docker/SQL/socket/provider, raw archival/copy, Git/commit/push or alternate retry occurred. No approval-review refusal occurred. Stop for B's different evidence door and root adjudication.
