"""The required product checks run on the runtimes named by the image."""
import ast
import contextlib
import functools
import importlib.util
import os
from pathlib import Path
import re
import shlex
import tempfile
import tomllib
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[3]
PRODUCT_JOBS = ("fast", "suite", "fixed")
NODE_REQUIRED_JOBS = ("fast", "fixed")
_NODE_BINARIES = frozenset({"node", "npm", "npx", "yarn", "pnpm", "corepack"})
_NODE_SHELL_BINS = frozenset({"node", "npm", "npx", "corepack", "yarn", "pnpm"})
_SHELL_LEAD_KEYWORDS = frozenset({
    "if", "then", "elif", "else", "fi", "do", "done", "while", "until", "case", "esac", "in", "!", "{", "}",
})
_SHELL_WRAPPERS = frozenset({"env", "exec", "command", "time", "nice", "nohup", "timeout"})
_ENV_ARG_FLAGS = frozenset({"-C", "-u", "--chdir", "--unset", "-S", "--split-string"})
_SH_BINS = frozenset({"sh", "bash", "dash", "zsh"})
_LOCAL_TOP_PKGS = frozenset({"packages", "tools", "evals", "road"})
_NODE_MODULE_MARKERS = ("require('./node_modules/", 'require("./node_modules/',
                        "require('typescript')", 'require("typescript")',
                        "node_modules/typescript", "node_modules/vite",
                        "vitest_collect")
_NODE_SHELL_CMD_RE = re.compile(r"(?:^|[;&|({\s/!])(?:node|npm|npx|yarn|pnpm|corepack)(?:$|[;&|)}\s])")
_NODE_TEXT_RE = re.compile(r"\b(?:npm|npx|yarn|pnpm|corepack|vitest|typescript)\b|node_modules|(?:^|['\"/\s;&|(])node(?:$|['\"\s;&|)])")
_EXEC_FUNCS = frozenset({"run", "Popen", "popen", "call", "check_output", "check_call", "system", "create_subprocess_shell"})


def _load_road_suite():
    spec = importlib.util.spec_from_file_location("road_suite_shipping_runtimes", ROOT / "road" / "suite.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _docstrings_in(tree):
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if (node.body and isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)
                    and isinstance(node.body[0].value.value, str)):
                docs.add(node.body[0].value)
    return docs


def _call_arg(call: ast.Call, pos: int, *kw_names: str) -> ast.AST | None:
    if len(call.args) > pos:
        return call.args[pos]
    for kw in call.keywords:
        if kw.arg in kw_names:
            return kw.value
    return None


def _is_main_guard(stmt: ast.stmt) -> bool:
    """True for `if __name__ == '__main__':` blocks (never executed on import)."""
    if not isinstance(stmt, ast.If) or not isinstance(stmt.test, ast.Compare):
        return False
    cmp = stmt.test
    if len(cmp.ops) != 1 or not isinstance(cmp.ops[0], ast.Eq) or len(cmp.comparators) != 1:
        return False
    left, right = cmp.left, cmp.comparators[0]
    for a, b in ((left, right), (right, left)):
        if isinstance(a, ast.Name) and a.id == "__name__" and isinstance(b, ast.Constant) and b.value == "__main__":
            return True
    return False


def _scope_requires_node(scope_node: ast.AST, docs: set) -> bool:
    """Whether an AST scope invokes Node/npm/npx (literal, shell/env wrapper argv, kwargs, loop/variable,
    shell=True) or loads web/node_modules."""
    has_node_bin_const = False
    has_node_shell_const = False
    has_dynamic_which = False
    has_dynamic_exec = False

    # Equality-guard literals (e.g. `if command[0] == "npm": return CompletedProcess(...)` in a subprocess mock)
    # test for an intercepted command rather than constructing one to execute.
    eq_consts = set()
    for node in ast.walk(scope_node):
        if isinstance(node, ast.Compare) and all(isinstance(op, (ast.Eq, ast.NotEq)) for op in node.ops):
            for operand in (node.left, *node.comparators):
                if isinstance(operand, ast.Constant) and isinstance(operand.value, str):
                    eq_consts.add(operand)

    for node in ast.walk(scope_node):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and node not in docs:
            val = node.value
            if any(marker in val for marker in _NODE_MODULE_MARKERS):
                return True
            if node not in eq_consts:
                if val in _NODE_BINARIES:
                    has_node_bin_const = True
                if _NODE_SHELL_CMD_RE.search(val):
                    has_node_shell_const = True
        elif isinstance(node, ast.Attribute) and node.attr == "vitest_collect":
            return True
        elif isinstance(node, ast.Call):
            func_name = node.func.attr if isinstance(node.func, ast.Attribute) else (
                node.func.id if isinstance(node.func, ast.Name) else ""
            )
            if func_name == "which":
                arg0 = _call_arg(node, 0, "cmd")
                if arg0 is not None:
                    if isinstance(arg0, ast.Constant):
                        if arg0.value in _NODE_BINARIES:
                            return True
                    else:
                        has_dynamic_which = True
            elif func_name == "create_subprocess_exec" and node.args:
                if all(isinstance(a, ast.Constant) and isinstance(a.value, str) for a in node.args):
                    if _command_invokes_node_or_npm([a.value for a in node.args]):
                        return True
                else:
                    const_prefix = [a.value for a in node.args if isinstance(a, ast.Constant) and isinstance(a.value, str)]
                    if const_prefix and _command_invokes_node_or_npm(const_prefix):
                        return True
                    has_dynamic_exec = True
            elif func_name in _EXEC_FUNCS:
                arg0 = _call_arg(node, 0, "args", "cmd", "command")
                if arg0 is not None:
                    if isinstance(arg0, (ast.List, ast.Tuple)) and arg0.elts:
                        if all(isinstance(el, ast.Constant) and isinstance(el.value, str) for el in arg0.elts):
                            if _command_invokes_node_or_npm([el.value for el in arg0.elts]):
                                return True
                        else:
                            const_elts = [el.value for el in arg0.elts if isinstance(el, ast.Constant) and isinstance(el.value, str)]
                            if const_elts and _command_invokes_node_or_npm(const_elts):
                                return True
                            has_dynamic_exec = True
                    elif isinstance(arg0, ast.Constant) and isinstance(arg0.value, str):
                        if any(_command_invokes_node_or_npm(c) for c in _shell_commands(arg0.value)):
                            return True
                    else:
                        has_dynamic_exec = True

    if has_dynamic_which and has_node_bin_const:
        return True
    if has_dynamic_exec and (has_node_bin_const or has_node_shell_const):
        return True
    return False


def _scope_referenced_names(node: ast.AST) -> set[str]:
    names = set()
    for child in ast.walk(node):
        if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load):
            names.add(child.id)
        elif isinstance(child, ast.Attribute):
            names.add(child.attr)
    return names


def _module_node_scopes(tree: ast.Module) -> set[str]:
    """Return names of top-level functions/classes (or '<module>') that directly or transitively (via
    intra-file helpers) require Node/npm/npx."""
    docs = _docstrings_in(tree)
    defs: dict[str, ast.AST] = {}
    module_level_nodes = []
    for stmt in tree.body:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            defs[stmt.name] = stmt
        elif not _is_main_guard(stmt):
            module_level_nodes.append(stmt)

    scopes = {name for name, stmt in defs.items() if _scope_requires_node(stmt, docs)}
    mod_node = ast.Module(body=module_level_nodes, type_ignores=[]) if module_level_nodes else None
    if mod_node is not None and _scope_requires_node(mod_node, docs):
        scopes.add("<module>")

    # Propagate intra-file helper indirection to fixed point (e.g. build_console -> _mid -> _run_npm).
    if scopes and defs:
        refs = {name: _scope_referenced_names(stmt) - {name} for name, stmt in defs.items()}
        changed = True
        while changed:
            changed = False
            for name, used in refs.items():
                if name not in scopes and (used & scopes):
                    scopes.add(name)
                    changed = True
        if mod_node is not None and "<module>" not in scopes:
            if _scope_referenced_names(mod_node) & scopes:
                scopes.add("<module>")
    return scopes


def _resolve_repo_module(tree_root: Path, dotted: str) -> Path | None:
    parts = [p for p in dotted.split(".") if p]
    if not parts or parts[0] not in _LOCAL_TOP_PKGS:
        return None
    py = tree_root.joinpath(*parts).with_suffix(".py")
    if py.is_file():
        return py
    pkg = tree_root.joinpath(*parts, "__init__.py")
    if pkg.is_file():
        return pkg
    return None


def _file_local_imports(tree_root: Path, path: Path, ast_tree: ast.Module) -> list[tuple[Path, str | None, str]]:
    """Return [(target_py_path, imported_symbol_or_None_for_module, local_binding_name)] for local repo imports."""
    rel = path.relative_to(tree_root)
    pkg_parts = list(rel.parts[:-1])
    out = []
    for node in ast.walk(ast_tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                target = _resolve_repo_module(tree_root, alias.name)
                if target is not None:
                    out.append((target, None, alias.asname or alias.name.split(".")[0]))
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                cut = len(pkg_parts) - node.level + 1
                if cut < 0:
                    continue
                base_parts = pkg_parts[:cut]
                mod_parts = base_parts + ([p for p in (node.module or "").split(".") if p])
                mod_dotted = ".".join(mod_parts)
            else:
                mod_dotted = node.module or ""
            mod_target = _resolve_repo_module(tree_root, mod_dotted)
            for alias in node.names:
                if alias.name == "*":
                    if mod_target is not None:
                        out.append((mod_target, None, "*"))
                    continue
                sub_dotted = f"{mod_dotted}.{alias.name}" if mod_dotted else alias.name
                sub_target = _resolve_repo_module(tree_root, sub_dotted)
                if sub_target is not None:
                    out.append((sub_target, None, alias.asname or alias.name))
                elif mod_target is not None:
                    out.append((mod_target, alias.name, alias.asname or alias.name))
    return out


def _with_item_patches(item: ast.withitem) -> set[str]:
    """Identify which external boundaries ('which', 'subprocess') a `with patch...` context item mocks."""
    expr = item.context_expr
    if not isinstance(expr, ast.Call):
        return set()
    func = expr.func
    name = func.attr if isinstance(func, ast.Attribute) else (func.id if isinstance(func, ast.Name) else "")
    if name == "object" and len(expr.args) >= 2:
        attr = expr.args[1]
        if isinstance(attr, ast.Constant) and isinstance(attr.value, str):
            if attr.value == "which":
                return {"which"}
            if attr.value in ("run", "Popen", "check_output", "check_call"):
                return {"subprocess"}
    elif name == "patch" and expr.args:
        target = expr.args[0]
        if isinstance(target, ast.Constant) and isinstance(target.value, str):
            if target.value.endswith(".which") or target.value == "shutil.which":
                return {"which"}
            if any(target.value.endswith(f".{m}") for m in ("run", "Popen", "check_output", "check_call")):
                return {"subprocess"}
    return set()


def _test_has_unmocked_call_to(ast_tree: ast.Module, module_aliases: set[str],
                               direct_names: set[str], target_funcs: set[str]) -> bool:
    """True if `ast_tree` calls any function in `target_funcs` (via `alias.func(...)` or `func(...)`)
    outside a `with` stack that patches BOTH `which` and `subprocess`."""
    found_unmocked = False

    def visit(node: ast.AST, mocked: set[str]):
        nonlocal found_unmocked
        if found_unmocked:
            return
        if isinstance(node, ast.With):
            added = set()
            for item in node.items:
                added |= _with_item_patches(item)
            for child in node.body:
                visit(child, mocked | added)
            return
        if isinstance(node, ast.Call):
            hit = False
            if isinstance(node.func, ast.Attribute) and isinstance(node.func.value, ast.Name):
                if node.func.value.id in module_aliases and node.func.attr in target_funcs:
                    hit = True
            elif isinstance(node.func, ast.Name) and node.func.id in direct_names:
                hit = True
            if hit and not ({"which", "subprocess"} <= mocked):
                found_unmocked = True
                return
        for child in ast.iter_child_nodes(node):
            visit(child, mocked)

    visit(ast_tree, set())
    return found_unmocked


def _text_may_use_node(text: str) -> bool:
    return bool(_NODE_TEXT_RE.search(text))


def _imports_from_ast(tree: ast.Module, stems: set[str]) -> set[str]:
    """Same local-folder import extraction as `road/suite.py::_imports`, reusing an already-parsed AST."""
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            found |= {(node.module or "").split(".")[-1]} | {a.name for a in node.names}
        elif isinstance(node, ast.Import):
            found |= {a.name.split(".")[-1] for a in node.names}
    return found & stems


@functools.lru_cache(maxsize=8)
def _scan_test_graph(tree_root: Path = ROOT) -> tuple[list[str], set[str], set[str]]:
    """-> (discovered test modules, db-reaching test stems, node-requiring test stems).
    Follows local imports across `packages/spine/tests/`, `tools/`, `packages/`, `evals/`, and `road/`.
    Uses raw-text necessary-condition prefiltering before exact AST parsing so every candidate is
    AST-verified while unaffected modules are never redundantly parsed."""
    road_suite = _load_road_suite()
    discovered = road_suite.discover(str(tree_root))
    folder = tree_root / road_suite.TESTS
    stems = {p.stem for p in folder.glob("*.py")}

    text_cache: dict[Path, str] = {}
    ast_cache: dict[Path, ast.Module] = {}
    imports_cache: dict[Path, list[tuple[Path, str | None, str]]] = {}
    node_scopes_cache: dict[Path, set[str]] = {}

    def get_text(path: Path) -> str:
        if path not in text_cache:
            text_cache[path] = path.read_text(encoding="utf-8")
        return text_cache[path]

    def get_ast(path: Path) -> ast.Module:
        if path not in ast_cache:
            ast_cache[path] = ast.parse(get_text(path), filename=str(path))
        return ast_cache[path]

    def get_imports(path: Path) -> list[tuple[Path, str | None, str]]:
        if path not in imports_cache:
            imports_cache[path] = _file_local_imports(tree_root, path, get_ast(path))
        return imports_cache[path]

    def get_node_scopes(path: Path) -> set[str]:
        if path not in node_scopes_cache:
            if not _text_may_use_node(get_text(path)):
                node_scopes_cache[path] = set()
            else:
                node_scopes_cache[path] = _module_node_scopes(get_ast(path))
        return node_scopes_cache[path]

    # 1. Exact Node/npm/npx reachability across non-test repo modules (tools/, packages/, evals/, road/).
    # Reverse fixed-point: only files whose text mentions Node needles or a Node-using module stem are AST-parsed.
    test_paths = {s: folder / f"{s}.py" for s in stems}
    test_texts = {s: get_text(p) for s, p in test_paths.items()}
    test_local_imports: dict[str, set[str]] = {}

    def get_test_imports(stem: str) -> set[str]:
        if stem not in test_local_imports:
            test_local_imports[stem] = _imports_from_ast(get_ast(test_paths[stem]), stems)
        return test_local_imports[stem]

    non_test_paths: list[Path] = []
    for top in _LOCAL_TOP_PKGS:
        top_dir = tree_root / top
        if not top_dir.is_dir():
            continue
        for p in top_dir.rglob("*.py"):
            if "__pycache__" in p.parts or p.parent == folder:
                continue
            non_test_paths.append(p)

    repo_node_scopes: dict[Path, set[str]] = {}
    for p in non_test_paths:
        scopes = get_node_scopes(p)
        if scopes:
            repo_node_scopes[p] = set(scopes)

    repo_frontier = set(repo_node_scopes)
    while repo_frontier:
        frontier_needles = {p.parent.name if p.name == "__init__.py" else p.stem for p in repo_frontier}
        frontier_init_dirs = [p.parent for p in repo_frontier if p.name == "__init__.py"]
        next_repo_frontier: set[Path] = set()
        for p in non_test_paths:
            if "<module>" in repo_node_scopes.get(p, ()):
                continue
            txt = get_text(p)
            rel_init_hit = bool(frontier_init_dirs and "from ." in txt and any(p.is_relative_to(d) for d in frontier_init_dirs))
            if not rel_init_hit and not any(n in txt for n in frontier_needles):
                continue
            for target, sym, _binding in get_imports(p):
                t_scopes = repo_node_scopes.get(target)
                if not t_scopes:
                    continue
                if "<module>" in t_scopes or sym is None or sym in t_scopes:
                    repo_node_scopes.setdefault(p, set()).add("<module>")
                    next_repo_frontier.add(p)
                    break
        repo_frontier = next_repo_frontier

    repo_node_needles = {p.parent.name if p.name == "__init__.py" else p.stem for p in repo_node_scopes}
    repo_init_dirs = [p.parent for p in repo_node_scopes if p.name == "__init__.py"]

    # 2. Direct & transitive Node/npm/npx reachability for test modules in packages/spine/tests.
    direct_test_node = set()
    for stem in stems:
        p = test_paths[stem]
        txt = test_texts[stem]
        if _text_may_use_node(txt) and get_node_scopes(p):
            direct_test_node.add(stem)
            continue
        rel_init_hit = bool(repo_init_dirs and "from ." in txt and any(p.is_relative_to(d) for d in repo_init_dirs))
        if not rel_init_hit and (not repo_node_needles or not any(n in txt for n in repo_node_needles)):
            continue
        tree = get_ast(p)
        by_target: dict[Path, tuple[set[str], set[str], set[str]]] = {}
        for target, sym, binding in get_imports(p):
            if target not in repo_node_scopes:
                continue
            mod_aliases, direct_syms, direct_bindings = by_target.setdefault(target, (set(), set(), set()))
            if sym is None:
                mod_aliases.add(binding)
            else:
                direct_syms.add(sym)
                direct_bindings.add(binding)
        for target, (mod_aliases, _direct_syms, _direct_bindings) in by_target.items():
            t_scopes = repo_node_scopes[target]
            if "<module>" in t_scopes:
                direct_test_node.add(stem)
                break
            hit_direct_bindings = {
                bind2 for t2, sym2, bind2 in get_imports(p)
                if t2 == target and sym2 in t_scopes
            }
            if hit_direct_bindings and _test_has_unmocked_call_to(tree, mod_aliases, hit_direct_bindings, t_scopes):
                direct_test_node.add(stem)
                break
            if mod_aliases and _test_has_unmocked_call_to(tree, mod_aliases, set(), t_scopes):
                direct_test_node.add(stem)
                break

    node_stems = set(direct_test_node)
    node_frontier = set(direct_test_node)
    while node_frontier:
        next_node_frontier = set()
        for stem in stems - node_stems:
            txt = test_texts[stem]
            if any(target in txt for target in node_frontier):
                if get_test_imports(stem) & node_stems:
                    node_stems.add(stem)
                    next_node_frontier.add(stem)
        node_frontier = next_node_frontier

    # 3. Exact db_util reachability ONLY for discovered modules that require Node (uses road/suite.py directly).
    node_discovered = [m for m in discovered if m in node_stems]
    no_db_node = set(road_suite.no_database(str(tree_root), node_discovered)) if node_discovered else set()
    db_node_stems = {m for m in node_discovered if m not in no_db_node}

    return discovered, db_node_stems, node_stems


def _node_requiring_stems(tree_root: Path = ROOT) -> set[str]:
    return set(_scan_test_graph(tree_root)[2])


def _db_modules_requiring_node(tree_root: Path = ROOT) -> list[str]:
    discovered, db_stems, node_stems = _scan_test_graph(tree_root)
    return [m for m in discovered if m in db_stems and m in node_stems]


_BLOCK_HEADER_RE = re.compile(r"^([|>])([-+]?\d*|\d*[-+]?)(?:\s+#.*)?$")


def _parse_yaml_scalar(raw: str) -> str:
    """Parse a single-line YAML scalar (double-quoted, single-quoted, or plain) stripping trailing `# comments`."""
    s = raw.strip()
    if not s:
        return ""
    if s[0] == '"':
        out = []
        i = 1
        while i < len(s):
            ch = s[i]
            if ch == "\\" and i + 1 < len(s):
                nxt = s[i + 1]
                out.append({"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"'}.get(nxt, nxt))
                i += 2
                continue
            if ch == '"':
                return "".join(out)
            out.append(ch)
            i += 1
        return "".join(out)
    if s[0] == "'":
        out = []
        i = 1
        while i < len(s):
            if s[i] == "'":
                if i + 1 < len(s) and s[i + 1] == "'":
                    out.append("'")
                    i += 2
                    continue
                return "".join(out)
            out.append(s[i])
            i += 1
        return "".join(out)
    return re.split(r"(?:^|\s)#", s, maxsplit=1)[0].strip()


def _parse_yaml_mapping(lines: list[str], start: int, map_indent: int, first_line: str | None = None) -> tuple[dict, int]:
    """Read an indentation-delimited YAML mapping (supporting block scalars with trailing `# comments`,
    arbitrary valid block indentation, quoted/unquoted scalars, and nested mappings)."""
    out: dict = {}
    i = start
    pending = first_line
    while True:
        if pending is not None:
            content, pending = pending, None
            key_indent = map_indent
        else:
            while i < len(lines) and (not lines[i].strip() or lines[i].lstrip(" ").startswith("#")):
                i += 1
            if i >= len(lines):
                return out, i
            ind = len(lines[i]) - len(lines[i].lstrip(" "))
            if ind < map_indent:
                return out, i
            if ind > map_indent:
                i += 1
                continue
            content = lines[i][ind:]
            key_indent = ind
        m = re.match(r'^(?:"([^"]+)"|\'([^\']+)\'|([A-Za-z0-9_.-]+))\s*:(?:\s+(.*)|\s*)$', content)
        if not m:
            return out, i
        key = m.group(1) or m.group(2) or m.group(3)
        rest = (m.group(4) or "").strip()
        i += 1
        bm = _BLOCK_HEADER_RE.match(rest)
        if bm:
            style, indicator = bm.group(1), bm.group(2)
            digit_match = re.search(r"(\d+)", indicator)
            block = []
            while i < len(lines):
                line = lines[i]
                if not line.strip():
                    block.append(line)
                    i += 1
                    continue
                line_ind = len(line) - len(line.lstrip(" "))
                if line_ind <= key_indent:
                    break
                block.append(line)
                i += 1
            non_empty = [b for b in block if b.strip()]
            if not non_empty:
                out[key] = ""
                continue
            block_indent = (key_indent + int(digit_match.group(1))) if digit_match else (
                len(non_empty[0]) - len(non_empty[0].lstrip(" "))
            )
            stripped = [b[block_indent:] if len(b) >= block_indent else "" for b in block]
            while stripped and not stripped[-1].strip():
                stripped.pop()
            if style == ">":
                parts, para = [], []
                for s in stripped:
                    if not s.strip():
                        if para:
                            parts.append(" ".join(para))
                            para = []
                    else:
                        para.append(s.strip())
                if para:
                    parts.append(" ".join(para))
                out[key] = "\n".join(parts)
            else:
                out[key] = "\n".join(stripped)
        elif not re.split(r"(?:^|\s)#", rest, maxsplit=1)[0].strip():
            j = i
            while j < len(lines) and (not lines[j].strip() or lines[j].lstrip(" ").startswith("#")):
                j += 1
            if j < len(lines):
                child_ind = len(lines[j]) - len(lines[j].lstrip(" "))
                if child_ind > key_indent and not lines[j][child_ind:].startswith("- "):
                    out[key], i = _parse_yaml_mapping(lines, j, child_ind)
                    continue
            out[key] = None
        else:
            out[key] = _parse_yaml_scalar(rest)


def _is_seq_item(s: str) -> bool:
    return s == "-" or s.startswith("- ") or (s.startswith("-") and s[1:].lstrip(" ").startswith("#"))


def _parse_job_steps(job_block: str) -> list[dict]:
    """Parse the `steps:` sequence of a job block in checks.yml into a list of step dicts."""
    lines = job_block.splitlines()
    steps_idx = None
    steps_indent = None
    for idx, line in enumerate(lines):
        if re.match(r"^( +)steps:\s*(?:#.*)?$", line):
            steps_idx = idx + 1
            steps_indent = len(line) - len(line.lstrip(" "))
            break
    if steps_idx is None:
        return []
    i = steps_idx
    while i < len(lines) and (not lines[i].strip() or lines[i].lstrip(" ").startswith("#")):
        i += 1
    if i >= len(lines):
        return []
    item_indent = len(lines[i]) - len(lines[i].lstrip(" "))
    if item_indent < steps_indent or not _is_seq_item(lines[i][item_indent:]):
        return []
    parsed = []
    while i < len(lines):
        while i < len(lines) and (not lines[i].strip() or lines[i].lstrip(" ").startswith("#")):
            i += 1
        if i >= len(lines):
            break
        ind = len(lines[i]) - len(lines[i].lstrip(" "))
        if ind != item_indent or not _is_seq_item(lines[i][ind:]):
            break
        after = lines[i][ind + 1:]
        stripped_after = after.lstrip(" ")
        if not stripped_after or stripped_after.startswith("#"):
            j = i + 1
            while j < len(lines) and (not lines[j].strip() or lines[j].lstrip(" ").startswith("#")):
                j += 1
            if j < len(lines):
                child_ind = len(lines[j]) - len(lines[j].lstrip(" "))
                if child_ind > item_indent:
                    step_dict, next_i = _parse_yaml_mapping(lines, j, child_ind)
                else:
                    step_dict, next_i = {}, j
            else:
                step_dict, next_i = {}, j
        else:
            lead = len(after) - len(stripped_after)
            step_dict, next_i = _parse_yaml_mapping(lines, i, ind + 1 + lead, first_line=stripped_after)
        parsed.append(step_dict)
        i = next_i if next_i > i else i + 1
    return parsed


def _shell_commands(script: str) -> list[list[str]]:
    """Split a POSIX shell script into simple commands (lists of tokens), splitting on `;`, `&&`, `||`, `|`, `&`,
    `(`, `)`, `{`, `}`, and newlines, stripping `#` comments and handling `\\\n` continuations."""
    lex = shlex.shlex(script.replace("\\\n", " "), posix=True, punctuation_chars=";&|(){}\n")
    lex.whitespace = " \t\r"
    cmds, cur = [], []
    for tok in lex:
        if tok and all(c in ";&|(){}\n" for c in tok):
            if cur:
                cmds.append(cur)
                cur = []
        else:
            cur.append(tok)
    if cur:
        cmds.append(cur)
    return cmds


def _is_suite_run_command(cmd: list[str]) -> bool:
    i = 0
    while i < len(cmd) and (
        cmd[i] in _SHELL_LEAD_KEYWORDS or cmd[i] == "env" or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", cmd[i])
    ):
        i += 1
    if i < len(cmd) and os.path.basename(cmd[i]).startswith("python"):
        i += 1
        while i < len(cmd) and cmd[i].startswith("-") and cmd[i] != "--":
            i += 1
    return i + 1 < len(cmd) and cmd[i] == "road/suite.py" and cmd[i + 1] == "run"


def _suite_runs_database_only(suite_block: str) -> bool:
    """Whether `suite` invokes `road/suite.py run` with `--database-only` (parsed as YAML + shell commands)."""
    cmds = []
    for step in _parse_job_steps(suite_block):
        script = step.get("run")
        if not isinstance(script, str) or not script:
            continue
        for cmd in _shell_commands(script):
            if _is_suite_run_command(cmd):
                cmds.append(cmd)
    if len(cmds) != 1:
        raise AssertionError(f"suite must have exactly one `road/suite.py run` command, found {len(cmds)}")
    cmd = cmds[0]
    if any("`" in tok or "$(" in tok for tok in cmd):
        return False
    opts = cmd[:cmd.index("--")] if "--" in cmd else cmd
    return "--database-only" in opts


def _command_invokes_node_or_npm(cmd: list[str]) -> bool:
    i = 0
    while i < len(cmd):
        tok = cmd[i]
        base = os.path.basename(tok)
        if tok in _SHELL_LEAD_KEYWORDS or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tok):
            i += 1
            continue
        if base == "env":
            i += 1
            while i < len(cmd):
                arg = cmd[i]
                if arg == "--":
                    i += 1
                    break
                if arg in _ENV_ARG_FLAGS and i + 1 < len(cmd):
                    if arg in ("-S", "--split-string"):
                        if any(_command_invokes_node_or_npm(sub) for sub in _shell_commands(cmd[i + 1])):
                            return True
                    i += 2
                    continue
                if arg.startswith("--split-string="):
                    if any(_command_invokes_node_or_npm(sub) for sub in _shell_commands(arg.split("=", 1)[1])):
                        return True
                    i += 1
                    continue
                if arg.startswith("-") or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", arg):
                    i += 1
                    continue
                break
            continue
        if base in ("exec", "command", "time", "nice", "nohup", "timeout"):
            i += 1
            while i < len(cmd):
                arg = cmd[i]
                if arg == "--":
                    i += 1
                    break
                if base == "exec" and arg == "-a" and i + 1 < len(cmd):
                    i += 2
                    continue
                if base == "nice" and arg == "-n" and i + 1 < len(cmd):
                    i += 2
                    continue
                if base == "timeout" and arg in ("-s", "-k", "--signal", "--kill-after") and i + 1 < len(cmd):
                    i += 2
                    continue
                if arg.startswith("-"):
                    i += 1
                    continue
                break
            if base == "timeout" and i < len(cmd):
                i += 1  # consume duration operand
            continue
        if base in _NODE_SHELL_BINS:
            return True
        if base in _SH_BINS:
            for j in range(i + 1, len(cmd) - 1):
                if cmd[j].startswith("-") and not cmd[j].startswith("--") and "c" in cmd[j][1:]:
                    k = j + 2 if j + 2 < len(cmd) and cmd[j + 1] == "--" else j + 1
                    if any(_command_invokes_node_or_npm(sub) for sub in _shell_commands(cmd[k])):
                        return True
        for arg in cmd[i:]:
            for inner in re.findall(r"\$\(([^)]*)\)|`([^`]*)`", arg):
                snippet = inner[0] or inner[1]
                if any(_command_invokes_node_or_npm(sub) for sub in _shell_commands(snippet)):
                    return True
        return False
    return False


def _suite_runs_node_or_npm(suite_block: str) -> bool:
    for step in _parse_job_steps(suite_block):
        script = step.get("run")
        if not isinstance(script, str) or not script:
            continue
        for cmd in _shell_commands(script):
            if _command_invokes_node_or_npm(cmd):
                return True
    return False


class ShippingRuntimes(unittest.TestCase):
    def image_version(self, image):
        dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        tags = re.findall(rf"^FROM +(?:--\S+ +)*{image}:(\d+(?:\.\d+)*)(?=[-@\s]|$)",
                          dockerfile, re.M | re.I)
        self.assertEqual(len(tags), 1, f"Dockerfile must name one versioned {image} base image")
        return tags[0]

    def _setup_versions(self, job_block: str, job: str, image: str) -> list[str]:
        versions = []
        prefix = f"actions/setup-{image}@"
        for step in _parse_job_steps(job_block):
            uses = step.get("uses")
            if isinstance(uses, str) and uses.startswith(prefix):
                with_map = step.get("with") if isinstance(step.get("with"), dict) else {}
                version = with_map.get(f"{image}-version")
                self.assertIsNotNone(version, f"{job} must set {image}-version")
                versions.append(str(version))
        return versions

    def _assert_workflow_runtimes(self, workflow: str, *, subtests: bool = False):
        # Read the job blocks and setup steps by their indentation in checks.yml.
        blocks = re.split(r"^  ([\w-]+): *$", workflow.split("\njobs:\n", 1)[1], flags=re.M)
        jobs = dict(zip(blocks[1::2], blocks[2::2]))
        python_version = self.image_version("python")
        node_version = self.image_version("node")
        ctx = lambda **kw: self.subTest(**kw) if subtests else contextlib.nullcontext()  # noqa: E731

        for job in PRODUCT_JOBS:
            with ctx(job=job, runtime="python"):
                self.assertEqual(self._setup_versions(jobs[job], job, "python"), [python_version],
                                 f"{job} must use the image's python")

        for job in NODE_REQUIRED_JOBS:
            with ctx(job=job, runtime="node"):
                self.assertEqual(self._setup_versions(jobs[job], job, "node"), [node_version],
                                 f"{job} must use the image's node")

        with ctx(job="suite", runtime="node"):
            node_versions = self._setup_versions(jobs["suite"], "suite", "node")
            if _suite_runs_database_only(jobs["suite"]):
                self.assertEqual(node_versions, [],
                                 "suite --database-only must not install actions/setup-node")
                self.assertFalse(_suite_runs_node_or_npm(jobs["suite"]),
                                 "suite --database-only must not invoke node/npm/npx")
                self.assertEqual(_db_modules_requiring_node(), [],
                                 "suite --database-only has no Node, so no DB test module may require Node")
            else:
                self.assertEqual(node_versions, [node_version],
                                 "suite must use the image's node when not running --database-only")

    def test_each_product_job_uses_the_images_python_and_node(self):
        workflow = (ROOT / ".github/workflows/checks.yml").read_text(encoding="utf-8")
        self._assert_workflow_runtimes(workflow, subtests=True)

    def test_database_only_suite_mode_is_fail_closed_in_both_states(self):
        # Prove the AST Node detector is non-vacuous on the real tree.
        detected = _node_requiring_stems()
        for expected in ("test_reason_visible", "test_member_surface_floor",
                         "test_console_panel_sentences", "web_marks"):
            self.assertIn(expected, detected)
        self.assertEqual(_db_modules_requiring_node(), [],
                         "no database test module may require Node or web/node_modules")

        workflow = (ROOT / ".github/workflows/checks.yml").read_text(encoding="utf-8")
        node_block = (
            "      - uses: actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020  # v4.4.0\n"
            "        with:\n"
            '          node-version: "26"\n'
            "      - name: Install the console syntax toolchain\n"
            "        run: npm ci\n"
            "        working-directory: web\n"
        )
        run_plain = '        run: python3 road/suite.py run --tree . --job "$GROUP" --workers 2\n'
        run_db = '        run: python3 road/suite.py run --tree . --job "$GROUP" --workers 2 --database-only\n'

        if run_plain in workflow:
            pre_patch = workflow
            post_patch = workflow.replace(node_block, "", 1).replace(run_plain, run_db, 1)
        else:
            post_patch = workflow
            pre_patch = workflow.replace(
                "      - name: Pull the test database's image\n",
                node_block + "      - name: Pull the test database's image\n",
                1,
            ).replace(run_db, run_plain, 1)

        # Both valid lockstep states pass.
        self._assert_workflow_runtimes(pre_patch)
        self._assert_workflow_runtimes(post_patch)

        # Pre-patch without Node in suite must FAIL.
        with self.assertRaises(AssertionError):
            self._assert_workflow_runtimes(pre_patch.replace(node_block, "", 1))

        # Comment-spoofed or shell-chained --database-only (or after `--` end-of-options) without Node must FAIL.
        for fake_flag in (
            run_plain.rstrip("\n") + "  # --database-only\n",
            run_plain.rstrip("\n") + " && echo --database-only\n",
            run_plain.rstrip("\n") + "; echo --database-only\n",
            run_plain.rstrip("\n") + " $(echo --database-only)\n",
            run_plain.rstrip("\n") + " -- --database-only\n",
        ):
            with self.subTest(fake_flag=fake_flag), self.assertRaises(AssertionError):
                self._assert_workflow_runtimes(post_patch.replace(run_db, fake_flag, 1))

        # Valid YAML folded scalar (`run: >`) with --database-only must PASS.
        folded_db = (
            "        run: >\n"
            "          python3 road/suite.py run --tree .\n"
            '          --job "$GROUP" --workers 2\n'
            "          --database-only\n"
        )
        self._assert_workflow_runtimes(post_patch.replace(run_db, folded_db, 1))

        # Post-patch that leaves setup-node or ANY npm/npx/node command in suite must FAIL.
        with self.assertRaises(AssertionError):
            self._assert_workflow_runtimes(pre_patch.replace(run_plain, run_db, 1))
        for bad_run in (
            "        run: npm ci\n        working-directory: web\n",
            "        run: npm --prefix web ci\n",
            "        run: cd web && npm ci\n",
            '        run: bash -c "cd web && npm ci"\n',
            '        run: sh -lc "npm ci"\n',
            '        run: sh -c -- "npm ci"\n',
            '        run: bash -lc "npm ci"\n',
            '        run: bash -euc "cd web && npm ci"\n',
            "        run: if true; then npm ci; fi\n",
            "        run: '{ npm ci; }'\n",
            "        run: \"{ npm ci; }\"\n",
            "        run: ! npm ci\n",
            "        run: env -C web npm ci\n",
            "        run: | # comment\n          npm ci\n",
            "        run: |\n         npm ci\n",
            '        run: "npm ci" # note\n',
            "        run: 'npm ci' # note\n",
            "        run: npx vitest --version\n",
            "        run: node -e 'process.exit(0)'\n",
        ):
            with self.subTest(bad_run=bad_run):
                injected = post_patch.replace(
                    "      - name: Pull the test database's image\n",
                    "      - name: Sneaky node step\n" + bad_run
                    + "      - name: Pull the test database's image\n",
                    1,
                )
                with self.assertRaises(AssertionError):
                    self._assert_workflow_runtimes(injected)

        # Unquoted braces in a plain scalar (`{ npm ci; }`), 2+ spaces after `-`, bare `-`, and quoted `uses:` must FAIL.
        for bad_step in (
            "      - name: Braces block\n        run: |\n          { npm ci; }\n",
            '      - uses:  actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020  # v4.4.0\n'
            '        with:\n          node-version: "26"\n',
            '      - uses: "actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020"\n'
            '        with:\n          node-version: "26"\n',
            '      -  uses: actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020  # v4.4.0\n'
            '         with:\n           node-version: "26"\n',
            '      -\n        uses: actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020  # v4.4.0\n'
            '        with:\n          node-version: "26"\n',
        ):
            with self.subTest(bad_step=bad_step):
                injected = post_patch.replace(
                    "      - name: Pull the test database's image\n",
                    bad_step + "      - name: Pull the test database's image\n",
                    1,
                )
                with self.assertRaises(AssertionError):
                    self._assert_workflow_runtimes(injected)

        # Post-patch when a DB module requires Node must FAIL.
        with patch(f"{__name__}._db_modules_requiring_node", return_value=["test_hypothetical_db_node"]):
            with self.assertRaises(AssertionError):
                self._assert_workflow_runtimes(post_patch)

    def test_node_detector_catches_transitive_tools_loops_variables_and_unmocked_calls(self):
        """Regression guard for Finding 1: `_db_modules_requiring_node()` must follow local imports into
        `tools/` and `packages/spine/`, detect loop/variable `which` & `subprocess` Node/npm calls (and
        `shell=True`), flag calls that fail to mock both `which` and `subprocess`, and allow cleanly mocked
        calls."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tests = root / "packages" / "spine" / "tests"
            tools = root / "tools"
            tests.mkdir(parents=True)
            tools.mkdir(parents=True)
            (root / "packages" / "__init__.py").write_text("", encoding="utf-8")
            (root / "packages" / "spine" / "__init__.py").write_text("", encoding="utf-8")
            (tests / "__init__.py").write_text("", encoding="utf-8")
            (tools / "__init__.py").write_text("", encoding="utf-8")
            (tests / "db_util.py").write_text("TENANT = '00000000-0000-4000-8000-000000000001'\n", encoding="utf-8")

            # 1. Helper with loop-based shutil.which over ("docker", "npm", "openssl") and subprocess.run(["npm", ...]).
            (tools / "launcher.py").write_text(
                "import shutil, subprocess\n"
                "def main():\n"
                "    for command in ('docker', 'npm', 'openssl'):\n"
                "        if shutil.which(command) is None:\n"
                "            return 1\n"
                "    subprocess.run(['npm', 'run', 'build'], check=True)\n"
                "    return 0\n"
                "def safe_helper():\n"
                "    return 42\n",
                encoding="utf-8",
            )
            # 2. Helper with variable command list passed to subprocess.run.
            (root / "packages" / "spine" / "var_runner.py").write_text(
                "import subprocess\n"
                "def build():\n"
                "    cmd = ['npm', 'ci']\n"
                "    return subprocess.run(cmd)\n",
                encoding="utf-8",
            )
            # 3. Helper with shell=True string command.
            (tools / "shell_runner.py").write_text(
                "import subprocess\n"
                "def run_web():\n"
                "    return subprocess.run('cd web && npm ci', shell=True)\n",
                encoding="utf-8",
            )

            # DB tests exercising each shape:
            # - unmocked loop/which helper (ONLY subprocess mocked, missing shutil.which mock!) -> CAUGHT
            (tests / "test_db_missing_which_mock.py").write_text(
                "import subprocess, unittest\n"
                "from unittest.mock import patch\n"
                "from packages.spine.tests import db_util\n"
                "class T(unittest.TestCase):\n"
                "    def test_x(self):\n"
                "        from tools import launcher\n"
                "        with patch.object(subprocess, 'run'):\n"
                "            launcher.main()\n",
                encoding="utf-8",
            )
            # - variable subprocess list in packages/spine -> CAUGHT
            (tests / "test_db_var_runner.py").write_text(
                "import unittest\n"
                "from packages.spine.tests import db_util\n"
                "from packages.spine import var_runner\n"
                "class T(unittest.TestCase):\n"
                "    def test_x(self): var_runner.build()\n",
                encoding="utf-8",
            )
            # - shell=True in tools/ -> CAUGHT
            (tests / "test_db_shell_runner.py").write_text(
                "import unittest\n"
                "from packages.spine.tests import db_util\n"
                "from tools.shell_runner import run_web\n"
                "class T(unittest.TestCase):\n"
                "    def test_x(self): run_web()\n",
                encoding="utf-8",
            )
            # - cleanly mocked (BOTH which and subprocess mocked) -> ALLOWED
            (tests / "test_db_both_mocked.py").write_text(
                "import subprocess, unittest\n"
                "from unittest.mock import patch\n"
                "from packages.spine.tests import db_util\n"
                "class T(unittest.TestCase):\n"
                "    def test_x(self):\n"
                "        from tools import launcher\n"
                "        with patch.object(launcher.shutil, 'which', return_value='/fictional/tool'), \\\n"
                "                patch.object(subprocess, 'run'):\n"
                "            launcher.main()\n",
                encoding="utf-8",
            )
            # - only imports safe_helper (not launcher.main) -> ALLOWED
            (tests / "test_db_safe_symbol.py").write_text(
                "import unittest\n"
                "from packages.spine.tests import db_util\n"
                "from tools.launcher import safe_helper\n"
                "class T(unittest.TestCase):\n"
                "    def test_x(self): safe_helper()\n",
                encoding="utf-8",
            )

            self.assertEqual(
                _db_modules_requiring_node(root),
                ["test_db_missing_which_mock", "test_db_shell_runner", "test_db_var_runner"],
            )

    def test_node_detector_catches_wrapper_argv_kwargs_intrafile_indirection_prefilter_and_relative_init(self):
        """Regression witnesses for Side-Kick R1 Finding 1 (5 bypass shapes) and Attacker V2 R3-1 (2 shapes)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tests = root / "packages" / "spine" / "tests"
            tools = root / "tools"
            pkg = tools / "nodepkg"
            subpkg = pkg / "sub"
            for d in (tests, tools, pkg, subpkg):
                d.mkdir(parents=True, exist_ok=True)
            for p in (root / "packages", root / "packages" / "spine", tests, tools):
                (p / "__init__.py").write_text("", encoding="utf-8")
            (tests / "db_util.py").write_text("TENANT = '00000000-0000-4000-8000-000000000001'\n", encoding="utf-8")

            # Shape 1: subprocess.run(["bash", "-c", "npm ci"]) and sh -lc
            (tools / "bash_argv.py").write_text(
                "import subprocess\n"
                "def go(): return subprocess.run(['bash', '-c', 'npm ci'])\n"
                "def go_sh(): return subprocess.run(['sh', '-lc', 'cd web && npx vitest'])\n",
                encoding="utf-8",
            )
            # Shape 2: subprocess.run(["env", "npm", "ci"]) and env with flags/KEY=VAL before npm
            (tools / "env_argv.py").write_text(
                "import subprocess\n"
                "def go(): return subprocess.run(['env', 'npm', 'ci'])\n"
                "def go_flags(): return subprocess.run(['env', '-C', 'web', 'FOO=1', 'npm', 'ci'])\n",
                encoding="utf-8",
            )
            # Shape 3: keyword args= (run, Popen, call, check_call, check_output) and create_subprocess_exec
            (tools / "kw_args.py").write_text(
                "import asyncio, subprocess\n"
                "def go_run(): return subprocess.run(args=['npm', 'ci'])\n"
                "def go_popen(): return subprocess.Popen(args=['npm', 'ci'])\n"
                "def go_call(): return subprocess.call(args=['npm', 'ci'])\n"
                "def go_check_call(): return subprocess.check_call(args=['npm', 'ci'])\n"
                "def go_check_output(): return subprocess.check_output(args=['npm', 'ci'])\n"
                "async def go_async(): return await asyncio.create_subprocess_exec('env', 'npm', 'ci')\n",
                encoding="utf-8",
            )
            # Shape 4: keyword cmd= (`shutil.which(cmd="npm")`)
            (tools / "kw_which.py").write_text(
                "import shutil\n"
                "def go(): return shutil.which(cmd='npm')\n",
                encoding="utf-8",
            )
            # Shape 5: intra-file multi-hop helper indirection (`build_console -> _mid -> _run_npm`)
            (tools / "indirect.py").write_text(
                "import subprocess\n"
                "def _run_npm(): return subprocess.run(['npm', 'ci'])\n"
                "def _mid(): return _run_npm()\n"
                "def build_console(): return _mid()\n"
                "def unrelated(): return 1\n",
                encoding="utf-8",
            )
            # R3-1a: prefilter must not miss `"cd web && node"` (node at end of string)
            (tools / "end_node.py").write_text(
                "import subprocess\n"
                "def go(): return subprocess.run('cd web && node', shell=True)\n",
                encoding="utf-8",
            )
            # R4 P2-2: os.popen("npm --version") and yarn/pnpm/corepack
            (tools / "os_popen_npm.py").write_text(
                "import os\n"
                "def go(): return os.popen('npm --version')\n",
                encoding="utf-8",
            )
            (tools / "yarn_build.py").write_text(
                "import subprocess\n"
                "def go(): return subprocess.run(['yarn', 'build'])\n",
                encoding="utf-8",
            )
            # R3-1b: `__init__.py` in import-graph frontier imported via relative `from .`, `from .foo`, `from ..`
            (pkg / "leaf.py").write_text(
                "import subprocess\n"
                "def run_leaf(): return subprocess.run(['npm', 'ci'])\n",
                encoding="utf-8",
            )
            (pkg / "__init__.py").write_text(
                "from .leaf import run_leaf\n"
                "def run_npm(): return run_leaf()\n",
                encoding="utf-8",
            )
            (pkg / "helper.py").write_text(
                "from . import run_npm\n"
                "def call_it(): return run_npm()\n",
                encoding="utf-8",
            )
            (subpkg / "__init__.py").write_text("", encoding="utf-8")
            (subpkg / "deep.py").write_text(
                "from .. import run_npm\n"
                "def call_deep(): return run_npm()\n",
                encoding="utf-8",
            )

            cases = {
                "test_db_bash_argv": "from tools import bash_argv\nclass T(unittest.TestCase):\n    def test_x(self): bash_argv.go()\n",
                "test_db_sh_lc_argv": "from tools import bash_argv\nclass T(unittest.TestCase):\n    def test_x(self): bash_argv.go_sh()\n",
                "test_db_env_argv": "from tools import env_argv\nclass T(unittest.TestCase):\n    def test_x(self): env_argv.go()\n",
                "test_db_env_flags_argv": "from tools import env_argv\nclass T(unittest.TestCase):\n    def test_x(self): env_argv.go_flags()\n",
                "test_db_kw_run": "from tools import kw_args\nclass T(unittest.TestCase):\n    def test_x(self): kw_args.go_run()\n",
                "test_db_kw_popen": "from tools import kw_args\nclass T(unittest.TestCase):\n    def test_x(self): kw_args.go_popen()\n",
                "test_db_kw_call": "from tools import kw_args\nclass T(unittest.TestCase):\n    def test_x(self): kw_args.go_call()\n",
                "test_db_kw_check_call": "from tools import kw_args\nclass T(unittest.TestCase):\n    def test_x(self): kw_args.go_check_call()\n",
                "test_db_kw_check_output": "from tools import kw_args\nclass T(unittest.TestCase):\n    def test_x(self): kw_args.go_check_output()\n",
                "test_db_async_exec": "from tools import kw_args\nclass T(unittest.TestCase):\n    def test_x(self): kw_args.go_async()\n",
                "test_db_kw_which": "from tools import kw_which\nclass T(unittest.TestCase):\n    def test_x(self): kw_which.go()\n",
                "test_db_indirect": "from tools.indirect import build_console\nclass T(unittest.TestCase):\n    def test_x(self): build_console()\n",
                "test_db_end_node": "from tools import end_node\nclass T(unittest.TestCase):\n    def test_x(self): end_node.go()\n",
                "test_db_os_popen_npm": "from tools import os_popen_npm\nclass T(unittest.TestCase):\n    def test_x(self): os_popen_npm.go()\n",
                "test_db_yarn_build": "from tools import yarn_build\nclass T(unittest.TestCase):\n    def test_x(self): yarn_build.go()\n",
                "test_db_rel_init": "from tools.nodepkg import helper\nclass T(unittest.TestCase):\n    def test_x(self): helper.call_it()\n",
                "test_db_rel_parent_init": "from tools.nodepkg.sub import deep\nclass T(unittest.TestCase):\n    def test_x(self): deep.call_deep()\n",
            }
            for name, body in cases.items():
                (tests / f"{name}.py").write_text(
                    "import unittest\nfrom packages.spine.tests import db_util\n" + body,
                    encoding="utf-8",
                )
            # Negative control: importing `unrelated` from indirect.py must stay clean.
            (tests / "test_db_indirect_clean.py").write_text(
                "import unittest\nfrom packages.spine.tests import db_util\n"
                "from tools.indirect import unrelated\n"
                "class T(unittest.TestCase):\n    def test_x(self): unrelated()\n",
                encoding="utf-8",
            )

            self.assertEqual(_db_modules_requiring_node(root), sorted(cases))

    def test_the_package_floor_matches_the_images_python_minor(self):
        image_minor = ".".join(self.image_version("python").split(".")[:2])
        with (ROOT / "packages/spine/pyproject.toml").open("rb") as metadata:
            project = tomllib.load(metadata)["project"]
        self.assertEqual(project["requires-python"], f">={image_minor}")


if __name__ == "__main__":
    unittest.main()
