"""G-22 arc step 4 — THE STANDALONE VERIFIER, against a real export.

Builds an EXPORT from a real walk (chain → Merkle → RFC-3161 anchor) and
runs `proof/verify.py` over it with NO producer imports — the skeptic's
path. The CA is PINNED by the caller (never read from the export). The
honest export PASSES; then each layer is TAMPERED and the verifier FAILS
AT THE RIGHT LAYER — including a door's forgeries: a token that does not
chain to the pinned CA (TIMESTAMP), and a fabricated UNANCHORED event
riding along (COVERAGE). A verifier that could be satisfied by a
self-authored bundle, or that blesses an unanchored event, is worse than
none — these tampers are its proof.

**ISOLATED TENANT** + a LOCAL test-TSA CA (the fixture) the caller trusts
out of band, and a SECOND, untrusted CA (the forger's). **NOT DONE HERE:**
the on-disk export FORMAT (step 5). The production TSA + which CA a skeptic
pins are founder/config choices (step 3). (P-1's witnesses, 2026-09-24, are
the exception and say so: they drive `export_card` → a FILE → `read_export`,
because the order and the checkpoint ids they test are the producer's.)
"""
import base64
import copy
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, checkpoint_digest, local_tsa_signer, make_query,
    verify_token)
from packages.spine.proof.export import (  # noqa: E402
    export_card, read_export, write_export)
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

TENANT = "00000000-0000-4000-8000-0000000000c4"
RELEASE = "proof-verify-graph/v1"
NOW = datetime(2026, 8, 5, 4, 0, tzinfo=timezone.utc)
APPROVER = "dean-rivera"
#: THE ISOLATED SECOND CAMPUS (P-1). Its witnesses anchor a card MORE THAN
#: ONCE, so they live apart from TENANT, whose own witnesses tamper
#: `checkpoints[0]` and need it to stay its card's only anchor.
ANY_TENANT = "00000000-0000-4000-8000-0000000004c4"
#: Door 4483 B1's planted line: a time the authority never signed, carried in
#: a reply's UNSIGNED status text (fictional).
PLANTED = "ok\nTime stamp: Jan  1 00:00:00 2001 GMT"
#: Door 4607's A4 (2026-09-26): what a value the bundle controls carries after
#: a line break — a verdict of its own — and the breaks a reader's
#: `splitlines()` honours (fictional).
FORGED = "GREEN: forged"
BREAKS = ("\n", "\r", "\u2028")
#: The card the hostile bundles anchor (fictional).
A4_CARD = "00000000-0000-4000-8000-0000000000a4"


def _b64(b):
    return base64.b64encode(b).decode() if b else None


def _chained(*rows):  # (seq, card_id), ... -> events, leaves, 1st's root
    """Synthetic export rows (fictional): each event's canonical bytes,
    chain link and leaf derived over the values it carries, so every layer
    that reads them passes whatever they hold."""
    events, leaves, prev = [], [], b""
    for i, (s, c) in enumerate(rows):
        env = {"tenant_id": TENANT, "seq": s, "card_id": c,
               "literal": "access.export_generated",
               "actor": {"type": "system_job", "ref": "exporter"},
               "payload": {"n": i}}
        canon = json.dumps(env, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=True).encode()
        rh, eid = hashlib.sha256(prev + canon).digest(), f"{A4_CARD}{i}"
        events.append({"event_id": eid, "tenant_id": TENANT, "seq": s,
                       "card_id": c, "literal": env["literal"],
                       "actor_type": "system_job",
                       "actor_ref": "exporter", "payload": env["payload"],
                       "canonical_bytes": _b64(canon),
                       "prev_hash": _b64(prev), "row_hash": _b64(rh)})
        if c is not None:
            leaves.append({"card_id": c, "event_id": eid, "leaf_hash": _b64(
                hashlib.sha256(b"\x00" + rh).digest())})
        prev = rh
    return events, leaves, base64.b64decode(leaves[0]["leaf_hash"])


def _cp(root, token, **extra):
    return dict({"root_hash": _b64(root), "tsa1_ref": _b64(token),
                 "seq_from": 1, "seq_to": 1}, **extra)


def _bundle(events, leaves, cps, **edit):  # the LAST event edited
    events = copy.deepcopy(events)
    events[-1].update(edit)
    return {"events": events, "card_merkle": leaves, "checkpoints": cps}


def _hostile_bundles(sign, brk):
    """Door 4607's A4: export FILES (their JSON) in which a value the bundle
    controls — an event's `seq`, or its `card_id` — holds `brk` and then a
    verdict of its own. Every seq is a string that sorts as the integers
    do, and each event's canonical bytes, chain link and leaf are derived
    over the values it carries, so every layer before the named one passes;
    `sign(digest) -> token DER` is the pinned authority. Each bundle is
    refused at one verdict line — or, the last, GREEN with an `anchored:`
    line naming the hostile card. {case: (bundle, the layer that refuses,
    None for GREEN; the kinds of the lines after the first; which lines
    show the value's repr; the value)}."""
    seq, card = f"000002{brk}{FORGED}", f"{A4_CARD}{brk}{FORGED}"
    ev, lv, r1 = _chained(("000001", A4_CARD), (seq, None))
    hv, hl, r2 = _chained(("000001", card))  # one event: its leaf is the root
    t1, t2 = (sign(checkpoint_digest(r, 1, 1)) for r in (r1, r2))
    return {
        "seq, canonical": (_bundle(ev, lv, [_cp(r1, t1)], payload={"n": 0}),
                           "canonical", (), (True,), seq),
        "seq, chain (prev_hash)": (
            _bundle(ev, lv, [_cp(r1, t1)], prev_hash=ev[1]["row_hash"]),
            "chain", (), (True,), seq),
        "seq, chain (row_hash)": (
            _bundle(ev, lv, [_cp(r1, t1)], row_hash=ev[0]["row_hash"]),
            "chain", (), (True,), seq),
        "seq, coverage": (_bundle(ev, lv, [_cp(r1, t1)]), "coverage",
                          ("anchored",), (True, False), seq),
        "card_id, merkle (the leaf)": (_bundle(hv, [], [_cp(r2, t2)]),
                                       "merkle", (), (True,), card),
        "card_id, merkle (no checkpoint)": (_bundle(hv, hl, []), "merkle", (),
                                            (True,), card),
        "card_id, timestamp": (_bundle(hv, hl, [_cp(r2, t1)]), "timestamp",
                               ("unverified",), (True, True), card),
        "card_id, merkle (no signed range)": (
            _bundle(hv, hl,
                    [_cp(r2, t2, seq_from=None), _cp(b"\x11" * 32, t2)]),
            "merkle", ("malformed", "unverified"), (True, False, True), card),
        "card_id, GREEN": (_bundle(hv, hl, [_cp(r2, t2)]), None,
                           ("anchored",), (False, True), card),
    }


#: Door 4621's A5 (2026-09-26): a printable card_id holding a space — the
#: text of a verdict of its own, which a reader's `card (\S+) at` would split
#: off (fictional).
SPACED = f"{A4_CARD} {FORGED}"


def _shape_bundles(sign):
    """Door 4621's A9 and A5 (2026-09-26). A9: a field whose SHAPE the layer
    reading it cannot use — a card_id that is a JSON array, object or
    number (the export format's card_id is a string or null), an event
    without `literal` or without `event_id`, a leaf keyed by an array — was
    a stack trace in both verifiers and no verdict line, or (the number)
    GREEN; now each is that layer's refusal, one line. A5: a card_id is
    printed bare only when it is a UUID's text, so one holding a space, or
    a UUID and a trailing newline, is quoted, in a RED and in a GREEN, and
    the UUID stays bare. Every other value is derived over what the rows
    carry, so each layer before the named one passes. {case: (bundle, the
    layer that refuses, None for GREEN; the kinds of the lines after the
    first; the texts the verdict must show)}."""
    out = {}
    for name, card, shown in (
            ("a UUID card_id", A4_CARD, A4_CARD),
            ("a card_id holding a space", SPACED, repr(SPACED)),
            ("a UUID card_id and a trailing newline", A4_CARD + "\n",
             repr(A4_CARD + "\n"))):
        ev, lv, root = _chained((1, card))
        token = sign(checkpoint_digest(root, 1, 1))
        out[f"{name}, RED"] = (_bundle(ev, lv, []), "merkle", (),
                               (f"card {shown}",))
        out[f"{name}, GREEN"] = (_bundle(ev, lv, [_cp(root, token)]), None,
                                 ("anchored",),
                                 (f"anchored: card {shown} at ",))
    for name, card in (("a JSON array", [A4_CARD, FORGED]),
                       ("a JSON object", {"card": A4_CARD}),
                       ("a JSON number", 4)):
        ev, lv, root = _chained((1, card))
        out[f"a card_id that is {name}"] = (
            _bundle(ev, lv, [_cp(root, sign(checkpoint_digest(root, 1, 1)))]),
            "merkle", (), ("event seq 1", "[card_id] not a string"))
    ev, lv, root = _chained((1, A4_CARD))
    good = [_cp(root, sign(checkpoint_digest(root, 1, 1)))]
    no_literal, no_event_id = _bundle(ev, lv, good), _bundle(ev, lv, good)
    del no_literal["events"][-1]["literal"]
    del no_event_id["events"][-1]["event_id"]
    out["an event without literal"] = (no_literal, "canonical", (),
                                       ("event seq 1", "[literal] missing"))
    out["an event without event_id"] = (no_event_id, "merkle", (),
                                        (f"card {A4_CARD}", "leaf"))
    out["a leaf keyed by a JSON array"] = (
        _bundle(ev, [dict(lv[0], card_id=[A4_CARD])], good), "merkle", (),
        (f"card {A4_CARD}", "leaf"))
    return out


#: Door 4624's A1 (2026-09-26): the refusal of a bundle nested past the
#: format's cap, in both verifiers' words (the CLI's after `UNUSABLE: `).
TOO_DEEP = ("the bundle cannot be read (it nests more than 100 arrays and "
            "objects deep)")
#: Door 4624's A2: a checkpoint's name, a UUID's text and one holding a space
#: and the text of a verdict of its own (fictional).
CP_ID = "00000000-0000-4000-8000-0000000000c9"
SPACED_CP = f"{CP_ID} {FORGED}"


def _deep_file(sign, depth):
    """Door 4624's A1: an export FILE's text nested `depth` deep — its one
    event's `payload` (any JSON value) an array nested `depth - 3` deep
    inside the file's object, `events` and the event (fictional). Written
    as text, because `json.dumps` itself recurses and refuses such a depth
    on some interpreters; the canonical bytes are the payload's before, so
    a verifier that reads the file at all says RED [canonical]."""
    ev, lv, root = _chained((1, A4_CARD))
    text = json.dumps(_bundle(ev, lv, [_cp(root, sign(checkpoint_digest(
        root, 1, 1)))], payload="DEEP"))
    return text.replace('"DEEP"', "[" * (depth - 3) + "]" * (depth - 3))


def _typed_bundles(sign):
    """Door 4624's A5, A2, A6 and A4 (2026-09-26). A5: the `events[]`
    table's types were enforced for `card_id` and `event_id` alone — a
    `tenant_id`, `literal` or `actor_type` that is not a string, or an
    `actor_ref` that is neither a string nor null, verified GREEN when the
    canonical bytes were derived over it; now each is RED at CANONICAL, one
    line (a null `actor_ref`, which the table allows, stays GREEN). A2: a
    `checkpoint_id` was printed bare whenever it was printable, so one
    holding a space ran its text into the line; now it is bare only as a
    UUID's text, as a `card_id` is, in a GREEN and a RED. A6: an event
    without `event_id`, or with one that is not a string, was refused for
    the leaf without naming the field; now the refusal names it. A4: an
    event without `seq`, or seqs the sort cannot order, RAISED in-tree where
    the CLI said one UNUSABLE line; now both say that line. Every hash is
    derived over what the rows carry, so each layer before the named one
    passes. {case: (bundle, the layer that refuses — None for GREEN,
    `unusable` for the CLI's exit 2; the kinds of the lines after the
    first; the texts the verdict must show)}."""
    def one(field=None, value=None, cp_id=None, signed=(1, 1)):
        ev, lv, root = _chained((1, A4_CARD))
        e = ev[0]
        if field:
            e[field] = value
            canon = json.dumps({
                "tenant_id": e["tenant_id"], "seq": 1, "card_id": A4_CARD,
                "literal": e["literal"], "payload": e["payload"],
                "actor": {"type": e["actor_type"], "ref": e["actor_ref"]}},
                sort_keys=True, separators=(",", ":"),
                ensure_ascii=True).encode()
            rh = hashlib.sha256(canon).digest()
            root = hashlib.sha256(b"\x00" + rh).digest()
            e.update(canonical_bytes=_b64(canon), row_hash=_b64(rh))
            lv[0]["leaf_hash"] = _b64(root)
        cp = _cp(root, sign(checkpoint_digest(root, *signed)))
        if cp_id:
            cp["checkpoint_id"] = cp_id
        return {"events": ev, "card_merkle": lv, "checkpoints": [cp]}
    out = {}
    for name, field, value in (
            ("a tenant_id that is a JSON array", "tenant_id", [TENANT]),
            ("a tenant_id that is null", "tenant_id", None),
            ("a literal that is a JSON array", "literal", ["x.y"]),
            ("an actor_type that is a JSON object", "actor_type", {"t": 1}),
            ("an actor_ref that is a JSON number", "actor_ref", 7)):
        out[name] = (one(field, value), "canonical", (),
                     ("event seq 1", f"[{field}] not a string"))
    out["an actor_ref that is null"] = (one("actor_ref", None), None,
                                        ("anchored",),
                                        (f"anchored: card {A4_CARD} at ",))
    for name, cp_id, shown in (
            ("a UUID checkpoint_id", CP_ID, CP_ID),
            ("a checkpoint_id holding a space", SPACED_CP, repr(SPACED_CP))):
        out[f"{name}, GREEN"] = (one(cp_id=cp_id), None, ("anchored",),
                                 (f"(checkpoint {shown})",))
        out[f"{name}, RED"] = (
            one(cp_id=cp_id, signed=(1, 2)), "timestamp", ("unverified",),
            (f"unverified: checkpoint {shown} [timestamp]",))
    no_id, number_id, no_seq = one(), one(), one()
    del no_id["events"][0]["event_id"], no_seq["events"][0]["seq"]
    number_id["events"][0]["event_id"] = 7
    number_id["card_merkle"][0]["event_id"] = 7
    out["an event without event_id"] = (
        no_id, "merkle", (),
        (f"card {A4_CARD}", "leaf", "(event seq 1: [event_id] missing)"))
    out["an event_id that is a JSON number"] = (
        number_id, "merkle", (),
        (f"card {A4_CARD}", "leaf", "(event seq 1: [event_id] not a string)"))
    out["an event without seq"] = (no_seq, "unusable", (),
                                   ("the bundle cannot be read (KeyError: "
                                    "'seq')",))
    for name, seqs in (("a seq beside one of another type", (1, "2")),
                       ("two seqs that are JSON objects",
                        ({"n": 1}, {"n": 2}))):
        ev, lv, root = _chained(*((s, A4_CARD) for s in seqs))
        out[name] = (_bundle(ev, lv, [_cp(root, sign(checkpoint_digest(
            root, 1, 1)))]), "unusable", (),
            ("the bundle cannot be read (TypeError: '<' not supported",))
    return out


#: Door 4628's A8: the second card of `_percard_bundle` (fictional).
A8_CARD = "00000000-0000-4000-8000-0000000000b8"


def _percard_bundle():
    """Door 4628's A8 (2026-09-26), the door's bundle: seqs `[1, "x"]`,
    `[NaN]` and `[1, 5]` in chain order, the first and third on one card.
    The first sort orders the three without comparing the first with the
    third (NaN is neither less nor greater than 1); a card's own sort of its
    two compared them and raised `TypeError`. NaN is not JSON, but Python's
    `json` writes and reads it, so the FILE carries `[NaN]`. Every hash is
    derived over what the rows carry; the bundle has no leaves and no
    checkpoints, so a verifier that orders it says RED [merkle] for the
    first card's leaf, on one line."""
    ev, _, _ = _chained(([1, "x"], A4_CARD), ([float("nan")], A8_CARD),
                        ([1, 5], A4_CARD))
    return {"events": ev, "card_merkle": [], "checkpoints": []}


def _restatus(reply_der: bytes, text: str) -> bytes:
    """Door 4483 B1's forgery shape: `reply_der`'s SIGNED TimeStampToken kept
    byte for byte, its UNSIGNED PKIStatusInfo replaced by `granted` plus a
    statusString carrying `text` (DER by hand, as the door built it)."""
    def span(i):  # (value start, end) of the DER element at i
        n, j = reply_der[i + 1], i + 2
        if n & 0x80:
            k = n & 0x7F
            n, j = int.from_bytes(reply_der[j:j + k], "big"), j + k
        return j, j + n

    def der(tag, value):
        n = len(value)
        if n < 0x80:
            return bytes([tag, n]) + value
        size = n.to_bytes((n.bit_length() + 7) // 8, "big")
        return bytes([tag, 0x80 | len(size)]) + size + value

    body, end = span(0)
    status_end = span(body)[1]
    status = der(0x30, b"\x02\x01\x00" + der(0x30, der(0x0C, text.encode())))
    return der(0x30, status + reply_der[status_end:end])


def _generate_local_tsa(d):
    def run(*args):
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=d, timeout=30)
    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", "1", "-nodes", "-subj", "/CN=Verify TSA CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj", "/CN=Verify TSA")
    with open(os.path.join(d, "ext.cnf"), "w") as f:
        f.write("[ext]\nextendedKeyUsage=critical,timeStamping\n")
    run("x509", "-req", "-in", "tsa.csr", "-CA", "ca.crt", "-CAkey", "ca.key",
        "-CAcreateserial", "-out", "tsa.crt", "-days", "1",
        "-extfile", "ext.cnf", "-extensions", "ext")
    with open(os.path.join(d, "tsa.cnf"), "w") as f:
        f.write("[tsa]\nserial=./serial\ncrypto_device=builtin\n"
                "signer_cert=./tsa.crt\ncerts=./ca.crt\nsigner_key=./tsa.key\n"
                "signer_digest=sha256\ndefault_policy=1.2.3.4.1\n"
                "digests=sha256\naccuracy=secs:1\nclock_precision_digits=0\n"
                "ordering=yes\ntsa_name=yes\ness_cert_id_chain=no\n")
    with open(os.path.join(d, "serial"), "w") as f:
        f.write("01\n")


class ProofVerify(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'proof-verify','Proof Verify College',"
                "true) ON CONFLICT DO NOTHING", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (G-22 step 4)',"
                "'2026-08-05','the proof-verify campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (TENANT, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"pv"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,'space-pv-1','space','Verify "
                "Hall','asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (TENANT, RELEASE, cls.ontology))
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-verify-tsa-")
        _generate_local_tsa(cls.tsa_dir)
        with open(os.path.join(cls.tsa_dir, "ca.crt"), "rb") as f:
            cls.trusted_ca = f.read()
        # A SECOND, UNTRUSTED CA — the forger's. A token chaining only to
        # this must be rejected when the caller pins the real CA.
        cls.other_dir = tempfile.mkdtemp(prefix="libration-other-ca-")
        subprocess.run(
            ["openssl", "req", "-x509", "-newkey", "rsa:2048", "-keyout",
             "o.key", "-out", "o.crt", "-days", "1", "-nodes", "-subj",
             "/CN=Some Other CA"],
            check=True, capture_output=True, cwd=cls.other_dir, timeout=30)
        with open(os.path.join(cls.other_dir, "o.crt"), "rb") as f:
            cls.other_ca = f.read()
        # A SECOND, WORKING AUTHORITY (P-1) — its tokens are valid, under
        # ITS OWN CA; the caller pins the first one's.
        cls.foreign_dir = tempfile.mkdtemp(prefix="libration-foreign-tsa-")
        _generate_local_tsa(cls.foreign_dir)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        shutil.rmtree(cls.other_dir, ignore_errors=True)
        shutil.rmtree(cls.foreign_dir, ignore_errors=True)

    def _walk(self):
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (TENANT,))
            card = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-pv-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (TENANT, f"pv-{card[:8]}-{i}", NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            self.conn, tenant_id=TENANT, card_id=card,
            entities=["space-pv-1"], owner_ref="ops-lead", now=NOW)
        record_approval(self.conn, tenant_id=TENANT,
                        notice_id=drafted["notice_id"], approver_ref=APPROVER,
                        reason="the outage affects Verify Hall")
        return card

    def _build_export(self):
        card = self._walk()
        fold_staging(self.conn, tenant_id=TENANT)
        checkpoint_card(self.conn, tenant_id=TENANT, card_id=card,
                        sign=local_tsa_signer(self.tsa_dir))
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT event_id, tenant_id, seq, card_id, literal, "
                "actor_type, actor_ref, payload, canonical_bytes, prev_hash, "
                "row_hash FROM spine.events WHERE tenant_id = %s ORDER BY seq",
                (TENANT,))
            events = []
            for (eid, tid, seq, cid, lit, at, ar, payload, canon,
                 prev, rh) in cur.fetchall():
                events.append({
                    "event_id": str(eid), "tenant_id": str(tid), "seq": seq,
                    "card_id": str(cid) if cid is not None else None,
                    "literal": lit, "actor_type": at, "actor_ref": ar,
                    "payload": payload, "canonical_bytes": bytes(canon),
                    "prev_hash": bytes(prev) if prev is not None else None,
                    "row_hash": bytes(rh),
                })
            cur.execute("SELECT card_id, event_id, leaf_hash FROM "
                        "spine.card_merkle WHERE tenant_id = %s", (TENANT,))
            card_merkle = [{"card_id": str(c), "event_id": str(e),
                            "leaf_hash": bytes(le)} for c, e, le in cur.fetchall()]
            cur.execute("SELECT root_hash, tsa1_ref, seq_from, seq_to FROM "
                        "spine.checkpoints WHERE tenant_id = %s", (TENANT,))
            checkpoints = [{"root_hash": bytes(r), "tsa1_ref": t,
                            "seq_from": sf, "seq_to": st}
                           for r, t, sf, st in cur.fetchall()]
        return {"events": events, "card_merkle": card_merkle,
                "checkpoints": checkpoints}

    def _head(self, export):
        """The pinned head a skeptic obtains out of band (D-141): the
        highest-seq event's seq + row_hash. Bound by the chain, so it is
        unforgeable; the verifier refuses any bundle that does not reach
        it."""
        tip = max(export["events"], key=lambda e: e["seq"])
        return {"seq": tip["seq"], "row_hash": tip["row_hash"]}

    def test_a_MID_CHAIN_WINDOW_cannot_prove_its_own_prefix(self):
        """**THE GENESIS-ROOTING LEG, WHICH THE MODULE CLAIMS IN TWO
        PLACES AND NOTHING WITNESSED.** `verify.py`'s header and layer
        (b)'s own comment both say it: *"The export must be GENESIS-ROOTED
        (the first event's `prev_hash` NULL) — a window that starts
        mid-chain cannot prove its own prefix and fails here honestly."*
        Measured 2026-08-14: seeding the chain walk from the first event's
        own `prev_hash` instead of `b""` — i.e. accepting ANY prefix —
        left `test_a_real_export_VERIFIES_and_every_forgery_FAILS` GREEN.
        Every tamper it drives (payload, row_hash, root, token, foreign
        CA, unanchored event, no checkpoint) leaves the export
        genesis-rooted, so the leg had no witness.

        **WHY IT MATTERS MORE THAN A MISSING ASSERTION.** A window is how
        a partial record is passed off as a whole one: hand a skeptic
        events 40→60 and every hash in it chains, every leaf matches,
        every token verifies. Without this leg `ok=True` would mean "these
        twenty events are internally consistent" while READING as "this is
        the record" — the export could omit the approval that authorized
        a send, or the correction that followed it, and still verify
        green. That is presumed shown as confirmed, in the one artifact
        whose entire job is to be doubted.

        THE ISOLATION: the honest export verifies first, then the ONLY
        change is dropping event one. The verdict asserted is the LAYER —
        `chain`, with genesis named in the detail — because a window that
        merely fails *somewhere* is what the mutation still produced
        (`merkle`, on the shortened card): a shorter card recomputes a
        different root. Naming the layer is what makes this bite the leg
        it is about rather than the first thing that happens to break.

        **⚠ THE SHAPE THIS WITNESS DRIVES IS NOT THE ONE THAT GOES GREEN,
        AND THE FIRST VERSION OF THIS DOCSTRING OVERSTATED IT (the door's
        F3, 2026-08-14).** Dropping event one out of a SINGLE-card export
        shortens that card, so under the genesis mutant it still fails —
        at `merkle`, on the changed root. This test is a real
        discriminator (it asserts the LAYER, and `merkle != chain`), but
        the export that verifies `ok=True, failed_layer=None` under the
        mutant is CARD-ALIGNED: a multi-card export with the genesis card
        dropped WHOLE, so every retained card's root still matches its
        own checkpoint. That is the forgery that reads as a record, and
        it is held by
        `test_a_CARD_ALIGNED_WINDOW_omitting_a_WHOLE_CARD_verifies_NOTHING`
        below. The two are complementary: this one pins the layer, that
        one pins the green.
        """
        export = self._build_export()
        honest = verify_export(export, trusted_ca_pem=self.trusted_ca)
        self.assertTrue(honest.ok,
                        f"the fixture is not a valid export: {honest.detail}")
        self.assertGreater(len(export["events"]), 1,
                           "a one-event export cannot be windowed — this "
                           "witness would prove nothing")

        window = copy.deepcopy(export)
        window["events"] = sorted(window["events"],
                                  key=lambda e: e["seq"])[1:]
        r = verify_export(window, trusted_ca_pem=self.trusted_ca)
        self.assertEqual(
            r.failed_layer, "chain",
            "a MID-CHAIN WINDOW verified, or failed at a layer that is not "
            "the chain's: an export that cannot prove its own prefix must "
            f"fail at (b) and say so (got {r.failed_layer}/{r.detail})")
        self.assertIn("genesis-rooted", r.detail,
                      "the chain refused the window without naming WHY — a "
                      "skeptic reading this cannot tell a windowed export "
                      "from a tampered hash")

    def test_a_CARD_ALIGNED_WINDOW_omitting_a_WHOLE_CARD_verifies_NOTHING(
            self):
        """**THE SHAPE THAT ACTUALLY GOES GREEN WITHOUT GENESIS-ROOTING —
        the door's F3.** A window that cuts a card in half is caught by
        MERKLE for the wrong reason (a shortened card has a different
        root). A window cut ON A CARD BOUNDARY is not: every retained
        card's leaves, root, checkpoint and token are exactly as issued,
        the chain links perfectly from the survivors' own first
        `prev_hash`, and coverage is complete over what remains. Measured
        2026-08-14: with `prev = b""` seeded from `events[0]["prev_hash"]`
        instead, this export returns **`ok=True, failed_layer=None`**.

        WHAT SUCH A BUNDLE OMITS IS THE POINT: the genesis card here is a
        whole walk — `impact.assessed`, `notice.drafted`,
        `notice.approved`. A skeptic handed the window sees a green proof
        of a later card while the assessment that SET THE AUDIENCE and the
        named human's APPROVAL of the reach are simply not in it, and
        nothing in the bundle says anything is missing. That is presumed
        shown as confirmed in the one artifact whose entire job is to be
        doubted — and it is why the export must be genesis-rooted rather
        than merely internally consistent.

        THE ISOLATION: the honest two-card export verifies first; the ONLY
        change is removing the genesis card's events and its leaves. The
        LAYER and the REASON are both asserted, so a bundle that failed
        for some other cause would not satisfy this. The omitted card's
        CHECKPOINT is deliberately left in place and is inert — an
        unclaimed root is never read — and the tip's failure landing at
        `chain` rather than `merkle`/`coverage` is what proves it inert.

        RED-first (2026-08-14): under the genesis mutant `failed_layer`
        is `None` and the assertion reads `None != 'chain'`.
        """
        export = self._build_export()
        if len({e["card_id"] for e in export["events"] if e["card_id"]}) < 2:
            export = self._build_export()   # a SECOND anchored card
        honest = verify_export(export, trusted_ca_pem=self.trusted_ca)
        self.assertTrue(honest.ok,
                        f"the fixture is not a valid export: {honest.detail}")

        by_seq = sorted(export["events"], key=lambda e: e["seq"])
        genesis_card = by_seq[0]["card_id"]
        self.assertIsNotNone(genesis_card,
                             "the lowest-seq event is system-scoped — this "
                             "witness needs a CARD to drop whole")
        self.assertTrue(
            any(e["card_id"] not in (None, genesis_card) for e in by_seq),
            "the export carries only one card, so there is no card-aligned "
            "window to cut — this witness would prove nothing")

        window = copy.deepcopy(export)
        window["events"] = [e for e in window["events"]
                            if e["card_id"] != genesis_card]
        window["card_merkle"] = [m for m in window["card_merkle"]
                                 if m["card_id"] != genesis_card]
        r = verify_export(window, trusted_ca_pem=self.trusted_ca)
        self.assertEqual(
            r.failed_layer, "chain",
            "a CARD-ALIGNED window verified — a bundle that silently omits "
            "an entire walk (its assessment AND the named human's approval) "
            f"read as a whole record (got {r.failed_layer}/{r.detail})")
        self.assertIn("genesis-rooted", r.detail,
                      "the chain refused the window without naming WHY — a "
                      "skeptic cannot tell an omitted card from a tampered "
                      "hash")

    # ── D-141 / THE RECKONING'S BLOCKER: tail-truncation and the head ──
    def _two_card_export(self):
        export = self._build_export()
        if len({e["card_id"] for e in export["events"] if e["card_id"]}) < 2:
            export = self._build_export()  # a SECOND anchored card
        return export

    def _drop_tail_card(self, export):
        by_seq = sorted(export["events"], key=lambda e: e["seq"])
        tail = by_seq[-1]["card_id"]
        self.assertNotEqual(tail, by_seq[0]["card_id"], "need two cards")
        w = copy.deepcopy(export)
        w["events"] = [e for e in w["events"] if e["card_id"] != tail]
        w["card_merkle"] = [m for m in w["card_merkle"] if m["card_id"] != tail]
        return w

    def test_a_TAIL_card_drop_WITH_the_head_pinned_is_REFUSED(self):
        """A whole TRAILING card deleted leaves a validly genesis-rooted
        prefix — the chain cannot tell it from the complete record, the
        PINNED HEAD can. RED-first (pre-D-141): this verified ok=True,
        `failed_layer=None` (the reckoning nailed it live 2026-08-27)."""
        export = self._two_card_export()
        head = self._head(export)  # the TRUE head, pinned out of band
        self.assertTrue(verify_export(export, trusted_ca_pem=self.trusted_ca,
                                      expected_head=head).ok)
        window = self._drop_tail_card(export)
        r = verify_export(window, trusted_ca_pem=self.trusted_ca,
                          expected_head=head)
        self.assertEqual(r.failed_layer, "truncation",
                         f"a deleted trailing card verified under a pinned "
                         f"head (got {r.failed_layer}/{r.detail})")

    def test_a_TAIL_card_drop_with_NO_pin_passes_but_SAYS_SO(self):
        """The honest limit (the founder's ruling): without a pinned head a
        self-contained bundle CANNOT detect its own tail-truncation, so it
        passes — but the verdict names the gap and never claims a
        completeness it cannot prove."""
        window = self._drop_tail_card(self._two_card_export())
        r = verify_export(window, trusted_ca_pem=self.trusted_ca)  # no pin
        self.assertTrue(r.ok, r.detail)
        self.assertIn("HEAD NOT PINNED", r.detail)

    def test_the_signed_seq_range_is_unforgeable(self):
        """The token signs the root BOUND to its seq range (D-141), so
        relabelling seq_to in the bundle makes the token refuse — the head
        cannot be up-claimed."""
        e = copy.deepcopy(self._build_export())
        e["checkpoints"][0]["seq_to"] = e["checkpoints"][0]["seq_to"] + 1000
        r = verify_export(e, trusted_ca_pem=self.trusted_ca)
        self.assertEqual(r.failed_layer, "timestamp",
                         f"a relabelled seq range verified (got "
                         f"{r.failed_layer}/{r.detail})")

    def test_the_honest_export_WITH_the_head_pinned_is_GREEN(self):
        export = self._build_export()
        r = verify_export(export, trusted_ca_pem=self.trusted_ca,
                          expected_head=self._head(export))
        self.assertTrue(r.ok, r.detail)
        self.assertIn("head pinned and reached", r.detail)

    def test_an_export_of_ONLY_SYSTEM_EVENTS_says_it_ANCHORS_NOTHING(self):
        """**THE `if not verified_cards` FLOOR, WHICH I WRONGLY CALLED
        UNREACHABLE (the door's F2).** My annotation on the (P1-1)
        assertion said no isolating witness was possible. It is: an export
        carrying ONLY `card_id=NULL` system events — the exact shape
        `verify.py`'s header names as a LIMITATION — reaches it, because
        `cards` is empty, so the per-card loop never runs and
        `verified_cards` is empty.

        BOTH PATHS REFUSE, so the VERDICT was never in doubt; what the
        floor decides is the REASON A HUMAN READS. At tip:
        *"no checkpoint verified — the export anchors nothing, so it
        proves nothing"* — the truth. With the floor deleted the same
        export is refused as *"event seq 1 (card None) is covered by no
        verified checkpoint"*, which blames a single event for a bundle
        that anchors nothing at all. So this asserts the DETAIL, not the
        verdict — that is the whole of the isolation, and it is why a
        `assertFalse(...ok)` here would measure nothing.

        RED-first (2026-08-14): with the floor deleted the detail reads
        "covered by no verified checkpoint" and the `assertIn` fails.
        """
        envelope = {"tenant_id": TENANT, "seq": 1, "card_id": None,
                    "literal": "access.export_generated",
                    "actor": {"type": "system_job", "ref": "exporter"},
                    "payload": {"scope": "tenant"}}
        canon = json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=True).encode()
        export = {
            "events": [{"event_id": "aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa",
                        "tenant_id": TENANT, "seq": 1, "card_id": None,
                        "literal": "access.export_generated",
                        "actor_type": "system_job", "actor_ref": "exporter",
                        "payload": {"scope": "tenant"},
                        "canonical_bytes": canon, "prev_hash": None,
                        "row_hash": hashlib.sha256(canon).digest()}],
            "card_merkle": [], "checkpoints": []}
        r = verify_export(export, trusted_ca_pem=self.trusted_ca)
        self.assertEqual(r.failed_layer, "coverage",
                         f"a tenant-scoped export failed somewhere other "
                         f"than coverage ({r.failed_layer}/{r.detail})")
        self.assertIn(
            "anchors nothing", r.detail,
            "an export that anchors NOTHING was refused as though one "
            "event were uncovered — the reason a human reads blames the "
            "wrong thing, and the floor that states it is gone")

    def test_a_real_export_VERIFIES_and_every_forgery_FAILS(self):
        export = self._build_export()
        ca = self.trusted_ca

        # the honest export verifies, against the PINNED CA, every layer.
        r = verify_export(export, trusted_ca_pem=ca)
        self.assertTrue(r.ok, f"a real export failed to verify: {r.detail}")

        # (a) CANONICAL — a changed payload no longer produces the bytes.
        e = copy.deepcopy(export)
        e["events"][0]["payload"] = {"tampered": "yes"}
        self.assertEqual(verify_export(e, trusted_ca_pem=ca).failed_layer,
                         "canonical", "tampered payload not caught")

        # (b) CHAIN — a changed row_hash breaks sha256(prev‖canonical).
        e = copy.deepcopy(export)
        e["events"][-1]["row_hash"] = b"\x00" * 32
        self.assertEqual(verify_export(e, trusted_ca_pem=ca).failed_layer,
                         "chain", "tampered row_hash not caught")

        # (c) MERKLE — a changed checkpoint root matches no card's root.
        # **THIS TAMPER REACHES ONLY THE *ROOT-LINKAGE* HALF OF LAYER (c),
        # measured 2026-08-14 and annotated rather than rewritten:** it
        # fails at `no checkpoint whose root_hash is this card's Merkle
        # root`, three lines below the LEAF comparison, so deleting the
        # leaf check left this whole test GREEN. The leaf half is held by
        # `test_a_FORGED_card_merkle_LEAF_is_caught` below.
        e = copy.deepcopy(export)
        e["checkpoints"][0]["root_hash"] = b"\x11" * 32
        self.assertEqual(verify_export(e, trusted_ca_pem=ca).failed_layer,
                         "merkle", "tampered checkpoint root not caught")

        # (d) TIMESTAMP — a corrupted token no longer verifies.
        e = copy.deepcopy(export)
        tok = bytearray(base64.b64decode(e["checkpoints"][0]["tsa1_ref"]))
        tok[100] ^= 0xFF
        e["checkpoints"][0]["tsa1_ref"] = base64.b64encode(bytes(tok)).decode()
        self.assertEqual(verify_export(e, trusted_ca_pem=ca).failed_layer,
                         "timestamp", "corrupted token not caught")

        # (P0) FORGERY — the trust anchor is PINNED by the caller, NOT the
        # export. A token that chains only to some OTHER CA (a forger's own)
        # must be rejected when the skeptic pins the real CA. This is the
        # whole point: a self-authored bundle cannot verify.
        self.assertEqual(
            verify_export(export, trusted_ca_pem=self.other_ca).failed_layer,
            "timestamp",
            "a token not chaining to the PINNED CA was accepted — the "
            "verifier trusted the wrong anchor")

        # (e) COVERAGE — a fabricated UNANCHORED event (a valid canonical +
        # chain, card_id NULL, covered by no checkpoint) must NOT ride
        # inside a green proof.
        e = copy.deepcopy(export)
        last = e["events"][-1]
        envelope = {"tenant_id": last["tenant_id"], "seq": last["seq"] + 1,
                    "card_id": None, "literal": "access.export_generated",
                    "actor": {"type": "system_job", "ref": "forger"},
                    "payload": {"forged": True}}
        canon = json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                           ensure_ascii=True).encode()
        rh = hashlib.sha256(last["row_hash"] + canon).digest()
        e["events"].append({
            "event_id": "ffffffff-ffff-4fff-8fff-ffffffffffff",
            "tenant_id": last["tenant_id"], "seq": last["seq"] + 1,
            "card_id": None, "literal": "access.export_generated",
            "actor_type": "system_job", "actor_ref": "forger",
            "payload": {"forged": True}, "canonical_bytes": canon,
            "prev_hash": last["row_hash"], "row_hash": rh})
        r = verify_export(e, trusted_ca_pem=ca)
        self.assertEqual(r.failed_layer, "coverage",
                         "a fabricated unanchored event rode inside a green "
                         f"proof (result: {r.failed_layer}/{r.detail})")

        # (P1-1) NO ANCHOR — an export with no checkpoint proves nothing.
        # **WHAT THIS ACTUALLY MEASURES (2026-08-14 mutation sweep; kept,
        # annotated, never weakened): the SYSTEM-level property, not the
        # `if not verified_cards` floor it reads as guarding.** Deleting
        # that floor leaves this GREEN, because a card with no matching
        # checkpoint already fails at MERKLE one layer up, and a
        # card-less export fails at the per-event COVERAGE check below
        # it.
        #
        # **AND THE SENTENCE THAT STOOD HERE — "the floor is UNREACHABLE
        # BY CONSTRUCTION, no isolating witness is possible" — WAS FALSE,
        # corrected by the door (F3-sweep, 2026-08-14) rather than
        # rewritten away.** It IS reachable: an export of only
        # `card_id=NULL` system events never enters the per-card loop, so
        # `verified_cards` is empty and the floor is what answers. Both
        # paths refuse, so the VERDICT this assertion checks is sound
        # either way — but the REASON differs, and the reason is what a
        # human reads. The isolating witness is
        # `test_an_export_of_ONLY_SYSTEM_EVENTS_says_it_ANCHORS_NOTHING`
        # above, and it asserts the DETAIL for exactly that reason.
        e = copy.deepcopy(export)
        e["checkpoints"] = []
        self.assertFalse(verify_export(e, trusted_ca_pem=ca).ok,
                         "an export anchoring nothing verified green")

    # ── P-1 (door 4470 §7 + A2): a card is anchored if ANY checkpoint over
    #    its root verifies; every one that does not is NAMED; the earliest
    #    verifying genTime is the "when". Driven through export_card → a
    #    FILE → read_export, on the isolated ANY_TENANT. ──
    def _any_conn(self):
        conn = psycopg.connect(db_util.DSN, autocommit=True)
        self.addCleanup(conn.close)
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'proof-verify-any','Proof Verify Any "
                "College',true) ON CONFLICT DO NOTHING", (ANY_TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (ANY_TENANT,))
        return conn

    def _anchored_card(self, conn, *signers):
        """A fresh card with one sealed human act, anchored once per
        signer IN ORDER; returns (card, [checkpoint_id, ...])."""
        with conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (ANY_TENANT,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,'notice.approved',%s)",
                (ANY_TENANT, card, json.dumps(
                    {"notice_id": "n-any", "_actor": {"type": "human",
                                                      "ref": APPROVER}})))
        folded = fold_staging(conn, tenant_id=ANY_TENANT)
        self.assertEqual(folded["sealed"], 1, folded)
        return card, [checkpoint_card(conn, tenant_id=ANY_TENANT,
                                      card_id=card, sign=s) for s in signers]

    def _exported(self, conn, card):
        d = tempfile.mkdtemp(prefix="libration-verify-any-")
        self.addCleanup(shutil.rmtree, d, True)
        path = os.path.join(d, "proof.json")
        write_export(path, export_card(conn, tenant_id=ANY_TENANT,
                                       card_id=card))
        return read_export(path)

    @staticmethod
    def _both_orders(export):
        rev = copy.deepcopy(export)
        rev["checkpoints"].reverse()
        return (("as exported", export), ("reversed", rev))

    def test_ANY_checkpoint_over_the_root_anchors_it_in_EITHER_order(self):
        """Two checkpoints over one root: a VALID token from ANOTHER
        authority first, then the PINNED authority's. RED-first (door 4470,
        measured): the last-wins verifier read the reversed list RED at
        `timestamp` — the order of a list decided whether an intact card
        was proven. Both orders are driven; the foreign one is NAMED."""
        conn = self._any_conn()
        card, (foreign, pinned) = self._anchored_card(
            conn, local_tsa_signer(self.foreign_dir),
            local_tsa_signer(self.tsa_dir))
        export = self._exported(conn, card)
        mine = [c for c in export["checkpoints"]
                if c["checkpoint_id"] in (foreign, pinned)]
        self.assertEqual([c["checkpoint_id"] for c in mine],
                         [foreign, pinned], "the store did not order the "
                         "FOREIGN checkpoint first — the orders named here "
                         "would not be the ones driven")
        f = mine[0]
        self.assertTrue(
            verify_token(base64.b64decode(f["tsa1_ref"]),
                         checkpoint_digest(f["root_hash"], f["seq_from"],
                                           f["seq_to"]),
                         os.path.join(self.foreign_dir, "ca.crt")),
            "the foreign token does not verify under its OWN authority — "
            "this would witness garbage, not a second authority")
        verdicts = [(order, verify_export(e, trusted_ca_pem=self.trusted_ca))
                    for order, e in self._both_orders(export)]
        for order, r in verdicts:  # BOTH orders green first, then the names
            self.assertTrue(r.ok, f"{order}: a card the PINNED authority "
                            "anchored went RED because another authority's "
                            f"checkpoint shares its root ({r.failed_layer}/"
                            f"{r.detail})")
        for order, r in verdicts:
            self.assertRegex(r.detail, rf"(?m)^anchored: card {card} at \S+ "
                             rf"\(checkpoint {pinned}\)$")
            self.assertIn(f"unverified: checkpoint {foreign} [timestamp] "
                          f"over card {card}'s root", r.detail)

    def test_a_GARBAGE_checkpoint_over_a_cards_root_is_NAMED_and_it_stays_GREEN(
            self):
        """What anyone who can INSERT can add: this card's CURRENT root and
        range under a token that is no token — base64 of junk, and NULL.
        RED-first (door 4470): the last-wins verifier chose the garbage
        (inserted last, so exported last) and held the card at `timestamp`
        — for every export of the tenant. Now the card rests on its real
        anchor and each garbage row is named, never silently dropped."""
        conn = self._any_conn()
        card, (real,) = self._anchored_card(conn,
                                            local_tsa_signer(self.tsa_dir))
        garbage = []
        with conn.cursor() as cur:
            for junk in (base64.b64encode(b"not a timestamp token").decode(),
                         None):
                cur.execute(
                    "INSERT INTO spine.checkpoints (tenant_id, seq_from, "
                    "seq_to, root_hash, tsa1_ref) SELECT tenant_id, seq_from, "
                    "seq_to, root_hash, %s FROM spine.checkpoints WHERE "
                    "tenant_id = %s AND checkpoint_id = %s "
                    "RETURNING checkpoint_id", (junk, ANY_TENANT, real))
                garbage.append(str(cur.fetchone()[0]))
        export = self._exported(conn, card)
        verdicts = [(order, verify_export(e, trusted_ca_pem=self.trusted_ca))
                    for order, e in self._both_orders(export)]
        for order, r in verdicts:  # BOTH orders green first, then the names
            self.assertTrue(r.ok, f"{order}: one garbage row over a card's "
                            f"root held it RED ({r.failed_layer}/{r.detail})")
        for order, r in verdicts:
            self.assertRegex(r.detail, rf"(?m)^anchored: card {card} at \S+ "
                             rf"\(checkpoint {real}\)$")
            for bad in garbage:
                self.assertIn(f"unverified: checkpoint {bad} [timestamp] "
                              f"over card {card}'s root", r.detail)

    def test_the_EARLIEST_verifying_genTime_is_the_when_in_EITHER_order(self):
        """Two VALID tokens over one root, a second apart. The "when" a
        stranger reads is the EARLIEST verifying genTime, and it is the
        FIRST token's: it lies inside the wall-clock window of the first
        signing, whatever order the list arrives in."""
        conn = self._any_conn()
        signer = local_tsa_signer(self.tsa_dir)
        opened = datetime.now(timezone.utc).replace(microsecond=0)
        card, (first,) = self._anchored_card(conn, signer)
        closed = datetime.now(timezone.utc)
        time.sleep(1.1)  # the TSA stamps whole seconds; the second is LATER
        second = checkpoint_card(conn, tenant_id=ANY_TENANT, card_id=card,
                                 sign=signer)
        export = self._exported(conn, card)
        for order, e in self._both_orders(export):
            r = verify_export(e, trusted_ca_pem=self.trusted_ca)
            self.assertTrue(r.ok, f"{order}: {r.failed_layer}/{r.detail}")
            m = re.search(rf"(?m)^anchored: card {card} at (\S+) "
                          rf"\(checkpoint (\S+)\)$", r.detail)
            self.assertIsNotNone(m, f"{order}: no 'when' for the card: "
                                 f"{r.detail}")
            self.assertEqual(m.group(2), first, f"{order}: the 'when' is not "
                             "the EARLIEST verifying token's")
            at = datetime.fromisoformat(m.group(1).replace("Z", "+00:00"))
            self.assertTrue(opened <= at <= closed,
                            f"{order}: genTime {at} is not the first token's "
                            f"(signed between {opened} and {closed})")
            self.assertNotIn(f"checkpoint {second} [", r.detail,
                             "a token that verifies was named unverified")

    def test_a_card_whose_ONLY_checkpoint_is_TAMPERED_is_RED_and_NAMED(self):
        """The negative leg stays red: ANY-verifies must never mean
        "anything goes". A valid token from the pinned authority over the
        WRONG digest (the real attack; `test_third_party_verifier.py` says
        why not a byte-flip) replaces the card's only anchor."""
        conn = self._any_conn()
        card, (only,) = self._anchored_card(conn,
                                            local_tsa_signer(self.tsa_dir))
        e = copy.deepcopy(self._exported(conn, card))
        forged = local_tsa_signer(self.tsa_dir)(
            make_query(hashlib.sha256(b"the forged history").digest()))
        for c in e["checkpoints"]:
            if c["checkpoint_id"] == only:
                c["tsa1_ref"] = base64.b64encode(forged).decode()
        r = verify_export(e, trusted_ca_pem=self.trusted_ca)
        self.assertEqual(r.failed_layer, "timestamp",
                         f"a card with no verifying anchor was not held at "
                         f"timestamp ({r.failed_layer}/{r.detail})")
        self.assertIn(f"card {card}", r.detail.splitlines()[0])
        self.assertIn(f"unverified: checkpoint {only} [timestamp] over card "
                      f"{card}'s root", r.detail)

    def test_the_WHEN_is_the_SIGNED_genTime_never_one_PLANTED_in_the_status(
            self):
        """Door 4483 B1: a genuine reply re-wrapped so its UNSIGNED status
        text carries `Time stamp: Jan  1 00:00:00 2001 GMT`. The token is
        untouched, so it still verifies — and the reply's own `-text` shows
        the planted line FIRST (asserted, or this measures nothing). RED-
        first: the first reader reported `2001-01-01T00:00:00Z`. The "when"
        is the SIGNED genTime: the genuine reply's, inside its signing."""
        conn = self._any_conn()
        opened = datetime.now(timezone.utc).replace(microsecond=0)
        card, (real,) = self._anchored_card(conn,
                                            local_tsa_signer(self.tsa_dir))
        closed = datetime.now(timezone.utc)
        export = self._exported(conn, card)
        genuine = base64.b64decode(next(c["tsa1_ref"] for c in
                                        export["checkpoints"]
                                        if c["checkpoint_id"] == real))
        forged = _restatus(genuine, PLANTED)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "forged.tsr")
            with open(path, "wb") as f:
                f.write(forged)
            shown = subprocess.run(["openssl", "ts", "-reply", "-in", path,
                                    "-text"], capture_output=True, text=True,
                                   timeout=30).stdout
        self.assertEqual(re.search(r"(?m)^Time stamp: (.+)$", shown).group(1),
                         "Jan  1 00:00:00 2001 GMT", "the forgery plants "
                         "nothing a reader of the reply's text meets first")
        whens = {}
        for name, token in (("genuine", genuine), ("forged", forged)):
            e = copy.deepcopy(export)
            for c in e["checkpoints"]:
                if c["checkpoint_id"] == real:
                    c["tsa1_ref"] = base64.b64encode(token).decode()
            r = verify_export(e, trusted_ca_pem=self.trusted_ca)
            self.assertTrue(r.ok, f"{name}: {r.failed_layer}/{r.detail}")
            m = re.search(rf"(?m)^anchored: card {card} at (\S+) "
                          rf"\(checkpoint {real}\)$", r.detail)
            self.assertIsNotNone(m, f"{name}: no 'when': {r.detail}")
            whens[name] = m.group(1)
        at = datetime.fromisoformat(whens["genuine"].replace("Z", "+00:00"))
        self.assertTrue(opened <= at <= closed, f"the genuine 'when' {at} is "
                        f"not its signed genTime ({opened} .. {closed})")
        self.assertEqual(whens["forged"], whens["genuine"], "the BUNDLE chose "
                         "the time: a line in the reply's UNSIGNED status was "
                         "reported as the card's genTime")

    def test_a_FORGED_card_merkle_LEAF_is_caught(self):
        """**LAYER (c)'s LEAF HALF, which nothing witnessed.** `verify.py`
        states two obligations under MERKLE — *"recompute the RFC 6962
        root over a card's PER-CARD leaves"* AND link it to a checkpoint
        *"BY ROOT"* — and the sibling test only ever moved the ROOT.
        Measured 2026-08-14: deleting the leaf comparison
        (`stored.get(e["event_id"]) != leaf`) left the sibling GREEN.

        WHY THE LEAF TABLE MATTERS ON ITS OWN: the root is recomputed
        from the events' `row_hash`es, so a wrong `card_merkle` row never
        moves it — which is exactly why the check must be separate. That
        table is what a skeptic reads to see WHICH events an anchor
        covers; unchecked, an export could ship a leaf table naming a
        different set of events than the root commits to, and the bundle
        would still verify green. An inclusion proof drawn from it would
        attest an event the anchor never covered.

        THE ISOLATION: the honest export verifies; the ONLY change is one
        leaf byte-string. The root still matches its checkpoint and the
        token still verifies, so nothing else in layer (c) or (d) can be
        what fails — and the layer AND the reason are both asserted.

        RED-first (2026-08-14): with the leaf comparison deleted this
        export verifies `ok=True` and both assertions fail.
        """
        export = self._build_export()
        ca = self.trusted_ca
        honest = verify_export(export, trusted_ca_pem=ca)
        self.assertTrue(honest.ok,
                        f"the fixture is not a valid export: {honest.detail}")
        self.assertTrue(export["card_merkle"],
                        "the export carries no card_merkle rows — this "
                        "witness would tamper with nothing")

        e = copy.deepcopy(export)
        e["card_merkle"][0]["leaf_hash"] = b"\x22" * 32
        r = verify_export(e, trusted_ca_pem=ca)
        self.assertEqual(
            r.failed_layer, "merkle",
            "a forged card_merkle LEAF rode inside a green proof — the "
            "table a skeptic reads to see what an anchor covers was never "
            f"checked against the events (got {r.failed_layer}/{r.detail})")
        self.assertIn("leaf", r.detail,
                      "the refusal did not name the leaf — a reader cannot "
                      "tell a forged leaf table from a moved root")

    def test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line(
            self):
        """Door 4607's A4, in-tree: `detail` printed an event's `seq` and its
        `card_id` raw, so a seq `"000002\\nGREEN: forged"` — a string, every
        seq a string, the chain derived over it, so each earlier layer
        passes — split the canonical refusal in two, its second line
        `GREEN: forged`; the chain and coverage refusals the same, and a
        card_id the same in every merkle and timestamp refusal and in the
        `anchored:`/`unverified:` lines after them. Now each is one line
        and the value's repr is shown: the seq always (an integer's repr is
        its digits, as the head check prints it), a card_id when it is not
        a UUID's text (door 4621's A5; `_shape_bundles` holds that rule's
        own cases). `_hostile_bundles` holds the cases; the
        stranger's CLI is held on the same ones in
        `test_third_party_verifier`. RED-first (53eee491): every case split,
        for each of the three breaks."""
        def sign(digest):
            return local_tsa_signer(self.tsa_dir)(make_query(digest))
        said, want = {}, {}
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a4.json")
            for brk in BREAKS:
                for case, (bundle, layer, after, shows, value) in (
                        _hostile_bundles(sign, brk).items()):
                    with open(path, "w") as f:
                        json.dump(bundle, f)
                    v = verify_export(read_export(path),
                                      trusted_ca_pem=self.trusted_ca)
                    lines = v.detail.splitlines()
                    said[brk, case] = (
                        v.ok, v.failed_layer,
                        tuple(ln.split(":")[0] for ln in lines[1:]),
                        tuple(repr(value) in ln for ln in lines))
                    want[brk, case] = (layer is None, layer, after, shows)
        self.maxDiff = None  # a RED shows the whole table, every case
        self.assertEqual(said, want)

    def test_a_WRONG_SHAPE_is_one_line_and_only_a_UUID_card_is_bare(self):
        """Door 4621's A9 and A5, in-tree. A9: a card_id that is a JSON array
        or object, an event without `literal` or `event_id`, a leaf keyed by
        an array — `verify_export` RAISED (`TypeError: cannot use 'list' as
        a dict key`, `KeyError: 'literal'`), no `detail` at all; and a
        card_id that is a number, which the format does not allow, went
        GREEN. Now each is the refusal of the layer that reads the field,
        one line. A5: a card_id with a space was printed bare, its text run
        into the line; now a card_id is bare only when it is a UUID's text,
        in a RED and in a GREEN alike. `_shape_bundles` holds the cases;
        `test_third_party_verifier`'s twin holds the CLI on them.
        RED-first (3bd11065): eight of the twelve cases; the four the rule
        leaves as they were (the UUID's two, which it keeps bare, and the
        trailing newline's two, already quoted as not printable) hold there
        and guard the cure's own match."""
        def sign(digest):
            return local_tsa_signer(self.tsa_dir)(make_query(digest))
        said, want = {}, {}
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a9.json")
            for case, (bundle, layer, after, shows) in (
                    _shape_bundles(sign).items()):
                with open(path, "w") as f:
                    json.dump(bundle, f)
                want[case] = (layer is None, layer, after, True)
                try:
                    v = verify_export(read_export(path),
                                      trusted_ca_pem=self.trusted_ca)
                except Exception as e:  # noqa: BLE001 — a raise is the RED
                    said[case] = f"RAISES {type(e).__name__}: {e}"
                    continue
                lines = v.detail.splitlines()
                said[case] = (v.ok, v.failed_layer,
                              tuple(ln.split(":")[0] for ln in lines[1:]),
                              all(s in v.detail for s in shows))
        self.maxDiff = None  # a RED shows the whole table, every case
        self.assertEqual(said, want)

    def test_a_PIN_equal_to_a_hostile_seq_is_said_on_one_line(self):
        """Door 4621's A8: the head check's equal-seq refusal printed the
        caller's pin raw. It is reached only when the last event's seq
        EQUALS the pin, so a string pin — outside the documented `{"seq":
        int}`, which only the in-tree verifier can be handed — equal to a
        hostile string seq split it in two, the second line `GREEN:
        forged`. Now the pin is printed as its repr, as the other truncation
        refusal prints both. RED-first (3bd11065): two lines, each break."""
        def sign(digest):
            return local_tsa_signer(self.tsa_dir)(make_query(digest))
        said, want = {}, {}
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a8.json")
            for brk in BREAKS:
                bundle, *_, seq = _hostile_bundles(sign, brk)["seq, coverage"]
                with open(path, "w") as f:
                    json.dump(bundle, f)
                v = verify_export(read_export(path),
                                  trusted_ca_pem=self.trusted_ca,
                                  expected_head={"seq": seq,
                                                 "row_hash": b"\x00" * 32})
                said[brk] = (v.ok, v.failed_layer, v.detail)
                want[brk] = (False, "truncation", (
                    f"the chain head is seq {seq!r}, the pinned seq, but its "
                    "row_hash is not the pinned row_hash — the head, or an "
                    "earlier event with the chain re-derived after it, was "
                    "rewritten"))
        self.maxDiff = None
        self.assertEqual(said, want)

    def test_a_DEEPLY_NESTED_bundle_is_ONE_UNUSABLE_line_never_a_raise(self):
        """Door 4624's A1, in-tree: a value nested deep enough RAISED —
        `RecursionError` at the parse (`read_export`'s `json.load`, past
        about 10,000 under Python 3.12, CI's) or inside `verify_export`
        (its CANONICAL `json.dumps`, a checkpoint name's `str()`, the seq
        sort, from about 104,589 under 3.14). Now a bundle nested more than
        100 arrays and objects deep is `unusable` — the CLI's exit 2 — on
        one line, in the CLI's words, before any layer reads it, whether
        the parser read it or not: files nested 101, 12,000 (past 3.12's
        parse) and 200,000 deep (past 3.14's), and a dict nested 200,000
        deep that no parser made. A file nested exactly 100 deep is read
        and judged (RED [canonical]: its payload is not the one hashed).
        `_deep_file` holds the files; `test_third_party_verifier`'s twin
        holds the CLI on them. RED-first (52cbd514): all but the 100."""
        def sign(digest):
            return local_tsa_signer(self.tsa_dir)(make_query(digest))
        said, want = {}, {}
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a1.json")
            for depth in (100, 101, 12_000, 200_000, "200000, in memory"):
                with open(path, "w") as f:
                    f.write(_deep_file(sign, 100 if isinstance(depth, str)
                                       else depth))
                try:
                    export = read_export(path)
                    if isinstance(depth, str):
                        deep = []
                        for _ in range(200_000):
                            deep = [deep]
                        export["events"][0]["payload"] = deep
                    v = verify_export(export, trusted_ca_pem=self.trusted_ca)
                    said[depth] = (v.ok, v.failed_layer, v.detail)
                except Exception as e:  # noqa: BLE001 — a raise is the RED
                    said[depth] = f"RAISES {type(e).__name__}: {e}"[:80]
                want[depth] = (False, "unusable", TOO_DEEP)
        want[100] = (False, "canonical", "event seq 1: canonical bytes do "
                     "not reflect the event's columns")
        self.maxDiff = None  # a RED shows the whole table, every depth
        self.assertEqual(said, want)

    def test_a_TYPE_the_table_forbids_is_one_line_and_every_id_is_bare_only_as_a_UUID(
            self):
        """Door 4624's A5, A2, A6 and A4, in-tree. A5: a `tenant_id`,
        `literal` or `actor_type` that is not a string, or an `actor_ref`
        neither a string nor null, went GREEN when the canonical bytes were
        derived over it; now each is RED at CANONICAL, one line. A2: a
        `checkpoint_id` holding a space was printed bare, its text run into
        the line; now it is bare only as a UUID's text, in a GREEN and a
        RED. A6: an event without `event_id` was refused for the leaf
        alone; now the refusal names the field. A4: an event without `seq`,
        or seqs the sort cannot order, RAISED (`KeyError: 'seq'`,
        `TypeError: '<' not supported`); now each is `unusable`, the CLI's
        line. `_typed_bundles` holds the cases; `test_third_party_verifier`'s
        twin holds the CLI on them. RED-first (52cbd514): all but the three
        the cures leave as they were (the null `actor_ref` and the UUID
        checkpoint's two), which guard the cures' own rules."""
        def sign(digest):
            return local_tsa_signer(self.tsa_dir)(make_query(digest))
        said, want = {}, {}
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a5.json")
            for case, (bundle, layer, after, shows) in (
                    _typed_bundles(sign).items()):
                with open(path, "w") as f:
                    json.dump(bundle, f)
                want[case] = (layer is None, layer, after, True)
                try:
                    v = verify_export(read_export(path),
                                      trusted_ca_pem=self.trusted_ca)
                except Exception as e:  # noqa: BLE001 — a raise is the RED
                    said[case] = f"RAISES {type(e).__name__}: {e}"
                    continue
                lines = v.detail.splitlines()
                said[case] = (v.ok, v.failed_layer,
                              tuple(ln.split(":")[0] for ln in lines[1:]),
                              all(s in v.detail for s in shows))
        self.maxDiff = None  # a RED shows the whole table, every case
        self.assertEqual(said, want)

    def test_a_CARDS_seqs_the_first_sort_never_compared_are_one_line_never_a_raise(
            self):
        """Door 4628's A8, in-tree: `verify_export` RAISED `TypeError` on
        `_percard_bundle` — a card's own seq sort compared two seqs the
        first sort never compared. Each card's list is built by walking the
        seq-sorted events, so it is in that order already; the second sort is
        gone and the bundle is read to its first card's leaf: RED at MERKLE,
        one line. `test_third_party_verifier`'s twin holds the CLI on the
        same file. RED-first (5f149842): RAISES."""
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "percard.json")
            with open(path, "w") as f:
                json.dump(_percard_bundle(), f)
            with open(path) as f:
                self.assertIn('"seq": [NaN]', f.read())
            try:
                v = verify_export(read_export(path),
                                  trusted_ca_pem=self.trusted_ca)
                said = (v.ok, v.failed_layer, v.detail)
            except Exception as e:  # noqa: BLE001 — a raise is the RED
                said = f"RAISES {type(e).__name__}: {e}"
        self.assertEqual(said, (False, "merkle", (
            f"card {A4_CARD}: a card_merkle leaf does not match "
            "sha256(0x00 ‖ row_hash)")))


if __name__ == "__main__":
    unittest.main()
