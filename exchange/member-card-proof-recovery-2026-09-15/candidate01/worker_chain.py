"""Bounded rehearsal loader: exact chain functions and beat control flow only.

No whole-worker import, model, provider or other organ is loaded. Tests must
explicitly supply inert unrelated organs to exercise beat's chain wire; that
establishes the wire/isolation only, never those organs or the complete worker.
"""
from __future__ import annotations

import ast
from datetime import datetime, timezone
import hashlib
import os
from pathlib import Path

from packages.spine.store.anchor import checkpoint_card, checkpoint_tenant
from packages.spine.store.fold import fold_staging
from packages.spine.tenancy import assert_session_tenant

SOURCE = Path(__file__).with_name("worker.py")
EXPECTED_SHA = "a168a0c3288c51e8cc2f2a8eca84bf8c3d8bfc4d12c1d13cc5dc1b1a5dbdcab6"
_source = SOURCE.read_bytes()
if hashlib.sha256(_source).hexdigest() != EXPECTED_SHA:
    raise RuntimeError("Bound worker source drift")
_tree = ast.parse(_source, filename=str(SOURCE))
_names = {"_unanchored_cards", "_seal", "beat", "_stop_requested"}
_nodes = [node for node in _tree.body if isinstance(node, ast.FunctionDef) and node.name in _names]
if len(_nodes) != len(_names) or {node.name for node in _nodes} != _names:
    raise RuntimeError("Worker extraction is incomplete or ambiguous")
_STOPPING = False
_module = ast.Module(body=[ast.ImportFrom(module="__future__",
    names=[ast.alias(name="annotations")], level=0), *_nodes], type_ignores=[])
ast.fix_missing_locations(_module)
exec(compile(_module, str(SOURCE), "exec"), globals())
