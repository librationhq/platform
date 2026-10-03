"""UNRUN later native capture entry. Root must bind/arm exactly one A2 firing."""
import sys
if not (sys.flags.isolated == 1 and sys.flags.no_site == 1
        and sys.flags.dont_write_bytecode == 1 and sys.dont_write_bytecode is True):
    sys.stderr.write("A2_CAPTURE_STARTUP_REFUSED\n")
    raise SystemExit(2)

import datetime
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import time

EXPECTED_PATHS = ['exchange/PROVISIONAL_SETTINGS.md', 'exchange/SETTLEMENT-2026-10-01.md', 'exchange/SETTLEMENT-REGISTER-2026-10-01.md', 'exchange/QUESTIONS-RESERVED-2026-10-01.md', 'exchange/QUESTIONS-SETTLEMENT-2026-10-01.md', 'exchange/QUESTIONS-QG1-DELEGATED-RECORD-2026-10-02.md', 'exchange/QUESTIONS-GS1-EXACT-BUILD-RETRY-2026-10-02.md', 'exchange/QUESTIONS-INTEGRATION-SYNCHRONIZATION-2026-10-02.md', 'exchange/session-prepared-2026-09-25/investigations/CODEX-AUDIT-DECISIONS-AND-REMAINING-ACTS-2026-10-02.md', 'exchange/session-prepared-2026-09-25/investigations/CODEX-AUDIT-CLOSURE-AFTER-R232-PROPOSAL-2026-10-02.md', 'exchange/session-prepared-2026-09-25/doors/CODEX-AUDIT-CLOSURE-AFTER-R232-INDEPENDENT-VERDICT-2026-10-02.md', 'exchange/session-prepared-2026-09-25/doors/CODEX-AUDIT-CLOSURE-AFTER-R232-ROOT-ADJUDICATION-2026-10-02.md', 'exchange/session-prepared-2026-09-25/doors/CODEX-C33-CLOSED-STATUS-RECONCILIATION-2026-10-02.md', 'exchange/RETRIEVABLE-2026-10-03-L12-A2.md', 'session/HANDOFF_LOG.md']
ENV = {"PATH":"/usr/bin:/bin","LC_ALL":"C","GIT_CONFIG_NOSYSTEM":"1",
       "GIT_CONFIG_GLOBAL":"/dev/null","GIT_NO_REPLACE_OBJECTS":"1",
       "GIT_OPTIONAL_LOCKS":"0","GIT_NO_LAZY_FETCH":"1","GIT_ALLOW_PROTOCOL":""}

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(ok):
    if not ok:
        raise ValueError("CAPTURE_BINDING_OR_CUSTODY")

def strict(raw):
    def pairs(items):
        result = {}
        for key,value in items:
            need(key not in result)
            result[key] = value
        return result
    return json.loads(raw.decode(),object_pairs_hook=pairs,
        parse_constant=lambda _: (_ for _ in ()).throw(ValueError("JSON_CONSTANT")))

def native_git(candidate,args,TASK_DIR,index,timeout):
    argv = ["/usr/bin/git","-c","protocol.allow=never","-c","core.fsmonitor=false",*args]
    prefix = "native-%02d" % index
    before = time.monotonic()
    failed = False; timed_out = False; returncode = None
    try:
        result = subprocess.run(argv,cwd=candidate,env=ENV,capture_output=True,check=False,timeout=timeout)
        stdout,stderr,returncode = result.stdout,result.stderr,result.returncode
    except subprocess.TimeoutExpired as error:
        failed = True; timed_out = True
        stdout,stderr = error.output or b"",error.stderr or b""
    except OSError:
        failed = True; stdout,stderr = b"",b""
    (TASK_DIR/(prefix+".stdout")).write_bytes(stdout)
    (TASK_DIR/(prefix+".stderr")).write_bytes(stderr)
    entry = {"argv":argv,"returncode":returncode,"elapsed_seconds":time.monotonic()-before,
             "setup_or_capture_failed":failed,"timed_out":timed_out,
             "stdout":prefix+".stdout","stdout_bytes":len(stdout),"stdout_sha256":sha(stdout),
             "stderr":prefix+".stderr","stderr_bytes":len(stderr),"stderr_sha256":sha(stderr)}
    (TASK_DIR/(prefix+".json")).write_bytes((json.dumps(entry,indent=2)+"\n").encode())
    need(not failed)
    return entry,stdout


def main():
    need(sys.flags.isolated == 1 and sys.flags.no_site == 1
         and sys.flags.dont_write_bytecode == 1 and sys.dont_write_bytecode is True)
    need(len(sys.argv) == 4)
    input_path,input_sha,script_path = sys.argv[1:]
    raw = Path(input_path).read_bytes(); need(sha(raw) == input_sha)
    manifest = strict(raw); b = manifest["bindings"]; subject = manifest["immutable"]
    need([r["source_path"] for r in subject["rows"]]+[subject["provenance"],subject["log"]] == EXPECTED_PATHS)
    need(sha(Path(__file__).read_bytes()) == b["capture_sha256"])
    script = Path(script_path); need(script.is_file() and not script.is_symlink() and sha(script.read_bytes()) == b["script_sha256"])
    need(Path(b["interpreter_real_path"]).resolve(strict=True) == Path(sys.executable).resolve(strict=True))
    for key in ("runtime_timeout_seconds","cleanup_grace_seconds","git_timeout_seconds"):
        need(type(b[key]) is int and b[key] > 0)
    inv = b["invocation"]; candidate = Path(inv["candidate_root"]); projection = Path(inv["projection_root"])
    TASK_DIR = Path(inv["capture_root"])
    need(TASK_DIR.is_absolute() and str(TASK_DIR).startswith("/private/tmp/libration-l12-a2-copy-")
         and not TASK_DIR.exists() and TASK_DIR != candidate and TASK_DIR != projection
         and candidate not in TASK_DIR.parents and projection not in TASK_DIR.parents)
    TASK_DIR.mkdir(mode=0o700)
    argv = [b["interpreter_real_path"],"-I","-S","-B",str(script),"--inputs",input_path,
            "--inputs-sha256",input_sha,"--projection",str(projection),"--candidate",str(candidate)]
    started = datetime.datetime.now(datetime.timezone.utc).isoformat(); start = time.monotonic()
    timed_out = False; cleanup = "NOT_NEEDED"; proc = None; setup_failed = False
    try:
        with (TASK_DIR/"command.stdout").open("xb") as out,(TASK_DIR/"command.stderr").open("xb") as err:
            proc = subprocess.Popen(argv,cwd=candidate,env=ENV,stdout=out,stderr=err,start_new_session=True)
            try:
                proc.wait(timeout=b["runtime_timeout_seconds"])
            except subprocess.TimeoutExpired:
                timed_out = True; cleanup = "TERM_REQUESTED"; os.killpg(proc.pid,signal.SIGTERM)
                try:
                    proc.wait(timeout=b["cleanup_grace_seconds"])
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid,signal.SIGKILL); proc.wait(); cleanup = "KILL_REQUESTED"
                else:
                    cleanup = "TERM_EXITED"
    except BaseException:
        setup_failed = True
        if proc is not None and proc.poll() is None:
            os.killpg(proc.pid,signal.SIGKILL); proc.wait(); cleanup = "SETUP_KILL_REQUESTED"
    # A surviving child group is a cleanup failure, even if its parent exited zero.
    group_survived = False
    if proc is not None:
        try:
            os.killpg(proc.pid,0)
        except ProcessLookupError:
            pass
        else:
            group_survived = True
            os.killpg(proc.pid,signal.SIGKILL)
            cleanup = "SURVIVING_GROUP_KILL_REQUESTED"
    outcome = {"argv":argv,"environment":ENV,"started_at":started,
        "finished_at":datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "elapsed_seconds":time.monotonic()-start,"returncode":None if proc is None else proc.returncode,
        "timed_out":timed_out,"setup_failed":setup_failed,"cleanup":cleanup,
        "group_survived_parent":group_survived,
        "inputs_sha256":input_sha,"script_sha256":b["script_sha256"],
        "runtime_or_output_acceptance":False}
    (TASK_DIR/"RESULT.json").write_bytes((json.dumps(outcome,indent=2)+"\n").encode())
    if setup_failed or timed_out or group_survived or proc.returncode != 0:
        return 2  # no retry, post-run selector or candidate repair
    native = []; patches = []; index = 0
    entry,status = native_git(candidate,["status","--porcelain=v1","--untracked-files=all","--ignore-submodules=all"],TASK_DIR,index,b["git_timeout_seconds"]);native.append(entry);index+=1
    expected_status = [b"?? "+p.encode() for p in EXPECTED_PATHS[:-1]]+[b" M "+subject["log"].encode()]
    need(entry["returncode"] == 0 and sorted(status.splitlines()) == sorted(expected_status))
    entry,patch = native_git(candidate,["diff","--binary","--",subject["log"]],TASK_DIR,index,b["git_timeout_seconds"]);native.append(entry);patches.append(patch);index+=1
    need(entry["returncode"] == 0)
    entry,_ = native_git(candidate,["diff","--check","--",subject["log"]],TASK_DIR,index,b["git_timeout_seconds"]);native.append(entry);index+=1
    need(entry["returncode"] in (0,2))
    # Preserve legitimate native whitespace-check diagnostics for independent adjudication.
    # New-file diff exit1 and whitespace diagnostics are retained literally.
    # They are never silently normalized, repaired, retried or treated as a hook result.
    for path in EXPECTED_PATHS[:-1]:
        entry,patch = native_git(candidate,["diff","--no-index","--","/dev/null",path],TASK_DIR,index,b["git_timeout_seconds"]);native.append(entry);patches.append(patch);index+=1
        need(entry["returncode"] == 1)
        entry,_ = native_git(candidate,["diff","--no-index","--check","--","/dev/null",path],TASK_DIR,index,b["git_timeout_seconds"]);native.append(entry);index+=1
        need(entry["returncode"] in (0,1,2,3))
    outputs = []
    for path in EXPECTED_PATHS:
        data = (candidate/path).read_bytes()
        outputs.append({"path":path,"bytes":len(data),"sha256":sha(data)})
    # Exact stdout patch sources listed separately; charge each once, not a second concatenation.
    accounting = {"outputs":outputs,"native":native,
        "native_diff_bytes_once":sum(len(v) for v in patches),
        "patch_concatenation_sha256":sha(b"".join(patches)),
        "raw_captures_temporary_only":True,"raw_archival_or_publication_authorized":False,
        "complete_review_footprint_and_cap_acceptance":"OWED"}
    (TASK_DIR/"ACTUAL-OUTPUTS.json").write_bytes((json.dumps(accounting,indent=2)+"\n").encode())
    return 0

if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        print("A2_CAPTURE_SETUP_OR_ACCOUNTING_FAILURE",file=sys.stderr)
        raise SystemExit(2)
