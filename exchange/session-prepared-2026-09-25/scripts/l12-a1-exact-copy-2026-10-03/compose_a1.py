"""Single-use L12-A1 command. Source review and explicit runtime dispatch remain owed."""
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import types

FIXED = {'version': 1, 'source_commit': '97eb8baaa0a65d4dc6892099b3e38e79ea8b8dca', 'source_tree': '43b479a3d433fba137c6f11f8ebf6cd2d01f35c7', 'main_commit': 'f05c1bc6be77437b03643cf3e9b7aac83a8eb36b', 'rows': [{'id': 1, 'source_path': 'exchange/RULINGS_2026-09-30.md', 'source_bytes': 190091, 'source_sha256': 'b708095c4fe0670c4556560246f85c9536dfed9644454461205bb5d1d3d79524', 'profile': {'profile_path': 'exchange/session-prepared-2026-09-25/profiles/l12-a1-2026-10-03/01-rulings.profile.json', 'bytes': 1417, 'sha256': 'ce32cc734e6cb2ec24a0d7e43f1097a6ecd269d48417936fc3f5860be2a06aa5'}, 'main': {'commit': 'f05c1bc6be77437b03643cf3e9b7aac83a8eb36b', 'blob_sha256': '89b225a1b88407889b047dada3bd0825b9ec3356f72bb7777a074cf909c02b07', 'absent': False}, 'spans': [{'class': 'build_account', 'form': 'home_prefix', 'line': 591, 'start_byte': 52, 'end_byte': 72}, {'class': 'build_account', 'form': 'home_prefix', 'line': 616, 'start_byte': 52, 'end_byte': 72}, {'class': 'build_account', 'form': 'home_prefix', 'line': 641, 'start_byte': 52, 'end_byte': 72}, {'class': 'build_account', 'form': 'home_prefix', 'line': 861, 'start_byte': 63, 'end_byte': 83}, {'class': 'build_account', 'form': 'home_prefix', 'line': 1014, 'start_byte': 35, 'end_byte': 55}], 'history': {'consumed_lines': 296, 'source_boundary_bytes': 57391, 'main_bytes': 57391, 'main_sha256': '89b225a1b88407889b047dada3bd0825b9ec3356f72bb7777a074cf909c02b07', 'unique_alignment_completions': 1, 'all_required_transformations_in_history': 0, 'disclosures': [], 'render_called': False}, 'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a1-2026-10-03/01-rulings.approval.json', 'bytes': 655, 'sha256': 'b70101fc73ffe7a91213d5a602e7d2623ce0547018aa32e4d15bb976eaab14c8'}}, {'id': 2, 'source_path': 'exchange/PRESUMED_RULINGS.md', 'source_bytes': 802646, 'source_sha256': '490526552f063df59d51f2d30386baecd5dbf13d75fcc75389c65e849695bddb', 'profile': {'profile_path': 'exchange/session-prepared-2026-09-25/profiles/l12-a1-2026-10-03/02-presumed.profile.json', 'bytes': 1023, 'sha256': '88ad02726c7f7f02e0aadf1ed8ce4bc81be778a695eb92df81ccb537e1aef03d'}, 'main': {'commit': 'f05c1bc6be77437b03643cf3e9b7aac83a8eb36b', 'blob_sha256': 'b357b7f2246492cc4d7065d28ecb73fcc82bb61dca539cff6bd9512764df559e', 'absent': False}, 'spans': [{'class': 'build_account', 'form': 'home_prefix', 'line': 2693, 'start_byte': 53, 'end_byte': 73}], 'history': {'consumed_lines': 1921, 'source_boundary_bytes': 533149, 'main_bytes': 533149, 'main_sha256': 'b357b7f2246492cc4d7065d28ecb73fcc82bb61dca539cff6bd9512764df559e', 'unique_alignment_completions': 1, 'all_required_transformations_in_history': 0, 'disclosures': [{'start_byte': 98573, 'end_byte': 98951, 'sha256': '1974d4a2be09b6d3ed39b0471858b4d1b81e582fdec57fb78a17ace8d6bacb7d'}], 'render_called': False}, 'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a1-2026-10-03/02-presumed.approval.json', 'bytes': 654, 'sha256': '7800e520b8cc0b785253aad301951dec5222f1a801a73f2051356c9b54250ba6'}}, {'id': 3, 'source_path': 'exchange/FOUNDER-RELEASES-Q33-Q35-Q38-2026-10-03.md', 'source_bytes': 19599, 'source_sha256': '6ca67f92ee3532b89c527cb74c055088a0062a2d5e48a411e77eca0bfe76314c', 'profile': {'profile_path': 'exchange/session-prepared-2026-09-25/profiles/l12-a1-2026-10-03/03-releases.profile.json', 'bytes': 1669, 'sha256': '085a7ef2825940de909c280ad7b86286be5a8772fba21c6ab204b44bb7688a34'}, 'main': {'commit': 'f05c1bc6be77437b03643cf3e9b7aac83a8eb36b', 'blob_sha256': None, 'absent': True}, 'spans': [{'class': 'build_account', 'form': 'home_prefix', 'line': 41, 'start_byte': 22, 'end_byte': 42}, {'class': 'build_account', 'form': 'home_prefix', 'line': 71, 'start_byte': 210, 'end_byte': 230}, {'class': 'build_account', 'form': 'home_prefix', 'line': 75, 'start_byte': 35, 'end_byte': 55}, {'class': 'build_account', 'form': 'home_prefix', 'line': 90, 'start_byte': 53, 'end_byte': 73}, {'class': 'build_account', 'form': 'home_prefix', 'line': 102, 'start_byte': 21, 'end_byte': 41}, {'class': 'build_account', 'form': 'home_prefix', 'line': 120, 'start_byte': 0, 'end_byte': 20}, {'class': 'build_account', 'form': 'home_prefix', 'line': 133, 'start_byte': 19, 'end_byte': 39}], 'history': None, 'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a1-2026-10-03/03-releases.approval.json', 'bytes': 615, 'sha256': '1662b9418e8c655633b29269a91c8058dd76b99c1e98731953a79f05b25fc877'}}, {'id': 4, 'source_path': 'exchange/QUESTIONS-DL1-HELD-CHECKER-READS-2026-10-03.md', 'source_bytes': 3494, 'source_sha256': 'd5b22d4f84a291505812b38f3a042bafd341d5c6ad79f21caf97afa0ab260227', 'profile': {'profile_path': 'exchange/session-prepared-2026-09-25/profiles/l12-a1-2026-10-03/04-q39-markdown.profile.json', 'bytes': 851, 'sha256': 'd3056b9bd91c9a275cd54cb0a031527d5cdf008816cfc087c8ddd355491ca42a'}, 'main': {'commit': 'f05c1bc6be77437b03643cf3e9b7aac83a8eb36b', 'blob_sha256': None, 'absent': True}, 'spans': [{'class': 'build_account', 'form': 'home_prefix', 'line': 11, 'start_byte': 42, 'end_byte': 62}], 'history': None, 'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a1-2026-10-03/04-q39-markdown.approval.json', 'bytes': 623, 'sha256': '15609ab1969761839b5f1f86df04e6ac1d9def35757f75ee045b6afb17852741'}}, {'id': 5, 'source_path': 'exchange/QUESTIONS-DL1-HELD-CHECKER-READS-2026-10-03.json', 'source_bytes': 3473, 'source_sha256': 'dc5feb59322371d8ce99f31cfda37e4fd6bd65436ba6e2b61724c62d20da2d7c', 'profile': {'profile_path': 'exchange/session-prepared-2026-09-25/profiles/l12-a1-2026-10-03/05-q39-json.profile.json', 'bytes': 856, 'sha256': '29b3b5747f48d9fb62fc3a9f701ac678eafb04203880fa1fd3f813488c1c4ace'}, 'main': {'commit': 'f05c1bc6be77437b03643cf3e9b7aac83a8eb36b', 'blob_sha256': None, 'absent': True}, 'spans': [{'class': 'build_account', 'form': 'home_prefix', 'line': 4, 'start_byte': 757, 'end_byte': 777}], 'history': None, 'approval': {'path': 'exchange/session-prepared-2026-09-25/profiles/l12-a1-2026-10-03/05-q39-json.approval.json', 'bytes': 621, 'sha256': '3e9092adb595cb7726eb62feb0fc36633906c15dc78a6d9d1a86f0d513799053'}}], 'helper': {'path': 'qualified/copy_public_report.py', 'bytes': 24646, 'sha256': '846893eeb8c92af755d907565d67f74082e673bcbac1b56168cb66761625426b'}, 'interface': {'path': 'qualified/INTERFACE.md', 'bytes': 9559, 'sha256': 'ad8ed448300027f11ad9353506eeb411f7c1b7d7854da17718e2cab7cbafcf0c'}, 'guard': {'path': 'packages/spine/pii.py', 'bytes': 12848, 'sha256': 'a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e'}, 'initializers': ['packages/__init__.py', 'packages/spine/__init__.py'], 'provenance': 'exchange/RETRIEVABLE-2026-10-03-L12-A1.md', 'log': {'path': 'session/HANDOFF_LOG.md', 'bytes': 129698, 'sha256': '4ea645e01ed5819e58cac0707f68c4d0984733d6056ffa4077149404743e6813'}, 'remaining_support': [{'part': 'L12-A2', 'path': 'exchange/session-prepared-2026-09-25/investigations/CODEX-AUDIT-DECISIONS-AND-REMAINING-ACTS-2026-10-02.md', 'bytes': 57506, 'sha256': '1e8f8bdcf6b3abd05daf8f4e63b6b327b6a9fb0ee373f5adbc5ddf4fcd750fb1'}, {'part': 'L12-A2', 'path': 'exchange/session-prepared-2026-09-25/investigations/CODEX-AUDIT-CLOSURE-AFTER-R232-PROPOSAL-2026-10-02.md', 'bytes': 17481, 'sha256': 'e9df96f11d19f139b4545becf8233153fa17c243638a28e3c1323f06e1da5608'}, {'part': 'L12-A2', 'path': 'exchange/session-prepared-2026-09-25/doors/CODEX-AUDIT-CLOSURE-AFTER-R232-INDEPENDENT-VERDICT-2026-10-02.md', 'bytes': 4537, 'sha256': '1613ae6b0843f9eaf4a272ab2756cfcee51e083c10a5d89fd12712ef140df969'}, {'part': 'L12-A2', 'path': 'exchange/session-prepared-2026-09-25/doors/CODEX-AUDIT-CLOSURE-AFTER-R232-ROOT-ADJUDICATION-2026-10-02.md', 'bytes': 4267, 'sha256': '4d312bf59c32bf6831b0e713c44b782d58bd6cad15f501e17a3360351575f57f'}, {'part': 'L12-A2', 'path': 'exchange/session-prepared-2026-09-25/doors/CODEX-C33-CLOSED-STATUS-RECONCILIATION-2026-10-02.md', 'bytes': 2486, 'sha256': 'db6195758151af422601b82344a6de72feeed4081e5211dfbd1cda2a9888b705'}, {'part': 'L12-B', 'path': 'exchange/session-prepared-2026-09-25/doors/CODEX-SETTLEMENT-CLOSURE-STAGE8-DOOR-2026-10-01.md', 'bytes': 26374, 'sha256': '8f5f60e2d064f8fb468f77767bd5b22c4a851ad95d6f428230a9d8d907c07f26'}, {'part': 'L12-B', 'path': 'exchange/session-prepared-2026-09-25/doors/CODEX-COMPOSITE-SEMANTIC-PART01-DOOR-2026-10-01.md', 'bytes': 23319, 'sha256': 'bdcea4df4734468ef229077890cd57de438ba1d64e4bb3022228c815574a9e41'}, {'part': 'L12-B', 'path': 'exchange/session-prepared-2026-09-25/doors/CODEX-COMPOSITE-SEMANTIC-PART02-DOOR-2026-10-01.md', 'bytes': 39153, 'sha256': '278e1dfc408fb4c7d5ce153d56068ee10453e928d7098fa452a64732ed83ecaa'}, {'part': 'L12-B', 'path': 'exchange/session-prepared-2026-09-25/doors/CODEX-COMPOSITE-SEMANTIC-PART03-DOOR-2026-10-01.md', 'bytes': 39920, 'sha256': '929a8ee9254dbb304dedc645de66ea14a9a9135e71450bab5c14045e6698527c'}], 'cap': 800000}

class Stop(Exception):
    pass

def need(condition, code):
    if not condition:
        raise Stop(code)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def strict_json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            need(key not in result, "DUPLICATE_KEY")
            result[key] = value
        return result
    return json.loads(raw.decode("utf-8"), object_pairs_hook=pairs,
        parse_constant=lambda _: (_ for _ in ()).throw(Stop("JSON_CONSTANT")))

def digest(value):
    need(type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value), "UNBOUND_OR_BAD_DIGEST")

def root(value):
    path = Path(value)
    need(path.is_absolute() and path.is_dir() and not path.is_symlink() and
         path == path.resolve(strict=True), "ROOT_CUSTODY")
    return path

def git(candidate, *arguments):
    env = {"PATH":"/usr/bin:/bin", "LC_ALL":"C", "GIT_CONFIG_NOSYSTEM":"1",
           "GIT_CONFIG_GLOBAL":"/dev/null", "GIT_NO_REPLACE_OBJECTS":"1",
           "GIT_OPTIONAL_LOCKS":"0", "GIT_NO_LAZY_FETCH":"1", "GIT_ALLOW_PROTOCOL":""}
    result = subprocess.run(["/usr/bin/git", "-c", "protocol.allow=never", "-c",
        "core.fsmonitor=false", "-C", str(candidate), *arguments],
        capture_output=True, env=env, check=False)
    need(result.returncode == 0, "CANDIDATE_GIT")
    return result.stdout

def clean_base(candidate):
    need(git(candidate,"rev-parse","--verify","HEAD").strip() == FIXED["main_commit"].encode(), "CANDIDATE_HEAD")
    need(git(candidate,"status","--porcelain=v1","--untracked-files=all","--ignore-submodules=all") == b"",
         "CANDIDATE_DIRTY")

def load_helper(raw):
    # Only these authenticated raw bytes, never pyc/package discovery or borrowing.
    name = "_l12_a1_authenticated_copier"
    need(name not in sys.modules, "HELPER_NAMESPACE")
    module = types.ModuleType(name)
    module.__file__ = FIXED["helper"]["path"]
    sys.modules[name] = module  # required by dataclasses for this fresh module.
    try:
        exec(compile(raw,module.__file__,"exec"),module.__dict__)
    except BaseException:
        del sys.modules[name]
        raise
    return module

def one_json_change(old,new,account):
    need(type(old) is type(new), "JSON_STRUCTURE")
    if type(old) is dict:
        need(list(old) == list(new), "JSON_KEYS_ORDER")
        return sum(one_json_change(old[k],new[k],account) for k in old)
    if type(old) is list:
        need(len(old) == len(new), "JSON_LIST")
        return sum(one_json_change(a,b,account) for a,b in zip(old,new))
    if old == new:
        return 0
    need(type(old) is str and old.count(account) == 1 and new == old.replace(account,"~",1), "JSON_VALUE")
    return 1

def prepare(helper,manifest,dispatch_hash,projection,candidate):
    closure, inputs = [], []
    def read(path,size,identity):
        raw = helper.safe_path(projection,path).read_bytes()
        need(len(raw) == size and sha(raw) == identity, "INPUT_BYTES")
        closure.append({"path":path,"bytes":len(raw),"sha256":sha(raw)})
        return raw
    # Read/authenticate the complete finite projection before rendering.
    for name in ("helper","interface"):
        x=FIXED[name]; read(x["path"],x["bytes"],x["sha256"])
    for row in FIXED["rows"]:
        s=read(row["source_path"],row["source_bytes"],row["source_sha256"])
        p=row["profile"]; a=row["approval"]
        inputs.append((s,read(p["profile_path"],p["bytes"],p["sha256"]),read(a["path"],a["bytes"],a["sha256"])))
    raw_closure=(json.dumps(closure,sort_keys=True,separators=(",",":"))+"\n").encode()
    need(sha(raw_closure) == manifest["bindings"]["projection_sha256"], "PROJECTION_BINDING")
    guard=helper.safe_path(candidate,FIXED["guard"]["path"]).read_bytes()
    need(len(guard) == FIXED["guard"]["bytes"] and sha(guard) == FIXED["guard"]["sha256"], "GUARD_BYTES")
    inits=[helper.safe_path(candidate,p).read_bytes() for p in FIXED["initializers"]]
    need(inits == [b"",b""], "INITIALIZER_BYTES")
    outputs,evidence,header={},[],None
    for row,(s,p,a) in zip(FIXED["rows"],inputs):
        path=row["source_path"]
        old=helper.read_main(candidate,FIXED["main_commit"],path)
        expected=row["main"]["blob_sha256"]
        need((old is None and expected is None) or (old is not None and sha(old) == expected), "MAIN_IDENTITY")
        helper.current_destination(helper.safe_path(candidate,path,allow_missing=True),old)
        result=helper.render_report(source_bytes=s,profile_bytes=p,approval_bytes=a,
            approval_sha256=row["approval"]["sha256"],profile_path=row["profile"]["profile_path"],
            main_bytes=old,guard_bytes=guard,packages_init_bytes=inits[0],spine_init_bytes=inits[1])
        counts={"build_account":len(row["spans"]),"cofounder_name":0,"email":0,"machine":0,"digest":0}
        consumed=row["history"]["consumed_lines"] if row["history"] else 0
        need(result.counts == counts and result.consumed_lines == consumed, "RENDER_CARDINALITY")
        need(old is None or result.data.startswith(old), "IMMUTABLE_PREFIX")
        data=result.data
        if row["id"] == 5:
            need(old is None and consumed == 0 and counts == {"build_account":1,"cofounder_name":0,
                 "email":0,"machine":0,"digest":0}, "JSON_SCOPE")
            e=row["spans"][0]; lines=s.splitlines(keepends=True)
            start=sum(map(len,lines[:e["line"]-1]))+e["start_byte"]
            end=start+e["end_byte"]-e["start_byte"]
            need(helper.account_replacement(e,lines[e["line"]-1],e["start_byte"],e["end_byte"]) == b"~",
                 "JSON_REPLACEMENT")
            data=s[:start]+b"~"+s[end:]; header=helper.disclosure(counts)
            need(result.data == header+data, "JSON_H_PLUS_T")
            need(one_json_change(helper.parse_json(s),helper.parse_json(data),s[start:end].decode()) == 1,
                 "JSON_SINGLE_STRING_CHANGE")
        data.decode("utf-8")
        outputs[path]=(data,old)
        evidence.append({"path":path,"raw_source_bytes":len(s),"raw_source_sha256":sha(s),
            "main_bytes":None if old is None else len(old),"main_sha256":None if old is None else sha(old),
            "profile_path":row["profile"]["profile_path"],"profile_sha256":sha(p),
            "approval_path":row["approval"]["path"],"approval_sha256":sha(a),
            "output_bytes":len(data),"output_sha256":sha(data),"consumed_lines":consumed,
            "source_boundary_bytes":row["history"]["source_boundary_bytes"] if row["history"] else 0,
            "historical_disclosures":row["history"]["disclosures"] if row["history"] else [],"counts":counts})
    need(header is not None, "JSON_HEADER_MISSING")
    g=helper.load_guard(guard,*inits)
    marked=0
    def machine(value):
        nonlocal marked
        need(type(value) is int or (type(value) is str and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}",value)),
             "GENERATED_MACHINE_ORIGIN")
        raw=str(value).encode("ascii"); edits=[]
        for h in g["PHONE"].finditer(raw):
            if not g["ALLOWED_PHONE"].search(h.group()):
                edits.append((h.start(),h.end(),helper.mark_machine(h.group()))); marked+=1
        return helper.patch(raw,list(range(len(raw))),edits)[0].decode("utf-8")
    def public(value):
        if type(value) is dict:
            return {k:public(v) for k,v in value.items()}
        if type(value) is list:
            return [public(v) for v in value]
        if type(value) is int or (type(value) is str and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}",value)):
            return machine(value)
        return value
    identities=public({"source_commit":FIXED["source_commit"],"source_tree":FIXED["source_tree"],
        "main_commit":FIXED["main_commit"],"helper_sha256":FIXED["helper"]["sha256"],
        "guard_sha256":FIXED["guard"]["sha256"],"input_manifest_sha256":dispatch_hash,
        "script_sha256":manifest["bindings"]["script_sha256"],"rows":evidence,
        "remaining_support":FIXED["remaining_support"],"json_disclosure_sha256":sha(header),
        "json_disclosure_bytes":len(header)})
    prose=("# L12-A1 ordinary record copies\n\n"
        "Exact source objects are publicly retrievable at pinned S2. These seven outputs are prepared "
        "candidate evidence; copying alone does not admit them to main or accept their claims. A2/B and "
        "the nine support reports below remain uncopied by this command. Full L12/platform, unit/floor/clone, "
        "held-reader, CI and landing acceptance remain owed. No Q39 or paid authority follows.\n\n"
        "Disclosed UTF-8 middle dots mark verified machine runs after a fifth digit. Removing them recovers "
        "every exact identity/counter. No digit is changed.\n\n"
        "## Bound identities and immutable-history boundaries\n\n```json\n"+
        json.dumps(identities,sort_keys=True,indent=2,ensure_ascii=False)+"\n```\n\n"
        "## Exact JSON disclosure\n\n"
        "The complete paragraph below applies only to exchange/QUESTIONS-DL1-HELD-CHECKER-READS-2026-10-03.json. "
        "Its payload is precisely T; the qualified result was verified equal to H+T. H is verbatim below.\n\n")
    provenance=helper.disclosure({"build_account":0,"cofounder_name":0,"email":0,"machine":marked,"digest":0})+prose.encode()+header
    need(provenance.endswith(header) and provenance.count(header) == 1, "SIDECAR_H_EQUALITY")
    pp=FIXED["provenance"]
    need(helper.read_main(candidate,FIXED["main_commit"],pp) is None, "PROVENANCE_NOT_NEW")
    outputs[pp]=(provenance,None)
    lp=FIXED["log"]["path"]; log=helper.read_main(candidate,FIXED["main_commit"],lp)
    need(log is not None and len(log) == FIXED["log"]["bytes"] and sha(log) == FIXED["log"]["sha256"]
         and log.endswith(b"\n"), "LOG_MAIN")
    note=("\n## 2026-10-03: L12-A1 prepared ordinary copies\n\n"
        "Five pinned S2 ordinary records were prepared with reviewed privacy profiles; both existing main "
        "prefixes remain exact. Q39 JSON stays valid with its complete original qualified disclosure preserved "
        "in exchange/RETRIEVABLE-2026-10-03-L12-A1.md. A2/B and nine supporting report copies remain. "
        "This note grants no unit/floor/clone, held-reader, CI, landing or paid acceptance. The seven-path "
        "composition still requires complete independent output and custody review.\n").encode()
    outputs[lp]=(log+note,log)
    for raw in (provenance,note):
        need(b"/Users/" not in raw and b"-Users-" not in raw, "GENERATED_ACCOUNT")
        need(not g["EMAIL"].search(raw), "GENERATED_EMAIL")
        need(all(g["ALLOWED_PHONE"].search(h.group()) for h in g["PHONE"].finditer(raw)), "GENERATED_PHONE")
        # No source/checker words enter generated texts: only fixed public labels/paths and typed machine metadata.
    need(set(outputs) == {r["source_path"] for r in FIXED["rows"]}|{pp,lp}, "SEVEN_PATHS")
    patch=b"".join(b"".join(difflib.diff_bytes(difflib.unified_diff,(old or b"").splitlines(keepends=True),
        data.splitlines(keepends=True),fromfile=("a/"+path).encode(),tofile=("b/"+path).encode()))
        for path,(data,old) in outputs.items())
    ceremony=b"L12-A1 prepared only; independent outputs/cap/gates/CI/landing acceptance remains owed.\n"
    footprint=len(patch)+len(provenance)+len(note)+len(ceremony)
    need(footprint <= FIXED["cap"], "REVIEW_CAP")
    for path,(data,old) in outputs.items():
        helper.current_destination(helper.safe_path(candidate,path,allow_missing=True),old)
    return outputs,{"complete_in_memory_validation":True,"planned_diff_bytes":len(patch),
        "planned_diff_sha256":sha(patch),"provenance_bytes":len(provenance),"log_note_bytes":len(note),
        "ceremony_bytes":len(ceremony),"combined_review_footprint":footprint,"cap":FIXED["cap"],
        "actual_git_review_and_independent_acceptance":"OWED"}

def main():
    completed=[]
    try:
        need(sys.flags.isolated == 1 and sys.flags.no_site == 1, "ISOLATED_INTERPRETER_REQUIRED")
        args=sys.argv[1:]
        need(len(args) == 8 and args[::2] == ["--inputs","--inputs-sha256","--projection","--candidate"], "CLI_ARGUMENTS")
        input_path,dispatch_hash,projection_arg,candidate_arg=args[1::2]; digest(dispatch_hash)
        ip=Path(input_path); need(ip.is_file() and not ip.is_symlink(), "INPUT_MANIFEST")
        raw=ip.read_bytes(); need(sha(raw) == dispatch_hash, "ROOT_DISPATCH_HASH")
        m=strict_json(raw)
        need(set(m) == {"immutable","bindings"} and m["immutable"] == FIXED, "MANIFEST_SUBJECT")
        b=m["bindings"]
        need(set(b) == {"script_sha256","projection_sha256","custody","invocation"}, "BINDING_KEYS")
        digest(b["script_sha256"]); digest(b["projection_sha256"])
        need(b["custody"] == "ROOT_DISPATCHED_IMMUTABLE_PROJECTION_AND_SINGLE_WRITER_CLEAN_CANDIDATE", "CUSTODY_UNBOUND")
        need(b["invocation"] == {"projection_root":projection_arg,"candidate_root":candidate_arg}, "INVOCATION_UNBOUND")
        need(sha(Path(__file__).read_bytes()) == b["script_sha256"], "SCRIPT_BINDING")
        projection,candidate=root(projection_arg),root(candidate_arg); need(projection != candidate,"ROOT_SEPARATION")
        clean_base(candidate)
        hp=projection/FIXED["helper"]["path"]
        need(not hp.is_symlink() and hp.resolve(strict=True) == hp, "HELPER_PATH")
        helper_bytes=hp.read_bytes()
        need(len(helper_bytes) == FIXED["helper"]["bytes"] and sha(helper_bytes) == FIXED["helper"]["sha256"], "HELPER_BYTES")
        helper=load_helper(helper_bytes)
        outputs,measure=prepare(helper,m,dispatch_hash,projection,candidate)
        clean_base(candidate)
        print(json.dumps({"outcome":"validated_unpublished","inputs_sha256":dispatch_hash,**measure},sort_keys=True),flush=True)
        # Sidecar before JSON; a partial pair still never earns acceptance.
        order=[r["source_path"] for r in FIXED["rows"][:4]]+[FIXED["provenance"],FIXED["rows"][4]["source_path"],FIXED["log"]["path"]]
        for rel in order:
            data,old=outputs[rel]
            helper.publish(helper.safe_path(candidate,rel,allow_missing=True),data,old)
            completed.append(rel)
            helper.report_success(rel,data)
        print(json.dumps({"outcome":"seven_paths_published_review_owed","completed":completed},sort_keys=True),flush=True)
        return 0
    except BaseException as exc:
        code=exc.code if hasattr(exc,"code") else str(exc) if isinstance(exc,Stop) else "IO_OR_SETUP_FAILURE"
        print(json.dumps({"outcome":"stopped","code":code,"completed_publications":completed,
            "partial_pair_or_candidate_accepted":False},sort_keys=True),file=sys.stderr,flush=True)
        return 4 if completed else 2

if __name__ == "__main__":
    raise SystemExit(main())
