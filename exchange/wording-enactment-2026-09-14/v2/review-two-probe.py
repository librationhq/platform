"""Independent Linux guard and adversarial witnesses. Fictional temporary records only."""
import copy, hashlib, importlib.util, io, json, pathlib, tempfile, unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("d10_review_two_guard", ROOT / "packages/spine/tests/test_console_panel_sentences.py")
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)

results = {}
stream = io.StringIO()
suite = unittest.defaultTestLoader.loadTestsFromModule(guard)
run = unittest.TextTestRunner(stream=stream, verbosity=2).run(suite)
results["unreviewed_candidate"] = {"methods": run.testsRun,
    "failures": [(str(test), error.splitlines()[-1]) for test, error in run.failures],
    "errors": [(str(test), error.splitlines()[-1]) for test, error in run.errors],
    "transcript": stream.getvalue()}

fixtures = {
    "tagged_template": "const x=String.raw`Unreviewed words.`;function V(){return <p>{x}</p>}",
    "default_parameter": "function V({copy='Unreviewed words.'}){return <p>{copy}</p>}",
    "class_static_property": "class Copy {static value='Unreviewed words.'};function V(){return <p>{Copy.value}</p>}",
    "unicode_escape": r"function V(){return <p>{'\u0055nreviewed words.'}</p>}",
    "logical_assignment": "let x='';x ||= 'Unreviewed words.';function V(){return <p>{x}</p>}",
    "switch_case": "let x;switch(state){case 1:x='Unreviewed words.'};function V(){return <p>{x}</p>}",
    "generator": "function* messages(){yield 'Unreviewed words.'};function V(){return <p>{messages().next().value}</p>}",
    "identifier_computation_disclosed_residual": "const Unreviewed={words:1};function V(){return <p>{Object.keys(Unreviewed)}</p>}",
}
results["independent_syntax"] = {key: guard.human_strings(body) for key, body in fixtures.items()}

entry = copy.deepcopy(next(e for e in guard.catalog() if e["key"] == "seat:out"))
purpose = "classification-and-truthfulness"
with tempfile.TemporaryDirectory() as temp:
    root = pathlib.Path(temp)
    folder = root / "evidence/doors"
    folder.mkdir(parents=True)
    def report(name, who, suffix=""):
        content = ("SYNTHETIC TEST ONLY, NOT REVIEW AUTHORITY\n"
            + f"D10-REVIEWER {who}\n"
            + f"D10-COPY-REVIEW {entry['key']} {guard.entry_digest(entry)} APPROVE {purpose}\n"
            + suffix).encode()
        (folder / name).write_bytes(content)
        return {"reviewer": who, "path": "evidence/doors/" + name,
                "sha256": hashlib.sha256(content).hexdigest()}
    def check(suffix):
        entry["reviews"] = [report("one.md", "Independent Fiction One"),
                            report("two.md", "Independent Fiction Two", suffix)]
        try:
            with patch.object(guard, "REPO", root):
                guard.validate_reviews(entry, purpose)
            return {"accepted": True}
        except Exception as exc:
            return {"accepted": False, "error": str(exc), "type": type(exc).__name__}
    results["review_dispositions"] = {
        "two_clean_semantic_records": check(""),
        "same_entry_digest_later_refusal": check(f"D10-COPY-REVIEW {entry['key']} {guard.entry_digest(entry)} REFUSE {purpose}\n"),
        "later_explicit_semantic_withdrawal": check("The approval above for seat:out is withdrawn. It is REFUSED for classification and truthfulness.\n"),
        "later_overall_guard_refusal": check("The mechanism is REFUSED; these semantic approvals are separate.\n"),
    }

results["counts"] = {name: len(guard.human_records(guard.source(name))) for name in guard.ruled_surfaces()}
print(json.dumps(results, indent=2, ensure_ascii=False))
