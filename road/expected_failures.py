'''Read marks declared on unittest methods without importing their modules.

Put the wait condition and one or more exact repository-relative paths in the test's docstring:

    @unittest.expectedFailure
    def test_receipt(self):
        """EXPECTED_FAILURE: The fictional writer produces a receipt.
        EXPECTED_FAILURE_PATH: packages/spine/writer.py
        """

The suite guard checks the collected test's decorator. Each mark belongs to its defining method,
regardless of how many subclasses or aliases unittest collects. The reports only read source.
'''
import ast
from typing import NamedTuple
from unittest import TestLoader

TESTS = "packages/spine/tests"
CONDITION = "EXPECTED_FAILURE:"
PATH = "EXPECTED_FAILURE_PATH:"
TEST_PREFIX = TestLoader.testMethodPrefix


class Mark(NamedTuple):
    condition: str
    paths: tuple


def is_test_source(path):
    parent, _, name = path.rpartition("/")
    return parent == TESTS and name.startswith("test") and name.endswith(".py")


def read_marks(source, path):
    """Return defining method ID -> mark. Raise ValueError for malformed marks."""
    if "EXPECTED_FAILURE" not in source:
        return {}
    marks = {}
    module = path[:-3].replace("/", ".")
    for cls in ast.parse(source, filename=path).body:
        if not isinstance(cls, ast.ClassDef):
            continue
        for method in cls.body:
            if not isinstance(method, (ast.FunctionDef, ast.AsyncFunctionDef)) or not method.name.startswith(TEST_PREFIX):
                continue
            lines = (ast.get_docstring(method) or "").splitlines()
            conditions = [line[len(CONDITION):].strip() for line in lines if line.startswith(CONDITION)]
            paths = tuple(line[len(PATH):].strip() for line in lines if line.startswith(PATH))
            if not conditions and not paths:
                continue
            test_id = f"{module}.{cls.name}.{method.name}"
            if len(conditions) != 1 or not conditions[0]:
                raise ValueError(f"{test_id}: give the mark one nonempty {CONDITION} condition")
            if not paths or len(set(paths)) != len(paths) or not all(_valid_path(p) for p in paths):
                raise ValueError(f"{test_id}: give the mark one or more distinct {PATH} paths relative to the repository")
            marks[test_id] = Mark(conditions[0], paths)
    return marks


def _valid_path(path):
    return (path and all(part not in ("", ".", "..") for part in path.split("/"))
            and all(ch.isprintable() and ch not in "\\*?[]" for ch in path))
