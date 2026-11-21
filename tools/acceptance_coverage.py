"""List the executable test references and open measurement work for AC-1 to AC-16.

Attach "# acceptance-floor: AC-N functional" or use "measurement" on the
line immediately before a unittest method. A measurement marker names the
test for the complete floor. It does not establish that a run passed.

Supply a current GitHub issue status export as a JSON list of number/state
objects. This reader makes no requests and reports the source it was given.
"""
import argparse
import ast
import io
import json
import re
import tokenize
from pathlib import Path

# Published issue map, verified 2026-11-21.
SOURCE = "https://github.com/librationhq/platform/issues/461#issuecomment-7065678974"
ISSUES = dict(enumerate((576, 587, 588, 589, 577, 581, 590, 591,
                         582, 583, 584, 592, 593, 594, 595, 596), 1))
MARKER = re.compile(r"# acceptance-floor: AC-(\d+) (functional|measurement)")
SKIPS = {"skip", "skipIf", "skipUnless", "expectedFailure"}


def named(node):
    if isinstance(node, ast.Call):
        return named(node.func)
    if isinstance(node, ast.Attribute):
        return node.attr
    return node.id if isinstance(node, ast.Name) else None


def methods(path, source):
    for cls in ast.parse(source, filename=str(path)).body:
        if not isinstance(cls, ast.ClassDef) or not any(named(b) == "TestCase" for b in cls.bases):
            continue
        class_skip = any(named(d) in SKIPS for d in cls.decorator_list)
        for method in cls.body:
            if isinstance(method, ast.FunctionDef) and method.name.startswith("test_"):
                skip = class_skip or any(named(d) in SKIPS for d in method.decorator_list)
                skip = skip or any(
                    isinstance(node, ast.Call) and named(node.func) == "skipTest"
                    for node in ast.walk(method)
                )
                yield (method.lineno - 1, method.col_offset), (f"{cls.name}.{method.name}", skip)


def test_references(tree):
    directory = tree / "packages" / "spine" / "tests"
    if not directory.is_dir():
        raise ValueError(f"Unittest directory absent: {directory}")
    references = {floor: [] for floor in ISSUES}
    for path in sorted(directory.glob("test_*.py")):
        source = path.read_text(encoding="utf-8")
        if "acceptance-floor:" not in source:
            continue
        indexed = dict(methods(path, source))
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type != tokenize.COMMENT or not token.string.startswith("# acceptance-floor:"):
                continue
            where = f"{path.relative_to(tree)}:{token.start[0]}"
            marker = MARKER.fullmatch(token.string.rstrip())
            if marker is None or int(marker[1]) not in ISSUES:
                raise ValueError(f"{where}: invalid acceptance floor marker")
            target = indexed.get(token.start)
            if target is None:
                raise ValueError(f"{where}: marker is not immediately before a unittest method")
            name, skipped = target
            if skipped:
                raise ValueError(f"{where}: a skipped test cannot supply an acceptance marker")
            references[int(marker[1])].append((marker[2], name, where))
    return references


def open_issues(path):
    rows = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(rows, list):
        raise ValueError("Issue snapshot must be a JSON list of number/state objects")
    issues = {}
    for row in rows:
        if not isinstance(row, dict) or type(row.get("number")) is not int:
            raise ValueError("Each issue row must give an integer number")
        number, state = row["number"], row.get("state")
        if number in issues or not isinstance(state, str) or state.lower() not in {"open", "closed"}:
            raise ValueError(f"Issue #{number} has a duplicate or invalid state")
        issues[number] = state.lower()
    return {number for number, state in issues.items() if state == "open"}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tree", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--issues", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        references = test_references(args.tree)
        open_numbers = open_issues(args.issues)
    except (OSError, ValueError, SyntaxError, tokenize.TokenError) as error:
        parser.exit(2, f"{error}\n")
    print("Test and issue references only. This command observes no measurements.")
    print(f"Issue map: {SOURCE}")
    print(f"Issue state snapshot: {args.issues}")
    missing = []
    for floor, issue in ISSUES.items():
        refs = references[floor]
        if any(kind == "measurement" for kind, _, _ in refs):
            state = "MEASUREMENT TEST"
        elif issue in open_numbers:
            state = "OPEN ISSUE"
        else:
            state = "MISSING"
            missing.append(floor)
        issue_note = f"  https://github.com/librationhq/platform/issues/{issue}" if issue in open_numbers else ""
        print(f"{f'AC-{floor}':<5} {state}{issue_note}")
        for kind, name, where in refs:
            print(f"      {kind} {name} ({where})")
    return int(bool(missing))


if __name__ == "__main__":
    raise SystemExit(main())
