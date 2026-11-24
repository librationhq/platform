"""THE CLOSED LISTS HOLD WHAT THE CODE WRITES (#923): a law about the tree and the database its migrations build.

Two closed lists live in CHECK constraints that a migration replaces WHOLE: the page subject kinds (the CHECK on
`spine.pages.subject_kind`) and the typed send-policy keys (the CHECK on `spine.send_policy.policy_key`). A change
that adds an entry drops the constraint and adds it again with the whole list as it stood on the main its author
read. Two such changes written against the same main each restate the list WITHOUT the other's entry, and whichever
lands second silently removes the first's: a fresh test database has no rows to refuse the new constraint, every
check is green, and the first change's pages then fail at insert time in a started product. A page owed to a human
(a report nobody opened, an appeal nobody answered) is never written, and nobody is told.

THE LAW. Every subject kind the product's code can write to `spine.pages`, and every policy key the product's code
reads or writes in `spine.send_policy`, is admitted by the LIVE constraint: the one the migrations leave in the
database this module builds, read from the catalog (`pg_constraint`), never from the migration files.

BY PROPERTY, NEVER BY TODAY'S LIST. Both sets are derived from the product's own code (every `.py` under
`packages/spine/` but its tests), through `ast`, so comments never reach the check and a docstring or any other
bare string statement is prose:
- THE KINDS. Every SQL string that inserts into `pages` is a writer; the value in its `subject_kind` slot is a
  quoted literal (a kind) or a placeholder, followed through the `execute` call's parameters to the expression that
  fills it. An expression is followed through module constants, `from` imports between product modules, and a
  function's parameters to every call site of that function (found by name resolution over imports, so an alias, a
  module attribute and a relative import are all seen, and another module's function of the same name is not). The
  database's own code (function bodies, trigger definitions, views) is read from the catalog: a page write there
  fails, because the derivation does not read its kind.
- THE KEYS. Every `policy_key` predicate in SQL that reads or writes `send_policy` (`= 'k'`, `IN ('a', 'b')`,
  `= %s`, `= ANY(%s)`, with the placeholders followed as above), and every literal key compared in the database's
  own code.
Whatever the derivation cannot read FAILS with a sentence naming the place, never skips: a value it cannot follow
(a local variable, an attribute of an object, a call), SQL built at run time (an f-string naming either table or
column, a `policy_key` predicate it cannot read, a string naming `policy_key` with no send-policy SQL in it), a read
of `send_policy` that names no key, an insert into `send_policy` (its key is in VALUES), an insert into `pages`
without a column list and VALUES or without `subject_kind`, several rows at once, an update that rewrites
`subject_kind`, and a reference to a writer or a key-carrying function that is not a call it can resolve.

THE CONSTRAINT IS READ ROBUSTLY. Constraints are found by the column they constrain (`conkey`), never by name, so a
rename is seen and a split intersects; no constraint on the column fails. The printed form is parsed with casts
removed (`= ANY (ARRAY['a'::text, ...])`, `col = 'a'::text`, a varchar column's `(col)::text`), and anything naming
the column it cannot read fails with the fragment. Every parsed entry, every derived entry and a sentinel are then
put to the database itself (the constraint's own expression, evaluated on a one-row SELECT with the other columns
NULL), and a disagreement fails: so a `NOT`, a `<>` or an arm that admits everything cannot pass as a list.

THE OTHER DIRECTION IS A REPORT. An entry the constraint admits that no code writes or reads is printed in the
test's output and never fails: a migration may land before its code.

WHAT THIS LAW CANNOT SEE (each is a door for a later change to watch):
- A module constant rebound at run time (`global` in a function, `setattr` on the module, `importlib`, `exec`): the
  derivation reads its one binding in the source. (A value held by an object, a call's result or a local variable is
  not followed either, but it FAILS with a sentence.)
- SQL assembled from pieces whose pieces do not each name the table or the column: `"SELECT value FROM spine." +
  table` names no table the reader knows. A piece that names `policy_key`, `send_policy` after a SQL verb, or an
  insert into `pages` does fail.
- psycopg's `sql.SQL`/`sql.Identifier` composition naming a table or a column as an identifier.
- A key used only in Python (`policy["quiet_hours"]`) after a read that fetched it: the SQL read is what is held.
- Database code whose dynamic SQL (`EXECUTE`) builds the table's name from pieces, and a page written by a rule.
- Anything that is not Python under `packages/spine/` (tools, evals, the apply harness, `.sql` or `.json` files):
  it is not the product's code.
- A key the CHECK admits only for SOME values (an arm with a condition that is false when `value` is NULL) reads as
  refused by the database's evaluation and FAILS (the safe direction): write the arm so a NULL value leaves it NULL.

NON-VACUITY IS PROVED ON PLANTED TREES AND PLANTED CONSTRAINTS. The assertions over the real tree are the law itself
(each derived entry is admitted; the derivation read everything it met; it read at least one writer, one call and
one key), never a count: a later change that honestly removes a kind or a key must not turn this red.
"""
from __future__ import annotations

import ast
import itertools
import os
import pathlib
import re
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg import sql  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402

REPO = pathlib.Path(__file__).resolve().parents[3]
#: The product: every Python module under this folder but its tests.
PRODUCT = "packages/spine"
EXCLUDED = ("packages/spine/tests/",)
PAGES = ("spine.pages", "subject_kind")
POLICY = ("spine.send_policy", "policy_key")
#: Put to the database's own evaluation of each constraint: a closed list refuses it.
SENTINEL = "zz_no_such_entry_923"
#: How far a value is followed (constants, imports, parameters to call sites) before the derivation gives up loudly.
DEPTH = 8

_LIT = r"'((?:[^']|'')*)'"
_PLACEHOLDER = r"(%s|%\(\w+\)s)"
_TABLE_PAGES = r"""(?:(?:spine|"spine")\s*\.\s*)?(?:pages|"pages")(?![\w.])"""
_TABLE_POLICY = r"""(?:(?:spine|"spine")\s*\.\s*)?(?:send_policy|"send_policy")(?![\w.])"""
_PAGE_INSERT = re.compile(r"\bINSERT\s+INTO\s+" + _TABLE_PAGES, re.I)
_PAGE_UPDATE = re.compile(r"\bUPDATE\s+(?:ONLY\s+)?" + _TABLE_PAGES + r"(.*?)\bSET\b(.*?)(?=\bWHERE\b|\bRETURNING\b"
                          r"|\bFROM\b|\Z)", re.I | re.S)
_PAGE_COPY = re.compile(r"\b(?:COPY|MERGE\s+INTO)\s+" + _TABLE_PAGES, re.I)
_POLICY_SQL = re.compile(r"\b(?:FROM|JOIN|UPDATE|INTO)\s+(?:ONLY\s+)?" + _TABLE_POLICY, re.I)
_POLICY_INSERT = re.compile(r"\b(?:INSERT\s+INTO|MERGE\s+INTO|COPY)\s+" + _TABLE_POLICY, re.I)
_POLICY_COL = re.compile(r"(?<![\w.])(?:\w+\.)?policy_key(?!\w)")
_KIND_COL = re.compile(r"(?<![\w.])(?:\w+\.)?subject_kind(?!\w)")
_OPERATOR = re.compile(r"\s*(?:=|<>|!=|<|>|~|\bIN\b|\bLIKE\b|\bILIKE\b|\bANY\b|\bIS\b|\bSIMILAR\b|\bBETWEEN\b"
                       r"|\bNOT\b)", re.I)


class Unread(Exception):
    """A value the derivation cannot follow; its message is the reason, the caller adds the place."""


def _unquote(text: str) -> str:
    return text.replace("''", "'")


# ── the product's modules, read through `ast` ──────────────────────────────────────────────────────────────

class Module:
    def __init__(self, name: str, rel: str, source: str):
        self.name, self.rel = name, rel
        self.tree = ast.parse(source, filename=rel)
        self.parent: dict[ast.AST, ast.AST] = {}
        for node in ast.walk(self.tree):
            for child in ast.iter_child_nodes(node):
                self.parent[child] = node
        #: Bare string statements (docstrings among them) are prose.
        self.prose = {id(n.value) for n in ast.walk(self.tree)
                      if isinstance(n, ast.Expr) and isinstance(n.value, ast.Constant)
                      and isinstance(n.value.value, str)}
        self.defs: dict[str, ast.AST] = {}
        self.assigns: dict[str, list[ast.AST]] = {}
        for stmt in self.tree.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                self.defs[stmt.name] = stmt
            elif isinstance(stmt, ast.Assign):
                for target in stmt.targets:
                    if isinstance(target, ast.Name):
                        self.assigns.setdefault(target.id, []).append(stmt.value)
            elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name) and stmt.value is not None:
                self.assigns.setdefault(stmt.target.id, []).append(stmt.value)
            elif isinstance(stmt, ast.AugAssign) and isinstance(stmt.target, ast.Name):
                self.assigns.setdefault(stmt.target.id, []).append(stmt)
        #: local name -> ("module", dotted) or ("symbol", dotted module, name); imports at any depth.
        self.imports: dict[str, tuple] = {}
        package = name if rel.endswith("__init__.py") else name.rpartition(".")[0]
        for node in ast.walk(self.tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.asname:
                        self.imports[alias.asname] = ("module", alias.name)
                    else:
                        head = alias.name.split(".")[0]
                        self.imports[head] = ("module", head)
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    base = package.split(".")
                    base = base[:len(base) - (node.level - 1)] if node.level > 1 else base
                    source_mod = ".".join(base + ([node.module] if node.module else []))
                else:
                    source_mod = node.module or ""
                for alias in node.names:
                    if alias.name != "*":
                        self.imports[alias.asname or alias.name] = ("symbol", source_mod, alias.name)

    def where(self, node) -> str:
        return f"{self.rel}:{getattr(node, 'lineno', '?')}"

    def enclosing(self, node):
        node = self.parent.get(node)
        while node is not None and not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda)):
            node = self.parent.get(node)
        return node


class Index:
    def __init__(self, root):
        self.root = pathlib.Path(root)
        self.modules: dict[str, Module] = {}
        #: Where each string literal the evaluator followed is written: a derived entry names its own line.
        self.origins: dict[str, set[str]] = {}
        for path in sorted((self.root / PRODUCT).rglob("*.py")):
            rel = path.relative_to(self.root).as_posix()
            if any(rel.startswith(x) for x in EXCLUDED) or "__pycache__" in rel:
                continue
            dotted = rel[:-3].replace("/", ".")
            if dotted.endswith(".__init__"):
                dotted = dotted[: -len(".__init__")]
            self.modules[dotted] = Module(dotted, rel, path.read_text(encoding="utf-8"))

    # what a name or an attribute chain refers to: ("module", dotted), ("def", module, name), or None
    def refers(self, mod: Module, node):
        if isinstance(node, ast.Name):
            if node.id in mod.imports:
                kind = mod.imports[node.id]
                if kind[0] == "module":
                    return kind
                dotted = f"{kind[1]}.{kind[2]}"
                if dotted in self.modules:
                    return ("module", dotted)
                return ("def", kind[1], kind[2])
            if node.id in mod.defs or node.id in mod.assigns:
                return ("def", mod.name, node.id)
            return None
        if isinstance(node, ast.Attribute):
            base = self.refers(mod, node.value)
            if base is not None and base[0] == "module":
                dotted = f"{base[1]}.{node.attr}"
                if dotted in self.modules:
                    return ("module", dotted)
                return ("def", base[1], node.attr)
        return None

    def calls_to(self, target: tuple[str, str]):
        """Every call of the module-level function `target` in the product, and every reference to it that is not
        a call the derivation can read (passed as a value, called through an object, `*args`, `**kwargs`)."""
        calls, problems = [], []
        for mod in self.modules.values():
            for node in ast.walk(mod.tree):
                if not isinstance(node, (ast.Name, ast.Attribute)):
                    continue
                if isinstance(node, ast.Name) and not isinstance(node.ctx, ast.Load):
                    continue
                ref = self.refers(mod, node)
                parent = mod.parent.get(node)
                if ref == ("def", *target):
                    if isinstance(parent, ast.Attribute):
                        continue   # the base of a longer chain; the chain itself is judged
                    if isinstance(parent, ast.Call) and parent.func is node:
                        if any(isinstance(a, ast.Starred) for a in parent.args) or any(
                                k.arg is None for k in parent.keywords):
                            problems.append(f"{mod.where(node)}: calls `{target[1]}` with *args or **kwargs")
                        else:
                            calls.append((mod, parent))
                    else:
                        problems.append(f"{mod.where(node)}: refers to `{target[1]}` without calling it (passed as "
                                        "a value), so its callers cannot be found")
                elif (isinstance(node, ast.Attribute) and node.attr == target[1] and ref is None
                      and self.refers(mod, node.value) is None):
                    problems.append(f"{mod.where(node)}: `.{target[1]}` on an object; the derivation cannot tell "
                                    f"whether it is `{target[0]}.{target[1]}`")
        return calls, problems

    # ── the evaluator: what values an expression can hold, or Unread ────────────────────────────────────────
    def values(self, mod: Module, node, depth=0) -> list:
        if depth > DEPTH:
            raise Unread(f"followed more than {DEPTH} steps")
        if isinstance(node, ast.Constant):
            if isinstance(node.value, str):
                self.origins.setdefault(node.value, set()).add(mod.where(node))
            return [node.value]
        if isinstance(node, (ast.Tuple, ast.List, ast.Set)):
            if any(isinstance(e, ast.Starred) for e in node.elts):
                raise Unread("a starred element")
            parts = [self.values(mod, e, depth + 1) for e in node.elts]
            make = {ast.Tuple: tuple, ast.List: list, ast.Set: lambda xs: list(dict.fromkeys(xs))}[type(node)]
            return [make(list(combo)) for combo in itertools.islice(itertools.product(*parts), 256)]
        if isinstance(node, ast.Dict):
            if any(k is None for k in node.keys):
                raise Unread("a `**` inside a dict")
            keys = [self.values(mod, k, depth + 1) for k in node.keys]
            vals = [self.values(mod, v, depth + 1) for v in node.values]
            out = []
            for combo in itertools.islice(itertools.product(*keys, *vals), 256):
                n = len(node.keys)
                out.append(dict(zip(combo[:n], combo[n:])))
            return out
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            out = []
            for a, b in itertools.product(self.values(mod, node.left, depth + 1),
                                          self.values(mod, node.right, depth + 1)):
                try:
                    out.append(a + b)
                except TypeError as exc:
                    raise Unread(f"an addition of {type(a).__name__} and {type(b).__name__}") from exc
            return out
        if isinstance(node, ast.Call) and not node.keywords and len(node.args) == 1:
            fn = node.func
            if isinstance(fn, ast.Name) and fn.id in ("list", "tuple", "sorted", "set", "frozenset") \
                    and self.refers(mod, fn) is None:
                return [list(v) for v in self.values(mod, node.args[0], depth + 1)]
        if isinstance(node, ast.Call) and not node.args and not node.keywords and isinstance(node.func, ast.Attribute) \
                and node.func.attr in ("values", "keys"):
            out = []
            for v in self.values(mod, node.func.value, depth + 1):
                if not isinstance(v, dict):
                    raise Unread(f"`.{node.func.attr}()` of a {type(v).__name__}")
                out.append(list(getattr(v, node.func.attr)()))
            return out
        if isinstance(node, ast.Name):
            return self._name(mod, node, depth)
        raise Unread(f"a {type(node).__name__} expression")

    def _name(self, mod: Module, node: ast.Name, depth: int) -> list:
        fn = mod.enclosing(node)
        while fn is not None:
            if not isinstance(fn, ast.Lambda):
                params = [a.arg for a in fn.args.posonlyargs + fn.args.args + fn.args.kwonlyargs]
                if node.id in params:
                    return self._at_callers(mod, fn, node.id, depth)
                if fn.args.vararg and fn.args.vararg.arg == node.id or fn.args.kwarg and fn.args.kwarg.arg == node.id:
                    raise Unread(f"`{node.id}` is a `*`/`**` parameter")
                for sub in ast.walk(fn):
                    if isinstance(sub, ast.Name) and sub.id == node.id and isinstance(sub.ctx, ast.Store):
                        raise Unread(f"`{node.id}` is a local variable of `{fn.name}`")
            fn = mod.enclosing(fn)
        if node.id in mod.assigns:
            bound = mod.assigns[node.id]
            if len(bound) != 1 or isinstance(bound[0], ast.AugAssign):
                raise Unread(f"`{node.id}` is bound more than once in {mod.rel}")
            return self.values(mod, bound[0], depth + 1)
        if node.id in mod.imports and mod.imports[node.id][0] == "symbol":
            _, source, name = mod.imports[node.id]
            other = self.modules.get(source)
            if other is None or name not in other.assigns:
                raise Unread(f"`{node.id}` comes from `{source}`, where it is not a module constant")
            bound = other.assigns[name]
            if len(bound) != 1 or isinstance(bound[0], ast.AugAssign):
                raise Unread(f"`{name}` is bound more than once in {other.rel}")
            return self.values(other, bound[0], depth + 1)
        raise Unread(f"`{node.id}` is not a module constant, an imported constant or a parameter")

    def _at_callers(self, mod: Module, fn, param: str, depth: int) -> list:
        if mod.defs.get(fn.name) is not fn:
            raise Unread(f"`{param}` is a parameter of `{fn.name}`, which is not a module-level function, so its "
                         "callers cannot be found by name")
        calls, problems = self.calls_to((mod.name, fn.name))
        if problems:
            raise Unread("; ".join(problems))
        positional = [a.arg for a in fn.args.posonlyargs + fn.args.args]
        defaults = dict(zip(positional[len(positional) - len(fn.args.defaults):], fn.args.defaults))
        defaults.update({a.arg: d for a, d in zip(fn.args.kwonlyargs, fn.args.kw_defaults) if d is not None})
        out = []
        for caller, call in calls:
            given = {k.arg: k.value for k in call.keywords}
            if param in given:
                arg, home = given[param], caller
            elif param in positional and positional.index(param) < len(call.args):
                arg, home = call.args[positional.index(param)], caller
            elif param in defaults:
                arg, home = defaults[param], mod
            else:
                raise Unread(f"{caller.where(call)}: calls `{fn.name}` without `{param}`")
            try:
                out.extend(self.values(home, arg, depth + 1))
            except Unread as exc:
                raise Unread(f"{caller.where(call)}: `{fn.name}({param}=...)`: {exc}") from None
        return out

    def placeholder(self, mod: Module, const, text: str, pos: int, token: str) -> list:
        """The values a placeholder at `pos` of the SQL literal `const` is filled with, through its execute call."""
        call = mod.parent.get(const)
        if not (isinstance(call, ast.Call) and call.args and call.args[0] is const
                and isinstance(call.func, ast.Attribute) and call.func.attr == "execute"):
            raise Unread("a parametrised statement that is not passed straight to `execute()`, so its parameters "
                         "cannot be found")
        params = call.args[1] if len(call.args) > 1 else next(
            (k.value for k in call.keywords if k.arg == "params"), None)
        if token == "%s":
            index = sum(1 for m in re.finditer(r"%%|%s|%\(\w+\)s", text[:pos]) if m.group(0) == "%s")
            if not isinstance(params, (ast.Tuple, ast.List)) or any(isinstance(e, ast.Starred) for e in params.elts):
                raise Unread("its parameters are not a tuple or list written at the call")
            if index >= len(params.elts):
                raise Unread("its parameters have no element for this placeholder")
            node = params.elts[index]
        else:
            name = token[2:-2]
            if not isinstance(params, ast.Dict):
                raise Unread("its named parameters are not a dict written at the call")
            node = next((v for k, v in zip(params.keys, params.values)
                         if isinstance(k, ast.Constant) and k.value == name), None)
            if node is None:
                raise Unread(f"its parameters name no `{name}`")
        return self.values(mod, node, 0)


# ── the derivation ──────────────────────────────────────────────────────────────────────────────────────────

class Derived:
    def __init__(self):
        self.kinds: dict[str, list[str]] = {}
        self.keys: dict[str, list[str]] = {}
        self.unread: list[str] = []
        self.writers: list[str] = []
        self.modules = 0

    def add(self, index: Index, table: dict, values, where: str, collection: bool, what: str):
        for value in values:
            items = value if collection and isinstance(value, (list, tuple)) else [value]
            if collection and not isinstance(value, (list, tuple)):
                self.unread.append(f"{where}: {what} is compared with ANY() to a {type(value).__name__}")
                continue
            for item in items:
                if not isinstance(item, str):
                    self.unread.append(f"{where}: {what} is a {type(item).__name__}, not a string")
                else:
                    table.setdefault(item, []).extend(sorted(index.origins.get(item, ())) or [where])


def _split_top(text: str) -> list[tuple[int, str]]:
    """The comma-separated items of `text` at paren depth zero, outside quotes, with their offsets."""
    items, depth, start, i, quote = [], 0, 0, 0, None
    while i < len(text):
        c = text[i]
        if quote:
            if c == quote:
                if i + 1 < len(text) and text[i + 1] == quote:
                    i += 1
                else:
                    quote = None
        elif c in "'\"":
            quote = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
        elif c == "," and depth == 0:
            items.append((start, text[start:i]))
            start = i + 1
        i += 1
    items.append((start, text[start:]))
    return items


def _closing(text: str, open_at: int) -> int:
    depth, quote = 0, None
    for i in range(open_at, len(text)):
        c = text[i]
        if quote:
            if c == quote:
                quote = None
        elif c in "'\"":
            quote = c
        elif c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i
    return -1


def _page_writes(index: Index, mod: Module, const, text: str, out: Derived):
    where = mod.where(const)
    for m in _PAGE_INSERT.finditer(text):
        out.writers.append(where)
        head = re.match(r"\s*\(([^()]*)\)\s*VALUES\s*\(", text[m.end():], re.I)
        if head is None:
            out.unread.append(f"{where}: an insert into pages without a column list and VALUES (INSERT ... SELECT "
                              "or DEFAULT VALUES): its subject kind cannot be read")
            continue
        columns = [c.strip().strip('"').lower() for c in head.group(1).split(",")]
        if "subject_kind" not in columns:
            out.unread.append(f"{where}: an insert into pages that does not name subject_kind: the kind it writes "
                              "cannot be read")
            continue
        open_at = m.end() + head.end() - 1
        close_at = _closing(text, open_at)
        if close_at < 0:
            out.unread.append(f"{where}: an insert into pages whose VALUES never closes: SQL assembled from pieces")
            continue
        if re.match(r"\s*,", text[close_at + 1:]):
            out.unread.append(f"{where}: an insert into pages of several rows: the derivation reads one")
            continue
        items = _split_top(text[open_at + 1:close_at])
        if len(items) != len(columns):
            out.unread.append(f"{where}: an insert into pages whose VALUES do not match its columns")
            continue
        offset, item = items[columns.index("subject_kind")]
        token = item.strip()
        pos = open_at + 1 + offset + (len(item) - len(item.lstrip()))
        literal = re.fullmatch(_LIT + r"(?:\s*::\s*[\w ]+)?", token)
        if literal:
            out.kinds.setdefault(_unquote(literal.group(1)), []).append(where)
        elif re.fullmatch(_PLACEHOLDER, token):
            try:
                filled = index.placeholder(mod, const, text, pos, token)
                out.add(index, out.kinds, filled, where, False, "a subject kind")
            except Unread as exc:
                out.unread.append(f"{where}: the subject kind of a page write could not be derived: {exc}")
        else:
            out.unread.append(f"{where}: the subject kind of a page write is `{token}`, neither a literal nor a "
                              "placeholder: it could not be derived")
    for m in _PAGE_UPDATE.finditer(text):
        if _KIND_COL.search(m.group(2)) and re.search(r"subject_kind\s*=", m.group(2)):
            out.unread.append(f"{where}: an update of pages that rewrites subject_kind: the kind cannot be read")
    if _PAGE_COPY.search(text):
        out.unread.append(f"{where}: a COPY or MERGE into pages: the kind cannot be read")


def _policy_predicates(text: str, on_literal, on_placeholder, on_unread, *, database=False) -> bool:
    """Read every `policy_key` predicate in `text`. Returns whether one names a key, and whether one was unread."""
    named = unread = False
    for m in _POLICY_COL.finditer(text):
        rest, before = text[m.end():], text[:m.start()]
        lit = re.match(r"\s*=\s*" + _LIT + r"(?:\s*::\s*\w+)?", rest)
        inlist = re.match(r"\s*\bIN\s*\(([^()]*)\)", rest, re.I)
        anyarray = re.match(r"\s*=\s*ANY\s*\(\s*\(?\s*ARRAY\s*\[([^\]]*)\]", rest, re.I)
        anyp = re.match(r"\s*=\s*ANY\s*\(\s*" + _PLACEHOLDER + r"\s*\)", rest, re.I)
        eqp = re.match(r"\s*=\s*" + _PLACEHOLDER, rest)
        rowpair = re.match(r"\s*(?:=|<>|!=|IS\s+(?:NOT\s+)?DISTINCT\s+FROM)\s*\(?\s*(?:new|old)\.policy_key\b", rest,
                           re.I)
        if lit:
            on_literal(_unquote(lit.group(1)))
            named = True
        elif inlist or anyarray:
            for _, item in _split_top((inlist or anyarray).group(1)):
                one = re.fullmatch(r"\s*" + _LIT + r"(?:\s*::\s*\w+)?\s*", item)
                if one is None:
                    unread = True
                    on_unread(f"`policy_key IN (...)` holds `{item.strip()}`, not a literal")
                else:
                    on_literal(_unquote(one.group(1)))
            named = True
        elif not database and anyp:
            on_placeholder(m.end() + anyp.start(1), anyp.group(1), True)
            named = True
        elif not database and eqp:
            on_placeholder(m.end() + eqp.start(1), eqp.group(1), False)
            named = True
        elif database and rowpair:
            continue   # a row compared with its own old version: no key is read
        elif _OPERATOR.match(rest) or not rest.strip():
            unread = True
            fragment = (before[-30:] + text[m.start():m.end() + 30]).strip()
            on_unread(f"a `policy_key` predicate it cannot read: `{fragment}`")
        elif re.search(_LIT + r"(?:\s*::\s*\w+)?\s*=\s*$", before):
            on_literal(_unquote(re.search(_LIT + r"(?:\s*::\s*\w+)?\s*=\s*$", before).group(1)))
            named = True
        elif re.search(r"(?:=|<>|!=|<|>|\bIN|\bANY\s*\()\s*$", before, re.I):
            unread = True
            on_unread(f"a `policy_key` predicate it cannot read: `{(before[-30:] + text[m.start():m.end()]).strip()}`")
        # otherwise the column is read (a select list, an ORDER BY): no key is named by it
    return named, unread


def _policy_reads(index: Index, mod: Module, const, text: str, out: Derived):
    where = mod.where(const)
    if not _POLICY_SQL.search(text) and not _POLICY_INSERT.search(text):
        if _POLICY_COL.search(text):
            out.unread.append(f"{where}: a string names `policy_key` outside any SQL that reads send_policy (a "
                              "statement assembled from pieces?): its key cannot be read")
        return
    if _POLICY_INSERT.search(text):
        out.unread.append(f"{where}: an insert into send_policy: the key it writes is in VALUES and is not read")
        return

    def placeholder(pos, token, collection):
        try:
            out.add(index, out.keys, index.placeholder(mod, const, text, pos, token), where, collection, "a policy key")
        except Unread as exc:
            out.unread.append(f"{where}: a policy key could not be derived: {exc}")

    named, unread = _policy_predicates(
        text, lambda key: out.keys.setdefault(key, []).append(where), placeholder,
        lambda why: out.unread.append(f"{where}: {why}"))
    if not named and not unread:
        out.unread.append(f"{where}: reads or writes send_policy without naming a key in SQL (the key would be "
                          "chosen in Python, which the derivation does not read)")


def derive(root) -> Derived:
    """Every page subject kind and every send-policy key the product under `root` writes or reads."""
    index = Index(root)
    out = Derived()
    out.modules = len(index.modules)
    for mod in index.modules.values():
        inside_fstring = set()
        for node in ast.walk(mod.tree):
            if isinstance(node, ast.JoinedStr) or type(node).__name__ == "TemplateStr":
                text = "".join(v.value if isinstance(v, ast.Constant) else "{}" for v in node.values)
                inside_fstring.update(id(v) for v in node.values)
                if (_POLICY_SQL.search(text) or _POLICY_INSERT.search(text) or _PAGE_INSERT.search(text)
                        or _PAGE_UPDATE.search(text) or re.search(r"(?:=|\bIN|\bANY)\s*\(?\s*\{\}", text)
                        and (_POLICY_COL.search(text) or _KIND_COL.search(text))):
                    out.unread.append(f"{mod.where(node)}: SQL assembled at run time (an f-string) names pages or "
                                      "send_policy: what it writes or reads cannot be derived")
        for node in ast.walk(mod.tree):
            if (isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in mod.prose
                    and id(node) not in inside_fstring):
                _page_writes(index, mod, node, node.value, out)
                _policy_reads(index, mod, node, node.value, out)
    return out


def database_code(cur, out: Derived):
    """The database's own code, from the catalog: function bodies, trigger definitions and views. A literal key
    compared there is derived; a page write there, or a key predicate it cannot read, is unread."""
    cur.execute(
        "SELECT p.oid::regprocedure::text, p.prosrc FROM pg_proc p "
        "JOIN pg_namespace n ON n.oid = p.pronamespace "
        "WHERE n.nspname NOT IN ('pg_catalog', 'information_schema') AND n.nspname NOT LIKE 'pg_toast%%' "
        "  AND p.prosrc IS NOT NULL")
    bodies = [(f"function {name}", src) for name, src in cur.fetchall()]
    cur.execute("SELECT t.tgname || ' on ' || t.tgrelid::regclass::text, pg_get_triggerdef(t.oid) "
                "FROM pg_trigger t WHERE NOT t.tgisinternal")
    bodies += [(f"trigger {name}", src) for name, src in cur.fetchall()]
    cur.execute("SELECT schemaname || '.' || viewname, definition FROM pg_views "
                "WHERE schemaname NOT IN ('pg_catalog', 'information_schema')")
    bodies += [(f"view {name}", src) for name, src in cur.fetchall()]
    for where, src in bodies:
        text = strip_comments(src)
        if _PAGE_INSERT.search(text) or _PAGE_COPY.search(text) or any(
                re.search(r"subject_kind\s*=", m.group(2)) for m in _PAGE_UPDATE.finditer(text)):
            out.unread.append(f"database {where}: writes spine.pages: the kind it writes is not read by this law")
        if _POLICY_COL.search(text):
            _policy_predicates(
                text, lambda key, w=where: out.keys.setdefault(key, []).append(f"database {w}"),
                lambda *a: None, lambda why, w=where: out.unread.append(f"database {w}: {why}"), database=True)


# ── the live closed list ────────────────────────────────────────────────────────────────────────────────────

_CAST = re.compile(r"::\s*\"?[A-Za-z_][\w]*\"?(?:\s+(?:varying|precision|with(?:out)?\s+time\s+zone))?(?:\s*\[\])?")


def parse_admitted(definition: str, column: str) -> tuple[set[str], list[str]]:
    """The entries a printed CHECK admits for `column`, and the fragments naming `column` it could not read."""
    pieces = re.split(r"('(?:[^']|'')*')", definition)
    code = "".join(p if i % 2 else _CAST.sub("", p) for i, p in enumerate(pieces))
    code = " ".join(code.split())
    col = re.escape(column)
    for _ in range(4):
        code = re.sub(r"(?<!\w)\(\s*(?:\w+\.)?(" + col + r")\s*\)", r" \1 ", code)
    found: set[str] = set()
    problems: list[str] = []
    lit = r"'(?:[^']|'')*'"

    def take(listing):
        for _, item in _split_top(listing):
            one = re.fullmatch(r"\s*" + _LIT + r"\s*", item)
            if one is None:
                problems.append(f"a list item `{item.strip()}` is not a literal")
            else:
                found.add(_unquote(one.group(1)))
        return " TRUE "

    code = re.sub(r"(?<![\w.])(?:\w+\.)?" + col + r"\s*=\s*ANY\s*\(+\s*ARRAY\s*\[((?:" + lit + r"|[^\]'])*)\]\s*\)+",
                  lambda m: take(m.group(1)), code)
    code = re.sub(r"(?<![\w.])(?:\w+\.)?" + col + r"\s+IN\s*\(((?:" + lit + r"|[^()'])*)\)", lambda m: take(m.group(1)),
                  code, flags=re.I)
    code = re.sub(r"(?<![\w.])(?:\w+\.)?" + col + r"\s*=\s*" + _LIT, lambda m: take("'" + m.group(1) + "'"), code)
    code = re.sub(_LIT + r"\s*=\s*(?:\w+\.)?" + col + r"(?!\w)", lambda m: take("'" + m.group(1) + "'"), code)
    rest = re.search(r"(?<![\w.])(?:\w+\.)?" + col + r"(?!\w)", code)
    if rest:
        problems.append(f"`{column}` appears in a form the parser cannot read: "
                        f"`{code[max(0, rest.start() - 40):rest.end() + 40]}`")
    return found, problems


def live_constraints(cur, table: str, column: str) -> list[dict]:
    """Every CHECK constraint on `table` that constrains `column`, found by the column (`conkey`), never by name."""
    cur.execute(
        "SELECT c.conname, pg_get_constraintdef(c.oid), pg_get_expr(c.conbin, c.conrelid), "
        "       ARRAY(SELECT a.attname || ' ' || format_type(a.atttypid, a.atttypmod) FROM pg_attribute a "
        "             WHERE a.attrelid = c.conrelid AND a.attnum = ANY (c.conkey) ORDER BY a.attnum) "
        "FROM pg_constraint c JOIN pg_attribute k ON k.attrelid = c.conrelid AND k.attname = %s "
        "WHERE c.contype = 'c' AND c.conrelid = %s::regclass AND k.attnum = ANY (c.conkey) ORDER BY c.conname",
        (column, table))
    return [{"name": n, "definition": d, "expression": e,
             "columns": [tuple(x.split(" ", 1)) for x in cols]} for n, d, e, cols in cur.fetchall()]


def admits(cur, constraint: dict, column: str, entry: str) -> bool:
    """The database's own answer: is a row with `column = entry` (every other constrained column NULL) admitted by
    the constraint's expression? NULL passes a CHECK, so `IS NOT FALSE`."""
    select = sql.SQL(", ").join(
        sql.SQL("{}::{} AS {}").format(sql.Literal(entry) if name == column else sql.NULL, sql.SQL(typ),
                                       sql.Identifier(name))
        for name, typ in constraint["columns"])
    cur.execute(sql.SQL("SELECT ({}) IS NOT FALSE FROM (SELECT {}) AS r").format(
        sql.SQL(constraint["expression"]), select))
    return cur.fetchone()[0]


def compare(code: dict[str, list[str]], constraints: list[dict], table: str, column: str):
    """(missing, dead, problems): each derived entry the live list does not admit, each admitted entry no code
    writes or reads, and each way the live list could not be read."""
    problems: list[str] = []
    if not constraints:
        problems.append(f"no CHECK constraint on {table} constrains {column}: it was dropped or the column renamed, "
                        "and the closed list cannot be read")
        return [], [], problems
    admitted = None
    for constraint in constraints:
        found, trouble = parse_admitted(constraint["definition"], column)
        problems += [f"{table} constraint {constraint['name']}: {t}" for t in trouble]
        admitted = found if admitted is None else admitted & found
    names = ", ".join(c["name"] for c in constraints)
    missing = [f"{entry!r} (at {', '.join(sorted(set(code[entry])))}) is not admitted by {table}'s {names}"
               for entry in sorted(code) if entry not in admitted]
    dead = sorted(admitted - set(code))
    return missing, dead, problems


def cross_check(cur, constraints: list[dict], column: str, entries) -> list[str]:
    """Each entry the parse admits must be admitted by the database's own evaluation, each it does not must be
    refused, and the sentinel must be refused: a disagreement means the printed form was misread."""
    problems = []
    for constraint in constraints:
        parsed, _ = parse_admitted(constraint["definition"], column)
        for entry in sorted(set(entries) | parsed | {SENTINEL}):
            said = admits(cur, constraint, column, entry)
            if said != (entry in parsed):
                problems.append(f"{constraint['name']}: the parse says {entry!r} is "
                                f"{'admitted' if entry in parsed else 'refused'}, the database says "
                                f"{'admitted' if said else 'refused'}")
    return problems


def _report(label: str, derived: dict, dead: list[str]):
    print(f"\n#923 {label}: derived from the code: {sorted(derived)}", file=sys.stderr)
    print(f"#923 {label}: admitted by the live list with no code writing or reading them (reported, not failed): "
          f"{dead}", file=sys.stderr, flush=True)


# ── the real tree and the database its migrations build ────────────────────────────────────────────────────

class TheLiveListsHoldWhatTheCodeWrites(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.derived = derive(REPO)
        with psycopg.connect(db_util.DSN) as conn, conn.cursor() as cur:
            database_code(cur, cls.derived)
            cls.lists = {}
            for table, column in (PAGES, POLICY):
                constraints = live_constraints(cur, table, column)
                code = cls.derived.kinds if column == "subject_kind" else cls.derived.keys
                cls.lists[column] = (constraints, compare(code, constraints, table, column),
                                     cross_check(cur, constraints, column, code))

    def _hold(self, column, label):
        constraints, (missing, dead, problems), disagreements = self.lists[column]
        code = self.derived.kinds if column == "subject_kind" else self.derived.keys
        _report(label, code, dead)
        self.assertEqual(problems + disagreements, [], "the live closed list could not be read")
        what = "writes a page subject kind" if column == "subject_kind" else "reads or writes a policy key"
        self.assertEqual(missing, [], f"the code {what} the live CHECK does not admit. A change that restated the "
                         "list without it removed it silently (or the code gained it without a migration): restate "
                         "the list with every entry")

    def test_every_page_SUBJECT_KIND_the_code_writes_is_admitted_by_the_live_list(self):
        self._hold("subject_kind", "page subject kinds")

    def test_every_POLICY_KEY_the_code_reads_or_writes_is_admitted_by_the_live_list(self):
        self._hold("policy_key", "send-policy keys")

    def test_the_derivation_READ_everything_it_met(self):
        self.assertEqual(self.derived.unread, [], "the derivation could not read what this code writes or reads, so "
                         "the set it compares is not the whole set")

    def test_the_derivation_SAW_a_writer_a_call_and_a_key(self):
        """Non-vacuity, never a count: the scan read the product, found the page writer, at least one kind through
        a call, and at least one key."""
        self.assertIn("packages/spine/paging.py", {w.rsplit(":", 1)[0] for w in self.derived.writers},
                      "the scan did not find the page writer it was written for")
        self.assertTrue(self.derived.kinds, "the scan derived no page subject kind")
        self.assertTrue(any(":" in w and not w.startswith("database") for ws in self.derived.keys.values() for w in ws),
                        "the scan derived no policy key from the product's code")

    def test_the_DATABASES_OWN_EVALUATION_refuses_what_a_parse_would_wrongly_admit(self):
        """C3's witness: a planted expression that names a kind under NOT reads as admitted to the parser and is
        refused by the database, so `cross_check` turns it into a sentence."""
        planted = {"name": "planted_not", "definition": "CHECK ((NOT (subject_kind = 'planted_kind'::text)))",
                   "expression": "(NOT (subject_kind = 'planted_kind'::text))", "columns": [("subject_kind", "text")]}
        with psycopg.connect(db_util.DSN) as conn, conn.cursor() as cur:
            said = cross_check(cur, [planted], "subject_kind", {"planted_kind": ["planted.py:1"]})
        self.assertTrue(any("'planted_kind'" in s and "the database says refused" in s for s in said), said)


# ── the planted witnesses: the derivation's teeth and its silences, on trees in a temporary directory ───────

WRITER = '''
def _page(conn, *, tenant_id, subject_kind, subject_id):
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id) "
            "VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
            (tenant_id, subject_kind, subject_id))
'''
LIVE = {"name": "pages_subject_kind_check", "columns": [("subject_kind", "text")],
        "definition": "CHECK ((subject_kind = ANY (ARRAY['escalation_task'::text, 'fold_quarantine'::text])))"}


class ThePlantedTrees(unittest.TestCase):
    def derive(self, files: dict[str, str]) -> Derived:
        with tempfile.TemporaryDirectory() as root:
            for path, text in files.items():
                full = os.path.join(root, path)
                os.makedirs(os.path.dirname(full), exist_ok=True)
                with open(full, "w", encoding="utf-8") as f:
                    f.write(text)
            return derive(root)

    def paging(self, *calls: str, extra: str = "") -> dict[str, str]:
        return {"packages/spine/paging.py": "KIND = 'fold_quarantine'\n" + WRITER + extra
                + "\ndef sweep(conn):\n    pass\n" + "".join(f"    {c}\n" for c in calls)}

    # -- its teeth
    def test_a_NEW_LITERAL_kind_written_with_no_migration_is_derived_and_RED(self):
        got = self.derive(self.paging("_page(conn, tenant_id=1, subject_kind='planted_new_kind', subject_id=2)",
                                      "_page(conn, tenant_id=1, subject_kind=KIND, subject_id=2)"))
        self.assertEqual(got.unread, [])
        self.assertEqual(sorted(got.kinds), ["fold_quarantine", "planted_new_kind"])
        missing, _, problems = compare(got.kinds, [LIVE], *PAGES)
        self.assertEqual(problems, [])
        self.assertEqual(len(missing), 1, missing)
        self.assertIn("'planted_new_kind'", missing[0])
        self.assertIn("packages/spine/paging.py:", missing[0])

    def test_a_planted_CHECK_LACKING_a_kind_the_code_writes_is_RED_and_names_it(self):
        lacking = dict(LIVE, definition="CHECK ((subject_kind = ANY (ARRAY['fold_quarantine'::text])))")
        missing, dead, problems = compare({"escalation_task": ["x.py:1"], "fold_quarantine": ["x.py:2"]},
                                          [lacking], *PAGES)
        self.assertEqual(problems, [])
        self.assertEqual(missing, ["'escalation_task' (at x.py:1) is not admitted by spine.pages's "
                                   "pages_subject_kind_check"])
        lacking_key = {"name": "send_policy_value_is_typed", "columns": [("policy_key", "text"), ("value", "jsonb")],
                       "definition": "CHECK ((((policy_key = 'quiet_hours'::text) AND (value ? 'start'::text)) OR "
                                     "((policy_key = ANY (ARRAY['a'::text, 'b'::text])) AND (value ? 'm'::text))))"}
        missing, dead, problems = compare({"quiet_hours": ["y.py:1"], "oncall_page_ack": ["y.py:2"]},
                                          [lacking_key], *POLICY)
        self.assertEqual(problems, [])
        self.assertEqual(len(missing), 1, missing)
        self.assertIn("'oncall_page_ack'", missing[0])
        self.assertEqual(dead, ["a", "b"])

    def test_a_NON_LITERAL_kind_is_REPORTED_never_skipped(self):
        got = self.derive(self.paging("kind = pick()", "_page(conn, tenant_id=1, subject_kind=kind, subject_id=2)"))
        self.assertEqual(len(got.unread), 1, got.unread)
        self.assertIn("could not be derived", got.unread[0])
        self.assertIn("local variable", got.unread[0])
        got = self.derive(self.paging("_page(conn, tenant_id=1, subject_kind=obj.kind, subject_id=2)"))
        self.assertTrue(any("Attribute expression" in u for u in got.unread), got.unread)

    def test_a_SECOND_WRITER_with_a_literal_kind_and_one_without_the_column_are_seen(self):
        files = self.paging()
        files["packages/spine/other.py"] = (
            "def f(cur):\n"
            "    cur.execute(\"INSERT INTO spine.pages (tenant_id, subject_kind) \"\n"
            "                \"VALUES (%s, 'planted_second')\", (1,))\n"
            "def g(cur):\n"
            "    cur.execute('INSERT INTO pages (tenant_id) VALUES (%s)', (1,))\n"
            "def h(cur):\n"
            "    cur.execute('INSERT INTO spine.pages SELECT * FROM elsewhere')\n"
            "def u(cur):\n"
            "    cur.execute('UPDATE spine.pages SET subject_kind = %s WHERE page_id = %s', (1, 2))\n")
        got = self.derive(files)
        self.assertEqual(sorted(got.kinds), ["planted_second"])
        self.assertEqual(len(got.unread), 3, got.unread)
        self.assertTrue(any("does not name subject_kind" in u for u in got.unread))
        self.assertTrue(any("without a column list and VALUES" in u for u in got.unread))
        self.assertTrue(any("rewrites subject_kind" in u for u in got.unread))

    def test_an_ALIAS_a_MODULE_ATTRIBUTE_a_RELATIVE_import_and_a_WRAPPER_are_all_followed(self):
        files = self.paging()
        files["packages/spine/__init__.py"] = ""
        files["packages/spine/triage/__init__.py"] = ""
        files["packages/spine/kinds.py"] = "WRAPPED = 'planted_wrapped'\n"
        files["packages/spine/triage/a.py"] = (
            "from packages.spine.paging import _page as write\n"
            "def f(conn):\n    write(conn, tenant_id=1, subject_kind='planted_alias', subject_id=2)\n")
        files["packages/spine/triage/b.py"] = (
            "from packages.spine import paging\n"
            "def f(conn):\n    paging._page(conn, tenant_id=1, subject_kind='planted_attribute', subject_id=2)\n")
        files["packages/spine/triage/c.py"] = (
            "from ..paging import _page\nfrom ..kinds import WRAPPED\n"
            "def wrap(conn, kind):\n    _page(conn, tenant_id=1, subject_kind=kind, subject_id=2)\n"
            "def f(conn):\n    wrap(conn, 'planted_relative')\n    wrap(conn, kind=WRAPPED)\n")
        got = self.derive(files)
        self.assertEqual(got.unread, [])
        self.assertEqual(sorted(got.kinds),
                         ["planted_alias", "planted_attribute", "planted_relative", "planted_wrapped"])

    def test_the_writer_PASSED_AS_A_VALUE_or_called_through_an_object_is_REPORTED(self):
        files = self.paging("fn = _page", "fn(conn, tenant_id=1, subject_kind='hidden', subject_id=2)")
        got = self.derive(files)
        self.assertTrue(any("without calling it" in u for u in got.unread), got.unread)
        files = self.paging("lane._page(conn, tenant_id=1, subject_kind='hidden', subject_id=2)")
        self.assertTrue(any("on an object" in u for u in self.derive(files).unread))
        files = self.paging("_page(conn, **kw)")
        self.assertTrue(any("**kwargs" in u for u in self.derive(files).unread))

    def test_KEYS_through_a_parameter_a_constant_ANY_IN_and_a_literal_are_derived(self):
        source = (
            "SLATE = {'sms': 'planted_sms', 'email': 'planted_email'}\nIMMEDIATE = ('planted_immediate',)\n"
            "BACKUP = 'planted_backup'\n"
            "def _clock(cur, key):\n"
            "    cur.execute('SELECT value FROM spine.send_policy WHERE policy_key = %s ORDER BY version', (key,))\n"
            "def sweep(cur):\n    _clock(cur, 'planted_param')\n"
            "def slate(cur):\n"
            "    cur.execute('SELECT policy_key, value FROM spine.send_policy WHERE policy_key = ANY(%s)',\n"
            "                (list(SLATE.values()) + list(IMMEDIATE),))\n"
            "def backup(cur):\n"
            "    cur.execute('SELECT value FROM spine.send_policy WHERE tenant = %s AND policy_key = '\n"
            "                '%s', (1, BACKUP))\n"
            "def two(cur):\n"
            "    cur.execute(\"SELECT policy_key FROM spine.send_policy WHERE policy_key IN ('planted_a',\"\n"
            "                \"'planted_b')\")\n"
            "def freeze(cur):\n"
            "    cur.execute(\"UPDATE spine.send_policy SET value = %s \"\n"
            "                \"WHERE p.policy_key = 'planted_update'\", (1,))\n")
        got = self.derive({"packages/spine/policy.py": source})
        self.assertEqual(got.unread, [])
        self.assertEqual(sorted(got.keys), ["planted_a", "planted_b", "planted_backup", "planted_email",
                                            "planted_immediate", "planted_param", "planted_sms", "planted_update"])

    def test_a_KEY_assembled_at_RUN_TIME_or_read_without_a_key_is_REPORTED(self):
        read = "SELECT value FROM spine.send_policy WHERE policy_key = "
        cases = {
            "an f-string": f"def f(cur, k):\n    cur.execute(f\"{read}'{{k}}'\")\n",
            "a concatenation": f"def f(cur, k):\n    cur.execute('{read}' + k)\n",
            "a format": f"def f(cur, k):\n    cur.execute('{read}{{}}'.format(k))\n",
            "a bare read": "def f(cur):\n    cur.execute('SELECT policy_key, value FROM spine.send_policy')\n",
            "a fragment": "WHERE = ' AND policy_key = '\n",
            "an insert": ("def f(cur):\n    cur.execute('INSERT INTO spine.send_policy (policy_key, value) "
                          "VALUES (%s, %s)', (1, 2))\n"),
            "a local variable": f"def f(cur):\n    k = pick()\n    cur.execute('{read}%s', (k,))\n",
            "a parameter tuple built elsewhere": f"def f(cur, p):\n    cur.execute('{read}%s', p)\n",
        }
        for label, source in cases.items():
            with self.subTest(label):
                got = self.derive({"packages/spine/policy.py": source})
                self.assertEqual(len(got.unread), 1, got.unread)
                self.assertEqual(got.keys, {})

    # -- its silences
    def test_a_COMPARISON_a_PAYLOAD_a_DOCSTRING_and_an_UNRELATED_same_named_function_are_SILENT(self):
        files = self.paging("_page(conn, tenant_id=1, subject_kind='fold_quarantine', subject_id=2)", extra=(
            '\ndef read(cur):\n    """SELECT value FROM spine.send_policy WHERE policy_key = \'in_a_docstring\'"""\n'
            "    cur.execute(\"SELECT 1 FROM spine.pages p WHERE p.subject_kind = 'compared_only'\")\n"
            "    return {'subject_kind': 'a_payload', 'msg': f'send_policy carries no {cur!r} row'}\n"))
        files["packages/spine/door.py"] = "def _page(*said):\n    return said\n_page(subject_kind='not_the_writer')\n"
        files["packages/spine/tests/test_x.py"] = "_page(subject_kind='in_a_test')\n"
        got = self.derive(files)
        self.assertEqual(got.unread, [])
        self.assertEqual(sorted(got.kinds), ["fold_quarantine"])
        self.assertEqual(got.keys, {})

    # -- the live list's reader
    def test_the_PRINTED_FORMS_of_a_CHECK_all_parse(self):
        forms = {
            "CHECK ((subject_kind = ANY (ARRAY['a'::text, 'b'::text])))": {"a", "b"},
            "CHECK (((subject_kind)::text = ANY ((ARRAY['a'::character varying, 'b'::character varying])::text[])))":
                {"a", "b"},
            "CHECK ((subject_kind = 'a'::text))": {"a"},
            "CHECK (subject_kind IN ('a', 'it''s'))": {"a", "it's"},
            "CHECK ((('a'::text = subject_kind) OR (subject_kind = 'b'::text)))": {"a", "b"},
        }
        for definition, expected in forms.items():
            with self.subTest(definition):
                self.assertEqual(parse_admitted(definition, "subject_kind"), (expected, []))

    def test_a_CHECK_form_the_parser_cannot_read_is_REPORTED(self):
        for definition in ("CHECK ((subject_kind <> 'a'::text))", "CHECK ((subject_kind ~ '^a'::text))",
                           "CHECK ((length(subject_kind) < 40))"):
            with self.subTest(definition):
                _, problems = parse_admitted(definition, "subject_kind")
                self.assertEqual(len(problems), 1, problems)
                self.assertIn("cannot read", problems[0])

    def test_a_DROPPED_or_RENAMED_constraint_is_RED_and_a_SPLIT_one_intersects(self):
        _, _, problems = compare({"a": ["x.py:1"]}, [], *PAGES)
        self.assertEqual(len(problems), 1)
        self.assertIn("no CHECK constraint", problems[0])
        one = dict(LIVE, name="first", definition="CHECK ((subject_kind = ANY (ARRAY['a'::text, 'b'::text])))")
        two = dict(LIVE, name="second", definition="CHECK ((subject_kind = ANY (ARRAY['b'::text, 'c'::text])))")
        missing, dead, problems = compare({"a": ["x.py:1"], "b": ["x.py:2"]}, [one, two], *PAGES)
        self.assertEqual((len(missing), dead, problems), (1, [], []), missing)
        self.assertIn("'a'", missing[0])

    def test_a_DEAD_entry_is_REPORTED_and_never_RED(self):
        missing, dead, problems = compare({"escalation_task": ["x.py:1"]}, [LIVE], *PAGES)
        self.assertEqual((missing, dead, problems), ([], ["fold_quarantine"], []))


if __name__ == "__main__":
    unittest.main()
