"""The RFC-3161 anchor (arc step 3) — a REAL trusted timestamp over a
card's Merkle root, written WITH the checkpoint in one immutable record.
(Since 2026-10-01, TH-1: also over a campus chain's HEAD, in
`spine.chain_checkpoints` — `checkpoint_chain`, so that a record with no
card rides under a verified checkpoint too.)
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
import uuid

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


#: The tag of a stamp over a campus chain's head, v1 (TH-1): 24 bytes, the
#: NUL included. A chain preimage is 80 bytes and begins with it; a card
#: checkpoint's is 48 and begins with a Merkle root, so a token over one
#: never verifies as the other without a SHA-256 collision.
CHAIN_TAG = b"Libration:chain-head:v1\x00"


def chain_digest(tenant_id: str, seq_to: int, head_hash: bytes) -> bytes:
    """The 32 bytes a stamp over a campus chain's head signs (TH-1):
    sha256(CHAIN_TAG ‖ the campus id as 16 bytes ‖ `seq_to` as 8 bytes
    big-endian ‖ `head_hash`, the row_hash of the event at `seq_to`). That
    row_hash chains every earlier canonical envelope, and each envelope
    carries its campus and its seq, so the digest binds the whole chain
    from genesis, the campus and the head. MUST match both verifiers byte
    for byte: they take the campus's 16 bytes as `bytes.fromhex` of its
    UUID text, which equals `uuid.UUID(t).bytes`."""
    return hashlib.sha256(CHAIN_TAG + uuid.UUID(tenant_id).bytes
                          + seq_to.to_bytes(8, "big") + head_hash).digest()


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
    exactly what a standalone verifier runs. A tampered digest, a token
    from a TSA outside this CA, or a stamp under any algorithm but sha256
    (P-2c) returns False; `token_refusal` says which."""
    return token_refusal(token_der, digest, ca_path) is None


def token_refusal(token_der: bytes, digest: bytes,
                  ca_path: str) -> str | None:
    """Why `verify_token` refuses — `ts-verify failed`, or `imprint algorithm
    not sha256` — or None. `-digest` compares the imprint's BYTES, never its
    algorithm (a sha3-256 or sha512-256 stamp over the digest verified), so
    the VERIFIED token's own `Hash Algorithm:` line — the one right before
    its first `Message data:` — must say sha256 (P-2c, door 4501 A1)."""
    digest_hex = digest.hex()
    with tempfile.TemporaryDirectory() as d:
        tpath = os.path.join(d, "resp.tsr")
        with open(tpath, "wb") as f:
            f.write(token_der)
        r = subprocess.run(
            ["openssl", "ts", "-verify", "-digest", digest_hex, "-in", tpath,
             "-CAfile", ca_path],
            capture_output=True, timeout=_TIMEOUT)
        if (r.returncode != 0
                or b"Verification: OK" not in r.stdout + r.stderr):
            return "ts-verify failed"
        text = subprocess.run(
            ["openssl", "ts", "-reply", "-in", tpath, "-token_out", "-text"],
            capture_output=True, text=True, timeout=_TIMEOUT).stdout
    if not text.partition("\nMessage data:\n")[0].endswith(
            "\nHash Algorithm: sha256"):
        return "imprint algorithm not sha256"
    return None


def verify_reply(query_der: bytes, reply_der: bytes, ca_path: str) -> bool:
    """True iff `reply_der` answers THIS query and chains to the CA at
    `ca_path`. `-queryfile` checks the imprint AND the nonce (`verify_token`'s
    `-digest` checks no nonce), so a reply to another asking of the same
    digest returns False. The worker runs it on every token BEFORE one can
    be stored (door 4460 A1)."""
    with tempfile.TemporaryDirectory() as d:
        qpath = os.path.join(d, "req.tsq")
        rpath = os.path.join(d, "resp.tsr")
        for path, der in ((qpath, query_der), (rpath, reply_der)):
            with open(path, "wb") as f:
                f.write(der)
        r = subprocess.run(
            ["openssl", "ts", "-verify", "-queryfile", qpath, "-in", rpath,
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
    # Absolute FIRST: `sign` runs openssl with `cwd=tsa_dir` and names
    # `tsa.cnf` through `tsa_dir`, so a relative spelling is resolved a
    # second time from inside itself and every sign fails (measured, N1).
    tsa_dir = os.path.abspath(tsa_dir)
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


def checkpoint_chain(conn, *, tenant_id: str, sign) -> tuple[str, int]:
    """Stamp a campus chain's head in one immutable row (TH-1): read the
    head, have `sign` produce a REAL RFC-3161 token over `chain_digest`,
    INSERT one `spine.chain_checkpoints` row. Returns (checkpoint_id,
    seq_to).

    **IT SEALS NO EVENT.** A stamp that sealed one would put that event
    above the head it signed, uncovered by construction. **THE HEAD IS
    READ ONCE, BEFORE THE SIGN, AND NEVER AGAIN:** a record sealed while
    the head is being signed lies above this row and waits for the next
    stamp, which `worker.py::_seal` makes. The read is one statement and
    the sign runs outside any transaction, holding no lock, as
    `checkpoint_card`'s does; `sign` must not use `conn`. The INSERT is one
    statement in one transaction, and its two foreign keys take FOR KEY
    SHARE on the campus's tenant row and on the head event's row for that
    statement only — events are never updated, and `_mark_beat`'s FOR NO
    KEY UPDATE on the tenant row does not conflict with it."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT seq, row_hash FROM spine.events "
                    "WHERE tenant_id = %s ORDER BY seq DESC LIMIT 1",
                    (tenant_id,))
        head = cur.fetchone()
    if head is None:
        raise ValueError(
            f"tenant {tenant_id!r} has no folded events — a chain head "
            "over nothing proves nothing")
    seq_to, head_hash = head[0], bytes(head[1])
    token_b64 = base64.b64encode(sign(make_query(
        chain_digest(tenant_id, seq_to, head_hash)))).decode("ascii")
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.chain_checkpoints (tenant_id, seq_to, "
            "head_hash, tsa1_ref) VALUES (%s,%s,%s,%s) "
            "RETURNING checkpoint_id",
            (tenant_id, seq_to, head_hash, token_b64))
        return str(cur.fetchone()[0]), seq_to
