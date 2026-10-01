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
      proof as whole.~~ — AMENDED 2026-10-01 (TH-1): that checkpoint
      exists. A `card_id=NULL` event is covered when a CHAIN checkpoint
      (`chain_checkpoints[]`) verifies and the event lies at or below its
      head; above every verified head it is still UNCOVERED. A card's
      events are covered by that card alone — no chain row answers for a
      card, and a card that fails still fails first. The floor reads: at
      least one card OR one chain checkpoint verified.

**THE CHAIN CHECKPOINTS (TH-1, 2026-10-01).** A stamp over the campus
chain's head: `seq_to` (the head; it covers seq 1..seq_to), `head_hash`
(the row_hash of the event at seq_to), `tenant_id`, `version` (1) and a
token over `_chain_digest` — sha256 of a 24-byte tag, the campus's 16
bytes, seq_to's 8 and the head's 32; 80 bytes, where a card checkpoint's
preimage is 48 and begins with a root, so neither token passes for the
other. A row MATCHES the chain only if the bundle carries exactly seqs
1..seq_to (the length asked first, so a huge seq_to costs nothing), every
one of them the row's campus, and the event at seq_to carries the row's
head — else `[chain]`; a matching row's token must verify over the digest
against the pinned CA — else `[timestamp]`. **From the highest head down,
the first row that verifies covers `events[:seq_to]` and the walk stops**
(door 4760's A8, D-4's second option: one verified stamp, however long the
campus's history); each row above it is named `unverified: chain
checkpoint K [chain|timestamp]`, and rows below it are not examined. A row
that cannot be read is named `malformed: chain checkpoint row #I
(checkpoint K) [field] defect` (`_chain_defect`, strict: no legacy to
keep) and covers nothing; only a `chain_checkpoints` that is not an array
is `unusable`. The verified one is `anchored: chain seq 1..H of campus T
at GENTIME (chain checkpoint K)` — the campus is the bundle's own claim
unless the head is pinned, and a genTime proves the bytes existed then,
not who made them.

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
    # TH-1, optional: present only when the campus has a stamp at or below
    # the head the export read
    "chain_checkpoints": [ {version:1, tenant_id:str (a UUID's text),
                            seq_to:int, head_hash:bytes,
                            tsa1_ref:str(base64),
                            checkpoint_id:str (a name only)}, ... ],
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
import tempfile
from dataclasses import dataclass
from datetime import datetime, timezone

_TIMEOUT = 30


@dataclass(frozen=True)
class VerifyResult:
    """`ok` iff every layer passed AND every event is covered by a
    verified anchor. On failure, `failed_layer` names the FIRST guarantee
    that broke — `canonical`, `chain`, `truncation` (the pinned head not
    reached), `merkle`, `timestamp` or `coverage` — or is `unusable` when
    not one checkpoint row can be read (P-1b), or the export nests past
    MAX_DEPTH or its seqs cannot be sorted (door 4624's A1, A4); `detail`
    says where. After
    `detail`'s first line (P-1): one `malformed: checkpoint row #I …` line
    per checkpoint row that cannot be read (P-1b), one `anchored: card C at
    GENTIME (checkpoint K)` line per anchored card and one `unverified:
    checkpoint K [layer] over card C's root` line per checkpoint over a
    card's root that did not verify. — AMENDED 2026-10-01 (TH-1, door
    4760's A12): and the chain checkpoints' three kinds — `malformed:
    chain checkpoint row #I …` per chain row that cannot be read (after
    the card rows'), the one `anchored: chain seq 1..H of campus T at
    GENTIME (chain checkpoint K)` and an `unverified: chain checkpoint K
    [chain|timestamp]` per chain row above it that did not verify."""
    ok: bool
    # canonical/chain/truncation/merkle/timestamp/coverage, or `unusable`
    # when not one checkpoint row can be read (P-1b), or the export nests
    # too deep or cannot be sorted by seq (door 4624's A1, A4)
    failed_layer: str | None
    detail: str


def _fail(layer, detail):
    return VerifyResult(ok=False, failed_layer=layer, detail=detail)


# ── the hashing, re-implemented so the verifier depends on no producer ──
def _canonical(envelope: dict) -> bytes:
    # MUST match store/fold.py byte-for-byte, on purpose re-stated here.
    return json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode()


def _leaf(row_hash: bytes) -> bytes:
    return hashlib.sha256(b"\x00" + row_hash).digest()


def _node(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(b"\x01" + left + right).digest()


def _merkle_root(leaves: list[bytes]) -> bytes:
    n = len(leaves)
    if n == 0:
        # Match the producer's floor (merkle.py) — fail closed with a
        # message, never recurse into a stack overflow.
        raise ValueError("a Merkle root over no leaves is not a checkpoint")
    if n == 1:
        return leaves[0]
    k = 1
    while k * 2 < n:
        k *= 2
    return _node(_merkle_root(leaves[:k]), _merkle_root(leaves[k:]))


def _checkpoint_digest(root: bytes, seq_from: int, seq_to: int) -> bytes:
    # MUST match store/anchor.py.checkpoint_digest byte-for-byte, re-stated
    # here so the verifier trusts no producer (D-141). The token signs the
    # root BOUND TO its seq range, so a bundle that relabels the range — or
    # claims a head it does not carry — makes the token refuse.
    return hashlib.sha256(
        root + seq_from.to_bytes(8, "big") + seq_to.to_bytes(8, "big")).digest()


# the tag of a stamp over a campus chain's head, v1 (TH-1) — 24 bytes, the
# NUL included; MUST match store/anchor.py.CHAIN_TAG, re-stated here
_CHAIN_TAG = b"Libration:chain-head:v1\x00"


def _chain_digest(tenant_id: str, seq_to: int, head_hash: bytes) -> bytes:
    # MUST match store/anchor.py.chain_digest byte for byte, re-stated here
    # so the verifier trusts no producer (TH-1): the campus's 16 bytes are
    # its UUID text's hex digits, which is the producer's `uuid.UUID(t).bytes`
    return hashlib.sha256(
        _CHAIN_TAG + bytes.fromhex(tenant_id.replace("-", ""))
        + seq_to.to_bytes(8, "big") + head_hash).digest()


def _chain_defect(c) -> str | None:
    """Why a CHAIN checkpoint row cannot be read — "[field] defect" — or
    None (TH-1). The stranger's CLI's `chain_row_defect` asks the same
    questions, in the same order, in the same words. Strict, as a format
    with no legacy can be: `version` is the integer 1, `tenant_id` a UUID's
    text, `seq_to` an integer (never a bool) in [1, 2^63), `head_hash` 32
    bytes — here as `read_export` left it, bytes when it decoded. The id is
    asked LAST, and is never printed unless printable."""
    if not isinstance(c, dict):
        return "[row] not a JSON object"
    for k in ("version", "tenant_id", "seq_to", "head_hash", "tsa1_ref"):
        v = c.get(k)
        if v is None:
            return f"[{k}] {'null' if k in c else 'missing'}"
        if k == "version" and (type(v) is not int or v != 1):
            return "[version] not 1"
        if k == "tenant_id" and not (isinstance(v, str) and _UUID.fullmatch(v)):
            return "[tenant_id] not a UUID"
        if k == "seq_to" and type(v) is not int:
            return "[seq_to] not an integer"
        if k == "seq_to" and not 1 <= v < 2**63:
            return "[seq_to] out of range"
        if k == "head_hash" and not isinstance(v, bytes):
            return "[head_hash] not base64"
        if k == "head_hash" and len(v) != 32:
            return "[head_hash] not 32 bytes"
        if k == "tsa1_ref":
            try:
                base64.b64decode(v, validate=True)
            except (TypeError, ValueError):  # binascii.Error is a ValueError
                return "[tsa1_ref] not base64"
    if c.get("checkpoint_id") is not None and _printable(
            c["checkpoint_id"]) is None:
        return "[checkpoint_id] not printable"
    return None


def _defect(cp) -> str | None:
    """Why a checkpoint ROW cannot be read — "[field] defect" — or None.
    The stranger's CLI's `row_defect` asks the same questions, in the same
    order, in the same words (P-1b); here the root arrives as `read_export`
    left it — bytes when it decoded, as it came when it did not. A `[row]` or
    `[root_hash]` defect leaves no root, so that row lies over no card's.
    The id is asked LAST (P-2c), and is never printed unless printable."""
    if not isinstance(cp, dict):
        return "[row] not a JSON object"
    for k in ("root_hash", "tsa1_ref", "seq_from", "seq_to"):
        v = cp.get(k)
        if v is None:
            return f"[{k}] {'null' if k in cp else 'missing'}"
        if k == "root_hash" and not isinstance(v, bytes):
            return "[root_hash] not base64"
        if k == "tsa1_ref":
            try:
                base64.b64decode(v, validate=True)
            except (TypeError, ValueError):  # binascii.Error is a ValueError
                return "[tsa1_ref] not base64"
        elif k.startswith("seq") and not isinstance(v, int):
            return f"[{k}] not an integer"
        elif k.startswith("seq") and not 0 <= v < 2**64:
            return f"[{k}] out of range"
    if cp.get("checkpoint_id") is not None and _printable(
            cp["checkpoint_id"]) is None:
        return "[checkpoint_id] not printable"
    return None


def _printable(k):
    """`k` as the verdict may print it — None when it is not printable
    one-line text (a newline in it would draw a line of its own)."""
    return k if k is not None and str(k).isprintable() else None


# a UUID's text, RFC 4122's 8-4-4-4-12 hex digits: the one card_id `detail`
# prints bare, whole-string (`fullmatch`) and ASCII only, as the CLI's UUID
# (door 4621's A5)
_UUID = re.compile(r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")


def _shown(k):
    """A card_id or checkpoint_id as `detail` prints it: bare when it is a
    UUID's text, else its repr, as the CLI's `shown` (door 4621's A5; door
    4624's A2)."""
    return k if isinstance(k, str) and _UUID.fullmatch(k) else repr(k)


#: the most arrays and objects an export may nest one inside another, its
#: own object the first — the CLI's MAX_DEPTH (door 4624's A1): a layer
#: re-serializes, prints or sorts what it reads, which RECURSES, so a value
#: nested deep enough raised. ponytail: one fixed cap, as the CLI's; widen
#: both only with the format (verifier/EXPORT_FORMAT.md).
MAX_DEPTH = 100
_TOO_DEEP = (f"the bundle cannot be read (it nests more than {MAX_DEPTH} "
             "arrays and objects deep)")


def _too_deep(value) -> bool:
    """Whether `value` nests more than MAX_DEPTH arrays and objects — one
    walk over a list of what is left to visit, never a recursion, which is
    what such a value breaks; the CLI's `too_deep`."""
    todo = [(value, 1)]
    while todo:
        v, depth = todo.pop()
        if isinstance(v, (dict, list)):
            if depth > MAX_DEPTH:
                return True
            todo.extend((c, depth + 1)
                        for c in (v.values() if isinstance(v, dict) else v))
    return False


def _token_refusal(token_der: bytes, digest: bytes,
                   ca_pem: bytes) -> str | None:
    """Why the token does NOT verify over `digest` against the pinned CA —
    `ts-verify failed`, or `imprint algorithm not sha256` — or None when it
    does. `-digest` compares the imprint's bytes, never its algorithm, so
    the VERIFIED token's own `Hash Algorithm:` line — the line right before
    its first `Message data:`, the CLI's read — must say sha256 (P-2c)."""
    with tempfile.TemporaryDirectory() as d:
        tp = os.path.join(d, "token.tsr")
        cp = os.path.join(d, "ca.crt")
        with open(tp, "wb") as f:
            f.write(token_der)
        with open(cp, "wb") as f:
            f.write(ca_pem)
        r = subprocess.run(
            ["openssl", "ts", "-verify", "-digest", digest.hex(),
             "-in", tp, "-CAfile", cp],
            capture_output=True, timeout=_TIMEOUT)
        if (r.returncode != 0
                or b"Verification: OK" not in r.stdout + r.stderr):
            return "ts-verify failed"
        text = subprocess.run(
            ["openssl", "ts", "-reply", "-in", tp, "-token_out", "-text"],
            capture_output=True, text=True, timeout=_TIMEOUT).stdout
    if not text.partition("\nMessage data:\n")[0].endswith(
            "\nHash Algorithm: sha256"):
        return "imprint algorithm not sha256"
    return None


def _gen_time(token_der: bytes) -> datetime | None:
    """The token's genTime — the instant the authority signed — in UTC; None
    if none renders. Read ONLY from the SIGNED TimeStampToken inside the
    reply: `ts -reply -token_out -text` prints that token's TSTInfo and
    nothing else, and it is called only once the reply has VERIFIED — so the
    time is the authority's signed word, never the bundle's. NEVER the
    reply's own `-text`: it prints the PKIStatusInfo first, and a bundle can
    fill that unsigned status text with a `Time stamp:` line of its own —
    door 4483 B1 planted `Jan  1 00:00:00 2001 GMT` there, and this reader's
    first version reported it for a genuine token."""
    with tempfile.TemporaryDirectory() as d:
        tp = os.path.join(d, "token.tsr")
        with open(tp, "wb") as f:
            f.write(token_der)
        r = subprocess.run(["openssl", "ts", "-reply", "-in", tp,
                            "-token_out", "-text"],
                           capture_output=True, timeout=_TIMEOUT)
    m = re.search(r"^Time stamp: (.+) GMT$",
                  r.stdout.decode("ascii", "replace"), re.M)
    if m is None:
        return None
    t = m.group(1)  # "Sep 24 08:23:01 2026", or "…:01.863 2026" if the TSA
    try:            # carries fractions (openssl pads the day with a space)
        return datetime.strptime(
            t, "%b %d %H:%M:%S.%f %Y" if "." in t else "%b %d %H:%M:%S %Y"
        ).replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def verify_export(export: dict, *, trusted_ca_pem: bytes,
                  expected_head: dict | None = None) -> VerifyResult:
    """Verify an export end to end against a PINNED, caller-supplied CA.
    No DB, no trust in our producers, no trust in the export's own CA.

    `expected_head`, when given, is the tenant's true chain head obtained
    OUT OF BAND — `{"seq": int, "row_hash": bytes}` — pinned exactly as the
    CA is pinned. Genesis-rooting binds the chain's PREFIX but not its head:
    a bundle with a whole trailing card deleted is still validly rooted and
    cannot be told from the complete record by inspection alone (D-141 /
    the reckoning's BLOCKER). Pinning the head closes that gap; WITHOUT a
    pin the verdict still passes but its `detail` says the head is
    unpinned, because a self-contained bundle cannot prove its own head."""
    if _too_deep(export):  # before any layer reads it (door 4624's A1)
        return _fail("unusable", _TOO_DEEP)
    try:  # a seq the sort cannot order is the CLI's UNUSABLE (door 4624's
        # A4): it raised here
        events = sorted(export["events"], key=lambda e: e["seq"])
    except (KeyError, TypeError) as e:
        return _fail("unusable", "the bundle cannot be read "
                     f"({type(e).__name__}: {e})")
    # every checkpoint ROW read on its own (P-1b): (name, row, defect) for
    # each one whose root reads; the malformed ones named
    rows, malformed = [], []
    for i, cp in enumerate(export["checkpoints"]):
        defect = _defect(cp)
        # its id only when printable one-line text (P-2c), and bare only as
        # a UUID's text (door 4624's A2)
        k = (_printable(cp.get("checkpoint_id")) if isinstance(cp, dict)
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
    # the CHAIN checkpoint rows (TH-1), each read on its own as the card
    # rows are: (name, row) per readable one, the rest named after the card
    # rows'. Only a `chain_checkpoints` that is not an array — `null` or a
    # number included — is `unusable`, the CLI's exit 2; read here, after
    # the seq sort, so a direct call with a list root is that sort's
    # `unusable` and never a raise (door 4760's A6)
    chain_rows = export.get("chain_checkpoints", [])
    if not isinstance(chain_rows, list):
        return _fail("unusable", "the bundle cannot be read "
                     "(chain_checkpoints is not an array)")
    chains, chain_malformed = [], []
    for i, c in enumerate(chain_rows):
        defect = _chain_defect(c)
        k = (_printable(c.get("checkpoint_id")) if isinstance(c, dict)
             else None)
        if defect:
            chain_malformed.append(f"row #{i}" + (f" (checkpoint {_shown(k)})"
                                                  if k else "") + f" {defect}")
        else:
            chains.append((_shown(k) if k else f"#{i}", c))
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
        if _canonical(envelope) != e["canonical_bytes"]:
            return _fail("canonical", f"event seq {e['seq']!r}: canonical "
                         "bytes do not reflect the event's columns")

    # (b) CHAIN — row_hash = sha256(prev ‖ canonical), prev linkage,
    #     genesis-rooted.
    prev = b""
    for e in events:
        got_prev = e["prev_hash"] if e["prev_hash"] is not None else b""
        if got_prev != prev:
            return _fail("chain", f"event seq {e['seq']!r}: prev_hash is not "
                         "the prior row's row_hash (export must be "
                         "genesis-rooted)")
        if hashlib.sha256(prev + e["canonical_bytes"]).digest() != e["row_hash"]:
            return _fail("chain", f"event seq {e['seq']!r}: row_hash is not "
                         "sha256(prev ‖ canonical)")
        prev = e["row_hash"]

    # (b′) HEAD — the chain proves its prefix (genesis-rooted) but not its
    #     head. A caller who pinned the true head out of band closes the
    #     clean-tail-drop gap here; `events` is seq-sorted, so the head is
    #     the last one.
    #     It compares the last event's `seq` and `row_hash` with the pin and
    #     says which missed, in the CLI's words (door 4549's A4); a seq that
    #     is not an integer, the bundle's or the pin's, is never ordered
    #     (door 4607's A3): unequal to the other, it is refused as not an
    #     integer; equal to it (`12.0 == 12`, `true == 1`), the row_hash
    #     compare decides, and a head whose canonical bytes say `12.0` or
    #     `true` never carries the row_hash of one whose bytes say `12` or
    #     `1` (door 4628's A12).
    #     ponytail: past the pin only the last event is compared, as in the
    #     CLI — look the pinned seq's row up when the difference matters.
    if expected_head is not None:
        seq, pin = events[-1]["seq"], expected_head["seq"]
        if seq == pin and events[-1]["row_hash"] != expected_head["row_hash"]:
            return _fail("truncation", f"the chain head is seq {pin!r}, the "
                         "pinned seq, but its row_hash is not the pinned "
                         "row_hash — the head, or an earlier event with the "
                         "chain re-derived after it, was rewritten")
        if seq != pin:
            return _fail("truncation", f"the chain head is seq {seq!r}, " + (
                f"not the pinned head seq {pin!r} (not an integer)"
                if type(seq) is not int or type(pin) is not int else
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
    # the verdict's lines after its first (P-1) — the malformed rows first,
    # the card rows' and then the chain rows' (TH-1)
    lines = ([f"malformed: checkpoint {m}" for m in malformed]
             + [f"malformed: chain checkpoint {m}" for m in chain_malformed])

    def said(first):
        return "\n".join([first, *lines])

    for card_id, card_events in cards.items():
        # the card as `detail` prints it: bare when it is a UUID's text, else
        # its repr — a line break in it drew lines of its own (door 4607's
        # A4), and a space ran its text into the line (door 4621's A5)
        card = _shown(card_id)
        # already in the order `events` was sorted into, as `cards` was
        # filled walking it; a second sort compared seqs the first never
        # compared, and raised (door 4628's A8)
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
            if _token_refusal(token, digest, trusted_ca_pem) is None:
                anchored.append((_gen_time(token), name))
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

    # THE CHAIN CHECKPOINTS (TH-1) — after every card, so a card's refusal
    # returns first and no chain row answers for a card. From the highest
    # head down (by name within a head, as the card rows are read), the
    # first row that matches the chain and verifies covers
    # events[:seq_to] and the walk stops (door 4760's A8); each row above it
    # is named. A match is exactly seqs 1..H — the length asked first, so a
    # huge H builds nothing — every one the row's campus, the head's
    # row_hash the row's head.
    covered_to, chain_failed = 0, []
    for name, c in sorted(chains, key=lambda r: (-r[1]["seq_to"], r[0])):
        h = c["seq_to"]
        prefix = events[:h]
        if not (len(prefix) == h
                and [e["seq"] for e in prefix] == list(range(1, h + 1))
                and all(e["tenant_id"] == c["tenant_id"] for e in prefix)
                and prefix[-1]["row_hash"] == c["head_hash"]):
            chain_failed.append((name, "chain"))
            continue
        token = base64.b64decode(c["tsa1_ref"])
        if _token_refusal(token, _chain_digest(c["tenant_id"], h,
                                               c["head_hash"]),
                          trusted_ca_pem) is not None:
            chain_failed.append((name, "timestamp"))
            continue
        at = _gen_time(token)
        when = (at.isoformat().replace("+00:00", "Z") if at
                else "an unreadable genTime")
        lines.append(f"anchored: chain seq 1..{h} of campus "
                     f"{c['tenant_id']} at {when} (chain checkpoint {name})")
        covered_to = h
        break
    lines.extend(f"unverified: chain checkpoint {name} [{layer}]"
                 for name, layer in chain_failed)

    # (e) COVERAGE — nothing rides unanchored, and something WAS anchored:
    #     a card, or (TH-1) the chain, which covers a card-free event at or
    #     below its head — by index, since a verified head proves
    #     events[:covered_to] are exactly seqs 1..covered_to.
    if not verified_cards and not covered_to:
        return _fail("coverage", "no checkpoint verified — the export "
                     "anchors nothing, so it proves nothing")
    for i, e in enumerate(events):
        if e["card_id"] not in verified_cards and not (
                e["card_id"] is None and i < covered_to):
            return _fail("coverage", said(
                f"event seq {e['seq']!r} (card {e['card_id']!r}) is covered "
                "by no verified checkpoint — it cannot ride inside a green "
                "proof"))

    head_note = ("head pinned and reached" if expected_head is not None else
                 "HEAD NOT PINNED — a deleted trailing card is undetectable; "
                 "pin the head out of band to close it")
    return VerifyResult(
        ok=True, failed_layer=None,
        detail=said(f"{len(verified_cards)} anchored card(s); all "
                    f"{len(events)} events covered and verified "
                    f"({head_note})"))
