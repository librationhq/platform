# Prospective system-event coverage successor, 2026-09-15.
# The historical limitation below describes the predecessor. This candidate
# adds an explicit tenant-head timestamp format; existing card proofs and
# out-of-band trust remain required. Not enacted or production-qualified.
"""G-22 arc step 5 — the SEALED PROOF-REPORT EXPORT (a file a skeptic runs the
verifier against, and the surface will one day render).

`export_card` reads a card's sealed proof from the DB and returns a
JSON-SERIALIZABLE dict; `write_export`/`read_export` round-trip it to and from
a FILE. The file is the ONLY thing a skeptic needs from us — they pair it with
`proof/verify.py` and a `trusted_ca_pem` they pin OUT OF BAND. The file may
carry a claimed CA for a human to read, but `verify_export` never trusts one
from the export (a door proved a self-authored bundle must not verify).

**THE EXPORT CARRIES THE TENANT'S FULL GENESIS-ROOTED CHAIN, not just the
card's events.** The verifier proves genesis-rooting — a chain that starts
mid-stream cannot prove its own prefix — so the whole chain from seq 1 must
travel. Genesis-rooting binds the chain's PREFIX; the HEAD is bound by
D-141's checkpoint-digest (`seq_to` is signed) plus an out-of-band pinned
head the verifier checks — a skeptic pins the head exactly as they pin the
CA. Deleting a whole TRAILING card leaves a validly genesis-rooted prefix
that the chain alone cannot tell from the complete record (the reckoning's
BLOCKER); it is caught only when the true head is pinned. **NOT DONE (named
residual):** a tenant carrying `card_id=NULL` system events would need a
per-tenant checkpoint over the chain head to cover them — until that exists,
such an export fails COVERAGE rather than passing a partial proof as whole.

`export_card` refuses only the TOTAL-ABSENCE case (no checkpoint at all in the
tenant — the export would anchor nothing). Rejecting an unanchored card is the
verifier's job: a card that HAS events but no matching checkpoint fails at its
MERKLE layer (its recomputed leaves match no stored `card_merkle` root), and a
`card_id=NULL` system event with no anchor fails at COVERAGE — never a false
green either way.

**SERIALIZATION.** The bytea columns (`canonical_bytes`, `prev_hash`,
`row_hash`, `leaf_hash`, `root_hash`) travel as base64 strings; `payload` is
already JSON; the RFC-3161 `tsa1_ref` token is already base64 text.
`read_export` reconstitutes the bytes so `verify_export` consumes the file with
no code change, and decodes with `validate=True` so a corrupted bundle is
REPORTED (raised), never silently munged into a wrong-but-decodable value.
"""
from __future__ import annotations

import base64
import json

from packages.spine.tenancy import assert_session_tenant

# The bytea columns per row-kind — the ONLY fields that need base64 transit.
_EVENT_B64 = ("canonical_bytes", "prev_hash", "row_hash")
_MERKLE_B64 = ("leaf_hash",)
_CHECKPOINT_B64 = ("root_hash",)
_TENANT_CHECKPOINT_B64 = ("head_hash",)
TENANT_FORMAT = "libration-proof-with-tenant-head-v1"


def _enc(b: bytes | None) -> str | None:
    return None if b is None else base64.b64encode(b).decode("ascii")


def _dec(s: str | None) -> bytes | None:
    return None if s is None else base64.b64decode(s, validate=True)


def export_card(conn, *, tenant_id: str, card_id: str) -> dict:
    """Read the sealed proof for `card_id`'s tenant and return a
    JSON-serializable export (the FULL genesis-rooted chain + every card's
    Merkle leaves + every checkpoint). Raises ValueError if the card has no
    events, or the tenant has no checkpoint at all — we refuse to mint a proof
    that must fail rather than hand a skeptic a doomed bundle."""
    return _export(conn, tenant_id=tenant_id, card_id=card_id)


def export_tenant(conn, *, tenant_id: str) -> dict:
    """Privileged whole-tenant proof, including tenants with no card events.

    Never use this as a member's redacted own-record response. The observed
    prefix needs its exact signed tenant head, otherwise export is unavailable;
    absence never silently drops card-less events or selects an older prefix.
    """
    return _export(conn, tenant_id=tenant_id, card_id=None)


def _export(conn, *, tenant_id: str, card_id: str | None) -> dict:
    with conn.cursor() as cur:
        # Refuse loudly if this session cannot see `tenant_id`. ~~"with the
        # GUC unset RLS empties every read below, and an empty chain would be
        # minted as a 'proof' of nothing"~~ — RETIRED 2026-08-21 (the
        # re-door's quarantine F-2): `conn` is caller-supplied, and every
        # caller in the tree today — `console_api.py`'s export route plus
        # `test_proof_export.py`, `test_walk_join.py`, `test_console_
        # ledger.py` — hands it a `postgres` connection
        # (rolsuper/rolbypassrls), so RLS does not bind and an unset GUC
        # empties nothing. WHAT THE SILENT-ZERO LAW REALLY BUYS HERE: the
        # `WHERE tenant_id = %s` below scopes the chain, but nothing in it
        # asks whether this SESSION may see that tenant at all — so without
        # this guard what gets minted is not an empty proof of nothing, it
        # is a full and valid-looking proof of the WRONG campus's chain.
        # (The same call `checkpoint_card` makes before it reads.)
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT event_id, tenant_id, seq, card_id, literal, actor_type, "
            "actor_ref, payload, canonical_bytes, prev_hash, row_hash "
            "FROM spine.events WHERE tenant_id = %s ORDER BY seq",
            (tenant_id,))
        events = []
        for (eid, tid, seq, cid, lit, at, ar, payload, canon,
             prev, rh) in cur.fetchall():
            events.append({
                "event_id": str(eid), "tenant_id": str(tid), "seq": seq,
                "card_id": str(cid) if cid is not None else None,
                "literal": lit, "actor_type": at, "actor_ref": ar,
                "payload": payload,
                "canonical_bytes": _enc(bytes(canon)),
                "prev_hash": _enc(bytes(prev)) if prev is not None else None,
                "row_hash": _enc(bytes(rh)),
            })
        if not events or (card_id is not None and not any(e["card_id"] == str(card_id) for e in events)):
            raise ValueError(
                f"card {card_id} has no events in tenant {tenant_id} — "
                "there is nothing to export")
        head = events[-1]
        cur.execute("SELECT m.card_id,m.event_id,m.leaf_hash FROM spine.card_merkle m "
                    "JOIN spine.events e ON e.tenant_id=m.tenant_id AND e.event_id=m.event_id "
                    "WHERE m.tenant_id=%s AND e.seq<=%s", (tenant_id, head["seq"]))
        card_merkle = [{"card_id": str(c), "event_id": str(e),
                        "leaf_hash": _enc(bytes(le))}
                       for c, e, le in cur.fetchall()]
        cur.execute("SELECT root_hash, tsa1_ref, seq_from, seq_to FROM "
                    "spine.checkpoints WHERE tenant_id=%s AND seq_to<=%s", (tenant_id, head["seq"]))
        # seq_from/seq_to travel so the verifier can recompute the signed
        # checkpoint digest (D-141): the token binds the root TO its range,
        # so a fabricated bundle cannot relabel the range without the token
        # refusing. They are plain integers, not bytea — no base64 transit.
        checkpoints = [{"root_hash": _enc(bytes(r)), "tsa1_ref": t,
                        "seq_from": sf, "seq_to": st}
                       for r, t, sf, st in cur.fetchall()]
        needs_tenant = card_id is None or any(e["card_id"] is None for e in events)
        tenant_checkpoints = []
        if needs_tenant:
            cur.execute(
                "SELECT version,tenant_id,head_seq,head_hash,tsa1_ref "
                "FROM spine.tenant_checkpoints WHERE tenant_id=%s AND head_seq=%s "
                "AND head_hash=%s ORDER BY issued_at,checkpoint_id",
                (tenant_id, head["seq"], _dec(head["row_hash"])))
            tenant_checkpoints = [
                {"version": v, "tenant_id": str(t), "head_seq": s,
                 "head_hash": _enc(bytes(h)), "tsa1_ref": token}
                for v, t, s, h, token in cur.fetchall()]
            if not tenant_checkpoints:
                raise ValueError("the observed tenant prefix has no matching timestamp; checkpoint this head first")
    if not checkpoints and not tenant_checkpoints:
        raise ValueError(
            f"tenant {tenant_id} has no checkpoint — the export would anchor "
            "nothing; refusing to mint a proof that proves nothing")
    result = {"events": events, "card_merkle": card_merkle, "checkpoints": checkpoints}
    if needs_tenant:
        result.update(format=TENANT_FORMAT, tenant_checkpoints=tenant_checkpoints)
    return result


def write_export(path, export: dict) -> None:
    """Serialize an export to a FILE — sorted keys + indent so a human and a
    diff can both read it, newline-terminated."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(export, f, sort_keys=True, indent=2, ensure_ascii=True)
        f.write("\n")


def read_export(path) -> dict:
    """Read an export FILE back into the bytes-bearing form `verify_export`
    consumes. Raises (KeyError/ValueError) on a malformed file — a missing key
    or corrupt base64 — so a skeptic learns the bundle is broken, never a
    silent pass. (`verify_export` is what renders a VALID export's verdict;
    this only reconstitutes the bytes.)"""
    with open(path, "r", encoding="utf-8") as f:
        export = json.load(f)
    for e in export["events"]:
        for k in _EVENT_B64:
            e[k] = _dec(e[k])
    for m in export["card_merkle"]:
        for k in _MERKLE_B64:
            m[k] = _dec(m[k])
    for c in export["checkpoints"]:
        for k in _CHECKPOINT_B64:
            c[k] = _dec(c[k])
    for c in export.get("tenant_checkpoints", []):
        for k in _TENANT_CHECKPOINT_B64:
            c[k] = _dec(c[k])
    return export
