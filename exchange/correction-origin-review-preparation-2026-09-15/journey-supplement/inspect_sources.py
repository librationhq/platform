"""Finite read-only source inspection; writes evidence only beside this script."""
from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


MANIFESTS = {
    "server54": ("exchange/console-server-composition-2026-09-15/source-manifest.json",
                 "9a9ad34935f272c5988f5d2ce41dab6046140bf15490cd62da1be6281757ddae"),
    "client70": ("exchange/quarantine-proposed-reason-2026-09-15/source-manifest.json",
                 "0eeef8b12599fd8f383dfe048c4afec841079122bffd1126f687809369e40ed6"),
}
loaded = {}
manifest_records = {}
for name, (path, expected) in MANIFESTS.items():
    actual = digest(ROOT / path)
    assert actual == expected, (path, actual, expected)
    loaded[name] = json.loads((ROOT / path).read_text())
    manifest_records[name] = {"path": path, "sha256": actual}

files = {}


def add(target: str, path: str, basis: str, expected: str | None = None) -> None:
    actual = digest(ROOT / path)
    if expected is not None:
        assert actual == expected, (path, actual, expected)
    files[target] = {"path": path, "sha256": actual, "basis": basis}


for target in (
    "packages/spine/api/console_api.py",
    "packages/spine/notify/confession.py",
    "packages/spine/notify/compose.py",
    "packages/spine/notify/notice_action_review.py",
    "packages/spine/correction_origin.py",
    "packages/spine/criteria/people.py",
    "packages/spine/console/notice_read.py",
    "packages/spine/notify/send.py",
    "packages/spine/notify/lifecycle.py",
    "db/migrations/0127_correction_snapshot_origin.sql",
):
    entry = loaded["server54"]["files"][target]
    add(target, entry["candidate_path"], "selected server54", entry["candidate_sha256"])

for target in (
    "web/src/console/ConsoleShell.tsx",
    "web/src/console/CaseRoom.tsx",
    "web/src/console/Ledger.tsx",
    "web/src/console/noticeReview.ts",
):
    entry = loaded["client70"]["submitted_files"][target]
    add(target, entry.get("candidate_path", entry["source_path"]),
        "selected client70", entry["candidate_sha256"])

for path in (
    "packages/spine/notify/correction.py",
    "packages/spine/notify/draft.py",
    "packages/spine/notify/reassess.py",
    "packages/spine/notify/templates.py",
    "packages/spine/notify/token.py",
    "packages/spine/notify/approval_review.py",
    "packages/spine/approval_lock.py",
    "packages/spine/worker.py",
    "packages/spine/walk.py",
    "packages/spine/understand/pipeline.py",
    "packages/spine/api/app.py",
    "packages/spine/statespec/model.py",
    "packages/spine/store/fold.py",
    "packages/spine/console/ledger.py",
    "db/migrations/0002_sealed_store.sql",
    "db/migrations/0015_console_read_path.sql",
    "db/migrations/0087_one_sealed_correction_is_confessed_once.sql",
    "ARCHITECTURE.md",
    "exchange/correction-audience-anchor-2026-09-15/CONTRACT-IMPLEMENTATION.md",
    "exchange/correction-audience-anchor-2026-09-15/README.md",
    "exchange/untimed-confirmation-preparation-2026-09-14/design-addendum-candidate.md",
    "exchange/untimed-confirmation-preparation-2026-09-14/control-copy-candidate.md",
):
    add(path, path, "named public dependency measured at inspection")

for name, expected in {
    "PROTOCOL-PROPOSAL.md": "97221c6d66016517c92901f2767689ac712a4536d516f8b4d55d60701f8c2183",
    "README.md": "4106d132ed308e51266b79d9aa00e21c9d1dd1bc23604cbc51a3f4ab3543bc84",
    "source-bindings.json": "d2817b17de6c74f618db493cfaa8d32592a0ef7b801746535c0e93f74adbf227",
    "inspection-evidence.json": "9a369d2a1c6669100a3f7f36d88db7de88805a0a789e08b703a39b0a5f46c8ee",
    "inspect_sources.py": "887196bb630f90ee24ea11e08834ce60dbe6778efa2a6a8990b446ac6cb85500",
    "FREEZE.json": "c7cf3f58c0b4cd020aa4c9a5f5af29cc5aebbd0bbabf3b7f83a570ad703321ef",
}.items():
    path = "exchange/correction-origin-review-preparation-2026-09-15/" + name
    add(path, path, "unchanged original investigation packet", expected)

runtime_inventory = (
    "packages/spine/api/console_api.py", "packages/spine/api/app.py",
    "packages/spine/notify/correction.py", "packages/spine/notify/confession.py",
    "packages/spine/notify/compose.py", "packages/spine/notify/draft.py",
    "packages/spine/notify/reassess.py", "packages/spine/worker.py",
    "packages/spine/walk.py", "packages/spine/understand/pipeline.py",
)
names = {
    "issue_correction", "authorize_confession_send", "compose_and_approve_confession",
    "mint_correction_audience", "compose_notice", "record_approval",
    "assess_and_draft", "reassess", "seal_assessment",
}
calls = []


class Calls(ast.NodeVisitor):
    def __init__(self, target: str):
        self.target = target
        self.functions = []

    def visit_FunctionDef(self, node):
        self.functions.append(node.name)
        self.generic_visit(node)
        self.functions.pop()

    visit_AsyncFunctionDef = visit_FunctionDef

    def visit_Call(self, node):
        name = node.func.id if isinstance(node.func, ast.Name) else (
            node.func.attr if isinstance(node.func, ast.Attribute) else None)
        if name in names:
            calls.append({"target": self.target, "line": node.lineno,
                          "caller": ".".join(self.functions), "callee": name,
                          "keywords": {k.arg: ast.unparse(k.value) for k in node.keywords}})
        self.generic_visit(node)


for target in runtime_inventory:
    Calls(target).visit(ast.parse((ROOT / files[target]["path"]).read_text()))

compose_tree = ast.parse((ROOT / files["packages/spine/notify/compose.py"]["path"]).read_text())
compose_fn = next(n for n in compose_tree.body if isinstance(n, ast.FunctionDef)
                  and n.name == "compose_notice")
defaults = {arg.arg: ast.unparse(default) for arg, default in
            zip(compose_fn.args.kwonlyargs, compose_fn.args.kw_defaults) if default is not None}
assert defaults["harm_correction"] == "False"
ordinary_calls = [c for c in calls if c["target"] == "packages/spine/notify/draft.py"
                  and c["callee"] == "compose_notice"]
assert len(ordinary_calls) == 1 and "harm_correction" not in ordinary_calls[0]["keywords"]
confession_calls = [c for c in calls if c["target"] == "packages/spine/notify/confession.py"
                   and c["callee"] == "compose_notice"]
assert len(confession_calls) == 1 and confession_calls[0]["keywords"]["harm_correction"] == "True"

client_needles = {}
for target in ("web/src/console/ConsoleShell.tsx", "web/src/console/CaseRoom.tsx",
               "web/src/console/Ledger.tsx"):
    source = (ROOT / files[target]["path"]).read_text()
    client_needles[target] = {needle: needle in source for needle in ("/corrections", "/confessions")}

bindings = {"scope": "finite named public inputs only; no copied runtime or broad discovery",
            "manifests": manifest_records, "files": files}
evidence = {
    "kind": "static finite inventory, not runtime tests or a whole-repository caller census",
    "verified_parent_manifests": len(manifest_records), "bound_files": len(files),
    "original_packet_files_unchanged": 6,
    "runtime_inventory": list(runtime_inventory), "calls": calls,
    "compose_notice_keyword_defaults": defaults,
    "ordinary_draft_default_harm_false": True,
    "c1b_explicit_harm_true": True,
    "selected_client_endpoint_text_needles": client_needles,
    "limits": ["No application imports or function execution", "No alias resolution or dynamic caller discovery",
               "No PG, browser, network, provider, oracle or runtime acceptance", "R3 foundation API not yet inspected/frozen"],
}
for name, value in (("source-bindings.json", bindings), ("inspection-evidence.json", evidence)):
    (OUT / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
print(json.dumps({"parent_manifests_verified": len(manifest_records), "bound_files": len(files),
                  "original_packet_files_unchanged": 6, "named_runtime_files_AST_inspected": len(runtime_inventory),
                  "observed_call_sites": len(calls), "evidence_sha256": digest(OUT / "inspection-evidence.json")}, indent=2))
