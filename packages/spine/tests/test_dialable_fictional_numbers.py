"""THE FICTIONAL CAMPUS'S NUMBERS ARE DIALABLE (#502 slice two): a law about the tree, like the fictional-data test.

Every phone number the tree hands the product as a VALUE (a fixture, a seed, a test's recipient, a roster's
endpoint) must be in the dialable fictional form that slice one's adapter will text: `+1`, an area code from
`twilio_shape.GEOGRAPHIC_AREA_CODES`, `555`, a line from `0100` to `0199`, with no separators. The rule is the
product's own, `is_dialable_fictional_number`; this module holds no copy of it. A short form (`+1555 01xx`,
`555-01xx`) is refused by the adapter as a real provider would refuse it, and a page to a refused number is never
sent again: a fixture in that form would teach the tree a number the product cannot reach.

WHAT IS A VALUE. In a tracked `.py`, `.pyi`, `.sql` or `.json` file under `packages/`, `db/` or `tools/` (where the
product's doors, seeds, fixtures and scripts live), a match of the register's own patterns (`pii.PHONE`,
`pii.FICTIONAL_LOCAL_PHONE`) is a value when it is the whole of a string literal, the whole of a quoted segment inside
one (a SQL or JSON value embedded in a string), or the target a `tel:` URI ends on. Python is read through `ast`, so
comments never reach the check, and a docstring or any other bare string statement is prose. SQL is read by its own
quoting: `''` inside a literal, a backslash escape after `E'`, and a dollar-quoted body, which is read again as SQL
and is a value itself only when it is wholly the number; `--` and `/* */` outside quotes are prose. JSON is read by
`json`: every string in it is data.

WHAT IS NOT CHECKED, EACH BY STRUCTURE, NEVER BY A LIST OF FILES:
1. Prose: comments, docstrings, bare string statements; documents are not scanned at all. The law's own text
   (`555-01xx`) is prose.
2. A number inside words: a literal that holds other text too (a member's message, a displayed line).
3. A wall's paths: every class that asks for an approval, the founder's or an approver's (`road/tier.classify`,
   `road/tier.NEEDS`). The floors' probes, the pins of his words and the checks hold short or malformed fictional
   numbers on purpose (a spelling a test must refuse, a ratified sentence byte for byte); a change to one is a
   wall's change, and this check never asks for one.
4. Migrations numbered at or below `LANDED_THROUGH`, every migration on the tree this check landed with: migrations
   are append-only, so a later one is checked.
5. The governed emergency handoff's ruled endpoint form, exactly `555-01xx`, in ONE place only: a literal that is a
   contact's endpoint (the value of an `endpoint` key or keyword, a constant inside a `contacts` key or keyword, or
   a quoted value right after `"endpoint":` inside a string), in a file whose CODE reaches the handoff
   (`drives_the_handoff`): a mark (`triage.handoff`, `handoff_fake`, `emergency-handoff`, `emergency_handoff`) as a
   WHOLE token of an import, a name or an attribute chain; a string that is a route or a dotted path holding a mark
   as a whole token; or SQL that, outside its comments, writes one of the handoff's own `spine.emergency_handoff...`
   tables. A name or attribute chain is read by its names only. A comment, a docstring, an assertion message or an
   error text with white space, a bare organ word (alone, or as a string inside a chain), a SQL read of those tables
   and a write named only in a SQL comment do not open the gate by themselves. A roster number, a bare constant or a
   SQL column value in that form is checked even in a handoff file, and so is every other spelling. The handoff's
   route, its landed migration 0127 and its fixture fake hold that form; #836 owns moving it, and deletes this
   clause when it does.

   THE GATE JUDGES BY PLACE, NOT BY FLOW. It reads where a mark stands in the code, never what the code does with
   it, so it errs both ways:
   - Some code that truly drives the handoff does not open it. Its own `555-01xx` contact then turns red, the safe
     direction: write that contact at run time. Examples: a sibling relative import inside `triage/`
     (`from .handoff import x`); a route built by concatenation from a bare segment; a table name built in pieces; a
     write to quoted identifiers, through a SQL function or after `SET search_path`; a write through a helper in
     another module; `getattr`, `__import__` or an f-string module path.
   - Some files that merely mention a route, a dotted path, a name or a write open it: a needle asserting a route was
     NOT called, a dotted event name in a needle, a URL in a log line, a SQL write in a list of refused statements, a
     class attribute named exactly `handoff_fake`. In such a file any number in the handoff's form at a contact
     position passes.
   Neither error holds a wrong value on the tree this law landed with; #836 deletes the clause.

A test that feeds a malformed number on purpose builds it at run time (`"+1" + "555" + "0142"`), as `test_pii.py`
and the fictional register already require for shapes outside the register. So no list of exempt tests ever grows,
and a new module with no phone-shaped value is silent.

WHAT THIS LAW CANNOT SEE (none of it exists in the tree it landed with; each is a door for a later change to watch):
- A number built at run time: an f-string, a concatenation, a formatted or encoded string. By design: that is how a
  spelling test keeps its malformed spellings.
- A number inside a CSV row, a form-encoded body (`%2B...`), or any other format packed into a string: no structure
  separates its fields from prose.
- `.yaml` files (no reader without a new dependency); web `.ts` and `.tsx` (the founder's displayed safety line
  lives there; no product door reads them); `evals/` (an eval case's sender is an inbound number, which need not be
  dialable: ruling 322's Q-001 gives every inbound text an owner); any folder outside `SCANNED`.
- The handoff clause's residue, until #836 deletes the clause: ANY number in the handoff's form at a contact
  position (an `endpoint` key or keyword, inside `contacts`, or after `"endpoint":` in a string), in ANY file the
  gate opens, passes, whoever's number it is: a member's, a pager's or the handoff's own. The law cannot tell them
  apart: the handoff's own code defines only the pattern, not the numbers, so the difference is the value's flow,
  not its place. What the law does hold, by property and never by a list: a literal in that form anywhere else is
  red, and so is any other spelling, in every file.
WHAT IT HOLDS WRONGLY RED (the safe direction; each is written at run time instead):
- A test needle that reads back the displayed safety line (`assertIn("555-0199", page)`), and the displayed line
  written as a `tel:` link in a page a Python module renders.
- A `.json` file that is not one JSON document (a byte-order mark, or JSON Lines): the law fails with a sentence
  naming the file and what to do.
- A number in quotes inside prose (`'call "555-0161" now'`): the quoted segment reads as a value.
- A file that drives the handoff only in a way the gate does not read (the first list under "THE GATE JUDGES BY
  PLACE"), only by a bare organ word, or only by reading its tables: its `555-01xx` contact is red.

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
SCANNED = ("packages/", "db/", "tools/")
#: The file kinds read: Python (and its stubs) through `ast`, SQL by its own quoting rules, JSON by `json`.
READ = (".py", ".pyi", ".sql", ".json")
#: Every migration on the tree this check landed with. Never raised by hand: a migration added later is checked.
LANDED_THROUGH = 143
#: The area code a short form is suggested under (the code slice one's tests already use).
DEFAULT_AREA = "201"
HANDOFF_FORM = re.compile(r"\A555-01\d\d\Z")
HANDOFF_MARKS = ("triage.handoff", "handoff_fake", "emergency-handoff", "emergency_handoff")
#: Inside a string (a JSON body handed to the handoff), a quoted value right after this key is a contact's endpoint.
_JSON_ENDPOINT = re.compile(r"""["']endpoint["']\s*:\s*\Z""")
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
        # A `tel:` URI's target is handed to a dialer: a value when the URI ends there (a quote or the literal's end).
        dialled = literal[:at].endswith("tel:") and (after == "" or after in _QUOTES)
        if whole or quoted or dialled:
            out.append((at, hit))
    return out


def _in_contact(literal: str, at: int) -> bool:
    """Inside a string: is the value at `at` quoted right after an `"endpoint":` key (a contact in a JSON body)?"""
    return at > 0 and literal[at - 1] in _QUOTES and bool(_JSON_ENDPOINT.search(literal[:at - 1]))


def _contact_constants(tree) -> set:
    """ids of the string constants that ARE a contact's endpoint by their place in the code: the value of an
    `endpoint` key or keyword, or any constant inside a `contacts` key's or keyword's value. The governed handoff's
    contacts are written only so; a roster's `primary_endpoint`, a bare constant, or a SQL column value is not."""
    found = set()

    def every_constant(node):
        return {id(n) for n in ast.walk(node) if isinstance(n, ast.Constant)}
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            for key, value in zip(node.keys, node.values):
                name = key.value if isinstance(key, ast.Constant) else None
                if name == "endpoint" and isinstance(value, ast.Constant):
                    found.add(id(value))
                elif name == "contacts":
                    found |= every_constant(value)
        elif isinstance(node, ast.keyword):
            if node.arg == "endpoint" and isinstance(node.value, ast.Constant):
                found.add(id(node.value))
            elif node.arg == "contacts":
                found |= every_constant(node.value)
    return found


def _prose(tree) -> set:
    """ids of the string constants that are prose: docstrings and every other bare string statement."""
    return {id(node.value) for node in ast.walk(tree)
            if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant)
            and isinstance(node.value.value, (str, bytes))}


def _python_values(text: str, tree=None):
    """[(line, number, is_contact_endpoint)] for every value in a Python source."""
    tree = tree or ast.parse(text)
    prose, contacts = _prose(tree), _contact_constants(tree)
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
            contact = (id(node) in contacts and value.strip() == hit) or _in_contact(value, at)
            out.append((node.lineno + value[:at].count("\n"), hit, contact))
    return out


def python_values(text: str):
    """[(line, number)] for every value in a Python source. Comments are not in the tree `ast` builds; docstrings
    and bare string statements are prose."""
    return [(line, hit) for line, hit, _ in _python_values(text)]


_DOLLAR = re.compile(r"\$([A-Za-z_][A-Za-z_0-9]*)?\$")


def _sql_scan(text: str, base: int = 0):
    """Walk SQL once: [(offset, literal_text)] for each string literal, and the code outside comments (for marks).
    A single-quoted literal ends at a lone quote (`''` is a quote inside it; after `E`, a backslash escapes the next
    character); a dollar-quoted body (`$$...$$`, `$tag$...$tag$`) is itself SQL, walked again, and is also a literal
    of its own (a bare `$$value$$`). `--` and `/* */` outside quotes are comments, which are prose."""
    literals, code, i, n = [], [], 0, len(text)
    while i < n:
        if text.startswith("--", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
        elif text[i] == "$" and _DOLLAR.match(text, i) and not (i and (text[i - 1].isalnum() or text[i - 1] == "_")):
            tag = _DOLLAR.match(text, i).group(0)
            j = text.find(tag, i + len(tag))
            j = n if j < 0 else j
            body = text[i + len(tag):j]
            literals.append((base + i + len(tag), body))
            inner_literals, inner_code = _sql_scan(body, base + i + len(tag))
            literals += inner_literals
            code.append(inner_code)
            i = j + len(tag)
        elif text[i] == "'":
            escaped = i and text[i - 1] in "Ee" and not (i > 1 and (text[i - 2].isalnum() or text[i - 2] == "_"))
            j = i + 1
            while j < n:
                if escaped and text[j] == "\\":
                    j += 2
                    continue
                if text[j] == "'" and text[j + 1:j + 2] == "'":
                    j += 2
                    continue
                if text[j] == "'":
                    break
                j += 1
            literals.append((base + i + 1, text[i + 1:j]))
            code.append(text[i:j + 1])
            i = j + 1
        else:
            code.append(text[i])
            i += 1
    return literals, "".join(code)


def _sql_values(text: str):
    """[(line, number, is_contact_endpoint)] for every value in SQL: in each string literal, the whole of it or a
    quoted segment inside it. A dollar-quoted body counts only when it is wholly the number (inside, its own literals
    are read as literals)."""
    literals, _ = _sql_scan(text)
    out = []
    for start, literal in literals:
        dollar = start > 0 and text[start - 1] == "$"
        for at, hit in _values_in(literal):
            if dollar and literal.strip() != hit:
                continue
            out.append((text.count("\n", 0, start + at) + 1, hit, _in_contact(literal, at)))
    return out


def sql_values(text: str):
    """[(line, number)] for every value in SQL: each string literal (comments outside quotes are prose)."""
    return [(line, hit) for line, hit, _ in _sql_values(text)]


def _json_values(text: str):
    """[(line, number, is_contact_endpoint)] for every value in a JSON document: each string, key or value, read by
    `json` (a JSON file has no comments, and every string in it is data)."""
    import json
    out, seen = [], {}

    def walk(node, key=None):
        if isinstance(node, dict):
            for k, v in node.items():
                walk(k)
                walk(v, k)
        elif isinstance(node, list):
            for v in node:
                walk(v, key)
        elif isinstance(node, str):
            for at, hit in _values_in(node):
                where = text.find(hit, seen.get(hit, 0))
                seen[hit] = where + 1 if where >= 0 else 0
                line = text.count("\n", 0, max(where, 0)) + 1
                out.append((line, hit, key == "endpoint" and node.strip() == hit))
    try:
        document = json.loads(text)
    except ValueError as e:
        raise Unreadable(getattr(e, "lineno", 1)) from None
    walk(document)
    return out


class Unreadable(Exception):
    """A `.json` file the law cannot read as one JSON document."""

    def __init__(self, line):
        super().__init__(line)
        self.line = line


#: What `violations` reports for a file it cannot read, in place of a number.
UNREADABLE = "<not one JSON document>"


def checked(path: str, the_map) -> bool:
    """Is `path` under the law? (a file kind in `READ`, under `SCANNED`, not a wall's path, not a landed
    migration.)"""
    if not path.startswith(SCANNED) or not path.endswith(READ):
        return False
    klass, _ = tier.classify(path, the_map)
    if {"founder", "approval"} & set(tier.NEEDS.get(klass, ())):  # a wall: the founder's or an approver's
        return False
    migration = _MIGRATION.match(path)
    return not (migration and int(migration.group(1)) <= LANDED_THROUGH)


_TOKEN = re.compile(r"[A-Za-z0-9_-]+")
#: A SQL statement that WRITES one of the handoff's own tables (`spine.emergency_handoff...`). A read does not count.
_WRITES_THE_HANDOFF = re.compile(
    r"\b(?:insert\s+into|update|delete\s+from|merge\s+into)\s+spine\.emergency_handoff\w*", re.IGNORECASE)


def _carries(text: str) -> bool:
    """Does `text` hold a mark as WHOLE tokens of code? A token is a run of letters, digits, `_` and `-`; the mark
    `triage.handoff` is the two tokens `triage`, `handoff` in a row. `emergency_handoffs_seen`,
    `no_emergency_handoff` and `emergency_handoff_report_tools` hold no mark."""
    tokens = _TOKEN.findall(text)
    for mark in HANDOFF_MARKS:
        parts = mark.split(".")
        if any(tokens[i:i + len(parts)] == parts for i in range(len(tokens) - len(parts) + 1)):
            return True
    return False


def _names(node) -> str:
    """A name or attribute chain read by its NAMES only: `a.b.c` reads `a.b.c`; a chain that starts from a subscript
    or a call (`out['errors']['emergency_handoff'].startswith`) reads only the attribute names after it, never the
    strings inside it."""
    names = []
    while isinstance(node, ast.Attribute):
        names.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        names.append(node.id)
    return ".".join(reversed(names))


def _string_reaches(value: str) -> bool:
    """Does a string constant reach the handoff? Only in two shapes:
    1. it holds no white space and is a route or a dotted path (it has a `/` or a `.`) in which a mark is a whole
       token: `/api/console/cards/x/emergency-handoff`, `packages.spine.triage.handoff` handed to an importer or a
       patch;
    2. it is SQL that, outside its own comments, writes one of the handoff's own tables.
    So a bare word (`'emergency_handoff'` as a dict key or an event kind), an assertion message, an error text, a SQL
    read of the handoff's tables and a write named only in a SQL comment do not open the gate through this string."""
    if re.search(r"\s", value):
        return bool(_WRITES_THE_HANDOFF.search(_sql_scan(value)[1]))
    return ("/" in value or "." in value) and _carries(value)


def drives_the_handoff(path: str, text: str, tree=None) -> bool:
    """Does the CODE of this file reach the governed handoff? Python, by `ast`, a mark as a whole token (`_carries`)
    of: an import (`import`, `from ... import`, joined to the module as written, so an aliased or star import counts,
    and a relative one when its written module names the mark: `from ..triage import handoff`), a name, or an
    attribute chain read by its names (`_names`); or a string constant that is not prose, in one of
    `_string_reaches`' two shapes (which also covers `importlib.import_module("...triage.handoff")`). SQL: a
    statement, outside comments, that writes the handoff's tables. It judges by PLACE, not by flow (see the header).
    A comment or a docstring never opens the clause."""
    if path.endswith(".sql"):
        return bool(_WRITES_THE_HANDOFF.search(_sql_scan(text)[1]))
    if path.endswith(".json"):
        return False
    tree = tree or ast.parse(text)
    prose = _prose(tree)
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            if any(_carries(alias.name) for alias in node.names):
                return True
        elif isinstance(node, ast.ImportFrom):
            module = node.module or ""
            if _carries(module) or any(_carries(f"{module}.{alias.name}") for alias in node.names):
                return True
        elif isinstance(node, (ast.Name, ast.Attribute)):
            if _carries(_names(node)):
                return True
        elif isinstance(node, ast.Constant) and id(node) not in prose:
            value = node.value.decode("utf-8", "replace") if isinstance(node.value, bytes) else node.value
            if isinstance(value, str) and _string_reaches(value):
                return True
    return False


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
        if path.endswith((".py", ".pyi")):
            tree = ast.parse(text)
            values = _python_values(text, tree)
        else:
            tree = None
            try:
                values = _sql_values(text) if path.endswith(".sql") else _json_values(text)
            except Unreadable as e:
                out.append((path, e.line, UNREADABLE))
                continue
        handoff = None
        for line, hit, contact in values:
            if is_dialable_fictional_number(hit):
                continue
            if contact and HANDOFF_FORM.match(hit):
                if handoff is None:
                    handoff = drives_the_handoff(path, text, tree)
                if handoff:
                    continue
            out.append((path, line, hit))
    return out


def handoff_files(root, paths, the_map=None):
    """The files under the law whose code drives the handoff (the clause's gate), for the record."""
    the_map = the_map or tier.load_map()
    out = []
    for path in sorted(paths):
        full = os.path.join(root, path)
        if checked(path, the_map) and os.path.isfile(full):
            if drives_the_handoff(path, open(full, encoding="utf-8").read()):
                out.append(path)
    return out


def report(found) -> str:
    return "\n".join(
        f"{path}:{line}: this .json file is not one JSON document (a byte-order mark, JSON Lines, or a syntax error), "
        "so the law cannot read its values. Save it as UTF-8 with no byte-order mark, as one JSON document; JSON "
        "Lines belongs in a .jsonl file." if hit == UNREADABLE else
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
#: Each mark as CODE carries it, a whole token: an import, a joined `from` import, a route string, a call by name.
IN_CODE = {"triage.handoff": "from packages.spine.triage import handoff\n",
           "handoff_fake": "from packages.spine.triage.handoff_fake import GovernedHandoffFake\n",
           "emergency-handoff": "ROUTE = '/api/console/cards/x/emergency-handoff'\n",
           "emergency_handoff": "emergency_handoff(card)\n"}
#: Each place the handoff's code writes a contact's endpoint.
CONTACT_PLACES = {"an endpoint key": "CONTACT = {{'contact_ref': 'desk', 'endpoint': {n!r}}}\n",
                  "an endpoint keyword": "fake.send(endpoint={n!r}, body='Fictional SMS')\n",
                  "a contacts keyword": "replace(rendered, contacts=(('desk', {n!r}),))\n",
                  "a JSON body": "RAW = '{{\"contacts\": [{{\"endpoint\": \"{n}\"}}]}}'\n"}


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
        head = IN_CODE["handoff_fake"]
        self.assertRed({TEST_PATH: head + CONTACT_PLACES["an endpoint key"].format(n=SHORT)}, SHORT)

    def test_in_a_HANDOFF_file_the_handoffs_own_form_OUTSIDE_a_contact_is_red(self):
        """The exemption is per literal: a roster's number, a bare constant or a SQL column value in the local form
        is checked even in a file whose code drives the handoff."""
        head = IN_CODE["triage.handoff"]
        for body in (f"EP = {LOCAL!r}\n", f"ROSTER = {{'primary_endpoint': {LOCAL!r}}}\n",
                     f"SQL = \"INSERT INTO spine.oncall_roster (endpoint) VALUES ('{LOCAL}')\"\n"):
            with self.subTest(body=body):
                self.assertRed({TEST_PATH: head + body}, LOCAL)

    def test_a_mark_in_a_COMMENT_or_a_DOCSTRING_opens_nothing(self):
        contact = CONTACT_PLACES["an endpoint key"].format(n=LOCAL)
        for mark in HANDOFF_MARKS:
            for prose in (f"# unlike {mark}\n", f'"""Not {mark}."""\n'):
                with self.subTest(prose=prose):
                    self.assertRed({TEST_PATH: prose + contact}, LOCAL)

    def test_in_SQL_only_a_WRITE_to_the_handoffs_tables_opens_and_only_a_contact_in_a_body_is_exempt(self):
        writes = "INSERT INTO spine.emergency_handoff_artifacts (payload) VALUES ("
        self.assertSilent({"db/fixtures/planted.sql": writes + "'{\"endpoint\": \"" + LOCAL + "\"}');\n"})
        for sql in ("-- " + writes + "\nINSERT INTO t (payload) VALUES (",           # the write only in a comment
                    "SELECT count(*) FROM spine.emergency_handoffs;\nINSERT INTO t (payload) VALUES (",  # a read
                    "INSERT INTO t (kind, payload) VALUES ('emergency_handoff', "):  # the organ's word as data
            with self.subTest(sql=sql):
                self.assertRed({"db/fixtures/planted.sql": sql + "'{\"endpoint\": \"" + LOCAL + "\"}');\n"},
                               LOCAL)
        self.assertRed({"db/fixtures/planted.sql": writes + "'" + LOCAL + "');\n"}, LOCAL)

    def test_a_mark_counts_only_as_a_WHOLE_TOKEN_of_code(self):
        """A name, an attribute or an import whose text merely CONTAINS a mark opens nothing (round two's H2)."""
        contact = CONTACT_PLACES["an endpoint keyword"].format(n=LOCAL)
        for code in ("emergency_handoffs_seen = 0\n", "def _a(self):\n    return self.no_emergency_handoff\n",
                     "import emergency_handoff_report_tools\n", "from packages.spine.triage import handoffs\n",
                     "from packages.spine.triage_handoff import x\n"):
            with self.subTest(code=code):
                self.assertRed({TEST_PATH: code + contact}, LOCAL)

    def test_a_STRING_opens_only_as_a_route_a_dotted_path_or_SQL_writing_the_handoffs_tables(self):
        contact = CONTACT_PLACES["an endpoint keyword"].format(n=LOCAL)
        closed = ("def _m(t):\n    t.assertTrue(True, 'a reply never opens an emergency_handoff')\n",
                  "def _e():\n    raise AssertionError('an emergency_handoff was opened by a reply')\n",
                  "SEEN = {'emergency_handoff': 0}\n",
                  "KINDS = ['emergency_handoff']\n",
                  "SQL = 'SELECT count(*) FROM spine.emergency_handoffs WHERE tenant_id = %s'\n")
        for code in closed:
            with self.subTest(closed=code):
                self.assertRed({TEST_PATH: code + contact}, LOCAL)
        opened = ("ROUTE = '/api/console/cards/x/emergency-handoff'\n",
                  "TARGET = 'packages.spine.triage.handoff.load_authority'\n",
                  "SQL = 'INSERT INTO spine.emergency_handoff_artifacts (payload) VALUES (%s)'\n")
        for code in opened:
            with self.subTest(opened=code):
                self.assertSilent({TEST_PATH: code + contact})

    def test_these_IMPORT_spellings_open_the_clause_absolute_aliased_relative_with_its_module_star_importlib(self):
        """Not every spelling: a sibling relative import inside `triage/` (`from .handoff import x`) names no mark as
        written, and does not open the gate (declared in the header, the safe direction)."""
        contact = CONTACT_PLACES["an endpoint keyword"].format(n=LOCAL)
        for code in ("from packages.spine.triage.handoff import load_authority\n",
                     "from packages.spine.triage import handoff as H\n",
                     "import packages.spine.triage.handoff as H\n",
                     "from ..triage import handoff\n",
                     "from .handoff_fake import GovernedHandoffFake\n",
                     "from packages.spine.triage.handoff_fake import *\n",
                     "import importlib\nH = importlib.import_module('packages.spine.triage.handoff')\n"):
            with self.subTest(code=code):
                self.assertSilent({TEST_PATH: code + contact})

    def test_the_FOUNDERS_SAFETY_LINE_as_a_tel_link_in_a_rendered_page_is_red(self):
        """The safe direction, declared in the header: a page a Python module renders with the displayed line's
        `tel:` link holds it as a value. Such a module builds the link at run time from the displayed line."""
        line = "555" + "-0199"
        self.assertRed({"packages/spine/api/planted_page.py": f"LINK = '<a href=\"tel:{line}\">{line}</a>'\n"},
                       line)

    def test_a_JSON_file_that_is_not_ONE_DOCUMENT_fails_with_a_sentence(self):
        path = "packages/spine/tests/fixtures/planted.json"
        for name, text in {"a byte-order mark": "\ufeff" + '{"to": "' + DIALABLE + '"}\n',
                           "JSON Lines": '{"to": "' + DIALABLE + '"}\n{"to": "' + DIALABLE + '"}\n'}.items():
            with self.subTest(name):
                found = self.found({path: text})
                self.assertEqual([(p, hit) for p, _, hit in found], [(path, UNREADABLE)])
                said = report(found)
                self.assertIn(path, said)
                self.assertIn("not one JSON document", said)
                self.assertIn("Save it as UTF-8 with no byte-order mark", said)

    def test_the_kinds_the_law_reads_beside_Python_and_SQL(self):
        """JSON, stubs, `tools/`, a `tel:` target, a value after an `E'...'` escape, and a bare dollar-quoted value."""
        dollar = "$" + "$"
        cases = {"packages/spine/tests/fixtures/planted.json": '{"to": "' + SHORT + '"}\n',
                 "packages/spine/planted.pyi": f"ENDPOINT: str = {SHORT!r}\n",
                 "tools/planted.py": f"ENDPOINT = {SHORT!r}\n",
                 TEST_PATH: f"LINK = 'tel:{SHORT}'\n",
                 "db/fixtures/planted.sql": "INSERT INTO t VALUES (E'it" + "\\" + "'s', '" + SHORT + "');\n",
                 "db/fixtures/dollar.sql": "INSERT INTO t VALUES (" + dollar + SHORT + dollar + ");\n"}
        for path, text in cases.items():
            with self.subTest(path=path, text=text):
                self.assertRed({path: text}, SHORT)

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
        founder = "packages/spine/notes_DOSSIER.py"  # in the law's scope, and his own by the map: truly a founder's path
        klass, _ = tier.classify(founder, tier.load_map())
        self.assertEqual(klass, "WALL-FOUNDER")
        self.assertSilent({founder: f"ENDPOINT = {SHORT!r}\n"})
        self.assertRed({founder: f"ENDPOINT = {SHORT!r}\n", TEST_PATH: f"ENDPOINT = {SHORT!r}\n"}, SHORT)

    def test_an_APPROVERS_WALL_path_is_silent_and_a_test_path_beside_it_is_not(self):
        wall = "db/apply_harness.py"  # a floor's probe: a wall an approver approves
        klass, _ = tier.classify(wall, tier.load_map())
        self.assertEqual(set(tier.NEEDS[klass]) & {"founder", "approval"}, {"approval"})
        self.assertSilent({wall: f"ENDPOINT = {SHORT!r}\n"})
        self.assertRed({wall: f"ENDPOINT = {SHORT!r}\n", TEST_PATH: f"ENDPOINT = {SHORT!r}\n"}, SHORT)

    def test_the_handoffs_own_form_in_a_HANDOFF_file_is_silent(self):
        self.assertEqual(sorted(IN_CODE), sorted(HANDOFF_MARKS))
        for mark, head in IN_CODE.items():
            for place, contact in CONTACT_PLACES.items():
                with self.subTest(mark=mark, place=place):
                    self.assertSilent({TEST_PATH: head + contact.format(n=LOCAL)})

    def test_a_JSON_value_and_a_tel_target_in_WORDS_or_DIALABLE_are_silent(self):
        self.assertSilent({"packages/spine/tests/fixtures/planted.json": '{"to": "' + DIALABLE + '", '
                           '"text": "call ' + SHORT + ' after six"}\n',
                           TEST_PATH: f"LINK = 'tel:{DIALABLE}'\nTEXT = 'tel:{SHORT} is a demo line'\n"})

    def test_an_EMPTY_new_module_and_a_file_outside_the_law_are_silent(self):
        self.assertSilent({TEST_PATH: "", "web/src/planted.ts": f"const A = '{SHORT}'\n",
                           "packages/spine/tests/planted.md": f"{SHORT}\n"})


if __name__ == "__main__":
    unittest.main()
