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


def b64(s):
    if s is None:
        return None
    return base64.b64decode(s, validate=True)


def printable(k):
    """`k` as the verdict may print it — None when it is not printable
    one-line text (a newline in it would draw a line of its own)."""
    return k if k is not None and str(k).isprintable() else None


#: a UUID's text, RFC 4122's 8-4-4-4-12 hex digits: the one card_id a
#: verdict line prints bare, whole-string (`fullmatch`, so no trailing
#: newline slips past an anchor) and ASCII only (door 4621's A5)
UUID = re.compile(r"[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}")


def shown(k):
    """A card_id or checkpoint_id as a verdict line prints it: bare when it
    is a UUID's text, else its repr (door 4621's A5; door 4624's A2)."""
    return k if isinstance(k, str) and UUID.fullmatch(k) else repr(k)


#: the most arrays and objects a bundle may nest one inside another, its
#: own object the first (door 4624's A1). The test fixture's export nests
#: 5. The parser, and each layer that re-serializes, prints or sorts what
#: it reads, RECURSES, so a value nested deep enough was a traceback (from
#: about 10,000 deep under Python 3.12, 100,000 under 3.14, as measured on
#: one machine). ponytail: one fixed cap, also under 3.10/3.11's default
#: recursion limit of 1,000 (not measured); widen it only with the format.
MAX_DEPTH = 100
TOO_DEEP = (f"UNUSABLE: the bundle cannot be read (it nests more than "
            f"{MAX_DEPTH} arrays and objects deep)")


def too_deep(value):
    """Whether `value` nests more than MAX_DEPTH arrays, tuples and objects
    (or contains a reference cycle) — iterative post-order DFS in O(V+E)
    time, never a recursion, safe on cycles and shared-reference DAGs."""
    if not isinstance(value, (dict, list, tuple)):
        return False
    stack = [(value, 1, False)]
    active = set()
    height = {}
    while stack:
        v, depth, exiting = stack.pop()
        vid = id(v)
        if exiting:
            active.remove(vid)
            children = (dict.values(v) if isinstance(v, dict) else
                        list.__iter__(v) if isinstance(v, list) else
                        tuple.__iter__(v))
            max_child = 0
            for c in children:
                if isinstance(c, (dict, list, tuple)):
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
        children = (dict.values(v) if isinstance(v, dict) else
                    list.__iter__(v) if isinstance(v, list) else
                    tuple.__iter__(v))
        for c in children:
            if isinstance(c, (dict, list, tuple)):
                stack.append((c, depth + 1, False))
    return False


def row_defect(c):
    """Why a checkpoint ROW cannot be read — "[field] defect" — or None.
    The in-tree verifier's `_defect` asks the same questions, in the same
    order, in the same words (P-1b): a `[row]` or `[root_hash]` defect
    leaves no root to read, so that row can lie over no card's root. The
    id is asked LAST (P-2c), and is never printed unless printable."""
    if not isinstance(c, dict):
        return "[row] not a JSON object"
    for k in ("root_hash", "tsa1_ref", "seq_from", "seq_to"):
        v = c.get(k)
        if v is None:
            return f"[{k}] {'null' if k in c else 'missing'}"
        if k in ("root_hash", "tsa1_ref"):
            try:
                b64(v)
            except (TypeError, ValueError):  # binascii.Error is a ValueError
                return f"[{k}] not base64"
        elif not isinstance(v, int):  # never coerced: "5" and 5.0 are not 5
            return f"[{k}] not an integer"
        elif not 0 <= v < 2**64:
            return f"[{k}] out of range"
    if c.get("checkpoint_id") is not None and printable(
            c["checkpoint_id"]) is None:
        return "[checkpoint_id] not printable"
    return None


def string_defect(s):
    """Why `s` is not valid portable RFC-8259 UTF-8 / PostgreSQL text, or
    None. Rejects NUL bytes (`\\x00`, forbidden in PostgreSQL text/jsonb)
    and UTF-16 surrogates (`0xD800..0xDFFF`, invalid in RFC 8259 UTF-8 JSON
    and rejected by strict UTF-8 / non-Python verifiers). Calls unbound `str`
    methods so `str` subclasses cannot spoof `__contains__` or `encode`."""
    if str.__contains__(s, "\x00"):
        return "contains NUL byte (\\u0000)"
    try:
        str.encode(s, "utf-8")
    except UnicodeEncodeError:
        return "contains lone UTF-16 surrogate"
    return None


def find_string_defect(value):
    """Iteratively scan `value` (dicts, lists, tuples, strings — both dict
    keys and values; skipping `bytes`) for NUL bytes or UTF-16 surrogates.
    Tracks container ids so cyclic references and shared-reference DAGs
    complete in O(V+E) time, and uses unbound container iterators so
    subclasses cannot hide elements."""
    todo = [value]
    seen = set()
    while todo:
        v = todo.pop()
        if isinstance(v, str):
            defect = string_defect(v)
            if defect is not None:
                return defect
        elif isinstance(v, dict):
            vid = id(v)
            if vid in seen:
                continue
            seen.add(vid)
            for k, val in dict.items(v):
                if isinstance(k, str):
                    defect = string_defect(k)
                    if defect is not None:
                        return defect
                if isinstance(val, (str, dict, list, tuple)):
                    todo.append(val)
        elif isinstance(v, (list, tuple)):
            vid = id(v)
            if vid in seen:
                continue
            seen.add(vid)
            items = list.__iter__(v) if isinstance(v, list) else tuple.__iter__(v)
            for item in items:
                if isinstance(item, (str, dict, list, tuple)):
                    todo.append(item)
    return None


def canonical(envelope):
    defect = find_string_defect(envelope)
    if defect is not None:
        raise ValueError(f"canonical envelope string {defect}")
    return json.dumps(envelope, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode()


def leaf(row_hash):
    return hashlib.sha256(b"\x00" + row_hash).digest()


def node(left, right):
    return hashlib.sha256(b"\x01" + left + right).digest()


def merkle_root(leaves):
    n = len(leaves)
    if n == 0:
        raise ValueError("a Merkle root over no leaves is not a checkpoint")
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


def checkpoint_digest(root, seq_from, seq_to):
    """The 32 bytes the TSA signed: the Merkle root BOUND to the seq range
    (D-141). Re-derived here so this tool trusts no producer. A bundle that
    relabels the range, or claims a head it does not carry, makes the token
    refuse. MUST match store/anchor.py.checkpoint_digest byte-for-byte."""
    return hashlib.sha256(
        root + int(seq_from).to_bytes(8, "big")
        + int(seq_to).to_bytes(8, "big")).digest()


GAP = ("RED [chain]: event seq {seq!r} — it carries a tenant_path, and "
       "{why} (a gap passes only under an audit path into a verified tenant "
       "checkpoint)")


def path_root(row_hash, path):
    """The root an audit path reaches from row_hash's TENANT leaf
    (sha256(0x02 ‖ row_hash)), each step ["L"|"R", 64 lowercase hex] naming
    the side its sibling sits on, hashed with the tenant node byte (0x03);
    None when the path cannot be read. No leaf index and no tree size is
    read: the verdict rests on neither. MUST match proof/verify.py."""
    if not isinstance(path, list):
        return None
    h = hashlib.sha256(b"\x02" + row_hash).digest()
    for step in path:
        if not (isinstance(step, list) and len(step) == 2
                and step[0] in ("L", "R") and isinstance(step[1], str)
                and len(step[1]) == 64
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
    r = subprocess.run([openssl, "ts", "-reply", "-in", str(tp),
                        "-token_out", "-text"],
                       capture_output=True, text=True, timeout=TIMEOUT)
    head, _, rest = r.stdout.partition("\nMessage data:\n")
    rows = []
    for ln in rest.splitlines():
        if not re.match(r"\s*[0-9a-fA-F]{4} - ", ln):
            break
        rows.append(ln[11:59].replace(" ", "").replace("-", ""))
    return head.endswith("\nHash Algorithm: sha256"), "".join(rows).lower()


def verify_token(openssl, token_resp_der, digest, ca_paths, log):
    """True iff the RFC-3161 response verifies over `digest` against ANY
    of the supplied CA bundles, by either documented path, and its imprint
    is sha256. Per bundle: path one, then — only on the ESS wrinkle — the
    composed path. A token refused for its OWN imprint (algorithm, bytes)
    is refused outright: no other bundle can change what it signed."""
    digest_hex = digest.hex()
    with tempfile.TemporaryDirectory() as td:
        tp = Path(td) / "resp.tsr"
        tp.write_bytes(token_resp_der)
        for ca in ca_paths:
            # path one — openssl's own ts -verify
            r = subprocess.run(
                [openssl, "ts", "-verify", "-digest", digest_hex,
                 "-sha256", "-in", str(tp), "-CAfile", str(ca)],
                capture_output=True, text=True, timeout=TIMEOUT)
            if r.returncode == 0 and "Verification: OK" in (r.stdout + r.stderr):
                # `-digest` compares the imprint's BYTES, never its
                # algorithm: the verified token's own line decides (P-2c)
                if not signed_imprint(openssl, tp)[0]:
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
                [openssl, "ts", "-reply", "-in", str(tp), "-token_out",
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
                [openssl, "cms", "-verify", "-inform", "DER", "-in",
                 str(token), "-CAfile", str(ca), "-no-CApath", "-no-CAstore",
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
            sha256, imprint = signed_imprint(openssl, tp)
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
    with tempfile.TemporaryDirectory() as td:
        tp = Path(td) / "resp.tsr"
        tp.write_bytes(token_resp_der)
        r = subprocess.run([openssl, "ts", "-reply", "-in", str(tp),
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
    """Check signed routing links and ratification precedence in chain order."""
    routes, verified, legacy = {}, [], []
    first_ratifications = {}
    selection_classes = ("operator_attestation", "reporter_ride_back")
    for event in events:
        seq = event["seq"]
        tenant, card = event["tenant_id"], event["card_id"]
        literal = event["literal"]
        # The producer refuses machine fallback when a ratification
        # row exists, even if that row supplies no usable leaf.
        if type(seq) is int and literal in ("claim.ratified", "claim.reratified"):
            first_ratifications.setdefault((tenant, card), seq)
        payload = event["payload"]
        if literal in ("verification.class_selected", "verification.confirmed"):
            if not isinstance(payload, dict):
                return f"event seq {seq!r}: {literal} payload must be a JSON object", []
            if literal == "verification.confirmed":
                if "_class_selection_staging_id" in payload:
                    return (f"event seq {seq!r}: leaked _class_selection_staging_id "
                            "on verification.confirmed"), []
                continue
            if "_leaf_source_staging_id" in payload:
                return (f"event seq {seq!r}: leaked _leaf_source_staging_id "
                        "on verification.class_selected"), []
        if not isinstance(payload, dict):
            continue
        if (literal in ("route.resolved", "route.exception")
                and event["actor_type"] == "system_job" and type(seq) is int):
            routes[(tenant, card, seq)] = payload
        if literal != "verification.class_selected":
            continue
        selection = payload.get("class")
        machine = selection in selection_classes and payload.get("leaf_source") == "machine"
        if "leaf_proof_version" not in payload:
            if machine:
                legacy.append(f"legacy source: {selection} seq {seq!r} has no recorded routing link")
            continue
        version = payload["leaf_proof_version"]
        if type(version) is not int or version != 1:
            return f"event seq {seq!r}: unknown leaf proof version", []
        source_seq = payload.get("leaf_seq")
        run = payload.get("issue_class_run")
        leaf = payload.get("leaf")
        if (not machine or event["actor_type"] != "human" or card is None
                or type(seq) is not int or type(source_seq) is not int
                or not 0 < source_seq < seq
                or not isinstance(leaf, str) or not leaf
                or not isinstance(run, str) or not run):
            return f"event seq {seq!r}: invalid machine selection or routing link", []
        ratification = first_ratifications.get((tenant, card))
        if ratification is not None and ratification < seq:
            return (f"event seq {seq}: earlier ratification seq {ratification} "
                    "takes precedence over machine selection", [])
        route = routes.get((tenant, card, source_seq))
        if (route is None or route.get("issue_class") != leaf
                or route.get("issue_class_run") != run):
            return f"event seq {seq}: routing seq {source_seq} does not supply this leaf and run", []
        verified.append(f"verified source: {selection} seq {seq} uses routing seq {source_seq}")
    return None, verified + legacy if verified else verified


def verify_export(path, ca_paths, openssl, log, expected_head=None):
    """Returns (ok: bool, verdict: str) — the verdict's FIRST line is the
    one-line verdict; P-1's `anchored:`/`unverified:` lines follow it (an
    UNUSABLE bundle is still one line). `expected_head`, when given, is
    the tenant's true chain head pinned OUT OF BAND (as the CA is pinned):
    {"seq": int, "row_hash": bytes}. Genesis-rooting binds the chain's
    prefix, not its head, so a whole trailing card can be deleted and the
    remainder still verified whole (D-141) — pinning the head closes that."""
    try:
        export = json.loads(Path(path).read_text(encoding="utf-8"))
        if too_deep(export):  # before any layer reads it (door 4624's A1)
            return None, TOO_DEEP
        defect = find_string_defect(export)
        if defect is not None:
            raise ValueError(f"export string {defect}")
        # the version (2026-10-31): none is version 1, judged as before; 2
        # widens COVERAGE by the tenant checkpoint; anything else is unread
        v2 = isinstance(export, dict) and "format_version" in export
        if v2 and not (type(export["format_version"]) is int
                       and export["format_version"] == FORMAT_VERSION):
            return None, UNKNOWN_VERSION
        events = sorted(export["events"], key=lambda e: e["seq"])
        for e in events:
            e["canonical_bytes"] = b64(e["canonical_bytes"])
            e["prev_hash"] = b64(e["prev_hash"])
            e["row_hash"] = b64(e["row_hash"])
        merkle = export["card_merkle"]
        for m in merkle:
            m["leaf_hash"] = b64(m["leaf_hash"])
        # each checkpoint ROW is read on its own (P-1b): a malformed one is
        # NAMED and the next is read; one with a readable root stays in the
        # list, so over a card's root it is named there too, as in-tree
        checkpoints, malformed = [], []  # (name, row, defect)
        for i, c in enumerate(export["checkpoints"]):
            defect = row_defect(c)
            # its id only when printable one-line text (P-2c), and bare only
            # as a UUID's text (door 4624's A2)
            k = (printable(c.get("checkpoint_id")) if isinstance(c, dict)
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
            if not isinstance(e[field], str) and (
                    field != "actor_ref" or e[field] is not None):
                return False, (f"RED [canonical]: event seq {e['seq']!r} — "
                               f"[{field}] not a string")
        if canonical(envelope) != e["canonical_bytes"]:
            return False, (f"RED [canonical]: event seq {e['seq']!r} — the "
                           "canonical bytes do not reflect the event's own columns")
    log(f"  canonical: {len(events)} events reflect their columns")

    # 2 · CHAIN — format version 2's card-scoped route (2026-10-31): an
    # event whose predecessor the bundle does not carry passes only with a
    # `tenant_path` reaching a verified tenant checkpoint, and every path a
    # bundle carries must verify; a bundle carrying one never gets the
    # full-chain verdict. Version 1 never gets the route.
    prev, gapped = b"", []
    for e in events:
        got_prev = e["prev_hash"] if e["prev_hash"] is not None else b""
        if got_prev != prev:
            if not (v2 and "tenant_path" in e):
                return False, (f"RED [chain]: event seq {e['seq']!r} — "
                               "prev_hash is not the prior row's row_hash "
                               "(genesis-rooted linkage broken)")
            gapped.append(e)
        if hashlib.sha256(got_prev + e["canonical_bytes"]).digest() != e["row_hash"]:
            return False, (f"RED [chain]: event seq {e['seq']!r} — row_hash "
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
                    root, cp["seq_from"], cp["seq_to"]), ca_paths, log):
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
        if isinstance(m.get("card_id"), str) and isinstance(
                m.get("event_id"), str):
            leaves_by_card.setdefault(m["card_id"], {})[m["event_id"]] = \
                m["leaf_hash"]
    cards = {}
    for e in events:
        if e["card_id"] is not None:
            if not isinstance(e["card_id"], str):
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
            if not isinstance(eid, str) or stored.get(eid) != lf:
                # and the field is named when it is the cause (door 4624's A6)
                why = "" if isinstance(eid, str) else (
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
            if verify_token(openssl, cp["_token"], digest, ca_paths, log):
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
            and type(first) is int):
        roots = {}
        for name, cp, _ in sorted(
                (o for o in checkpoints
                 if not o[2] and o[1]["seq_from"] == first),
                key=lambda o: (-o[1]["seq_to"], o[0])):
            to = cp["seq_to"]
            if tenant_to is not None and to < tenant_to:
                break
            if to not in roots:
                inside = [e["row_hash"] for e in events
                          if type(e["seq"]) is int and e["seq"] <= to]
                roots[to] = tenant_root(inside) if inside else None
            if roots[to] is None or roots[to] != cp["root_hash"]:
                continue  # not a tenant checkpoint over this bundle's chain
            if verify_token(openssl, cp["_token"],
                            checkpoint_digest(roots[to], first, to),
                            ca_paths, log):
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
    if args.head:
        try:
            seq_s, rh_hex = args.head.split(":", 1)
            expected_head = {"seq": int(seq_s), "row_hash": bytes.fromhex(rh_hex)}
        except ValueError:
            print("UNUSABLE: --head must be SEQ:ROWHASH_HEX")
            return 2
    openssl = args.openssl or shutil.which("openssl")
    if not openssl:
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
    for ca in args.ca:
        if not Path(ca).is_file():
            print(f"UNUSABLE: CA bundle not found: {ca}")
            return 2
    log = print if args.explain else (lambda *a, **k: None)
    ok, line = verify_export(args.bundle, args.ca, openssl, log, expected_head)
    print(line)
    if ok is None:
        return 2
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
