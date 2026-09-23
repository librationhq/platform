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
import binascii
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


def _check_card_leaves(cur, *, tenant_id, card_id, expected, seq_to):
    """Return missing leaves; refuse immutable conflicts in the observed prefix."""
    cur.execute(
        "SELECT m.card_id,m.event_id,m.leaf_hash FROM spine.card_merkle m "
        "LEFT JOIN spine.events e ON e.tenant_id=m.tenant_id AND e.event_id=m.event_id "
        "WHERE m.tenant_id=%s AND (m.card_id=%s OR m.event_id=ANY(%s::uuid[])) "
        "AND (e.seq IS NULL OR e.seq<=%s)",
        (tenant_id, card_id, list(expected), seq_to))
    seen = set()
    for stored_card, event_id, stored_leaf in cur.fetchall():
        if str(stored_card) != card_id or expected.get(event_id) != bytes(stored_leaf):
            raise ValueError("immutable card Merkle leaf conflicts with the observed events")
        seen.add(event_id)
    return set(expected) - seen


def checkpoint_card(conn, *, tenant_id: str, card_id: str, sign,
                    trusted_ca_pem: bytes | None = None) -> str | None:
    """Anchor the observed card root/range, with additive verified recovery.

    Explicit CA enables validation of existing/new receipts. A valid receipt
    suppresses signing; missing leaves can be filled without a new timestamp.
    None is returned when no checkpoint was inserted. Invalid old receipts are
    retained: a valid replacement proves its later anchor, not earlier issuance.

    No CA preserves historical additive signing, without claiming validation or
    recovery. Production rights proof requires explicitly configured trust.
    Immutable leaf conflicts always refuse, including conflicts racing insertion.
    Signing precedes the write transaction; concurrency may produce duplicate
    timestamps, but does not change the immutable prefix each receipt commits.
    """
    if trusted_ca_pem is not None and (
            not isinstance(trusted_ca_pem, bytes) or not trusted_ca_pem):
        raise ValueError("card anchoring requires nonempty trusted CA bytes")
    if not callable(sign):
        raise ValueError("card anchoring requires an explicit signer")
    tenant_id, card_id = str(UUID(tenant_id)), str(UUID(card_id))
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT event_id,seq,row_hash FROM spine.events "
                    "WHERE tenant_id=%s AND card_id=%s ORDER BY seq", (tenant_id, card_id))
        rows = cur.fetchall()
        if not rows:
            raise ValueError("card has no folded events to checkpoint")
        leaves = [leaf_hash(bytes(row_hash)) for _eid, _seq, row_hash in rows]
        expected = {event_id: leaf for (event_id, _seq, _rh), leaf in zip(rows, leaves)}
        root = merkle_root(leaves)
        seq_from, seq_to = rows[0][1], rows[-1][1]
        missing = _check_card_leaves(cur, tenant_id=tenant_id, card_id=card_id,
                                     expected=expected, seq_to=seq_to)
        cur.execute("SELECT tsa1_ref FROM spine.checkpoints WHERE tenant_id=%s "
                    "AND root_hash=%s AND seq_from=%s AND seq_to=%s "
                    "ORDER BY issued_at DESC,checkpoint_id DESC",
                    (tenant_id, root, seq_from, seq_to))
        receipts = cur.fetchall()
    digest = checkpoint_digest(root, seq_from, seq_to)
    token_b64 = None
    if trusted_ca_pem is None:
        token_b64 = base64.b64encode(sign(make_query(digest))).decode("ascii")
    else:
        with tempfile.TemporaryDirectory() as directory:
            ca_path = os.path.join(directory, "trusted-ca.pem")
            with open(ca_path, "wb") as ca_file:
                ca_file.write(trusted_ca_pem)
            valid = False
            for (receipt,) in receipts:
                if not isinstance(receipt, str) or not receipt:
                    continue
                try:
                    token = base64.b64decode(receipt, validate=True)
                except (ValueError, binascii.Error):
                    continue
                if verify_token(token, digest, ca_path):
                    valid = True
                    break
            if valid and not missing:
                return None
            if not valid:
                token = sign(make_query(digest))
                if (not isinstance(token, bytes) or not token
                        or not verify_token(token, digest, ca_path)):
                    raise ValueError("card timestamp does not verify against the explicit CA")
                token_b64 = base64.b64encode(token).decode("ascii")
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        for event_id, leaf in expected.items():
            cur.execute("INSERT INTO spine.card_merkle (tenant_id,card_id,event_id,leaf_hash) "
                        "VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                        (tenant_id, card_id, event_id, leaf))
        # ON CONFLICT is not evidence of equality. Inspect actual committed
        # winners before inserting a checkpoint or claiming leaf repair.
        if _check_card_leaves(cur, tenant_id=tenant_id, card_id=card_id,
                              expected=expected, seq_to=seq_to):
            raise ValueError("card Merkle leaves remain incomplete")
        if token_b64 is None:
            return None
        cur.execute("INSERT INTO spine.checkpoints (tenant_id,seq_from,seq_to,root_hash,tsa1_ref) "
                    "VALUES (%s,%s,%s,%s,%s) RETURNING checkpoint_id",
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


def checkpoint_tenant(conn, *, tenant_id: str, sign,
                      trusted_ca_pem: bytes) -> str | None:
    """Append a verified timestamp only when this observed head needs one.

    None means no new checkpoint: the tenant is empty, or an existing exact-head
    receipt verifies against the caller's explicit CA. An invalid historical
    receipt is preserved and does not suppress repair. This is sequential retry
    control, not exactly-once TSA egress across concurrent workers or crashes.
    The verifier still independently checks every exported chain and card proof.
    """
    if not isinstance(trusted_ca_pem, bytes) or not trusted_ca_pem:
        raise ValueError("tenant anchoring requires explicit trusted CA bytes")
    if not callable(sign):
        raise ValueError("tenant anchoring requires an explicit signer")
    tenant_id = str(UUID(tenant_id))
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        # One statement observes both the sequencer and actual final event.
        # A missing/rewound sequencer must not look like an empty tenant.
        cur.execute(
            "SELECT s.head_seq,s.head_hash,e.seq,e.row_hash "
            "FROM spine.tenants t LEFT JOIN spine.chain_state s "
            "ON s.tenant_id=t.tenant_id LEFT JOIN LATERAL "
            "(SELECT seq,row_hash FROM spine.events WHERE tenant_id=t.tenant_id "
            "ORDER BY seq DESC LIMIT 1) e ON true WHERE t.tenant_id=%s",
            (tenant_id,))
        row = cur.fetchone()
        if row is None:
            raise ValueError("tenant does not exist")
        seq, head_hash, event_seq, event_hash = row
        if event_seq is None and seq in (None, 0) and head_hash is None:
            return None
        if (event_seq is None or seq != event_seq or head_hash is None
                or bytes(head_hash) != bytes(event_hash)):
            raise ValueError("tenant has no consistent folded head to checkpoint")
        head_hash = bytes(head_hash)
        digest = tenant_checkpoint_digest(tenant_id, seq, head_hash)
        cur.execute(
            "SELECT tsa1_ref FROM spine.tenant_checkpoints "
            "WHERE tenant_id=%s AND version=1 AND head_seq=%s AND head_hash=%s "
            "ORDER BY issued_at DESC,checkpoint_id DESC",
            (tenant_id, seq, head_hash))
        receipts = cur.fetchall()
    # Keep one immutable snapshot of the caller's trust for this attempt.
    # Never take trust from a receipt or discover a production CA implicitly.
    with tempfile.TemporaryDirectory() as directory:
        ca_path = os.path.join(directory, "trusted-ca.pem")
        with open(ca_path, "wb") as ca_file:
            ca_file.write(trusted_ca_pem)
        for (receipt,) in receipts:
            try:
                token = base64.b64decode(receipt, validate=True)
            except (ValueError, binascii.Error):
                continue
            # Operational verification failures (e.g. a missing executable or
            # timeout) propagate; they must not trigger another signing request.
            if verify_token(token, digest, ca_path):
                return None
        token = sign(make_query(digest))
        if not isinstance(token, bytes) or not token or not verify_token(token, digest, ca_path):
            raise ValueError("tenant timestamp does not verify against the explicit CA")
    token_b64 = base64.b64encode(token).decode("ascii")
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "INSERT INTO spine.tenant_checkpoints "
            "(tenant_id,version,head_seq,head_hash,tsa1_ref) "
            "VALUES (%s,1,%s,%s,%s) RETURNING checkpoint_id",
            (tenant_id, seq, head_hash, token_b64))
        return str(cur.fetchone()[0])
