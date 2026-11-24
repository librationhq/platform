"""THE FICTIONAL CAMPUS'S NUMBERS ARE DIALABLE (#502 slice two): a law about the tree, like the fictional-data test.

Every phone number the tree hands the product as a VALUE (a fixture, a seed, a test's recipient, a roster's
endpoint) must be in the dialable fictional form that slice one's adapter will text: `+1`, an area code from
`twilio_shape.GEOGRAPHIC_AREA_CODES`, `555`, a line from `0100` to `0199`, with no separators. The rule is the
product's own, `is_dialable_fictional_number`; this module holds no copy of it. A short form (`+1555 01xx`,
`555-01xx`) is refused by the adapter as a real provider would refuse it, and a page to a refused number is never
sent again: a fixture in that form would teach the tree a number the product cannot reach.

WHAT IS A VALUE. In a tracked `.py` or `.sql` file under `packages/` or `db/` (where the product's doors, seeds and
fixtures live), a match of the register's own patterns (`pii.PHONE`, `pii.FICTIONAL_LOCAL_PHONE`) is a value when it
is the whole of a string literal, or the whole of a quoted segment inside one (a SQL or JSON value embedded in a
string). Python is read through `ast`, so comments never reach the check, and a docstring or any other bare string
statement is prose. SQL comments (`--`, `/* */`) are prose.

WHAT IS NOT CHECKED, EACH BY STRUCTURE, NEVER BY A LIST OF FILES:
1. Prose: comments, docstrings, bare string statements; documents are not scanned at all. The law's own text
   (`555-01xx`) is prose.
2. A number inside words: a literal that holds other text too (a member's message, a displayed line).
3. Paths whose class needs the founder's approval (`road/tier.classify`, `road/tier.NEEDS`). The check never asks
   for a change only the keeper may make.
4. Migrations numbered at or below `LANDED_THROUGH`, every migration on the tree this check landed with: migrations
   are append-only, so a later one is checked.
5. The governed emergency handoff's ruled endpoint form, exactly `555-01xx`, and only in a file that drives the
   handoff (it names `triage.handoff`, `handoff_fake`, `emergency-handoff` or `emergency_handoff`). The handoff's
   route, its landed migration 0127 and its fixture fake hold that form; #836 owns moving it, and deletes this
   clause when it does. Every other spelling in such a file is checked.

A test that feeds a malformed number on purpose builds it at run time (`"+1" + "555" + "0142"`), as `test_pii.py`
and the fictional register already require for shapes outside the register. So no list of exempt tests ever grows,
and a new module with no phone-shaped value is silent.

NON-VACUITY IS PROVED ON PLANTED FILES ONLY. The one assertion over the real tree is the rule itself (each value is
dialable fictional), never a count: a later change that honestly removes fixtures must not turn this red.

Fictional data only. Every number in this module is built at run time, so the module holds no phone-shaped value.
"""
import ast
import os
import pathlib
import re
import subprocess
import tempfile
import unittest

from packages.spine import pii
from packages.spine.notify.twilio_shape import GEOGRAPHIC_AREA_CODES, is_dialable_fictional_number
from road import tier

REPO = pathlib.Path(__file__).resolve().parents[3]
SCANNED = ("packages/", "db/")
#: Every migration on the tree this check landed with. Never raised by hand: a migration added later is checked.
LANDED_THROUGH = 143
#: The area code a short form is suggested under (the code slice one's tests already use).
DEFAULT_AREA = "201"
HANDOFF_FORM = re.compile(r"\A555-01\d\d\Z")
HANDOFF_MARKS = ("triage.handoff", "handoff_fake", "emergency-handoff", "emergency_handoff")
_MIGRATION = re.compile(r"\Adb/migrations/(\d{4})_[^/]+\.sql\Z")
_QUOTES = "'\""


def suggestion(literal: str) -> str:
    """The dialable fictional form to write instead: the same last four digits, under the number's own area code
    when that code is admitted, else under `DEFAULT_AREA`."""
    digits = re.sub(r"\D", "", literal)
    area = digits[-10:-7] if len(digits) >= 10 and digits[-10:-7] in GEOGRAPHIC_AREA_CODES else DEFAULT_AREA
    return f"+1{area}555{digits[-4:]}"


def _hits(text: str):
    """Non-overlapping matches of the register's patterns in `text`: [(offset, number)]."""
    data = text.encode("utf-8", "surrogatepass")
    spans = {}
    for pattern in (pii.PHONE, pii.FICTIONAL_LOCAL_PHONE):
        for m in pattern.finditer(data):
            spans.setdefault(m.start(), m)
    out, taken = [], -1
    for start in sorted(spans):
        if start < taken:
            continue
        m = spans[start]
        taken = m.end()
        out.append((len(data[:start].decode("utf-8", "surrogatepass")),
                    m.group(0).decode("utf-8", "surrogatepass")))
    return out


def _values_in(literal: str):
    """[(offset, number)] for each match in a literal's content that is a VALUE: the whole content, or the whole of
    a quoted segment inside it."""
    out = []
    for at, hit in _hits(literal):
        whole = literal.strip() == hit
        before, after = literal[at - 1:at], literal[at + len(hit):at + len(hit) + 1]
        quoted = bool(before) and before == after and before in _QUOTES
        if whole or quoted:
            out.append((at, hit))
    return out


def python_values(text: str):
    """[(line, number)] for every value in a Python source. Comments are not in the tree `ast` builds; docstrings
    and bare string statements are prose."""
    tree = ast.parse(text)
    prose = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant) \
                and isinstance(node.value.value, (str, bytes)):
            prose.add(id(node.value))
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or id(node) in prose:
            continue
        value = node.value
        if isinstance(value, bytes):
            value = value.decode("utf-8", "replace")
        if not isinstance(value, str):
            continue
        for at, hit in _values_in(value):
            out.append((node.lineno + value[:at].count("\n"), hit))
    return out


def sql_values(text: str):
    """[(line, number)] for every value in SQL: each single-quoted literal (comments outside quotes are prose)."""
    out, i, n = [], 0, len(text)
    while i < n:
        if text.startswith("--", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
        elif text[i] == "'":
            j = i + 1
            while j < n:
                if text[j] == "'" and text[j + 1:j + 2] == "'":
                    j += 2
                    continue
                if text[j] == "'":
                    break
                j += 1
            literal = text[i + 1:j]
            for at, hit in _values_in(literal):
                out.append((text.count("\n", 0, i + 1 + at) + 1, hit))
            i = j + 1
        else:
            i += 1
    return out


def checked(path: str, the_map) -> bool:
    """Is `path` under the law? (`.py` or `.sql` under `packages/` or `db/`, not a founder path, not a landed
    migration.)"""
    if not path.startswith(SCANNED) or not path.endswith((".py", ".sql")):
        return False
    klass, _ = tier.classify(path, the_map)
    if "founder" in tier.NEEDS.get(klass, ()):
        return False
    migration = _MIGRATION.match(path)
    return not (migration and int(migration.group(1)) <= LANDED_THROUGH)


def violations(root, paths, the_map=None):
    """[(path, line, number)] for every value under the law that is not dialable fictional."""
    the_map = the_map or tier.load_map()
    out = []
    for path in sorted(paths):
        if not checked(path, the_map):
            continue
        full = os.path.join(root, path)
        if not os.path.isfile(full):
            continue
        text = open(full, encoding="utf-8").read()
        values = python_values(text) if path.endswith(".py") else sql_values(text)
        handoff = any(mark in text for mark in HANDOFF_MARKS)
        for line, hit in values:
            if is_dialable_fictional_number(hit):
                continue
            if handoff and HANDOFF_FORM.match(hit):
                continue
            out.append((path, line, hit))
    return out


def report(found) -> str:
    return "\n".join(
        f"{path}:{line}: '{hit}' is a phone number the adapter refuses (no area code, or an area code off the "
        f"allow-list). Write '{suggestion(hit)}' instead: +1, an area code from GEOGRAPHIC_AREA_CODES ({DEFAULT_AREA} "
        "unless the number has its own), 555, a line from 0100 to 0199. If this test feeds a malformed number on "
        "purpose, build it at run time so it is not a literal."
        for path, line, hit in found)


def tracked(root=REPO):
    listed = subprocess.run(["git", "-C", str(root), "ls-files", "-z", "--", *SCANNED],
                            capture_output=True, check=True).stdout.decode()
    return [p for p in listed.split("\0") if p]


class TheTreeHoldsTheRule(unittest.TestCase):
    def test_every_phone_VALUE_under_packages_and_db_is_DIALABLE_FICTIONAL(self):
        found = violations(REPO, tracked())
        self.assertEqual(found, [], "\n" + report(found))


# ── the planted witnesses: the law's teeth and its silences, on files in a temporary directory ─────────────
SHORT = "+1" + "555" + "0161"
SHORT_DASHED = "+1-" + "555" + "-0161"
LOCAL = "555" + "-0161"
FORMATTED = "(" + "212" + ") 555" + "-0161"
OFF_LIST = "+1" + "911" + "555" + "0161"
DIALABLE = "+1" + "201" + "555" + "0161"
TEST_PATH = "packages/spine/tests/test_planted.py"


class ThePlantedFiles(unittest.TestCase):
    def found(self, files):
        with tempfile.TemporaryDirectory() as root:
            for path, text in files.items():
                full = os.path.join(root, path)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, "w", encoding="utf-8") as f:
                    f.write(text)
            return violations(root, list(files))

    def assertRed(self, files, number):
        found = self.found(files)
        self.assertEqual([hit for _, _, hit in found], [number], found)

    def assertSilent(self, files):
        self.assertEqual(self.found(files), [])

    # -- its teeth
    def test_a_SHORT_value_in_Python_is_red(self):
        for number in (SHORT, SHORT_DASHED, LOCAL, FORMATTED, OFF_LIST):
            with self.subTest(number=number):
                self.assertRed({TEST_PATH: f"ENDPOINT = {number!r}\n"}, number)

    def test_a_SHORT_value_in_SQL_is_red(self):
        self.assertRed({"db/fixtures/planted.sql":
                        f"INSERT INTO spine.member_contacts (endpoint) VALUES ('{SHORT}');\n"}, SHORT)

    def test_a_SHORT_value_inside_a_quoted_SQL_literal_in_a_Python_string_is_red(self):
        self.assertRed({TEST_PATH: f"SQL = \"INSERT INTO t VALUES ('{SHORT}', 'x')\"\n"}, SHORT)

    def test_a_SHORT_value_inside_JSON_in_a_Python_string_is_red(self):
        self.assertRed({TEST_PATH: "BODY = '{\"endpoint\": \"" + SHORT + "\"}'\n"}, SHORT)

    def test_a_value_in_a_migration_LATER_than_the_landed_ones_is_red(self):
        # A fixed number, never derived from the constant: raising LANDED_THROUGH by hand must turn this red.
        later = "db/migrations/0144_planted.sql"
        self.assertRed({later: f"INSERT INTO t VALUES ('{SHORT}');\n"}, SHORT)

    def test_in_a_HANDOFF_file_every_spelling_but_the_handoffs_own_is_red(self):
        self.assertRed({TEST_PATH: f"# drives emergency_handoff\nA = {LOCAL!r}\nB = {SHORT!r}\n"}, SHORT)

    def test_the_handoffs_own_form_OUTSIDE_a_handoff_file_is_red(self):
        self.assertRed({TEST_PATH: f"A = {LOCAL!r}\n"}, LOCAL)

    def test_the_MESSAGE_says_exactly_what_to_write(self):
        text = report(self.found({TEST_PATH: f"A = {SHORT!r}\nB = {FORMATTED!r}\n"}))
        self.assertIn(f"'{SHORT}' is a phone number the adapter refuses", text)
        self.assertIn("Write '+1" + "201" + "555" + "0161' instead", text)
        self.assertIn("Write '+1" + "212" + "555" + "0161' instead", text)

    # -- its silences
    def test_a_DIALABLE_value_is_silent(self):
        self.assertSilent({TEST_PATH: f"ENDPOINT = {DIALABLE!r}\n",
                           "db/fixtures/planted.sql": f"INSERT INTO t VALUES ('{DIALABLE}');\n"})

    def test_PROSE_is_silent(self):
        self.assertSilent({TEST_PATH: f'"""A docstring naming {SHORT}."""\n# a comment naming {SHORT}\n'
                                      f"def f():\n    \"\"\"{SHORT}\"\"\"\n    '{SHORT}'\n",
                           "db/fixtures/planted.sql": f"-- a comment naming '{SHORT}'\n/* and '{SHORT}' */\n"})

    def test_a_number_INSIDE_WORDS_is_silent(self):
        self.assertSilent({TEST_PATH: f"TEXT = 'call {SHORT} after six'\nLINE = 'Campus Safety at {LOCAL} (demo)'\n"})

    def test_a_number_BUILT_AT_RUN_TIME_is_silent(self):
        self.assertSilent({TEST_PATH: "ENDPOINT = '+1' + '555' + '0161'\n"})

    def test_a_LANDED_migration_is_silent(self):
        landed = "db/migrations/0143_planted.sql"
        self.assertSilent({landed: f"INSERT INTO t VALUES ('{SHORT}');\n"})

    def test_a_FOUNDER_PATH_is_silent_and_a_test_path_beside_it_is_not(self):
        founder = "db/apply_harness.py"
        klass, _ = tier.classify(founder, tier.load_map())
        self.assertIn("founder", tier.NEEDS[klass])
        self.assertSilent({founder: f"ENDPOINT = {SHORT!r}\n"})
        self.assertRed({founder: f"ENDPOINT = {SHORT!r}\n", TEST_PATH: f"ENDPOINT = {SHORT!r}\n"}, SHORT)

    def test_the_handoffs_own_form_in_a_HANDOFF_file_is_silent(self):
        for mark in HANDOFF_MARKS:
            with self.subTest(mark=mark):
                self.assertSilent({TEST_PATH: f"# {mark}\nCONTACT = {{'contact_ref': 'desk', 'endpoint': {LOCAL!r}}}\n"})

    def test_an_EMPTY_new_module_and_a_file_outside_the_law_are_silent(self):
        self.assertSilent({TEST_PATH: "", "web/src/planted.ts": f"const A = '{SHORT}'\n",
                           "packages/spine/tests/planted.md": f"{SHORT}\n"})


if __name__ == "__main__":
    unittest.main()
