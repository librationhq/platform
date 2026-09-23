"""Independent combined-guard run and explicit scoped/runtime counterexamples."""
import copy, hashlib, importlib.util, io, json, pathlib, subprocess, tempfile, unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("d10_current_review_two", ROOT / "packages/spine/tests/test_console_panel_sentences.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)
log = io.StringIO()
result = unittest.TextTestRunner(stream=log, verbosity=2).run(unittest.defaultTestLoader.loadTestsFromModule(guard))
out = {"node": subprocess.check_output(["node", "--version"], text=True).strip(),
       "python": subprocess.check_output(["python", "--version"], text=True).strip(),
       "methods": result.testsRun, "failures": len(result.failures), "errors": len(result.errors),
       "guard_transcript": log.getvalue()}

runtime = "function makeLabel(value: string){return class {render(){return value}}};class Message extends makeLabel('Unreviewed words.'){};globalThis.observed=new Message().render()"
node_code = """
const ts = require(require.resolve('typescript', {paths:[process.cwd()+'/web']}));
const fs = require('node:fs'); const vm = require('node:vm');
const source = fs.readFileSync(0, 'utf8');
const ctx = {}; vm.createContext(ctx);
vm.runInContext(ts.transpileModule(source, {compilerOptions:{target:ts.ScriptTarget.ES2022}}).outputText,ctx);
const old = require('./v2-console_strings.cjs'); const current = require('./tools/console_strings.cjs');
process.stdout.write(JSON.stringify({typescript:ts.version,observed:ctx.observed,old:old.scan(source),current:current.scan(source)}));
"""
out["runtime_heritage"] = json.loads(subprocess.check_output(["node", "-e", node_code], input=runtime, text=True, cwd=ROOT))
out["additional_runtime_forms"] = {
    "nested_conditional_base": guard.human_strings("class V extends (ok?makeLabel('New words.'):Component) {}"),
    "decorated_generic_base": guard.human_strings("@decorate('Decorator words.') class V extends makeLabel('Base words.')<string> {}"),
    "type_only_heritage": guard.human_strings("interface Shape<T>{};interface V extends Shape<'Type only words'> {}; class Base<T>{};class V2 extends Base<'Type argument words'> implements Shape<'Implements words'> {}"),
}
entry = copy.deepcopy(next(e for e in guard.catalog() if e["key"] == "seat:out"))
purpose = "classification-and-truthfulness"
with tempfile.TemporaryDirectory() as temp:
    root = pathlib.Path(temp); folder = root / "evidence/doors"; folder.mkdir(parents=True)
    approval = f"D10-COPY-REVIEW {entry['key']} {guard.entry_digest(entry)} APPROVE {purpose}\n"
    refusal = f"D10-COPY-REVIEW {entry['key']} {guard.entry_digest(entry)} REFUSE {purpose}\n"
    def reference(name, reviewer, claims):
        data = ("SYNTHETIC REVIEW TEST ONLY\n" + f"D10-REVIEWER {reviewer}\n" + claims).encode()
        (folder / name).write_bytes(data)
        return {"reviewer":reviewer,"path":"evidence/doors/"+name,"sha256":hashlib.sha256(data).hexdigest()}
    def check(claims):
        entry["reviews"]=[reference("first.md","Fiction Review A",approval),reference("second.md","Fiction Review B",claims)]
        try:
            with patch.object(guard,"REPO",root):guard.validate_reviews(entry,purpose)
            return {"accepted":True}
        except Exception as exc:return {"accepted":False,"type":type(exc).__name__,"reason":str(exc)}
    out["scoped_disposition_probes"] = {
        "clean":check(approval),
        "prior_approval_then_refusal":check(approval+refusal),
        "prior_refusal_then_approval":check(refusal+approval),
        "tab_indented_refusal":check(approval+'\t'+refusal.replace(' ','\t')),
        "duplicate_approval":check(approval+approval),
        "explicit_unknown_withdrawal":check(approval+refusal.replace('REFUSE','WITHDRAW')),
        "separate_mechanism_refusal":check(approval+'Mechanism REFUSED. This scoped copy approval remains.\n'),
        "other_entry_refusal":check(approval+refusal.replace('seat:out','seat:elsewhere')),
        "prose_withdrawal_remains_human_obligation":check(approval+'I withdraw my previous approval in prose.\n'),
    }
out["census"] = {name:len(guard.human_records(guard.source(name))) for name in guard.ruled_surfaces()}
assert result.testsRun == 27 and result.wasSuccessful()
assert out["runtime_heritage"]["observed"] == 'Unreviewed words.'
assert out["runtime_heritage"]["old"] == []
assert out["runtime_heritage"]["current"] == ['Unreviewed words.']
for key in ['prior_approval_then_refusal','prior_refusal_then_approval','tab_indented_refusal','duplicate_approval','explicit_unknown_withdrawal']:
    assert not out["scoped_disposition_probes"][key]["accepted"]
for key in ['clean','separate_mechanism_refusal','other_entry_refusal']:
    assert out["scoped_disposition_probes"][key]["accepted"]
print(json.dumps(out, indent=2, ensure_ascii=False))
