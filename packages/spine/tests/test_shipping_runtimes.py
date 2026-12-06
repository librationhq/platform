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
_NODE_SHELL_BINS = _NODE_BINARIES
_SHELL_LEAD_KEYWORDS = frozenset({
    "if", "then", "elif", "else", "fi", "do", "done", "while", "until", "case", "esac", "in",
    "!", "{", "}", "coproc", "time",
})
_SH_BINS = frozenset({"sh", "bash", "dash", "zsh"})
_LOCAL_TOP_PKGS = frozenset({"packages", "tools", "evals", "road"})
_NODE_MODULE_MARKERS = ("require('./node_modules/", 'require("./node_modules/',
                        "require('typescript')", 'require("typescript")',
                        "node_modules/typescript", "node_modules/vite",
                        "vitest_collect")
_NODE_SHELL_CMD_RE = re.compile(r"(?:^|[;&|({\s/!`\"'])(?:node|npm|npx|yarn|pnpm|corepack)(?:$|[;&|)}\s`\"'])")
_NODE_TEXT_RE = re.compile(r"npm|npx|yarn|pnpm|corepack|vitest|typescript|node")
_SUBPROCESS_EXEC_FUNCS = frozenset({"run", "Popen", "call", "check_output", "check_call"})
_SUBPROCESS_SHELL_FUNCS = frozenset({"getoutput", "getstatusoutput"})
_OS_SHELL_FUNCS = frozenset({"system", "popen"})
_OS_EXEC_L = frozenset({"execl", "execle", "execlp", "execlpe"})
_OS_EXEC_V = frozenset({"execv", "execve", "execvp", "execvpe", "posix_spawn", "posix_spawnp"})
_OS_SPAWN_L = frozenset({"spawnl", "spawnle", "spawnlp", "spawnlpe"})
_OS_SPAWN_V = frozenset({"spawnv", "spawnve", "spawnvp", "spawnvpe"})
_OS_ALL_EXEC = _OS_SHELL_FUNCS | _OS_EXEC_L | _OS_EXEC_V | _OS_SPAWN_L | _OS_SPAWN_V
_UNKNOWN = object()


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
    if pos >= 0 and len(call.args) > pos:
        return call.args[pos]
    for kw in call.keywords:
        if kw.arg in kw_names:
            return kw.value
    return None


def _dotted_name(node: ast.AST) -> str | None:
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
        return ".".join(reversed(parts))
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


def _stdlib_import_aliases(tree: ast.AST) -> dict[str, str]:
    """Map local names to canonical stdlib module names (`subprocess`, `shutil`, `os`, `asyncio`)."""
    wanted = {"subprocess", "shutil", "os", "asyncio"}
    aliases: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name in wanted:
                    aliases[alias.asname or alias.name] = alias.name
    return aliases


def _eval_expr(node: ast.AST | None, env: dict, cls_env: dict, self_cls: str | None = None):
    """Best-effort static evaluation for constant strings, f-strings, lists/tuples, dicts, and class attrs."""
    if node is None:
        return _UNKNOWN
    if isinstance(node, ast.Constant):
        return node.value if isinstance(node.value, (str, int, float, bool)) else _UNKNOWN
    if isinstance(node, ast.Name):
        return env.get(node.id, _UNKNOWN)
    if isinstance(node, ast.Attribute):
        if isinstance(node.value, ast.Name):
            if node.value.id in ("self", "cls") and self_cls is not None:
                return cls_env.get((self_cls, node.attr), _UNKNOWN)
            return cls_env.get((node.value.id, node.attr), _UNKNOWN)
        return _UNKNOWN
    if isinstance(node, (ast.List, ast.Tuple)):
        items = []
        for el in node.elts:
            if isinstance(el, ast.Starred):
                val = _eval_expr(el.value, env, cls_env, self_cls)
                if isinstance(val, (list, tuple)):
                    items.extend(val)
                else:
                    items.append("__DYN__")
            else:
                val = _eval_expr(el, env, cls_env, self_cls)
                items.append(val if isinstance(val, str) else "__DYN__")
        return tuple(items) if isinstance(node, ast.Tuple) else items
    if isinstance(node, ast.JoinedStr):
        parts = []
        for piece in node.values:
            if isinstance(piece, ast.Constant) and isinstance(piece.value, str):
                parts.append(piece.value)
            elif isinstance(piece, ast.FormattedValue):
                val = _eval_expr(piece.value, env, cls_env, self_cls)
                parts.append(val if isinstance(val, str) else "__DYN__")
            else:
                parts.append("__DYN__")
        return "".join(parts)
    if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        left = _eval_expr(node.left, env, cls_env, self_cls)
        right = _eval_expr(node.right, env, cls_env, self_cls)
        if isinstance(left, str) and isinstance(right, str):
            return left + right
        if isinstance(left, (list, tuple)) and isinstance(right, (list, tuple)):
            return list(left) + list(right)
        if isinstance(left, (list, tuple)):
            return list(left) + ["__DYN__"]
        return _UNKNOWN
    if isinstance(node, ast.Dict):
        out = {}
        for k_node, v_node in zip(node.keys, node.values):
            k = _eval_expr(k_node, env, cls_env, self_cls)
            v = _eval_expr(v_node, env, cls_env, self_cls)
            if isinstance(k, (str, int)) and v is not _UNKNOWN:
                out[k] = v
        return out
    if isinstance(node, ast.Subscript):
        base = _eval_expr(node.value, env, cls_env, self_cls)
        key = _eval_expr(node.slice, env, cls_env, self_cls)
        if isinstance(base, dict) and key in base:
            return base[key]
        if isinstance(base, (list, tuple)) and isinstance(key, int) and -len(base) <= key < len(base):
            return base[key]
        return _UNKNOWN
    return _UNKNOWN


def _value_mentions_node(val) -> tuple[bool, bool]:
    """Return (has_node_bin, has_node_shell) for a statically evaluated constant value."""
    has_bin, has_shell = False, False
    if isinstance(val, str):
        if val in _NODE_BINARIES or (("/" in val or "\\" in val) and os.path.basename(val) in _NODE_BINARIES):
            has_bin = True
        if _NODE_SHELL_CMD_RE.search(val):
            has_shell = True
    elif isinstance(val, (list, tuple, set)):
        for item in val:
            b, s = _value_mentions_node(item)
            has_bin = has_bin or b
            has_shell = has_shell or s
    elif isinstance(val, dict):
        for item in val.values():
            b, s = _value_mentions_node(item)
            has_bin = has_bin or b
            has_shell = has_shell or s
    return has_bin, has_shell


def _extract_module_constants(tree: ast.Module) -> tuple[dict, dict, set[str], set[tuple[str, str]]]:
    """Extract top-level and class-level simple constant values and which names/attrs mention Node."""
    raw_mod: dict[str, ast.AST] = {}
    raw_cls: dict[tuple[str, str], ast.AST] = {}
    for stmt in tree.body:
        if isinstance(stmt, ast.Assign):
            for tgt in stmt.targets:
                if isinstance(tgt, ast.Name):
                    raw_mod[tgt.id] = stmt.value
        elif isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name) and stmt.value is not None:
            raw_mod[stmt.target.id] = stmt.value
        elif isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
            # If a helper function returns a Node-bearing literal/expression (e.g. `def get_cmd(): return ['node', '-v']`),
            # mark its name in `node_const_names` so callers passing `get_cmd()` to a dynamic exec/which are caught.
            for sub in ast.walk(stmt):
                if isinstance(sub, ast.Return) and sub.value is not None:
                    raw_mod.setdefault(stmt.name, sub.value)
        elif isinstance(stmt, ast.ClassDef):
            for cstmt in stmt.body:
                if isinstance(cstmt, ast.Assign):
                    for tgt in cstmt.targets:
                        if isinstance(tgt, ast.Name):
                            raw_cls[(stmt.name, tgt.id)] = cstmt.value
                elif isinstance(cstmt, ast.AnnAssign) and isinstance(cstmt.target, ast.Name) and cstmt.value is not None:
                    raw_cls[(stmt.name, cstmt.target.id)] = cstmt.value

    mod_vals: dict = {}
    cls_vals: dict = {}
    for _ in range(4):
        for name, expr in raw_mod.items():
            val = _eval_expr(expr, mod_vals, cls_vals)
            if val is not _UNKNOWN:
                mod_vals[name] = val
        for (cname, aname), expr in raw_cls.items():
            val = _eval_expr(expr, mod_vals, cls_vals, self_cls=cname)
            if val is not _UNKNOWN:
                cls_vals[(cname, aname)] = val

    node_const_names: set[str] = set()
    node_cls_attrs: set[tuple[str, str]] = set()
    for name, val in mod_vals.items():
        b, s = _value_mentions_node(val)
        if b or s:
            node_const_names.add(name)
    for key, val in cls_vals.items():
        b, s = _value_mentions_node(val)
        if b or s:
            node_cls_attrs.add(key)
    return mod_vals, cls_vals, node_const_names, node_cls_attrs


def _call_boundary_tag(call: ast.Call, stdlib_aliases: dict[str, str]) -> tuple[str, str]:
    """Return (func_name, exact_boundary_tag) for a call node."""
    if isinstance(call.func, ast.Attribute):
        attr = call.func.attr
        owner = _dotted_name(call.func.value)
        if owner:
            canon = stdlib_aliases.get(owner, owner)
            for mod in ("subprocess", "shutil", "os", "asyncio"):
                if canon == mod or owner.endswith(f".{mod}"):
                    return attr, f"{mod}.{attr}"
        return attr, f"<attr>.{attr}"
    if isinstance(call.func, ast.Name):
        return call.func.id, f"<local>.{call.func.id}"
    return "", "<unknown>"


def _scope_node_boundaries(
    scope_node: ast.AST,
    docs: set,
    stdlib_aliases: dict[str, str],
    mod_vals: dict,
    cls_vals: dict,
    node_const_names: set[str],
    node_cls_attrs: set[tuple[str, str]],
    self_cls: str | None = None,
) -> set[str]:
    """Return exact boundary tags (e.g. `{'shutil.which', 'subprocess.run'}`, `{'subprocess.Popen'}`,
    `{'os.execvp'}`, `{'node_runtime'}`) required by `scope_node`."""
    # Collect simple local constant assignments inside this scope (overlaying module constants).
    local_env = dict(mod_vals)
    for node in ast.walk(scope_node):
        if isinstance(node, ast.Assign):
            for tgt in node.targets:
                if isinstance(tgt, ast.Name):
                    val = _eval_expr(node.value, local_env, cls_vals, self_cls)
                    if val is not _UNKNOWN:
                        local_env[tgt.id] = val
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name) and node.value is not None:
            val = _eval_expr(node.value, local_env, cls_vals, self_cls)
            if val is not _UNKNOWN:
                local_env[node.target.id] = val

    # Equality-guard literals (e.g. `if command[0] == "npm": return CompletedProcess(...)` in a subprocess mock)
    # test for an intercepted command rather than constructing one to execute.
    eq_consts = set()
    for node in ast.walk(scope_node):
        if isinstance(node, ast.Compare) and all(isinstance(op, (ast.Eq, ast.NotEq)) for op in node.ops):
            for operand in (node.left, *node.comparators):
                if isinstance(operand, ast.Constant) and isinstance(operand.value, str):
                    eq_consts.add(operand)

    direct_tags: set[str] = set()
    dyn_which_tags: set[str] = set()
    dyn_exec_tags: set[str] = set()
    has_node_bin_const = False
    has_node_shell_const = False

    for node in ast.walk(scope_node):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and node not in docs:
            val = node.value
            if any(marker in val for marker in _NODE_MODULE_MARKERS):
                direct_tags.add("node_runtime")
            if node not in eq_consts:
                if val in _NODE_BINARIES:
                    has_node_bin_const = True
                if _NODE_SHELL_CMD_RE.search(val):
                    has_node_shell_const = True
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if node.id in node_const_names:
                has_node_bin_const = True
                has_node_shell_const = True
        elif isinstance(node, ast.Attribute):
            if node.attr == "vitest_collect":
                direct_tags.add("node_runtime")
            owner = _dotted_name(node.value)
            if owner:
                key = (self_cls, node.attr) if owner in ("self", "cls") and self_cls else (owner, node.attr)
                if key in node_cls_attrs:
                    has_node_bin_const = True
                    has_node_shell_const = True
        elif isinstance(node, ast.Call):
            func_name, btag = _call_boundary_tag(node, stdlib_aliases)
            if func_name == "which":
                arg0 = _call_arg(node, 0, "cmd")
                if arg0 is not None:
                    val = _eval_expr(arg0, local_env, cls_vals, self_cls)
                    if isinstance(val, str) and "__DYN__" not in val:
                        if val in _NODE_BINARIES or os.path.basename(val) in _NODE_BINARIES:
                            direct_tags.add(btag)
                    else:
                        dyn_which_tags.add(btag)
            elif func_name == "create_subprocess_exec" and node.args:
                argv = []
                any_dyn = False
                for a in node.args:
                    val = _eval_expr(a, local_env, cls_vals, self_cls)
                    if isinstance(val, str) and "__DYN__" not in val:
                        argv.append(val)
                    else:
                        argv.append("__DYN__")
                        any_dyn = True
                if argv and _argv_invokes_node_or_npm(argv):
                    direct_tags.add(btag)
                if any_dyn:
                    dyn_exec_tags.add(btag)
            elif func_name in ("create_subprocess_shell", *_OS_SHELL_FUNCS, *_SUBPROCESS_SHELL_FUNCS):
                arg0 = _call_arg(node, 0, "cmd", "command", "args")
                if arg0 is not None:
                    val = _eval_expr(arg0, local_env, cls_vals, self_cls)
                    if isinstance(val, str):
                        if _script_invokes_node_or_npm(val):
                            direct_tags.add(btag)
                        if "__DYN__" in val:
                            dyn_exec_tags.add(btag)
                    else:
                        dyn_exec_tags.add(btag)
            elif func_name in _SUBPROCESS_EXEC_FUNCS:
                exe_node = _call_arg(node, -1, "executable")
                exe_val = _eval_expr(exe_node, local_env, cls_vals, self_cls) if exe_node is not None else None
                if isinstance(exe_val, str) and "__DYN__" not in exe_val:
                    if os.path.basename(exe_val) in _NODE_SHELL_BINS:
                        direct_tags.add(btag)
                elif exe_node is not None:
                    dyn_exec_tags.add(btag)
                arg0 = _call_arg(node, 0, "args", "cmd", "command")
                if arg0 is not None:
                    val = _eval_expr(arg0, local_env, cls_vals, self_cls)
                    if isinstance(val, (list, tuple)) and val:
                        argv = [str(x) for x in val]
                        if _argv_invokes_node_or_npm(argv):
                            direct_tags.add(btag)
                        if isinstance(exe_val, str) and _argv_invokes_node_or_npm([exe_val, *argv[1:]]):
                            direct_tags.add(btag)
                        if any(x == "__DYN__" for x in argv):
                            dyn_exec_tags.add(btag)
                    elif isinstance(val, str):
                        if _script_invokes_node_or_npm(val):
                            direct_tags.add(btag)
                        if "__DYN__" in val:
                            dyn_exec_tags.add(btag)
                    else:
                        dyn_exec_tags.add(btag)
            elif func_name in (_OS_EXEC_L | _OS_SPAWN_L):
                path_pos = 1 if func_name in _OS_SPAWN_L else 0
                raw_args = node.args[path_pos:]
                if func_name.endswith("e") and len(raw_args) >= 2:
                    raw_args = raw_args[:-1]  # trailing env mapping
                if raw_args:
                    evals = [_eval_expr(a, local_env, cls_vals, self_cls) for a in raw_args]
                    path_val = evals[0]
                    argv_vals = [x if isinstance(x, str) else "__DYN__" for x in evals[1:]]
                    if isinstance(path_val, str) and "__DYN__" not in path_val:
                        if os.path.basename(path_val) in _NODE_SHELL_BINS:
                            direct_tags.add(btag)
                        elif _argv_invokes_node_or_npm([path_val, *argv_vals[1:]]):
                            direct_tags.add(btag)
                    else:
                        dyn_exec_tags.add(btag)
                    if argv_vals and _argv_invokes_node_or_npm(argv_vals):
                        direct_tags.add(btag)
                    if any(x == "__DYN__" for x in argv_vals):
                        dyn_exec_tags.add(btag)
            elif func_name in (_OS_EXEC_V | _OS_SPAWN_V):
                path_pos = 1 if func_name in _OS_SPAWN_V else 0
                path_node = _call_arg(node, path_pos, "path", "file")
                argv_node = _call_arg(node, path_pos + 1, "args", "argv")
                path_val = _eval_expr(path_node, local_env, cls_vals, self_cls)
                argv_val = _eval_expr(argv_node, local_env, cls_vals, self_cls)
                argv_list = [str(x) for x in argv_val] if isinstance(argv_val, (list, tuple)) else []
                if isinstance(path_val, str) and "__DYN__" not in path_val:
                    if os.path.basename(path_val) in _NODE_SHELL_BINS:
                        direct_tags.add(btag)
                    elif argv_list and _argv_invokes_node_or_npm([path_val, *argv_list[1:]]):
                        direct_tags.add(btag)
                elif path_node is not None:
                    dyn_exec_tags.add(btag)
                if argv_list:
                    if _argv_invokes_node_or_npm(argv_list):
                        direct_tags.add(btag)
                    if any(x == "__DYN__" for x in argv_list):
                        dyn_exec_tags.add(btag)
                elif argv_node is not None:
                    dyn_exec_tags.add(btag)

    if dyn_which_tags and has_node_bin_const:
        direct_tags |= dyn_which_tags
    if dyn_exec_tags and (has_node_bin_const or has_node_shell_const):
        direct_tags |= dyn_exec_tags
    return direct_tags


def _module_scope_asts(tree: ast.Module) -> dict[str, ast.AST]:
    """Map top-level def/class names (plus '<module>' excluding `__main__` guard) to their AST nodes."""
    scopes: dict[str, ast.AST] = {}
    mod_nodes = []
    for stmt in tree.body:
        if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            scopes[stmt.name] = stmt
        elif not _is_main_guard(stmt):
            mod_nodes.append(stmt)
    if mod_nodes:
        scopes["<module>"] = ast.Module(body=mod_nodes, type_ignores=[])
    return scopes


def _propagate_intrafile_scopes(scope_asts: dict[str, ast.AST], scope_reqs: dict[str, set[str]],
                                stdlib_aliases: dict[str, str]) -> bool:
    """Propagate intra-file helper references (including indirect callable refs) to fixed point.
    Returns True if `scope_reqs` changed."""
    changed_any = False
    changed = True
    while changed:
        changed = False
        active = {k: set(v) for k, v in scope_reqs.items() if v and k != "<module>"}
        if not active:
            break
        for sname, sast in scope_asts.items():
            for target_sym, t_reqs in active.items():
                if target_sym == sname:
                    continue
                if t_reqs <= scope_reqs.get(sname, set()):
                    continue
                if _scope_has_unmocked_ref(sast, stdlib_aliases, {}, {target_sym}, t_reqs):
                    scope_reqs.setdefault(sname, set()).update(t_reqs)
                    changed = True
                    changed_any = True
    return changed_any


def _module_node_scopes(tree: ast.Module) -> dict[str, set[str]]:
    """Return `{scope_name: required_boundary_tags}` for top-level functions/classes (or '<module>')
    that directly or transitively (via intra-file helpers) require Node/npm/npx."""
    docs = _docstrings_in(tree)
    stdlib_aliases = _stdlib_import_aliases(tree)
    mod_vals, cls_vals, node_const_names, node_cls_attrs = _extract_module_constants(tree)
    scope_asts = _module_scope_asts(tree)

    scope_reqs: dict[str, set[str]] = {}
    for name, sast in scope_asts.items():
        self_cls = name if isinstance(sast, ast.ClassDef) else None
        tags = _scope_node_boundaries(
            sast, docs, stdlib_aliases, mod_vals, cls_vals, node_const_names, node_cls_attrs, self_cls=self_cls
        )
        if tags:
            scope_reqs[name] = tags

    if scope_reqs:
        _propagate_intrafile_scopes(scope_asts, scope_reqs, stdlib_aliases)
    return scope_reqs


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


def _ast_local_imports(tree_root: Path, path: Path, ast_node: ast.AST) -> list[tuple[Path, str | None, str]]:
    """Return [(target_py_path, imported_symbol_or_None_for_module, local_binding_name)] for local repo imports."""
    rel = path.relative_to(tree_root)
    pkg_parts = list(rel.parts[:-1])
    out = []
    for node in ast.walk(ast_node):
        if isinstance(node, ast.Import):
            for alias in node.names:
                target = _resolve_repo_module(tree_root, alias.name)
                if target is not None:
                    # Keep the full dotted name when unaliased (`import tools.m` -> binding `"tools.m"`).
                    out.append((target, None, alias.asname or alias.name))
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


def _with_item_patches(item: ast.withitem, stdlib_aliases: dict[str, str]) -> set[str]:
    """Identify the EXACT external boundary callable(s) (e.g. `shutil.which`, `subprocess.run`,
    `subprocess.Popen`, `os.execvp`) mocked by a `with patch...` context item."""
    expr = item.context_expr
    if not isinstance(expr, ast.Call):
        return set()
    func = expr.func
    name = func.attr if isinstance(func, ast.Attribute) else (func.id if isinstance(func, ast.Name) else "")
    if name == "object" and len(expr.args) >= 2:
        obj_name = _dotted_name(expr.args[0])
        attr = expr.args[1]
        if obj_name and isinstance(attr, ast.Constant) and isinstance(attr.value, str):
            canon = stdlib_aliases.get(obj_name, obj_name)
            attr_s = attr.value
            if (canon == "shutil" or obj_name.endswith(".shutil")) and attr_s == "which":
                return {"shutil.which"}
            if (canon == "subprocess" or obj_name.endswith(".subprocess")) and attr_s in (
                _SUBPROCESS_EXEC_FUNCS | _SUBPROCESS_SHELL_FUNCS
            ):
                return {f"subprocess.{attr_s}"}
            if (canon == "os" or obj_name.endswith(".os")) and attr_s in _OS_ALL_EXEC:
                return {f"os.{attr_s}"}
            if (canon == "asyncio" or obj_name.endswith(".asyncio")) and attr_s in (
                "create_subprocess_exec", "create_subprocess_shell"
            ):
                return {f"asyncio.{attr_s}"}
    elif name == "patch" and expr.args:
        target = expr.args[0]
        if isinstance(target, ast.Constant) and isinstance(target.value, str):
            t = target.value
            if t == "shutil.which" or t.endswith(".shutil.which"):
                return {"shutil.which"}
            for m in (_SUBPROCESS_EXEC_FUNCS | _SUBPROCESS_SHELL_FUNCS):
                if t == f"subprocess.{m}" or t.endswith(f".subprocess.{m}"):
                    return {f"subprocess.{m}"}
            for m in _OS_ALL_EXEC:
                if t == f"os.{m}" or t.endswith(f".os.{m}"):
                    return {f"os.{m}"}
            for m in ("create_subprocess_exec", "create_subprocess_shell"):
                if t == f"asyncio.{m}" or t.endswith(f".asyncio.{m}"):
                    return {f"asyncio.{m}"}
    return set()


def _scope_has_unmocked_ref(
    scope_ast: ast.AST,
    stdlib_aliases: dict[str, str],
    mod_targets: dict[str, set[str]],
    direct_names: set[str],
    required_tags: set[str],
) -> bool:
    """True if `scope_ast` references ANY symbol in `mod_targets` (`alias.sym`, including dotted
    `tools.m.sym`, local module aliases `r = m; r.sym`, and `getattr(alias, 'sym')`) or `direct_names`
    (`sym`, including values captured into locals inside a `with` and used outside) in Load context —
    whether called directly or passed indirectly (`assertRaises`, `partial`, assignment, arg) —
    outside a `with` stack that mocks EVERY exact boundary in `required_tags`."""
    found_unmocked = False
    eff_mod_targets: dict[str, set[str]] = {k: set(v) for k, v in mod_targets.items()}
    eff_direct: set[str] = set(direct_names)

    def _expr_is_target(expr: ast.AST) -> bool:
        if isinstance(expr, ast.Name) and expr.id in eff_direct:
            return True
        if isinstance(expr, ast.Attribute):
            owner = _dotted_name(expr.value)
            if owner and owner in eff_mod_targets and expr.attr in eff_mod_targets[owner]:
                return True
        return False

    def visit(node: ast.AST, mocked: set[str]):
        nonlocal found_unmocked
        if found_unmocked:
            return
        if isinstance(node, ast.Assign):
            rhs_owner = _dotted_name(node.value)
            if rhs_owner and rhs_owner in eff_mod_targets:
                for tgt in node.targets:
                    if isinstance(tgt, ast.Name):
                        eff_mod_targets.setdefault(tgt.id, set()).update(eff_mod_targets[rhs_owner])
            elif _expr_is_target(node.value):
                for tgt in node.targets:
                    if isinstance(tgt, ast.Name):
                        eff_direct.add(tgt.id)
        if isinstance(node, ast.With):
            added = set()
            for item in node.items:
                added |= _with_item_patches(item, stdlib_aliases)
            for item in node.items:
                visit(item.context_expr, mocked)
            for child in node.body:
                visit(child, mocked | added)
            return
        if isinstance(node, ast.Attribute) and isinstance(node.ctx, ast.Load):
            owner = _dotted_name(node.value)
            if owner and owner in eff_mod_targets and node.attr in eff_mod_targets[owner]:
                if not (required_tags <= mocked):
                    found_unmocked = True
                return
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if node.id in eff_direct:
                if not (required_tags <= mocked):
                    found_unmocked = True
                return
        if isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id == "getattr" and len(node.args) >= 2:
                owner = _dotted_name(node.args[0])
                attr = node.args[1]
                if owner and owner in eff_mod_targets:
                    if isinstance(attr, ast.Constant) and isinstance(attr.value, str):
                        if attr.value in eff_mod_targets[owner] and not (required_tags <= mocked):
                            found_unmocked = True
                            return
                    elif not (required_tags <= mocked):
                        found_unmocked = True
                        return
        for child in ast.iter_child_nodes(node):
            visit(child, mocked)

    visit(scope_ast, set())
    return found_unmocked


def _text_may_use_node(text: str) -> bool:
    return bool(_NODE_TEXT_RE.search(text))


@functools.lru_cache(maxsize=8)
def _scan_test_graph(tree_root: Path = ROOT) -> tuple[list[str], set[str], set[str]]:
    """-> (discovered test modules, db-reaching node-requiring test stems, node-requiring test stems).
    Unified module graph across ALL `.py` files under `packages/` (including `packages/spine/tests/`),
    `tools/`, `evals/`, and `road/` with exact boundary-callable mock verification."""
    road_suite = _load_road_suite()
    discovered = road_suite.discover(str(tree_root))
    folder = tree_root / road_suite.TESTS
    stems = {p.stem for p in folder.glob("*.py")}
    test_paths = {s: folder / f"{s}.py" for s in stems}

    text_cache: dict[Path, str] = {}
    ast_cache: dict[Path, ast.Module] = {}
    scope_asts_cache: dict[Path, dict[str, ast.AST]] = {}
    stdlib_aliases_cache: dict[Path, dict[str, str]] = {}
    mod_imports_cache: dict[Path, list[tuple[Path, str | None, str]]] = {}

    def get_text(path: Path) -> str:
        if path not in text_cache:
            text_cache[path] = path.read_text(encoding="utf-8")
        return text_cache[path]

    def get_ast(path: Path) -> ast.Module:
        if path not in ast_cache:
            ast_cache[path] = ast.parse(get_text(path), filename=str(path))
        return ast_cache[path]

    def get_scope_asts(path: Path) -> dict[str, ast.AST]:
        if path not in scope_asts_cache:
            scope_asts_cache[path] = _module_scope_asts(get_ast(path))
        return scope_asts_cache[path]

    def get_stdlib_aliases(path: Path) -> dict[str, str]:
        if path not in stdlib_aliases_cache:
            stdlib_aliases_cache[path] = _stdlib_import_aliases(get_ast(path))
        return stdlib_aliases_cache[path]

    def get_module_level_imports(path: Path) -> list[tuple[Path, str | None, str]]:
        if path not in mod_imports_cache:
            mod_ast = get_scope_asts(path).get("<module>")
            mod_imports_cache[path] = _ast_local_imports(tree_root, path, mod_ast) if mod_ast is not None else []
        return mod_imports_cache[path]

    # Collect EVERY Python file under packages/, tools/, evals/, road/ (INCLUDING packages/spine/tests/).
    all_paths: list[Path] = []
    for top in _LOCAL_TOP_PKGS:
        top_dir = tree_root / top
        if not top_dir.is_dir():
            continue
        for p in top_dir.rglob("*.py"):
            if "__pycache__" in p.parts:
                continue
            all_paths.append(p)

    # 1. Direct Node boundaries and exported Node-bearing constants across all files.
    scope_reqs: dict[Path, dict[str, set[str]]] = {}
    exported_node_consts: dict[Path, set[str]] = {}
    for p in all_paths:
        if _text_may_use_node(get_text(p)):
            tree = get_ast(p)
            reqs = _module_node_scopes(tree)
            if reqs:
                scope_reqs[p] = reqs
            _, _, nconsts, _ = _extract_module_constants(tree)
            if nconsts:
                exported_node_consts[p] = nconsts

    # 1b. Cross-file imported Node constants (e.g. `from tools.consts import BUILD_CMD; subprocess.run(BUILD_CMD)`).
    if exported_node_consts:
        const_needles = {p.parent.name if p.name == "__init__.py" else p.stem for p in exported_node_consts}
        const_init_dirs = [p.parent for p in exported_node_consts if p.name == "__init__.py"]
        for p in all_paths:
            txt = get_text(p)
            rel_hit = bool(const_init_dirs and "from ." in txt and any(p.is_relative_to(d) for d in const_init_dirs))
            if not rel_hit and not any(n in txt for n in const_needles):
                continue
            tree = get_ast(p)
            s_asts = get_scope_asts(p)
            mod_imps = get_module_level_imports(p)
            std_aliases = get_stdlib_aliases(p)
            docs = _docstrings_in(tree)
            mod_vals, cls_vals, local_nconsts, local_cls_attrs = _extract_module_constants(tree)
            for sname, sast in s_asts.items():
                imps = mod_imps if sname == "<module>" else (mod_imps + _ast_local_imports(tree_root, p, sast))
                extra_names: set[str] = set()
                extra_attrs: set[tuple[str, str]] = set()
                for target, sym, binding in imps:
                    t_consts = exported_node_consts.get(target)
                    if not t_consts:
                        continue
                    if sym is not None:
                        if sym in t_consts:
                            extra_names.add(binding)
                    elif binding == "*":
                        extra_names |= t_consts
                    else:
                        for cname in t_consts:
                            extra_attrs.add((binding, cname))
                if extra_names or extra_attrs:
                    self_cls = sname if isinstance(sast, ast.ClassDef) else None
                    tags = _scope_node_boundaries(
                        sast, docs, std_aliases, mod_vals, cls_vals,
                        local_nconsts | extra_names, local_cls_attrs | extra_attrs, self_cls=self_cls,
                    )
                    if tags:
                        scope_reqs.setdefault(p, {}).setdefault(sname, set()).update(tags)
            if p in scope_reqs:
                _propagate_intrafile_scopes(s_asts, scope_reqs[p], std_aliases)

    # 2. Unified reverse-frontier fixed-point across all files (including packages/spine/tests/ helpers).
    frontier: set[Path] = set(scope_reqs)
    while frontier:
        frontier_needles = {p.parent.name if p.name == "__init__.py" else p.stem for p in frontier}
        frontier_init_dirs = [p.parent for p in frontier if p.name == "__init__.py"]
        next_frontier: set[Path] = set()
        for p in all_paths:
            txt = get_text(p)
            rel_init_hit = bool(
                frontier_init_dirs and "from ." in txt and any(p.is_relative_to(d) for d in frontier_init_dirs)
            )
            if not rel_init_hit and not any(n in txt for n in frontier_needles):
                continue
            s_asts = get_scope_asts(p)
            mod_imps = get_module_level_imports(p)
            std_aliases = get_stdlib_aliases(p)
            p_reqs = scope_reqs.setdefault(p, {})
            p_changed = False
            for sname, sast in s_asts.items():
                imps = mod_imps if sname == "<module>" else (mod_imps + _ast_local_imports(tree_root, p, sast))
                if not imps:
                    continue
                for target, sym, binding in imps:
                    t_scopes = scope_reqs.get(target)
                    if not t_scopes:
                        continue
                    cur_tags = p_reqs.get(sname, set())
                    if "<module>" in t_scopes and not (t_scopes["<module>"] <= cur_tags):
                        p_reqs.setdefault(sname, set()).update(t_scopes["<module>"])
                        cur_tags = p_reqs[sname]
                        p_changed = True
                    if sym is not None:
                        t_reqs = t_scopes.get(sym)
                        if t_reqs and not (t_reqs <= cur_tags):
                            if _scope_has_unmocked_ref(sast, std_aliases, {}, {binding}, t_reqs):
                                p_reqs.setdefault(sname, set()).update(t_reqs)
                                p_changed = True
                    elif binding == "*":
                        for t_sym, t_reqs in t_scopes.items():
                            if t_sym == "<module>" or t_reqs <= p_reqs.get(sname, set()):
                                continue
                            if _scope_has_unmocked_ref(sast, std_aliases, {}, {t_sym}, t_reqs):
                                p_reqs.setdefault(sname, set()).update(t_reqs)
                                p_changed = True
                    else:
                        for t_sym, t_reqs in t_scopes.items():
                            if t_sym == "<module>" or t_reqs <= p_reqs.get(sname, set()):
                                continue
                            if _scope_has_unmocked_ref(sast, std_aliases, {binding: {t_sym}}, set(), t_reqs):
                                p_reqs.setdefault(sname, set()).update(t_reqs)
                                p_changed = True
            if p_reqs and _propagate_intrafile_scopes(s_asts, p_reqs, std_aliases):
                p_changed = True
            if not p_reqs:
                scope_reqs.pop(p, None)
            elif p_changed:
                next_frontier.add(p)
        frontier = next_frontier

    node_stems = {stem for stem, p in test_paths.items() if scope_reqs.get(p)}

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


class _ShellWord:
    __slots__ = ("raw", "value", "quoted", "has_unquoted_dollar", "proc_subs")

    def __init__(self, raw: str, value: str, quoted: bool = False,
                 has_unquoted_dollar: bool = False, proc_subs: list[str] | None = None):
        self.raw = raw
        self.value = value
        self.quoted = quoted
        self.has_unquoted_dollar = has_unquoted_dollar
        self.proc_subs = list(proc_subs) if proc_subs else []


class _ShellCmd:
    __slots__ = ("words", "redirs", "heredocs", "subs")

    def __init__(self):
        self.words: list[_ShellWord] = []
        self.redirs: list[tuple[str, _ShellWord]] = []
        self.heredocs: list[tuple[bool, str]] = []
        self.subs: list[str] = []


def _decode_ansi_c(text: str) -> str:
    """Decode bash `$'...'` ANSI-C escape sequences."""
    out = []
    simple = {"a": "\a", "b": "\b", "e": "\x1b", "E": "\x1b", "f": "\f", "n": "\n",
              "r": "\r", "t": "\t", "v": "\v", "\\": "\\", "'": "'", '"': '"', "?": "?"}
    i, n = 0, len(text)
    while i < n:
        if text[i] == "\\" and i + 1 < n:
            nxt = text[i + 1]
            if nxt in simple:
                out.append(simple[nxt])
                i += 2
                continue
            if nxt == "x":
                m = re.match(r"[0-9A-Fa-f]{1,2}", text[i + 2:])
                if m:
                    out.append(chr(int(m.group(0), 16)))
                    i += 2 + len(m.group(0))
                    continue
            if nxt in ("u", "U"):
                width = 4 if nxt == "u" else 8
                m = re.match(rf"[0-9A-Fa-f]{{1,{width}}}", text[i + 2:])
                if m:
                    try:
                        out.append(chr(int(m.group(0), 16)))
                    except ValueError:
                        pass
                    i += 2 + len(m.group(0))
                    continue
            if nxt in "01234567":
                m = re.match(r"[0-7]{1,3}", text[i + 1:])
                if m:
                    out.append(chr(int(m.group(0), 8) & 0xFF))
                    i += 1 + len(m.group(0))
                    continue
        out.append(text[i])
        i += 1
    return "".join(out)


def _scan_dollar_paren(s: str, start: int) -> tuple[str, int]:
    i, depth, in_sq, in_dq, word_start = start, 1, False, False, True
    while i < len(s):
        ch = s[i]
        if in_sq:
            if ch == "'":
                in_sq = False
            i += 1
            continue
        if in_dq:
            if ch == "\\" and i + 1 < len(s):
                i += 2
                continue
            if ch == '"':
                in_dq = False
                i += 1
                continue
            if ch == "$" and i + 1 < len(s) and s[i + 1] == "(":
                _, i = _scan_dollar_paren(s, i + 2)
                continue
            if ch == "`":
                _, i = _scan_backtick(s, i + 1, True)
                continue
            i += 1
            continue
        if ch == "\\" and i + 1 < len(s):
            i += 2
            word_start = False
            continue
        if ch == "#" and word_start:
            while i < len(s) and s[i] != "\n":
                i += 1
            word_start = True
            continue
        if ch == "'":
            in_sq, word_start = True, False
            i += 1
            continue
        if ch == '"':
            in_dq, word_start = True, False
            i += 1
            continue
        if ch == "`":
            _, i = _scan_backtick(s, i + 1, False)
            word_start = False
            continue
        if ch == "(":
            depth += 1
            word_start = True
            i += 1
            continue
        if ch == ")":
            depth -= 1
            if depth == 0:
                return s[start:i], i + 1
            word_start = True
            i += 1
            continue
        word_start = ch in " \t\r\n;&|<>"
        i += 1
    return s[start:i], i


def _scan_backtick(s: str, start: int, in_dq: bool) -> tuple[str, int]:
    out, i = [], start
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s):
            nxt = s[i + 1]
            if nxt == "\n":
                i += 2
                continue
            if nxt in ("\\", "`", "$") or (in_dq and nxt == '"'):
                out.append(nxt)
                i += 2
                continue
            out.append("\\")
            out.append(nxt)
            i += 2
            continue
        if ch == "`":
            return "".join(out), i + 1
        out.append(ch)
        i += 1
    return "".join(out), i


def _extract_heredoc_subs(text: str) -> list[str]:
    subs, i, n = [], 0, len(text)
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:
            i += 2
            continue
        if ch == "$" and i + 1 < n and text[i + 1] == "(":
            inner, i = _scan_dollar_paren(text, i + 2)
            subs.append(inner)
            continue
        if ch == "`":
            inner, i = _scan_backtick(text, i + 1, False)
            subs.append(inner)
            continue
        i += 1
    return subs


def _parse_shell_pipelines(script: str) -> list[list[_ShellCmd]]:
    """Parse a POSIX/bash script into pipelines of `_ShellCmd` objects, handling single/double/`$'...'`
    quoting, `\\\n` continuations, word-start-only `#` comments, redirections, here-strings, heredocs,
    command substitutions `$(...)` / `` `...` ``, and process substitutions `<(...)` / `>(...)`."""
    pipelines: list[list[_ShellCmd]] = []
    cur_pipeline: list[_ShellCmd] = []
    cur_cmd = _ShellCmd()
    raw_buf: list[str] = []
    val_buf: list[str] = []
    word_started = False
    word_quoted = False
    word_dollar = False
    word_proc_subs: list[str] = []
    expect_redir: str | None = None
    pending_heredocs: list[tuple[bool, bool, str, _ShellCmd]] = []

    def flush_word():
        nonlocal word_started, word_quoted, word_dollar, expect_redir
        if not word_started:
            return
        w = _ShellWord("".join(raw_buf), "".join(val_buf), word_quoted, word_dollar, word_proc_subs)
        raw_buf.clear()
        val_buf.clear()
        word_proc_subs.clear()
        word_started = False
        word_quoted = False
        word_dollar = False
        if expect_redir is not None:
            op, expect_redir = expect_redir, None
            cur_cmd.redirs.append((op, w))
            if op.endswith("<<") or op.endswith("<<-"):
                pending_heredocs.append((op.endswith("<<-"), w.quoted, w.value, cur_cmd))
        else:
            cur_cmd.words.append(w)

    def finish_cmd(is_pipe: bool):
        nonlocal cur_cmd, cur_pipeline, expect_redir
        flush_word()
        if expect_redir is not None:
            cur_cmd.redirs.append((expect_redir, _ShellWord("", "")))
            expect_redir = None
        if cur_cmd.words or cur_cmd.redirs or cur_cmd.heredocs or cur_cmd.subs:
            cur_pipeline.append(cur_cmd)
            cur_cmd = _ShellCmd()
        if not is_pipe and cur_pipeline:
            pipelines.append(cur_pipeline)
            cur_pipeline = []

    i, n = 0, len(script)
    while i < n:
        ch = script[i]
        if ch == "\\" and i + 1 < n and script[i + 1] == "\n":
            i += 2
            continue
        if ch in " \t\r":
            flush_word()
            i += 1
            continue
        if ch == "#" and not word_started:
            while i < n and script[i] != "\n":
                i += 1
            continue
        if ch == "\n":
            finish_cmd(is_pipe=False)
            i += 1
            while pending_heredocs:
                strip_tabs, is_quoted, delim, target_cmd = pending_heredocs.pop(0)
                body = []
                while i < n:
                    nl = script.find("\n", i)
                    line = script[i:] if nl < 0 else script[i:nl]
                    i = n if nl < 0 else nl + 1
                    cmp_line = line.rstrip("\r")
                    if strip_tabs:
                        cmp_line = cmp_line.lstrip("\t")
                    if cmp_line == delim:
                        break
                    body.append(cmp_line)
                body_text = "\n".join(body)
                target_cmd.heredocs.append((is_quoted, body_text))
                if not is_quoted:
                    target_cmd.subs.extend(_extract_heredoc_subs(body_text))
            continue
        if ch in "<>" and i + 1 < n and script[i + 1] == "(":
            inner, end_i = _scan_dollar_paren(script, i + 2)
            cur_cmd.subs.append(inner)
            word_started = True
            raw_buf.append(script[i:end_i])
            val_buf.append(script[i:end_i])
            word_proc_subs.append(inner)
            i = end_i
            continue
        if ch == "&" and i + 1 < n and script[i + 1] == ">":
            flush_word()
            op = "&>>" if i + 2 < n and script[i + 2] == ">" else "&>"
            expect_redir = op
            i += len(op)
            continue
        if ch in "<>":
            raw_so_far = "".join(raw_buf)
            if word_started and not word_quoted and (
                raw_so_far.isdigit() or re.fullmatch(r"\{[A-Za-z_][A-Za-z0-9_]*\}", raw_so_far)
            ):
                prefix = raw_so_far
                raw_buf.clear()
                val_buf.clear()
                word_proc_subs.clear()
                word_started = False
                word_quoted = False
                word_dollar = False
            else:
                flush_word()
                prefix = ""
            for op in ("<<-", "<<<", "<<", ">>", ">|", "<>", "<&", ">&", "<", ">"):
                if script.startswith(op, i):
                    expect_redir = prefix + op
                    i += len(op)
                    break
            continue
        if ch in ";&|()":
            matched = ch
            for op in (";;&", ";;", ";&", "&&", "||", "|&", ";", "&", "|", "(", ")"):
                if script.startswith(op, i):
                    matched = op
                    break
            finish_cmd(is_pipe=(matched in ("|", "|&")))
            i += len(matched)
            continue
        if ch == "$" and i + 1 < n and script[i + 1] == "'":
            word_started, word_quoted = True, True
            start_i = i
            i += 2
            inner_chars = []
            while i < n:
                if script[i] == "\\" and i + 1 < n:
                    inner_chars.append(script[i:i + 2])
                    i += 2
                    continue
                if script[i] == "'":
                    i += 1
                    break
                inner_chars.append(script[i])
                i += 1
            raw_buf.append(script[start_i:i])
            val_buf.append(_decode_ansi_c("".join(inner_chars)))
            continue
        if ch == "$" and i + 1 < n and script[i + 1] == '"':
            i += 1  # $"..." behaves like "..."
            continue
        if ch == "'":
            word_started, word_quoted = True, True
            raw_buf.append("'")
            i += 1
            while i < n and script[i] != "'":
                raw_buf.append(script[i])
                val_buf.append(script[i])
                i += 1
            if i < n:
                raw_buf.append("'")
                i += 1
            continue
        if ch == '"':
            word_started, word_quoted = True, True
            raw_buf.append('"')
            i += 1
            while i < n and script[i] != '"':
                c = script[i]
                if c == "\\" and i + 1 < n:
                    nxt = script[i + 1]
                    if nxt == "\n":
                        i += 2
                        continue
                    raw_buf.append(script[i:i + 2])
                    val_buf.append(nxt if nxt in ('\\', '"', '$', '`') else script[i:i + 2])
                    i += 2
                    continue
                if c == "$" and i + 1 < n and script[i + 1] == "(":
                    inner, end_i = _scan_dollar_paren(script, i + 2)
                    cur_cmd.subs.append(inner)
                    raw_buf.append(script[i:end_i])
                    val_buf.append(script[i:end_i])
                    i = end_i
                    continue
                if c == "`":
                    inner, end_i = _scan_backtick(script, i + 1, True)
                    cur_cmd.subs.append(inner)
                    raw_buf.append(script[i:end_i])
                    val_buf.append(script[i:end_i])
                    i = end_i
                    continue
                if c == "$":
                    word_dollar = True
                raw_buf.append(c)
                val_buf.append(c)
                i += 1
            if i < n:
                raw_buf.append('"')
                i += 1
            continue
        if ch == "$" and i + 1 < n and script[i + 1] == "(":
            inner, end_i = _scan_dollar_paren(script, i + 2)
            cur_cmd.subs.append(inner)
            word_started = True
            raw_buf.append(script[i:end_i])
            val_buf.append(script[i:end_i])
            i = end_i
            continue
        if ch == "`":
            inner, end_i = _scan_backtick(script, i + 1, False)
            cur_cmd.subs.append(inner)
            word_started = True
            raw_buf.append(script[i:end_i])
            val_buf.append(script[i:end_i])
            i = end_i
            continue
        if ch == "\\" and i + 1 < n:
            word_started, word_quoted = True, True
            raw_buf.append(script[i:i + 2])
            val_buf.append(script[i + 1])
            i += 2
            continue
        word_started = True
        if ch == "$":
            word_dollar = True
        raw_buf.append(ch)
        val_buf.append(ch)
        i += 1
    finish_cmd(is_pipe=False)
    return pipelines


def _suite_run_index(words: list[str]) -> int | None:
    i = 0
    while i < len(words) and (
        words[i] in _SHELL_LEAD_KEYWORDS or words[i] == "env" or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[i])
    ):
        i += 1
    if i < len(words) and os.path.basename(words[i]).startswith("python"):
        i += 1
        while i < len(words) and words[i].startswith("-") and words[i] != "--":
            i += 1
    if i + 1 < len(words) and words[i] == "road/suite.py" and words[i + 1] == "run":
        return i + 1
    return None


def _suite_runs_database_only(suite_block: str) -> bool:
    """Whether `suite` invokes `road/suite.py run` with `--database-only` (parsed as YAML + POSIX shell;
    rejects redirections, heredocs, command/process substitutions, `--` end-of-options, and option-value spoofs)."""
    run_cmds: list[tuple[_ShellCmd, int]] = []
    for step in _parse_job_steps(suite_block):
        script = step.get("run")
        if not isinstance(script, str) or not script:
            continue
        for pipeline in _parse_shell_pipelines(script):
            for cmd in pipeline:
                run_idx = _suite_run_index([w.value for w in cmd.words])
                if run_idx is not None:
                    run_cmds.append((cmd, run_idx))
    if len(run_cmds) != 1:
        raise AssertionError(f"suite must have exactly one `road/suite.py run` command, found {len(run_cmds)}")
    cmd, run_idx = run_cmds[0]
    if cmd.redirs or cmd.heredocs or cmd.subs:
        return False
    if any("`" in w.raw or "$(" in w.raw for w in cmd.words):
        return False
    words = [w.value for w in cmd.words]
    arg_idx = run_idx + 1
    has_db_only = False
    while arg_idx < len(words):
        w = words[arg_idx]
        if w == "--":
            break
        if w in ("--tree", "--job", "--workers"):
            arg_idx += 2
            continue
        if w == "--database-only":
            has_db_only = True
        arg_idx += 1
    return has_db_only


def _split_env_split_string(text: str) -> list[str]:
    """Split a GNU `env -S` string into argv tokens."""
    try:
        return shlex.split(text, comments=False, posix=True)
    except ValueError:
        return text.split()


def _sh_c_command_string(args: list[str]) -> str | None:
    """Given argv after `sh`/`bash`/`dash`/`zsh`, return the `-c` command string if `-c` is active."""
    saw_c = False
    j = 0
    while j < len(args):
        arg = args[j]
        if arg in ("--", "-"):
            j += 1
            break
        if arg in ("-o", "+o", "--rcfile", "--init-file") and j + 1 < len(args):
            j += 2
            continue
        if arg.startswith("--"):
            j += 1
            continue
        if len(arg) >= 2 and arg[0] in ("-", "+"):
            flags = arg[1:]
            if arg[0] == "-" and "c" in flags:
                saw_c = True
            if flags.endswith("o") and j + 1 < len(args):
                j += 2
                continue
            j += 1
            continue
        break
    if saw_c and j < len(args):
        return args[j]
    return None


def _argv_invokes_node_or_npm(
    argv: list[str],
    *,
    shell_words: list[_ShellWord] | None = None,
    redirs: list[tuple[str, _ShellWord]] | None = None,
    heredocs: list[tuple[bool, str]] | None = None,
    upstream: _ShellCmd | None = None,
    depth: int = 0,
) -> bool:
    """True when an argv (from Python exec/subprocess or a parsed POSIX shell command) invokes Node/npm/npx/yarn/pnpm/corepack."""
    if depth > 10:
        return True  # fail closed on pathological wrapper nesting
    words = list(argv)
    swords = list(shell_words) if shell_words is not None else None
    i = 0
    while i < len(words):
        tok = words[i]
        base = os.path.basename(tok)
        if tok in _SHELL_LEAD_KEYWORDS or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", tok):
            i += 1
            continue
        if tok == "function":
            i += 2  # skip `function <name>`
            continue
        if base in _NODE_SHELL_BINS:
            return True
        if base == "eval":
            j = i + 1
            if j < len(words) and words[j] == "--":
                j += 1
            if swords is not None and any(w.has_unquoted_dollar for w in swords[j:]):
                return True  # dynamic/unresolvable eval -> fail closed
            joined = " ".join(words[j:])
            if joined and _script_invokes_node_or_npm(joined, depth=depth + 1):
                return True
            return False
        if base in (".", "source"):
            j = i + 1
            if j < len(words) and words[j] == "--":
                j += 1
            if swords is not None:
                for sw in swords[j:]:
                    for inner in sw.proc_subs:
                        if _script_invokes_node_or_npm(inner, depth=depth + 1):
                            return True
                        for sub_pipe in _parse_shell_pipelines(inner):
                            for sub_cmd in sub_pipe:
                                if _output_producer_invokes_node(sub_cmd, depth + 1):
                                    return True
            return False
        if base == "env":
            j = i + 1
            split_prefix: list[str] | None = None
            while j < len(words):
                arg = words[j]
                if arg == "--":
                    j += 1
                    break
                if arg == "-":
                    j += 1
                    continue
                if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", arg):
                    j += 1
                    continue
                if arg.startswith("--"):
                    if arg.startswith("--split-string="):
                        payload = arg.split("=", 1)[1]
                        if _script_invokes_node_or_npm(payload, depth=depth + 1):
                            return True
                        split_prefix = _split_env_split_string(payload)
                        j += 1
                        break
                    if arg == "--split-string" and j + 1 < len(words):
                        payload = words[j + 1]
                        if _script_invokes_node_or_npm(payload, depth=depth + 1):
                            return True
                        split_prefix = _split_env_split_string(payload)
                        j += 2
                        break
                    if arg in ("--unset", "--chdir", "--block-signal", "--default-signal", "--ignore-signal") and j + 1 < len(words):
                        j += 2
                        continue
                    j += 1
                    continue
                if arg.startswith("-") and len(arg) > 1:
                    k = 1
                    while k < len(arg):
                        f = arg[k]
                        if f == "S":
                            rest_s = arg[k + 1:]
                            if rest_s:
                                payload = rest_s
                                j += 1
                            elif j + 1 < len(words):
                                payload = words[j + 1]
                                j += 2
                            else:
                                payload = ""
                                j += 1
                            if payload and _script_invokes_node_or_npm(payload, depth=depth + 1):
                                return True
                            split_prefix = _split_env_split_string(payload)
                            break
                        if f in ("u", "C", "P"):
                            if k + 1 < len(arg):
                                j += 1  # attached operand like -uFOO or -Cweb
                            elif j + 1 < len(words):
                                j += 2
                            else:
                                j += 1
                            break
                        k += 1
                    else:
                        j += 1
                        continue
                    if split_prefix is not None:
                        break
                    continue
                break
            if split_prefix is not None:
                return _argv_invokes_node_or_npm(
                    split_prefix + words[j:],
                    redirs=redirs, heredocs=heredocs, upstream=upstream, depth=depth + 1,
                )
            i = j
            continue
        if base in ("exec", "command", "builtin", "time", "nice", "nohup", "timeout", "stdbuf", "setsid", "sudo"):
            j = i + 1
            while j < len(words):
                arg = words[j]
                if arg == "--":
                    j += 1
                    break
                if base == "exec" and arg == "-a" and j + 1 < len(words):
                    j += 2
                    continue
                if base == "nice" and arg in ("-n", "--adjustment") and j + 1 < len(words):
                    j += 2
                    continue
                if base == "timeout" and arg in ("-s", "-k", "--signal", "--kill-after") and j + 1 < len(words):
                    j += 2
                    continue
                if base == "stdbuf" and arg in ("-i", "-o", "-e", "--input", "--output", "--error") and j + 1 < len(words):
                    j += 2
                    continue
                if base == "sudo" and arg in ("-u", "-g", "-C", "-D", "-h", "-p", "-r", "-t", "-T", "-U") and j + 1 < len(words):
                    j += 2
                    continue
                if arg.startswith("-"):
                    j += 1
                    continue
                break
            if base == "timeout" and j < len(words):
                j += 1  # consume duration operand
            i = j
            continue
        if base == "xargs":
            j = i + 1
            while j < len(words):
                arg = words[j]
                if arg == "--":
                    j += 1
                    break
                if arg in ("-n", "-L", "-l", "-P", "-I", "-i", "-d", "-E", "-e", "-s", "-a", "-R") and j + 1 < len(words):
                    j += 2
                    continue
                if arg.startswith("-"):
                    j += 1
                    continue
                break
            if j < len(words):
                i = j
                continue
            return False
        if base in _SH_BINS:
            c_str = _sh_c_command_string(words[i + 1:])
            if c_str is not None:
                if _script_invokes_node_or_npm(c_str, depth=depth + 1):
                    return True
            if swords is not None:
                for sw in swords[i + 1:]:
                    for inner in sw.proc_subs:
                        for sub_pipe in _parse_shell_pipelines(inner):
                            for sub_cmd in sub_pipe:
                                if _output_producer_invokes_node(sub_cmd, depth + 1):
                                    return True
            if redirs:
                for op, target in redirs:
                    if op.endswith("<<<"):
                        if target.has_unquoted_dollar or _script_invokes_node_or_npm(target.value, depth=depth + 1):
                            return True
                    elif op.endswith("<") and target.proc_subs:
                        for inner in target.proc_subs:
                            for sub_pipe in _parse_shell_pipelines(inner):
                                for sub_cmd in sub_pipe:
                                    if _output_producer_invokes_node(sub_cmd, depth + 1):
                                        return True
            if heredocs:
                for _quoted, body in heredocs:
                    if _script_invokes_node_or_npm(body, depth=depth + 1):
                        return True
            if c_str is None and upstream is not None:
                if _output_producer_invokes_node(upstream, depth + 1):
                    return True
            return False
        if base.startswith("python"):
            j = i + 1
            while j < len(words):
                arg = words[j]
                if arg == "-c" and j + 1 < len(words):
                    py_code = words[j + 1]
                    if _text_may_use_node(py_code):
                        try:
                            if _module_node_scopes(ast.parse(py_code)):
                                return True
                        except SyntaxError:
                            pass
                    break
                if arg.startswith("-"):
                    j += 1
                    continue
                break
            return False
        return False
    return False


def _output_producer_invokes_node(cmd: _ShellCmd, depth: int) -> bool:
    """When `cmd` feeds stdin into a shell (`echo "npm ci" | bash`, `cat <<EOF | sh`, `. <(echo "npm ci")`),
    check whether its produced text invokes Node/npm/npx."""
    if not cmd.words:
        return False
    vals = [w.value for w in cmd.words]
    i = 0
    while i < len(vals) and (vals[i] in _SHELL_LEAD_KEYWORDS or re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", vals[i])):
        i += 1
    if i >= len(vals):
        return False
    base = os.path.basename(vals[i])
    if base in ("echo", "printf"):
        for w in cmd.words[i + 1:]:
            if _script_invokes_node_or_npm(w.value, depth=depth + 1):
                return True
        if _script_invokes_node_or_npm(" ".join(vals[i + 1:]), depth=depth + 1):
            return True
    if base == "cat":
        for _quoted, body in cmd.heredocs:
            if _script_invokes_node_or_npm(body, depth=depth + 1):
                return True
        for op, target in cmd.redirs:
            if op.endswith("<<<") and _script_invokes_node_or_npm(target.value, depth=depth + 1):
                return True
    return False


def _expand_shell_vars(text: str, env_vars: dict[str, str]) -> str:
    if not env_vars or "$" not in text:
        return text
    def _sub(m: re.Match) -> str:
        name = m.group(1) or m.group(2)
        return env_vars.get(name, m.group(0))
    return re.sub(r"\$\{([A-Za-z_][A-Za-z0-9_]*)\}|\$([A-Za-z_][A-Za-z0-9_]*)", _sub, text)


def _script_invokes_node_or_npm(script: str, depth: int = 0) -> bool:
    """Parse a shell script and return True if ANY command, assignment RHS substitution, redirection,
    here-string, heredoc, process substitution, pipeline-into-shell, `eval`, `env -S`, shell variable
    command expansion, or wrapper invokes Node/npm/npx/yarn/pnpm/corepack."""
    if depth > 10:
        return True
    env_vars: dict[str, str] = {}
    for pipeline in _parse_shell_pipelines(script):
        for idx, cmd in enumerate(pipeline):
            # 1. Inspect ALL command/process substitutions FIRST (before skipping VAR=... assignments!).
            for sub in cmd.subs:
                if _script_invokes_node_or_npm(sub, depth=depth + 1):
                    return True
            # Track simple shell variable assignments (`CMD=npm`, `BIN="node"`) across commands.
            vals = [w.value for w in cmd.words]
            if vals and all(re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", v) for v in vals):
                for v in vals:
                    k, val = v.split("=", 1)
                    env_vars[k] = _expand_shell_vars(val, env_vars)
            # 2. Expand known shell variables at command position when present (e.g. `CMD=npm; $CMD ci`).
            expanded_vals = [_expand_shell_vars(v, env_vars) if w.has_unquoted_dollar else v
                             for v, w in zip(vals, cmd.words)]
            if expanded_vals != vals and expanded_vals:
                if _script_invokes_node_or_npm(" ".join(expanded_vals), depth=depth + 1):
                    return True
            # 3. Inspect command invocation, wrappers, eval, sh/bash -c / <<< / heredocs / piped stdin.
            upstream = pipeline[idx - 1] if idx > 0 else None
            if _argv_invokes_node_or_npm(
                vals,
                shell_words=cmd.words,
                redirs=cmd.redirs,
                heredocs=cmd.heredocs,
                upstream=upstream,
                depth=depth,
            ):
                return True
    return False


def _suite_runs_node_or_npm(suite_block: str) -> bool:
    for step in _parse_job_steps(suite_block):
        script = step.get("run")
        if not isinstance(script, str) or not script:
            continue
        if _script_invokes_node_or_npm(script):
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

        # Comment-spoofed, redirected, or shell-chained --database-only (or after `--` end-of-options) without Node must FAIL.
        for fake_flag in (
            run_plain.rstrip("\n") + "  # --database-only\n",
            run_plain.rstrip("\n") + " && echo --database-only\n",
            run_plain.rstrip("\n") + "; echo --database-only\n",
            run_plain.rstrip("\n") + " $(echo --database-only)\n",
            run_plain.rstrip("\n") + " -- --database-only\n",
            run_plain.rstrip("\n") + " > --database-only\n",
            run_plain.rstrip("\n") + " >--database-only\n",
            run_plain.rstrip("\n") + " 2> --database-only\n",
            run_plain.rstrip("\n") + " 1> --database-only\n",
            run_plain.rstrip("\n") + " 0< --database-only\n",
            run_plain.rstrip("\n") + " < --database-only\n",
            run_plain.rstrip("\n") + " >> --database-only\n",
            run_plain.rstrip("\n") + " <> --database-only\n",
            run_plain.rstrip("\n") + " << --database-only\n",
            run_plain.rstrip("\n") + " <<- --database-only\n",
            run_plain.rstrip("\n") + " <<< --database-only\n",
            run_plain.rstrip("\n") + " &> --database-only\n",
            run_plain.rstrip("\n") + " &>> --database-only\n",
            run_plain.rstrip("\n") + " >| --database-only\n",
            '        run: |\n          > --database-only python3 road/suite.py run --tree . --job "$GROUP" --workers 2\n',
            '        run: python3 road/suite.py run --tree --database-only --job "$GROUP" --workers 2\n',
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
            '        run: V="$(npm --version)"\n',
            '        run: OUT="$(node -v)" echo ok\n',
            "        run: FOO=# && npm ci\n",
            "        run: echo a# ; npm ci\n",
            '        run: eval "npm ci"\n',
            "        run: eval 'node -v'\n",
            "        run: eval npm ci\n",
            '        run: eval "$DYNAMIC_CMD"\n',
            '        run: bash <<< "npm ci"\n',
            '        run: sh <<< "node -v"\n',
            "        run: |\n          bash <<EOF\n          npm ci\n          EOF\n",
            "        run: |\n          bash <<'EOF'\n          npm ci\n          EOF\n",
            "        run: |\n          bash <<-EOF\n          \tnpm ci\n          \tEOF\n",
            "        run: |\n          cat <<EOF\n          $(npm -v)\n          EOF\n",
            '        run: bash -c -e "npm ci"\n',
            '        run: bash -eu -c "npm ci"\n',
            '        run: sh -e -c "node -v"\n',
            '        run: bash -x -c -- "npm ci"\n',
            '        run: bash -o pipefail -c "npm ci"\n',
            '        run: env -S"npm ci"\n',
            '        run: env -iS "npm ci"\n',
            '        run: env --split-string="npm ci"\n',
            '        run: env -u FOO -S "node -v"\n',
            '        run: env -S"bash -c" "npm ci"\n',
            '        run: echo "npm ci" | bash\n',
            "        run: echo ci | xargs npm\n",
            '        run: builtin eval "npm ci"\n',
            "        run: function f { npm ci; }; f\n",
            '        run: n"p"m ci\n',
            "        run: $'npm' ci\n",
            "        run: exec -a foo npm ci\n",
            "        run: timeout -s KILL 5 npm ci\n",
            "        run: nohup npm ci\n",
            "        run: nice -n 5 npm ci\n",
            "        run: command -p npm ci\n",
            '        run: . <(echo "npm ci")\n',
            '        run: bash <(echo "npm ci")\n',
            '        run: bash < <(echo "npm ci")\n',
            '        run: "CMD=npm; $CMD ci"\n',
            '        run: "python3 -c \\"import subprocess; subprocess.run([\'npm\', \'ci\'])\\""\n',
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

    def test_node_detector_catches_r2_constants_imports_indirect_mocks_os_exec_and_hardened_shell(self):
        """Regression witnesses for Side-Kick R2 Finding 3 (all 14+ non-walled DB test AST bypass shapes)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            tests = root / "packages" / "spine" / "tests"
            tools = root / "tools"
            for d in (tests, tools):
                d.mkdir(parents=True, exist_ok=True)
            for p in (root / "packages", root / "packages" / "spine", tests, tools):
                (p / "__init__.py").write_text("", encoding="utf-8")
            (tests / "db_util.py").write_text("TENANT = '00000000-0000-4000-8000-000000000001'\n", encoding="utf-8")

            # Helper modules covering constants, dotted/star imports, indirect calls, Popen mocks, test helpers, os.exec*.
            (tools / "const_mod.py").write_text(
                "import shutil, subprocess\n"
                "BUILD_CMD = ['node', '-v']\n"
                "BUILD_TUPLE = ('npm', 'ci')\n"
                "WHICH_BIN = 'node'\n"
                "BIN = 'node'\n"
                "SHELL_FSTR = f'{BIN} -v'\n"
                "class Cfg:\n"
                "    CMD = ['node', '-v']\n"
                "    def run_self(self): return subprocess.run(self.CMD)\n"
                "def go_list(): return subprocess.run(BUILD_CMD)\n"
                "def go_tuple(): return subprocess.run(BUILD_TUPLE)\n"
                "def go_which(): return shutil.which(WHICH_BIN)\n"
                "def go_fstr(): return subprocess.run(SHELL_FSTR, shell=True)\n"
                "def go_cls_attr(): return subprocess.run(Cfg.CMD)\n"
                "def safe(): return subprocess.run(['git', 'status'])\n",
                encoding="utf-8",
            )
            (tools / "m.py").write_text(
                "import subprocess\n"
                "def go(): return subprocess.run(['node', '-v'])\n"
                "def go_popen(): return subprocess.Popen(['node', '-v'])\n"
                "def safe(): return 1\n",
                encoding="utf-8",
            )
            (tests / "node_helper.py").write_text(
                "import subprocess\n"
                "def run_node(): return subprocess.run(['node', '-v'])\n"
                "def safe_test_helper(): return 7\n",
                encoding="utf-8",
            )
            (tools / "via_test_helper.py").write_text(
                "from packages.spine.tests import node_helper\n"
                "def invoke(): return node_helper.run_node()\n",
                encoding="utf-8",
            )
            (tools / "exported_consts.py").write_text(
                "BUILD_CMD = ['node', '-v']\n",
                encoding="utf-8",
            )
            (tools / "fn_cmd.py").write_text(
                "import subprocess\n"
                "def get_cmd(): return ['node', '-v']\n"
                "def go(): return subprocess.run(get_cmd())\n",
                encoding="utf-8",
            )

            cases = {
                # 1-5: Module-level & class constants
                "test_db_const_list": "from tools import const_mod\nclass T(unittest.TestCase):\n    def test_x(self): const_mod.go_list()\n",
                "test_db_const_tuple": "from tools import const_mod\nclass T(unittest.TestCase):\n    def test_x(self): const_mod.go_tuple()\n",
                "test_db_const_which": "from tools import const_mod\nclass T(unittest.TestCase):\n    def test_x(self): const_mod.go_which()\n",
                "test_db_const_fstr": "from tools import const_mod\nclass T(unittest.TestCase):\n    def test_x(self): const_mod.go_fstr()\n",
                "test_db_const_cls_attr": "from tools import const_mod\nclass T(unittest.TestCase):\n    def test_x(self): const_mod.go_cls_attr()\n",
                "test_db_const_cls_self": "from tools import const_mod\nclass T(unittest.TestCase):\n    def test_x(self): const_mod.Cfg().run_self()\n",
                "test_db_direct_const": "import subprocess\nBUILD_CMD = ['node', '-v']\nclass T(unittest.TestCase):\n    def test_x(self): subprocess.run(BUILD_CMD)\n",
                # 6: Dotted module import
                "test_db_dotted_import": "import tools.m\nclass T(unittest.TestCase):\n    def test_x(self): tools.m.go()\n",
                # 7: Star import
                "test_db_star_import": "from tools.m import *\nclass T(unittest.TestCase):\n    def test_x(self): go()\n",
                # 8-9: Prefilter newline and backticks in strings
                "test_db_newline_node": "import subprocess\nclass T(unittest.TestCase):\n    def test_x(self): subprocess.run('cd web\\nnode -v', shell=True)\n",
                "test_db_backtick_node": "import subprocess\nclass T(unittest.TestCase):\n    def test_x(self): subprocess.run('`node -v`', shell=True)\n",
                # 10: Indirect callable references
                "test_db_assert_raises_ref": "from tools import m\nclass T(unittest.TestCase):\n    def test_x(self): self.assertRaises(RuntimeError, m.go)\n",
                "test_db_partial_ref": "import functools\nfrom tools import m\nclass T(unittest.TestCase):\n    def test_x(self): functools.partial(m.go)()\n",
                "test_db_pass_as_arg": "from tools import m\ndef invoke(fn): return fn()\nclass T(unittest.TestCase):\n    def test_x(self): invoke(m.go)\n",
                "test_db_getattr_ref": "from tools import m\nclass T(unittest.TestCase):\n    def test_x(self): getattr(m, 'go')()\n",
                "test_db_mod_alias_ref": "from tools import m\nclass T(unittest.TestCase):\n    def test_x(self):\n        r = m\n        r.go()\n",
                "test_db_mock_escape_assign": (
                    "from unittest.mock import patch\n"
                    "from tools import m\n"
                    "class T(unittest.TestCase):\n"
                    "    def test_x(self):\n"
                    "        with patch('subprocess.run'):\n"
                    "            fn = m.go\n"
                    "        fn()\n"
                ),
                "test_db_imported_const": "import subprocess\nfrom tools.exported_consts import BUILD_CMD\nclass T(unittest.TestCase):\n    def test_x(self): subprocess.run(BUILD_CMD)\n",
                "test_db_fn_return_const": "from tools import fn_cmd\nclass T(unittest.TestCase):\n    def test_x(self): fn_cmd.go()\n",
                # 11: Mismatched mock (`patch("subprocess.run")` MUST NOT clear `subprocess.Popen`)
                "test_db_mismatched_mock": (
                    "from unittest.mock import patch\n"
                    "from tools import m\n"
                    "class T(unittest.TestCase):\n"
                    "    def test_x(self):\n"
                    "        with patch('shutil.which'), patch('subprocess.run'):\n"
                    "            m.go_popen()\n"
                ),
                # 12: Helper graph under packages/spine/tests/
                "test_db_tools_imports_test_helper": "from tools import via_test_helper\nclass T(unittest.TestCase):\n    def test_x(self): via_test_helper.invoke()\n",
                "test_db_imports_test_helper_dotted": "import packages.spine.tests.node_helper\nclass T(unittest.TestCase):\n    def test_x(self): packages.spine.tests.node_helper.run_node()\n",
                "test_db_imports_test_helper_rel": "from .node_helper import run_node\nclass T(unittest.TestCase):\n    def test_x(self): run_node()\n",
                # 13: os.exec* / os.spawn* / os.posix_spawn* family
                "test_db_os_execv": "import os\nclass T(unittest.TestCase):\n    def test_x(self): os.execv('/usr/bin/node', ['node', '-v'])\n",
                "test_db_os_execve": "import os\nclass T(unittest.TestCase):\n    def test_x(self): os.execve('/usr/bin/node', ['node', '-v'], {})\n",
                "test_db_os_execvp": "import os\nclass T(unittest.TestCase):\n    def test_x(self): os.execvp('node', ['node', '-v'])\n",
                "test_db_os_execvpe": "import os\nclass T(unittest.TestCase):\n    def test_x(self): os.execvpe('node', ['node', '-v'], {})\n",
                "test_db_os_execl": "import os\nclass T(unittest.TestCase):\n    def test_x(self): os.execl('/usr/bin/node', 'node', '-v')\n",
                "test_db_os_execle": "import os\nclass T(unittest.TestCase):\n    def test_x(self): os.execle('/usr/bin/node', 'node', '-v', {})\n",
                "test_db_os_execlp": "import os\nclass T(unittest.TestCase):\n    def test_x(self): os.execlp('node', 'node', '-v')\n",
                "test_db_os_execlpe": "import os\nclass T(unittest.TestCase):\n    def test_x(self): os.execlpe('node', 'node', '-v', {})\n",
                "test_db_os_spawnv": "import os\nclass T(unittest.TestCase):\n    def test_x(self): os.spawnv(os.P_WAIT, '/usr/bin/node', ['node', '-v'])\n",
                "test_db_os_spawnlp": "import os\nclass T(unittest.TestCase):\n    def test_x(self): os.spawnlp(os.P_WAIT, 'node', 'node', '-v')\n",
                "test_db_os_posix_spawn": "import os\nclass T(unittest.TestCase):\n    def test_x(self): os.posix_spawn('/usr/bin/node', ['node', '-v'], {})\n",
                "test_db_os_posix_spawnp": "import os\nclass T(unittest.TestCase):\n    def test_x(self): os.posix_spawnp('node', ['node', '-v'], {})\n",
                # 14: subprocess shell=True with hardened shell scanner shapes
                "test_db_shell_assign_sub": "import subprocess\nclass T(unittest.TestCase):\n    def test_x(self): subprocess.run('V=\"$(npm --version)\"', shell=True)\n",
                "test_db_shell_eval": "import subprocess\nclass T(unittest.TestCase):\n    def test_x(self): subprocess.run('eval \"npm ci\"', shell=True)\n",
                "test_db_shell_bash_flags": "import subprocess\nclass T(unittest.TestCase):\n    def test_x(self): subprocess.run('bash -c -e \"npm ci\"', shell=True)\n",
                "test_db_shell_env_s": "import subprocess\nclass T(unittest.TestCase):\n    def test_x(self): subprocess.run('env -iS \"npm ci\"', shell=True)\n",
                "test_db_shell_midhash": "import subprocess\nclass T(unittest.TestCase):\n    def test_x(self): subprocess.run('FOO=# && npm ci', shell=True)\n",
                "test_db_shell_herestring": "import subprocess\nclass T(unittest.TestCase):\n    def test_x(self): subprocess.run('bash <<< \"npm ci\"', shell=True)\n",
            }
            for name, body in cases.items():
                (tests / f"{name}.py").write_text(
                    "import unittest\nfrom packages.spine.tests import db_util\n" + body,
                    encoding="utf-8",
                )

            # Negative controls: exact Popen mock and safe sibling calls MUST remain clean.
            (tests / "test_db_exact_popen_mock.py").write_text(
                "import unittest\nfrom unittest.mock import patch\n"
                "from packages.spine.tests import db_util\n"
                "from tools import m\n"
                "class T(unittest.TestCase):\n"
                "    def test_x(self):\n"
                "        with patch('subprocess.Popen'):\n"
                "            m.go_popen()\n",
                encoding="utf-8",
            )
            (tests / "test_db_safe_const_sibling.py").write_text(
                "import unittest\nfrom packages.spine.tests import db_util\n"
                "from tools import const_mod\n"
                "class T(unittest.TestCase):\n"
                "    def test_x(self): const_mod.safe()\n",
                encoding="utf-8",
            )
            (tests / "test_db_safe_test_helper_sibling.py").write_text(
                "import unittest\nfrom packages.spine.tests import db_util\n"
                "from .node_helper import safe_test_helper\n"
                "class T(unittest.TestCase):\n"
                "    def test_x(self): safe_test_helper()\n",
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
