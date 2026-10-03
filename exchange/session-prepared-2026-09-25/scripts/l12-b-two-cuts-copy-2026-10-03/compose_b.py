"""UNRUN closed L12 B1/B2 composition. Source approval and separate runtime dispatch owed."""
import sys
if not (sys.flags.isolated == 1 and sys.flags.no_site == 1
        and sys.flags.dont_write_bytecode == 1 and sys.dont_write_bytecode is True):
    sys.stderr.write("B_COMPOSER_STARTUP_REFUSED\n")
    raise SystemExit(2)

import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import types

COMMON = {'version': 1,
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
 'log': 'session/HANDOFF_LOG.md',
 'cap': 800000,
 'a2_record_blobs': [{'path': 'exchange/PROVISIONAL_SETTINGS.md',
                      'bytes': 42315,
                      'sha256': '04714312aae1a99abbf612a4223e967cda55afa9bc0a66fe40da8ddb5f6b7351'},
                     {'path': 'exchange/SETTLEMENT-2026-10-01.md',
                      'bytes': 35207,
                      'sha256': 'ad682ef82e4c0f3d21e317887605ef679f86b9aacb404f6627593b854507eecc'},
                     {'path': 'exchange/SETTLEMENT-REGISTER-2026-10-01.md',
                      'bytes': 102982,
                      'sha256': '20b7dc20dfbcb22e072cd970d82f4b6ad8c673bfd53cae3eab98d3ebaf1e7a61'},
                     {'path': 'exchange/QUESTIONS-RESERVED-2026-10-01.md',
                      'bytes': 39567,
                      'sha256': 'dbc5aadc93253e25fa2542b6253dea534f25249ccfad487bb51849d978b8687f'},
                     {'path': 'exchange/QUESTIONS-SETTLEMENT-2026-10-01.md',
                      'bytes': 78235,
                      'sha256': '9099e8a7ed52d7b16822e90546978604f5a2c6ac871d621b52211864a615f002'},
                     {'path': 'exchange/QUESTIONS-QG1-DELEGATED-RECORD-2026-10-02.md',
                      'bytes': 3941,
                      'sha256': '141cbc1edede3fd7499e11f62e92cd50924831d3d5ee1adcb76b75d91842e279'},
                     {'path': 'exchange/QUESTIONS-GS1-EXACT-BUILD-RETRY-2026-10-02.md',
                      'bytes': 3459,
                      'sha256': 'c3ef2ec0ec88d36eb910cc80a7fc6f9a17191afb829138f1791c019643fb2f35'},
                     {'path': 'exchange/QUESTIONS-INTEGRATION-SYNCHRONIZATION-2026-10-02.md',
                      'bytes': 3710,
                      'sha256': 'd33477295782ae1bef4dee69214cb66fe1c933aff0d50152dc008eb556590ed7'},
                     {'path': 'exchange/session-prepared-2026-09-25/investigations/CODEX-AUDIT-DECISIONS-AND-REMAINING-ACTS-2026-10-02.md',
                      'bytes': 57624,
                      'sha256': '243b5700b42a3b9a9a67174b81e57c5d1c1a13a997675430ffba1f6da4c0250e'},
                     {'path': 'exchange/session-prepared-2026-09-25/investigations/CODEX-AUDIT-CLOSURE-AFTER-R232-PROPOSAL-2026-10-02.md',
                      'bytes': 17751,
                      'sha256': '6b07c375f92f5aaad0fee1ee484300f7c8a8990f0be146143ff4b2acdddc9f75'},
                     {'path': 'exchange/session-prepared-2026-09-25/doors/CODEX-AUDIT-CLOSURE-AFTER-R232-INDEPENDENT-VERDICT-2026-10-02.md',
                      'bytes': 4537,
                      'sha256': '1613ae6b0843f9eaf4a272ab2756cfcee51e083c10a5d89fd12712ef140df969'},
                     {'path': 'exchange/session-prepared-2026-09-25/doors/CODEX-AUDIT-CLOSURE-AFTER-R232-ROOT-ADJUDICATION-2026-10-02.md',
                      'bytes': 4267,
                      'sha256': '4d312bf59c32bf6831b0e713c44b782d58bd6cad15f501e17a3360351575f57f'},
                     {'path': 'exchange/session-prepared-2026-09-25/doors/CODEX-C33-CLOSED-STATUS-RECONCILIATION-2026-10-02.md',
                      'bytes': 2486,
                      'sha256': 'db6195758151af422601b82344a6de72feeed4081e5211dfbd1cda2a9888b705'},
                     {'path': 'exchange/RETRIEVABLE-2026-10-03-L12-A2.md',
                      'bytes': 12585,
                      'sha256': '807bbf1d58ff3a0e63fca647e03443447592ed5838710f45f127649f73464f15'}],
 'a2_log_prefix': {'path': 'session/HANDOFF_LOG.md',
                   'bytes': 130797,
                   'sha256': 'ecb5dcdd63fe26ec44ef45086b997e3638900b859113d537979f21c046146c52'},
 'docket_original': {'path': 'exchange/DOCKET-2026-09-26.md',
                     'bytes': 835473,
                     'sha256': 'd167833ef08f3b7ec9f03044874b674df111373518ae5f53371fcc7dd4c76b68'}}
CUT_SPECIFICATIONS = {'B1': {'cut': 'B1',
        'rows': [{'id': 5,
                  'source_path': 'exchange/DOCKET-2026-09-26.md',
                  'source_bytes': 1159512,
                  'source_sha256': '3afc96ca7cf3e358eed18ec8da0d50158e29d380c8749b7c0eab6204b2d798fd',
                  'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/05-docket.profile.json',
                              'bytes': 3060,
                              'sha256': 'c1f6d38c83645b9af4e99db8ccb22eafc34d20ad9c3699806aa1f8901a788f39'},
                  'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/05-docket.approval.json',
                               'bytes': 654,
                               'sha256': 'c9e316bf488da34fb04a8afa1ff13dc39310a7b7e76440764d60d08ddfc5927b'},
                  'consumed_lines': 1045,
                  'counts': {'build_account': 6,
                             'cofounder_name': 0,
                             'email': 0,
                             'machine': 1,
                             'digest': 0},
                  'main_bytes': 835473,
                  'main_sha256': 'd167833ef08f3b7ec9f03044874b674df111373518ae5f53371fcc7dd4c76b68'}],
        'provenance': 'exchange/RETRIEVABLE-2026-10-03-L12-B1.md',
        'provenance_template': {'path': 'qualified/PROVENANCE-B1-TEMPLATE.md',
                                'bytes': 966,
                                'sha256': '8519ce7ebd90fc736d74c721071859a63d763930e98622c24ade0277861406f6'},
        'remaining_records': 6,
        'projection_payload_count': 9,
        'output_count': 3},
 'B2': {'cut': 'B2',
        'rows': [{'id': 1,
                  'source_path': 'exchange/session-prepared-2026-09-25/doors/CODEX-SETTLEMENT-CLOSURE-STAGE8-DOOR-2026-10-01.md',
                  'source_bytes': 26374,
                  'source_sha256': '8f5f60e2d064f8fb468f77767bd5b22c4a851ad95d6f428230a9d8d907c07f26',
                  'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/01-stage8.profile.json',
                              'bytes': 788,
                              'sha256': '915931d512b03cd14cf1519005abc746d3c4296337635d237a01fa1191f1a90e'},
                  'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/01-stage8.approval.json',
                               'bytes': 656,
                               'sha256': '34ce27b3f6886d904a66e3cabd46fa3ef523699126160b46272d592133186cbc'},
                  'consumed_lines': 0,
                  'counts': {'build_account': 0,
                             'cofounder_name': 0,
                             'email': 0,
                             'machine': 0,
                             'digest': 0},
                  'main_bytes': None,
                  'main_sha256': None},
                 {'id': 2,
                  'source_path': 'exchange/session-prepared-2026-09-25/doors/CODEX-COMPOSITE-SEMANTIC-PART01-DOOR-2026-10-01.md',
                  'source_bytes': 23319,
                  'source_sha256': 'bdcea4df4734468ef229077890cd57de438ba1d64e4bb3022228c815574a9e41',
                  'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/02-composite-part01.profile.json',
                              'bytes': 788,
                              'sha256': '9b5383906d5344e095e34efa234dd9948ffeafe16a81e5f317b587ab86fee129'},
                  'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/02-composite-part01.approval.json',
                               'bytes': 666,
                               'sha256': '6274c1aca9675a533f856a1d76cd0c66dc9a269707890ba88620e26cc55ed8e1'},
                  'consumed_lines': 0,
                  'counts': {'build_account': 0,
                             'cofounder_name': 0,
                             'email': 0,
                             'machine': 0,
                             'digest': 0},
                  'main_bytes': None,
                  'main_sha256': None},
                 {'id': 3,
                  'source_path': 'exchange/session-prepared-2026-09-25/doors/CODEX-COMPOSITE-SEMANTIC-PART02-DOOR-2026-10-01.md',
                  'source_bytes': 39153,
                  'source_sha256': '278e1dfc408fb4c7d5ce153d56068ee10453e928d7098fa452a64732ed83ecaa',
                  'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/03-composite-part02.profile.json',
                              'bytes': 926,
                              'sha256': 'd45d9bd5146cd404b733d584b8c1d04dcbb6dc9030e5fadff3994a9f0ac56afb'},
                  'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/03-composite-part02.approval.json',
                               'bytes': 666,
                               'sha256': '91c39f143cc2f7ffa30ab3ac6e6ee7e52b6707c3663cb82ae88aabfdab316ac9'},
                  'consumed_lines': 0,
                  'counts': {'build_account': 1,
                             'cofounder_name': 0,
                             'email': 0,
                             'machine': 0,
                             'digest': 0},
                  'main_bytes': None,
                  'main_sha256': None},
                 {'id': 4,
                  'source_path': 'exchange/session-prepared-2026-09-25/doors/CODEX-COMPOSITE-SEMANTIC-PART03-DOOR-2026-10-01.md',
                  'source_bytes': 39920,
                  'source_sha256': '929a8ee9254dbb304dedc645de66ea14a9a9135e71450bab5c14045e6698527c',
                  'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/04-composite-part03.profile.json',
                              'bytes': 926,
                              'sha256': '9a2627639bf27d2e1631367caa2312b9d552871b11295bad3bbb6ac98f05b62b'},
                  'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/04-composite-part03.approval.json',
                               'bytes': 666,
                               'sha256': '6da4c4baef93d358f08a5f5656f04d8c79b7786519d1734c7254b593e01ba913'},
                  'consumed_lines': 0,
                  'counts': {'build_account': 1,
                             'cofounder_name': 0,
                             'email': 0,
                             'machine': 0,
                             'digest': 0},
                  'main_bytes': None,
                  'main_sha256': None},
                 {'id': 6,
                  'source_path': 'exchange/HANDOFF-2026-10-01-usage-limit-stop.md',
                  'source_bytes': 202493,
                  'source_sha256': 'e9224418f6ba77749d08668cfd072ce45d715da6eff6ed9bc41cfc7952361760',
                  'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/06-usage-handoff.profile.json',
                              'bytes': 2156,
                              'sha256': 'aad9bb62d5ce53f34c3b2e58b780313330abe50f272b7457abc618b4125dd091'},
                  'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/06-usage-handoff.approval.json',
                               'bytes': 617,
                               'sha256': '8e7d3bca3941ff5af778302f2fc7eef367056d4115b7bf7fcf3a8ed926e5bc12'},
                  'consumed_lines': 0,
                  'counts': {'build_account': 9,
                             'cofounder_name': 0,
                             'email': 0,
                             'machine': 0,
                             'digest': 1},
                  'main_bytes': None,
                  'main_sha256': None},
                 {'id': 7,
                  'source_path': 'exchange/session-prepared-2026-09-25/investigations/CODEX-INTEGRATION-FIRST-BOUNDED-INVENTORY-2026-10-02.md',
                  'source_bytes': 9831,
                  'source_sha256': '6732ea7368cdbecfd4f3da878c1b00aae40e8839e23ee6fb2a6c506a79e242d4',
                  'profile': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/07-integration-inventory.profile.json',
                              'bytes': 954,
                              'sha256': 'a2fd82915b5f12edf1368d30569d34dce05a49b05cc6eefda7fd0f3db9f61471'},
                  'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-b-2026-10-03/07-integration-inventory.approval.json',
                               'bytes': 685,
                               'sha256': 'a63a6a543e860672770435819caa87761142d22ee6aa906695d44729dd0bbdc2'},
                  'consumed_lines': 0,
                  'counts': {'build_account': 1,
                             'cofounder_name': 0,
                             'email': 0,
                             'machine': 0,
                             'digest': 0},
                  'main_bytes': None,
                  'main_sha256': None}],
        'provenance': 'exchange/RETRIEVABLE-2026-10-03-L12-B2.md',
        'provenance_template': {'path': 'qualified/PROVENANCE-B2-TEMPLATE.md',
                                'bytes': 966,
                                'sha256': 'd5bc837c012b255ce4ec7ae3e9c116efe5de07bc7632f6b458da33f28b4c0eed'},
        'remaining_records': 0,
        'projection_payload_count': 24,
        'output_count': 8}}
CUTS = {name:{**COMMON,**spec} for name,spec in CUT_SPECIFICATIONS.items()}
FIXED = None
BINDING_KEYS = {'projection_sha256', 'candidate_log_sha256', 'capture_sha256', 'candidate_base_commit', 'invocation', 'script_sha256', 'candidate_log_bytes', 'custody', 'cleanup_grace_seconds', 'runtime_timeout_seconds', 'protected_a1_root', 'protected_primary_root', 'protected_a2_root', 'accepted_a2_base_commit', 'accepted_b1_base_commit', 'b1_receipt', 'interpreter_real_path', 'git_timeout_seconds'}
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
    name = "_l12_b_authenticated_copier"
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
    need(len(out) == FIXED["projection_payload_count"], "INPUT_SET")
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
    for spec in FIXED["a1_record_blobs"] + FIXED["a2_record_blobs"]:
        raw = helper.read_main(candidate,base,spec["path"])
        need(raw is not None and len(raw) == spec["bytes"] and sha(raw) == spec["sha256"], "PRESERVED_RECORD_CUSTODY")
    log = helper.read_main(candidate,base,FIXED["log"])
    for prefix in (FIXED["a1_log_prefix"], FIXED["a2_log_prefix"]):
        need(log is not None and len(log) >= prefix["bytes"] and
             sha(log[:prefix["bytes"]]) == prefix["sha256"] and log.endswith(b"\n"), "PRESERVED_NOTE_PREFIX")
    git(candidate,"merge-base","--is-ancestor",bindings["accepted_a2_base_commit"],base)
    if FIXED["cut"] == "B2":
        git(candidate,"merge-base","--is-ancestor",bindings["accepted_b1_base_commit"],base)
        receipt = bindings["b1_receipt"]
        for spec in receipt["outputs"]:
            value = helper.read_main(candidate,base,spec["path"])
            need(value is not None and len(value) == spec["bytes"] and sha(value) == spec["sha256"],"B1_OUTPUT_CUSTODY")
        prefix = receipt["log_prefix"]
        need(len(log) >= prefix["bytes"] and sha(log[:prefix["bytes"]]) == prefix["sha256"],"B1_NOTE_PREFIX")
        docket = helper.read_main(candidate,base,FIXED["docket_original"]["path"])
        original = FIXED["docket_original"]
        need(len(docket) >= original["bytes"] and sha(docket[:original["bytes"]]) == original["sha256"],"ORIGINAL_DOCKET_PREFIX")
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
        original_main = helper.read_main(candidate,FIXED["profile_main_commit"],path)
        current_main = helper.read_main(candidate,base,path)
        if FIXED["cut"] == "B1":
            need(original_main is not None and len(original_main) == row["main_bytes"]
                 and sha(original_main) == row["main_sha256"],"DOCKET_ORIGINAL_MAIN")
            need(current_main == original_main,"DOCKET_FIRING_HISTORY_DRIFT")
        else:
            need(original_main is None and current_main is None,"FIRING_DESTINATION_PRESENT")
        source = inputs[path]; profile = inputs[row["profile"]["path"]]
        approval = inputs[row["approval"]["path"]]
        result = helper.render_report(source_bytes=source,profile_bytes=profile,
            approval_bytes=approval,approval_sha256=row["approval"]["sha256"],
            profile_path=row["profile"]["path"],main_bytes=current_main,guard_bytes=guard,
            packages_init_bytes=b"",spine_init_bytes=b"")
        need(result.consumed_lines == row["consumed_lines"] and result.counts == row["counts"],"RENDER_CONTRACT")
        if FIXED["cut"] == "B1":
            need(len(b"".join(source.splitlines(keepends=True)[:result.consumed_lines])) == 834658,
                 "DOCKET_CONSUMED_BOUNDARY")
            need(result.data.startswith(current_main),"DOCKET_PREFIX_CHANGED")
        outputs[path] = (result.data,current_main)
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
        "cut":FIXED["cut"],"remaining_B_records":FIXED["remaining_records"]})
    provenance = helper.disclosure({"build_account":0,"cofounder_name":0,"email":0,
        "machine":marked,"digest":0}) + inputs[FIXED["provenance_template"]["path"]] + (
        "```json\n" + json.dumps(identity,sort_keys=True,indent=2,ensure_ascii=False) + "\n```\n").encode()
    pp = FIXED["provenance"]
    need(helper.read_main(candidate,base,pp) is None,"PROVENANCE_PRESENT")
    outputs[pp] = (provenance,None)
    note = ("\n## 2026-10-03: L12-"+FIXED["cut"]+" ordinary record copies\n\n"
        "The exact closed "+FIXED["cut"]+" cut preserves prior A1/A2 record bytes, the complete existing "
        "session-note prefix and original main docket history. Seven selected B records are split as "
        "B1 docket and B2 six new records; historical statuses remain history. This local copy grants "
        "no held-reader, unit/act/floor/clone, provider/paid, gate, CI, raw archive or landing acceptance. "
        "Exact provenance is "+FIXED["provenance"]+"; independent output and full review-size judgments remain owed.\n").encode()
    outputs[FIXED["log"]] = (log+note,log)
    # Generated provenance contains only fixed public labels/paths and typed machine metadata.
    for data in (provenance,note):
        need(b"/Users/" not in data and b"-Users-" not in data,"GENERATED_ACCOUNT")
    # Compile only the qualified guard bytes; helper owns the same authenticated binding.
    namespace = {"__name__":"_l12_b_generated_guard"}
    exec(compile(guard,"packages/spine/pii.py","exec"),namespace)
    for data in (provenance,note):
        need(not namespace["EMAIL"].search(data),"GENERATED_EMAIL")
        need(all(namespace["ALLOWED_PHONE"].search(m.group()) for m in namespace["PHONE"].finditer(data)),"GENERATED_PHONE")
    need(set(outputs) == {r["source_path"] for r in FIXED["rows"]} | {pp,FIXED["log"]},"CLOSED_OUTPUT_PATHS")
    patch = b"".join(b"".join(difflib.diff_bytes(difflib.unified_diff,
        (old or b"").splitlines(keepends=True),data.splitlines(keepends=True),
        fromfile=("a/"+path).encode(),tofile=("b/"+path).encode()))
        for path,(data,old) in outputs.items())
    need(len(patch) <= FIXED["cap"],"DIFF_ALONE_OVER_CAP")
    for path,(data,old) in outputs.items():
        helper.current_destination(helper.safe_path(candidate,path,allow_missing=True),old)
    return outputs,{"candidate_paths":FIXED["output_count"],"in_memory_diff_bytes":len(patch),
        "in_memory_diff_sha256":sha(patch),"provenance_bytes":len(provenance),
        "note_bytes":len(note),"raw_source_bytes":sum(r["source_bytes"] for r in FIXED["rows"]),
        "complete_actual_review_size_and_independent_cap_acceptance":"OWED"}

def main():
    global FIXED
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
        need(type(manifest) is dict and set(manifest) == {"immutable","bindings"}
             and type(manifest["immutable"]) is dict,"MANIFEST_SUBJECT")
        cut = manifest["immutable"].get("cut")
        need(type(cut) is str and cut in CUTS,"CLOSED_CUT")
        FIXED = CUTS[cut]
        need(manifest["immutable"] == FIXED,"MANIFEST_SUBJECT")
        b = manifest["bindings"]
        need(set(b) == BINDING_KEYS,"BINDING_KEYS")
        for key in ("script_sha256","capture_sha256","projection_sha256","candidate_log_sha256"):
            digest(b[key])
        digest(b["candidate_base_commit"],40)
        need(type(b["candidate_log_bytes"]) is int and b["candidate_log_bytes"] >= FIXED["a1_log_prefix"]["bytes"],"LOG_BINDING")
        digest(b["accepted_a2_base_commit"],40)
        if cut == "B1":
            need(b["accepted_b1_base_commit"] is None and b["b1_receipt"] is None,"B1_RECEIPT_SCOPE")
        else:
            digest(b["accepted_b1_base_commit"],40)
            receipt = b["b1_receipt"]
            need(type(receipt) is dict and set(receipt) == {"outputs","log_prefix"},"B1_RECEIPT_UNBOUND")
            need(type(receipt["outputs"]) is list and len(receipt["outputs"]) == 2,"B1_RECEIPT_OUTPUTS")
            expected_receipt_paths = ["exchange/DOCKET-2026-09-26.md",CUTS["B1"]["provenance"]]
            for spec,expected_path in zip(receipt["outputs"],expected_receipt_paths):
                need(type(spec) is dict and set(spec) == {"path","bytes","sha256"}
                     and spec["path"] == expected_path and type(spec["bytes"]) is int
                     and spec["bytes"] > 0,"B1_RECEIPT_OUTPUT")
                digest(spec["sha256"])
            spec = receipt["log_prefix"]
            need(type(spec) is dict and set(spec) == {"path","bytes","sha256"}
                 and spec["path"] == FIXED["log"] and type(spec["bytes"]) is int
                 and spec["bytes"] >= FIXED["a2_log_prefix"]["bytes"],"B1_RECEIPT_LOG")
            digest(spec["sha256"])
        need(b["custody"] == "ROOT_REVIEWED_FRESH_"+cut+"_SINGLE_WRITER_AND_IMMUTABLE_PROJECTION","CUSTODY_UNBOUND")
        need(type(b["invocation"]) is dict and set(b["invocation"]) == {"projection_root","candidate_root","capture_root"},"INVOCATION_KEYS")
        need(type(b["invocation"]["capture_root"]) is str and b["invocation"]["capture_root"].startswith("/private/tmp/libration-l12-"+cut.lower()+"-copy-"),"CAPTURE_BINDING")
        need(type(b["interpreter_real_path"]) is str and Path(b["interpreter_real_path"]).is_absolute(),"INTERPRETER_UNBOUND")
        for key in ("runtime_timeout_seconds","cleanup_grace_seconds","git_timeout_seconds"):
            need(type(b[key]) is int and b[key] > 0,"RUNTIME_LIMIT_UNBOUND")
        need(b["invocation"] == {"projection_root":projection_arg,"candidate_root":candidate_arg,
             "capture_root":b["invocation"]["capture_root"]},"INVOCATION_BINDING")
        need(sha(Path(__file__).read_bytes()) == b["script_sha256"],"SCRIPT_BINDING")
        candidate,projection = root(candidate_arg),root(projection_arg)
        protected = [root(b[k]) for k in ("protected_a1_root","protected_a2_root","protected_primary_root")]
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
        print(json.dumps({"outcome":"closed_cut_paths_published_review_owed","completed":completed},sort_keys=True),flush=True)
        return 0
    except BaseException as exc:
        code = exc.code if hasattr(exc,"code") else str(exc) if isinstance(exc,Stop) else "IO_OR_SETUP_FAILURE"
        print(json.dumps({"outcome":"stopped","code":code,"completed_publications":completed,
            "partial_candidate_accepted":False},sort_keys=True),file=sys.stderr,flush=True)
        return 4 if completed else 2

if __name__ == "__main__":
    raise SystemExit(main())
