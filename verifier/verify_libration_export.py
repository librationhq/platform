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
                  linked, genesis-rooted (first prev is empty).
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
  5. COVERAGE   — every event lies under a verified card; at least one
                  card verified. Nothing rides unanchored. (AMENDED
                  2026-10-01, TH-1: an event with no card lies under a
                  verified CHAIN checkpoint when it is at or below its
                  head; the floor is one card OR one chain checkpoint
                  verified. A card's events still rest on the card alone.)
  6. HEAD       — genesis-rooting (layer 2) binds the chain's START, not
                  its END: a whole TRAILING card can be deleted and the
                  remainder still reads as the complete record. Pass
                  `--head SEQ:ROWHASH_HEX` (the tenant's true head, pinned
                  OUT OF BAND as the CA is) and the tool refuses any bundle
                  that does not reach it. Without it the verdict passes but
                  says HEAD NOT PINNED — never claiming a completeness a
                  self-contained bundle cannot prove.

NOT A LAYER, AND SAID SO RATHER THAN LEFT TO BE DISCOVERED: `payload` is
OPAQUE here. Layer 1 BINDS it — change one byte inside it and CANONICAL
fails — and nothing in this file INTERPRETS it; `payload` appears in this
file's code exactly once, inside the envelope layer 1 re-serializes. That
matters for one Libration word in particular: `claim.reratified` (a named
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
Exit 0 = GREEN, 1 = RED, 2 = unusable input. — WIDENED 2026-10-01 (TH-1,
door 4760's A12): and the chain checkpoints' lines, below — `malformed:
chain checkpoint …` after the card rows' `malformed:` lines, then the one
`anchored: chain …` and an `unverified: chain checkpoint …` per chain row
above it that did not verify, after the cards' lines.

THE CHAIN CHECKPOINTS (TH-1, 2026-10-01). A bundle may carry
`chain_checkpoints[]`: stamps over the campus chain's head, each `{version:
1, tenant_id, seq_to, head_hash, tsa1_ref, checkpoint_id}`, its token over
chain_digest() — sha256 of a 24-byte tag, the campus's 16 bytes, seq_to's
8 and head_hash's 32: an 80-byte preimage, where a card checkpoint's is 48
and begins with a root, so neither token passes for the other. A row
MATCHES the chain only if the bundle carries exactly seqs 1..seq_to (the
length asked first, so a huge seq_to builds nothing), each the row's
campus, and the event at seq_to carries the row's head; else `[chain]`. A
matching row's token must verify over that digest against YOUR CA bundle,
by verify_token's two paths; else `[timestamp]`. From the highest head
down, the first row that verifies covers events 1..seq_to and the walk
stops; each row above it is `unverified: chain checkpoint K [layer]`, and
rows below it are not examined. It is printed `anchored: chain seq 1..H of
campus T at GENTIME (chain checkpoint K)`: the campus is the bundle's own
claim unless --head is pinned, and a genTime proves the bytes existed then,
not who made them. A row that cannot be read is `malformed: chain
checkpoint row #I (checkpoint K) [field] defect` and covers nothing; only a
`chain_checkpoints` that is not an array makes the bundle UNUSABLE. A card
still fails first, and no chain row answers for a card. Relative to its
base (`main` carrying the held per-card verifier fix, whose own landing
re-binds the two bound digests it moves), this change moves one of the
fourteen digests `tools/stranger_sources.json` binds: this file's.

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
    """Whether `value` nests more than MAX_DEPTH arrays and objects — one
    walk over a list of what is left to visit, never a recursion, which is
    what such a value breaks."""
    todo = [(value, 1)]
    while todo:
        v, depth = todo.pop()
        if isinstance(v, (dict, list)):
            if depth > MAX_DEPTH:
                return True
            todo.extend((c, depth + 1)
                        for c in (v.values() if isinstance(v, dict) else v))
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


def chain_row_defect(c):
    """Why a CHAIN checkpoint row cannot be read — "[field] defect" — or
    None (TH-1). The in-tree verifier's `_chain_defect` asks the same
    questions, in the same order, in the same words. Strict, as a format
    with no legacy can be: `version` is the integer 1, `tenant_id` a UUID's
    text, `seq_to` an integer (never a bool) in [1, 2^63), `head_hash` 32
    bytes of base64. The id is asked LAST, and is never printed unless
    printable."""
    if not isinstance(c, dict):
        return "[row] not a JSON object"
    for k in ("version", "tenant_id", "seq_to", "head_hash", "tsa1_ref"):
        v = c.get(k)
        if v is None:
            return f"[{k}] {'null' if k in c else 'missing'}"
        if k == "version" and (type(v) is not int or v != 1):
            return "[version] not 1"
        if k == "tenant_id" and not (isinstance(v, str) and UUID.fullmatch(v)):
            return "[tenant_id] not a UUID"
        if k == "seq_to" and type(v) is not int:
            return "[seq_to] not an integer"
        if k == "seq_to" and not 1 <= v < 2**63:
            return "[seq_to] out of range"
        if k in ("head_hash", "tsa1_ref"):
            try:
                raw = b64(v)
            except (TypeError, ValueError):  # binascii.Error is a ValueError
                return f"[{k}] not base64"
            if k == "head_hash" and len(raw) != 32:
                return "[head_hash] not 32 bytes"
    if c.get("checkpoint_id") is not None and printable(
            c["checkpoint_id"]) is None:
        return "[checkpoint_id] not printable"
    return None


def canonical(envelope):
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


def checkpoint_digest(root, seq_from, seq_to):
    """The 32 bytes the TSA signed: the Merkle root BOUND to the seq range
    (D-141). Re-derived here so this tool trusts no producer. A bundle that
    relabels the range, or claims a head it does not carry, makes the token
    refuse. MUST match store/anchor.py.checkpoint_digest byte-for-byte."""
    return hashlib.sha256(
        root + int(seq_from).to_bytes(8, "big")
        + int(seq_to).to_bytes(8, "big")).digest()


#: the tag of a stamp over a campus chain's head, v1 (TH-1) — 24 bytes, the
#: NUL included
CHAIN_TAG = b"Libration:chain-head:v1\x00"


def chain_digest(tenant_id, seq_to, head_hash):
    """The 32 bytes the TSA signed for a chain checkpoint (TH-1): the tag,
    the campus as 16 bytes (its UUID text's hex digits), seq_to as 8 bytes
    big-endian, and head_hash. MUST match store/anchor.py.chain_digest
    byte-for-byte."""
    return hashlib.sha256(
        CHAIN_TAG + bytes.fromhex(tenant_id.replace("-", ""))
        + seq_to.to_bytes(8, "big") + head_hash).digest()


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
        # each CHAIN checkpoint row read on its own as well (TH-1): a
        # malformed one is named and covers nothing; only a
        # `chain_checkpoints` that is not an array — null or a number
        # included — makes the bundle UNUSABLE (door 4760's A6)
        rows = export.get("chain_checkpoints", [])
        if not isinstance(rows, list):
            return None, ("UNUSABLE: the bundle cannot be read "
                          "(chain_checkpoints is not an array)")
        chains, chain_malformed = [], []
        for i, c in enumerate(rows):
            defect = chain_row_defect(c)
            k = (printable(c.get("checkpoint_id")) if isinstance(c, dict)
                 else None)
            if defect:
                chain_malformed.append(
                    f"row #{i}" + (f" (checkpoint {shown(k)})" if k else "")
                    + f" {defect}")
                continue
            c["head_hash"] = b64(c["head_hash"])
            c["_token"] = b64(c["tsa1_ref"])
            chains.append((shown(k) if k else f"#{i}", c))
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

    # 2 · CHAIN
    prev = b""
    for e in events:
        got_prev = e["prev_hash"] if e["prev_hash"] is not None else b""
        if got_prev != prev:
            return False, (f"RED [chain]: event seq {e['seq']!r} — prev_hash "
                           "is not the prior row's row_hash (genesis-rooted "
                           "linkage broken)")
        if hashlib.sha256(prev + e["canonical_bytes"]).digest() != e["row_hash"]:
            return False, (f"RED [chain]: event seq {e['seq']!r} — row_hash "
                           "is not sha256(prev ‖ canonical)")
        prev = e["row_hash"]
    log("  chain: linked and genesis-rooted")

    # HEAD (D-141) — the chain proves its prefix, not its head; a pinned
    # head closes the clean-tail-drop gap. `events` is seq-sorted.
    # It compares the LAST event's `seq` and `row_hash` with the pin, and
    # says which of them missed (door 4549's A4: a rewrite once read as a
    # deletion); a seq that is not an integer is never ordered against the
    # pin: unequal to it, it is refused as not an integer; equal to it
    # (`12.0 == 12`, `true == 1`), the row_hash compare decides, and a head
    # whose canonical bytes say `12.0` or `true` never carries the row_hash
    # of one whose bytes say `12` or `1` (door 4628's A12).
    # ponytail: past the pin only the last event is compared, so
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

    # lines: the verdict's lines after its first — the malformed rows first,
    # the card rows' and then the chain rows' (TH-1)
    verified = set()
    lines = ([f"malformed: checkpoint {m}" for m in malformed]
             + [f"malformed: chain checkpoint {m}" for m in chain_malformed])

    def said(first):
        return "\n".join([first, *lines])

    for card_id, card_events in cards.items():
        # the card as a verdict line prints it: bare when it is a UUID's text,
        # else its repr — a line break in it drew lines of its own (door
        # 4607's A4), and a space ran its text into the line (door 4621's A5)
        card = shown(card_id)
        # already in the order `events` was sorted into, as `cards` was
        # filled walking it; a second sort compared seqs the first never
        # compared, and raised outside the read block (door 4628's A8)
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

    # THE CHAIN CHECKPOINTS (TH-1) — after every card, so a card's RED
    # returns first and no chain row answers for a card. From the highest
    # head down (by name within a head, as the card rows are read), the
    # first row that matches the chain and verifies covers events
    # 1..seq_to and the walk stops; each row above it is named. A match is
    # exactly seqs 1..H — the length asked first, so a huge H builds
    # nothing — every one the row's campus, the head's row_hash the row's.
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
        if not verify_token(openssl, c["_token"],
                            chain_digest(c["tenant_id"], h, c["head_hash"]),
                            ca_paths, log):
            chain_failed.append((name, "timestamp"))
            continue
        at = gen_time(openssl, c["_token"])
        when = (at.isoformat().replace("+00:00", "Z") if at
                else "an unreadable genTime")
        lines.append(f"anchored: chain seq 1..{h} of campus "
                     f"{c['tenant_id']} at {when} (chain checkpoint {name})")
        covered_to = h
        break
    lines.extend(f"unverified: chain checkpoint {name} [{layer}]"
                 for name, layer in chain_failed)
    if chains:
        log(f"  chain checkpoints: seq 1..{covered_to} covered" if covered_to
            else "  chain checkpoints: none verified")

    # 5 · COVERAGE — a card's events rest on the card; an event with no card
    # on the chain, at or below the verified head (TH-1) — by index, since a
    # verified head proves events[:covered_to] are exactly seqs 1..covered_to
    if not verified and not covered_to:
        return False, "RED [coverage]: no checkpoint verified — this proves nothing"
    for i, e in enumerate(events):
        if e["card_id"] not in verified and not (
                e["card_id"] is None and i < covered_to):
            return False, said(f"RED [coverage]: event seq {e['seq']!r} rides "
                               "under no verified checkpoint")
    head_note = (" (head pinned and reached)" if expected_head is not None
                 else " (HEAD NOT PINNED — a deleted trailing card is "
                 "undetectable; pass --head SEQ:ROWHASH_HEX to close it)")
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
