"""Pure stdlib/compile regression; no witness/product/native top-level import.

Run with the qualified Python3.14.3 -I -S -B. Target sources are compiled,
never executed. Only the actual isolated identity helper definitions execute.
"""
import ast
import dis
from hashlib import sha256
import json
import marshal
from pathlib import Path
from struct import pack, unpack
import sys
from types import CodeType

ROOT = Path(__file__).resolve().parent
WITNESS = ROOT / "test_notification_activation_sender_ordering.py"
MATERIALIZED = Path("/private/tmp/libration-act1-sender-ordering-20261004-r1/product")
TARGETS = (
    ("packages/spine/notify/send.py", 96444,
     "d81b284c0f8a61aa9dc83da6975bf710c8c8a444f6274bd72ae4f4d7c2182c1f",
     (("run_send", 760, (1694, 1724)), ("_drive_queued", 888, (382,)),
      ("_drive_queued", 923, (1188, 1232)))),
    ("packages/spine/notify/entry.py", 17380,
     "896a86ccb5d84c06b85958da55c2dd2cdc491a56c3b5a53742fd6535e4319cf1",
     (("NoticeEntryV1.acknowledge_entry", 368, (672,)),)),
)


def run():
    assert sys.version_info[:3] == (3, 14, 3), "qualified interpreter required"
    source = WITNESS.read_bytes()
    tree = ast.parse(source, filename=str(WITNESS))
    names = {"_find_code", "_same_constant", "_same_code"}
    definitions = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in definitions} == names
    isolated = ast.Module(body=definitions, type_ignores=[])
    namespace = {"CodeType": CodeType, "pack": pack}
    exec(compile(isolated, str(WITNESS), "exec"), namespace)
    find, same, constant = (namespace[n] for n in ("_find_code", "_same_code", "_same_constant"))
    accepted, rejected, retention, inputs = [], [], [], []

    def reject(name, left, right):
        assert not same(left, right), name
        rejected.append(name)

    for relative, size, digest, cuts in TARGETS:
        path = MATERIALIZED / relative
        body = path.read_bytes()
        assert (len(body), sha256(body).hexdigest()) == (size, digest)
        inputs.append({"path": str(path), "bytes": size, "sha256": digest})
        for qualname, line, starts in cuts:
            parent = compile(body, str(path), "exec", optimize=sys.flags.optimize)
            retained = find(parent, qualname)
            released = find(compile(body, str(path), "exec", optimize=sys.flags.optimize), qualname)
            assert retained is not None and released is not None
            assert same(retained, released)
            left, right = marshal.dumps(retained), marshal.dumps(released)
            assert left != right, (qualname, "retention false rejection was not reproduced")
            first = next(i for i, (a, b) in enumerate(zip(left, right)) if a != b)
            assert tuple(o for o, ln in dis.findlinestarts(retained) if ln == line) == starts
            del parent, retained, released
            a = find(compile(body, str(path), "exec", optimize=sys.flags.optimize), qualname)
            b = find(compile(body, str(path), "exec", optimize=sys.flags.optimize), qualname)
            assert same(a, b) and marshal.dumps(a) == marshal.dumps(b)
            retention.append({"qualname": qualname, "line": line, "offsets": starts,
                              "retained_marshal_equal": False, "marshal_sizes": [len(left), len(right)],
                              "first_difference": first, "released_marshal_equal": True,
                              "structural_equal_both": True})
            accepted.append(qualname + ":" + str(line))

    base = find(compile("def f(a):\n try:\n  return a + 1\n except ValueError:\n  return 0\n", "/compile-only.py", "exec"), "f")
    other = find(compile("def f(a):\n try:\n  return a - 1\n except ValueError:\n  return 0\n", "/compile-only.py", "exec"), "f")
    assert base.co_code != other.co_code
    mutations = {
        "executable": {"co_code": other.co_code},
        "constant": {"co_consts": tuple(2 if type(v) is int and v == 1 else v for v in base.co_consts)},
        "argcount": {"co_argcount": 0}, "posonlyargcount": {"co_posonlyargcount": 1},
        "kwonlyargcount": {"co_kwonlyargcount": 1, "co_nlocals": 2, "co_varnames": ("a", "b")},
        "nlocals": {"co_nlocals": 2, "co_varnames": ("a", "extra")},
        "stacksize": {"co_stacksize": base.co_stacksize + 1},
        "flags": {"co_flags": base.co_flags ^ 16}, "names": {"co_names": ("OtherError",)},
        "varnames": {"co_varnames": ("renamed",)}, "freevars": {"co_freevars": ("free",)},
        "cellvars": {"co_cellvars": ("cell",)}, "filename": {"co_filename": "/wrong.py"},
        "name": {"co_name": "renamed"}, "qualname": {"co_qualname": "wrong.f"},
        "firstlineno": {"co_firstlineno": base.co_firstlineno + 1},
        "linetable": {"co_linetable": b""}, "exceptiontable": {"co_exceptiontable": b""},
    }
    for name, values in mutations.items():
        reject(name, base, base.replace(**values))
    nested = find(compile("def outer():\n def inner():\n  return 1\n return inner\n", "/nested.py", "exec"), "outer")
    child = find(nested, "outer.<locals>.inner")
    changed = child.replace(co_consts=(None, 2))
    reject("nested_code", nested, nested.replace(co_consts=tuple(changed if v is child else v for v in nested.co_consts)))
    nan1 = unpack("!d", bytes.fromhex("7ff8000000000001"))[0]
    nan2 = unpack("!d", bytes.fromhex("7ff8000000000002"))[0]
    for name, a, b in (
        ("bool_int", True, 1), ("int_float", 1, 1.0), ("signed_zero", 0.0, -0.0),
        ("nan_payload", nan1, nan2), ("complex_signed_zero", complex(0, 0), complex(0, -0.0)),
        ("tuple_typed", (True,), (1,)), ("frozenset_typed", frozenset((True,)), frozenset((1,))),
        ("bytes_str", b"x", "x"), ("unsupported_list", [], []),
        ("unsupported_dict", {}, {}), ("unsupported_object", object(), object()),
        ("slice_start", slice(1, 4, 2), slice(2, 4, 2)),
        ("slice_stop", slice(1, 4, 2), slice(1, 5, 2)),
        ("slice_step", slice(1, 4, 2), slice(1, 4, 3)),
        ("slice_typed", slice(True, 4, None), slice(1, 4, None)),
    ):
        assert not constant(a, b), name
        rejected.append(name)
    for value in (None, Ellipsis, True, 123, "x", b"x", 0.0, nan1, complex(1, 2),
                  (None, (1, "x")), frozenset((1, "x")), slice(3, None, 2)):
        assert constant(value, value), type(value).__name__
    assert not same(None, base)
    # Root-authorized second occurrence: exact frozen helper, including slices.
    first = Path("/Users/deepankerseth/Work/.libration-platform-worktrees/claude-continuation-20260923/exchange/session-prepared-2026-09-25/witnesses/act1-sender-first-uuid-2026-10-04/test_notification_activation_sender.py")
    body = first.read_bytes()
    assert (len(body), sha256(body).hexdigest()) == (30104, "1cd67c5bf442673137e874c08a3d990400a6be490da0e3086c52a914f3a396ce")
    parent = compile(body, str(first), "exec")
    retained = find(parent, "NotificationActivationSender._grant")
    released = find(compile(body, str(first), "exec"), "NotificationActivationSender._grant")
    helper_marshal_equal = marshal.dumps(retained) == marshal.dumps(released)
    assert not helper_marshal_equal and same(retained, released)
    del parent, retained, released
    a = find(compile(body, str(first), "exec"), "NotificationActivationSender._grant")
    b = find(compile(body, str(first), "exec"), "NotificationActivationSender._grant")
    assert same(a, b) and marshal.dumps(a) == marshal.dumps(b)
    retention.append({"qualname": "NotificationActivationSender._grant",
                      "retained_marshal_equal": False, "released_marshal_equal": True,
                      "structural_equal_both": True, "slice_constants": True})
    accepted.append("NotificationActivationSender._grant")
    inputs.append({"path": str(first), "bytes": len(body), "sha256": sha256(body).hexdigest()})
    print(json.dumps({"status": "PASS", "python": sys.version.split()[0],
                      "witness": [len(source), sha256(source).hexdigest()],
                      "inputs": inputs, "retention_controls": retention,
                      "accepted_contexts": len(accepted), "negative_controls": rejected,
                      "negative_count": len(rejected),
                      "first_helper_retained_marshal_equal": helper_marshal_equal,
                      "product_or_witness_top_level_executed": False}, sort_keys=True))


if __name__ == "__main__":
    run()
