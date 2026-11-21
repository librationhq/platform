#!/usr/bin/env python3
"""Inventory public kept check messages that refer to retired procedures.

Run `python3 tools/check_kept_message_references.py` from a checkout. It
prints a location and reference kind for each unresolved passage and exits
1 if any remain. The current path map and tracked check paths define the
scope. No test is imported or executed and passage text is never printed.

This is a targeted one-off review aid, separate from the required checks.
The expressions match retired process references rather than every possible
description of a procedure.
"""
import argparse
import ast
from collections import Counter
import hashlib
import inspect
import pathlib
import re
import subprocess
import sys
import unittest

ROOTS = (
    "packages/*/tests/test*.py", "web/src/**/*.test.*", "road/*.py",
    "road/check-fast", "db/apply_harness.py", "evals/check_pins.py",
    "evals/run_evals.py", "evals/statespec_shards.py",
    ".github/workflows/checks.yml", ".github/workflows/road.yml",
    ".github/workflows/deploy-gate-a.yml", ".github/workflows/ai-code-gates.yml",
    "packages/spine/tests/db_util.py", "packages/spine/tests/corpus_harness.py",
)

PATTERNS = {
    "old-clause": r"§\s*(?:18|22)(?![.\d])|\bE\d{1,2}\.\d+(?:\.\d+)?\b|\bBook (?:I{1,3}|IV)\b|\b(?:the constitution|the old law)\b",
    "old-version": r"\bv1\.(?:1[2-9]|2[0-9])\b|\bSTART MANIFEST\b|\bcanon[- ](?:embedded|sealed|hash|lock|re-seal)\b",
    "old-record": r"\b(?:recorded|founder-recorded|seated|dated|written|§22) amendment\b|1_Truth/|\b(?:CONTINUITY_CHARTER|DEPLOY_COUNCIL|HANDOFF_LOG|CAPABILITY_LEDGER)\b",
    "old-campaign": r"\bcampaign(?:['’]s)?[ -](?:P[0-9]|done|ledger|gate|record|claim)\b",
    "old-review": r"\b(?:door verdict|door record|keeper sheet|launch sheet|reviewer sheet|charge sheet|founder sheet|door sheet|STRIKE/AMEND|door index|check\s+its sheet)\b|\b(?:loop\.sh|tools/(?:landing|door\.py)|check_landing\.py|check_record\.py|check_door_files\.py)\b",
}
PATTERNS = {key: re.compile(value, re.I) for key, value in PATTERNS.items()}
# Reviewed normalized passages are pinned by content as well as source. A
# new or edited passage in one of these files goes through the same scan.
REVIEWED = {
    ('evals/statespec_shards.py',
     '226b7c2fb212a3f56af91c7e6a80289f73d816e16497f22c7b00c81a3e53bdfd'): 'historical',
    ('evals/statespec_shards.py',
     'fd4ebb3f0ffc606245f11d312a44290bc3b1c6d47a200cfe1ba1518cb7d04cdf'): 'historical',
    ('packages/spine/tests/test_ac1_entrance_opener.py',
     '76d207e5e52254be372385fe5ad9f4a527d0d85b880e452c92d9768cd3e95d71'): 'product/proof context',
    ('packages/spine/tests/test_ac1_entrance_opener.py',
     'b6cad238dd94c7bae279478f792a96a976267306573d7cce67866d8833e2c2d1'): 'product/proof context',
    ('packages/spine/tests/test_assignment.py',
     '47328e7d77789d18eceafe973ce34a4df06b12c2a9c6f68489d418b32c220460'): 'historical',
    ('packages/spine/tests/test_console.py',
     'a45877eb5295fe357e32ec931b58b46ba0fc749dda75680eb3b4d276d84b5b34'): 'historical',
    ('packages/spine/tests/test_console_design.py',
     'ed719274c4d7370d9d086046ee8b702309a8dfc3e3e6e1ccc3e31f15d97a396a'): 'historical',
    ('packages/spine/tests/test_console_lexicon.py',
     '1428bc22cda4fd25044d15d72df913a4c78249db738b4d7a191023d4be04b85c'): 'historical',
    ('packages/spine/tests/test_console_lexicon.py',
     'a89731c5bb451d0b8a6a966043565e6a253efd61db60309c21cc6a7ec8b12b9b'): 'historical',
    ('packages/spine/tests/test_console_lexicon.py',
     'd45f376da2f521e73e47733b0740a8c0057e72340db5c161e9ce0720f647d6e9'): 'historical',
    ('packages/spine/tests/test_corpus.py',
     '7b5c445acdf30eefbf48764a23253679b29ca4c6f45a3c69ca6de3f306945331'): 'historical',
    ('packages/spine/tests/test_fictional_register.py',
     '657265292d98a906e009878b740a5c309f883b8afa0de34bbf0d509f990e2688'): 'historical',
    ('packages/spine/tests/test_fictional_register.py',
     'ff6824180955d660e573bf7998b52431f8a7a5fc26c66e488cd1b21da7a41fee'): 'historical',
    ('packages/spine/tests/test_health_seam.py',
     '4d361c7f2ee3b3252ad9262b82cd4f9fb0aa6cc6bf3a569b71693be470b09221'): 'product/proof context',
    ('packages/spine/tests/test_journey_1_failure_ambiguity.py',
     '5cb9d185e2dd7020f9aa90ddaecffdeaef6163096e296d25e89c3e6e2b75d13b'): 'historical',
    ('packages/spine/tests/test_journey_1_member_reports.py',
     'd8f5c7a93d37e4d76ee3fe4e068ac7d8e4886771f3e720fb583951575ddf545d'): 'product/proof context',
    ('packages/spine/tests/test_journey_2_operator_accepts.py',
     '0d2928c3ba98aef191574ac7a7beed3360ea9b3870b7bebbdbab1ca817c061f6'): 'product/proof context',
    ('packages/spine/tests/test_journey_3_failure_stale_approvals.py',
     '8d0d2b4a6b69ed684bcbad0dc1ebd048141f751dd8009b0cf0d2871ac6bc9a6c'): 'historical',
    ('packages/spine/tests/test_journey_3_recipient_guided.py',
     '5a67c3fbb2c2f310093a981ea8c09c67abd4aac2c3cefdd01d39e3a1867a04dc'): 'product/proof context',
    ('packages/spine/tests/test_journey_5_verifier_establishes.py',
     '5441f708efb1cbf80f0a41dca3220ec4d6debd475eaace11f7b5b5978ff1fd83'): 'product/proof context',
    ('packages/spine/tests/test_living_loop.py',
     '9d04c11b649be09e87cd4ac85a7b20a9f8d1f4a65e2c77e76a73aa38300b3167'): 'historical',
    ('packages/spine/tests/test_migrations.py',
     'da55fa0ce7bb3ec0d952f3a6c3b58582f97ba731c9018cf49ff22f0c57d7d2a0'): 'historical',
    ('packages/spine/tests/test_openai_adapter.py',
     '6f12c1ba4eca25dd6ee377e6e07250bd8ecc0d81439b3fdde69232f7050480b1'): 'historical',
    ('packages/spine/tests/test_openai_adapter.py',
     'c877115efd45a23d696f70e34ce351c6c13581e95e51ece92ce75f1f02649bc5'): 'historical',
    ('packages/spine/tests/test_pipeline.py',
     '9ee1370cc7c2340ab56ac118da4db65bd0ae9d7a57406efb4f445bde4ad64f91'): 'historical',
    ('packages/spine/tests/test_prompts.py',
     '61862862b960b2c133438622ffba37df4947738ae7f63c3d73585a0d9f2d2241'): 'historical',
    ('packages/spine/tests/test_send_policy.py',
     '83f344d53bac34d9a27cf84b51501fbf899da442130a6da790680935a28867f2'): 'historical',
    ('packages/spine/tests/test_statespec.py',
     'c209356c3a81b8f5479d55509bf62bb2689fd47410dd319df11274b143d2a4d6'): 'historical',
    ('packages/spine/tests/test_tranche_stop_law.py',
     '621dcad6984ed4c427b06f75673940d7d7ccd2233eff6bba5a47eb9b15060aa0'): 'historical',
    ('road/scan.py',
     '7497af2ca253cc006fa5f1ce5e5fe2e6d58be163370cb75ad360e4d942e50e94'): 'historical',
}
ROOT = pathlib.Path(__file__).resolve().parents[1]


def findings(path, text, reviewed=REVIEWED):
    for kind, line, value in sources(path, text):
        normalized = " ".join(value.split())
        matches = tuple(label for label, pattern in PATTERNS.items() if pattern.search(normalized))
        if matches:
            digest = hashlib.sha256(normalized.encode()).hexdigest()
            yield line, kind, matches, reviewed.get((path, digest), "unresolved")


def name(node):
    return getattr(node, "id", getattr(node, "attr", ""))


def strings(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return node.value
    if isinstance(node, ast.JoinedStr):
        return "".join(strings(part) for part in node.values)
    if isinstance(node, ast.FormattedValue):
        return " {value} "
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        return strings(node.left) + strings(node.right)
    return ""


def sources(path, text):
    if path.endswith(".py") or path == "road/check-fast":
        tree = ast.parse(text, filename=path)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if doc := ast.get_docstring(node, clean=False):
                    first = node.body[0].lineno
                    start = 0
                    for boundary in re.finditer(r"\n[ \t]*\n", doc):
                        yield "docstring", first + doc.count("\n", 0, start), doc[start:boundary.start()]
                        start = boundary.end()
                    yield "docstring", first + doc.count("\n", 0, start), doc[start:]
            if isinstance(node, ast.Assert) and node.msg:
                yield "failure", node.msg.lineno, strings(node.msg)
            if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call):
                for value in node.exc.args:
                    yield "failure", value.lineno, strings(value)
            if isinstance(node, ast.Call):
                fn = name(node.func)
                assertion = getattr(unittest.TestCase, fn, None)
                if assertion and (fn.startswith("assert") or fn == "fail"):
                    params = list(inspect.signature(assertion).parameters)
                    if "msg" in params and len(node.args) >= params.index("msg"):
                        value = node.args[params.index("msg") - 1]
                        yield "failure", value.lineno, strings(value)
                    for key in node.keywords:
                        if key.arg == "msg":
                            yield "failure", key.value.lineno, strings(key.value)
                if fn in ("print", "error", "fail", "exit", "warn", "warning", "ArgumentParser", "_pin"):
                    for value in node.args:
                        yield "output", value.lineno, strings(value)
                    for kw in node.keywords:
                        if kw.arg in {"description", "epilog"}:
                            yield "output", kw.value.lineno, strings(kw.value)
            if isinstance(node, ast.Dict):
                for key, value in zip(node.keys, node.values):
                    if "WAIVED" in strings(value):
                        yield "current waiver", value.lineno, strings(value)
    elif path.endswith((".tsx", ".ts")):
        for i, line in enumerate(text.splitlines(), 1):
            if not line.lstrip().startswith(("//", "*")):
                yield "TS test", i, line
    elif path.endswith(".yml"):
        for i, line in enumerate(text.splitlines(), 1):
            if not line.lstrip().startswith("#"):
                yield "workflow", i, line


def self_test():
    path = "evals/statespec_shards.py"
    history = "The historical notes cited E8.8."
    reviewed = {(path, hashlib.sha256(history.encode()).hexdigest()): "historical"}
    legacy = (
        f'"""{history}"""\n'
        'def refuse():\n'
        '    raise ValueError("Restore from 1_Truth/3_Engineering.md")\n'
    )
    history_changed = '"""The notes say to follow E8.8 now."""\n'
    current = 'def refuse():\n    raise ValueError("See 3_Engineering.md, section 2")\n'
    assert [row[-1] for row in findings(path, legacy, reviewed)] == ["historical", "unresolved"]
    assert [row[-1] for row in findings(path, history_changed, reviewed)] == ["unresolved"]
    assert list(findings(path, current, reviewed)) == []
    print("Controls passed: old instruction, unchanged history, edited history, current law.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--self-test", action="store_true", help="run the scanner's controls")
    if parser.parse_args().self_test:
        self_test()
        return 0
    sys.path.insert(0, str(ROOT / "road"))
    from tier import classify, load_map

    rules = load_map(ROOT / "road" / "path_map.toml")
    paths = subprocess.check_output(["git", "-C", str(ROOT), "ls-files", "-z", "--", *ROOTS])
    counts = Counter()
    unresolved = Counter()
    checked = 0
    for path in sorted(set(paths.decode().strip("\0").split("\0"))):
        kind, rule = classify(path, rules)
        if kind == "WALL-FOUNDER" or (rule and rule["retired"]):
            continue
        source = ROOT / path
        # Do not follow a symlink in a file or in an ancestor of a file.
        if source != source.resolve() or not source.is_file():
            continue
        checked += 1
        text = source.read_text(encoding="utf-8")
        try:
            rows = set(findings(path, text))
        except SyntaxError as error:
            print(f"{path}:{error.lineno}: cannot parse the check source", file=sys.stderr)
            return 2
        for line, role, matches, status in sorted(rows):
            counts[status] += 1
            if status == "unresolved":
                unresolved[kind] += 1
                print(f"{path}:{line}  {kind}  {role}  {', '.join(matches)}")

    if not checked:
        print("No tracked kept checks found.", file=sys.stderr)
        return 2
    summary = ", ".join(f"{kind} {count}" for kind, count in sorted(unresolved.items())) or "none"
    print(f"Kept files {checked}. Unresolved {sum(unresolved.values())} ({summary}). "
          f"Reviewed history {counts['historical']}, proof context {counts['product/proof context']}.")
    return int(bool(unresolved))


if __name__ == "__main__":
    sys.exit(main())
