"""UNRUN exact L12-A2 composition. Source approval and separate runtime dispatch owed."""
import sys
if not (sys.flags.isolated == 1 and sys.flags.no_site == 1
        and sys.flags.dont_write_bytecode == 1 and sys.dont_write_bytecode is True):
    sys.stderr.write("A2_COMPOSER_STARTUP_REFUSED\n")
    raise SystemExit(2)

import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import types

FIXED = {'version': 1,
 'source_commit': '97eb8baaa0a65d4dc6892099b3e38e79ea8b8dca',
 'source_tree': '43b479a3d433fba137c6f11f8ebf6cd2d01f35c7',
 'profile_main_commit': 'f05c1bc6be77437b03643cf3e9b7aac83a8eb36b',
 'a1_local_commit': '385642f02f11d86aee8dc2d3e37b772f0260616a',
 'a1_record_blobs': [{'path': 'exchange/FOUNDER-RELEASES-Q33-Q35-Q38-2026-10-03.md',
                      'bytes': 19755,
                      'sha256': '9adcd433aac9dc687d3df1a383356fb1fbfaf33f9db42893607ac28096cb8dfb'},
                     {'path': 'exchange/PRESUMED_RULINGS.md',
                      'bytes': 802916,
                      'sha256': '03940510585e068238ec7fffdf313a9dd13c4175bc37be90e357a429b49691e8'},
                     {'path': 'exchange/QUESTIONS-DL1-HELD-CHECKER-READS-2026-10-03.json',
                      'bytes': 3454,
                      'sha256': 'ac5c67303901ea1c127cd3552c4ac9fbd995723f28d869d025497800fbe3baa8'},
                     {'path': 'exchange/QUESTIONS-DL1-HELD-CHECKER-READS-2026-10-03.md',
                      'bytes': 3764,
                      'sha256': '51420d829aba0234938fcf64862e31691b43fdeac6a794fc718e2d71696ea6fe'},
                     {'path': 'exchange/RETRIEVABLE-2026-10-03-L12-A1.md',
                      'bytes': 9788,
                      'sha256': '46aa59b41ce2476a80946ef47662ef7f05ca2ca69adca27709f458b98a2c4301'},
                     {'path': 'exchange/RULINGS_2026-09-30.md',
                      'bytes': 190285,
                      'sha256': 'bf00719ed4360a488c9c32793376a17e1a7a51d113edd7935705e46ee25b3d9f'}],
 'a1_log_prefix': {'path': 'session/HANDOFF_LOG.md',
                   'bytes': 130212,
                   'sha256': 'e269ddc9b0b9389c6fff3ee9100723b86b49e1871502dc2b1dd27be30c71294a'},
 'rows': [{'id': 1,
           'source_path': 'exchange/PROVISIONAL_SETTINGS.md',
           'source_bytes': 42315,
           'source_sha256': '04714312aae1a99abbf612a4223e967cda55afa9bc0a66fe40da8ddb5f6b7351',
           'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/01-provisional-settings.profile.json',
                       'bytes': 666,
                       'sha256': '69fe4fb1ecf19e9dfdb41a5dbb7ca15e9e8f4d3521d1173432d5902e747a4972'},
           'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/01-provisional-settings.approval.json',
                        'bytes': 608,
                        'sha256': '2aadf00b215bb3eae6b3d0d8443691901deea028d2e05645be309502ba3dbb34'},
           'account_spans': 0},
          {'id': 2,
           'source_path': 'exchange/SETTLEMENT-2026-10-01.md',
           'source_bytes': 35207,
           'source_sha256': 'ad682ef82e4c0f3d21e317887605ef679f86b9aacb404f6627593b854507eecc',
           'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/02-settlement.profile.json',
                       'bytes': 668,
                       'sha256': 'd45038e7262413ec59e2e3eebac4c34d914ea2c0db66bbdc1d604416cadd1f4c'},
           'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/02-settlement.approval.json',
                        'bytes': 599,
                        'sha256': 'c375265970710883eb2b153ee8d046769aa58aaadee30e67ade7c194a01bda87'},
           'account_spans': 0},
          {'id': 3,
           'source_path': 'exchange/SETTLEMENT-REGISTER-2026-10-01.md',
           'source_bytes': 102982,
           'source_sha256': '20b7dc20dfbcb22e072cd970d82f4b6ad8c673bfd53cae3eab98d3ebaf1e7a61',
           'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/03-settlement-register.profile.json',
                       'bytes': 686,
                       'sha256': 'cdd9164464878a82edd2cfe8099de084b13cdaf8e9f554adb74d0e170fb34d0a'},
           'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/03-settlement-register.approval.json',
                        'bytes': 617,
                        'sha256': 'b19675431a35a2bbd2affceb0ba9854de566e4ac59e907decb981a7ba459078d'},
           'account_spans': 0},
          {'id': 4,
           'source_path': 'exchange/QUESTIONS-RESERVED-2026-10-01.md',
           'source_bytes': 39567,
           'source_sha256': 'dbc5aadc93253e25fa2542b6253dea534f25249ccfad487bb51849d978b8687f',
           'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/04-questions-reserved.profile.json',
                       'bytes': 684,
                       'sha256': 'a5fa3f7223a90105d18af0bcf12feab751d837f64df6d65b246bea1e63d84f97'},
           'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/04-questions-reserved.approval.json',
                        'bytes': 615,
                        'sha256': '58a7836be238f2246f42cd94b8d57346d1971a59ec653a0bc1007b81f0859d27'},
           'account_spans': 0},
          {'id': 5,
           'source_path': 'exchange/QUESTIONS-SETTLEMENT-2026-10-01.md',
           'source_bytes': 77965,
           'source_sha256': '6679a071784e9b76aa9feb7dc5468c6037cee05ee4223435c325f98300a6ef36',
           'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/05-questions-settlement.profile.json',
                       'bytes': 828,
                       'sha256': 'ccac6e0d698c05c9848918db8843b8b015b2dc83a6913a23caa429dc56b623dd'},
           'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/05-questions-settlement.approval.json',
                        'bytes': 619,
                        'sha256': '3bfa40904e4ecf49ec8680a640d31cd9c79d67dd921a7d14c780d353f93140f9'},
           'account_spans': 1},
          {'id': 6,
           'source_path': 'exchange/QUESTIONS-QG1-DELEGATED-RECORD-2026-10-02.md',
           'source_bytes': 3671,
           'source_sha256': '975a0f23652252d6827fd27271b9c25f32205ef5dbc4327da52276b482ffc94e',
           'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/06-questions-qg1.profile.json',
                       'bytes': 847,
                       'sha256': '3a70ce57a70ae38cd9484fed3d352280849a6433f84a0a5cea4a5ceb43f54184'},
           'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/06-questions-qg1.approval.json',
                        'bytes': 622,
                        'sha256': '3ca10bd446fbc73c9ca9cfbf7d96789871869a4b4108c7da2d9f5e4abb0d2771'},
           'account_spans': 1},
          {'id': 7,
           'source_path': 'exchange/QUESTIONS-GS1-EXACT-BUILD-RETRY-2026-10-02.md',
           'source_bytes': 3189,
           'source_sha256': 'c1c4a76bee5569042e39372fca17e493427396b98e90a360e1acb4282a94ed10',
           'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/07-questions-gs1.profile.json',
                       'bytes': 848,
                       'sha256': 'e06d817a084619fab15317c7d0b7ef669825e6f715575fe5178fd1bc7aa8029b'},
           'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/07-questions-gs1.approval.json',
                        'bytes': 623,
                        'sha256': '5307b3043d74b617cce1d306c63896d106fd6475edf51020662ebd2634690a59'},
           'account_spans': 1},
          {'id': 8,
           'source_path': 'exchange/QUESTIONS-INTEGRATION-SYNCHRONIZATION-2026-10-02.md',
           'source_bytes': 3440,
           'source_sha256': 'd4bcc59d60d86dc491d95b601cceb0efe673c3ec69dd2eb56febdec1abad045b',
           'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/08-questions-integration.profile.json',
                       'bytes': 860,
                       'sha256': '12911d862d071cfa33a9c1120aae62a822a6c4986a3feda58d4477b0eeed5b90'},
           'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/08-questions-integration.approval.json',
                        'bytes': 637,
                        'sha256': '8862e6c3275f9883396a01c0f3b8182cfa74fe78e39defb5e6d2b4433d46c674'},
           'account_spans': 1},
          {'id': 9,
           'source_path': 'exchange/session-prepared-2026-09-25/investigations/CODEX-AUDIT-DECISIONS-AND-REMAINING-ACTS-2026-10-02.md',
           'source_bytes': 57506,
           'source_sha256': '1e8f8bdcf6b3abd05daf8f4e63b6b327b6a9fb0ee373f5adbc5ddf4fcd750fb1',
           'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/09-audit-decisions.profile.json',
                       'bytes': 2058,
                       'sha256': '801a62db9266a880a5cb75df81af6200b1d3459db65d0f6ee217bb4e6040952a'},
           'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/09-audit-decisions.approval.json',
                        'bytes': 677,
                        'sha256': '03dad8dc5a252f36cba1d7e5df64249cac9f4cc8fd2e45ed5516f7aae9d5702e'},
           'account_spans': 9},
          {'id': 10,
           'source_path': 'exchange/session-prepared-2026-09-25/investigations/CODEX-AUDIT-CLOSURE-AFTER-R232-PROPOSAL-2026-10-02.md',
           'source_bytes': 17481,
           'source_sha256': 'e9df96f11d19f139b4545becf8233153fa17c243638a28e3c1323f06e1da5608',
           'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/10-audit-closure-proposal.profile.json',
                       'bytes': 950,
                       'sha256': '3232177ed5b6b1768c7c9f9964bd56a0b5324cc60294c80f2e5f5ca7ba534fee'},
           'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/10-audit-closure-proposal.approval.json',
                        'bytes': 683,
                        'sha256': '0207fd6bb36fb616fa8db5454c97209b1de476e5a9f9c13df3316f14976edda4'},
           'account_spans': 1},
          {'id': 11,
           'source_path': 'exchange/session-prepared-2026-09-25/doors/CODEX-AUDIT-CLOSURE-AFTER-R232-INDEPENDENT-VERDICT-2026-10-02.md',
           'source_bytes': 4537,
           'source_sha256': '1613ae6b0843f9eaf4a272ab2756cfcee51e083c10a5d89fd12712ef140df969',
           'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/11-audit-closure-independent.profile.json',
                       'bytes': 816,
                       'sha256': 'f4d887fd88c71081c47121996b57a608e44865d36d9cdf57f9930da815d56f14'},
           'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/11-audit-closure-independent.approval.json',
                        'bytes': 688,
                        'sha256': 'fd9c842938e76f9b18db410dcb219d694da93359800e888f46f8dddc741cede6'},
           'account_spans': 0},
          {'id': 12,
           'source_path': 'exchange/session-prepared-2026-09-25/doors/CODEX-AUDIT-CLOSURE-AFTER-R232-ROOT-ADJUDICATION-2026-10-02.md',
           'source_bytes': 4267,
           'source_sha256': '4d312bf59c32bf6831b0e713c44b782d58bd6cad15f501e17a3360351575f57f',
           'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/12-audit-closure-root.profile.json',
                       'bytes': 812,
                       'sha256': '4fc42ca75e748b354d7d756006fe6c3e7d287669c8ca611bfd81bc173f93f485'},
           'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/12-audit-closure-root.approval.json',
                        'bytes': 679,
                        'sha256': '11676463503e7af3c26bb382fffb37350be3ba9f438f6e34d8e90361ced94974'},
           'account_spans': 0},
          {'id': 13,
           'source_path': 'exchange/session-prepared-2026-09-25/doors/CODEX-C33-CLOSED-STATUS-RECONCILIATION-2026-10-02.md',
           'source_bytes': 2486,
           'source_sha256': 'db6195758151af422601b82344a6de72feeed4081e5211dfbd1cda2a9888b705',
           'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/13-c33-status.profile.json',
                       'bytes': 792,
                       'sha256': '12d86dcdf0bd0b7a6f61ba8f260789eff9be0916634062b44260e901f0e851e6'},
           'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a2-2026-10-03/13-c33-status.approval.json',
                        'bytes': 661,
                        'sha256': '74c806bf31064c8c5b3ebd0e99a24350e39ba7ecc942debe88af853cfd4bfc84'},
           'account_spans': 0}],
 'helper': {'path': 'qualified/copy_public_report.py',
            'bytes': 24646,
            'sha256': '846893eeb8c92af755d907565d67f74082e673bcbac1b56168cb66761625426b'},
 'interface': {'path': 'qualified/INTERFACE.md',
               'bytes': 9559,
               'sha256': 'ad8ed448300027f11ad9353506eeb411f7c1b7d7854da17718e2cab7cbafcf0c'},
 'guard': {'path': 'packages/spine/pii.py',
           'bytes': 12848,
           'sha256': 'a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e'},
 'initializers': ['packages/__init__.py', 'packages/spine/__init__.py'],
 'provenance_template': {'path': 'qualified/PROVENANCE-TEMPLATE.md',
                         'bytes': 1262,
                         'sha256': '1edcb8656e4123ea09744d1915f29842f88a6d46312aed0a974e6ecbeccf5f77'},
 'provenance': 'exchange/RETRIEVABLE-2026-10-03-L12-A2.md',
 'log': 'session/HANDOFF_LOG.md',
 'cap': 800000}
BINDING_KEYS = {'projection_sha256', 'candidate_log_sha256', 'capture_sha256', 'candidate_base_commit', 'invocation', 'script_sha256', 'candidate_log_bytes', 'custody', 'cleanup_grace_seconds', 'runtime_timeout_seconds', 'protected_a1_root', 'protected_primary_root', 'interpreter_real_path', 'git_timeout_seconds'}
GIT_ENV = {'PATH': '/usr/bin:/bin', 'LC_ALL': 'C', 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_NO_REPLACE_OBJECTS': '1', 'GIT_OPTIONAL_LOCKS': '0', 'GIT_NO_LAZY_FETCH': '1', 'GIT_ALLOW_PROTOCOL': ''}

class Stop(Exception):
    pass

def need(ok, code):
    if not ok:
        raise Stop(code)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def strict(raw):
    def pairs(items):
        out = {}
        for key, value in items:
            need(key not in out, "DUPLICATE_KEY")
            out[key] = value
        return out
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
        parse_constant=lambda _: (_ for _ in ()).throw(Stop("JSON_CONSTANT")))

def digest(value, size=64):
    need(type(value) is str and re.fullmatch("[0-9a-f]{%d}" % size, value), "UNBOUND_DIGEST")

def root(value):
    need(type(value) is str, "UNBOUND_ROOT")
    path = Path(value)
    need(path.is_absolute() and path.is_dir() and not path.is_symlink()
         and path.resolve(strict=True) == path, "ROOT_CUSTODY")
    return path

def git(candidate, *args):
    result = subprocess.run(["/usr/bin/git", "-c", "protocol.allow=never", "-c",
        "core.fsmonitor=false", "-C", str(candidate), *args],
        capture_output=True, env=GIT_ENV, check=False)
    need(result.returncode == 0, "CANDIDATE_GIT")
    return result.stdout

def clean(candidate, base):
    need(git(candidate, "rev-parse", "--show-toplevel").strip() == str(candidate).encode(), "CANDIDATE_GIT_ROOT")
    need(git(candidate, "rev-parse", "--verify", "HEAD").strip() == base.encode(), "BASE_DRIFT")
    need(git(candidate, "status", "--porcelain=v1", "--untracked-files=all",
             "--ignore-submodules=all") == b"", "CANDIDATE_DIRTY")

def load_helper(raw):
    name = "_l12_a2_authenticated_copier"
    need(name not in sys.modules, "HELPER_NAMESPACE")
    module = types.ModuleType(name)
    module.__file__ = FIXED["helper"]["path"]
    sys.modules[name] = module  # fresh module, required by its dataclasses
    try:
        exec(compile(raw, module.__file__, "exec"), module.__dict__)
    except BaseException:
        del sys.modules[name]
        raise
    return module

def projection_inputs():
    out = {}
    for row in FIXED["rows"]:
        out[row["source_path"]] = (row["source_bytes"], row["source_sha256"])
        for key in ("profile", "approval"):
            spec = row[key]
            out[spec["path"]] = (spec["bytes"], spec["sha256"])
    for key in ("helper", "interface", "guard", "provenance_template"):
        spec = FIXED[key]
        out[spec["path"]] = (spec["bytes"], spec["sha256"])
    for path in FIXED["initializers"]:
        out[path] = (0, sha(b""))
    need(len(out) == 45, "INPUT_SET")
    return out

def validate_projection(helper, projection, closure_sha):
    cp = helper.safe_path(projection, "CLOSURE.json")
    raw = cp.read_bytes()
    need(sha(raw) == closure_sha, "PROJECTION_BINDING")
    closure = strict(raw)
    expected = projection_inputs()
    need(set(closure) == {"version", "files"} and type(closure["version"]) is int
         and closure["version"] == 1 and type(closure["files"]) is list, "CLOSURE_SCHEMA")
    need(closure["files"] == [{"path":path,"bytes":n,"sha256":h}
         for path,(n,h) in sorted(expected.items())], "CLOSURE_FILES")
    found = set()
    for directory, dirs, files in os.walk(projection, followlinks=False):
        for name in dirs + files:
            node = Path(directory) / name
            need(not node.is_symlink(), "PROJECTION_SYMLINK")
        for name in files:
            found.add((Path(directory) / name).relative_to(projection).as_posix())
    need(found == set(expected) | {"CLOSURE.json"}, "PROJECTION_EXTRA_OR_MISSING")
    payloads = {}
    for path,(n,h) in expected.items():
        value = helper.safe_path(projection,path).read_bytes()
        need(len(value) == n and sha(value) == h, "INPUT_BYTES")
        payloads[path] = value
    return payloads

def prepare(helper, manifest, projection, candidate, dispatch_sha):
    bindings = manifest["bindings"]
    base = bindings["candidate_base_commit"]
    clean(candidate,base)
    git(candidate,"merge-base","--is-ancestor",FIXED["profile_main_commit"],base)
    # Content custody permits a separately reviewed squash/merge base carrying A1.
    # It does not pretend the unlanded A1 commit is already on main.
    for spec in FIXED["a1_record_blobs"]:
        raw = helper.read_main(candidate,base,spec["path"])
        need(raw is not None and len(raw) == spec["bytes"] and sha(raw) == spec["sha256"], "A1_RECORD_CUSTODY")
    log = helper.read_main(candidate,base,FIXED["log"])
    prefix = FIXED["a1_log_prefix"]
    need(log is not None and len(log) >= prefix["bytes"] and
         sha(log[:prefix["bytes"]]) == prefix["sha256"] and log.endswith(b"\n"), "A1_NOTE_PREFIX")
    need(len(log) == bindings["candidate_log_bytes"] and sha(log) == bindings["candidate_log_sha256"], "FIRING_LOG_DRIFT")
    inputs = validate_projection(helper,projection,bindings["projection_sha256"])
    guard = inputs[FIXED["guard"]["path"]]
    # Candidate guard/initializers must also match the qualified fixed-main basis.
    for spec in [FIXED["guard"]] + [{"path":x,"bytes":0,"sha256":sha(b"")} for x in FIXED["initializers"]]:
        value = helper.read_main(candidate,base,spec["path"])
        need(value is not None and len(value) == spec["bytes"] and sha(value) == spec["sha256"], "BASE_GUARD_DRIFT")
    outputs, evidence = {}, []
    for row in FIXED["rows"]:
        path = row["source_path"]
        # Fixed-f05 approval plus positive absence at the ACTUAL firing base.
        need(helper.read_main(candidate,base,path) is None, "FIRING_DESTINATION_PRESENT")
        need(helper.read_main(candidate,FIXED["profile_main_commit"],path) is None, "PROFILE_BASE_ABSENCE")
        source = inputs[path]; profile = inputs[row["profile"]["path"]]
        approval = inputs[row["approval"]["path"]]
        result = helper.render_report(source_bytes=source,profile_bytes=profile,
            approval_bytes=approval,approval_sha256=row["approval"]["sha256"],
            profile_path=row["profile"]["path"],main_bytes=None,guard_bytes=guard,
            packages_init_bytes=b"",spine_init_bytes=b"")
        need(result.consumed_lines == 0 and result.counts == {
            "build_account":row["account_spans"],"cofounder_name":0,
            "email":0,"machine":0,"digest":0}, "RENDER_CONTRACT")
        outputs[path] = (result.data,None)
        evidence.append({"id":row["id"],"source_path":path,"source_commit":FIXED["source_commit"],
            "source_bytes":row["source_bytes"],"source_sha256":row["source_sha256"],
            "profile_sha256":row["profile"]["sha256"],"approval_sha256":row["approval"]["sha256"],
            "output_bytes":len(result.data),"output_sha256":sha(result.data),"counts":result.counts})
    marked = 0
    def public(value):
        nonlocal marked
        if type(value) is dict:
            return {k:public(v) for k,v in value.items()}
        if type(value) is list:
            return [public(v) for v in value]
        if type(value) is int or (type(value) is str and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}",value)):
            raw = str(value).encode()
            transformed = helper.mark_machine(raw)
            marked += transformed != raw
            return transformed.decode()
        return value
    identity = public({"source_commit":FIXED["source_commit"],"source_tree":FIXED["source_tree"],
        "profile_main_commit":FIXED["profile_main_commit"],"actual_candidate_base_commit":base,
        "a1_local_commit":FIXED["a1_local_commit"],"input_manifest_sha256":dispatch_sha,
        "helper_sha256":FIXED["helper"]["sha256"],"guard_sha256":FIXED["guard"]["sha256"],
        "preserved_log_bytes":len(log),"preserved_log_sha256":sha(log),"rows":evidence,
        "remaining_finite_support_reports":4})
    provenance = helper.disclosure({"build_account":0,"cofounder_name":0,"email":0,
        "machine":marked,"digest":0}) + inputs[FIXED["provenance_template"]["path"]] + (
        "```json\n" + json.dumps(identity,sort_keys=True,indent=2,ensure_ascii=False) + "\n```\n").encode()
    pp = FIXED["provenance"]
    need(helper.read_main(candidate,base,pp) is None,"PROVENANCE_PRESENT")
    outputs[pp] = (provenance,None)
    note = ("\n## 2026-10-03: L12-A2 prepared ordinary history copies\n\n"
        "Thirteen pinned S2 Markdown records were prepared with separately reviewed privacy profiles and "
        "detached approvals. A1 record blobs and the complete existing session-note prefix remain exact. "
        "Historical pending labels remain history; four selected support reports remain in L12-B. "
        "This preparation grants no unit/act/floor/clone, held-reader, paid, gate, CI or landing acceptance. "
        "Exact provenance is exchange/RETRIEVABLE-2026-10-03-L12-A2.md; independent outputs, actual complete "
        "review size and later permissions remain owed.\n").encode()
    outputs[FIXED["log"]] = (log+note,log)
    # Generated provenance contains only fixed public labels/paths and typed machine metadata.
    for data in (provenance,note):
        need(b"/Users/" not in data and b"-Users-" not in data,"GENERATED_ACCOUNT")
    # Compile only the qualified guard bytes; helper owns the same authenticated binding.
    namespace = {"__name__":"_l12_a2_generated_guard"}
    exec(compile(guard,"packages/spine/pii.py","exec"),namespace)
    for data in (provenance,note):
        need(not namespace["EMAIL"].search(data),"GENERATED_EMAIL")
        need(all(namespace["ALLOWED_PHONE"].search(m.group()) for m in namespace["PHONE"].finditer(data)),"GENERATED_PHONE")
    need(set(outputs) == {r["source_path"] for r in FIXED["rows"]} | {pp,FIXED["log"]},"FIFTEEN_PATHS")
    patch = b"".join(b"".join(difflib.diff_bytes(difflib.unified_diff,
        (old or b"").splitlines(keepends=True),data.splitlines(keepends=True),
        fromfile=("a/"+path).encode(),tofile=("b/"+path).encode()))
        for path,(data,old) in outputs.items())
    need(len(patch) <= FIXED["cap"],"DIFF_ALONE_OVER_CAP")
    for path,(data,old) in outputs.items():
        helper.current_destination(helper.safe_path(candidate,path,allow_missing=True),old)
    return outputs,{"candidate_paths":15,"in_memory_diff_bytes":len(patch),
        "in_memory_diff_sha256":sha(patch),"provenance_bytes":len(provenance),
        "note_bytes":len(note),"raw_source_bytes":394613,
        "complete_actual_review_size_and_independent_cap_acceptance":"OWED"}

def main():
    completed = []
    try:
        need(sys.flags.isolated == 1 and sys.flags.no_site == 1
             and sys.flags.dont_write_bytecode == 1 and sys.dont_write_bytecode is True,"ISOLATED_STARTUP")
        args = sys.argv[1:]
        need(len(args) == 8 and args[::2] == ["--inputs","--inputs-sha256","--projection","--candidate"],"CLI")
        input_path,input_sha,projection_arg,candidate_arg = args[1::2]
        digest(input_sha)
        ip = Path(input_path)
        need(ip.is_file() and not ip.is_symlink(),"INPUT_MANIFEST")
        raw = ip.read_bytes(); need(sha(raw) == input_sha,"DISPATCH_HASH")
        manifest = strict(raw)
        need(set(manifest) == {"immutable","bindings"} and manifest["immutable"] == FIXED,"MANIFEST_SUBJECT")
        b = manifest["bindings"]
        need(set(b) == BINDING_KEYS,"BINDING_KEYS")
        for key in ("script_sha256","capture_sha256","projection_sha256","candidate_log_sha256"):
            digest(b[key])
        digest(b["candidate_base_commit"],40)
        need(type(b["candidate_log_bytes"]) is int and b["candidate_log_bytes"] >= FIXED["a1_log_prefix"]["bytes"],"LOG_BINDING")
        need(b["custody"] == "ROOT_REVIEWED_FRESH_A2_SINGLE_WRITER_AND_IMMUTABLE_PROJECTION","CUSTODY_UNBOUND")
        need(type(b["invocation"]) is dict and set(b["invocation"]) == {"projection_root","candidate_root","capture_root"},"INVOCATION_KEYS")
        need(type(b["invocation"]["capture_root"]) is str and b["invocation"]["capture_root"].startswith("/private/tmp/libration-l12-a2-copy-"),"CAPTURE_BINDING")
        need(type(b["interpreter_real_path"]) is str and Path(b["interpreter_real_path"]).is_absolute(),"INTERPRETER_UNBOUND")
        for key in ("runtime_timeout_seconds","cleanup_grace_seconds","git_timeout_seconds"):
            need(type(b[key]) is int and b[key] > 0,"RUNTIME_LIMIT_UNBOUND")
        need(b["invocation"] == {"projection_root":projection_arg,"candidate_root":candidate_arg,
             "capture_root":b["invocation"]["capture_root"]},"INVOCATION_BINDING")
        need(sha(Path(__file__).read_bytes()) == b["script_sha256"],"SCRIPT_BINDING")
        candidate,projection = root(candidate_arg),root(projection_arg)
        protected = [root(b[k]) for k in ("protected_a1_root","protected_primary_root")]
        need(candidate != projection and candidate not in projection.parents and projection not in candidate.parents,"ROOT_OVERLAP")
        need(all(candidate != x and x not in candidate.parents and candidate not in x.parents
             and projection != x and x not in projection.parents and projection not in x.parents
             for x in protected),"PROTECTED_ROOT")
        clean(candidate,b["candidate_base_commit"])
        hp = projection / FIXED["helper"]["path"]
        need(hp.is_file() and not hp.is_symlink() and hp.resolve(strict=True) == hp,"HELPER_PATH")
        hraw = hp.read_bytes()
        need(len(hraw) == FIXED["helper"]["bytes"] and sha(hraw) == FIXED["helper"]["sha256"],"HELPER_BYTES")
        helper = load_helper(hraw)
        outputs,measure = prepare(helper,manifest,projection,candidate,input_sha)
        clean(candidate,b["candidate_base_commit"])
        print(json.dumps({"outcome":"validated_unpublished",**measure},sort_keys=True),flush=True)
        for path in [r["source_path"] for r in FIXED["rows"]] + [FIXED["provenance"],FIXED["log"]]:
            data,old = outputs[path]
            helper.publish(helper.safe_path(candidate,path,allow_missing=True),data,old)
            completed.append(path)
            helper.report_success(path,data)
        print(json.dumps({"outcome":"fifteen_paths_published_review_owed","completed":completed},sort_keys=True),flush=True)
        return 0
    except BaseException as exc:
        code = exc.code if hasattr(exc,"code") else str(exc) if isinstance(exc,Stop) else "IO_OR_SETUP_FAILURE"
        print(json.dumps({"outcome":"stopped","code":code,"completed_publications":completed,
            "partial_candidate_accepted":False},sort_keys=True),file=sys.stderr,flush=True)
        return 4 if completed else 2

if __name__ == "__main__":
    raise SystemExit(main())
