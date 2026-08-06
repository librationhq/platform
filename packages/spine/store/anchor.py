"""The RFC-3161 anchor (arc step 3) — a REAL trusted timestamp over a
card's Merkle root, written WITH the checkpoint in one immutable record.
This is the crown jewel's teeth: a skeptic verifies the token against the
TSA's CA with NO access to our systems (`openssl ts -verify`), and a
tampered root fails.

**BORN ANCHORED, because the store is immutable at rest.**
`spine.checkpoints` (0006) and `spine.card_merkle` (0007) are INSERT-only
(ENABLE ALWAYS) — there is no "anchor it later", so the token is written
WITH the checkpoint, never UPDATEd in. That is why `checkpoint_card`
takes the TSA `sign` up front.

**REAL, not simulated (the founder's ruling).** The stored value is a
signed ASN.1 RFC-3161 `TimeStampToken` from `openssl ts` — not a datetime
we wrote down. In tests and a local-TSA deployment the signer is a LOCAL
test-TSA (`openssl ts -reply`, a CA we control). **PRODUCTION injects a
signer that sends the query to a TRUSTED THIRD-PARTY / institutional TSA
over RFC-3161-HTTP** — the query and token are identical in shape; only
WHO signs changes, and which TSA is trusted is a FOUNDER/config choice,
named here and never invented.

**NO SHELL.** Every `openssl` call is an argument LIST to
`subprocess.run` (never a shell string, so a digest can never be an
injection), with a timeout, and its scratch files live in a
`TemporaryDirectory` that is always removed.
"""
from __future__ import annotations

import base64
import os
import subprocess
import tempfile

from packages.spine.store.merkle import leaf_hash, merkle_root
from packages.spine.tenancy import assert_session_tenant

#: openssl calls are local and fast; a bound keeps a wedged binary from
#: hanging a worker forever.
_TIMEOUT = 30


def make_query(root_hash: bytes) -> bytes:
    """Form the RFC-3161 timestamp REQUEST over `root_hash`. `-cert` asks
    the TSA to embed its signing cert, so the token is self-contained: a
    verifier needs only the token and the CA."""
    root_hex = root_hash.hex()
    with tempfile.TemporaryDirectory() as d:
        qpath = os.path.join(d, "req.tsq")
        subprocess.run(
            ["openssl", "ts", "-query", "-digest", root_hex, "-sha256",
             "-cert", "-out", qpath],
            check=True, capture_output=True, timeout=_TIMEOUT)
        with open(qpath, "rb") as f:
            return f.read()


def verify_token(token_der: bytes, root_hash: bytes, ca_path: str) -> bool:
    """True iff `token_der` is a valid RFC-3161 token over `root_hash`
    that chains to the CA at `ca_path` — exactly what a standalone
    verifier runs. A tampered root, or a token from a TSA outside this CA,
    returns False."""
    root_hex = root_hash.hex()
    with tempfile.TemporaryDirectory() as d:
        tpath = os.path.join(d, "resp.tsr")
        with open(tpath, "wb") as f:
            f.write(token_der)
        r = subprocess.run(
            ["openssl", "ts", "-verify", "-digest", root_hex, "-in", tpath,
             "-CAfile", ca_path],
            capture_output=True, timeout=_TIMEOUT)
    return r.returncode == 0 and b"Verification: OK" in (r.stdout + r.stderr)


def local_tsa_signer(tsa_dir: str):
    """A signer backed by a LOCAL test-TSA — `openssl ts -reply` with the
    CA/cert/key/config in `tsa_dir`. Returns `sign(query_der) ->
    token_der`. For tests and a local-TSA deployment; **PRODUCTION**
    passes a signer that POSTs the query to a trusted third-party TSA
    (RFC-3161 over HTTP) instead, so this repo never hard-codes which
    authority is trusted."""
    cnf = os.path.join(tsa_dir, "tsa.cnf")

    def sign(query_der: bytes) -> bytes:
        with tempfile.TemporaryDirectory() as d:
            qpath = os.path.join(d, "req.tsq")
            rpath = os.path.join(d, "resp.tsr")
            with open(qpath, "wb") as f:
                f.write(query_der)
            # cwd=tsa_dir: tsa.cnf names its serial/cert/key by relative
            # path — the TSA's own working directory.
            subprocess.run(
                ["openssl", "ts", "-reply", "-config", cnf, "-section",
                 "tsa", "-queryfile", qpath, "-out", rpath],
                check=True, capture_output=True, timeout=_TIMEOUT, cwd=tsa_dir)
            with open(rpath, "rb") as f:
                return f.read()
    return sign


def checkpoint_card(conn, *, tenant_id: str, card_id: str, sign) -> str:
    """Checkpoint AND anchor a card in one immutable record: compute the
    per-card Merkle root over its folded events, have `sign` (a TSA)
    produce a REAL RFC-3161 token over that root, and INSERT the leaves +
    a checkpoint carrying BOTH the root and the token. Returns the
    checkpoint_id.

    `sign` is INJECTED so this code never hard-codes which TSA is trusted
    — a founder/config choice. §5.7: the leaves and the checkpoint commit
    in ONE transaction. The events are immutable (`spine.events` is
    INSERT-only), so reading them and signing BEFORE the write cannot
    race — the token always covers exactly the root that lands in the row.

    **RE-RUNNABLE, additive.** Leaves are `ON CONFLICT DO NOTHING` (a
    card's event → one leaf, forever); each call writes a NEW checkpoint
    (a longitudinal record), because the store is INSERT-only and a fresh
    anchor is a new proof, never an edit of the old one.
    """
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT event_id, seq, row_hash FROM spine.events "
                    "WHERE tenant_id = %s AND card_id = %s ORDER BY seq",
                    (tenant_id, card_id))
        rows = cur.fetchall()
    if not rows:
        raise ValueError(
            f"card {card_id!r} has no folded events to checkpoint — a "
            "Merkle over nothing proves nothing (fold the chain first)")
    # Leaves in event seq order, so the tree shape is the card's history.
    leaves = [leaf_hash(bytes(row_hash)) for _eid, _seq, row_hash in rows]
    root = merkle_root(leaves)
    # Sign OUTSIDE the transaction — openssl is slow and the root is
    # already fixed; holding a lock across a subprocess would gain nothing.
    token_b64 = base64.b64encode(sign(make_query(root))).decode("ascii")
    with conn.transaction(), conn.cursor() as cur:
        for (event_id, _seq, _rh), leaf in zip(rows, leaves):
            cur.execute(
                "INSERT INTO spine.card_merkle (tenant_id, card_id, event_id, "
                "leaf_hash) VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                (tenant_id, card_id, event_id, leaf))
        cur.execute(
            "INSERT INTO spine.checkpoints (tenant_id, seq_from, seq_to, "
            "root_hash, tsa1_ref) VALUES (%s,%s,%s,%s,%s) "
            "RETURNING checkpoint_id",
            (tenant_id, rows[0][1], rows[-1][1], root, token_b64))
        return str(cur.fetchone()[0])
