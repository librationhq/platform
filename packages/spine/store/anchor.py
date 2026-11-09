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


#: The TENANT tree's domain bytes (proof-tenant-checkpoint, 2026-10-31). A
#: card's leaves and nodes are 0x00 and 0x01 (RFC 6962, `merkle.py`); the
#: tenant's are 0x02 and 0x03, so a card root is never a tenant root nor
#: the reverse, a one-event tenant included: `sha256(0x02 ‖ h)` equals
#: `sha256(0x00 ‖ h)` only by a sha256 collision.
TENANT_LEAF, TENANT_NODE = b"\x02", b"\x03"


def tenant_root(row_hashes: list[bytes]) -> bytes:
    """The tenant checkpoint's root: RFC 6962's tree shape (split at the
    largest power of two strictly below n) over the tenant chain's
    `row_hash`es IN SEQ ORDER, leaf `sha256(0x02 ‖ row_hash)`, node
    `sha256(0x03 ‖ left ‖ right)`. Leaf i is the i-th event by seq, so a
    gap in seq leaves no empty leaf; each event's seq is bound inside its
    own row_hash (`canonical_bytes` carries it). A tenant-wide tree, not
    the head's row_hash alone, so a later card-scoped export can prove one
    event's place by an inclusion path (export format v2's residual)."""
    if not row_hashes:
        raise ValueError("a tenant root over no events is not a checkpoint")

    def tree(leaves):
        n = len(leaves)
        if n == 1:
            return leaves[0]
        k = 1
        while k * 2 < n:
            k *= 2
        return hashlib.sha256(TENANT_NODE + tree(leaves[:k])
                              + tree(leaves[k:])).digest()
    return tree([hashlib.sha256(TENANT_LEAF + h).digest()
                 for h in row_hashes])


def _signed_rows_still_match(cur, tenant_id: str, rows) -> None:
    """Before a tenant row is signed, the rows ALREADY signed from the
    chain's first seq must still be over the chain the store holds (round
    5, doors 7647 and 7648, B1). `rows` is the chain, `(seq, row_hash,
    card_id)` in seq order. Each such row is a tenant row (its root IS
    `tenant_root` over first..its seq_to) or the first event's card's own
    (its root IS that card's Merkle root over its events up to its
    seq_to). A row that is neither means the chain no longer matches a row
    already signed: nothing is signed, and the `ValueError` names the row
    and its range, for `worker._seal` to carry into the beat's
    `errors["chain"]`. Without it, an event rewritten at rest (the
    insert-only trigger disabled and re-enabled) was signed over by the
    next beat, and the terminal sealed a card over it.

    ponytail: newest `seq_to` first, it stops past the first row that IS
    the tenant root over its range (the rows sharing that seq_to are still
    read). A row the authority signed proves every event up to its seq_to
    unchanged since, and every older row from the first seq is over a
    prefix of that range, so an owed beat recomputes a root two or three
    times, O(n) each like the read above; reading every row instead costs
    O(rows x n), and the stored tenant frontier named below makes either
    O(log n). CEILING, parity with the card route and no further: an actor
    who can rewrite an event at rest (the insert-only trigger disabled)
    and can also delete the earlier rows (`checkpoints_insert_only`
    disabled too) leaves nothing to compare, and the next beat signs; so
    does one who INSERTs an unsigned row over the rewritten chain's root
    with a seq_to past every signed row, since the stop then reaches none
    of them. Both need the rewrite's own trigger power, the second tamper
    that launders a card today (deleting its leaf makes
    `_unanchored_cards` re-sign it). A merged card (no product writer
    today) keeps its events under its own card_id, so its rows still
    match; a merge or a restore (no restore target is built) that left a
    row over events the store no longer holds would read here as a
    rewrite, and refuse."""
    first, first_card = rows[0][0], rows[0][2]
    cur.execute("SELECT checkpoint_id::text, seq_to, root_hash FROM "
                "spine.checkpoints WHERE tenant_id = %s AND seq_from = %s "
                "ORDER BY seq_to DESC", (tenant_id, first))
    proven = None
    for checkpoint_id, seq_to, root in cur.fetchall():
        if proven is not None and seq_to < proven:
            break  # over a prefix of a range proven unchanged
        upto = [(bytes(h), c) for s, h, c in rows if s <= seq_to]
        if bytes(root) == tenant_root([h for h, _c in upto]):
            proven = seq_to
            continue
        own = [leaf_hash(h) for h, c in upto
               if first_card is not None and c == first_card]
        if own and bytes(root) == merkle_root(own):
            continue  # the first card's own row
        raise ValueError(
            f"the chain no longer matches checkpoint {checkpoint_id} over "
            f"seq {first}..{seq_to}, a row already signed, so no tenant "
            "checkpoint is signed over it")


def checkpoint_tenant(conn, *, tenant_id: str, sign) -> str | None:
    """Checkpoint AND anchor the tenant's chain head in one immutable row of
    `spine.checkpoints` WHEN ONE IS OWED: `tenant_root` over every event
    from the chain's first seq to its head, signed through
    `checkpoint_digest` over that range (D-141), so a card-free event is
    covered by chain continuity plus this checkpoint, never by card
    membership, and a version 2 verdict names the newest tenant row it
    verifies as the checkpoint the export is verified as of, when one
    verifies (ARCHITECTURE.md, the forever-compatibility paragraph).
    Returns the new checkpoint_id, or None when nothing is owed.

    **OWED IS READ FROM THE RECORD: THE HEAD HAS MOVED PAST THE NEWEST ONE**
    (the lead's D11, proof-tenant-checkpoint round 2), the chain-level form
    of `worker._unanchored_cards`' rule, anchor what is not yet anchored.
    A tenant checkpoint is owed when the chain is not empty and no row of
    `spine.checkpoints` for the tenant starts at the chain's first seq,
    ends at the chain's head seq, and carries the tenant root recomputed
    over that range. So a chain that has not changed owes nothing, whatever
    kind of event its head is (a card's or a card-free one); a head that
    moved owes one, and so does a chain rewritten in place, which the next
    paragraph refuses to sign.

    **A ROW ALREADY SIGNED MUST STILL MATCH** (round 5, doors 7647 and 7648,
    B1): when one is owed, and before anything is signed,
    `_signed_rows_still_match` reads the tenant's rows from the chain's
    first seq and raises a `ValueError` naming the first it reads that is
    neither a tenant row nor the first card's own over the chain as the
    store now holds it. So a rewrite at rest of an event a signed row
    already covers raises an alarm and earns no fresh signature, within
    the ceiling that function's ponytail names; an event no row covered
    yet (folded while no signer was configured) has nothing to be checked
    against.

    The discipline of `checkpoint_card`: the session's tenant asserted
    first; the signer INJECTED; the events are INSERT-only (ENABLE ALWAYS),
    so reading and signing BEFORE the write cannot race the product's own
    writers (a rewrite at rest, which needs that trigger disabled, is the
    check's to refuse); the one INSERT is its own transaction. No leaves
    are stored: the verifier recomputes the root from the bundle's own
    events. No kind is stored either (0002's table has no such column, and
    none is needed): what makes a row a tenant checkpoint is that its root
    IS the tenant root over its range, which the verifier re-derives.

    ponytail: reads every `row_hash` of the chain once per call (O(n)) and
    recomputes the root over first..head, also on a beat whose head has not
    moved, because only the recomputed root tells a tenant row from a card
    row over the same range; a stored tenant frontier (a migration, root's
    number) makes it O(log n) when a campus's chain makes that matter. A
    row over the root whose token does not verify still counts as written:
    nothing more is owed until the chain changes again, the verifier names
    it `unverified:` and the card-free events stay uncovered (RED), never a
    false green."""
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute("SELECT seq, row_hash, card_id FROM spine.events "
                    "WHERE tenant_id = %s ORDER BY seq", (tenant_id,))
        rows = cur.fetchall()
        if not rows:
            return None
        root = tenant_root([bytes(h) for _seq, h, _card in rows])
        seq_from, seq_to = rows[0][0], rows[-1][0]
        cur.execute("SELECT 1 FROM spine.checkpoints WHERE tenant_id = %s "
                    "AND seq_from = %s AND seq_to = %s AND root_hash = %s",
                    (tenant_id, seq_from, seq_to, root))
        if cur.fetchone() is not None:
            return None  # the head is already under one
        _signed_rows_still_match(cur, tenant_id, rows)
    # signed OUTSIDE the transaction, as `checkpoint_card` signs
    digest = checkpoint_digest(root, seq_from, seq_to)
    token_b64 = base64.b64encode(sign(make_query(digest))).decode("ascii")
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.checkpoints (tenant_id, seq_from, seq_to, "
            "root_hash, tsa1_ref) VALUES (%s,%s,%s,%s,%s) "
            "RETURNING checkpoint_id",
            (tenant_id, seq_from, seq_to, root, token_b64))
        return str(cur.fetchone()[0])
