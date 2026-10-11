"""Q92 R2's independent definer-catalogue witness (DEFINER-GATE-POLICY-PROPOSAL.r1.md :127-135).

The policy maker (worker 4843) wrote the conditional exception in
`db/apply_harness.py`. This file is by a different hand (worker 4850), edits
none of it, and binds the harness's ACTUAL predicate and constants.

A · `MockedCatalogueTest` (no database). An exact-hook catalogue fixture is
built from the module's own constants; no body or hash is retyped into it. The
exact hook must be admitted with every other check in force, and so must a
same-name INVOKER of it in another schema (only a same-name definer is
refused). Each catalogue negative of the proposal (:129), and each D4 shape
negative added after the policy maker's cure fb7acfa0 (keys, foreign keys,
CHECKs, columns, the singleton row, a guard attached elsewhere), is ONE
mutation of that fixture and must be refused NAMING its condition. `main()`
itself is driven with docker and psql mocked for the composition: with 0129
absent, every definer, the hook included, is refused by the old message. The
constants are compared with values worker 4850 derived from 0129's bytes,
pinned below as literals of that derivation and never read back from the
module.
**What mocked rows prove: the predicate's branches, nothing more.** They are
not native owner, ACL, trigger or caller observations (proposal :135).

B · `NativeGateTest` (real PostgreSQL). It runs the harness's own `main()` (its
own container start, its own apply of the tree's migration set, its own
checks) under this worker's container name, as far as the definer step and no
further. It branches on whether 0129 is in the tree and prints the branch.
Today 0129 is absent: the step must pass with no definer, and refuse a
throwaway SECURITY DEFINER that the test installs and drops. Once 0129 is
composed, the same test requires the hook to be admitted natively. Docker
unavailable is a RED, never a skip.
"""

from __future__ import annotations

import ast
import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402

_HARNESS = db_util.REPO / "db" / "apply_harness.py"
_spec = importlib.util.spec_from_file_location("_q92_apply_harness", _HARNESS)
ah = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ah)

# ── worker 4850's own derivation from 0129's bytes ──────────────────────────
# Source: `git show bce53f9053624b9539aaa270ae3536ec5880a27e:db/migrations/
# 0129_notification_activation_store.sql` (blob 5b57dd3552b75c954d6e3eadec2b0dadd7f231cd,
# 679 lines, 56,040 B), parsed statement by statement with regexes written for
# this witness, not with the policy maker's scripts. A body is the bytes
# between `AS $$` and `$$;` of its CREATE FUNCTION, untrimmed. The sets are the
# GRANT, ALTER FUNCTION … OWNER TO and CREATE TRIGGER statements, expanded
# (every trigger has its ENABLE ALWAYS line), and the two counters' CREATE TABLE
# columns and constraints (plus the ALTER TABLE … ADD CONSTRAINT foreign key),
# as count and sha256 of the canonical JSON `_canon` prints. The guard set is
# every trigger calling one of the four guards, anywhere, plus every trigger on
# the counters: ten, re-derived in the cure round of 2026-10-11.
DERIVED_MIGRATION_SHA256 = (
    "93465f2498a932df8b4fecf40396e8bed6630348a52b647109b18c7950b09330")
DERIVED_BODIES = {  # name: (SECURITY DEFINER?, UTF-8 bytes, sha256)
    "invalidate_owned_source": (
        True, 5231, "ef313536288e4a259771929a2a57a9335b083ed791b0fe8d0eab193451e460f8"),
    "refuse_mutation": (
        False, 96, "2c8c938b591739da8c477e4b8c34a98c5f86185646e8ff1372ff30e1563df303"),
    "control_before_insert": (
        False, 459, "ca15093f57f9c31cf1ef55c348ad776a1afb19cde78caba85574cbc6e59bc81f"),
    "global_epoch_before_update": (
        False, 340, "75ef358d08482c13904f9ea9ca72284627c829deeae643768428deec798bd2c7"),
    "control_before_update": (
        False, 1480, "10d855dab82bd2a27b78e9a9a7ac39a6f9f4f25d2a747845f51aa57118cdaf62"),
}
#: 0129 gives all five `SET search_path=pg_catalog,pg_temp`.
DERIVED_SEARCH_PATH = ("pg_catalog", "pg_temp")
DERIVED_SETS = {  # label: (rows, sha256 of the canonical JSON)
    "relation grants": (73, "f5cfe1a1bf2b694fc3570b684166e387be639769f13c7f469561d6db2a9b7643"),
    "execute grants": (18, "c521d9e373412d5b209954704977d2ec71a8a0e094e034709b70be2f5d55c679"),
    "source attachments": (6, "92b5f7d913476f703b4753004b76f6c4e2741f101cdb6d33510cb4913ebdcef4"),
    "guard attachments": (10, "d3e7f08f8c9999d779849d13f02a082115f1e96eb9c1e2bd5e696011c63f33bc"),
    "counter columns": (9, "1f424ff9d150d23ec2159bad1c5185c897e17fdb59981a42960409d9b6adcee6"),
    "counter constraints": (12, "3faffefc44b02f9eb884e984c79f45860ea7d4a9c6bac646b1daf1e40b59c5b0"),
}


#: Observed, not predicted: 0129's two counter CREATE TABLE statements and its
#: ALTER TABLE … ADD CONSTRAINT foreign key, run by worker 4850 on stub
#: referents (spine.tenants, activation.notice_acts) in its own
#: pgvector/pgvector:pg18 container (server 18.6) on 2026-10-11, then read back
#: with pg_get_constraintdef and format_type. Every constraint read conenforced
#: and convalidated true.
OBSERVED_CHECKS = (
    "CHECK ((singleton = 1))", "CHECK ((epoch >= 0))", "CHECK (activation_lock_guard)",
    "CHECK ((source_epoch >= 0))", "CHECK ((authority_revision >= 0))",
    "CHECK ((octet_length(last_act_digest) = 32))", "CHECK (activation_lock_guard)",
    "CHECK ((((authority_revision = 0) AND (last_act_id IS NULL) AND (last_act_digest IS NULL))"
    " OR ((authority_revision > 0) AND (last_act_id IS NOT NULL) AND (last_act_digest IS NOT NULL))))")
OBSERVED_TYPES = (
    "activation.global_source_epoch.singleton smallint",
    "activation.global_source_epoch.epoch bigint",
    "activation.global_source_epoch.activation_lock_guard boolean",
    "activation.campus_control.tenant_id uuid", "activation.campus_control.source_epoch bigint",
    "activation.campus_control.authority_revision bigint",
    "activation.campus_control.last_act_id uuid", "activation.campus_control.last_act_digest bytea",
    "activation.campus_control.activation_lock_guard boolean")
#: 0129's GRANT text for the first registrar byte encoder, spaces removed.
DERIVED_REGPROCEDURE = "activation.bundle_bytes_v1(activation.notice_bundles)"


def _norm(check: str) -> str:
    """A CHECK's text without parentheses or white space: the bytes carry the
    source spelling, the module pg_get_constraintdef's deparse."""
    return re.sub(r"[()\s]", "", check)


def _canon(label: str) -> list:
    """The module's constant for `label`, expanded to the rows the derivation
    hashed: grants one row per column (None for table level), attachments with
    events and columns sorted (D4/D5 compare them as sets), foreign keys as
    sorted (column, target column) pairs, CHECK texts through `_norm`."""
    if label == "counter columns":
        return [[rel, *c] for rel, cols in ah.STORE_COUNTER_COLUMNS.items() for c in cols]
    if label == "counter constraints":
        return [[rel, k, sorted(map(list, zip(cs, tcs))) if k == "f" else sorted(cs),
                 target, deferred, _norm(text) if text else None]
                for rel, k, cs, target, tcs, deferred, text in ah.STORE_COUNTER_CONSTRAINTS]
    if label == "relation grants":
        return [[r, p, rel, c] for (r, p, rel), cols in ah.STORE_RELATION_GRANTS.items()
                for c in (cols or (None,))]
    if label == "execute grants":
        return [[r, f] for r, fs in ah.STORE_EXECUTE_GRANTS.items() for f in fs]
    if label == "source attachments":
        return [[r, n, sorted(e), sorted(c)] for r, n, e, c in ah.STORE_SOURCE_ATTACHMENTS]
    return [[r, n, f, t, lv, sorted(e), sorted(c)]
            for r, n, f, t, lv, e, c in ah.STORE_GUARD_ATTACHMENTS]


def _digest(rows: list) -> str:
    return hashlib.sha256(json.dumps(sorted(rows, key=json.dumps),
                                     separators=(",", ":")).encode()).hexdigest()


# ── the exact-hook catalogue, from the module's constants ───────────────────
HOOK = ah.STORE_HOOK
HOOK_SIG = f"activation.{HOOK}()"
INV, REG = ah.STORE_INVALIDATOR, ah.STORE_REGISTRAR
APPLIER = "postgres"
FN_OID = {name: 90100 + i for i, name in enumerate(ah.STORE_FUNCTIONS)}
#: pg_trigger.tgtype bits, from PostgreSQL's trigger.h; AFTER and STATEMENT are 0.
_BITS = {"ROW": 1, "BEFORE": 2, "INSERT": 4, "DELETE": 8, "UPDATE": 16, "TRUNCATE": 32}


def _tgtype(timing: str, level: str, events) -> int:
    return sum(_BITS.get(k, 0) for k in (timing, level, *events))


def exact_facts() -> dict:
    """What `store_hook_facts()` would return for the frozen 0129, as the
    module's constants describe it."""
    cols: dict[str, list] = {rel: [] for rel in ah.STORE_RELATIONS}
    for rel, _n, _e, cs in ah.STORE_SOURCE_ATTACHMENTS:
        cols[rel] += cs
    for rel, _n, _f, _t, _l, _e, cs in ah.STORE_GUARD_ATTACHMENTS:
        cols[rel] += cs
    for rel, defs in ah.STORE_COUNTER_COLUMNS.items():
        cols[rel] += [c[0] for c in defs]
    for rel, _k, cs, target, tcs, _d, _t in ah.STORE_COUNTER_CONSTRAINTS:
        cols[rel] += cs
        if target:
            cols[target] += tcs
    rels = {rel: {"oid": 70001 + i,
                  "cols": {c: n for n, c in enumerate(dict.fromkeys(cs), start=2)}}
            for i, (rel, cs) in enumerate(cols.items())}

    def trig(rel_oid, name, fn, timing, level, events, attnums):
        return {"rel": rel_oid, "name": name, "fn": fn,
                "type": _tgtype(timing, level, events), "enabled": "A",
                "cols": list(attnums), "nargs": 0, "when": False, "constraint": False}

    triggers = [trig(rels[rel]["oid"], name, FN_OID[HOOK], "AFTER", "ROW", ev,
                     [rels[rel]["cols"][c] for c in cs])
                for rel, name, ev, cs in ah.STORE_SOURCE_ATTACHMENTS]
    triggers += [trig(rels[rel]["oid"], name, FN_OID[fn], t, lv, ev,
                      [rels[rel]["cols"][c] for c in cs])
                 for rel, name, fn, t, lv, ev, cs in ah.STORE_GUARD_ATTACHMENTS]

    def con(rel, kind, cs, target, tcs, deferred, text):
        r, t, fk = rels[rel], rels.get(target), kind == "f"
        return {"rel": r["oid"], "type": kind, "key": [r["cols"][c] for c in cs],
                "frel": t["oid"] if fk else 0,
                "fkey": [t["cols"][c] for c in tcs] if fk else None,
                "deferrable": deferred, "deferred": deferred, "validated": True,
                "enforced": True,
                # pg_constraint: a = NO ACTION, s = MATCH SIMPLE; ' ' when not an FK
                "actions": "aas" if fk else "   ",
                "def": text or f"({kind} definition: not compared)"}

    owners = {"schema activation": {"owner": APPLIER, "reach": []}}
    owners.update({f"activation.{n}()": {"owner": INV if n == HOOK else APPLIER,
                                         "reach": [INV] if n == HOOK else []}
                   for n in ah.STORE_FUNCTIONS})
    owners.update({rel: {"owner": APPLIER, "reach": []} for rel in ah.STORE_RELATIONS})
    return {
        "applier": APPLIER,
        "functions": [{"oid": FN_OID[n], "schema": "activation", "name": n,
                       "kind": "f", "nargs": 0, "args": "",
                       "ret": "pg_catalog.trigger", "retset": False,
                       "lang": "plpgsql", "secdef": definer,
                       "config": list(ah.STORE_CONFIG),
                       "owner": INV if definer else APPLIER,
                       "src": body.encode("utf-8").hex()}
                      for n, (definer, body) in ah.STORE_FUNCTIONS.items()],
        "invalidator": dict.fromkeys(("login", "superuser", "bypassrls", "createdb",
                                      "createrole", "replication"), False),
        # 0129 creates the registrar with the same six NO-flags (door 4875 A1).
        "registrar": dict.fromkeys(("login", "superuser", "bypassrls", "createdb",
                                    "createrole", "replication"), False),
        "memberships": [],
        "owned": [f"pg_proc:{FN_OID[HOOK]}"],
        "owners": owners,
        "hook_execute": [INV],
        "execute": [[r, f] for r, fs in ah.STORE_EXECUTE_GRANTS.items() for f in fs],
        "current_tenant": True,
        "schemas": [[INV, "USAGE", "activation"], [INV, "USAGE", "spine"],
                    ["spine_app", "USAGE", "spine"]],
        # …plus one spine-side spine_app grant (0116's), which D3 leaves out.
        "relations": _canon("relation grants") + [["spine_app", "SELECT", "spine.notices", None]],
        "triggers": triggers,
        "rels": rels,
        "constraints": [con(*c) for c in ah.STORE_COUNTER_CONSTRAINTS],
        "columns": [[rel, *c] for rel, defs in ah.STORE_COUNTER_COLUMNS.items() for c in defs],
        "singleton_rows": [[1, 0, True]],  # 0129: VALUES (1,0), lock guard DEFAULT true
        "default_execute": [],
    }


def _fn(f, name):
    return next(r for r in f["functions"] if r["name"] == name and r["schema"] == "activation")


def _trig(f, name, rel):
    oid = f["rels"][rel]["oid"]
    return next(t for t in f["triggers"] if t["name"] == name and t["rel"] == oid)


def _one_byte(body: str) -> str:
    b = bytearray(body.encode("utf-8"))
    b[100] ^= 0x01
    return bytes(b).hex()


def _reown_hook(f):
    _fn(f, HOOK)["owner"] = APPLIER
    f["owners"][HOOK_SIG] = {"owner": APPLIER, "reach": []}
    f["owned"], f["hook_execute"] = [], []


def _hook_execute(f, *roles):
    f["hook_execute"] = sorted([INV, *roles])
    f["execute"] += [[r.lower(), HOOK_SIG] for r in roles]


def _app_becomes_invalidator(f):
    f["memberships"] = [f"spine_app IN {INV}"]
    f["owners"][HOOK_SIG]["reach"] = sorted([INV, "spine_app"])
    f["hook_execute"] = sorted([INV, "spine_app"])


def _drop_trigger(f, name, rel):
    f["triggers"].remove(_trig(f, name, rel))


def _set(f, name, rel, **kv):
    _trig(f, name, rel).update(kv)


def _con(f, rel, kind, *, text=None, frel=None):
    oid, fo = f["rels"][rel]["oid"], f["rels"][frel]["oid"] if frel else None
    return next(c for c in f["constraints"] if c["rel"] == oid and c["type"] == kind
                and text in (None, c["def"]) and fo in (None, c["frel"]))


def _col(f, rel, name):
    return next(c for c in f["columns"] if c[:2] == [rel, name])


def _guard_elsewhere(f, guard, rel, onto):
    f["triggers"].append({**_trig(f, guard, rel), "rel": f["rels"][onto]["oid"],
                          "name": f"{guard}_elsewhere"})


_FLAGS = ("login", "superuser", "bypassrls", "createdb", "createrole", "replication")
D1 = "D1: activation.invalidate_owned_source()"
GLOBAL, CAMPUS = ah.STORE_COUNTERS
_CHECKS = [(rel, text) for rel, k, _c, _t, _tc, _d, text in ah.STORE_COUNTER_CONSTRAINTS
           if k == "c"]
SHAPE_ALTERED, SHAPE_MISSING = ("D4: unexpected or altered counter constraints",
                                "D4: missing counter constraints")
SHAPE_COLUMNS = "D4: unexpected or altered counter columns"
SINGLETON = "D4: activation.global_source_epoch must hold exactly one provisioned row"

#: (case, one mutation of the exact fixture, the condition its refusal must name)
NEGATIVES = [
    ("absent hook", lambda f: f["functions"].remove(_fn(f, HOOK)),
     f"{D1} must exist exactly once"),
    ("wrong signature: an argument",
     lambda f: _fn(f, HOOK).update(nargs=1, args="integer"), f"{D1} is "),
    ("wrong signature: a different return type",
     lambda f: _fn(f, HOOK).update(ret="pg_catalog.void"), f"{D1} is "),
    ("wrong signature: a different language",
     lambda f: _fn(f, HOOK).update(lang="sql"), f"{D1} is "),
    ("wrong signature: SECURITY INVOKER",
     lambda f: _fn(f, HOOK).update(secdef=False), f"{D1} is "),
    ("an overload in activation",
     lambda f: f["functions"].append({**_fn(f, HOOK), "oid": 90199, "nargs": 1,
                                      "args": "integer"}),
     f"{D1} must exist exactly once"),
    ("a same-name SECURITY DEFINER in another schema",
     lambda f: f["functions"].append({**_fn(f, HOOK), "oid": 90198, "schema": "reporting"}),
     f"{D1} must exist exactly once"),
    ("the body changed by one byte",
     lambda f: _fn(f, HOOK).update(src=_one_byte(ah.STORE_HOOK_BODY)),
     f"{D1} body is not the reviewed 0129 bytes"),
    ("the body with one trailing space (nothing is trimmed)",
     lambda f: _fn(f, HOOK).update(src=(ah.STORE_HOOK_BODY + " ").encode().hex()),
     f"{D1} body is not the reviewed 0129 bytes"),
    ("a changed search_path",
     lambda f: _fn(f, HOOK).update(config=["search_path=public, pg_catalog, pg_temp"]),
     f"{D1} is "),
    ("an added row-security setting",
     lambda f: _fn(f, HOOK).update(config=[*ah.STORE_CONFIG, "row_security=off"]),
     f"{D1} is "),
    ("an unsafe guard: its body changed",
     lambda f: _fn(f, "global_epoch_before_update").update(src=ah.STORE_GLOBAL_UPDATE_BODY.replace(
         "current_user <> 'spine_activation_invalidator' OR ", "").encode().hex()),
     "D1: activation.global_epoch_before_update() body is not the reviewed 0129 bytes"),
    ("an unsafe guard: made SECURITY DEFINER",
     lambda f: _fn(f, "control_before_update").update(secdef=True),
     "D1: activation.control_before_update() is "),
    ("a reowned hook", _reown_hook,
     f"D2: {HOOK_SIG} is owned by {APPLIER}, expected {INV}"),
    *[(f"the owner with {flag}", lambda f, flag=flag: f["invalidator"].update({flag: True}),
       f"D2: {INV} must be NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE "
       f"NOREPLICATION; it carries ['{flag}']") for flag in _FLAGS],
    # door 4875 A1 / G6: an ALTER ROLE after 0129 raising a registrar flag.
    *[(f"the registrar with {flag}", lambda f, flag=flag: f["registrar"].update({flag: True}),
       f"D2: {REG} must be NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB NOCREATEROLE "
       f"NOREPLICATION; it carries ['{flag}']") for flag in _FLAGS],
    ("the registrar absent", lambda f: f.update(registrar=None),
     f"D2: role {REG} does not exist"),
    ("a pg_auth_members row: the creator keeps the invalidator",
     lambda f: f.update(memberships=[f"{APPLIER} IN {INV}"]),
     f"D2: pg_auth_members rows involve {INV}"),
    ("a pg_auth_members row: the invalidator joins another role",
     lambda f: f.update(memberships=[f"{INV} IN spine_app"]),
     f"D2: pg_auth_members rows involve {INV}"),
    ("invalidator membership: a runtime role can act as the hook's owner",
     _app_becomes_invalidator, f"can act as the owner of {HOOK_SIG}"),
    ("the invalidator owns a second object",
     lambda f: f["owned"].append("pg_class:70001"),
     f"D2: {INV} must own the hook and nothing else"),
    ("a counter owned by a runtime role",
     lambda f: f["owners"].update({"activation.campus_control": {"owner": REG, "reach": [REG]}}),
     f"D2: activation.campus_control is owned by {REG}, expected {APPLIER}"),
    ("PUBLIC EXECUTE on the hook", lambda f: _hook_execute(f, "PUBLIC", "spine_app", REG),
     "D3: EXECUTE on the hook is held by"),
    ("app EXECUTE on the hook", lambda f: _hook_execute(f, "spine_app"),
     "D3: EXECUTE on the hook is held by"),
    ("registrar EXECUTE on the hook", lambda f: _hook_execute(f, REG),
     "D3: EXECUTE on the hook is held by"),
    ("an unexpected privilege: the invalidator writes an authority column",
     lambda f: f["relations"].append([INV, "UPDATE", "activation.campus_control",
                                      "authority_revision"]),
     "D3: unexpected relation privileges"),
    ("an unexpected privilege: the registrar rewrites a source",
     lambda f: f["relations"].append([REG, "UPDATE", "spine.notices", "instruction"]),
     "D3: unexpected relation privileges"),
    ("an unexpected EXECUTE: the invalidator on a registrar trigger function",
     lambda f: f["execute"].append([INV, "activation.bundle_before_insert()"]),
     "D3: unexpected activation EXECUTE"),
    ("a missing privilege: the invalidator cannot bump the global epoch",
     lambda f: f["relations"].remove([INV, "UPDATE", "activation.global_source_epoch", "epoch"]),
     "D3: missing relation privileges"),
    ("schema CREATE retained by the invalidator",
     lambda f: f["schemas"].append([INV, "CREATE", "activation"]),
     "D3: schema CREATE is held"),
    ("a default-EXECUTE leak on future activation functions",
     lambda f: f.update(default_execute=["public"]),
     "D3: a new activation function would be executable by"),
    ("the invalidator cannot resolve the tenant",
     lambda f: f.update(current_tenant=False),
     f"D3: {INV} lacks EXECUTE on spine.current_tenant()"),
    ("a missing guard attachment",
     lambda f: _drop_trigger(f, "control_before_update", "activation.campus_control"),
     "D4: missing attachments"),
    ("a disabled guard attachment",
     lambda f: _set(f, "global_epoch_before_update", "activation.global_source_epoch",
                    enabled="D"),
     "D4: unexpected or altered attachments"),
    ("an altered guard attachment: ROW becomes STATEMENT",
     lambda f: _set(f, "global_epoch_before_update", "activation.global_source_epoch",
                    type=_tgtype("BEFORE", "STATEMENT", ("UPDATE",))),
     "D4: unexpected or altered attachments"),
    ("an extra trigger on a counter",
     lambda f: f["triggers"].append({**_trig(f, "control_before_update", "activation.campus_control"),
                                     "name": "control_side_door", "fn": 99001}),
     "D4: unexpected or altered attachments"),
    ("a missing hook attachment",
     lambda f: _drop_trigger(f, "activation_policy_source", "spine.send_policy"),
     "D5: missing attachments"),
    ("a disabled hook attachment",
     lambda f: _set(f, "activation_freeze_source", "spine.tenant_send_freeze", enabled="D"),
     "D5: unexpected or altered attachments"),
    ("a hook attachment enabled ORIGIN, not ALWAYS",
     lambda f: _set(f, "activation_freeze_source", "spine.tenant_send_freeze", enabled="O"),
     "D5: unexpected or altered attachments"),
    ("an altered hook attachment: UPDATE OF loses `state`",
     lambda f: _trig(f, "activation_notice_source", "spine.notices")["cols"].remove(
         f["rels"]["spine.notices"]["cols"]["state"]),
     "D5: unexpected or altered attachments"),
    ("an altered hook attachment: DELETE no longer fires",
     lambda f: _set(f, "activation_operator_source", "spine.operators",
                    type=_tgtype("AFTER", "ROW", ("INSERT", "UPDATE"))),
     "D5: unexpected or altered attachments"),
    ("an altered hook attachment: BEFORE, not AFTER",
     lambda f: _set(f, "activation_case_source", "spine.approval_tokens",
                    type=_tgtype("BEFORE", "ROW", ("INSERT", "DELETE", "UPDATE"))),
     "D5: unexpected or altered attachments"),
    ("an altered hook attachment: a WHEN condition",
     lambda f: _set(f, "activation_tenant_source", "spine.tenants", when=True),
     "D5: unexpected or altered attachments"),
    ("an altered hook attachment: trigger arguments",
     lambda f: _set(f, "activation_tenant_source", "spine.tenants", nargs=1),
     "D5: unexpected or altered attachments"),
    ("an extra hook attachment",
     lambda f: f["triggers"].append({**_trig(f, "activation_tenant_source", "spine.tenants"),
                                     "rel": 79999, "name": "activation_extra_source"}),
     "D5: unexpected or altered attachments"),
    ("name-match insufficiency: an attachment fires a same-named function of another OID",
     lambda f: _set(f, "activation_tenant_source", "spine.tenants", fn=99999),
     "D5: missing attachments"),
    # ── D4's shape (cure round, 2026-10-11) ──
    ("the global PK dropped", lambda f: f["constraints"].remove(_con(f, GLOBAL, "p")),
     SHAPE_MISSING),
    ("the campus_control PK dropped", lambda f: f["constraints"].remove(_con(f, CAMPUS, "p")),
     SHAPE_MISSING),
    ("the FK to spine.tenants dropped",
     lambda f: f["constraints"].remove(_con(f, CAMPUS, "f", frel="spine.tenants")),
     SHAPE_MISSING),
    ("the deferred FK to notice_acts dropped",
     lambda f: f["constraints"].remove(_con(f, CAMPUS, "f", frel="activation.notice_acts")),
     SHAPE_MISSING),
    ("the deferred FK to notice_acts made immediate",
     lambda f: _con(f, CAMPUS, "f", frel="activation.notice_acts").update(
         deferrable=False, deferred=False), SHAPE_ALTERED),
    ("the deferred FK to notice_acts with ON DELETE CASCADE",
     lambda f: _con(f, CAMPUS, "f", frel="activation.notice_acts").update(actions="acs"),
     SHAPE_ALTERED),
    *[(f"a CHECK missing on {rel}: {text}",
       lambda f, rel=rel, text=text: f["constraints"].remove(_con(f, rel, "c", text=text)),
       SHAPE_MISSING) for rel, text in _CHECKS],
    *[(f"a CHECK's text changed on {rel}: {text}",
       lambda f, rel=rel, text=text: _con(f, rel, "c", text=text).update(
           {"def": text.replace("CHECK (", "CHECK (NOT ", 1)}),
       SHAPE_ALTERED) for rel, text in _CHECKS],
    ("a duplicate identical CHECK under another name",
     lambda f: f["constraints"].append(dict(_con(f, GLOBAL, "c", text="CHECK ((epoch >= 0))"))),
     SHAPE_ALTERED),
    ("an FK not enforced though validated",
     lambda f: _con(f, CAMPUS, "f", frel="activation.notice_acts").update(
         enforced=False, validated=True), SHAPE_ALTERED),
    ("an extra UNIQUE on a counter",
     lambda f: f["constraints"].append({**_con(f, CAMPUS, "p"), "type": "u",
                                        "key": [f["rels"][CAMPUS]["cols"]["source_epoch"]]}),
     SHAPE_ALTERED),
    ("zero singleton rows", lambda f: f.update(singleton_rows=[]), SINGLETON),
    ("two singleton rows", lambda f: f.update(singleton_rows=[[1, 0, True], [1, 1, True]]),
     SINGLETON),
    ("a wrong singleton key", lambda f: f.update(singleton_rows=[[2, 0, True]]), SINGLETON),
    ("the singleton's lock guard false", lambda f: f.update(singleton_rows=[[1, 0, False]]),
     SINGLETON),
    ("a counter column retyped", lambda f: _col(f, GLOBAL, "epoch").__setitem__(2, "integer"),
     SHAPE_COLUMNS),
    ("a counter column made nullable",
     lambda f: _col(f, CAMPUS, "source_epoch").__setitem__(3, False), SHAPE_COLUMNS),
    ("a counter column added", lambda f: f["columns"].append([CAMPUS, "note", "text", False]),
     SHAPE_COLUMNS),
    # witness 4850's two probes of 713d7081, refused since the cure
    ("an epoch guard attached to another table",
     lambda f: _guard_elsewhere(f, "global_epoch_before_update", GLOBAL, "spine.notices"),
     "D4: unexpected or altered attachments"),
    ("a control guard attached to another table",
     lambda f: _guard_elsewhere(f, "control_before_update", CAMPUS, "activation.notice_bundles"),
     "D4: unexpected or altered attachments"),
]


class _Reached(Exception):
    """`main()` got past the definer step and asked its next question."""


_REACHED = "reached the next check"
_SENTINEL = "'<no rule at all>'"  # only in the policy census, the step after the definer step
_OLD = ("SECURITY DEFINER function(s) in a tenant-scoped schema — these run as "
        "their owner and bypass every policy:")
_ERROR = ("the definer census could not be evaluated. This is an error, not a "
          "condition result, and it is refused")


def _definer(oid, schema, name):
    return {"oid": oid, "schema": schema, "name": name, "args": "", "returns": "trigger",
            "lang": "plpgsql", "secdef": True, "config": None, "owner": APPLIER}


HOOK_DEFINER = {**_definer(FN_OID[HOOK], "activation", HOOK), "owner": INV,
                "config": list(ah.STORE_CONFIG)}


class MockedCatalogueTest(unittest.TestCase):
    """The predicate's branches over a mocked catalogue; no database."""

    # ponytail: rows shaped like store_hook_facts() output, never observed
    # from PostgreSQL; the native present branch is where they meet a real
    # catalogue (proposal :135).

    def test_the_exact_hook_is_admitted_with_every_check_in_force(self):
        facts = exact_facts()
        for check in (ah.check_d1_functions, ah.check_d2_custody, ah.check_d3_privileges,
                      ah.check_d4_shape, ah.check_d4_guards, ah.check_d5_sources):
            self.assertEqual(check(copy.deepcopy(facts)), [], check.__name__)
        self.assertEqual(ah.store_hook_failures(facts), [])

    def test_a_same_name_invoker_of_the_hook_in_another_schema_is_admitted(self):
        facts = exact_facts()
        facts["functions"].append({**_fn(facts, HOOK), "oid": 90197, "schema": "reporting",
                                   "secdef": False, "owner": APPLIER,
                                   "src": b" BEGIN RETURN NULL; END ".hex()})
        facts["owners"][f"reporting.{HOOK}()"] = {"owner": APPLIER, "reach": []}
        self.assertEqual(ah.store_hook_failures(facts), [])

    def test_each_negative_is_refused_naming_its_condition(self):
        self.assertEqual(len({c for c, _m, _w in NEGATIVES}), len(NEGATIVES))
        for case, mutate, condition in NEGATIVES:
            with self.subTest(case=case):
                facts = exact_facts()
                mutate(facts)
                failures = ah.store_hook_failures(facts)
                self.assertTrue(any(condition in x for x in failures),
                                f"refusal must name {condition!r}; got {failures}")

    def test_the_module_constants_equal_worker_4850s_derivation_from_0129(self):
        self.assertEqual(ah.STORE_MIGRATION, "0129_notification_activation_store.sql")
        self.assertEqual(ah.STORE_MIGRATION_SHA256, DERIVED_MIGRATION_SHA256)
        self.assertEqual((HOOK, INV, REG), ("invalidate_owned_source",
                                            "spine_activation_invalidator",
                                            "spine_activation_registrar"))
        self.assertEqual(ah.STORE_COUNTERS, ("activation.global_source_epoch",
                                             "activation.campus_control"))
        self.assertEqual(set(ah.STORE_FUNCTIONS), set(DERIVED_BODIES))
        for name, (definer, size, digest) in DERIVED_BODIES.items():
            d, body = ah.STORE_FUNCTIONS[name]
            b = body.encode("utf-8")
            self.assertEqual((d, len(b), hashlib.sha256(b).hexdigest()),
                             (definer, size, digest), name)
        # ponytail: ", " is PostgreSQL's proconfig spelling of a list setting;
        # the item list is from the bytes, the spelling is observed natively
        # only once 0129 is in the tree (NativeGateTest's present branch).
        self.assertEqual(ah.STORE_CONFIG, ["search_path=" + ", ".join(DERIVED_SEARCH_PATH)])
        for label, (count, digest) in DERIVED_SETS.items():
            rows = _canon(label)
            self.assertEqual((len(rows), _digest(rows)), (count, digest),
                             f"{label}: {json.dumps(sorted(rows, key=json.dumps))}")

    # ── main() composition, docker and psql mocked ──────────────────────────
    def _main(self, definers, facts=None, *, store=None, frozen=None):
        """Run the harness's main() with docker and psql mocked. `store`:
        None = 0129 absent; else the bytes of a stand-in 0129 in a temp tree.
        `frozen` replaces STORE_MIGRATION_SHA256: the one module constant the
        composition tests replace, because 0129's bytes are not in this tree."""
        facts = facts or exact_facts()
        seen = []

        def psql(sql, **_kw):
            seen.append(sql)
            if _SENTINEL in sql:
                raise _Reached
            if "WHERE p.prosecdef" in sql:
                return definers if isinstance(definers, str) else json.dumps(definers)
            if "q92_default_acl_probe" in sql:
                return json.dumps(facts["default_execute"])
            if "'functions'" in sql:
                if isinstance(facts, str):
                    return facts
                return json.dumps({k: v for k, v in facts.items() if k != "default_execute"})
            if "proname='current_tenant'" in sql:
                return f"{ah.ANCHOR_BODY} | {ah.ANCHOR_CONFIG} | false"
            if "proname='current_setting'" in sql:
                return "internal"
            return ""

        ok = subprocess.CompletedProcess([], 0, b"", b"")
        patches = [mock.patch.object(ah, "run", lambda *a, **k: ok),
                   mock.patch.object(ah, "psql", psql),
                   mock.patch.object(ah, "MIGRATIONS", [])]
        if store is not None:
            root = pathlib.Path(self.enterContext(tempfile.TemporaryDirectory()))
            (root / "migrations").mkdir()
            path = root / "migrations" / ah.STORE_MIGRATION
            path.write_bytes(store)
            patches += [mock.patch.object(ah, "ROOT", root),
                        mock.patch.object(ah, "MIGRATIONS", [path])]
        if frozen is not None:
            patches.append(mock.patch.object(ah, "STORE_MIGRATION_SHA256", frozen))
        out = io.StringIO()
        with contextlib.ExitStack() as stack:
            for p in patches:
                stack.enter_context(p)
            stack.enter_context(contextlib.redirect_stdout(out))
            try:
                rc = ah.main()
            except _Reached:
                rc = _REACHED
        return rc, out.getvalue(), seen

    def _present(self, definers, facts=None):
        stand_in = b"-- a stand-in for 0129, whose bytes are not in this tree\n"
        return self._main(definers, facts, store=stand_in,
                          frozen=hashlib.sha256(stand_in).hexdigest())

    def test_0129_absent_the_exception_is_inert(self):
        rc, out, seen = self._main([])
        self.assertEqual(rc, _REACHED, out)
        for definers in ([HOOK_DEFINER],
                         [_definer(1, "activation", "x"), _definer(2, "public", "y"),
                          _definer(3, "reporting", "z")]):
            rc, out, seen = self._main(definers)
            self.assertEqual(rc, 1, out)
            names = [f"{d['schema']}.{d['name']}" for d in definers]
            self.assertIn(f"{_OLD} {names}", out)
            self.assertFalse(any("'functions'" in s for s in seen),
                             "0129 absent: no Q92 R2 catalogue query may run")

    def test_a_changed_0129_is_refused_before_anything_is_applied(self):
        rc, out, seen = self._main([HOOK_DEFINER], store=b"-- not the frozen 0129\n")
        self.assertEqual(rc, 1, out)
        self.assertIn(f"is not the frozen source the Q92 R2 definer exception was "
                      f"reviewed against (sha256 {DERIVED_MIGRATION_SHA256})", out)
        self.assertEqual(seen, [])

    def test_0129_present_admits_the_exact_oid_and_the_gate_goes_on(self):
        rc, out, _ = self._present([HOOK_DEFINER])
        self.assertEqual(rc, _REACHED, out)
        self.assertIn(f"admitted exactly one, {HOOK_SIG} RETURNS pg_catalog.trigger, "
                      f"oid {FN_OID[HOOK]}, owner {INV}, body sha256 "
                      f"{DERIVED_BODIES[HOOK][2]} ({DERIVED_BODIES[HOOK][1]} B)", out)
        # …and, on the next line, the predicted values for the first native run.
        m = re.search(r"^  native values to confirm: hook proconfig (\[.*?\]); regprocedure "
                      r"(\S+); CHECK texts (\[.*?\]); format_type (\[.*?\]); "
                      r"FK target/enforced/validated (\[.*\])$", out, re.M)
        self.assertIsNotNone(m, out)
        config, reg, checks, types, fks = (m.group(2) if i == 2 else ast.literal_eval(m.group(i))
                                           for i in range(1, 6))
        self.assertEqual(config, ["search_path=" + ", ".join(DERIVED_SEARCH_PATH)])
        self.assertEqual(reg, DERIVED_REGPROCEDURE)
        self.assertEqual(sorted(checks), sorted(OBSERVED_CHECKS))
        self.assertEqual(sorted(types), sorted(OBSERVED_TYPES))
        self.assertEqual(sorted(fks), [("activation.notice_acts", True, True),
                                       ("spine.tenants", True, True)])

    def test_0129_present_no_other_definer_rides_the_exception(self):
        for schema in ("activation", "public", "reporting"):
            with self.subTest(schema=schema):
                rc, out, _ = self._present([HOOK_DEFINER, _definer(91000, schema, "side_door")])
                self.assertEqual(rc, 1, out)
                self.assertIn(f"{_OLD} ['{schema}.side_door']", out)
        with self.subTest(case="same-named definer in public"):
            facts = exact_facts()
            facts["functions"].append({**_fn(facts, HOOK), "oid": 91001, "schema": "public"})
            rc, out, _ = self._present([HOOK_DEFINER, _definer(91001, "public", HOOK)], facts)
            self.assertEqual(rc, 1, out)
            self.assertIn(f"{D1} must exist exactly once", out)

    def test_0129_present_a_name_match_without_the_oid_is_refused(self):
        rc, out, _ = self._present([{**HOOK_DEFINER, "oid": 99999}])
        self.assertEqual(rc, 1, out)
        self.assertIn(f"{_OLD} ['activation.{HOOK}']", out)

    def test_0129_present_requires_the_hook_even_with_no_definer(self):
        facts = exact_facts()
        facts["functions"].remove(_fn(facts, HOOK))
        rc, out, _ = self._present([], facts)
        self.assertEqual(rc, 1, out)
        self.assertIn(f"{D1} must exist exactly once", out)

    def test_0129_present_an_evaluation_error_is_refused_as_an_error(self):
        facts = exact_facts()
        del facts["owned"]
        rc, out, _ = self._present([HOOK_DEFINER], facts)
        self.assertEqual(rc, 1, out)
        self.assertIn(_ERROR, out)

    def test_a_malformed_census_answer_is_refused_as_an_error(self):
        for case, run in (("0129 present, the facts answer",
                           lambda: self._present([HOOK_DEFINER], "not json")),
                          ("0129 absent, the definer census", lambda: self._main("not json"))):
            with self.subTest(case=case):
                rc, out, _ = run()
                self.assertEqual(rc, 1, out)
                self.assertIn(_ERROR, out)


class NativeGateTest(unittest.TestCase):
    """The harness's own main() on real PostgreSQL, up to its definer step."""

    # ponytail: the present branch asserts admission only. The actual-role
    # negatives of proposal :131 (direct hook call, runtime counter writes,
    # wrong caller or tenant) need 0129 applied, so they are owed here once
    # 0129 is in the tree; until then they are not witnessed anywhere.

    THROWAWAY = "spine.q92_witness_throwaway"

    def _gate(self, throwaway: bool):
        real, seen, out = ah.psql, [], io.StringIO()

        def psql(sql, **kw):
            seen.append(sql)
            if _SENTINEL in sql:
                raise _Reached
            if throwaway and "WHERE p.prosecdef" in sql:
                real(f"CREATE FUNCTION {self.THROWAWAY}() RETURNS integer "
                     "LANGUAGE sql SECURITY DEFINER AS 'SELECT 1';")
                try:
                    return real(sql, **kw)
                finally:
                    real(f"DROP FUNCTION {self.THROWAWAY}();")
            return real(sql, **kw)

        # main() starts, uses and (in its own `finally`) removes the container.
        with mock.patch.object(ah, "CONTAINER", db_util.CONTAINER), \
                mock.patch.object(ah, "psql", psql), contextlib.redirect_stdout(out):
            try:
                rc = ah.main()
            except _Reached:
                rc = _REACHED
            except SystemExit as exc:
                rc = f"stopped before the definer step: {exc}"
        return rc, out.getvalue(), seen

    def test_the_definer_step_on_the_tree_it_runs_in(self):
        info = subprocess.run(["docker", "info"], capture_output=True, timeout=30)
        self.assertEqual(info.returncode, 0,
                         "RED, not a skip: the Docker daemon is unavailable, so the native "
                         f"Q92 R2 witness did not run: {info.stderr.decode()[-300:]}")
        self.assertTrue(db_util.CONTAINER.startswith("spine-intake-test-pg"),
                        db_util.CONTAINER)
        store_file = ah.ROOT / "migrations" / ah.STORE_MIGRATION
        store = store_file.exists()
        branch = ("0129 PRESENT: the exact hook must be admitted natively" if store else
                  "0129 ABSENT (today's main): the exception must be inert")
        print(f"\nnative branch: {branch}; container {db_util.CONTAINER}")
        if store:
            self.assertEqual(hashlib.sha256(store_file.read_bytes()).hexdigest(),
                             DERIVED_MIGRATION_SHA256)
        # ponytail: two full applies, because the step is inline in main();
        # one apply serves both runs once the step is a callable in the harness.
        rc, out, seen = self._gate(throwaway=False)
        self.assertEqual(rc, _REACHED, out[-2000:])
        self.assertEqual(any("'functions'" in s for s in seen), store, branch)
        if store:
            self.assertIn(f"• definer: admitted exactly one, {HOOK_SIG} RETURNS "
                          f"pg_catalog.trigger", out)
            self.assertIn("  native values to confirm: hook proconfig", out)
        else:
            self.assertNotIn("admitted exactly one", out)
        rc, out, _ = self._gate(throwaway=True)
        self.assertEqual(rc, 1, out[-2000:])
        self.assertIn(f"{_OLD} ['{self.THROWAWAY}']", out)


if __name__ == "__main__":
    unittest.main()
