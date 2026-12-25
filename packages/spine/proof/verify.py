"""The standalone proof verifier (arc step 4, D-014) — the crown jewel.

A SELF-CONTAINED program a skeptic runs against an EXPORT with NO database
and NO access to our systems. It **imports nothing from our producers**
(`store/fold.py`, `store/merkle.py`, `store/anchor.py`) — it re-derives
every hash from the raw exported columns, so it owes our code no trust.
If our producers and this verifier ever disagree, THE VERIFIER WINS and
verification fails: that is the alarm working, not a bug.

**THE TRUST ANCHOR IS CALLER-SUPPLIED, NEVER READ FROM THE EXPORT.** A
bundle cannot authenticate itself: if the verifier trusted the export's
own CA, a forger could ship their own CA + their own TSA + fabricated
events and verify green (a door proved exactly that). So the ONLY thing a
skeptic must obtain out of band is `trusted_ca_pem` — the CA of the TSA
they already trust (the institutional/third-party TSA of `store/anchor.py`
in production; the local test CA in tests). `ok=True` then means: every
event is covered by a checkpoint whose RFC-3161 token verifies against
THAT pinned CA. The export may carry its own claimed CA for a human to
inspect, but this code never trusts it.

Four layers, each independent and each nameable when it fails, plus a
COVERAGE floor so nothing rides unanchored:
  (a) CANONICAL — re-derive `canonical_bytes` from each event's own
      columns and match the stored bytes (closes step 2's F1: the hashed
      bytes reflect the event, not only that they chain).
  (b) CHAIN — `row_hash = sha256(prev_hash ‖ canonical_bytes)`, each
      `prev_hash` the prior `row_hash`. The export must be GENESIS-ROOTED
      (the first event's `prev_hash` NULL) — a window that starts
      mid-chain cannot prove its own prefix and fails here honestly.
      — NARROWED 2026-10-31 (the lead's D12), old words kept: under
      format version 2 an event whose predecessor the bundle omits passes
      only under an audit path into a verified tenant checkpoint
      (`_scoped_anchor`), and the verdict then says SCOPED and that it
      proves neither the omitted events nor the prefix.
  (b′) HEAD (D-141) — genesis-rooting binds the chain's PREFIX; nothing in
      a self-contained bundle binds its HEAD, so a whole TRAILING card can
      be deleted and the remainder still verifies as a complete record (the
      reckoning's BLOCKER). A caller who pins the true head out of band
      (`expected_head`, exactly as the CA is pinned) closes that gap here;
      without a pin the verdict passes but says the head is unpinned.
  (c) MERKLE — recompute the RFC 6962 root over a card's PER-CARD leaves,
      link it to a checkpoint BY ROOT (never by the tenant-wide seq span).
  (d) TIMESTAMP — validate the RFC-3161 token over the checkpoint DIGEST —
      the root BOUND to its signed `seq_from`/`seq_to` range (D-141), so a
      relabelled range is refused — against the caller's `trusted_ca_pem`.
  (e) COVERAGE — at least one checkpoint verified, and EVERY event belongs
      to a card whose checkpoint verified. A fabricated unanchored event
      (or a system-scoped `card_id=NULL` event) is reported UNCOVERED,
      never blessed. ~~**LIMITATION (named):** anchoring is per-card; a
      tenant carrying `card_id=NULL` system events would need a
      per-tenant checkpoint over the chain head to cover them — until that
      exists, such an export fails COVERAGE rather than passing a partial
      proof as whole.~~ — RETIRED 2026-10-31 (proof-tenant-checkpoint):
      under format version 2 (below) a `card_id=NULL` event is also
      covered when its seq lies inside the signed range of a VERIFIED
      tenant checkpoint; under version 1 it is never covered, as before.

**FORMAT VERSION 2 AND THE TENANT CHECKPOINT (proof-tenant-checkpoint,
2026-10-31; the forever-compatibility law, ARCHITECTURE.md).** A bundle that
declares no `format_version` is version 1, every bundle shipped before this
date, and is judged exactly as it was: same layer, same `detail`. One that
declares `2` (`type` int, so `2.0`, `"2"` and `true` are not 2) is judged
by the same layers plus ONE new route to (e): a checkpoint row whose
`seq_from` is the chain's first seq and whose `root_hash` IS the tenant
root this verifier recomputes over the bundle's own events from that seq
to its `seq_to` (leaf `sha256(0x02 ‖ row_hash)`, node `sha256(0x03 ‖ l ‖
r)`, RFC 6962's shape; domain-separated from every card leaf and node, so
no card checkpoint is read as one, nor the reverse), and whose token
verifies over `_checkpoint_digest(root, seq_from, seq_to)` against the
pinned CA by `_token_refusal`, the card's own path, covers every
`card_id=NULL` event in that range. Nothing it declares unsigned is
trusted: the row's kind is re-derived from its root, never read; the
version chooses which rule applies. Version 1 is the stricter for
card-free events, which it never covers, but it ignores `tenant_path`s
and judges the carried events as an ordinary genesis-rooted prefix, so a
gapless card-scoped bundle whose path fails can pass as version 1 where
version 2 refuses it at CHAIN; the wider rule still demands a signature
over a recomputed root. Of the rows that qualify
the one with the highest `seq_to` is read first, then lower ones only if it
fails; the one that verifies is the verdict's as-of checkpoint, an
`anchored: tenant chain seq A..B at GENTIME (checkpoint K)` line, and one
that fails is an `unverified: checkpoint K [timestamp] over the tenant
chain through seq B` line. A card-free event after B, or under no verified
tenant checkpoint, still fails (e). Any other declared version is
`unusable`, in the CLI's words, never read as 1.

**ANY CHECKPOINT OVER THE ROOT (P-1, door 4470 §7 + A2, 2026-09-24).** A
card's root may be carried by several checkpoints — a card re-anchored with
no new event, or a row anyone who can INSERT has added. (c)+(d) used to
keep only the LAST checkpoint per root (`by_root = {…}`, RETIRED here):
"last" was heap order, so the same export with its list reversed, or a
`CLUSTER`, turned an intact card RED; one garbage row over a card's root
turned every export of the tenant RED; and a tampered checkpoint that was
not last was never read. Now EVERY checkpoint over the root is verified:
ANY one verifying anchors the card, each one that does not is NAMED (an
`unverified:` line in `detail`), and the EARLIEST verifying token's genTime
— the authority's signed time, read from the verified token — is the
card's "when" (an `anchored:` line). `detail`'s FIRST line keeps its shape;
the new lines follow it.

**A MALFORMED CHECKPOINT ROW IS NAMED, AND THE REST IS READ (P-1b, door 4483
A1, 2026-09-24).** `_defect` reads each row exactly as the stranger's CLI
(`verifier/verify_libration_export.py`'s `row_defect`) does, and each one
that cannot be read is a `malformed: checkpoint row #I (checkpoint K)
[field] defect` line, first after `detail`'s first line; one whose root
still reads is ALSO failed over that root, as before. This verifier already
read on past a null or undecodable token; it RAISED on a row that was no
object, or had no readable root or no `tsa1_ref` (and `read_export` raised
on the root), while the CLI refused the whole bundle on any of them. Only a
bundle whose rows are all malformed fails, at `unusable` — the CLI's exit 2.
A token is now decoded strictly and a seq must be an integer, as the CLI.

**THE ALGORITHM, AND THE NAME (P-2c, doors 4501 A1 and 4504 A2,
2026-09-24).** `openssl ts -verify -digest` compares the imprint's BYTES,
never its algorithm — a sha3-256 or sha512-256 stamp over the digest
verified — so after its `Verification: OK` the verified token's own `Hash
Algorithm:` line is read and must be sha256, as the CLI reads it. And a
`checkpoint_id` is printed only when it is printable one-line text: a
newline in it drew verdict lines of its own. Such a row is malformed,
`[checkpoint_id] not printable`, named by position; the `unusable` detail
names the first three malformed rows and counts the rest (one line).

**WHAT THE CLI CALLS UNUSABLE, THIS SAYS `unusable` — NEVER A RAISE (door
4624's A1 and A4, 2026-09-26).** An export nested more than MAX_DEPTH
arrays and objects deep (the parse, `json.dumps`, `str()` and the seq sort
all recurse, and each raised `RecursionError` on a value nested deep
enough), and one whose events the seq sort cannot order (a missing `seq`,
seqs of two types), is `unusable` on one line, in the CLI's words after
its `UNUSABLE: `. The table's string fields are read as strings (A5: a
`tenant_id`, `literal` or `actor_type` that is not one, or an `actor_ref`
neither one nor None, fails `canonical`); `seq`'s type is not checked
(`verifier/EXPORT_FORMAT.md` says why). A `checkpoint_id` is printed by
the card_id's rule (A2), and a missing or non-string `event_id` is named in
its card's leaf refusal (A6).

**THE EXPORT** is a plain dict:
  {
    "events": [ {tenant_id:str, seq:int, card_id:str|None, literal:str,
                 actor_type:str, actor_ref:str, payload:dict,
                 canonical_bytes:bytes, prev_hash:bytes|None,
                 row_hash:bytes, event_id:str}, ... ],   # genesis-rooted
    "card_merkle": [ {card_id:str, event_id:str, leaf_hash:bytes}, ... ],
    "checkpoints": [ {root_hash:bytes, tsa1_ref:str(base64),
                      seq_from:int, seq_to:int,
                      checkpoint_id:str (a name only; optional)}, ... ],
    # (a "ca_cert_pem" may ride along for inspection; it is NOT trusted)
  }
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from datetime import datetime, timezone

_TIMEOUT = 30

#: the newest export format this verifier reads (and the producer writes);
#: a bundle declaring none is version 1 (the module header says why)
FORMAT_VERSION = 2
_UNKNOWN_VERSION = (
    "the bundle declares a format_version this verifier does not know (it "
    "reads version 2, and a bundle that declares none as version 1) — it is "
    "not read as any other version")


@dataclass(frozen=True)
class VerifyResult:
    """`ok` iff every layer passed AND every event is covered by a
    verified anchor. On failure, `failed_layer` names the FIRST guarantee
    that broke — `canonical`, `chain`, `truncation` (the pinned head not
    reached), `merkle`, `timestamp`, `coverage` or `source` — or is `unusable` when
    not one checkpoint row can be read (P-1b), or the export nests past
    MAX_DEPTH or its seqs cannot be sorted (door 4624's A1, A4); `detail`
    says where. After
    `detail`'s first line (P-1): one `malformed: checkpoint row #I …` line
    per checkpoint row that cannot be read (P-1b), one `anchored: card C at
    GENTIME (checkpoint K)` line per anchored card and one `unverified:
    checkpoint K [layer] over card C's root` line per checkpoint over a
    card's root that did not verify."""
    ok: bool
    # canonical/chain/truncation/merkle/timestamp/coverage/source, or `unusable`
    # when not one checkpoint row can be read (P-1b), or the export nests
    # too deep or cannot be sorted by seq (door 4624's A1, A4)
    failed_layer: str | None
    detail: str


def _fail(layer, detail):
    return VerifyResult(ok=False, failed_layer=layer, detail=detail)


def _string_defect(s: str) -> str | None:
    """Why `s` is not valid portable RFC-8259 UTF-8 / PostgreSQL text, or
    None. Rejects non-exact `str` subclasses, NUL bytes (`\\x00`, forbidden
    in PostgreSQL text/jsonb), and UTF-16 surrogates (`0xD800..0xDFFF`,
    invalid in RFC 8259 UTF-8 JSON and rejected by strict UTF-8 / non-Python
    verifiers)."""
    if type(s) is not str:
        return "non-exact str type"
    if "\x00" in s:
        return "contains NUL byte (\\u0000)"
    try:
        s.encode("utf-8")
    except UnicodeEncodeError:
        return "contains lone UTF-16 surrogate"
    return None


def _find_string_defect(value) -> str | None:
    """Iteratively scan `value` (dicts, lists, tuples, strings — both dict
    keys including tuple keys and values; skipping `bytes`) for non-exact
    subclasses, NUL bytes, or UTF-16 surrogates. Tracks container ids so
    cyclic references and shared-reference DAGs complete in O(V+E) time."""
    todo = [value]
    seen: set[int] = set()
    while todo:
        v = todo.pop()
        tv = type(v)
        if tv is str:
            defect = _string_defect(v)
            if defect is not None:
                return defect
        elif tv is dict:
            vid = id(v)
            if vid in seen:
                continue
            seen.add(vid)
            for k, val in v.items():
                tk = type(k)
                if tk is str:
                    defect = _string_defect(k)
                    if defect is not None:
                        return defect
                elif tk is tuple:
                    todo.append(k)
                elif issubclass(tk, (str, dict, list, tuple)):
                    return "non-exact subclass in dict key"
                tval = type(val)
                if tval is str or tval is dict or tval is list or tval is tuple:
                    todo.append(val)
                elif issubclass(tval, (str, dict, list, tuple)):
                    return "non-exact subclass in dict value"
        elif tv is list or tv is tuple:
            vid = id(v)
            if vid in seen:
                continue
            seen.add(vid)
            for item in v:
                ti = type(item)
                if ti is str or ti is dict or ti is list or ti is tuple:
                    todo.append(item)
                elif issubclass(ti, (str, dict, list, tuple)):
                    return "non-exact subclass in sequence"
        elif issubclass(tv, (str, dict, list, tuple)):
            return "non-exact subclass"
    return None


# ── the hashing, re-implemented so the verifier depends on no producer ──
def _canonical(envelope: dict) -> bytes:
    # MUST match store/fold.py byte-for-byte, on purpose re-stated here.
    materialized, mat_err = _materialize_exact(envelope, allow_bytes=False)
    if mat_err is not None:
        raise ValueError(f"canonical envelope {mat_err}")
    defect = _find_string_defect(materialized)
    if defect is not None:
        raise ValueError(f"canonical envelope string {defect}")
    return json.dumps(materialized, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode()


def _leaf(row_hash: bytes) -> bytes:
    if type(row_hash) is not bytes:
        raise TypeError("row_hash must be exact bytes")
    if len(row_hash) != 32:
        raise ValueError("row_hash must be 32 bytes")
    return hashlib.sha256(b"\x00" + row_hash).digest()


def _node(left: bytes, right: bytes) -> bytes:
    if type(left) is not bytes or type(right) is not bytes:
        raise TypeError("Merkle node children must be exact bytes")
    if len(left) != 32 or len(right) != 32:
        raise ValueError("Merkle node children must be 32 bytes")
    return hashlib.sha256(b"\x01" + left + right).digest()


def _merkle_root(leaves: list[bytes]) -> bytes:
    if type(leaves) is not list and type(leaves) is not tuple:
        raise TypeError("leaves must be a list or tuple")
    n = len(leaves)
    if n == 0:
        # Match the producer's floor (merkle.py) — fail closed with a
        # message, never recurse into a stack overflow.
        raise ValueError("a Merkle root over no leaves is not a checkpoint")
    for lf in leaves:
        if type(lf) is not bytes:
            raise TypeError("each Merkle leaf must be exact bytes")
        if len(lf) != 32:
            raise ValueError("each Merkle leaf must be 32 bytes")
    if n == 1:
        return leaves[0]
    k = 1
    while k * 2 < n:
        k *= 2
    return _node(_merkle_root(leaves[:k]), _merkle_root(leaves[k:]))


def _tenant_root(row_hashes: list[bytes]) -> bytes:
    # MUST match store/anchor.py.tenant_root byte-for-byte, re-stated here:
    # the tenant tree's own domain bytes, 0x02 leaf and 0x03 node, so it is
    # never a card's (0x00, 0x01) — one-event tenant included.
    if type(row_hashes) is not list and type(row_hashes) is not tuple:
        raise TypeError("row_hashes must be a list or tuple")
    if not row_hashes:
        raise ValueError("a tenant root over no row hashes is not a checkpoint")
    for h in row_hashes:
        if type(h) is not bytes:
            raise TypeError("each row_hash must be exact bytes")
        if len(h) != 32:
            raise ValueError("each row_hash must be 32 bytes")

    def tree(leaves):
        n = len(leaves)
        if n == 1:
            return leaves[0]
        k = 1
        while k * 2 < n:
            k *= 2
        return hashlib.sha256(b"\x03" + tree(leaves[:k])
                              + tree(leaves[k:])).digest()
    return tree([hashlib.sha256(b"\x02" + h).digest() for h in row_hashes])


def _tenant_prefix_root(events, first: int, to: int) -> bytes | None:
    """Recompute the tenant Merkle root over the contiguous integer sequence
    `first..to` carried in `events`, or None when `events` does not carry
    every exact integer sequence from `first` through `to` in order without
    gaps or duplicates (#3742)."""
    if type(events) is not list and type(events) is not tuple:
        return None
    if type(first) is not int or type(to) is not int or first < 1 or to < first:
        return None
    expected_len = to - first + 1
    inside = []
    expected_seq = first
    past_to = False
    for e in events:
        if type(e) is not dict or "seq" not in e or "row_hash" not in e:
            return None
        seq = e["seq"]
        if type(seq) is not int:
            return None
        if seq > to:
            past_to = True
            continue
        if past_to or seq != expected_seq:
            return None
        rh = e["row_hash"]
        if type(rh) is not bytes or len(rh) != 32:
            return None
        inside.append(rh)
        expected_seq += 1
    if not inside or len(inside) != expected_len:
        return None
    return _tenant_root(inside)


def _checkpoint_digest(root: bytes, seq_from: int, seq_to: int) -> bytes:
    # MUST match store/anchor.py.checkpoint_digest byte-for-byte, re-stated
    # here so the verifier trusts no producer (D-141). The token signs the
    # root BOUND TO its seq range, so a bundle that relabels the range — or
    # claims a head it does not carry — makes the token refuse.
    if type(root) is not bytes:
        raise TypeError("root must be exact bytes")
    if len(root) != 32:
        raise ValueError("root must be 32 bytes")
    if type(seq_from) is not int or type(seq_to) is not int:
        raise TypeError("seq_from and seq_to must be exact int")
    if not (0 <= seq_from < 2**64) or not (0 <= seq_to < 2**64):
        raise ValueError("seq_from and seq_to must be in [0, 2**64)")
    return hashlib.sha256(
        root + seq_from.to_bytes(8, "big") + seq_to.to_bytes(8, "big")).digest()


_GAP = ("event seq {seq!r} carries a tenant_path, and {why} — a gap passes "
        "only under an audit path into a verified tenant checkpoint (format "
        "version 2's card-scoped route)")


def _path_root(row_hash: bytes, path) -> bytes | None:
    """The root an audit path reaches from `row_hash`'s TENANT leaf
    (`sha256(0x02 ‖ row_hash)`), each step `["L"|"R", 64 lowercase hex]`
    naming the side its sibling sits on, hashed with the tenant node byte
    (0x03); None when the path cannot be read. It is the CLI's
    `path_root`, in the same order. No leaf index and no tree size is read:
    the verdict rests on neither (the lead's D12(f))."""
    if type(row_hash) is not bytes or len(row_hash) != 32 or type(path) is not list:
        return None
    h = hashlib.sha256(b"\x02" + row_hash).digest()
    for step in path:
        if not (type(step) is list and len(step) == 2
                and type(step[0]) is str and step[0] in ("L", "R")
                and type(step[1]) is str and len(step[1]) == 64
                and all(c in "0123456789abcdef" for c in step[1])):
            return None
        sib = bytes.fromhex(step[1])
        h = hashlib.sha256(b"\x03" + (sib + h if step[0] == "L"
                                       else h + sib)).digest()
    return h


def _scoped_anchor(gapped, tenant, rows, trusted_ca_pem):
    """((name, seq_from, seq_to, when), None) for the ONE tenant checkpoint
    that every event carrying a `tenant_path` (`gapped`; every gap is one)
    reaches by its audit path, whose token verifies against the pin over
    `checkpoint_digest(root, seq_from, seq_to)` (the card's path and
    imprint rule) and whose signed range holds each of their seqs; else
    (None, why). Such an event of another tenant than the bundle's first
    event never passes. The root's kind is re-derived from the path's
    domain bytes, never declared."""
    root = None
    for e in gapped:
        if e["tenant_id"] != tenant:
            return None, _GAP.format(seq=e["seq"], why="it is another "
                                     "tenant's event than the bundle's first")
        got = _path_root(e["row_hash"], e["tenant_path"])
        if got is None:
            return None, _GAP.format(seq=e["seq"], why="its audit path "
                                     "cannot be read")
        if root is not None and got != root:
            return None, _GAP.format(seq=e["seq"], why="its audit path "
                                     "reaches another root than the gap "
                                     "before it")
        root = got
    for name, cp, _ in sorted((o for o in rows if not o[2]
                               and o[1]["root_hash"] == root),
                              key=lambda o: o[0]):
        if not all(type(e["seq"]) is int and cp["seq_from"] <= e["seq"]
                   <= cp["seq_to"] for e in gapped):
            continue
        token = base64.b64decode(cp["tsa1_ref"])
        if _token_refusal(token, _checkpoint_digest(
                root, cp["seq_from"], cp["seq_to"]), trusted_ca_pem) is None:
            at = _gen_time(token)
            return (name, cp["seq_from"], cp["seq_to"],
                    at.isoformat().replace("+00:00", "Z") if at
                    else "an unreadable genTime"), None
    return None, _GAP.format(seq=gapped[0]["seq"], why="its audit path "
                             "reaches no checkpoint whose token verifies "
                             "against the pinned CA over a range holding it")


def _defect(cp) -> str | None:
    """Why a checkpoint ROW cannot be read — "[field] defect" — or None.
    The stranger's CLI's `row_defect` asks the same questions, in the same
    order, in the same words (P-1b); here the root arrives as `read_export`
    left it — bytes when it decoded, as it came when it did not. A `[row]` or
    `[root_hash]` defect leaves no root, so that row lies over no card's.
    The id is asked LAST (P-2c), and is never printed unless printable."""
    if type(cp) is not dict:
        return "[row] not a JSON object"
    for k in ("root_hash", "tsa1_ref", "seq_from", "seq_to"):
        v = cp.get(k)
        if v is None:
            return f"[{k}] {'null' if k in cp else 'missing'}"
        if k == "root_hash" and type(v) is not bytes:
            return "[root_hash] not base64"
        if k == "tsa1_ref":
            if type(v) is not str:
                return "[tsa1_ref] not base64"
            try:
                base64.b64decode(v, validate=True)
            except (TypeError, ValueError):  # binascii.Error is a ValueError
                return "[tsa1_ref] not base64"
        elif k.startswith("seq") and type(v) is not int:
            return f"[{k}] not an integer"
        elif k.startswith("seq") and not 0 <= v < 2**64:
            return f"[{k}] out of range"
    if cp.get("checkpoint_id") is not None and _printable(
            cp["checkpoint_id"]) is None:
        return "[checkpoint_id] not printable"
    return None


def _printable(k):
    """`k` as the verdict may print it — None when it is not printable
    one-line exact `str` text or an exact printable `int` (a newline or
    subclass override in it would draw a line of its own)."""
    tk = type(k)
    if tk is str:
        return k if k.isprintable() else None
    if tk is int:
        return k if _int_str_defect(k) is None else None
    return None


# a UUID's text, RFC 4122's 8-4-4-4-12 hex digits: the one card_id `detail`
# prints bare, whole-string (`fullmatch`) and ASCII only, as the CLI's UUID
# (door 4621's A5)
_UUID = re.compile(r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")


def _shown(k):
    """A card_id or checkpoint_id as `detail` prints it: bare when it is an
    exact `str` matching a UUID's text, else a safe exact-type representation,
    as the CLI's `shown` (door 4621's A5; door 4624's A2)."""
    tk = type(k)
    if tk is str:
        return k if _UUID.fullmatch(k) else repr(k)
    if tk is int:
        return "<int>" if _int_str_defect(k) is not None else repr(k)
    if tk is bool or tk is _NONE_TYPE or tk is float:
        return repr(k)
    try:
        name = tk.__name__
    except (KeyboardInterrupt, SystemExit):
        raise
    except BaseException:
        name = None
    safe = (
        name
        if (type(name) is str and 0 < len(name) <= 64
            and name.isascii() and name.isidentifier())
        else "object"
    )
    return f"<{safe}>"


def _repr_seq(seq) -> str:
    t_seq = type(seq)
    if t_seq is int:
        return "<int>" if _int_str_defect(seq) is not None else repr(seq)
    if t_seq is str:
        return repr(seq)
    if t_seq is bool or t_seq is _NONE_TYPE or t_seq is float:
        return repr(seq)
    return _shown(seq)


#: the most arrays and objects an export may nest one inside another, its
#: own object the first — the CLI's MAX_DEPTH (door 4624's A1): a layer
#: re-serializes, prints or sorts what it reads, which RECURSES, so a value
#: nested deep enough raised. ponytail: one fixed cap, as the CLI's; widen
#: both only with the format (verifier/EXPORT_FORMAT.md).
MAX_DEPTH = 100
_TOO_DEEP = (f"the bundle cannot be read (it nests more than {MAX_DEPTH} "
             "arrays and objects deep)")


def _too_deep(value) -> bool:
    """Whether `value` nests more than MAX_DEPTH arrays, tuples and objects
    (or contains a reference cycle or a container subclass) — iterative
    post-order DFS in O(V+E) time, never a recursion, safe on cycles and
    shared-reference DAGs; the CLI's `too_deep`."""
    tv0 = type(value)
    if not _is_exact_container(tv0):
        return issubclass(tv0, (dict, list, tuple))
    stack = [(value, 1, False)]
    active: set[int] = set()
    height: dict[int, int] = {}
    while stack:
        v, depth, exiting = stack.pop()
        vid = id(v)
        tv = type(v)
        if exiting:
            active.remove(vid)
            max_child = 0
            if tv is dict:
                for k, c in v.items():
                    if _is_exact_container(type(k)):
                        ch = height[id(k)]
                        if ch > max_child:
                            max_child = ch
                    if _is_exact_container(type(c)):
                        ch = height[id(c)]
                        if ch > max_child:
                            max_child = ch
            else:
                for c in v:
                    if _is_exact_container(type(c)):
                        ch = height[id(c)]
                        if ch > max_child:
                            max_child = ch
            height[vid] = 1 + max_child
            continue
        if depth > MAX_DEPTH or vid in active:
            return True
        if vid in height:
            if depth + height[vid] - 1 > MAX_DEPTH:
                return True
            continue
        active.add(vid)
        stack.append((v, depth, True))
        if tv is dict:
            for k, c in v.items():
                tk = type(k)
                if _is_exact_container(tk):
                    stack.append((k, depth + 1, False))
                elif issubclass(tk, (dict, list, tuple)):
                    return True
                tc = type(c)
                if _is_exact_container(tc):
                    stack.append((c, depth + 1, False))
                elif issubclass(tc, (dict, list, tuple)):
                    return True
        else:
            for c in v:
                tc = type(c)
                if _is_exact_container(tc):
                    stack.append((c, depth + 1, False))
                elif issubclass(tc, (dict, list, tuple)):
                    return True
    return False


_NONE_TYPE = type(None)
#: Upper bound on expanded tree node count (counting shared DAG references at
#: their full expansion) to prevent exponential amplification DoS in downstream
#: tree walkers such as `json.dumps`.
MAX_NODES = 1_000_000
#: Upper bound on expanded canonical JSON byte length (counting shared DAG
#: references at their full expansion) to prevent exponential byte
#: amplification DoS in downstream tree walkers such as `json.dumps`.
MAX_BYTES = 32 * 1024 * 1024
_TOO_LARGE = (
    f"the bundle cannot be read (it expands to more than {MAX_NODES} values)"
)
_TOO_LARGE_BYTES = (
    f"the bundle cannot be read (it expands to more than {MAX_BYTES} bytes)"
)
_NON_EXACT_VALUE = (
    "the bundle cannot be read (TypeError: non-exact value type in export)"
)
_NON_STRING_KEY_ERR = (
    "the bundle cannot be read "
    "(TypeError: export string dict key required)"
)
_INT_STR_LIMIT_ERR = (
    "the bundle cannot be read "
    "(ValueError: integer exceeds string conversion limit)"
)
_NON_FINITE_FLOAT_ERR = (
    "the bundle cannot be read "
    "(ValueError: non-finite float in export)"
)


def _is_exact_scalar(t, *, allow_bytes: bool = True) -> bool:
    """Strict pointer-identity (`is`) exact scalar type check so metaclasses
    overriding `__hash__`/`__eq__` can never spoof membership."""
    return (t is _NONE_TYPE or t is bool or t is int
            or t is float or t is str or (allow_bytes and t is bytes))


def _is_exact_container(t) -> bool:
    """Strict pointer-identity (`is`) exact container type check."""
    return t is dict or t is list or t is tuple


def _int_str_defect(v: int) -> str | None:
    """Reject exact integers that exceed Python's int-to-str digit limit
    (queried dynamically via `sys.get_int_max_str_digits()`), or exceed a
    14,000-bit safety cap when the interpreter limit is disabled (`0`)."""
    bits = v.bit_length()
    limit = sys.get_int_max_str_digits()
    if limit == 0:
        return _INT_STR_LIMIT_ERR if bits > 14_000 else None
    low = (limit * 3321928) // 1_000_000
    if bits <= low:
        return None
    high = (limit * 3321929 + 999_999) // 1_000_000 + 1
    if bits >= high:
        return _INT_STR_LIMIT_ERR
    try:
        str(v)
    except ValueError:
        return _INT_STR_LIMIT_ERR
    return None


def _float_defect(v: float) -> str | None:
    """Reject exact NaN / +/-Infinity floats (invalid in RFC 8259 JSON)."""
    if v != v or v == float("inf") or v == float("-inf"):
        return _NON_FINITE_FLOAT_ERR
    return None


def _str_json_bytes(s: str) -> int:
    """Exact UTF-8 byte length of `json.dumps(s, ensure_ascii=True)`,
    bounded early above `MAX_BYTES` without allocating oversized buffers."""
    n = len(s)
    if n + 2 > MAX_BYTES:
        return MAX_BYTES + 1
    if s.isascii() and s.isprintable():
        return n + 2 + s.count('"') + s.count("\\")
    total = 2
    chunk = 65536
    for i in range(0, n, chunk):
        total += len(json.dumps(s[i:i + chunk], ensure_ascii=True)) - 2
        if total > MAX_BYTES:
            return total
    return total


def _scalar_json_bytes(x, tx, str_cache: dict[int, int]) -> int:
    """Serialized JSON byte cost of an already-validated exact scalar."""
    if tx is str:
        sid = id(x)
        cached = str_cache.get(sid)
        if cached is None:
            cached = _str_json_bytes(x)
            str_cache[sid] = cached
        return cached
    if tx is bytes:
        return len(x)
    if tx is int:
        bits = x.bit_length()
        return 1 + (bits * 30103) // 100000 + (1 if x < 0 else 0)
    if tx is bool:
        return 4 if x else 5
    if tx is _NONE_TYPE:
        return 4
    return len(repr(x))


def _materialize_exact(value, *, allow_bytes: bool = True):
    """Iteratively validate that every container and scalar reachable from
    `value` has an exact built-in type (`dict`/`list`/`tuple`/`str`/`bytes`/
    `int`/`float`/`bool`/`None` — never a subclass, custom object, or
    metaclass spoof), every dict key is an exact valid `str`, the graph is
    acyclic, nests at most `MAX_DEPTH` containers deep, expands to at most
    `MAX_NODES` values and `MAX_BYTES` serialized bytes, carries only finite
    floats, and carries no integer exceeding Python's int-to-str limit,
    returning a fresh exact-type copy in O(V+E) time with zero recursion.

    Returns `(materialized, None)` on success, or `(None, detail)` on refusal.
    Never invokes any subclass or metaclass dunder (`__hash__`, `__eq__`,
    `__ne__`, `__iter__`, `__getitem__`, `__contains__`, `__format__`,
    `__repr__`)."""
    tv = type(value)
    if _is_exact_scalar(tv, allow_bytes=allow_bytes):
        if tv is int:
            int_err = _int_str_defect(value)
            if int_err is not None:
                return None, int_err
        elif tv is float:
            flt_err = _float_defect(value)
            if flt_err is not None:
                return None, flt_err
        elif tv is str:
            if _str_json_bytes(value) > MAX_BYTES:
                return None, _TOO_LARGE_BYTES
        elif tv is bytes:
            if len(value) > MAX_BYTES:
                return None, _TOO_LARGE_BYTES
        return value, None
    if not _is_exact_container(tv):
        return None, _NON_EXACT_VALUE
    stack = [(value, 1, False)]
    active: set[int] = set()
    height: dict[int, int] = {}
    nodes: dict[int, int] = {}
    byte_size: dict[int, int] = {}
    memo: dict[int, object] = {}
    str_cache: dict[int, int] = {}
    unique_bytes = 0
    while stack:
        v, depth, exiting = stack.pop()
        vid = id(v)
        tv = type(v)
        if exiting:
            active.remove(vid)
            max_child = 0
            total_nodes = 1
            total_bytes = 2
            if tv is dict:
                out_d = {}
                first = True
                for k, val in v.items():
                    total_nodes += 1
                    total_bytes += (0 if first else 1) + _scalar_json_bytes(k, str, str_cache) + 1
                    first = False
                    if total_nodes > MAX_NODES:
                        return None, _TOO_LARGE
                    if total_bytes > MAX_BYTES:
                        return None, _TOO_LARGE_BYTES
                    tval = type(val)
                    if _is_exact_container(tval):
                        valid = id(val)
                        ch = height[valid]
                        if ch > max_child:
                            max_child = ch
                        total_nodes += nodes[valid]
                        total_bytes += byte_size[valid]
                        mval = memo[valid]
                    else:
                        total_nodes += 1
                        total_bytes += _scalar_json_bytes(val, tval, str_cache)
                        mval = val
                    if total_nodes > MAX_NODES:
                        return None, _TOO_LARGE
                    if total_bytes > MAX_BYTES:
                        return None, _TOO_LARGE_BYTES
                    out_d[k] = mval
                memo[vid] = out_d
            elif tv is list:
                out_l = []
                first = True
                for item in v:
                    if not first:
                        total_bytes += 1
                    first = False
                    ti = type(item)
                    if _is_exact_container(ti):
                        iid = id(item)
                        ch = height[iid]
                        if ch > max_child:
                            max_child = ch
                        total_nodes += nodes[iid]
                        total_bytes += byte_size[iid]
                        out_l.append(memo[iid])
                    else:
                        total_nodes += 1
                        total_bytes += _scalar_json_bytes(item, ti, str_cache)
                        out_l.append(item)
                    if total_nodes > MAX_NODES:
                        return None, _TOO_LARGE
                    if total_bytes > MAX_BYTES:
                        return None, _TOO_LARGE_BYTES
                memo[vid] = out_l
            else:
                out_t = []
                first = True
                for item in v:
                    if not first:
                        total_bytes += 1
                    first = False
                    ti = type(item)
                    if _is_exact_container(ti):
                        iid = id(item)
                        ch = height[iid]
                        if ch > max_child:
                            max_child = ch
                        total_nodes += nodes[iid]
                        total_bytes += byte_size[iid]
                        out_t.append(memo[iid])
                    else:
                        total_nodes += 1
                        total_bytes += _scalar_json_bytes(item, ti, str_cache)
                        out_t.append(item)
                    if total_nodes > MAX_NODES:
                        return None, _TOO_LARGE
                    if total_bytes > MAX_BYTES:
                        return None, _TOO_LARGE_BYTES
                memo[vid] = tuple(out_t)
            height[vid] = 1 + max_child
            nodes[vid] = total_nodes
            byte_size[vid] = total_bytes
            continue
        if depth > MAX_DEPTH or vid in active:
            return None, _TOO_DEEP
        if vid in memo:
            if depth + height[vid] - 1 > MAX_DEPTH:
                return None, _TOO_DEEP
            continue
        active.add(vid)
        stack.append((v, depth, True))
        unique_bytes += 2
        if unique_bytes > MAX_BYTES:
            return None, _TOO_LARGE_BYTES
        if tv is dict:
            for k, val in v.items():
                if type(k) is not str:
                    return None, _NON_STRING_KEY_ERR
                k_defect = _string_defect(k)
                if k_defect is not None:
                    return None, (
                        "the bundle cannot be read "
                        f"(ValueError: export string {k_defect})"
                    )
                unique_bytes += _scalar_json_bytes(k, str, str_cache) + 1
                if unique_bytes > MAX_BYTES:
                    return None, _TOO_LARGE_BYTES
                tval = type(val)
                if _is_exact_container(tval):
                    stack.append((val, depth + 1, False))
                elif not _is_exact_scalar(tval, allow_bytes=allow_bytes):
                    return None, _NON_EXACT_VALUE
                else:
                    if tval is int:
                        int_err = _int_str_defect(val)
                        if int_err is not None:
                            return None, int_err
                    elif tval is float:
                        flt_err = _float_defect(val)
                        if flt_err is not None:
                            return None, flt_err
                    unique_bytes += _scalar_json_bytes(val, tval, str_cache)
                    if unique_bytes > MAX_BYTES:
                        return None, _TOO_LARGE_BYTES
        else:
            for item in v:
                ti = type(item)
                if _is_exact_container(ti):
                    stack.append((item, depth + 1, False))
                elif not _is_exact_scalar(ti, allow_bytes=allow_bytes):
                    return None, _NON_EXACT_VALUE
                else:
                    if ti is int:
                        int_err = _int_str_defect(item)
                        if int_err is not None:
                            return None, int_err
                    elif ti is float:
                        flt_err = _float_defect(item)
                        if flt_err is not None:
                            return None, flt_err
                    unique_bytes += _scalar_json_bytes(item, ti, str_cache)
                    if unique_bytes > MAX_BYTES:
                        return None, _TOO_LARGE_BYTES
    return memo[id(value)], None


#: The longest a remembered token check may stand, and the most answers one
#: memory holds (two to a token).
TOKEN_MEMORY_SECONDS = 24 * 60 * 60
TOKEN_MEMORY_ENTRIES = 8192


class TokenMemory:
    """Token checks that PASSED, kept by ONE long-running caller so its next
    self-check does not ask openssl again over the same bytes. The worker's
    loop makes one for its terminal organ, whose bundle carries every token
    the campus ever earned. Nobody else passes one: an export a person
    takes and the CLI ask openssl every time.

    **ONLY OPENSSL'S ANSWER IS KEPT.** The caller still recomputes every
    hash, leaf, root and range, and asks with what it recomputed.
      * THE KEY is a sha256 over every byte openssl is given (the token, the
        digest, the pinned CA), each behind its own length. Any other byte
        is another key, and is asked.
      * ONLY A PASS. A refusal, a timeout or an exception is never kept.
      * THE CLOCK is openssl's other input, through the dates certificates
        begin and end. So a pass is kept only when no date in the token or
        in the pin's certificates lies inside the entry's life
        (`_no_date_inside`): openssl's answer is then the same at every
        instant of it, and it is asked for the first and the last by name
        (`-attime`), so a step of the machine's clock during a call cannot
        place an entry where openssl was not asked. A certificate that ends
        sooner, or two of one authority with a gap between them, is asked
        about on every call, as without a memory.
      * THE AGE is spread by the key over the second half of
        TOKEN_MEMORY_SECONDS: tokens first read together (a restart) do not
        all come due together. A day, and not the certificate's whole life,
        bounds what the key does not hold: the openssl installed here.
      * BOUNDED: at TOKEN_MEMORY_ENTRIES what has aged out is dropped, and
        if nothing has, the newest answer is not kept (dropping the oldest
        would miss every token of a campus one larger than the bound).
    It holds hashes and times, never a row or a token."""

    def __init__(self):
        self._kept: dict[bytes, tuple] = {}  # key -> (from, until, answer)

    @staticmethod
    def key(kind: bytes, *parts: bytes) -> bytes:
        h = hashlib.sha256()
        for part in (kind, *parts):
            h.update(len(part).to_bytes(8, "big") + part)
        return h.digest()

    @staticmethod
    def until(key: bytes, since: int) -> int:
        spread = 1 + int.from_bytes(key[:4], "big") / 2**32
        return int(since + TOKEN_MEMORY_SECONDS / 2 * spread)

    def recall(self, key: bytes):
        since, until, answer = self._kept.get(key, (0, -1, None))
        return answer if since <= time.time() <= until else None

    def keep(self, key: bytes, since: int, until: int, answer) -> bool:
        """Whether it is kept: a full memory takes no new key."""
        if key not in self._kept and len(self._kept) >= TOKEN_MEMORY_ENTRIES:
            now = time.time()
            self._kept = {k: v for k, v in self._kept.items()
                          if v[0] <= now <= v[1]}
            if len(self._kept) >= TOKEN_MEMORY_ENTRIES:
                return False
        self._kept[key] = (since, until, answer)
        return True


#: A certificate's date as DER writes it (RFC 5280 4.1.2.5), at every offset.
_DATE_RE = re.compile(rb"(?=((?:[0-9]{2})?[0-9]{12})Z)")
#: What stands between the parts of a date split into parts: a short length.
_PART_RE = re.compile(rb"[^0-9Z]{0,20}[\0-\x0f]")


def _no_date_inside(token_der: bytes, ca_pem: bytes,
                    since: int, until: int) -> bool:
    """True when nothing in the token or in the pin's certificates that
    reads as a date lies in `since`..`until`, both included. It searches the
    BYTES and knows no structure, so no certificate is missed for where it
    lies; a date that is no certificate's (the token's own genTime) only
    costs one more question. False too for a pin that is not all
    certificates, and for digits that are no real date. A date split into
    parts, which openssl reads and RFC 5280 (DER) forbids, is found too,
    unless a part is itself in parts: that tag, 0x37, reads as a digit."""
    pinned = re.findall(rb"-----BEGIN CERTIFICATE-----([^-]*)"
                        rb"-----END CERTIFICATE-----", ca_pem)
    if len(pinned) != ca_pem.count(b"-----BEGIN"):
        return False
    try:
        for der in (token_der, *(base64.b64decode(
                b"".join(p.split()), validate=True) for p in pinned)):
            for text in (_DATE_RE.findall(der)
                         + _DATE_RE.findall(_PART_RE.sub(b"", der))):
                if len(text) == 12:
                    text = (b"19" if text >= b"50" else b"20") + text
                at = datetime(int(text[:4]), *(
                    int(text[i:i + 2]) for i in range(4, 14, 2)),
                    tzinfo=timezone.utc).timestamp()
                if since <= at <= until:
                    return False
    except ValueError:
        return False
    return True


def _token_refusal(token_der: bytes, digest: bytes, ca_pem: bytes,
                   memory: TokenMemory | None = None) -> str | None:
    """Why the token does NOT verify over `digest` against the pinned CA —
    `ts-verify failed`, or `imprint algorithm not sha256` — or None when it
    does. `-digest` compares the imprint's bytes, never its algorithm, so
    the VERIFIED token's own `Hash Algorithm:` line — the line right before
    its first `Message data:`, the CLI's read — must say sha256 (P-2c)."""
    if type(token_der) is not bytes or not token_der:
        return "ts-verify failed"
    if type(digest) is not bytes or len(digest) != 32:
        return "ts-verify failed"
    if type(ca_pem) is not bytes or not ca_pem:
        return "ts-verify failed"
    if memory is not None:
        key = memory.key(b"verified", token_der, digest, ca_pem)
        if memory.recall(key):
            return None
    with tempfile.TemporaryDirectory() as d:
        tp = os.path.join(d, "token.tsr")
        cp = os.path.join(d, "ca.crt")
        with open(tp, "wb") as f:
            f.write(token_der)
        with open(cp, "wb") as f:
            f.write(ca_pem)
        verify = ["openssl", "ts", "-verify", "-digest", digest.hex(),
                  "-in", tp, "-CAfile", cp]
        # with a memory openssl is told the instant, and the entry begins
        # at that one; without, openssl reads the clock itself
        since = int(time.time())
        as_of = [] if memory is None else ["-attime", str(since)]
        if not _says_ok(subprocess.run(
                [*verify, *as_of], capture_output=True, timeout=_TIMEOUT)):
            return "ts-verify failed"
        text = subprocess.run(
            ["openssl", "ts", "-reply", "-in", tp, "-token_out", "-text"],
            capture_output=True, text=True, timeout=_TIMEOUT).stdout
        if not text.partition("\nMessage data:\n")[0].endswith(
                "\nHash Algorithm: sha256"):
            return "imprint algorithm not sha256"
        if memory is not None:
            until = memory.until(key, since)
            # the genTime, from the text just read (`_gen_time` reads the
            # same command's): it is in the token's bytes, so no clock moves it
            at = _time_in(text)
            # the look-ahead takes the place of `_gen_time`'s own read, so
            # it is asked only when that one is spared: a token a full
            # memory has no room for costs what it costs without a memory
            kept = at is not None and memory.keep(
                memory.key(b"genTime", token_der), since, until, at)
            try:
                if kept and _no_date_inside(
                        token_der, ca_pem, since, until) and _says_ok(
                        subprocess.run([*verify, "-attime", str(until)],
                                       capture_output=True,
                                       timeout=_TIMEOUT)):
                    memory.keep(key, since, until, True)
            except (OSError, subprocess.SubprocessError):
                pass  # it verifies now, and is not remembered
    return None


def _says_ok(r) -> bool:
    return r.returncode == 0 and b"Verification: OK" in r.stdout + r.stderr


def _gen_time(token_der: bytes,
              memory: TokenMemory | None = None) -> datetime | None:
    """The token's genTime — the instant the authority signed — in UTC; None
    if none renders. Read ONLY from the SIGNED TimeStampToken inside the
    reply: `ts -reply -token_out -text` prints that token's TSTInfo and
    nothing else, and it is called only once the reply has VERIFIED — so the
    time is the authority's signed word, never the bundle's. NEVER the
    reply's own `-text`: it prints the PKIStatusInfo first, and a bundle can
    fill that unsigned status text with a `Time stamp:` line of its own —
    door 4483 B1 planted `Jan  1 00:00:00 2001 GMT` there, and this reader's
    first version reported it for a genuine token."""
    if type(token_der) is not bytes or not token_der:
        return None
    if memory is not None:
        at = memory.recall(memory.key(b"genTime", token_der))
        if at is not None:
            return at
    with tempfile.TemporaryDirectory() as d:
        tp = os.path.join(d, "token.tsr")
        with open(tp, "wb") as f:
            f.write(token_der)
        r = subprocess.run(["openssl", "ts", "-reply", "-in", tp,
                            "-token_out", "-text"],
                           capture_output=True, timeout=_TIMEOUT)
    return _time_in(r.stdout.decode("ascii", "replace"))


def _time_in(text: str) -> datetime | None:
    m = re.search(r"^Time stamp: (.+) GMT$", text, re.M)
    if m is None:
        return None
    t = m.group(1)  # "Sep 24 08:23:01 2026", or "…:01.863 2026" if the TSA
    try:            # carries fractions (openssl pads the day with a space)
        return datetime.strptime(
            t, "%b %d %H:%M:%S.%f %Y" if "." in t else "%b %d %H:%M:%S %Y"
        ).replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _verify_leaf_sources(events):
    """Check signed routing links and ratification precedence across events."""
    if type(events) is not list and type(events) is not tuple:
        return "events must be a list", []
    routes, verified, legacy = {}, [], []
    first_ratifications = {}
    seen_int_seqs: set[int] = set()
    seen_str_seqs: set[str] = set()
    selection_classes = ("operator_attestation", "reporter_ride_back")
    # Pass 1: validate event metadata shapes and seqs, reject duplicate seqs
    # regardless of input order, and index earliest ratifications + routes.
    for event in events:
        if type(event) is not dict:
            return "event row must be a JSON object", []
        seq = event.get("seq")
        t_seq = type(seq)
        tenant, card = event.get("tenant_id"), event.get("card_id")
        literal = event.get("literal")
        actor_type = event.get("actor_type")
        if (type(literal) is not str or type(tenant) is not str
                or (card is not None and type(card) is not str)):
            return f"event seq {_repr_seq(seq)}: invalid event metadata types", []
        if t_seq is int:
            if seq < 1 or _int_str_defect(seq) is not None:
                return f"event seq {_repr_seq(seq)}: seq must be a positive integer", []
            if seq in seen_int_seqs:
                return f"event seq {_repr_seq(seq)}: duplicate event seq", []
            seen_int_seqs.add(seq)
        elif t_seq is str:
            if seq in seen_str_seqs:
                return f"event seq {_repr_seq(seq)}: duplicate event seq", []
            seen_str_seqs.add(seq)
        else:
            return f"event seq {_repr_seq(seq)}: seq must be a positive integer", []
        if literal in ("claim.ratified", "claim.reratified"):
            if t_seq is not int:
                return f"event seq {_repr_seq(seq)}: {literal} seq must be a positive integer", []
            # The producer refuses machine fallback when a ratification
            # row exists, even if that row supplies no usable leaf.
            prev_rat = first_ratifications.get((tenant, card))
            if prev_rat is None or seq < prev_rat:
                first_ratifications[(tenant, card)] = seq
        payload = event.get("payload")
        if (type(payload) is dict
                and literal in ("route.resolved", "route.exception")
                and type(actor_type) is str and actor_type == "system_job"
                and t_seq is int):
            routes[(tenant, card, seq)] = payload
    # Pass 2: validate verification selections and confirmations against indexed
    # ratifications and routes.
    for event in events:
        seq = event.get("seq")
        tenant, card = event.get("tenant_id"), event.get("card_id")
        literal = event.get("literal")
        actor_type = event.get("actor_type")
        payload = event.get("payload")
        if literal in ("verification.class_selected", "verification.confirmed"):
            if type(payload) is not dict:
                return f"event seq {_repr_seq(seq)}: {literal} payload must be a JSON object", []
            if literal == "verification.confirmed":
                if "_class_selection_staging_id" in payload:
                    return (f"event seq {_repr_seq(seq)}: leaked _class_selection_staging_id "
                            "on verification.confirmed"), []
                continue
            if "_leaf_source_staging_id" in payload:
                return (f"event seq {_repr_seq(seq)}: leaked _leaf_source_staging_id "
                        "on verification.class_selected"), []
        if literal != "verification.class_selected":
            continue
        selection = payload.get("class")
        leaf_source = payload.get("leaf_source")
        machine = (type(selection) is str and selection in selection_classes
                   and type(leaf_source) is str and leaf_source == "machine")
        if "leaf_proof_version" not in payload:
            if machine:
                legacy.append(f"legacy source: {selection} seq {_repr_seq(seq)} has no recorded routing link")
            continue
        version = payload["leaf_proof_version"]
        if type(version) is not int or version != 1:
            return f"event seq {_repr_seq(seq)}: unknown leaf proof version", []
        source_seq = payload.get("leaf_seq")
        run = payload.get("issue_class_run")
        leaf = payload.get("leaf")
        if (not machine or type(actor_type) is not str or actor_type != "human"
                or card is None
                or type(seq) is not int or seq < 1 or _int_str_defect(seq) is not None
                or type(source_seq) is not int or _int_str_defect(source_seq) is not None
                or not 0 < source_seq < seq
                or type(leaf) is not str or not leaf
                or type(run) is not str or not run):
            return f"event seq {_repr_seq(seq)}: invalid machine selection or routing link", []
        ratification = first_ratifications.get((tenant, card))
        if ratification is not None and ratification <= seq:
            return (f"event seq {_repr_seq(seq)}: earlier ratification seq "
                    f"{_repr_seq(ratification)} takes precedence over machine selection", [])
        route = routes.get((tenant, card, source_seq))
        route_leaf = route.get("issue_class") if route is not None else None
        route_run = route.get("issue_class_run") if route is not None else None
        if (route is None or type(route_leaf) is not str or route_leaf != leaf
                or type(route_run) is not str or route_run != run):
            return (f"event seq {_repr_seq(seq)}: routing seq {_repr_seq(source_seq)} "
                    "does not supply this leaf and run"), []
        verified.append(
            f"verified source: {selection} seq {_repr_seq(seq)} "
            f"uses routing seq {_repr_seq(source_seq)}"
        )
    return None, verified + legacy if verified else verified


def verify_export(export: dict, *, trusted_ca_pem: bytes,
                  expected_head: dict | None = None,
                  token_memory: TokenMemory | None = None) -> VerifyResult:
    """Verify an export end to end against a PINNED, caller-supplied CA.
    No DB, no trust in our producers, no trust in the export's own CA.

    `expected_head`, when given, is the tenant's true chain head obtained
    OUT OF BAND — `{"seq": int, "row_hash": bytes}` — pinned exactly as the
    CA is pinned. Genesis-rooting binds the chain's PREFIX but not its head:
    a bundle with a whole trailing card deleted is still validly rooted and
    cannot be told from the complete record by inspection alone (D-141 /
    the reckoning's BLOCKER). Pinning the head closes that gap; WITHOUT a
    pin the verdict still passes but its `detail` says the head is
    unpinned, because a self-contained bundle cannot prove its own head.

    `token_memory` is for ONE caller, the worker's own repeated self-check
    (`TokenMemory` says what it may answer). Left out, as every other caller
    leaves it, openssl is asked about every token on every call."""
    if type(trusted_ca_pem) is not bytes:
        return _fail("unusable", "the bundle cannot be read "
                     "(TypeError: trusted_ca_pem must be exact bytes)")
    if token_memory is not None and type(token_memory) is not TokenMemory:
        return _fail("unusable", "the bundle cannot be read "
                     "(TypeError: token_memory must be an exact TokenMemory)")
    if expected_head is not None:
        if type(expected_head) is not dict:
            return _fail("unusable", "the bundle cannot be read "
                         "(TypeError: expected_head must be a dict)")
        expected_head, head_err = _materialize_exact(expected_head)
        if head_err is not None:
            return _fail("unusable", head_err)
        if "seq" not in expected_head or "row_hash" not in expected_head:
            return _fail("unusable", "the bundle cannot be read "
                         "(KeyError: expected_head must carry 'seq' and "
                         "'row_hash')")
        if type(expected_head["row_hash"]) is not bytes:
            return _fail("unusable", "the bundle cannot be read "
                         "(TypeError: expected_head['row_hash'] must be bytes)")
        if len(expected_head["row_hash"]) != 32:
            return _fail("unusable", "the bundle cannot be read "
                         "(ValueError: expected_head['row_hash'] must be "
                         "32 bytes)")
        t_seq = type(expected_head["seq"])
        if t_seq is not int and t_seq is not str:
            return _fail("unusable", "the bundle cannot be read "
                         "(TypeError: expected_head['seq'] must be int or str)")
        if t_seq is int and expected_head["seq"] < 1:
            return _fail("unusable", "the bundle cannot be read "
                         "(ValueError: expected_head['seq'] must be >= 1)")
        if t_seq is str:
            head_str_defect = _string_defect(expected_head["seq"])
            if head_str_defect is not None:
                return _fail("unusable", "the bundle cannot be read "
                             f"(ValueError: expected_head string "
                             f"{head_str_defect})")
        expected_head = {
            "seq": expected_head["seq"],
            "row_hash": expected_head["row_hash"],
        }
    export, mat_err = _materialize_exact(export)  # exact types + depth/cycle
    if mat_err is not None:
        return _fail("unusable", mat_err)
    string_defect = _find_string_defect(export)
    if string_defect is not None:
        return _fail("unusable", "the bundle cannot be read "
                     f"(ValueError: export string {string_defect})")
    if type(export) is not dict:
        return _fail("unusable", "the bundle cannot be read "
                     "(TypeError: export must be a dict)")
    # the version (2026-10-31): none is version 1, judged exactly as before;
    # 2 widens (e) by the tenant checkpoint; anything else is never read
    v2 = "format_version" in export
    if v2 and not (type(export["format_version"]) is int
                   and export["format_version"] == FORMAT_VERSION):
        return _fail("unusable", _UNKNOWN_VERSION)
    for top_key in ("events", "card_merkle", "checkpoints"):
        if top_key not in export:
            return _fail("unusable", "the bundle cannot be read "
                         f"(KeyError: {top_key!r})")
        if type(export[top_key]) is not list:
            return _fail("unusable", "the bundle cannot be read "
                         f"(TypeError: {top_key!r} must be a list)")
    for e in export["events"]:
        if type(e) is not dict:
            return _fail("unusable", "the bundle cannot be read "
                         "(TypeError: event row must be a dict)")
    try:  # a seq the sort cannot order is the CLI's UNUSABLE (door 4624's
        # A4): it raised here
        events = sorted(export["events"], key=lambda e: e["seq"])
    except (KeyError, TypeError) as e:
        return _fail("unusable", "the bundle cannot be read "
                     f"({type(e).__name__}: {e})")
    for e in events:
        for bin_key in ("canonical_bytes", "prev_hash", "row_hash"):
            if bin_key not in e:
                return _fail("unusable", "the bundle cannot be read "
                             f"(KeyError: {bin_key!r})")
            val = e[bin_key]
            if bin_key == "prev_hash":
                if val is not None and type(val) is not bytes:
                    return _fail("unusable", "the bundle cannot be read "
                                 "(TypeError: event 'prev_hash' must be "
                                 "bytes or None)")
            elif type(val) is not bytes:
                return _fail("unusable", "the bundle cannot be read "
                             f"(TypeError: event {bin_key!r} must be bytes)")
    for m in export["card_merkle"]:
        if type(m) is not dict:
            return _fail("unusable", "the bundle cannot be read "
                         "(TypeError: card_merkle row must be a dict)")
        if "leaf_hash" not in m:
            return _fail("unusable", "the bundle cannot be read "
                         "(KeyError: 'leaf_hash')")
        if type(m["leaf_hash"]) is not bytes:
            return _fail("unusable", "the bundle cannot be read "
                         "(TypeError: card_merkle 'leaf_hash' must be bytes)")
    # every checkpoint ROW read on its own (P-1b): (name, row, defect) for
    # each one whose root reads; the malformed ones named
    rows, malformed = [], []
    for i, cp in enumerate(export["checkpoints"]):
        defect = _defect(cp)
        # its id only when printable one-line text (P-2c), and bare only as
        # a UUID's text (door 4624's A2)
        k = (_printable(cp.get("checkpoint_id")) if type(cp) is dict
             else None)
        if defect:
            malformed.append(f"row #{i}" + (f" (checkpoint {_shown(k)})"
                                            if k else "") + f" {defect}")
            if defect.startswith(("[row]", "[root_hash]")):
                continue
        rows.append((_shown(k) if k else f"#{i}", cp, defect))
    if malformed and len(malformed) == len(export["checkpoints"]):
        # one line, as the CLI's: the first three rows named, the rest counted
        return _fail("unusable", "no checkpoint row can be read — "
                     + "; ".join(malformed[:3])
                     + (f"; and {len(malformed) - 3} more"
                        if len(malformed) > 3 else ""))
    if not events:
        return _fail("chain", "the export carries no events")

    # (a) CANONICAL — the bytes reflect the event's own columns.
    #     An event's seq is printed as its repr in every `detail`, as the
    #     head check and the CLI print it: an integer's is its digits; a
    #     string's is quoted and escaped, so a line break in it draws no
    #     line of its own (door 4607's A4).
    for e in events:
        try:
            envelope = {
                "tenant_id": e["tenant_id"], "seq": e["seq"],
                "card_id": e["card_id"], "literal": e["literal"],
                # The two actor COLUMNS are load-bearing for canonical
                # equality: `store/fold.py` hashes an `actor` of exactly
                # {type, ref}. A future producer staging a wider `_actor`
                # must widen this too.
                "actor": {"type": e["actor_type"], "ref": e["actor_ref"]},
                "payload": e["payload"],
            }
        except KeyError as k:  # a field it needs is missing: this layer's
            # refusal, one line, as the CLI's — it raised (door 4621's A9)
            return _fail("canonical", f"event seq {e['seq']!r}: "
                         f"[{k.args[0]}] missing")
        # the export's types, before the bytes, which a bundle can derive
        # over any value — the CLI's check (door 4624's A5); card_id is read
        # at (c), and seq's type is not checked (EXPORT_FORMAT.md says why)
        for field in ("tenant_id", "literal", "actor_type", "actor_ref"):
            if not isinstance(e[field], str) and (
                    field != "actor_ref" or e[field] is not None):
                return _fail("canonical", f"event seq {e['seq']!r}: "
                             f"[{field}] not a string")
        try:
            derived = _canonical(envelope)
        except (TypeError, ValueError) as exc:
            return _fail("unusable", "the bundle cannot be read "
                         f"({type(exc).__name__}: {exc})")
        if derived != e["canonical_bytes"]:
            return _fail("canonical", f"event seq {e['seq']!r}: canonical "
                         "bytes do not reflect the event's columns")

    # (b) CHAIN — row_hash = sha256(prev ‖ canonical), prev linkage,
    #     genesis-rooted, and strictly increasing positive event `seq` (#3407).
    #     Version 2's card-scoped route (2026-10-31, the lead's D12): an
    #     event whose predecessor the bundle does not carry passes only
    #     when it carries a `tenant_path` reaching a verified tenant
    #     checkpoint (`_scoped_anchor`), and every path a bundle carries
    #     must verify; a bundle carrying one never gets the full-chain
    #     verdict. Version 1 never gets the route.
    all_hashes: set[bytes] = {e["row_hash"] for e in events}
    prev, prev_seq, gapped = b"", None, []
    seen_prevs: set[bytes] = set()
    for idx, e in enumerate(events):
        seq = e["seq"]
        t_seq = type(seq)
        if t_seq is int:
            if seq < 1:
                return _fail("chain", f"event seq {seq!r}: seq must be a "
                             "positive integer (>= 1)")
        elif t_seq is not str:
            return _fail("chain", f"event seq {seq!r}: seq must be a "
                         "positive integer")
        if prev_seq is not None and not (prev_seq < seq):
            return _fail("chain", f"event seq {seq!r}: duplicate or "
                         f"non-increasing seq (previous seq {prev_seq!r})")
        prior_seq = prev_seq
        prev_seq = seq
        got_prev = e["prev_hash"] if e["prev_hash"] is not None else b""
        if got_prev != b"" and len(got_prev) != 32:
            return _fail("chain", f"event seq {seq!r}: prev_hash must be "
                         "32 bytes")
        if idx == 0 and got_prev == b"" and t_seq is int and seq != 1:
            return _fail("chain", f"event seq {seq!r}: genesis event with "
                         "empty prev_hash must have seq 1")
        if got_prev != prev:
            if not (v2 and "tenant_path" in e):
                return _fail("chain", f"event seq {seq!r}: prev_hash is "
                             "not the prior row's row_hash (export must be "
                             "genesis-rooted)")
            if idx == 0 and t_seq is int and seq == 1:
                return _fail("chain", f"event seq {seq!r}: seq 1 cannot "
                             "have a non-empty prev_hash")
            if idx > 0 and got_prev == b"":
                return _fail("chain", f"event seq {seq!r}: non-initial "
                             "event cannot have empty prev_hash")
            if (prior_seq is not None and type(prior_seq) is int
                    and t_seq is int and seq == prior_seq + 1):
                return _fail("chain", f"event seq {seq!r}: consecutive "
                             f"seqs {prior_seq} and {seq} cannot have a "
                             "hash-chain gap")
            if got_prev in all_hashes:
                return _fail("chain", f"event seq {seq!r}: prev_hash "
                             "references a non-adjacent event in the bundle")
            gapped.append(e)
        else:
            if (prior_seq is not None and type(prior_seq) is int
                    and t_seq is int and seq != prior_seq + 1):
                return _fail("chain", f"event seq {seq!r}: non-contiguous "
                             f"seq jump from {prior_seq} to {seq} on linked "
                             f"event (expected {prior_seq + 1})")
        if got_prev in seen_prevs:
            return _fail("chain", f"event seq {seq!r}: duplicate prev_hash "
                         "in chain")
        seen_prevs.add(got_prev)
        # got_prev is prev on every linked event, so this is the check as
        # it was; on a gapped one it binds the bytes the path is over
        if hashlib.sha256(got_prev + e["canonical_bytes"]).digest() != e["row_hash"]:
            return _fail("chain", f"event seq {seq!r}: row_hash is not "
                         "sha256(prev ‖ canonical)")
        prev = e["row_hash"]
    scoped = None
    pathed = [e for e in events if v2 and "tenant_path" in e]
    if pathed:  # every gap is among them (above)
        scoped, why = _scoped_anchor(pathed, events[0]["tenant_id"], rows,
                                     trusted_ca_pem)
        if scoped is None:
            return _fail("chain", why)

    # (b′) HEAD — the chain proves its prefix (genesis-rooted) but not its
    #     head. A caller who pinned the true head out of band closes the
    #     clean-tail-drop gap here; `events` is seq-sorted, so the head is
    #     the last one.
    #     It compares the last event's `seq` and `row_hash` with the pin and
    #     says which missed, in the CLI's words (door 4549's A4); a seq that
    #     is not an integer, the bundle's or the pin's, is refused as before,
    #     never ordered (door 4607's A3).
    #     ponytail: past the pin only the last event is compared, as in the
    #     CLI — look the pinned seq's row up when the difference matters.
    if expected_head is not None:
        seq, pin = events[-1]["seq"], expected_head["seq"]
        if seq == pin and events[-1]["row_hash"] != expected_head["row_hash"]:
            return _fail("truncation", f"the chain head is seq {_repr_seq(pin)}, the "
                         "pinned seq, but its row_hash is not the pinned "
                         "row_hash — the head, or an earlier event with the "
                         "chain re-derived after it, was rewritten")
        if type(seq) is not int or type(pin) is not int:
            return _fail("truncation", f"the chain head is seq {_repr_seq(seq)}, "
                         f"not the pinned head seq {_repr_seq(pin)} (not an integer)")
        if seq != pin:
            return _fail("truncation", f"the chain head is seq {seq!r}, " + (
                f"short of the pinned head seq {pin} — the events after seq "
                f"{seq} are missing (a dropped tail)" if seq < pin else
                f"past the pinned head seq {pin} — the bundle runs beyond the "
                "pinned head"))

    # (c) MERKLE + (d) TIMESTAMP — per card; a card is VERIFIED only when
    #     its recomputed root matches a checkpoint whose token verifies
    #     against the PINNED CA — ANY checkpoint over that root (P-1; the
    #     header says why "the last one" was retired).
    #     A card_id is a string or null and an event_id a string, as the
    #     CLI reads them: an array or object as a key raised (door 4621's
    #     A9). A leaf keyed by anything else is no card's leaf, and an event
    #     whose card_id is neither is refused here, on one line. ponytail:
    #     such a leaf row is passed over unnamed, as in the CLI; name it in a
    #     `malformed:` line if a reader needs to see it.
    leaves_by_card = {}
    for m in export["card_merkle"]:
        if isinstance(m.get("card_id"), str) and isinstance(
                m.get("event_id"), str):
            leaves_by_card.setdefault(m["card_id"], {})[m["event_id"]] = \
                m["leaf_hash"]
    cards = {}
    for e in events:
        if e["card_id"] is not None:
            if not isinstance(e["card_id"], str):
                return _fail("merkle", f"event seq {e['seq']!r}: [card_id] "
                             "not a string")
            cards.setdefault(e["card_id"], []).append(e)

    verified_cards = set()
    # the verdict's lines after its first (P-1) — the malformed rows first
    lines = [f"malformed: checkpoint {m}" for m in malformed]

    def said(first):
        return "\n".join([first, *lines])

    for card_id, card_events in cards.items():
        # the card as `detail` prints it: bare when it is a UUID's text, else
        # its repr — a line break in it drew lines of its own (door 4607's
        # A4), and a space ran its text into the line (door 4621's A5)
        card = _shown(card_id)
        card_events.sort(key=lambda e: e["seq"])
        recomputed = [_leaf(e["row_hash"]) for e in card_events]
        stored = leaves_by_card.get(card_id, {})
        for e, leaf in zip(card_events, recomputed):
            eid = e.get("event_id")  # a leaf is keyed by a string (above)
            if not isinstance(eid, str) or stored.get(eid) != leaf:
                # and the field is named when it is the cause, in the CLI's
                # words (door 4624's A6)
                why = "" if isinstance(eid, str) else (
                    f" (event seq {e['seq']!r}: [event_id] "
                    f"{'missing' if 'event_id' not in e else 'not a string'})")
                return _fail("merkle", said(
                    f"card {card}: a card_merkle leaf does not match "
                    f"sha256(0x00 ‖ row_hash){why}"))
        root = _merkle_root(recomputed)
        # every checkpoint over this root, by NAME (its id; its position
        # when the bundle carries none, or none printable) — so no line
        # depends on list order
        over = sorted((o for o in rows if o[1]["root_hash"] == root),
                      key=lambda o: o[0])
        if not over:
            return _fail("merkle", said(
                f"card {card}: no checkpoint whose root_hash is this "
                "card's Merkle root"))
        anchored, failed = [], []
        for name, cp, defect in over:
            if defect:
                # malformed (named above) — a missing seq range leaves the
                # head unbound; a null or undecodable token, or a range no
                # 8-byte digest holds, fails THIS checkpoint; the card may
                # rest on another
                failed.append((name, "merkle" if cp.get("seq_from") is None
                               or cp.get("seq_to") is None else "timestamp"))
                continue
            token = base64.b64decode(cp["tsa1_ref"])
            digest = _checkpoint_digest(root, cp["seq_from"], cp["seq_to"])
            if _token_refusal(token, digest, trusted_ca_pem,
                              token_memory) is None:
                anchored.append((_gen_time(token, token_memory), name))
            else:
                failed.append((name, "timestamp"))
        if anchored:
            # the EARLIEST verifying genTime; an unreadable one sorts last
            at, name = min(anchored, key=lambda a: (a[0] is None, a))
            when = (at.isoformat().replace("+00:00", "Z") if at
                    else "an unreadable genTime")
            lines.append(f"anchored: card {card} at {when} "
                         f"(checkpoint {name})")
        lines.extend(f"unverified: checkpoint {name} [{layer}] over card "
                     f"{card}'s root" for name, layer in failed)
        if not anchored:
            if any(layer == "timestamp" for _, layer in failed):
                return _fail("timestamp", said(
                    f"card {card}: the RFC-3161 token does not verify "
                    "over the root+range digest against the pinned CA"))
            return _fail("merkle", said(
                f"card {card}: the checkpoint carries no signed seq "
                "range (D-141) — its head is unbound"))
        verified_cards.add(card_id)

    # the TENANT checkpoint (version 2 only; the header says how): the
    # qualifying row with the highest seq_to first, its root recomputed
    # from the bundle's own events, its token by the card's path.
    # Full-chain, genesis-rooted bundles only (#2307): a scoped/gapped
    # bundle relaxes genesis-rooting and prev_hash contiguity at CHAIN,
    # so hashing its carried subset into `_tenant_root` would bless a
    # synthetic checkpoint over an incomplete chain.
    first, tenant_to = events[0]["seq"], None
    if (v2 and scoped is None and not gapped
            and events[0]["prev_hash"] in (None, b"")
            and type(first) is int and first == 1):
        roots = {}
        for name, cp, _ in sorted(
                (o for o in rows if not o[2] and o[1]["seq_from"] == first),
                key=lambda o: (-o[1]["seq_to"], o[0])):
            to = cp["seq_to"]
            if tenant_to is not None and to < tenant_to:
                break
            if to not in roots:
                roots[to] = _tenant_prefix_root(events, first, to)
            if roots[to] is None or roots[to] != cp["root_hash"]:
                continue  # not a tenant checkpoint over this bundle's chain
            token = base64.b64decode(cp["tsa1_ref"])
            if _token_refusal(token, _checkpoint_digest(roots[to], first, to),
                              trusted_ca_pem, token_memory) is None:
                if tenant_to is None:
                    at = _gen_time(token, token_memory)
                    when = (at.isoformat().replace("+00:00", "Z") if at
                            else "an unreadable genTime")
                    lines.append(f"anchored: tenant chain seq {first}..{to} at "
                                 f"{when} (checkpoint {name})")
                    tenant_to = to
                continue
            lines.append(f"unverified: checkpoint {name} [timestamp] over "
                         f"the tenant chain through seq {to}")

    # (e) COVERAGE — nothing rides unanchored, and something WAS anchored.
    #     A card-free event is also covered inside the verified tenant
    #     checkpoint's range (version 2); nothing else is new.
    if not verified_cards and tenant_to is None:
        return _fail("coverage", "no checkpoint verified — the export "
                     "anchors nothing, so it proves nothing")
    for e in events:
        if e["card_id"] is None and tenant_to is not None and type(
                e["seq"]) is int and e["seq"] <= tenant_to:
            continue
        if e["card_id"] not in verified_cards:
            return _fail("coverage", said(
                f"event seq {e['seq']!r} (card {e['card_id']!r}) is covered "
                "by no verified checkpoint — it cannot ride inside a green "
                "proof"))

    problem, source_lines = _verify_leaf_sources(events)
    if problem is not None:
        return _fail("source", said(problem))
    lines.extend(source_lines)

    head_note = ("head pinned and reached" if expected_head is not None else
                 "HEAD NOT PINNED — a deleted trailing card is undetectable; "
                 "pin the head out of band to close it")
    if scoped is not None:
        name, a, b, when = scoped
        return VerifyResult(ok=True, failed_layer=None, detail=said(
            f"SCOPED proof, as of tenant checkpoint {name} (tenant chain "
            f"seq {a}..{b} at {when}): {len(verified_cards)} anchored "
            f"card(s); all {len(events)} carried events covered and "
            "verified, each gap placed by an audit path into that "
            "checkpoint; the events it omits are committed by its signed "
            "root, never shown, so this proves neither their contents nor "
            f"that the signed tree is the whole chain ({head_note})"))
    return VerifyResult(
        ok=True, failed_layer=None,
        detail=said(f"{len(verified_cards)} anchored card(s); all "
                    f"{len(events)} events covered and verified "
                    f"({head_note})"))
