#!/usr/bin/env python3
"""verify_libration_export.py — the third party's own check of a Libration
sealed export. (D-128 ruling 3: without this, "provable" means "provable
by us" — not the covenant's sentence.)

STANDALONE ON PURPOSE: python3 stdlib + the openssl CLI, nothing else. No
Libration code is imported; every rule is restated here so a skeptic
audits this one file and the openssl they already trust. The five layers, in
the order a forger would have to beat them:

  1. CANONICAL  — each event's canonical_bytes reflect its own columns
                  (json, sorted keys, tight separators, ascii).
  2. CHAIN      — row_hash = sha256(prev_row_hash ‖ canonical_bytes),
                  linked, genesis-rooted (first prev is empty). —
                  NARROWED 2026-10-31, old words kept: under format
                  version 2 an event whose predecessor the bundle omits
                  passes only under an audit path into a VERIFIED tenant
                  checkpoint, and the verdict then begins GREEN (SCOPED).
  3. MERKLE     — per card: leaf = sha256(0x00 ‖ row_hash); node =
                  sha256(0x01 ‖ left ‖ right); split at the largest
                  power of two < n; the root must equal a checkpoint's.
  4. TIMESTAMP  — the checkpoint's RFC-3161 token verifies over the
                  checkpoint DIGEST (that root bound to its signed seq
                  range, D-141, so a relabelled range is refused) against
                  the CA bundle YOU supply (never one the
                  export carries). Two paths: openssl's native
                  `ts -verify`, then the verified token's own hash
                  algorithm, which must be sha256 (since 2026-09-24,
                  P-2c: `-digest` compares the imprint's bytes, never its
                  algorithm, and a sha3-256 stamp over the digest passed);
                  and, ONLY on its known ESS-certificate-id
                  interop failure ("ess cert id not found" — measured on
                  Sectigo tokens 2026-08-26), a composed proof:
                  `cms -verify -purpose timestampsign` (signature+chain)
                  plus the token's rendered messageImprint EQUAL to the
                  digest, byte for byte, its hash algorithm sha256 — the
                  TOKEN's own rendering (`-token_out`) since 2026-09-24;
                  it read the whole reply's before, unsigned status text
                  included. Equal and sha256 since 2026-09-24 too (door
                  4494 A1): it was the digest's PRESENCE in the imprint,
                  and a longer signed stamp (sha512 over the digest plus
                  32 more bytes) passed where `ts -verify` refused.
                  A token refused for its own imprint is refused whatever
                  CA is tried next: only a genuine token may rest on
                  "any one of the supplied bundles". And the composed
                  path trusts YOUR bundle alone: openssl's default
                  certificate directory, which `cms -verify` adds beside
                  `-CAfile`, is switched off (P-2c).
  5. COVERAGE   — ~~every event lies under a verified card; at least one
                  card verified.~~ — WIDENED 2026-10-31 for format version
                  2 only (proof-tenant-checkpoint): every event lies under
                  a verified card, or is card-free (`card_id` null) and
                  lies inside the signed range of a VERIFIED tenant
                  checkpoint; at least one card or tenant checkpoint
                  verified. Nothing rides unanchored.
  6. HEAD       — genesis-rooting (layer 2) binds the chain's START, not
                  its END: a whole TRAILING card can be deleted and the
                  remainder still reads as the complete record. Pass
                  `--head SEQ:ROWHASH_HEX` (the tenant's true head, pinned
                  OUT OF BAND as the CA is) and the tool refuses any bundle
                  that does not reach it. Without it the verdict passes but
                  says HEAD NOT PINNED — never claiming a completeness a
                  self-contained bundle cannot prove.

FORMAT VERSION 2 AND THE TENANT CHECKPOINT (2026-10-31, the
forever-compatibility law): a bundle that declares no `format_version` is
version 1 (every bundle shipped before that date) and gets exactly the
verdict it got before: a card-free event is never covered. One that
declares the integer 2 may carry a TENANT checkpoint: a `checkpoints[]` row
whose `seq_from` is the chain's first seq and whose `root_hash` is the
tenant root THIS tool recomputes over the bundle's events from that seq to
the row's `seq_to` (leaf sha256(0x02 ‖ row_hash), node sha256(0x03 ‖ left ‖
right), the MERKLE layer's split; never equal to a card's 0x00/0x01 tree),
with a token that verifies over that root's checkpoint digest by the
TIMESTAMP layer's path. It covers the card-free events in its range. The
row's kind is never declared, only re-derived. The qualifying row with the
highest `seq_to` is read first; the one that verifies is the verdict's
as-of line, `anchored: tenant chain seq A..B at GENTIME (checkpoint K)`;
one that fails is `unverified: checkpoint K [timestamp] over the tenant
chain through seq B`. Any other declared version is UNUSABLE (exit 2),
never read as version 1.

Layer 1 binds the event payload in its canonical bytes. After coverage,
the SOURCE layer checks recorded routing links on machine selections that
declare a leaf proof version. For other event payloads the tool checks
the bytes and leaves interpretation to the reader. In particular, `claim.reratified` (a named
human's second or later ratification of a card) carries a `supersedes_seq`
naming the act it replaced, and that pointer is `null` whenever the
predecessor had not been sealed yet — common, because sealing runs on a
30-second beat. The rule a reader applies to resolve a null, and the exact
limit of what that rule can promise, are in EXPORT_FORMAT.md's "Reading a
supersession". This tool checks none of it, and a reader who needs that
answer resolves it themselves from the `events[]` this tool has verified.

~~Verdict: ONE line on stdout.~~ — WIDENED 2026-09-24 (P-1, door 4470
§7): the verdict is the FIRST line on stdout, its shape unchanged; after it,
one `anchored: card C at GENTIME (checkpoint K)` line per anchored card —
the earliest genTime among the tokens over its root that verified — and one
`unverified: checkpoint K [layer] over card C's root` line per checkpoint
over a card's root that did not. A card is anchored if ANY checkpoint over
its root verifies: layers 3+4 used to read only the LAST one per root, so a
reversed list, or one garbage row, turned an intact card RED, and a tampered
checkpoint that was not last was never read. UNUSABLE stays one line.
Exit 0 = GREEN, 1 = RED, 2 = unusable input.

A MALFORMED CHECKPOINT ROW IS NAMED, AND THE REST IS READ (P-1b, door 4483
A1, 2026-09-24): one `malformed: checkpoint row #I (checkpoint K) [field]
defect` line per row that cannot be read, after the verdict's first line,
and the verdict is any-verifies over the rows that can. One such row made
the WHOLE bundle UNUSABLE, so a single INSERT denied a stranger every card
of the campus, while the in-tree verifier named it and read on. Only a
bundle with checkpoint rows and NOT ONE readable is UNUSABLE now.

A `checkpoint_id` IS PRINTED ONLY WHEN IT IS PRINTABLE ONE-LINE TEXT (P-2c,
door 4504 A2, 2026-09-24): an id carrying a newline, a carriage return or
any other non-printable character drew verdict lines of its own (a forged
`anchored:` among them). Such a row is malformed, `[checkpoint_id] not
printable`, and is named by its position alone. The UNUSABLE line names
the first three rows and counts the rest, so it stays ONE line.

AN EVENT'S `seq` IS PRINTED AS ITS REPR, AND A `card_id` BARE ONLY WHEN IT
IS A UUID'S TEXT (8-4-4-4-12 hex, RFC 4122), ELSE AS ITS REPR (door 4607's
A4 and door 4621's A5, 2026-09-26): a line break in either drew verdict
lines of its own, and a space in a card_id ran its text into the line.
And a `checkpoint_id` that the P-2c rule above lets through is printed by
the card_id's rule (door 4624's A2, 2026-09-26): bare only as a UUID's
text, else as its repr; a row named by its position is `#I` as before.

A BUNDLE NESTED MORE THAN 100 ARRAYS AND OBJECTS DEEP IS UNUSABLE, ON ONE
LINE, BEFORE ANY LAYER READS IT (door 4624's A1, 2026-09-26): the parser,
and every layer that re-serializes, prints or sorts a value, recurses, so a
value nested deep enough was a traceback, never a verdict. One nested past
what the parser itself reads is refused in the same words. AND THE
`events[]` TABLE'S STRING FIELDS ARE READ AS STRINGS (door 4624's A5): a
`tenant_id`, `literal` or `actor_type` that is not a string, or an
`actor_ref` neither a string nor null, is RED [canonical] however the
canonical bytes were derived; `seq`'s type is not checked (EXPORT_FORMAT.md
says why). An event whose `event_id` is missing or not a string is refused
for its leaf, and the refusal now names the field (door 4624's A6).

Usage:
    python3 verify_libration_export.py EXPORT.json --ca CA_BUNDLE.pem
Options:
    --ca PATH      trusted CA bundle (repeatable; each token may verify
                   against any one of them). REQUIRED — pin your own.
    --head SEQ:ROWHASH_HEX
                   pin the tenant's true chain head (out of band, as the
                   CA); closes tail-truncation. Optional but recommended.
    --openssl PATH openssl binary, OpenSSL 3.x (default: found on PATH);
                   any other is UNUSABLE, and says what it found.
    --explain      print the per-layer transcript before the verdict.
"""
import argparse
import base64
import binascii
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

TIMEOUT = 30

#: the newest export format this tool reads; none declared is version 1
FORMAT_VERSION = 2
UNKNOWN_VERSION = (
    "UNUSABLE: the bundle declares a format_version this verifier does not "
    "know (it reads version 2, and a bundle that declares none as version "
    "1) — it is not read as any other version")


_NONE_TYPE = type(None)
_EXACT_PATH_TYPE = type(Path("."))
MAX_NODES = 1_000_000
MAX_BYTES = 32 * 1024 * 1024


def b64(s):
    if s is None:
        return None
    if type(s) is not str:
        raise TypeError("base64 field must be exact str or None")
    return base64.b64decode(s, validate=True)


def printable(k):
    """`k` as the verdict may print it — None when it is not printable
    one-line exact `str` text or an exact printable `int` (a newline or
    subclass override in it would draw a line of its own)."""
    tk = type(k)
    if tk is str:
        return k if k.isprintable() else None
    if tk is int:
        return k if _int_str_defect(k) is None else None
    return None


#: a UUID's text, RFC 4122's 8-4-4-4-12 hex digits: the one card_id a
#: verdict line prints bare, whole-string (`fullmatch`, so no trailing
#: newline slips past an anchor) and ASCII only (door 4621's A5)
UUID = re.compile(r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")


def shown(k):
    """A card_id or checkpoint_id as a verdict line prints it: bare when it
    is an exact `str` matching a UUID's text, else a safe exact-type
    representation (door 4621's A5; door 4624's A2)."""
    tk = type(k)
    if tk is str:
        return k if UUID.fullmatch(k) else repr(k)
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


def _repr_seq(seq):
    t_seq = type(seq)
    if t_seq is int:
        return "<int>" if _int_str_defect(seq) is not None else repr(seq)
    if t_seq is str:
        return repr(seq)
    if t_seq is bool or t_seq is _NONE_TYPE or t_seq is float:
        return repr(seq)
    return shown(seq)


#: the most arrays and objects a bundle may nest one inside another, its
#: own object the first (door 4624's A1). The test fixture's export nests
#: 5. The parser, and each layer that re-serializes, prints or sorts what
#: it reads, RECURSES, so a value nested deep enough was a traceback (from
#: about 10,000 deep under Python 3.12, 100,000 under 3.14, as measured on
#: one machine). ponytail: one fixed cap, also under 3.10/3.11's default
#: recursion limit of 1,000 (not measured); widen it only with the format.
MAX_DEPTH = 100
_TOO_DEEP_MSG = (f"the bundle cannot be read (it nests more than "
                 f"{MAX_DEPTH} arrays and objects deep)")
TOO_DEEP = f"UNUSABLE: {_TOO_DEEP_MSG}"
_TOO_LARGE_MSG = (
    f"the bundle cannot be read (it expands to more than {MAX_NODES} values)"
)
_TOO_LARGE_BYTES_MSG = (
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


def _is_exact_scalar(t, allow_bytes=True):
    """Strict pointer-identity (`is`) exact scalar type check so metaclasses
    overriding `__hash__`/`__eq__` can never spoof membership."""
    return (t is _NONE_TYPE or t is bool or t is int
            or t is float or t is str or (allow_bytes and t is bytes))


def _is_exact_container(t):
    """Strict pointer-identity (`is`) exact container type check."""
    return t is dict or t is list or t is tuple


def _int_str_defect(v):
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


def _float_defect(v):
    """Reject exact NaN / +/-Infinity floats (invalid in RFC 8259 JSON)."""
    if v != v or v == float("inf") or v == float("-inf"):
        return _NON_FINITE_FLOAT_ERR
    return None


def _str_json_bytes(s):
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


def _scalar_json_bytes(x, tx, str_cache):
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


def _reject_json_constant(c):
    raise ValueError(f"non-JSON constant: {c!r}")


def _no_duplicate_keys(pairs):
    obj = {}
    for k, v in pairs:
        if k in obj:
            raise ValueError(f"duplicate JSON object key: {k!r}")
        obj[k] = v
    return obj


def _materialize_exact(value, allow_bytes=True):
    """Iteratively validate that every container and scalar reachable from
    `value` has an exact built-in type (`dict`/`list`/`tuple`/`str`/`bytes`/
    `int`/`float`/`bool`/`None` — never a subclass, custom object, or
    metaclass spoof), every dict key is an exact valid `str`, the graph is
    acyclic, nests at most `MAX_DEPTH` containers deep, expands to at most
    `MAX_NODES` values and `MAX_BYTES` serialized bytes, carries only finite
    floats, and carries no integer exceeding Python's int-to-str limit,
    returning a fresh exact-type copy in O(V+E) time with zero recursion.

    Returns `(materialized, None)` on success, or `(None, detail)` on refusal.
    Never invokes any subclass or metaclass dunder."""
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
                return None, _TOO_LARGE_BYTES_MSG
        elif tv is bytes:
            if len(value) > MAX_BYTES:
                return None, _TOO_LARGE_BYTES_MSG
        return value, None
    if not _is_exact_container(tv):
        return None, _NON_EXACT_VALUE
    stack = [(value, 1, False)]
    active = set()
    height = {}
    nodes = {}
    byte_size = {}
    memo = {}
    str_cache = {}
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
                        return None, _TOO_LARGE_MSG
                    if total_bytes > MAX_BYTES:
                        return None, _TOO_LARGE_BYTES_MSG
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
                        return None, _TOO_LARGE_MSG
                    if total_bytes > MAX_BYTES:
                        return None, _TOO_LARGE_BYTES_MSG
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
                        return None, _TOO_LARGE_MSG
                    if total_bytes > MAX_BYTES:
                        return None, _TOO_LARGE_BYTES_MSG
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
                        return None, _TOO_LARGE_MSG
                    if total_bytes > MAX_BYTES:
                        return None, _TOO_LARGE_BYTES_MSG
                memo[vid] = tuple(out_t)
            height[vid] = 1 + max_child
            nodes[vid] = total_nodes
            byte_size[vid] = total_bytes
            continue
        if depth > MAX_DEPTH or vid in active:
            return None, _TOO_DEEP_MSG
        if vid in memo:
            if depth + height[vid] - 1 > MAX_DEPTH:
                return None, _TOO_DEEP_MSG
            continue
        active.add(vid)
        stack.append((v, depth, True))
        unique_bytes += 2
        if unique_bytes > MAX_BYTES:
            return None, _TOO_LARGE_BYTES_MSG
        if tv is dict:
            for k, val in v.items():
                if type(k) is not str:
                    return None, _NON_STRING_KEY_ERR
                k_defect = string_defect(k)
                if k_defect is not None:
                    return None, (
                        "the bundle cannot be read "
                        f"(ValueError: export string {k_defect})"
                    )
                unique_bytes += _scalar_json_bytes(k, str, str_cache) + 1
                if unique_bytes > MAX_BYTES:
                    return None, _TOO_LARGE_BYTES_MSG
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
                        return None, _TOO_LARGE_BYTES_MSG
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
                        return None, _TOO_LARGE_BYTES_MSG
    return memo[id(value)], None


def too_deep(value):
    """Whether `value` nests more than MAX_DEPTH arrays, tuples and objects
    (or contains a reference cycle or a container subclass) — iterative
    post-order DFS in O(V+E) time, never a recursion, safe on cycles and
    shared-reference DAGs."""
    tv0 = type(value)
    if not _is_exact_container(tv0):
        return issubclass(tv0, (dict, list, tuple))
    stack = [(value, 1, False)]
    active = set()
    height = {}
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


def row_defect(c):
    """Why a checkpoint ROW cannot be read — "[field] defect" — or None.
    The in-tree verifier's `_defect` asks the same questions, in the same
    order, in the same words (P-1b): a `[row]` or `[root_hash]` defect
    leaves no root to read, so that row can lie over no card's root. The
    id is asked LAST (P-2c), and is never printed unless printable."""
    if type(c) is not dict:
        return "[row] not a JSON object"
    for k in ("root_hash", "tsa1_ref", "seq_from", "seq_to"):
        v = c.get(k)
        if v is None:
            return f"[{k}] {'null' if k in c else 'missing'}"
        if k in ("root_hash", "tsa1_ref"):
            if type(v) is not str:
                return f"[{k}] not base64"
            try:
                b64(v)
            except (TypeError, ValueError):  # binascii.Error is a ValueError
                return f"[{k}] not base64"
        elif type(v) is not int:  # never coerced: "5", 5.0 and True are not 5
            return f"[{k}] not an integer"
        elif not 0 <= v < 2**64:
            return f"[{k}] out of range"
    if c.get("checkpoint_id") is not None and printable(
            c["checkpoint_id"]) is None:
        return "[checkpoint_id] not printable"
    return None


def string_defect(s):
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


def find_string_defect(value):
    """Iteratively scan `value` (dicts, lists, tuples, strings — both dict
    keys including tuple keys and values; skipping `bytes`) for non-exact
    subclasses, NUL bytes, or UTF-16 surrogates. Tracks container ids so
    cyclic references and shared-reference DAGs complete in O(V+E) time."""
    todo = [value]
    seen = set()
    while todo:
        v = todo.pop()
        tv = type(v)
        if tv is str:
            defect = string_defect(v)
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
                    defect = string_defect(k)
                    if defect is not None:
                        return defect
                elif tk is tuple:
                    todo.append(k)
                elif issubclass(tk, (str, dict, list, tuple)):
                    return "non-exact subclass in dict key"
                tval = type(val)
                if tval is str or _is_exact_container(tval):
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
                if ti is str or _is_exact_container(ti):
                    todo.append(item)
                elif issubclass(ti, (str, dict, list, tuple)):
                    return "non-exact subclass in sequence"
        elif issubclass(tv, (str, dict, list, tuple)):
            return "non-exact subclass"
    return None


def canonical(envelope):
    materialized, mat_err = _materialize_exact(envelope, allow_bytes=False)
    if mat_err is not None:
        raise ValueError(f"canonical envelope {mat_err}")
    defect = find_string_defect(materialized)
    if defect is not None:
        raise ValueError(f"canonical envelope string {defect}")
    return json.dumps(materialized, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True, allow_nan=False).encode()


def leaf(row_hash):
    if type(row_hash) is not bytes:
        raise TypeError("row_hash must be exact bytes")
    if len(row_hash) != 32:
        raise ValueError("row_hash must be 32 bytes")
    return hashlib.sha256(b"\x00" + row_hash).digest()


def node(left, right):
    if type(left) is not bytes or type(right) is not bytes:
        raise TypeError("Merkle node children must be exact bytes")
    if len(left) != 32 or len(right) != 32:
        raise ValueError("Merkle node children must be 32 bytes")
    return hashlib.sha256(b"\x01" + left + right).digest()


def merkle_root(leaves):
    if type(leaves) is not list and type(leaves) is not tuple:
        raise TypeError("leaves must be a list or tuple")
    n = len(leaves)
    if n == 0:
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
    return node(merkle_root(leaves[:k]), merkle_root(leaves[k:]))


def tenant_root(row_hashes):
    """The tenant checkpoint's root (format version 2): the MERKLE layer's
    split over the chain's row_hashes in seq order, with the tenant's own
    domain bytes (leaf 0x02, node 0x03), so no card root is ever one.
    MUST match store/anchor.py.tenant_root byte-for-byte."""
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


def _tenant_prefix_root(events, first, to):
    """Recompute the tenant Merkle root over the contiguous integer sequence
    `first..to` carried in `events`, or None when `events` does not carry
    every exact integer sequence from `first` through `to` in order without
    gaps or duplicates (#3742). MUST match proof/verify.py."""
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
    return tenant_root(inside)


def checkpoint_digest(root, seq_from, seq_to):
    """The 32 bytes the TSA signed: the Merkle root BOUND to the seq range
    (D-141). Re-derived here so this tool trusts no producer. A bundle that
    relabels the range, or claims a head it does not carry, makes the token
    refuse. MUST match store/anchor.py.checkpoint_digest byte-for-byte."""
    if type(root) is not bytes:
        raise TypeError("root must be exact bytes")
    if len(root) != 32:
        raise ValueError("root must be 32 bytes")
    if type(seq_from) is not int or type(seq_to) is not int:
        raise TypeError("seq_from and seq_to must be exact int")
    if not (0 <= seq_from < 2**64) or not (0 <= seq_to < 2**64):
        raise ValueError("seq_from and seq_to must be in [0, 2**64)")
    return hashlib.sha256(
        root + seq_from.to_bytes(8, "big")
        + seq_to.to_bytes(8, "big")).digest()


GAP = ("RED [chain]: event seq {seq!r} — it carries a tenant_path, and "
       "{why} (a gap passes only under an audit path into a verified tenant "
       "checkpoint)")


def path_root(row_hash, path):
    """The root an audit path reaches from row_hash's TENANT leaf
    (sha256(0x02 ‖ row_hash)), each step ["L"|"R", 64 lowercase hex] naming
    the side its sibling sits on, hashed with the tenant node byte (0x03);
    None when the path cannot be read. No leaf index and no tree size is
    read: the verdict rests on neither. MUST match proof/verify.py."""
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


def signed_imprint(openssl, tp):
    """The SIGNED token's messageImprint as openssl renders it: whether its
    algorithm is sha256, and its bytes as lowercase hex. The TOKEN's
    rendering (`-token_out`), never the reply's: the reply's `-text` prints
    its UNSIGNED status first, where a planted hexdump passed for a digest
    the token never signed (measured 2026-09-24, door 4483 B1's sibling).
    The imprint's own lines only: the `Hash Algorithm:` line right before
    the FIRST `Message data:` (only the version and policy OID lines
    precede it) and the dump lines right after it: indent + 4 hex digits +
    " - ". Token-chosen text (TSA name, extensions) prints later."""
    openssl_s = _exact_path_str(openssl)
    tp_s = _exact_path_str(tp)
    if openssl_s is None or tp_s is None:
        return False, ""
    r = subprocess.run([openssl_s, "ts", "-reply", "-in", tp_s,
                        "-token_out", "-text"],
                       capture_output=True, text=True, timeout=TIMEOUT)
    head, _, rest = r.stdout.partition("\nMessage data:\n")
    rows = []
    for ln in rest.splitlines():
        if not re.match(r"\s*[0-9a-fA-F]{4} - ", ln):
            break
        rows.append(ln[11:59].replace(" ", "").replace("-", ""))
    return head.endswith("\nHash Algorithm: sha256"), "".join(rows).lower()


def _exact_path_str(val):
    tv = type(val)
    if tv is str:
        s = val
    elif tv is _EXACT_PATH_TYPE:
        s = str(val)
    else:
        return None
    if not s or "\x00" in s:
        return None
    try:
        s.encode("utf-8")
    except UnicodeEncodeError:
        return None
    return s


def verify_token(openssl, token_resp_der, digest, ca_paths, log):
    """True iff the RFC-3161 response verifies over `digest` against ANY
    of the supplied CA bundles, by either documented path, and its imprint
    is sha256. Per bundle: path one, then — only on the ESS wrinkle — the
    composed path. A token refused for its OWN imprint (algorithm, bytes)
    is refused outright: no other bundle can change what it signed."""
    openssl_s = _exact_path_str(openssl)
    if openssl_s is None:
        return False
    if type(token_resp_der) is not bytes or not token_resp_der:
        return False
    if type(digest) is not bytes or len(digest) != 32:
        return False
    if type(ca_paths) is not list and type(ca_paths) is not tuple:
        return False
    safe_cas = []
    for ca in ca_paths:
        ca_s = _exact_path_str(ca)
        if ca_s is None:
            return False
        safe_cas.append(ca_s)
    digest_hex = digest.hex()
    with tempfile.TemporaryDirectory() as td:
        tp = Path(td) / "resp.tsr"
        tp.write_bytes(token_resp_der)
        for ca in safe_cas:
            # path one — openssl's own ts -verify
            r = subprocess.run(
                [openssl_s, "ts", "-verify", "-digest", digest_hex,
                 "-sha256", "-in", str(tp), "-CAfile", ca],
                capture_output=True, text=True, timeout=TIMEOUT)
            if r.returncode == 0 and "Verification: OK" in (r.stdout + r.stderr):
                # `-digest` compares the imprint's BYTES, never its
                # algorithm: the verified token's own line decides (P-2c)
                if not signed_imprint(openssl_s, tp)[0]:
                    log("    token: ts-verify OK but imprint algorithm not "
                        "sha256")
                    return False
                log(f"    token: ts-verify OK (CA {ca})")
                return True
            if "ess cert id not found" not in (r.stderr or ""):
                log(f"    token: ts-verify failed vs {ca} "
                    "(not the known ESS wrinkle)")
                continue
            # path two — the documented ESS-id wrinkle: composed proof
            token = Path(td) / "token.der"
            r2 = subprocess.run(
                [openssl_s, "ts", "-reply", "-in", str(tp), "-token_out",
                 "-out", str(token)],
                capture_output=True, timeout=TIMEOUT)
            if r2.returncode != 0:
                log("    token: could not extract token from reply")
                continue
            # YOUR bundle only: without `-no-CApath -no-CAstore` openssl
            # adds its default certificate directory beside `-CAfile`, and a
            # token chaining to any root there passed (measured 2026-09-24,
            # P-2c; `ts -verify` above adds nothing)
            r3 = subprocess.run(
                [openssl_s, "cms", "-verify", "-inform", "DER", "-in",
                 str(token), "-CAfile", ca, "-no-CApath", "-no-CAstore",
                 "-purpose", "timestampsign",
                 "-out", "/dev/null" if sys.platform != "win32" else "NUL"],
                capture_output=True, text=True, timeout=TIMEOUT)
            if r3.returncode != 0:
                log(f"    token: cms-verify failed vs {ca}")
                continue
            # sha256 — the only algorithm Libration ever asks a stamp over —
            # and EQUAL to the digest: this was the digest's hex CONTAINED
            # in the dump, algorithm unread, and a longer signed stamp
            # holding it passed (2026-09-24, door 4494 A1)
            sha256, imprint = signed_imprint(openssl_s, tp)
            if not sha256:
                log("    token: cms chain OK but imprint algorithm not sha256")
                return False
            if imprint != digest_hex:
                log("    token: cms chain OK but imprint does not equal the "
                    "digest")
                return False
            log(f"    token: cms-verify + imprint-bytes OK "
                f"(the ESS wrinkle path; CA {ca})")
            return True
    return False


def gen_time(openssl, token_resp_der):
    """The token's genTime — when the authority signed — in UTC; None if
    none renders. Read ONLY from the SIGNED token inside the reply
    (`ts -reply -token_out -text` prints its TSTInfo and nothing else), and
    only once the reply has VERIFIED — so the time is the authority's signed
    word, never the bundle's. Never the reply's own `-text`: it prints the
    UNSIGNED status first, where a bundle can plant a `Time stamp:` line of
    its own (door 4483 B1 did, and this reader's first version reported it)."""
    openssl_s = _exact_path_str(openssl)
    if openssl_s is None or type(token_resp_der) is not bytes or not token_resp_der:
        return None
    with tempfile.TemporaryDirectory() as td:
        tp = Path(td) / "resp.tsr"
        tp.write_bytes(token_resp_der)
        r = subprocess.run([openssl_s, "ts", "-reply", "-in", str(tp),
                            "-token_out", "-text"],
                           capture_output=True, timeout=TIMEOUT)
    m = re.search(r"^Time stamp: (.+) GMT\r?$",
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


def _verify_leaf_sources(events):
    """Check signed routing links and ratification precedence across events."""
    if type(events) is not list and type(events) is not tuple:
        return "events must be a list", []
    routes, verified, legacy = {}, [], []
    first_ratifications = {}
    seen_int_seqs = set()
    seen_str_seqs = set()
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


def verify_export(path, ca_paths, openssl, log, expected_head=None):
    """Returns (ok: bool, verdict: str) — the verdict's FIRST line is the
    one-line verdict; P-1's `anchored:`/`unverified:` lines follow it (an
    UNUSABLE bundle is still one line). `expected_head`, when given, is
    the tenant's true chain head pinned OUT OF BAND (as the CA is pinned):
    {"seq": int, "row_hash": bytes}. Genesis-rooting binds the chain's
    prefix, not its head, so a whole trailing card can be deleted and the
    remainder still verified whole (D-141) — pinning the head closes that."""
    path_s = _exact_path_str(path)
    if path_s is None:
        return None, ("UNUSABLE: the bundle cannot be read "
                      "(TypeError: path must be exact str or Path)")
    if type(ca_paths) is not list and type(ca_paths) is not tuple:
        return None, ("UNUSABLE: the bundle cannot be read "
                      "(TypeError: ca_paths must be a list or tuple)")
    safe_ca_paths = []
    for ca in ca_paths:
        ca_s = _exact_path_str(ca)
        if ca_s is None:
            return None, ("UNUSABLE: the bundle cannot be read "
                          "(TypeError: ca path must be exact str or Path)")
        safe_ca_paths.append(ca_s)
    if (openssl is not None or safe_ca_paths) and _exact_path_str(openssl) is None:
        return None, ("UNUSABLE: the bundle cannot be read "
                      "(TypeError: openssl must be exact str or Path)")
    if not callable(log):
        return None, ("UNUSABLE: the bundle cannot be read "
                      "(TypeError: log must be callable)")
    if expected_head is not None:
        if type(expected_head) is not dict:
            return None, ("UNUSABLE: the bundle cannot be read "
                          "(TypeError: expected_head must be a dict)")
        expected_head, head_err = _materialize_exact(expected_head)
        if head_err is not None:
            return None, f"UNUSABLE: {head_err}"
        if "seq" not in expected_head or "row_hash" not in expected_head:
            return None, ("UNUSABLE: the bundle cannot be read "
                          "(KeyError: expected_head must carry 'seq' and "
                          "'row_hash')")
        if type(expected_head["seq"]) is not int:
            return None, ("UNUSABLE: the bundle cannot be read "
                          "(TypeError: expected_head['seq'] must be int)")
        if expected_head["seq"] < 1:
            return None, ("UNUSABLE: the bundle cannot be read "
                          "(ValueError: expected_head['seq'] must be >= 1)")
        if type(expected_head["row_hash"]) is not bytes:
            return None, ("UNUSABLE: the bundle cannot be read "
                          "(TypeError: expected_head['row_hash'] must be bytes)")
        if len(expected_head["row_hash"]) != 32:
            return None, ("UNUSABLE: the bundle cannot be read "
                          "(ValueError: expected_head['row_hash'] must be "
                          "32 bytes)")
        expected_head = {
            "seq": expected_head["seq"],
            "row_hash": expected_head["row_hash"],
        }
    try:
        export = json.loads(
            Path(path_s).read_text(encoding="utf-8"),
            parse_constant=_reject_json_constant,
            object_pairs_hook=_no_duplicate_keys,
        )
        export, mat_err = _materialize_exact(export)  # before any layer reads it (door 4624's A1)
        if mat_err is not None:
            if mat_err == _TOO_DEEP_MSG:
                return None, TOO_DEEP
            return None, f"UNUSABLE: {mat_err}"
        defect = find_string_defect(export)
        if defect is not None:
            raise ValueError(f"export string {defect}")
        if type(export) is not dict:
            raise TypeError("export must be a dict")
        # the version (2026-10-31): none is version 1, judged as before; 2
        # widens COVERAGE by the tenant checkpoint; anything else is unread
        v2 = "format_version" in export
        if v2 and not (type(export["format_version"]) is int
                       and export["format_version"] == FORMAT_VERSION):
            return None, UNKNOWN_VERSION
        for top_key in ("events", "card_merkle", "checkpoints"):
            if top_key not in export:
                raise KeyError(top_key)
            if type(export[top_key]) is not list:
                raise TypeError(f"{top_key!r} must be a list")
        for e in export["events"]:
            if type(e) is not dict:
                raise TypeError("event row must be a dict")
        events = sorted(export["events"], key=lambda e: e["seq"])
        for e in events:
            for bin_key in ("canonical_bytes", "prev_hash", "row_hash"):
                if bin_key not in e:
                    raise KeyError(bin_key)
                val = e[bin_key]
                if bin_key == "prev_hash":
                    if val is None:
                        e[bin_key] = None
                    elif type(val) is not str:
                        raise TypeError("event 'prev_hash' must be base64 string or null")
                    else:
                        e[bin_key] = b64(val)
                else:
                    if type(val) is not str:
                        raise TypeError(f"event {bin_key!r} must be base64 string")
                    e[bin_key] = b64(val)
        merkle = export["card_merkle"]
        for m in merkle:
            if type(m) is not dict:
                raise TypeError("card_merkle row must be a dict")
            if "leaf_hash" not in m:
                raise KeyError("leaf_hash")
            if type(m["leaf_hash"]) is not str:
                raise TypeError("card_merkle 'leaf_hash' must be base64 string")
            m["leaf_hash"] = b64(m["leaf_hash"])
        # each checkpoint ROW is read on its own (P-1b): a malformed one is
        # NAMED and the next is read; one with a readable root stays in the
        # list, so over a card's root it is named there too, as in-tree
        checkpoints, malformed = [], []  # (name, row, defect)
        for i, c in enumerate(export["checkpoints"]):
            defect = row_defect(c)
            # its id only when printable one-line text (P-2c), and bare only
            # as a UUID's text (door 4624's A2)
            k = (printable(c.get("checkpoint_id")) if type(c) is dict
                 else None)
            if defect:
                malformed.append(f"row #{i}" + (f" (checkpoint {shown(k)})"
                                                if k else "") + f" {defect}")
                if defect.startswith(("[row]", "[root_hash]")):
                    continue
            c["root_hash"] = b64(c["root_hash"])
            c["_token"] = None if defect else b64(c["tsa1_ref"])
            checkpoints.append((shown(k) if k else f"#{i}", c, defect))
        if malformed and len(malformed) == len(export["checkpoints"]):
            # not one row to verify: ONE verdict line, never a stack-trace
            # (the door's F-1) — the first three rows named, the rest counted
            raise ValueError("no checkpoint row can be read — "
                             + "; ".join(malformed[:3])
                             + (f"; and {len(malformed) - 3} more"
                                if len(malformed) > 3 else ""))
    except RecursionError:  # the belt (A1): past the parser's own limit,
        return None, TOO_DEEP  # which lies far past MAX_DEPTH
    except (KeyError, ValueError, TypeError, OverflowError,
            binascii.Error, OSError) as e:
        return None, f"UNUSABLE: the bundle cannot be read ({type(e).__name__}: {e})"

    if not events:
        return False, "RED [chain]: the export carries no events"

    # 1 · CANONICAL
    # An event's seq is printed as its repr in every verdict line, as the
    # head check prints it: an integer's is its digits; a string's is quoted
    # and escaped, so a line break in it draws no verdict line of its own
    # (door 4607's A4). ponytail: the escaping is Python's repr — a port
    # prints these bytes only if it escapes alike; specify it in
    # EXPORT_FORMAT.md when a second implementation exists.
    for e in events:
        try:
            envelope = {"tenant_id": e["tenant_id"], "seq": e["seq"],
                        "card_id": e["card_id"], "literal": e["literal"],
                        "actor": {"type": e["actor_type"],
                                  "ref": e["actor_ref"]},
                        "payload": e["payload"]}
        except KeyError as k:  # a field it needs is missing: this layer's
            # refusal, one line — it was a stack-trace (door 4621's A9)
            return False, (f"RED [canonical]: event seq {e['seq']!r} — "
                           f"[{k.args[0]}] missing")
        # the events[] table's types, before the bytes, which a bundle can
        # derive over any value (door 4624's A5); card_id is read at MERKLE,
        # and seq's type is not checked (EXPORT_FORMAT.md says why)
        for field in ("tenant_id", "literal", "actor_type", "actor_ref"):
            if type(e[field]) is not str and (
                    field != "actor_ref" or e[field] is not None):
                return False, (f"RED [canonical]: event seq {e['seq']!r} — "
                               f"[{field}] not a string")
        try:
            derived = canonical(envelope)
        except (TypeError, ValueError) as exc:
            return None, (f"UNUSABLE: the bundle cannot be read "
                          f"({type(exc).__name__}: {exc})")
        if derived != e["canonical_bytes"]:
            return False, (f"RED [canonical]: event seq {e['seq']!r} — the "
                           "canonical bytes do not reflect the event's own columns")
    log(f"  canonical: {len(events)} events reflect their columns")

    # 2 · CHAIN — strictly increasing positive event `seq` (#3407) plus
    # format version 2's card-scoped route (2026-10-31): an event whose
    # predecessor the bundle does not carry passes only with a `tenant_path`
    # reaching a verified tenant checkpoint, and every path a bundle carries
    # must verify; a bundle carrying one never gets the full-chain verdict.
    # Version 1 never gets the route.
    all_hashes = {e["row_hash"] for e in events}
    prev, prev_seq, gapped = b"", None, []
    seen_prevs = set()
    for idx, e in enumerate(events):
        seq = e["seq"]
        t_seq = type(seq)
        if t_seq is int:
            if seq < 1:
                return False, (f"RED [chain]: event seq {seq!r} — seq must "
                               "be a positive integer (>= 1)")
        elif t_seq is not str:
            return False, (f"RED [chain]: event seq {seq!r} — seq must "
                           "be a positive integer")
        if prev_seq is not None and not (prev_seq < seq):
            return False, (f"RED [chain]: event seq {seq!r} — duplicate or "
                           f"non-increasing seq (previous seq {prev_seq!r})")
        prior_seq = prev_seq
        prev_seq = seq
        got_prev = e["prev_hash"] if e["prev_hash"] is not None else b""
        if got_prev != b"" and len(got_prev) != 32:
            return False, (f"RED [chain]: event seq {seq!r} — prev_hash "
                           "must be 32 bytes")
        if idx == 0 and got_prev == b"" and t_seq is int and seq != 1:
            return False, (f"RED [chain]: event seq {seq!r} — genesis event "
                           "with empty prev_hash must have seq 1")
        if got_prev != prev:
            if not (v2 and "tenant_path" in e):
                return False, (f"RED [chain]: event seq {seq!r} — "
                               "prev_hash is not the prior row's row_hash "
                               "(genesis-rooted linkage broken)")
            if idx == 0 and t_seq is int and seq == 1:
                return False, (f"RED [chain]: event seq {seq!r} — seq 1 "
                               "cannot have a non-empty prev_hash")
            if idx > 0 and got_prev == b"":
                return False, (f"RED [chain]: event seq {seq!r} — "
                               "non-initial event cannot have empty prev_hash")
            if (prior_seq is not None and type(prior_seq) is int
                    and t_seq is int and seq == prior_seq + 1):
                return False, (f"RED [chain]: event seq {seq!r} — consecutive "
                               f"seqs {prior_seq} and {seq} cannot have a "
                               "hash-chain gap")
            if got_prev in all_hashes:
                return False, (f"RED [chain]: event seq {seq!r} — prev_hash "
                               "references a non-adjacent event in the bundle")
            gapped.append(e)
        else:
            if (prior_seq is not None and type(prior_seq) is int
                    and t_seq is int and seq != prior_seq + 1):
                return False, (f"RED [chain]: event seq {seq!r} — "
                               f"non-contiguous seq jump from {prior_seq} "
                               f"to {seq} on linked event (expected "
                               f"{prior_seq + 1})")
        if got_prev in seen_prevs:
            return False, (f"RED [chain]: event seq {seq!r} — duplicate "
                           "prev_hash in chain")
        seen_prevs.add(got_prev)
        if hashlib.sha256(got_prev + e["canonical_bytes"]).digest() != e["row_hash"]:
            return False, (f"RED [chain]: event seq {seq!r} — row_hash "
                           "is not sha256(prev ‖ canonical)")
        prev = e["row_hash"]
    scoped = None
    pathed = [e for e in events if v2 and "tenant_path" in e]
    if pathed:  # every gap is among them (above)
        # the ONE tenant checkpoint every carried path reaches, its token
        # verified by the TIMESTAMP layer's path, its range holding them
        tenant, root = events[0]["tenant_id"], None
        for e in pathed:
            if e["tenant_id"] != tenant:
                return False, GAP.format(seq=e["seq"], why="it is another "
                                         "tenant's event than the bundle's "
                                         "first")
            got = path_root(e["row_hash"], e["tenant_path"])
            if got is None:
                return False, GAP.format(seq=e["seq"], why="its audit path "
                                         "cannot be read")
            if root is not None and got != root:
                return False, GAP.format(seq=e["seq"], why="its audit path "
                                         "reaches another root than the gap "
                                         "before it")
            root = got
        for name, cp, _ in sorted((o for o in checkpoints if not o[2]
                                   and o[1]["root_hash"] == root),
                                  key=lambda o: o[0]):
            if not all(type(e["seq"]) is int and cp["seq_from"] <= e["seq"]
                       <= cp["seq_to"] for e in pathed):
                continue
            if verify_token(openssl, cp["_token"], checkpoint_digest(
                    root, cp["seq_from"], cp["seq_to"]), safe_ca_paths, log):
                at = gen_time(openssl, cp["_token"])
                scoped = (name, cp["seq_from"], cp["seq_to"],
                          at.isoformat().replace("+00:00", "Z") if at
                          else "an unreadable genTime")
                break
        if scoped is None:
            return False, GAP.format(seq=pathed[0]["seq"], why="its audit "
                                     "path reaches no checkpoint whose token "
                                     "verifies against your CA bundle(s) "
                                     "over a range holding it")
        log(f"  chain: {len(gapped)} gap(s); {len(pathed)} audit path(s), "
            "each verified")
    else:
        log("  chain: linked and genesis-rooted")

    # HEAD (D-141) — the chain proves its prefix, not its head; a pinned
    # head closes the clean-tail-drop gap. `events` is seq-sorted.
    # It compares the LAST event's `seq` and `row_hash` with the pin, and
    # says which of them missed (door 4549's A4: a rewrite once read as a
    # deletion); a seq that is not an integer is refused as before, never
    # ordered. ponytail: past the pin only the last event is compared, so
    # the words cannot say whether the pinned seq's row here is the pinned
    # one — look that row up by seq when a stranger needs the difference.
    if expected_head is not None:
        seq, pin = events[-1]["seq"], expected_head["seq"]
        if seq == pin and events[-1]["row_hash"] != expected_head["row_hash"]:
            return False, (f"RED [truncation]: the chain head is seq {pin}, "
                           "the pinned seq, but its row_hash is not the "
                           "pinned row_hash — the head, or an earlier event "
                           "with the chain re-derived after it, was "
                           "rewritten")
        if seq != pin:
            how = (f"not the pinned head seq {pin} (not an integer)"
                   if type(seq) is not int else
                   f"short of the pinned head seq {pin} — the events after "
                   f"seq {seq} are missing (a dropped tail)" if seq < pin else
                   f"past the pinned head seq {pin} — the bundle runs beyond "
                   "the pinned head")
            return False, (f"RED [truncation]: the chain head is seq "
                           f"{seq!r}, {how}")
        log("  head: reaches the pinned head")

    # 3+4 · MERKLE + TIMESTAMP, per card — anchored if ANY checkpoint over
    # the card's root verifies; each one that does not is NAMED (P-1)
    # A card_id is a string or null and an event_id a string (EXPORT_FORMAT):
    # an array or object as a key was a stack-trace (door 4621's A9). A leaf
    # keyed by anything else is no card's leaf, and an event whose card_id is
    # neither is refused here, on one line. ponytail: such a leaf row is
    # passed over unnamed, as one whose event_id no event carries is; name it
    # in a `malformed:` line if a stranger needs to see it.
    leaves_by_card = {}
    for m in merkle:
        if type(m.get("card_id")) is str and type(m.get("event_id")) is str:
            leaves_by_card.setdefault(m["card_id"], {})[m["event_id"]] = \
                m["leaf_hash"]
    cards = {}
    for e in events:
        if e["card_id"] is not None:
            if type(e["card_id"]) is not str:
                return False, (f"RED [merkle]: event seq {e['seq']!r} — "
                               "[card_id] not a string")
            cards.setdefault(e["card_id"], []).append(e)

    # lines: the verdict's lines after its first — the malformed rows first
    verified, lines = set(), [f"malformed: checkpoint {m}" for m in malformed]

    def said(first):
        return "\n".join([first, *lines])

    for card_id, card_events in cards.items():
        # the card as a verdict line prints it: bare when it is a UUID's text,
        # else its repr — a line break in it drew lines of its own (door
        # 4607's A4), and a space ran its text into the line (door 4621's A5)
        card = shown(card_id)
        card_events.sort(key=lambda e: e["seq"])
        recomputed = [leaf(e["row_hash"]) for e in card_events]
        stored = leaves_by_card.get(card_id, {})
        for e, lf in zip(card_events, recomputed):
            eid = e.get("event_id")  # a leaf is keyed by a string (above)
            if type(eid) is not str or stored.get(eid) != lf:
                # and the field is named when it is the cause (door 4624's A6)
                why = "" if type(eid) is str else (
                    f" (event seq {e['seq']!r}: [event_id] "
                    f"{'missing' if 'event_id' not in e else 'not a string'})")
                return False, said(f"RED [merkle]: card {card} — a stored "
                                   "leaf does not equal sha256(0x00 ‖ "
                                   f"row_hash){why}")
        root = merkle_root(recomputed)
        # every checkpoint over this root, by NAME (its id; its position when
        # the bundle carries none, or none printable) — so no line depends
        # on the list's order
        over = sorted((o for o in checkpoints if o[1]["root_hash"] == root),
                      key=lambda o: o[0])
        if not over:
            return False, said(f"RED [merkle]: card {card} — no checkpoint "
                               "carries this card's recomputed Merkle root")
        anchored, failed = [], []
        for name, cp, defect in over:
            if defect:  # named above; over this root it fails, as in-tree:
                failed.append((name, "merkle" if cp.get("seq_from") is None
                               or cp.get("seq_to") is None else "timestamp"))
                continue
            digest = checkpoint_digest(root, cp["seq_from"], cp["seq_to"])
            if verify_token(openssl, cp["_token"], digest, safe_ca_paths, log):
                anchored.append((gen_time(openssl, cp["_token"]), name))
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
                return False, said(
                    f"RED [timestamp]: card {card} — the RFC-3161 token "
                    "does not verify over the root+range digest against your "
                    "CA bundle(s), by either path")
            return False, said(f"RED [merkle]: card {card} — the checkpoint "
                               "carries no signed seq range (D-141) — its head "
                               "is unbound")
        verified.add(card_id)
    log(f"  merkle+timestamp: {len(verified)} card(s) anchored")

    # the TENANT checkpoint (version 2 only; the header says how): the
    # qualifying row with the highest seq_to first, its root recomputed from
    # this bundle's own events, its token by the TIMESTAMP layer's path.
    # Full-chain, genesis-rooted bundles only (#2307): a scoped/gapped
    # bundle relaxes genesis-rooting and prev_hash contiguity in layer 2,
    # so hashing its carried subset into `tenant_root` would bless a
    # synthetic checkpoint over an incomplete chain.
    first, tenant_to = events[0]["seq"], None
    if (v2 and scoped is None and not gapped
            and events[0]["prev_hash"] in (None, b"")
            and type(first) is int and first == 1):
        roots = {}
        for name, cp, _ in sorted(
                (o for o in checkpoints
                 if not o[2] and o[1]["seq_from"] == first),
                key=lambda o: (-o[1]["seq_to"], o[0])):
            to = cp["seq_to"]
            if tenant_to is not None and to < tenant_to:
                break
            if to not in roots:
                roots[to] = _tenant_prefix_root(events, first, to)
            if roots[to] is None or roots[to] != cp["root_hash"]:
                continue  # not a tenant checkpoint over this bundle's chain
            if verify_token(openssl, cp["_token"],
                            checkpoint_digest(roots[to], first, to),
                            safe_ca_paths, log):
                if tenant_to is None:
                    at = gen_time(openssl, cp["_token"])
                    when = (at.isoformat().replace("+00:00", "Z") if at
                            else "an unreadable genTime")
                    lines.append(f"anchored: tenant chain seq {first}..{to} at "
                                 f"{when} (checkpoint {name})")
                    tenant_to = to
                continue
            lines.append(f"unverified: checkpoint {name} [timestamp] over "
                         f"the tenant chain through seq {to}")
        log(f"  tenant: {'through seq ' + str(tenant_to) if tenant_to is not None else 'no tenant checkpoint verified'}")

    # 5 · COVERAGE — a card-free event is also covered inside the verified
    # tenant checkpoint's range (version 2); nothing else is new
    if not verified and tenant_to is None:
        return False, "RED [coverage]: no checkpoint verified — this proves nothing"
    for e in events:
        if e["card_id"] is None and tenant_to is not None and type(
                e["seq"]) is int and e["seq"] <= tenant_to:
            continue
        if e["card_id"] not in verified:
            return False, said(f"RED [coverage]: event seq {e['seq']!r} rides "
                               "under no verified checkpoint")
    problem, source_lines = _verify_leaf_sources(events)
    if problem is not None:
        return False, said(f"RED [source]: {problem}")
    lines.extend(source_lines)
    head_note = (" (head pinned and reached)" if expected_head is not None
                 else " (HEAD NOT PINNED — a deleted trailing card is "
                 "undetectable; pass --head SEQ:ROWHASH_HEX to close it)")
    if scoped is not None:
        name, a, b, when = scoped
        return True, said(
            f"GREEN (SCOPED): as of tenant checkpoint {name} (tenant chain "
            f"seq {a}..{b} at {when}): {len(verified)} anchored card(s); all "
            f"{len(events)} carried events covered and verified against your "
            "CA bundle(s), each gap placed by an audit path into that "
            "checkpoint; the events it omits are committed by its signed "
            "root, never shown, so this proves neither their contents nor "
            f"that the signed tree is the whole chain{head_note}")
    return True, said(f"GREEN: {len(verified)} anchored card(s); all "
                      f"{len(events)} events covered and verified against "
                      f"your CA bundle(s){head_note}")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("bundle", help="the export JSON file")
    ap.add_argument("--ca", action="append", required=True,
                    help="trusted CA bundle PEM (repeatable); pin your own")
    ap.add_argument("--openssl", default=None)
    ap.add_argument("--head", default=None, metavar="SEQ:ROWHASH_HEX",
                    help="pin the tenant's true chain head, obtained out of "
                    "band exactly as you pin the CA. Closes tail-truncation; "
                    "without it a deleted trailing card is undetectable.")
    ap.add_argument("--explain", action="store_true")
    args = ap.parse_args()
    expected_head = None
    if args.head is not None:
        if not re.fullmatch(r"[1-9][0-9]*:[0-9a-f]{64}", args.head):
            print("UNUSABLE: --head must be SEQ:ROWHASH_HEX")
            return 2
        seq_s, rh_hex = args.head.split(":", 1)
        try:
            head_seq = int(seq_s)
        except ValueError:
            print("UNUSABLE: --head must be SEQ:ROWHASH_HEX")
            return 2
        if _int_str_defect(head_seq) is not None:
            print("UNUSABLE: --head must be SEQ:ROWHASH_HEX")
            return 2
        expected_head = {"seq": head_seq, "row_hash": bytes.fromhex(rh_hex)}
    openssl = _exact_path_str(
        args.openssl if args.openssl is not None else shutil.which("openssl")
    )
    if openssl is None:
        print("UNUSABLE: no openssl binary found (pass --openssl)")
        return 2
    # asked ONCE, before anything is read (P-2d, door 4506 A4): LibreSSL's
    # `ts -verify` refuses genuine tokens and its `cms` has no `-no-CAstore`
    # (nor, by its docs, has OpenSSL 1.1.1; not measured), so the verdict
    # was a RED that blamed the bundle for the stranger's openssl. Only
    # the FIRST line is read, and printed as `ascii()` unless printable:
    # the verdict stays one line.
    # ponytail: 3.x only, as measured; widen once 4.x is measured on
    # `ts -verify` and `cms -verify -no-CAstore`
    try:
        r = subprocess.run([openssl, "version"], capture_output=True,
                           text=True, errors="replace",
                           stdin=subprocess.DEVNULL, timeout=TIMEOUT)
        ver = r.stdout.partition("\n")[0]
        found = ver if ver and ver.isprintable() else ascii(ver)
        usable = r.returncode == 0 and re.match(r"OpenSSL 3\.", ver)
    except (OSError, subprocess.TimeoutExpired) as e:
        found, usable = f"nothing runnable: {type(e).__name__}", False
    if not usable:
        print(f"UNUSABLE: this verifier requires OpenSSL 3.x (found {found}); "
              "name one with --openssl PATH")
        return 2
    safe_cas = []
    for ca in args.ca:
        ca_s = _exact_path_str(ca)
        try:
            ca_ok = ca_s is not None and Path(ca_s).is_file()
        except OSError:
            ca_ok = False
        if not ca_ok:
            safe_ca = (
                ca if (ca_s is not None and ca.isprintable()) else ascii(ca)
            )
            print(f"UNUSABLE: CA bundle not found: {safe_ca}")
            return 2
        safe_cas.append(ca_s)
    bundle_s = _exact_path_str(args.bundle)
    if bundle_s is None:
        print("UNUSABLE: the bundle cannot be read "
              "(TypeError: path must be exact str or Path)")
        return 2
    log = print if args.explain else (lambda *a, **k: None)
    ok, line = verify_export(bundle_s, safe_cas, openssl, log, expected_head)
    print(line)
    if ok is None:
        return 2
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
