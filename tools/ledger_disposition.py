"""LED-1 disposition consistency guard, called by the capability-ledger
checker (`CapabilityLedger._refusals`).

An approved baseline/manifest is a caller trust boundary, not a candidate label.
The guard verifies the pinned declarations; it cannot certify historical behavior,
ancestry, semantic coverage, real floors or activation from those declarations.
No product import, directory discovery or candidate-supplied source approval.
"""
from __future__ import annotations

import errno
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
from typing import Callable, NamedTuple

# The bound input manifest: the three fixed artifacts and the approved sources,
# each pinned by path, byte count and sha256; a source's `ref` is compared as a
# string, never resolved. `load_disposition_inputs` refuses None.
APPROVED_INPUTS = {'artifacts': {'baseline': {'bytes': 1552676,
                            'path': 'exchange/LEDGER_OBLIGATION_BASELINE_2026-10-01.json',
                            'sha256': 'caaff3c116bd2cc64d829054dfa95b6bd43913a63d49a0256b92e49f95bab7c2'},
               'map': {'bytes': 1552680,
                       'path': 'exchange/LEDGER_SOURCE_MAP_2026-10-01.json',
                       'sha256': 'd4ca3fdaca145f6fef13b98e39c512d01688fdbf8db49e271bc985acb03fa03c'},
               'view': {'bytes': 10408392,
                        'path': 'exchange/LEDGER_SOURCE_MAP_2026-10-01.md',
                        'sha256': '154662e63e58c88a5b3d7c8719f05e9b1d45fd62de682251512c347c3144fb7a'}},
 'schema_version': 1,
 'sources': {'4834': {'bytes': 74342,
                      'path': 'exchange/session-prepared-2026-09-25/investigations/settle-2026-10-01/SETTLE-4834-ledger-and-activation.md',
                      'ref': 'e4ee1f262232a0f5926ea8eee06c3d87e65d6ce2',
                      'sha256': 'd3e3b1ed34b8baef538b252acf054ef91f5098a4ac2034e66c6cc5e6f98d9631'},
             'ARCH': {'bytes': 159670,
                      'path': 'ARCHITECTURE.md',
                      'ref': '2ba82fec95173aebb808250c06770e76537fdaa5',
                      'sha256': 'd98e75456dc76f826bd062edeae056b62b0e46d9d655c27d09479fd72073b2de'},
             'CHECKER': {'bytes': 70890,
                         'path': 'exchange/session-prepared-2026-09-25/source/led1-normal-integration-stage-2026-10-05/snapshots/CHECKER.py',
                         'ref': None,
                         'sha256': 'ae3e9fed63a07074aecd993f67c5ad3b84592e87a700b8fe684d1a3f5f44fe31'},
             'CONTRACT': {'bytes': 34765,
                          'path': 'exchange/session-prepared-2026-09-25/investigations/CODEX-LED1-NEW-CONTRACT-CURE-2026-10-05.md',
                          'ref': 'd07d0a22a629f5b422a00daeedf64caa3467ef59',
                          'sha256': 'b0fe0b7695129c57bc88f03d7670d182846c65134d32786e777f82e85099e143'},
             'DISPOSITION': {'bytes': 12958,
                             'path': 'exchange/SETTLE-4836-DISPOSITION-2026-10-01.md',
                             'ref': 'e4ee1f262232a0f5926ea8eee06c3d87e65d6ce2',
                             'sha256': '65fc468aeb5341ac12a768c99f016e3d6bc0dea2c323d07e1c77bf3fa15e2840'},
             'DRAFT': {'bytes': 30206,
                       'path': 'exchange/SETTLEMENT-2026-10-01-DECISIONS-DRAFT.md',
                       'ref': 'e4ee1f262232a0f5926ea8eee06c3d87e65d6ce2',
                       'sha256': '2278dd10018e6691787e3c30c8859dbf13f4d29547267d8540a78383e992ae95'},
             'ERRATUM': {'bytes': 58386,
                         'path': 'exchange/session-prepared-2026-09-25/source/led1-normal-integration-stage-2026-10-05/snapshots/ERRATUM-DERIVED.md',
                         'ref': None,
                         'sha256': '7c04984733871772bcf18f05d32d3f653feb22e8336527b81eb4c6657420fb40'},
             'EXPORT': {'bytes': 34446,
                        'path': 'verifier/EXPORT_FORMAT.md',
                        'ref': '2ba82fec95173aebb808250c06770e76537fdaa5',
                        'sha256': 'c8affda1884036b8fcdb47fd1df9495287a22bd37bd7f5d45a143ac6117915b5'},
             'FLOORS': {'bytes': 18678,
                        'path': 'exchange/MERGED_FLOORS_PROPOSAL.md',
                        'ref': '2ba82fec95173aebb808250c06770e76537fdaa5',
                        'sha256': 'a82123745586a55fa4476d06895274d45a9e3048bc6fc14615d603a45d513024'},
             'FORKS': {'bytes': 46970,
                       'path': 'FORKS.md',
                       'ref': '2ba82fec95173aebb808250c06770e76537fdaa5',
                       'sha256': '88aa1e7b6a515987359bfe2d133738746425d81f3fcaccfd99965eebdd78bb37'},
             'GROUND': {'bytes': 65621,
                        'path': 'GROUNDWORK.md',
                        'ref': '2ba82fec95173aebb808250c06770e76537fdaa5',
                        'sha256': '85f844190a960897a0473076defbafb40bd08f68922bb795c022a6aaecac117c'},
             'IDS': {'bytes': 2112,
                     'path': 'exchange/session-prepared-2026-09-25/source/led1-normal-integration-stage-2026-10-05/snapshots/IDS.txt',
                     'ref': None,
                     'sha256': '0fa18bf4680dd1e554859f8f86e37f6af590b829b9b6ef64d4b9feeda48a2c5b'},
             'LEDGER': {'bytes': 125260,
                        'path': 'exchange/session-prepared-2026-09-25/source/led1-normal-integration-stage-2026-10-05/snapshots/LEDGER.md',
                        'ref': None,
                        'sha256': 'e8deb960ce026f768eba6a7a57675486cac864728947890a5c9f77dfe07bac9a'},
             'NEW_BRIEF': {'bytes': 5951,
                           'path': 'exchange/session-prepared-2026-09-25/briefs/CODEX-LED1-NEW-CONTRACT-CURE-2026-10-05.md',
                           'ref': 'd07d0a22a629f5b422a00daeedf64caa3467ef59',
                           'sha256': '5e24e3367e8544056d041e62b2ab621ff1eb8bf4da2a69a3263e7236ec95991b'},
             'OLD_BRIEF': {'bytes': 4035,
                           'path': 'exchange/session-prepared-2026-09-25/source/led1-normal-integration-stage-2026-10-05/snapshots/OLD_BRIEF-DERIVED.md',
                           'ref': None,
                           'sha256': '564c6a7a81dfab5f4c37a86d1a99602ae3a2a770e99bdef573ec9c6e3f632e2f'},
             'PLAN': {'bytes': 63265,
                      'path': 'exchange/session-prepared-2026-09-25/investigations/CODEX-LED1-PLAN-2026-10-01.md',
                      'ref': 'e4ee1f262232a0f5926ea8eee06c3d87e65d6ce2',
                      'sha256': '1efd5f146e474c0ec016d6e6512756f2e9be13652f2d6306d1395eda6fb6d1bf'},
             'PRESUMED': {'bytes': 802916,
                          'path': 'exchange/PRESUMED_RULINGS.md',
                          'ref': 'a2eed0dfb42a3416b5ef437168285d245d555c81',
                          'sha256': '03940510585e068238ec7fffdf313a9dd13c4175bc37be90e357a429b49691e8'},
             'PROGRAM': {'bytes': 63765,
                         'path': 'exchange/session-prepared-2026-09-25/investigations/roadmap-after-cut-c-INV-4681/PROGRAM-PHASE-1.md',
                         'ref': 'e4ee1f262232a0f5926ea8eee06c3d87e65d6ce2',
                         'sha256': '5c6cc99843030ff5d1174fe1260fa6f23b8949e29c5c4d2a13175e4ae9024637'},
             'Q61_OPERATIVE': {'bytes': 27089,
                               'path': 'exchange/session-prepared-2026-09-25/source/led1-operational-data-2026-10-05/Q61-OPERATIVE-SOURCE.md',
                               'ref': '14552d043b850dfaf8a7a4018d903d862f92ec52',
                               'sha256': '016be7dcde4a061d5dfe612edbca2663c6899819e735ea7bc3c3e9a923296307'},
             'R24': {'bytes': 116281,
                     'path': 'exchange/RULINGS_2026-09-24.md',
                     'ref': '2ba82fec95173aebb808250c06770e76537fdaa5',
                     'sha256': 'a7cf9277b0b5e27d08f793aaad69fc70bacfba62a79818f669ac90637a731a24'},
             'R25': {'bytes': 11326,
                     'path': 'exchange/RULINGS_2026-09-25.md',
                     'ref': '2ba82fec95173aebb808250c06770e76537fdaa5',
                     'sha256': '47cdcf350e7e009f019c79daf785de9090257ed084d57ae05d28e79018c753f1'},
             'R30': {'bytes': 190285,
                     'path': 'exchange/RULINGS_2026-09-30.md',
                     'ref': 'a2eed0dfb42a3416b5ef437168285d245d555c81',
                     'sha256': 'bf00719ed4360a488c9c32793376a17e1a7a51d113edd7935705e46ee25b3d9f'},
             'RECHECK': {'bytes': 15576,
                         'path': 'exchange/session-prepared-2026-09-25/doors/CODEX-LED1-ERRATUM-INDEPENDENT-RECHECK-2026-10-02.md',
                         'ref': 'e4ee1f262232a0f5926ea8eee06c3d87e65d6ce2',
                         'sha256': 'ed49901d39fd43daabfb38fd6093065491cb94272d0420b7352d25c8e0aa246c'},
             'SETTLE': {'bytes': 35207,
                        'path': 'exchange/SETTLEMENT-2026-10-01.md',
                        'ref': 'a2eed0dfb42a3416b5ef437168285d245d555c81',
                        'sha256': 'ad682ef82e4c0f3d21e317887605ef679f86b9aacb404f6627593b854507eecc'},
             'VISION': {'bytes': 24786,
                        'path': '1_Vision.md',
                        'ref': '2ba82fec95173aebb808250c06770e76537fdaa5',
                        'sha256': '512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21'}}}
ID = re.compile(r"[A-Za-z0-9_.:-]+\Z", re.ASCII)
CONDITION = re.compile(r"([A-Za-z0-9_.:-]+)/c(?:0[1-9]|[1-9][0-9]+)\Z", re.ASCII)
SHA = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)
COMMIT = re.compile(r"[0-9a-f]{40}\Z", re.ASCII)
STATES = frozenset(("GREEN", "AMBER", "RED", "WAITS-FOUNDER", "SCOPE-PHASE-2",
                    "SCOPE-PHASE-3", "SCOPE-PHASE-4", "SCOPE-PHASE-5"))
REASONS = frozenset(("KEEP", "LANDED_PARTIAL", "QUALIFICATION_OPEN", "UNBUILT",
                     "WAIT_SUPERSEDED", "GENUINE_RESERVED_ACT", "LATER_SCOPE",
                     "SUPERSEDED", "EARNED_PROMOTION"))
KINDS = frozenset(("AUTHORITY", "STATIC_SYMBOL", "TRACKED_REPORT", "WITNESS_RECORD",
                   "ADMISSION_RECORD", "FLOOR_RECORD", "DOOR_RECORD", "RESERVED_ACT_RECORD"))
CLASSES = frozenset(("AUTHORITY_ONLY", "STATIC_ONLY", "DECLARED_E_STAR",
                     "DECLARED_SECURITY_CARVEOUT", "UNCLASSIFIED", "MEASURED_FLOOR", "RESERVED_ACT"))
CODES = frozenset("SCHEMA DUPLICATE UNKNOWN SOURCE_FORBIDDEN SOURCE_MISSING SOURCE_STALE "
                 "SELECTOR_MISMATCH SELECTOR_TRUNCATED BASELINE_MISMATCH OBLIGATION_MISSING "
                 "CONDITION_MISSING MAP_EDGE_MISSING MAP_EDGE_UNKNOWN OVERLAP_INVALID ROW_MISSING "
                 "ROW_CLAIM_MISMATCH IDS_MISMATCH STATE_MISMATCH TIER_MISMATCH OWNER_MISSING "
                 "HOLD_MISMATCH EVIDENCE_KIND_MISMATCH CLASSIFICATION_UNRESOLVED FLOOR_UNSUPPORTED "
                 "PROMOTION_UNSUPPORTED RENDER_MISMATCH".split())
ARTIFACT_PATHS = {
    "map": "exchange/LEDGER_SOURCE_MAP_2026-10-01.json",
    "view": "exchange/LEDGER_SOURCE_MAP_2026-10-01.md",
    "baseline": "exchange/LEDGER_OBLIGATION_BASELINE_2026-10-01.json",
}

class DispositionInputs(NamedTuple):
    map_data: dict
    rendered_map_text: str
    baseline: dict
    source_reader: Callable

class ApprovedBaseline(dict):
    """Decoded externally pinned bytes; raw digest avoids reserialization guesses."""
    def __init__(self, value, raw_sha256):
        super().__init__(value)
        self.raw_sha256 = raw_sha256
        self.decoded_sha256 = _sha(_canonical_file(value))

class SourceForbidden(ValueError):
    """A requested identity/path/version is outside the approved source manifest."""


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _canonical_file(value) -> bytes:
    # The in-memory fixture interface has this explicitly documented file form.
    # Loader-created ApprovedBaseline uses its actual original byte digest instead.
    return (json.dumps(value, sort_keys=True, indent=2, ensure_ascii=True,
                       allow_nan=False) + "\n").encode("utf-8")


def _refusal(code, detail, *, obligation_id=None, condition_id=None, row_id=None, source_id=None):
    if code not in CODES:
        raise ValueError("unknown refusal code")
    # Details are implementation constants, never raw cells, exception bodies,
    # filesystem coordinates or arbitrary candidate-provided strings.
    return dict(code=code, obligation_id=obligation_id, condition_id=condition_id,
                row_id=row_id, source_id=source_id, detail=detail)


def _finish(refusals):
    fields = ("code", "obligation_id", "condition_id", "row_id", "source_id")
    return sorted(refusals, key=lambda r: tuple(r[k] or "" for k in fields) + (r["detail"],))


def format_refusal(refusal) -> str:
    """Safe normal-checker message; only grammar-validated identity fields."""
    ids = [refusal[k] for k in ("obligation_id", "condition_id", "row_id", "source_id")
           if refusal[k] is not None]
    return "LED1 " + refusal["code"] + (" [" + ", ".join(ids) + "]" if ids else "") + ": " + refusal["detail"]


def _relative(path):
    if type(path) is not str or not path or "\\" in path or "\x00" in path:
        return False
    try: path.encode("utf-8", errors="strict")
    except UnicodeError: return False
    p = PurePosixPath(path)
    return bool(p.parts) and not p.is_absolute() and str(p) == path and all(x not in (".", "..", "~") for x in p.parts)


def _state(value):
    return type(value) is str and (value in STATES or
                                 (value.startswith("SUPERSEDED→") and ID.fullmatch(value[len("SUPERSEDED→"):]) is not None))


# Small closed schema vocabulary: no third-party schema loader or execution.
# Each record has exactly the listed fields. Booleans never satisfy integers.
SELECTOR = {"source_id": "id", "heading": "text", "start_line": "positive",
            "end_line": "positive", "span_sha256": "sha"}
SOURCE = {"id": "id", "kind": ("enum", {"main_blob", "current_record"}),
          "path": "path", "ref": ("nullable", "text"), "sha256": "sha"}
COND = {"id": "condition", "authority_words": "text", "selector_index": "nonnegative",
        "authority_words_sha256": "sha", "row_ids": ("list", "id", 1, True)}
HOLD = {"id": "id", "authority_selector": SELECTOR, "reserved_act": "text",
        "status": ("enum", {"PENDING", "RESOLVED_BY_NAMED_AUTHORITY"}),
        "resolution_id": ("nullable", "id")}
EVIDENCE = {"id": "id", "kind": ("enum", KINDS), "path": "path",
            "ref": ("nullable", "text"), "sha256": ("nullable", "sha"),
            "symbols": ("list", "text", 0, True), "classification": ("enum", CLASSES),
            "scope": "text", "limitations": ("list", "text", 1, False)}
FLOOR = {"status": ("enum", {"n/a", "UNMEASURED", "MEASURED"}),
         "record_id": ("nullable", "id"), "value": ("nullable", "text"),
         "basis_condition_ids": ("list", "condition", 0, True)}
ROW = {"id": "id", "capability_sha256": "sha", "condition_ids": ("list", "condition", 0, True),
       "initial_state": "state", "proposed_state": "state", "reason_code": ("enum", REASONS),
       "reason": "text", "evidence": ("records", EVIDENCE), "floor": FLOOR,
       "progression_id": ("nullable", "id")}
OBLIGATION = {"id": "id", "selectors": ("list", SELECTOR, 1, False),
              "conditions": ("records", COND, 1), "tier": ("enum", {"P1", "ACT", "EXAM", "LATER"}),
              "owners": ("list", "text", 1, True), "row_ids": ("list", "id", 1, True),
              "holds": ("records", HOLD), "overlap_ids": ("list", "id", 0, True)}
OVERLAP = {"id": "id", "obligation_ids": ("list", "id", 1, True),
           "condition_ids": ("list", "condition", 1, True), "row_ids": ("list", "id", 1, True),
           "relationship": ("enum", {"shared_condition", "distinct_conditions_same_row", "partial_overlap"}),
           "reason": "text"}
CHANGE = {"id": "id", "previous_version": ("nullable", "positive"),
          "changed_ids": ("list", "id", 0, True), "authority_ids": ("list", "id", 0, True),
          "door_record_ids": ("list", "id", 0, True), "reason": "text"}
ACCEPTED = {"id": "id", "kind": ("enum", {"qualification", "admission", "floor", "authority",
                                           "hold_resolution", "accepting_door"}),
            "path": "path", "ref": ("nullable", "text"), "sha256": "sha", "bytes": "nonnegative",
            "complete_selectors": ("list", "condition", 1, True), "status": ("enum", {"ACCEPTED"}),
            "limitations": ("list", "text", 1, False), "accepted_scope": "text",
            "nonbuilder_door_identity": "text"}
PROGRESSION = {"id": "id", "baseline_version": "positive", "base_commit": "commit", "row_id": "id",
               "from_state": "state", "to_state": "state", "condition_ids": ("list", "condition", 1, True),
               "capability_sha256": "sha"}
for _kind in ("qualification", "admission", "floor", "authority", "hold_resolution", "accepting_door"):
    PROGRESSION[_kind + "_record_ids"] = ("list", "id", 0, True)
POLICY = {"records": ("records", PROGRESSION), "accepted_record_manifest": ("records", ACCEPTED)}
CORE = {"schema_version": ("const", 1), "base_commit": "commit", "baseline_version": "positive",
        "source_snapshots": ("records", SOURCE), "obligations": ("records", OBLIGATION),
        "rows": ("records", ROW), "overlaps": ("records", OVERLAP), "change_log": ("records", CHANGE)}
MAP = dict(CORE, baseline_sha256="sha")
BASELINE = dict(CORE, progression_policy=POLICY)


def _shape(value, spec, errors, context=None):
    """Accumulate independent shape faults; return whether dependent use is safe."""
    ctx = context or {}
    before = len(errors)
    def bad(detail, code="SCHEMA"):
        errors.append(_refusal(code, detail, **ctx))
    if isinstance(spec, dict):
        if not isinstance(value, dict):
            bad("Expected a closed object.")
            return False
        if set(value) != set(spec):
            bad("Object fields differ from the closed schema.")
        for key, child in spec.items():
            if key in value:
                _shape(value[key], child, errors, ctx)
    elif isinstance(spec, tuple):
        tag = spec[0]
        if tag == "nullable":
            if value is not None:
                _shape(value, spec[1], errors, ctx)
        elif tag == "enum":
            if type(value) is not str or value not in spec[1]:
                bad("Value is outside the closed enumeration.")
        elif tag == "const":
            if type(value) is not type(spec[1]) or value != spec[1]:
                bad("Schema version is unsupported.")
        elif tag in ("list", "records"):
            if type(value) is not list:
                bad("Expected a list.")
                return False
            minimum = spec[2] if len(spec) > 2 else 0
            if len(value) < minimum:
                bad("Required list is empty.")
            seen = set()
            for item in value:
                nextctx = dict(ctx)
                if tag == "records" and isinstance(item, dict) and type(item.get("id")) is str:
                    ident = item["id"]
                    if ID.fullmatch(ident) or CONDITION.fullmatch(ident):
                        if spec[1] is OBLIGATION: nextctx["obligation_id"] = ident
                        elif spec[1] is COND: nextctx["condition_id"] = ident
                        elif spec[1] is ROW: nextctx["row_id"] = ident
                        elif spec[1] is SOURCE: nextctx["source_id"] = ident
                        if ident in seen:
                            errors.append(_refusal("DUPLICATE", "Typed record identity repeats.", **nextctx))
                        seen.add(ident)
                elif tag == "list" and len(spec) > 3 and spec[3]:
                    # No hashing untrusted nested values: uniqueness here is scalar.
                    if type(item) is str:
                        if item in seen: bad("List identity repeats.", "DUPLICATE")
                        seen.add(item)
                _shape(item, spec[1], errors, nextctx)
        else:
            raise ValueError("invalid internal schema")
    else:
        valid = False
        if spec == "text":
            valid = type(value) is str and bool(value)
            if valid:
                try: value.encode("utf-8", errors="strict")
                except UnicodeError: valid = False
        elif spec == "id": valid = type(value) is str and ID.fullmatch(value) is not None
        elif spec == "condition": valid = type(value) is str and CONDITION.fullmatch(value) is not None
        elif spec == "sha": valid = type(value) is str and SHA.fullmatch(value) is not None
        elif spec == "commit": valid = type(value) is str and COMMIT.fullmatch(value) is not None
        elif spec == "positive": valid = type(value) is int and value >= 1
        elif spec == "nonnegative": valid = type(value) is int and value >= 0
        elif spec == "state": valid = _state(value)
        elif spec == "path": valid = _relative(value)
        else: raise ValueError("invalid internal schema")
        if not valid: bad("Field has an invalid type or canonical value.")
    return len(errors) == before


def _structural(data, errors):
    """Cross-field grammar, before any source reader is called."""
    seen = set()
    holds_seen = set()
    evidence_seen = set()
    before = len(errors)
    for o in data["obligations"]:
        oid = o["id"]
        for c in o["conditions"]:
            cid = c["id"]
            if CONDITION.fullmatch(cid).group(1) != oid:
                errors.append(_refusal("SCHEMA", "Condition parent differs from its enclosing obligation.",
                                       obligation_id=oid, condition_id=cid))
            if cid in seen:
                errors.append(_refusal("DUPLICATE", "Condition identity repeats globally.", condition_id=cid))
            seen.add(cid)
            if c["selector_index"] >= len(o["selectors"]):
                errors.append(_refusal("SCHEMA", "Condition selector index is outside the declared list.",
                                       obligation_id=oid, condition_id=cid))
        for h in o["holds"]:
            if h["id"] in holds_seen:
                errors.append(_refusal("DUPLICATE", "Hold identity repeats in its typed namespace.", obligation_id=oid))
            holds_seen.add(h["id"])
        for sel in o["selectors"] + [h["authority_selector"] for h in o["holds"]]:
            if sel["end_line"] < sel["start_line"]:
                errors.append(_refusal("SCHEMA", "Selector end precedes start.", obligation_id=oid,
                                       source_id=sel["source_id"]))
    for r in data["rows"]:
        for e in r["evidence"]:
            if e["id"] in evidence_seen:
                errors.append(_refusal("DUPLICATE", "Evidence identity repeats in its typed namespace.", row_id=r["id"]))
            evidence_seen.add(e["id"])
    return len(errors) == before


def render_map(map_data) -> str:
    """Exact LED1-MAP-V1, including all scalar/container fields in preorder.

    Caller must supply schema-validated JSON data. This pure formatter also
    accepts the independently specified format-example trees; it never grants
    validation. Unsupported types/cycles are programmer errors, not passes.
    """
    lines = ["# LED-1 source map\n\n| JSON pointer | type | value |\n|---|---|---|\n"]
    def encode(text):
        return "".join("&#" + str(ord(ch)) + ";" for ch in text)
    active = set()
    def walk(value, pointer):
        if type(value) is dict:
            if any(type(k) is not str for k in value): raise TypeError("JSON object keys must be strings")
            kind, literal = "object", str(len(value))
        elif type(value) is list: kind, literal = "array", str(len(value))
        elif value is None: kind, literal = "null", "null"
        elif type(value) is bool: kind, literal = "bool", "true" if value else "false"
        elif type(value) is int: kind, literal = "int", str(value)
        elif type(value) is str: kind, literal = "str", json.dumps(value, ensure_ascii=True)
        else: raise TypeError("Not a supported JSON value")
        lines.append("| <code>" + encode(json.dumps(pointer, ensure_ascii=True)) + "</code> | " + kind +
                     " | <code>" + encode(literal) + "</code> |\n")
        if type(value) in (dict, list):
            if id(value) in active: raise ValueError("Cyclic JSON data")
            active.add(id(value))
            if type(value) is dict:
                for key in sorted(value):
                    walk(value[key], pointer + "/" + key.replace("~", "~0").replace("/", "~1"))
            else:
                for index, item in enumerate(value): walk(item, pointer + "/" + str(index))
            active.remove(id(value))
    walk(map_data, "")
    return "".join(lines)


def _index(items):
    return {item["id"]: item for item in items}


def validate_disposition(*, ledger_text, ids_text, map_data, rendered_map_text,
                         baseline, source_reader, parse_ledger) -> list[dict]:
    """Refuse inconsistency against caller-approved external baseline and sources.

    A plain in-memory baseline uses the documented canonical file digest; the
    loader passes an ApprovedBaseline retaining the exact external byte digest.
    The caller, not this API or the candidate map, owns approval of that baseline.
    """
    out = []
    map_ok = _shape(map_data, MAP, out)
    base_ok = _shape(baseline, BASELINE, out)
    if not base_ok:
        out.append(_refusal("BASELINE_MISMATCH", "Externally supplied baseline has an invalid operational shape."))
    if map_ok:
        map_ok = _structural(map_data, out)
    if base_ok:
        base_ok = _structural(baseline, out)
    if type(ledger_text) is not str or type(ids_text) is not str:
        out.append(_refusal("SCHEMA", "Ledger and ID inputs must be decoded strings."))
        text_ok = False
    else: text_ok = True
    if type(rendered_map_text) is not str:
        out.append(_refusal("SCHEMA", "Human map input must be a decoded string."))
    elif map_ok and render_map(map_data) != rendered_map_text:
        out.append(_refusal("RENDER_MISMATCH", "Human map differs from the exact machine-map view."))
    if not map_ok or not base_ok:
        return _finish(out)
    if isinstance(baseline, ApprovedBaseline) and _sha(_canonical_file(baseline)) != baseline.decoded_sha256:
        out.append(_refusal("BASELINE_MISMATCH", "Decoded baseline changed after its external byte pin was verified."))
        return _finish(out)
    digest = baseline.raw_sha256 if isinstance(baseline, ApprovedBaseline) else _sha(_canonical_file(baseline))
    if (map_data["baseline_sha256"] != digest or
        map_data["base_commit"] != baseline["base_commit"] or
        map_data["baseline_version"] != baseline["baseline_version"]):
        out.append(_refusal("BASELINE_MISMATCH", "External baseline digest, base or version differs."))
        # Unapproved policy bytes cannot authorize dependent reads or promotions.
        return _finish(out)
    bo, mo = _index(baseline["obligations"]), _index(map_data["obligations"])
    br, mr = _index(baseline["rows"]), _index(map_data["rows"])
    bs, ms = _index(baseline["source_snapshots"]), _index(map_data["source_snapshots"])
    bc = {c["id"]: (o["id"], c) for o in bo.values() for c in o["conditions"]}
    mc = {c["id"]: (o["id"], c) for o in mo.values() for c in o["conditions"]}
    bov, mov = _index(baseline["overlaps"]), _index(map_data["overlaps"])
    for key in bo.keys() - mo.keys():
        out.append(_refusal("OBLIGATION_MISSING", "Approved obligation is absent.", obligation_id=key))
    for key in mo.keys() - bo.keys():
        out.append(_refusal("UNKNOWN", "Obligation is outside the approved inventory.", obligation_id=key))
    for key in bc.keys() - mc.keys():
        out.append(_refusal("CONDITION_MISSING", "Approved condition is absent.", obligation_id=bc[key][0], condition_id=key))
    for key in mc.keys() - bc.keys():
        out.append(_refusal("UNKNOWN", "Condition is outside the approved inventory.", obligation_id=mc[key][0], condition_id=key))
    for key in br.keys() - mr.keys():
        out.append(_refusal("ROW_MISSING", "Approved row disposition is absent.", row_id=key))
    for key in mr.keys() - br.keys():
        out.append(_refusal("UNKNOWN", "Row is outside the approved inventory.", row_id=key))
    if map_data["change_log"] != baseline["change_log"]:
        out.append(_refusal("BASELINE_MISMATCH", "Candidate history differs from the checked version history."))
    for sid in bs.keys() - ms.keys():
        out.append(_refusal("SOURCE_MISSING", "Approved source snapshot is absent.", source_id=sid))
    for sid in ms.keys() - bs.keys():
        out.append(_refusal("SOURCE_FORBIDDEN", "Source identity is not externally approved.", source_id=sid))
    allowed = {}
    for sid in ms.keys() & bs.keys():
        if ms[sid] != bs[sid]:
            out.append(_refusal("SOURCE_STALE", "Source identity/path/ref/digest differs from the approved snapshot.", source_id=sid))
            continue
        # Only the approved source identity is passed. Candidate paths never reach
        # the callback when identity/path/version comparisons have failed.
        try:
            data = source_reader(bs[sid])
        except (SourceForbidden, PermissionError):
            out.append(_refusal("SOURCE_FORBIDDEN", "Approved reader refused this source request.", source_id=sid))
            continue
        except FileNotFoundError:
            out.append(_refusal("SOURCE_MISSING", "Approved source is unavailable.", source_id=sid))
            continue
        except OSError:
            out.append(_refusal("SCHEMA", "Approved source could not be read.", source_id=sid))
            continue
        if type(data) is not bytes:
            out.append(_refusal("SCHEMA", "Source reader must return exact bytes.", source_id=sid)); continue
        if _sha(data) != bs[sid]["sha256"]:
            out.append(_refusal("SOURCE_STALE", "Actual source bytes differ from the external snapshot.", source_id=sid)); continue
        try: text = _decode(data)
        except (UnicodeError, ValueError):
            out.append(_refusal("SCHEMA", "Source is not strict UTF-8 text.", source_id=sid)); continue
        allowed[sid] = (data.splitlines(keepends=True), text)

    def selector(sel, expected, oid, cid=None):
        ctx = dict(obligation_id=oid, condition_id=cid, source_id=sel["source_id"])
        if sel != expected:
            out.append(_refusal("SELECTOR_MISMATCH", "Selector differs from the complete approved selector.", **ctx))
            if sel["end_line"] - sel["start_line"] < expected["end_line"] - expected["start_line"]:
                out.append(_refusal("SELECTOR_TRUNCATED", "Selector shortens the approved span.", **ctx))
            return None
        if sel["source_id"] not in bs:
            out.append(_refusal("SOURCE_FORBIDDEN", "Selector names an unapproved source.", **ctx)); return None
        if sel["source_id"] not in allowed: return None
        lines, text = allowed[sel["source_id"]]
        if sel["end_line"] > len(lines):
            out.append(_refusal("SELECTOR_TRUNCATED", "Source does not contain the complete selected range.", **ctx)); return None
        span = b"".join(lines[sel["start_line"]-1:sel["end_line"]])
        if _sha(span) != sel["span_sha256"]:
            out.append(_refusal("SELECTOR_MISMATCH", "Selected source bytes differ from their pinned digest.", **ctx)); return None
        # Heading is a real source anchor, not a candidate descriptive label.
        if sel["heading"].encode("utf-8") not in b"".join(lines[:sel["end_line"]]):
            out.append(_refusal("SELECTOR_MISMATCH", "Approved heading/anchor is absent from the pinned source.", **ctx))
        return span

    for oid in mo.keys() & bo.keys():
        o, expected = mo[oid], bo[oid]
        ctx = dict(obligation_id=oid)
        if o["tier"] != expected["tier"]: out.append(_refusal("TIER_MISMATCH", "Tier differs from the complete approved duty.", **ctx))
        if o["owners"] != expected["owners"]: out.append(_refusal("OWNER_MISSING", "Complete approved owner allocation differs.", **ctx))
        for field in ("row_ids", "overlap_ids"):
            missing, extra = set(expected[field])-set(o[field]), set(o[field])-set(expected[field])
            if missing: out.append(_refusal("MAP_EDGE_MISSING", "Approved obligation relationship is missing.", **ctx))
            if extra: out.append(_refusal("MAP_EDGE_UNKNOWN", "Obligation relationship is not approved.", **ctx))
        if len(o["selectors"]) != len(expected["selectors"]):
            out.append(_refusal("SELECTOR_MISMATCH", "Complete selector list differs.", **ctx))
        for sel, exp in zip(o["selectors"], expected["selectors"]): selector(sel, exp, oid)
        for c in o["conditions"]:
            cid = c["id"]
            if cid not in bc: continue
            exp = bc[cid][1]
            cctx = dict(obligation_id=oid, condition_id=cid)
            if c["authority_words"] != exp["authority_words"] or c["authority_words_sha256"] != exp["authority_words_sha256"]:
                out.append(_refusal("SELECTOR_MISMATCH", "Complete authority words differ from the approved condition.", **cctx))
            if _sha(c["authority_words"].encode("utf-8")) != c["authority_words_sha256"]:
                out.append(_refusal("SELECTOR_MISMATCH", "Authority word bytes differ from their digest.", **cctx))
            if c["selector_index"] != exp["selector_index"]:
                out.append(_refusal("SELECTOR_MISMATCH", "Condition selects a different approved clause.", **cctx))
            else:
                span = selector(o["selectors"][c["selector_index"]], expected["selectors"][exp["selector_index"]], oid, cid)
                if span is not None and c["authority_words"].encode("utf-8") not in span:
                    out.append(_refusal("SELECTOR_MISMATCH", "Authority words are absent from the selected source span.", **cctx))
            if set(c["row_ids"]) != set(exp["row_ids"]):
                out.append(_refusal("MAP_EDGE_MISSING", "Condition homes differ from the complete approved homes.", **cctx))
            for rid in c["row_ids"]:
                if rid not in o["row_ids"] or rid not in mr or cid not in mr[rid]["condition_ids"]:
                    out.append(_refusal("MAP_EDGE_MISSING", "Condition/obligation/row edge is incomplete.", row_id=rid, **cctx))
        if o["holds"] != expected["holds"]:
            out.append(_refusal("HOLD_MISMATCH", "Reserved act or its resolution differs from the checked policy.", **ctx))
        for h in o["holds"]:
            eh = next((v for v in expected["holds"] if v["id"] == h["id"]), None)
            if eh: selector(h["authority_selector"], eh["authority_selector"], oid)
            if h["status"] == "PENDING" and h["resolution_id"] is not None:
                out.append(_refusal("HOLD_MISMATCH", "Pending reserved act cannot claim a resolution.", **ctx))
    for key in bov.keys() | mov.keys():
        if key not in mov or key not in bov or mov[key] != bov[key]:
            out.append(_refusal("OVERLAP_INVALID", "Overlap differs from the approved conjunctive relationship."))
            continue
        ov = mov[key]
        if (any(o not in mo for o in ov["obligation_ids"]) or
            any(c not in mc or mc[c][0] not in ov["obligation_ids"] for c in ov["condition_ids"]) or
            any(r not in mr for r in ov["row_ids"])):
            out.append(_refusal("OVERLAP_INVALID", "Overlap has an unresolved typed relationship."))
    parsed = {}
    if text_ok:
        rows, errors = parse_ledger(ledger_text)
        # Preserve incumbent diagnostics in its normal term. The structured API
        # records the exact occurrence count without echoing untrusted source.
        for unused in errors: out.append(_refusal("SCHEMA", "Incumbent ledger parser refused the exact input."))
        if not errors:
            for r in rows:
                rid = r.get("id")
                if type(rid) is not str or ID.fullmatch(rid) is None:
                    out.append(_refusal("SCHEMA", "Parsed ledger row has a noncanonical identity.")); continue
                if rid in parsed: out.append(_refusal("DUPLICATE", "Parsed ledger identity repeats.", row_id=rid))
                parsed[rid] = r
            order = [r["id"] for r in rows]
            ids_order = ids_text.splitlines()
            if ids_order != order or order != [r["id"] for r in baseline["rows"]]:
                out.append(_refusal("IDS_MISMATCH", "Ledger/ID order differs from the complete approved sequence."))
            for rid in br.keys() - parsed.keys(): out.append(_refusal("ROW_MISSING", "Approved ledger row is absent.", row_id=rid))
            for rid in parsed.keys() - br.keys(): out.append(_refusal("UNKNOWN", "Ledger row is outside the approved inventory.", row_id=rid))
    records = _index(baseline["progression_policy"]["accepted_record_manifest"])
    progressions = _index(baseline["progression_policy"]["records"])
    record_bytes = {}
    def record(rid, kind, conditions, rowid):
        v = records.get(rid)
        if (v is None or v["kind"] != kind or v["status"] != "ACCEPTED" or
            not set(conditions).issubset(v["complete_selectors"]) or
            not v["accepted_scope"] or not v["nonbuilder_door_identity"]):
            out.append(_refusal("PROMOTION_UNSUPPORTED", "Required accepted record does not cover this exact progression.", row_id=rowid))
            return False
        if rid not in record_bytes:
            try: data = source_reader(v)
            except (SourceForbidden, PermissionError, FileNotFoundError, OSError):
                out.append(_refusal("PROMOTION_UNSUPPORTED", "Pinned accepted record is unavailable through the approved reader.", row_id=rowid))
                record_bytes[rid] = False
            else:
                record_bytes[rid] = type(data) is bytes and len(data) == v["bytes"] and _sha(data) == v["sha256"]
                if not record_bytes[rid]: out.append(_refusal("PROMOTION_UNSUPPORTED", "Accepted record bytes differ from the external pin.", row_id=rowid))
        return record_bytes[rid]

    for rid in mr.keys() & br.keys():
        r, exp = mr[rid], br[rid]
        ctx = dict(row_id=rid)
        if set(r["condition_ids"]) != set(exp["condition_ids"]):
            out.append(_refusal("MAP_EDGE_MISSING", "Row omits or substitutes approved condition edges.", **ctx))
        for cid in r["condition_ids"]:
            if cid not in mc or rid not in mc[cid][1]["row_ids"]:
                out.append(_refusal("MAP_EDGE_UNKNOWN", "Row references an unresolved condition/home.", condition_id=cid, **ctx))
        if r["capability_sha256"] != exp["capability_sha256"]:
            out.append(_refusal("ROW_CLAIM_MISMATCH", "Claim digest differs from the checked complete capability.", **ctx))
        if rid in parsed:
            if _sha(parsed[rid]["capability"].encode("utf-8")) != r["capability_sha256"]:
                out.append(_refusal("ROW_CLAIM_MISMATCH", "Actual complete capability cell differs from its approved digest.", **ctx))
            if parsed[rid]["state"] != r["proposed_state"]:
                out.append(_refusal("STATE_MISMATCH", "Parsed ledger state differs from its checked disposition.", **ctx))
        for field in ("initial_state", "proposed_state", "reason_code", "reason", "progression_id"):
            if r[field] != exp[field]: out.append(_refusal("STATE_MISMATCH", "State transition or reason differs from the checked policy.", **ctx))
        if r["evidence"] != exp["evidence"]:
            out.append(_refusal("EVIDENCE_KIND_MISMATCH", "Evidence declaration differs from its accepted scope/limitations.", **ctx))
        for e in r["evidence"]:
            if e["classification"] == "UNCLASSIFIED": out.append(_refusal("CLASSIFICATION_UNRESOLVED", "Evidence applicability is unresolved.", **ctx))
            compatible = {"AUTHORITY": {"AUTHORITY_ONLY"}, "STATIC_SYMBOL": {"STATIC_ONLY"},
                          "WITNESS_RECORD": {"DECLARED_E_STAR", "DECLARED_SECURITY_CARVEOUT"},
                          "ADMISSION_RECORD": {"DECLARED_E_STAR", "DECLARED_SECURITY_CARVEOUT"},
                          "FLOOR_RECORD": {"MEASURED_FLOOR"}, "RESERVED_ACT_RECORD": {"RESERVED_ACT"},
                          "TRACKED_REPORT": CLASSES - {"UNCLASSIFIED"}, "DOOR_RECORD": CLASSES - {"UNCLASSIFIED"}}
            if e["classification"] not in compatible[e["kind"]]:
                out.append(_refusal("EVIDENCE_KIND_MISMATCH", "Evidence kind cannot fill this declared classification.", **ctx))
        reason, state = r["reason_code"], r["proposed_state"]
        coherent = ((reason != "KEEP" or state == r["initial_state"]) and
                    (reason != "UNBUILT" or state == "RED") and
                    (reason != "WAIT_SUPERSEDED" or state == "RED") and
                    (reason != "GENUINE_RESERVED_ACT" or state == "WAITS-FOUNDER") and
                    (reason != "LATER_SCOPE" or state.startswith("SCOPE-PHASE-")) and
                    (reason != "SUPERSEDED" or state.startswith("SUPERSEDED→")) and
                    (reason != "EARNED_PROMOTION" or (state == "GREEN" and r["initial_state"] in {"RED", "AMBER"})))
        if not coherent: out.append(_refusal("STATE_MISMATCH", "State and declared reason are inconsistent.", **ctx))
        f = r["floor"]
        if not set(f["basis_condition_ids"]).issubset(r["condition_ids"]):
            out.append(_refusal("FLOOR_UNSUPPORTED", "Floor basis refers outside the row's complete condition membership.", **ctx))
        if f != exp["floor"]: out.append(_refusal("FLOOR_UNSUPPORTED", "Floor declaration differs from the independent floor basis.", **ctx))
        if f["status"] in {"n/a", "UNMEASURED"}:
            if f["record_id"] is not None or f["value"] is not None:
                out.append(_refusal("FLOOR_UNSUPPORTED", "An unmeasured/inapplicable floor cannot claim measurement.", **ctx))
        else:
            if (f["record_id"] is None or f["value"] is None or not f["basis_condition_ids"] or
                not set(f["basis_condition_ids"]).issubset(r["condition_ids"]) or
                not record(f["record_id"], "floor", f["basis_condition_ids"], rid)):
                out.append(_refusal("FLOOR_UNSUPPORTED", "Measured floor lacks its exact accepted record and membership.", **ctx))
        if r["reason_code"] == "EARNED_PROMOTION":
            p = progressions.get(r["progression_id"])
            if (p is None or p["baseline_version"] != baseline["baseline_version"] or
                p["base_commit"] != baseline["base_commit"] or p["row_id"] != rid or
                p["from_state"] != r["initial_state"] or p["to_state"] != r["proposed_state"] or
                p["capability_sha256"] != r["capability_sha256"] or
                set(p["condition_ids"]) != set(exp["condition_ids"])):
                out.append(_refusal("PROMOTION_UNSUPPORTED", "Exact earned progression is absent or inconsistent.", **ctx))
            else:
                history = [h for h in baseline["change_log"] if rid in h["changed_ids"] and
                           h["previous_version"] is not None and h["previous_version"] < baseline["baseline_version"] and
                           set(p["authority_record_ids"]).issubset(h["authority_ids"]) and
                           set(p["accepting_door_record_ids"]).issubset(h["door_record_ids"])]
                if not history:
                    out.append(_refusal("PROMOTION_UNSUPPORTED", "Earned progression lacks a checked prior-version change entry.", **ctx))
                for kind in ("qualification", "admission", "authority", "accepting_door"):
                    if not p[kind+"_record_ids"]:
                        out.append(_refusal("PROMOTION_UNSUPPORTED", "Progression lacks a required accepted evidence slot.", **ctx))
                if f["status"] != "n/a" and not p["floor_record_ids"]:
                    out.append(_refusal("FLOOR_UNSUPPORTED", "Floor-dependent progression lacks accepted measurement.", **ctx))
                for kind in ("qualification", "admission", "floor", "authority", "hold_resolution", "accepting_door"):
                    for recid in p[kind+"_record_ids"]: record(recid, kind, p["condition_ids"], rid)
                holds = [h for o in mo.values() if rid in o["row_ids"] for h in o["holds"]]
                if holds and (not p["hold_resolution_record_ids"] or any(
                    h["status"] != "RESOLVED_BY_NAMED_AUTHORITY" or
                    h["resolution_id"] not in p["hold_resolution_record_ids"] for h in holds)):
                    out.append(_refusal("HOLD_MISMATCH", "Progression does not resolve each separately reserved act.", **ctx))
        elif r["progression_id"] is not None:
            out.append(_refusal("PROMOTION_UNSUPPORTED", "A non-promotion cannot borrow an earned progression record.", **ctx))
    # Independently approved resolved holds still require actual pinned act records.
    for o in mo.values():
        for h in o["holds"]:
            if h["status"] == "RESOLVED_BY_NAMED_AUTHORITY":
                act_conditions = [c["id"] for c in o["conditions"]
                                  if o["selectors"][c["selector_index"]] == h["authority_selector"]]
                # The accepted baseline pins the reserved-act identity and exact
                # resolution record. Unrelated conditions do not become new act
                # requirements just because they share this obligation/row.
                if h["resolution_id"] is None or not record(h["resolution_id"], "hold_resolution",
                                                          act_conditions, o["row_ids"][0]):
                    out.append(_refusal("HOLD_MISMATCH", "Reserved act lacks its independently accepted resolution.", obligation_id=o["id"]))
    return _finish(out)


def _decode(data):
    if data.startswith(b"\xef\xbb\xbf"): raise ValueError("BOM is not permitted")
    return data.decode("utf-8", errors="strict")


def _strict_json(data):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result: raise ValueError("duplicate JSON key")
            result[key] = value
        return result
    def nonfinite(unused): raise ValueError("non-finite JSON number")
    return json.loads(_decode(data), object_pairs_hook=pairs, parse_constant=nonfinite)


def _read_fixed(root, relative):
    """Open only fixed regular files through no-follow directory descriptors.

    No path segment can escape via symlink replacement between checking and
    opening. The approved digest/version is checked by the caller; there is no
    source search, external command, importer or fallback.
    """
    if not _relative(relative): raise SourceForbidden("path not approved")
    root = Path(root)
    if not root.is_absolute(): raise SourceForbidden("root not fixed")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    directory = os.open(root.anchor, flags)
    try:
        for part in list(root.parts[1:]) + list(PurePosixPath(relative).parts[:-1]):
            try: child = os.open(part, flags, dir_fd=directory)
            except OSError as exc:
                if exc.errno in (errno.ENOTDIR, errno.ELOOP): raise SourceForbidden("ancestor is not a real directory") from exc
                raise
            os.close(directory)
            directory = child
        leaf = PurePosixPath(relative).parts[-1]
        try: descriptor = os.open(leaf, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        except OSError as exc:
            if exc.errno in (errno.ENOTDIR, errno.ELOOP): raise SourceForbidden("source is not a regular file") from exc
            raise
        try:
            before = os.fstat(descriptor)
            if not stat.S_ISREG(before.st_mode): raise SourceForbidden("source is not a regular file")
            parts = []
            while True:
                block = os.read(descriptor, 65536)
                if not block: break
                parts.append(block)
            after = os.fstat(descriptor)
            named = os.stat(leaf, dir_fd=directory, follow_symlinks=False)
            identity = lambda m: (m.st_dev, m.st_ino, m.st_size, m.st_mtime_ns, m.st_ctime_ns)
            if identity(before) != identity(after) or identity(after) != identity(named):
                raise SourceForbidden("source changed during read")
            return b"".join(parts)
        finally:
            os.close(descriptor)
    finally:
        os.close(directory)


def load_disposition_inputs(repo_root, *, approved_inputs):
    """Only external fixed-path/digest manifest can authorize three new artifacts."""
    out = []
    if approved_inputs is None:
        return None, [_refusal("BASELINE_MISMATCH", "External approved input manifest has not been bound.")]
    schema = {"schema_version": ("const", 1),
              "artifacts": {k: {"path": "path", "sha256": "sha", "bytes": "nonnegative"} for k in ARTIFACT_PATHS},
              "sources": {}}
    # Dynamic keys are fixed by the externally supplied manifest, not map data.
    if not isinstance(approved_inputs, dict) or set(approved_inputs) != set(schema):
        return None, [_refusal("SCHEMA", "Approved manifest has an invalid closed shape.")]
    _shape(approved_inputs["schema_version"], schema["schema_version"], out)
    _shape(approved_inputs["artifacts"], schema["artifacts"], out)
    sources = approved_inputs["sources"]
    if not isinstance(sources, dict):
        out.append(_refusal("SCHEMA", "Approved source manifest must be an identity map."))
    else:
        for sid, entry in sources.items():
            if type(sid) is not str or ID.fullmatch(sid) is None:
                out.append(_refusal("SCHEMA", "Approved source identity is noncanonical.")); continue
            # Version is optionally explicit; bytes optional for existing fixture
            # interface. Exact digest is always mandatory. Unknown fields refuse.
            if not isinstance(entry, dict) or not {"path", "sha256"}.issubset(entry) or not set(entry).issubset({"path", "sha256", "ref", "bytes"}):
                out.append(_refusal("SCHEMA", "Approved source entry has an invalid closed shape.", source_id=sid)); continue
            _shape(entry["path"], "path", out, {"source_id": sid})
            _shape(entry["sha256"], "sha", out, {"source_id": sid})
            if "ref" in entry: _shape(entry["ref"], ("nullable", "text"), out, {"source_id": sid})
            if "bytes" in entry: _shape(entry["bytes"], "nonnegative", out, {"source_id": sid})
    if out: return None, _finish(out)
    for key, expected in ARTIFACT_PATHS.items():
        if approved_inputs["artifacts"][key]["path"] != expected:
            out.append(_refusal("SOURCE_FORBIDDEN", "Artifact path is outside the fixed input interface.", source_id=key))
    if out: return None, _finish(out)
    values = {}
    for key, entry in approved_inputs["artifacts"].items():
        try: data = _read_fixed(repo_root, entry["path"])
        except FileNotFoundError:
            out.append(_refusal("SOURCE_MISSING", "Required fixed artifact is missing.", source_id=key)); continue
        except SourceForbidden:
            out.append(_refusal("SOURCE_FORBIDDEN", "Required artifact violates the fixed source enclosure.", source_id=key)); continue
        except OSError:
            out.append(_refusal("SCHEMA", "Required fixed artifact is unreadable.", source_id=key)); continue
        if len(data) != entry["bytes"] or _sha(data) != entry["sha256"]:
            out.append(_refusal("BASELINE_MISMATCH", "Artifact bytes differ from the externally approved input pin.", source_id=key)); continue
        try: value = _decode(data) if key == "view" else _strict_json(data)
        except (UnicodeError, ValueError, RecursionError):
            out.append(_refusal("SCHEMA", "Required artifact is not strict UTF-8/JSON.", source_id=key)); continue
        if key == "baseline": value = ApprovedBaseline(value, _sha(data)) if isinstance(value, dict) else value
        values[key] = value
    if out: return None, _finish(out)
    _shape(values["map"], MAP, out)
    _shape(values["baseline"], BASELINE, out)
    if out: return None, _finish(out)
    # Copy fixed approved entries so a later candidate dictionary mutation cannot
    # widen what this bound reader opens. No fallback to source snapshots.
    allowed = {sid: dict(entry) for sid, entry in sources.items()}
    def reader(request):
        sid = request if type(request) is str else request.get("id") if isinstance(request, dict) else None
        if sid not in allowed: raise SourceForbidden("source identity not approved")
        entry = allowed[sid]
        if isinstance(request, dict):
            if request.get("path") != entry["path"] or request.get("sha256") != entry["sha256"]:
                raise SourceForbidden("source version not approved")
            if request.get("ref") != entry.get("ref"):
                raise SourceForbidden("source ref not approved")
        data = _read_fixed(repo_root, entry["path"])
        if _sha(data) != entry["sha256"] or ("bytes" in entry and len(data) != entry["bytes"]):
            raise SourceForbidden("source bytes no longer approved")
        return data
    return DispositionInputs(values["map"], values["view"], values["baseline"], reader), []
