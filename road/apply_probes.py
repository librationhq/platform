"""road/apply_probes.py: standalone migration probe discovery and execution (#701).

Imported only by db/apply_harness.py so the guest-image oracle_ref() AST allowlist
stays closed. Standard library only; runs on Python 3.12+.
"""
from __future__ import annotations

import ast
import functools
import inspect
import pathlib
import re
import runpy
import types

try:
    from road import scan, tier
except ModuleNotFoundError:
    import scan, tier

DB_DIR = pathlib.Path(__file__).resolve().parent.parent / "db"


def _migration_probe_files(folder):
    m = tier.load_map()
    for path in sorted(pathlib.Path(folder).glob("apply_probe_*.py")):
        try:
            klass, _rule, _wants = tier.measure(f"db/{path.name}", m)
        except (tier.PortableNameError, tier.UnwritablePathError):
            raise ValueError("invalid migration probe file <unreadable path>") from None
        if klass == "WALL-FOUNDER":
            continue
        if not tier.APPLY_PROBE_NAME.fullmatch(path.name) or path.is_symlink() or not path.is_file():
            raise ValueError(f"invalid migration probe file {scan.shown(path.name)}")
        yield path


def _declared_tables(path):
    """Read an optional literal INSERT_ONLY_TABLES assignment from the source."""
    tree = ast.parse(path.read_bytes(), filename=str(path))
    declarations = []
    for statement in tree.body:
        if isinstance(statement, ast.AnnAssign):
            targets = [statement.target]
        elif isinstance(statement, ast.Assign):
            targets = statement.targets
        else:
            continue
        if statement.value is not None and any(
            isinstance(target, ast.Name) and target.id == "INSERT_ONLY_TABLES" for target in targets
        ):
            declarations.append(statement.value)
    if not declarations:
        return ()
    if len(declarations) != 1:
        raise ValueError(f"{path.name} needs a single INSERT_ONLY_TABLES assignment")
    tables = ast.literal_eval(declarations[0])
    if not isinstance(tables, tuple) or any(
        not isinstance(table, str) or not re.fullmatch(r"spine\.[a-z_][a-z0-9_]*", table)
        for table in tables
    ):
        raise ValueError(f"{path.name} needs a tuple of schema-qualified INSERT_ONLY_TABLES")
    return tables


def _is_non_sync_function(obj):
    return (
        inspect.isgeneratorfunction(obj)
        or inspect.iscoroutinefunction(obj)
        or inspect.isasyncgenfunction(obj)
    )


def _require_sync_probe(probe, name):
    target = probe
    seen = set()
    for _ in range(32):
        while isinstance(target, functools.partial):
            target = target.func
        if _is_non_sync_function(target):
            raise ValueError(f"{name} probe must be a synchronous callable")
        if inspect.isfunction(target) or inspect.isbuiltin(target):
            return
        if inspect.ismethod(target):
            target = target.__func__
            continue
        obj_id = id(target)
        if obj_id in seen:
            return
        seen.add(obj_id)
        call_attr = getattr(target, "__call__", None)
        if call_attr is None or isinstance(call_attr, (types.MethodWrapperType, types.WrapperDescriptorType)):
            return
        target = call_attr
    raise ValueError(f"{name} probe callable wrapper nesting is too deep")


def run_migration_probes(query, folder=DB_DIR):
    """Run standalone probe(psql) callbacks against the harness's scratch database."""
    for path in _migration_probe_files(folder):
        tables = _declared_tables(path)
        module = runpy.run_path(str(path), run_name=f"db.{path.stem}")
        probe = module.get("probe")
        if module.get("INSERT_ONLY_TABLES", ()) != tables:
            raise ValueError(f"{path.name} needs a literal INSERT_ONLY_TABLES assignment")
        if (probe is None and not tables) or (probe is not None and not callable(probe)):
            raise ValueError(f"{path.name} needs a callable probe or an insert-only table declaration")
        if probe is not None:
            _require_sync_probe(probe, path.name)
            result = probe(query)
            if inspect.iscoroutine(result):
                result.close()
                raise ValueError(f"{path.name} probe must be synchronous, not a coroutine")
            if inspect.isgenerator(result):
                result.close()
                raise ValueError(f"{path.name} probe must be synchronous, not a generator")
            if inspect.isasyncgen(result):
                raise ValueError(f"{path.name} probe must be synchronous, not an async generator")
            if inspect.isawaitable(result):
                closer = getattr(result, "close", None)
                if callable(closer):
                    closer()
                raise ValueError(f"{path.name} probe must be synchronous, not awaitable")


def declared_insert_only_tables(folder=DB_DIR):
    return {table for path in _migration_probe_files(folder) for table in _declared_tables(path)}
