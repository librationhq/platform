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
import hashlib
import os
import subprocess
import tempfile
from uuid import UUID

from packages.spine.store.merkle import leaf_hash, merkle_root
from packages.spine.tenancy import assert_session_tenant

#: openssl calls are local and fast; a bound keeps a wedged binary from
#: hanging a worker forever.
_TIMEOUT = 30


def checkpoint_digest(root_hash: bytes, seq_from: int, seq_to: int) -> bytes:
    """The 32 bytes the TSA actually signs — the Merkle `root_hash` bound
    to the seq RANGE the checkpoint covers (D-141, the head commitment).

    Signing the bare root left the range unsigned, so a fabricated bundle
    could relabel `seq_from`/`seq_to` freely — and, worse, a whole
    trailing card could be dropped and the remainder still verified as a
    complete record (the reckoning's BLOCKER: genesis-rooting binds the
    chain's PREFIX, nothing bound its head). Binding the range here makes
    an up-claim on the head UNFORGEABLE — a verifier recomputes this
    digest from the exported `seq_from`/`seq_to` and the token refuses any
    other range — and makes the latest checkpoint a self-authenticating
    head receipt a skeptic can pin out of band, exactly as they pin the
    CA. `seq` is a positive 64-bit serial; 8 big-endian bytes hold it."""
    return hashlib.sha256(
        root_hash + seq_from.to_bytes(8, "big") + seq_to.to_bytes(8, "big")
    ).digest()


def make_query(digest: bytes) -> bytes:
    """Form the RFC-3161 timestamp REQUEST over `digest` — the 32 bytes to
    be signed, which since D-141 is the checkpoint digest (root bound to its
    seq range), not the bare root. `-cert` asks the TSA to embed its signing
    cert, so the token is self-contained: a verifier needs only the token
    and the CA."""
    digest_hex = digest.hex()
    with tempfile.TemporaryDirectory() as d:
        qpath = os.path.join(d, "req.tsq")
        subprocess.run(
            ["openssl", "ts", "-query", "-digest", digest_hex, "-sha256",
             "-cert", "-out", qpath],
            check=True, capture_output=True, timeout=_TIMEOUT)
        with open(qpath, "rb") as f:
            return f.read()


def verify_token(token_der: bytes, digest: bytes, ca_path: str) -> bool:
    """True iff `token_der` is a valid RFC-3161 token over `digest` (the
    checkpoint digest since D-141) that chains to the CA at `ca_path` —
    exactly what a standalone verifier runs. A tampered digest, or a token
    from a TSA outside this CA, returns False."""
    digest_hex = digest.hex()
    with tempfile.TemporaryDirectory() as d:
        tpath = os.path.join(d, "resp.tsr")
        with open(tpath, "wb") as f:
            f.write(token_der)
        r = subprocess.run(
            ["openssl", "ts", "-verify", "-digest", digest_hex, "-in", tpath,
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
    seq_from, seq_to = rows[0][1], rows[-1][1]
    # Sign the root BOUND TO ITS SEQ RANGE (D-141), not the bare root, so
    # the head the checkpoint claims cannot be forged. Sign OUTSIDE the
    # transaction — openssl is slow and the digest is already fixed;
    # holding a lock across a subprocess would gain nothing.
    digest = checkpoint_digest(root, seq_from, seq_to)
    token_b64 = base64.b64encode(sign(make_query(digest))).decode("ascii")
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
            (tenant_id, seq_from, seq_to, root, token_b64))
        return str(cur.fetchone()[0])


def tenant_checkpoint_digest(tenant_id: str, head_seq: int, head_hash: bytes) -> bytes:
    """Versioned tenant-head commitment, distinct from every card digest."""
    tenant = UUID(tenant_id)
    if (str(tenant) != tenant_id or type(head_seq) is not int
            or not 1 <= head_seq <= 2**63 - 1
            or not isinstance(head_hash, bytes) or len(head_hash) != 32):
        raise ValueError("invalid tenant checkpoint")
    return hashlib.sha256(b"libration:tenant-chain-head:v1\0" + tenant.bytes
                          + head_seq.to_bytes(8, "big") + head_hash).digest()


def checkpoint_tenant(conn, *, tenant_id: str, sign) -> str:
    """Timestamp one observed tenant head; later appends need a new checkpoint.

    This extends coverage to card-less events. It does not replace card Merkle
    checkpoints, select a production TSA, or establish external witness custody.
    Sign outside the write transaction, as in checkpoint_card; the immutable
    event identifies the precise prefix, regardless of later appends.
    """
    tenant_id = str(UUID(tenant_id))
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT s.head_seq,s.head_hash FROM spine.chain_state s "
            "JOIN spine.events e ON e.tenant_id=s.tenant_id AND e.seq=s.head_seq "
            "AND e.row_hash=s.head_hash WHERE s.tenant_id=%s", (tenant_id,))
        row = cur.fetchone()
    if row is None:
        raise ValueError("tenant has no consistent folded head to checkpoint")
    head_seq, head_hash = row[0], bytes(row[1])
    digest = tenant_checkpoint_digest(tenant_id, head_seq, head_hash)
    token = base64.b64encode(sign(make_query(digest))).decode("ascii")
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "INSERT INTO spine.tenant_checkpoints "
            "(tenant_id,version,head_seq,head_hash,tsa1_ref) "
            "VALUES (%s,1,%s,%s,%s) RETURNING checkpoint_id",
            (tenant_id, head_seq, head_hash, token))
        return str(cur.fetchone()[0])
