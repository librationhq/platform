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
BLOCKER); it is caught only when the true head is pinned. ~~**NOT DONE (named
residual):** a tenant carrying `card_id=NULL` system events would need a
per-tenant checkpoint over the chain head to cover them — until that exists,
such an export fails COVERAGE rather than passing a partial proof as whole.~~
— DONE 2026-10-01 (TH-1): the per-tenant checkpoint over the chain head
exists, `spine.chain_checkpoints` (`store/anchor.py::checkpoint_chain`, made
by the worker's chain step), and travels as `chain_checkpoints[]` — present
only when the tenant has such a row at or below the head this export read,
so an export of a tenant without one is the bytes it was. A `card_id=NULL`
event at or below a verified stamp's head is covered; one above every
verified head still fails COVERAGE, honestly.

`export_card` refuses only the TOTAL-ABSENCE case (no checkpoint at all in the
tenant — the export would anchor nothing). Rejecting an unanchored card is the
verifier's job: a card that HAS events but no matching checkpoint fails at its
MERKLE layer (its recomputed leaves match no stored `card_merkle` root), and a
`card_id=NULL` system event with no anchor fails at COVERAGE — never a false
green either way.

**SERIALIZATION.** The bytea columns (`canonical_bytes`, `prev_hash`,
`row_hash`, `leaf_hash`, `root_hash`, and since TH-1 `head_hash`) travel as
base64 strings; `payload` is
already JSON; the RFC-3161 `tsa1_ref` token is already base64 text.
`read_export` reconstitutes the bytes so `verify_export` consumes the file with
no code change, and decodes with `validate=True` so a corrupted bundle is
REPORTED (raised), never silently munged into a wrong-but-decodable value.

**ORDER (P-1, door 4470 §7, 2026-09-24).** Every list is read in ONE stable
order — events by `seq`, `card_merkle` by `(card_id, event_id)`,
checkpoints by `(issued_at, checkpoint_id)` (and, since TH-1, chain
checkpoints the same way) — so the same store yields the
same bytes, and `write_export`'s sha256 is a fact about the record, not
about the heap. Before this the two later reads had no ORDER BY: a
`CLUSTER` moved the file's bytes with no row changed, and the verifiers'
"last checkpoint per root" then chose a different one. Each checkpoint
now carries its `checkpoint_id`, so a verdict can NAME one that fails.
"""
from __future__ import annotations

import base64
import json

from packages.spine.proof.verify import MAX_DEPTH
from packages.spine.tenancy import assert_session_tenant

# The bytea columns per row-kind — the ONLY fields that need base64 transit.
_EVENT_B64 = ("canonical_bytes", "prev_hash", "row_hash")
_MERKLE_B64 = ("leaf_hash",)
_CHECKPOINT_B64 = ("root_hash",)


def _enc(b: bytes | None) -> str | None:
    return None if b is None else base64.b64encode(b).decode("ascii")


def _dec(s: str | None) -> bytes | None:
    return None if s is None else base64.b64decode(s, validate=True)


def export_card(conn, *, tenant_id: str, card_id: str) -> dict:
    """Read the sealed proof for `card_id`'s tenant and return a
    JSON-serializable export (the FULL genesis-rooted chain + every card's
    Merkle leaves + every checkpoint + — TH-1 — every stamp over the chain's
    head at or below the head read). Raises ValueError if the card has no
    events, or the tenant has no checkpoint at all — we refuse to mint a proof
    that must fail rather than hand a skeptic a doomed bundle."""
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
        if not any(e["card_id"] == str(card_id) for e in events):
            raise ValueError(
                f"card {card_id} has no events in tenant {tenant_id} — "
                "there is nothing to export")
        cur.execute("SELECT card_id, event_id, leaf_hash FROM "
                    "spine.card_merkle WHERE tenant_id = %s "
                    "ORDER BY card_id, event_id", (tenant_id,))
        card_merkle = [{"card_id": str(c), "event_id": str(e),
                        "leaf_hash": _enc(bytes(le))}
                       for c, e, le in cur.fetchall()]
        cur.execute("SELECT checkpoint_id, root_hash, tsa1_ref, seq_from, "
                    "seq_to FROM spine.checkpoints WHERE tenant_id = %s "
                    "ORDER BY issued_at, checkpoint_id", (tenant_id,))
        # seq_from/seq_to travel so the verifier can recompute the signed
        # checkpoint digest (D-141): the token binds the root TO its range,
        # so a fabricated bundle cannot relabel the range without the token
        # refusing. They are plain integers, not bytea — no base64 transit.
        # `checkpoint_id` travels as a NAME only (no digest covers it, like
        # `event_id`); `issued_at` orders the list and stays home — it is
        # our clock, and the time a reader believes is the token's genTime.
        checkpoints = [{"checkpoint_id": str(k), "root_hash": _enc(bytes(r)),
                        "tsa1_ref": t, "seq_from": sf, "seq_to": st}
                       for k, r, t, sf, st in cur.fetchall()]
        # TH-1: the stamps over the chain's head, at or below the head just
        # read — a row committed after that read covers events this bundle
        # does not carry, and beside it would only be named unverified.
        # `version` is the digest's (v1, the tag's); `checkpoint_id` a name.
        cur.execute("SELECT checkpoint_id, tenant_id, seq_to, head_hash, "
                    "tsa1_ref FROM spine.chain_checkpoints "
                    "WHERE tenant_id = %s AND seq_to <= %s "
                    "ORDER BY issued_at, checkpoint_id",
                    (tenant_id, events[-1]["seq"]))
        chain = [{"checkpoint_id": str(k), "version": 1, "tenant_id": str(t),
                  "seq_to": st, "head_hash": _enc(bytes(h)), "tsa1_ref": ref}
                 for k, t, st, h, ref in cur.fetchall()]
    if not checkpoints:
        raise ValueError(
            f"tenant {tenant_id} has no checkpoint — the export would anchor "
            "nothing; refusing to mint a proof that proves nothing")
    export = {"events": events, "card_merkle": card_merkle,
              "checkpoints": checkpoints}
    if chain:  # absent with no row: a tenant without one exports its old bytes
        export["chain_checkpoints"] = chain
    return export


def write_export(path, export: dict) -> None:
    """Serialize an export to a FILE — sorted keys + indent so a human and a
    diff can both read it, newline-terminated."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(export, f, sort_keys=True, indent=2, ensure_ascii=True)
        f.write("\n")


def read_export(path) -> dict:
    """Read an export FILE back into the bytes-bearing form `verify_export`
    consumes. Raises (KeyError/ValueError/TypeError) on a malformed file — a
    missing key, corrupt base64, or a value of the wrong JSON type where an
    object, an array or base64 text belongs (TypeError, unnamed here until
    door 4628's A9) — so a skeptic learns the bundle is broken, never a
    silent pass. (`verify_export` is what renders a VALID export's verdict;
    this only reconstitutes the bytes.) A CHECKPOINT ROW is the exception
    (P-1b, door 4483 A1, 2026-09-24): one whose `root_hash` does not decode
    — or that is no object at all — is left as it came, for `verify_export`
    to NAME while it reads the rest; this used to refuse the whole file. So
    is a CHAIN checkpoint row (TH-1): its `head_hash` is decoded with the
    same tolerance, and `chain_checkpoints` is read only when it is an
    array — anything else is left as it came, for `verify_export` to call
    `unusable`, never a raise here (door 4760's A6).
    And a file nested past what `json` itself can parse (Python 3.12: about
    10,000 deep) is handed on as a value nested past `verify.MAX_DEPTH`,
    which `verify_export` refuses `unusable`, the CLI's exit 2, in the CLI's
    words: it raised `RecursionError` here (door 4624's A1)."""
    with open(path, "r", encoding="utf-8") as f:
        try:
            export = json.load(f)
        except RecursionError:
            export = []
            for _ in range(MAX_DEPTH):
                export = [export]
            return {"nested past the parser's own limit": export}
    for e in export["events"]:
        for k in _EVENT_B64:
            e[k] = _dec(e[k])
    for m in export["card_merkle"]:
        for k in _MERKLE_B64:
            m[k] = _dec(m[k])
    for c in export["checkpoints"]:
        for k in _CHECKPOINT_B64:
            try:
                c[k] = _dec(c[k])
            except (KeyError, TypeError, ValueError):
                pass  # a malformed row: verify_export names it (P-1b)
    chain = export.get("chain_checkpoints")
    if isinstance(chain, list):
        for c in chain:
            try:
                c["head_hash"] = _dec(c["head_hash"])
            except (KeyError, TypeError, ValueError):
                pass  # a malformed row: verify_export names it
    return export
