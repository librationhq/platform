#!/usr/bin/env python3
"""verify_libration_export.py — the third party's own check of a Libration
sealed export. (D-128 ruling 3: without this, "provable" means "provable
by us" — not the covenant's sentence.)

STANDALONE ON PURPOSE: python3 stdlib + the openssl CLI, nothing else. No
Libration code is imported; every rule is restated here so a skeptic
audits ~300 lines and the openssl they already trust. The five layers, in
the order a forger would have to beat them:

  1. CANONICAL  — each event's canonical_bytes reflect its own columns
                  (json, sorted keys, tight separators, ascii).
  2. CHAIN      — row_hash = sha256(prev_row_hash ‖ canonical_bytes),
                  linked, genesis-rooted (first prev is empty).
  3. MERKLE     — per card: leaf = sha256(0x00 ‖ row_hash); node =
                  sha256(0x01 ‖ left ‖ right); split at the largest
                  power of two < n; the root must equal a checkpoint's.
  4. TIMESTAMP  — the checkpoint's RFC-3161 token verifies over that
                  root against the CA bundle YOU supply (never one the
                  export carries). Two paths: openssl's native
                  `ts -verify`; and, ONLY on its known ESS-certificate-id
                  interop failure ("ess cert id not found" — measured on
                  Sectigo tokens 2026-08-26), a composed proof:
                  `cms -verify -purpose timestampsign` (signature+chain)
                  plus the root digest's presence, byte for byte, in the
                  token's rendered messageImprint (for sha256 tokens the
                  imprint IS exactly those 32 bytes).
  5. COVERAGE   — every event lies under a verified card; at least one
                  card verified. Nothing rides unanchored.

Verdict: ONE line on stdout. Exit 0 = GREEN, 1 = RED, 2 = unusable input.

Usage:
    python3 verify_libration_export.py EXPORT.json --ca CA_BUNDLE.pem
Options:
    --ca PATH      trusted CA bundle (repeatable; each token may verify
                   against any one of them). REQUIRED — pin your own.
    --openssl PATH openssl binary (default: found on PATH).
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
from pathlib import Path

TIMEOUT = 30


def b64(s):
    if s is None:
        return None
    return base64.b64decode(s, validate=True)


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


def verify_token(openssl, token_resp_der, root_hash, ca_paths, log):
    """True iff the RFC-3161 response verifies over root_hash against ANY
    of the supplied CA bundles, by either documented path."""
    digest_hex = root_hash.hex()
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
            r3 = subprocess.run(
                [openssl, "cms", "-verify", "-inform", "DER", "-in",
                 str(token), "-CAfile", str(ca), "-purpose",
                 "timestampsign", "-out", "/dev/null" if sys.platform != "win32" else "NUL"],
                capture_output=True, text=True, timeout=TIMEOUT)
            if r3.returncode != 0:
                log(f"    token: cms-verify failed vs {ca}")
                continue
            r4 = subprocess.run(
                [openssl, "ts", "-reply", "-in", str(tp), "-text"],
                capture_output=True, text=True, timeout=TIMEOUT)
            # the imprint dump lines only: indent + 4 hex digits + " - ".
            hexdump = "".join(
                ln[11:59].replace(" ", "").replace("-", "")
                for ln in r4.stdout.splitlines()
                if re.match(r"\s*[0-9a-fA-F]{4} - ", ln))
            if digest_hex.lower() in hexdump.lower():
                log(f"    token: cms-verify + imprint-bytes OK "
                    f"(the ESS wrinkle path; CA {ca})")
                return True
            log("    token: cms chain OK but messageImprint != root digest")
    return False


def verify_export(path, ca_paths, openssl, log):
    """Returns (ok: bool, one_line: str)."""
    try:
        export = json.loads(Path(path).read_text(encoding="utf-8"))
        events = sorted(export["events"], key=lambda e: e["seq"])
        for e in events:
            e["canonical_bytes"] = b64(e["canonical_bytes"])
            e["prev_hash"] = b64(e["prev_hash"])
            e["row_hash"] = b64(e["row_hash"])
        merkle = export["card_merkle"]
        for m in merkle:
            m["leaf_hash"] = b64(m["leaf_hash"])
        checkpoints = export["checkpoints"]
        for c in checkpoints:
            c["root_hash"] = b64(c["root_hash"])
            # a checkpoint with no decodable token is an unusable
            # bundle, not a crash (the door's F-1: the promise is ONE
            # verdict line, and a hostile bundle must not stack-trace)
            c["_token"] = b64(c["tsa1_ref"])
            if c["_token"] is None:
                raise ValueError("a checkpoint carries no RFC-3161 token")
    except (KeyError, ValueError, binascii.Error, OSError) as e:
        return None, f"UNUSABLE: the bundle cannot be read ({type(e).__name__}: {e})"

    if not events:
        return False, "RED [chain]: the export carries no events"

    # 1 · CANONICAL
    for e in events:
        envelope = {"tenant_id": e["tenant_id"], "seq": e["seq"],
                    "card_id": e["card_id"], "literal": e["literal"],
                    "actor": {"type": e["actor_type"], "ref": e["actor_ref"]},
                    "payload": e["payload"]}
        if canonical(envelope) != e["canonical_bytes"]:
            return False, (f"RED [canonical]: event seq {e['seq']} — the "
                           "canonical bytes do not reflect the event's own columns")
    log(f"  canonical: {len(events)} events reflect their columns")

    # 2 · CHAIN
    prev = b""
    for e in events:
        got_prev = e["prev_hash"] if e["prev_hash"] is not None else b""
        if got_prev != prev:
            return False, (f"RED [chain]: event seq {e['seq']} — prev_hash "
                           "is not the prior row's row_hash (genesis-rooted "
                           "linkage broken)")
        if hashlib.sha256(prev + e["canonical_bytes"]).digest() != e["row_hash"]:
            return False, (f"RED [chain]: event seq {e['seq']} — row_hash "
                           "is not sha256(prev ‖ canonical)")
        prev = e["row_hash"]
    log("  chain: linked and genesis-rooted")

    # 3+4 · MERKLE + TIMESTAMP, per card
    by_root = {c["root_hash"]: c for c in checkpoints}
    leaves_by_card = {}
    for m in merkle:
        leaves_by_card.setdefault(m["card_id"], {})[m["event_id"]] = m["leaf_hash"]
    cards = {}
    for e in events:
        if e["card_id"] is not None:
            cards.setdefault(e["card_id"], []).append(e)

    verified = set()
    for card_id, card_events in cards.items():
        card_events.sort(key=lambda e: e["seq"])
        recomputed = [leaf(e["row_hash"]) for e in card_events]
        stored = leaves_by_card.get(card_id, {})
        for e, lf in zip(card_events, recomputed):
            if stored.get(e["event_id"]) != lf:
                return False, (f"RED [merkle]: card {card_id} — a stored "
                               "leaf does not equal sha256(0x00 ‖ row_hash)")
        root = merkle_root(recomputed)
        cp = by_root.get(root)
        if cp is None:
            return False, (f"RED [merkle]: card {card_id} — no checkpoint "
                           "carries this card's recomputed Merkle root")
        if not verify_token(openssl, cp["_token"],
                            root, ca_paths, log):
            return False, (f"RED [timestamp]: card {card_id} — the RFC-3161 "
                           "token does not verify over the root against "
                           "your CA bundle(s), by either path")
        verified.add(card_id)
    log(f"  merkle+timestamp: {len(verified)} card(s) anchored")

    # 5 · COVERAGE
    if not verified:
        return False, "RED [coverage]: no checkpoint verified — this proves nothing"
    for e in events:
        if e["card_id"] not in verified:
            return False, (f"RED [coverage]: event seq {e['seq']} rides "
                           "under no verified checkpoint")
    return True, (f"GREEN: {len(verified)} anchored card(s); all "
                  f"{len(events)} events covered and verified against "
                  f"your CA bundle(s)")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("bundle", help="the export JSON file")
    ap.add_argument("--ca", action="append", required=True,
                    help="trusted CA bundle PEM (repeatable); pin your own")
    ap.add_argument("--openssl", default=None)
    ap.add_argument("--explain", action="store_true")
    args = ap.parse_args()
    openssl = args.openssl or shutil.which("openssl")
    if not openssl:
        print("UNUSABLE: no openssl binary found (pass --openssl)")
        return 2
    for ca in args.ca:
        if not Path(ca).is_file():
            print(f"UNUSABLE: CA bundle not found: {ca}")
            return 2
    log = print if args.explain else (lambda *a, **k: None)
    ok, line = verify_export(args.bundle, args.ca, openssl, log)
    print(line)
    if ok is None:
        return 2
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
