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

import abc
import base64
from collections import OrderedDict, deque
from collections.abc import (
    ItemsView,
    Iterable,
    Iterator,
    KeysView,
    Mapping,
    MappingView,
    Sequence,
    Set as AbstractSet,
    ValuesView,
)
import contextlib
import gc
import hashlib
import itertools
import logging
import os
import re
import stat
import subprocess
import tempfile
import types
from types import CodeType, GeneratorType
import weakref

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _TX_IDLE = _PgTransactionStatus.IDLE
    _TX_INTRANS = _PgTransactionStatus.INTRANS
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _TX_IDLE = None
    _TX_INTRANS = None

from packages.spine.reasons import require_canonical_uuid
from packages.spine.store.merkle import leaf_hash, merkle_root
from packages.spine.tenancy import assert_session_tenant

_SURROGATE_OR_NUL_RE = re.compile(r"[\x00\ud800-\udfff]")


@contextlib.contextmanager
def _read_only_tx(conn):
    """Wrap read-only queries on an `autocommit=False, IDLE` psycopg connection
    inside `with conn.transaction(): SET TRANSACTION READ ONLY` so no read or
    pre-validation refusal ever leaks an open `IDLE -> INTRANS` transaction."""
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None)
    if tx_status is None or _TX_IDLE is None:
        yield
        return
    if tx_status == _TX_IDLE:
        if getattr(conn, "autocommit", False):
            yield
            return
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute("SET TRANSACTION READ ONLY")
            yield
        return
    if tx_status == _TX_INTRANS:
        yield
        return
    raise RuntimeError(
        f"anchor read refused: connection transaction_status is "
        f"{tx_status!r} (expected IDLE or INTRANS)"
    )


def _as_exact_bytes(value: object, *, allow_bytearray: bool = False) -> bytes | None:
    """Return exact immutable `bytes` for `bytes` (and optionally exact
    `bytearray`), rejecting every `bytes`/`bytearray` subclass (#3269)."""
    if type(value) is bytes:
        return value
    if allow_bytearray and type(value) is bytearray:
        return bytes(value)
    return None

log = logging.getLogger(__name__)

#: openssl calls are local and fast; a bound keeps a wedged binary from
#: hanging a worker forever.
_TIMEOUT = 30

#: Minimum plausible DER RFC-3161 TimeStampResp size in bytes; used with the
#: ASN.1 SEQUENCE tag (0x30) to reject obvious non-DER garbage before spawning
#: an OpenSSL subprocess.
_MIN_DER_TOKEN_BYTES = 64

#: Upper bound in bytes on a single DER-encoded RFC-3161 TimeStampResp
#: accepted for storage in INSERT-only `spine.checkpoints`. Real OpenSSL TSRs
#: with embedded certificate chains are ~2-8 KiB; 128 KiB leaves ample headroom
#: while rejecting multi-MiB padding payloads (#2476).
_MAX_DER_TOKEN_BYTES = 131072

#: Upper bound in ASCII characters on a strict base64-encoded RFC-3161
#: `TimeStampResp` representing at most `_MAX_DER_TOKEN_BYTES` DER bytes (#2726).
_MAX_B64_TOKEN_CHARS = ((_MAX_DER_TOKEN_BYTES + 2) // 3) * 4

#: Upper bound on nested constructed ASN.1 DER elements walked by
#: `_der_sequence_refusal`. Real RFC-3161 TSRs reach ~12 levels; 32 leaves wide
#: headroom while blocking pathological nesting bombs.
_MAX_DER_DEPTH = 32

#: Upper bound on base-128 continuation octets and tag value for ASN.1
#: high-tag encodings (`(tag0 & 0x1F) == 0x1F`), matching OpenSSL
#: `ASN1_get_object`'s signed 31-bit tag limit (`<= 0x7FFFFFFF`) and
#: preventing `O(N^2)` big-int CPU DoS (#2806).
_MAX_DER_HIGH_TAG_OCTETS = 5
_MAX_DER_TAG_NUMBER = 0x7FFFFFFF

#: Upper bound in bytes on a pinned PEM CA bundle read from disk or memory.
_MAX_CA_PEM_BYTES = 1024 * 1024

#: PEM block label permitted inside a pinned X.509 CA bundle. Strictly
#: `CERTIFICATE` only (rejecting `TRUSTED CERTIFICATE` `X509_CERT_AUX`,
#: `X509 CERTIFICATE`, `PRIVATE KEY`, etc.).
_CERT_PEM_LABELS = (b"CERTIFICATE",)

#: Strict ASCII base64 bytes permitted on body lines inside a PEM
#: `CERTIFICATE` block (RFC 7468 §2; #2725).
_PEM_BODY_NON_B64_RE = re.compile(rb"[^A-Za-z0-9+/=]")

#: Disallowed control characters in RFC-7468 §2 explanatory text outside PEM
#: blocks: NUL, C0 controls other than HT (`\t`), DEL, and C1 controls
#: (`U+0080`..`U+009F`) (#2725).
_DISALLOWED_PEM_TEXT_CTRL_RE = re.compile(r"[\x00-\x08\x0a-\x1f\x7f-\x9f]")

#: Non-ASCII-whitespace byte match used to reject whitespace-only PEM inputs
#: without using `.strip()` in a boolean expression.
_PEM_NON_WS_RE = re.compile(rb"[^ \t\r\n\v\f]")


def _der_sequence_refusal(
    token_der: bytes,
    *,
    min_bytes: int = _MIN_DER_TOKEN_BYTES,
    max_bytes: int = _MAX_DER_TOKEN_BYTES,
) -> str | None:
    """Strictly verify that `token_der` is a single minimal-length definite
    ASN.1 DER `SEQUENCE` (`0x30`) within `[min_bytes, max_bytes]` with zero
    trailing or missing bytes, enforcing ITU-T X.690 §10.2 universal-class
    tag-construction rules and bounded base-128 high-tag numbers recursively
    across every nested constructed element up to `_MAX_DER_DEPTH`
    (#2476, #2726, #2806)."""
    n = len(token_der)
    if n < min_bytes:
        return "DER SEQUENCE too short"
    if n > max_bytes:
        return f"DER SEQUENCE exceeds {max_bytes} bytes"
    if token_der[0] != 0x30:
        return "not a DER SEQUENCE"

    # Explicit stack: (start, end, depth, require_single_element)
    stack: list[tuple[int, int, int, bool]] = [(0, n, 0, True)]
    while stack:
        pos, end, depth, require_single = stack.pop()
        if depth > _MAX_DER_DEPTH:
            return f"DER nesting exceeds {_MAX_DER_DEPTH} levels"
        count = 0
        while pos < end:
            tag0 = token_der[pos]
            tag_class = tag0 & 0xC0
            is_constructed = bool(tag0 & 0x20)
            tag_num = tag0 & 0x1F
            pos += 1
            if tag_num == 0x1F:
                if pos >= end or token_der[pos] == 0x80:
                    return "invalid high-tag DER encoding"
                tag_num = 0
                tag_octets = 0
                while True:
                    if pos >= end:
                        return "truncated high-tag DER encoding"
                    tag_octets += 1
                    if tag_octets > _MAX_DER_HIGH_TAG_OCTETS:
                        return "ASN.1 high-tag number exceeds 31-bit DER bound"
                    b = token_der[pos]
                    pos += 1
                    tag_num = (tag_num << 7) | (b & 0x7F)
                    if tag_num > _MAX_DER_TAG_NUMBER:
                        return "ASN.1 high-tag number exceeds 31-bit DER bound"
                    if not (b & 0x80):
                        break
                if tag_num < 31:
                    return "non-minimal high-tag DER encoding"
            # ITU-T X.690 §10.2 universal-class tag-construction rules (#2726):
            # tag 0 (EOC) is forbidden in definite-length DER; SEQUENCE (0x10)
            # and SET (0x11) must be constructed; all other universal types
            # must be primitive.
            if tag_class == 0x00:
                if tag_num == 0:
                    return "universal tag 0 (EOC) forbidden in DER"
                if tag_num in (0x10, 0x11):
                    if not is_constructed:
                        return "universal SEQUENCE/SET must be constructed in DER"
                elif is_constructed:
                    return "constructed universal tag forbidden in DER"
            if pos >= end:
                return "truncated DER length"
            first_len = token_der[pos]
            pos += 1
            if first_len == 0x80:
                return "indefinite-length BER encoding forbidden in DER"
            if first_len == 0xFF:
                return "invalid ASN.1 length octet 0xff"
            if first_len < 0x80:
                content_len = first_len
            else:
                num_len_bytes = first_len & 0x7F
                if pos + num_len_bytes > end:
                    return "truncated DER length header"
                len_bytes = token_der[pos : pos + num_len_bytes]
                if len_bytes[0] == 0x00:
                    return "non-minimal DER length encoding"
                content_len = int.from_bytes(len_bytes, "big")
                if content_len < 0x80:
                    return "non-minimal DER length encoding"
                pos += num_len_bytes
            val_end = pos + content_len
            if val_end > end:
                return "truncated DER SEQUENCE"
            if is_constructed:
                stack.append((pos, val_end, depth + 1, False))
            pos = val_end
            count += 1
            if require_single and pos < end:
                return "trailing bytes after DER SEQUENCE"
        if require_single and count != 1:
            return "expected single DER SEQUENCE"
    return None


def _validate_ca_pem(ca_pem: object) -> bytes:
    """Strictly validate that `ca_pem` is `bytes` or `bytearray` containing one
    or more valid X.509 PEM `CERTIFICATE` blocks, with no bare CR, disallowed
    control characters, interior blank lines, non-base64 bytes inside PEM
    bodies, non-certificate PEM labels, trailing DER bytes, or corrupt blocks,
    while permitting valid UTF-8 RFC-7468 §2 explanatory text outside PEM
    blocks, and return OpenSSL-canonicalized LF-only PEM bytes (#2474, #2725)."""
    pem_bytes = _as_exact_bytes(ca_pem, allow_bytearray=True)
    if pem_bytes is None:
        raise ValueError(
            "pinned CA must be bytes or bytearray containing PEM X.509 certificate(s)"
        )
    if not pem_bytes:
        raise ValueError("pinned CA must not be empty")
    if len(pem_bytes) > _MAX_CA_PEM_BYTES:
        raise ValueError(f"pinned CA exceeds {_MAX_CA_PEM_BYTES} bytes")
    if _PEM_NON_WS_RE.search(pem_bytes) is None:
        raise ValueError("pinned CA must not be empty")
    normalized = pem_bytes.replace(b"\r\n", b"\n")
    if b"\r" in normalized:
        raise ValueError("pinned CA contains bare CR (\\r) line ending")

    canonical_blocks: list[bytes] = []
    in_block = False
    body_lines: list[bytes] = []
    for line in normalized.split(b"\n"):
        if not in_block:
            if line == b"-----BEGIN CERTIFICATE-----":
                in_block = True
                body_lines = []
            elif b"-----BEGIN" in line or b"-----END" in line:
                raise ValueError("pinned CA contains unsupported or malformed PEM boundary")
            else:
                try:
                    text = line.decode("utf-8", errors="strict")
                except UnicodeDecodeError:
                    raise ValueError(
                        "pinned CA contains invalid UTF-8 outside PEM certificate block"
                    ) from None
                if _DISALLOWED_PEM_TEXT_CTRL_RE.search(text) is not None:
                    raise ValueError(
                        "pinned CA contains disallowed control characters"
                    )
        else:
            if line == b"-----END CERTIFICATE-----":
                if not body_lines:
                    raise ValueError("pinned CA contains empty PEM certificate block")
                b64_payload = b"".join(body_lines)
                if _PEM_BODY_NON_B64_RE.search(b64_payload) is not None:
                    raise ValueError(
                        "pinned CA contains disallowed non-base64 bytes inside PEM certificate block"
                    )
                try:
                    cert_der = base64.b64decode(b64_payload, validate=True)
                except (TypeError, ValueError):
                    raise ValueError(
                        "pinned CA contains invalid base64 in PEM certificate block"
                    ) from None
                der_refusal = _der_sequence_refusal(
                    cert_der, min_bytes=1, max_bytes=_MAX_CA_PEM_BYTES
                )
                if der_refusal is not None:
                    raise ValueError(
                        f"pinned CA contains invalid certificate DER ({der_refusal})"
                    )
                r = subprocess.run(
                    ["openssl", "x509", "-inform", "DER", "-outform", "PEM"],
                    input=cert_der,
                    capture_output=True,
                    timeout=_TIMEOUT,
                )
                if (r.returncode != 0
                        or not r.stdout.startswith(b"-----BEGIN CERTIFICATE-----\n")
                        or not r.stdout.endswith(b"-----END CERTIFICATE-----\n")):
                    raise ValueError(
                        "pinned CA contains an invalid X.509 PEM certificate"
                    )
                canonical_blocks.append(r.stdout)
                in_block = False
                body_lines = []
            elif b"-----BEGIN" in line or b"-----END" in line:
                raise ValueError("pinned CA contains truncated or nested PEM block")
            elif not line:
                raise ValueError("pinned CA contains blank line inside PEM certificate block")
            else:
                body_lines.append(line)

    if in_block:
        raise ValueError("pinned CA contains unterminated PEM certificate block")
    if not canonical_blocks:
        raise ValueError("pinned CA contains no PEM X.509 certificates")

    canonical_pem = b"".join(canonical_blocks)
    if len(canonical_pem) > _MAX_CA_PEM_BYTES:
        raise ValueError(f"pinned CA exceeds {_MAX_CA_PEM_BYTES} bytes")
    # Confirm OpenSSL loads every canonicalized certificate as a multi-cert CAfile.
    with tempfile.TemporaryDirectory() as d:
        bpath = os.path.join(d, "bundle.crt")
        with open(bpath, "wb") as f:
            f.write(canonical_pem)
        st = subprocess.run(
            ["openssl", "storeutl", "-noout", "-certs", bpath],
            capture_output=True,
            text=True,
            timeout=_TIMEOUT,
        )
    expected_total = f"Total found: {len(canonical_blocks)}"
    if st.returncode != 0 or expected_total not in st.stdout.splitlines():
        raise ValueError("pinned CA bundle could not be loaded cleanly by OpenSSL")
    return canonical_pem


def _validate_ca_file(ca_path: str | os.PathLike) -> bytes:
    """Read and strictly validate a regular PEM CA file on disk before passing
    it to OpenSSL, returning canonicalized PEM bytes. Uses non-blocking open +
    `fstat` regular-file check and a 1 MiB cap so FIFOs, device nodes, and
    oversized files fail closed immediately with `ValueError` (#2474)."""
    if type(ca_path) is str:
        path = ca_path
    elif (
        isinstance(ca_path, os.PathLike)
        and not isinstance(ca_path, (str, bytes, bytearray, memoryview))
    ):
        try:
            path = os.fspath(ca_path)
        except TypeError:
            raise ValueError(
                "ca_path must name a readable PEM X.509 CA file"
            ) from None
    else:
        raise ValueError("ca_path must name a readable PEM X.509 CA file")
    if (
        type(path) is not str
        or not path
        or _SURROGATE_OR_NUL_RE.search(path) is not None
    ):
        raise ValueError("ca_path must name a readable PEM X.509 CA file")
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        raise ValueError(
            f"cannot read pinned CA file: {type(exc).__name__}"
        ) from None
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ValueError("pinned CA path must be a regular file")
        if st.st_size > _MAX_CA_PEM_BYTES:
            raise ValueError(
                f"pinned CA file exceeds {_MAX_CA_PEM_BYTES} bytes"
            )
        with os.fdopen(fd, "rb") as f:
            fd = -1
            ca_bytes = f.read(_MAX_CA_PEM_BYTES + 1)
    except OSError as exc:
        raise ValueError(
            f"cannot read pinned CA file: {type(exc).__name__}"
        ) from None
    finally:
        if fd >= 0:
            os.close(fd)
    if len(ca_bytes) > _MAX_CA_PEM_BYTES:
        raise ValueError(f"pinned CA file exceeds {_MAX_CA_PEM_BYTES} bytes")
    return _validate_ca_pem(ca_bytes)


def _imprint_algorithm_refusal_path(tpath: str) -> str | None:
    """Verify the verified token at `tpath` carries `Hash Algorithm: sha256`
    right before its first `Message data:` line (P-2c, door 4501 A1)."""
    r = subprocess.run(
        ["openssl", "ts", "-reply", "-in", tpath, "-token_out", "-text"],
        capture_output=True, text=True, timeout=_TIMEOUT)
    if (r.returncode != 0
            or not r.stdout.partition("\nMessage data:\n")[0].endswith(
                "\nHash Algorithm: sha256")):
        return "imprint algorithm not sha256"
    return None


def _imprint_algorithm_refusal(token_der: bytes) -> str | None:
    """Verify a verified DER token's imprint algorithm is sha256 (P-2c)."""
    with tempfile.TemporaryDirectory() as d:
        tpath = os.path.join(d, "resp.tsr")
        with open(tpath, "wb") as f:
            f.write(token_der)
        return _imprint_algorithm_refusal_path(tpath)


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
    if type(root_hash) is not bytes or len(root_hash) != 32:
        raise ValueError("root_hash must be an exact 32-byte bytes digest")
    if type(seq_from) is not int or type(seq_to) is not int:
        raise ValueError("seq_from and seq_to must be exact int")
    if not (0 <= seq_from < 2**64) or not (0 <= seq_to < 2**64):
        raise ValueError("seq_from and seq_to must be 64-bit unsigned ints")
    return hashlib.sha256(
        root_hash
        + int.to_bytes(seq_from, 8, "big")
        + int.to_bytes(seq_to, 8, "big")
    ).digest()


def make_query(digest: bytes) -> bytes:
    """Form the RFC-3161 timestamp REQUEST over `digest` — the 32 bytes to
    be signed, which since D-141 is the checkpoint digest (root bound to its
    seq range), not the bare root. `-cert` asks the TSA to embed its signing
    cert, so the token is self-contained: a verifier needs only the token
    and the CA."""
    if type(digest) is not bytes or len(digest) != 32:
        raise ValueError("digest must be an exact 32-byte bytes digest")
    digest_hex = bytes.hex(digest)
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
    """Why `verify_token` refuses — a DER structure/size refusal,
    `ts-verify failed`, or `imprint algorithm not sha256` — or None. `-digest`
    compares the imprint's BYTES, never its algorithm (a sha3-256 or
    sha512-256 stamp over the digest verified), so the VERIFIED token's own
    `Hash Algorithm:` line — the one right before its first `Message data:` —
    must say sha256 (P-2c, door 4501 A1).

    Fails closed with `ValueError` if `ca_path` is missing, unreadable, or not
    a valid PEM X.509 CA bundle, so `-CAfile` load errors never collapse into
    a forged-token refusal (#2474). Enforces `_MAX_DER_TOKEN_BYTES` and strict
    DER structure before writing scratch files or invoking OpenSSL (#2726)."""
    canonical_ca_pem = _validate_ca_file(ca_path)
    token_bytes = _as_exact_bytes(token_der, allow_bytearray=True)
    if token_bytes is None:
        return "not a DER SEQUENCE"
    der_refusal = _der_sequence_refusal(token_bytes)
    if der_refusal is not None:
        return der_refusal
    if type(digest) is not bytes or len(digest) != 32:
        return "invalid digest"
    digest_hex = bytes.hex(digest)
    with tempfile.TemporaryDirectory() as d:
        tpath = os.path.join(d, "resp.tsr")
        cpath = os.path.join(d, "pin.crt")
        with open(tpath, "wb") as f:
            f.write(token_bytes)
        with open(cpath, "wb") as f:
            f.write(canonical_ca_pem)
        r = subprocess.run(
            ["openssl", "ts", "-verify", "-digest", digest_hex, "-in", tpath,
             "-CAfile", cpath],
            capture_output=True, timeout=_TIMEOUT)
        if (r.returncode != 0
                or b"Verification: OK" not in r.stdout + r.stderr):
            return "ts-verify failed"
        return _imprint_algorithm_refusal_path(tpath)


def verify_reply(query_der: bytes, reply_der: bytes, ca_path: str) -> bool:
    """True iff `reply_der` is a single bounded DER `SEQUENCE` answering THIS
    query and chaining to the valid PEM CA at `ca_path`. `-queryfile` checks
    the imprint AND the nonce (`verify_token`'s `-digest` checks no nonce),
    so a reply to another asking of the same digest returns False. The worker
    runs it on every token BEFORE one can be stored (door 4460 A1)."""
    query_bytes = _as_exact_bytes(query_der, allow_bytearray=True)
    reply_bytes = _as_exact_bytes(reply_der, allow_bytearray=True)
    if (query_bytes is None
            or reply_bytes is None
            or _der_sequence_refusal(reply_bytes) is not None):
        return False
    try:
        canonical_ca_pem = _validate_ca_file(ca_path)
    except ValueError:
        return False
    with tempfile.TemporaryDirectory() as d:
        qpath = os.path.join(d, "req.tsq")
        rpath = os.path.join(d, "resp.tsr")
        cpath = os.path.join(d, "pin.crt")
        for path, raw in ((qpath, query_bytes), (rpath, reply_bytes),
                          (cpath, canonical_ca_pem)):
            with open(path, "wb") as f:
                f.write(raw)
        r = subprocess.run(
            ["openssl", "ts", "-verify", "-queryfile", qpath, "-in", rpath,
             "-CAfile", cpath],
            capture_output=True, timeout=_TIMEOUT)
    return r.returncode == 0 and b"Verification: OK" in (r.stdout + r.stderr)


def local_tsa_signer(tsa_dir: str, *, load_pin: bool = True):
    """A signer backed by a LOCAL test-TSA — `openssl ts -reply` with the
    CA/cert/key/config in `tsa_dir`. Returns `sign(query_der) ->
    token_der`. For tests and a local-TSA deployment; **PRODUCTION**
    passes a signer that POSTs the query to a trusted third-party TSA
    (RFC-3161 over HTTP) instead, so this repo never hard-codes which
    authority is trusted.

    When `load_pin` is True (default), reads and strictly validates `ca.crt`
    into `sign.pin` when present. `worker.assemble_signer` passes
    `load_pin=False` because it reads the single configured pin (`SPINE_TSA_CA`
    or `ca.crt`) once at boot and validates it via `verify_reply`."""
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

    # Read and validate `ca.crt` once at construction (same `.pin` contract as
    # `worker.assemble_signer`) so every direct local-TSA caller carries a
    # valid pinned CA without re-reading disk per call (#2474).
    if load_pin:
        ca_path = os.path.join(tsa_dir, "ca.crt")
        if os.path.lexists(ca_path):
            sign.pin = _validate_ca_file(ca_path)
    return sign


def checkpoint_card(
    conn, *, tenant_id: str, card_id: str, sign,
    trusted_ca_pem: bytes | None = None,
) -> str:
    """Checkpoint AND anchor a card in one immutable record: compute the
    per-card Merkle root over its folded events, have `sign` (a TSA)
    produce a REAL RFC-3161 token over that root, strictly verify the token
    against the query, digest, sha256 imprint algorithm, and pinned CA
    (`trusted_ca_pem`, falling back to `sign.pin`), and INSERT the leaves +
    a checkpoint carrying BOTH the root and the verified token. Returns the
    checkpoint_id.

    `sign` is INJECTED so this code never hard-codes which TSA is trusted
    — a founder/config choice. §5.7: the leaves and the checkpoint commit
    in ONE transaction. The events are immutable (`spine.events` is
    INSERT-only), so reading them, signing, and verifying BEFORE the write
    cannot race — the token always covers exactly the root that lands in
    the row, and an unverified/rejected TSA reply never commits bogus
    INSERT-only `spine.card_merkle` leaves or strands the card (#2595).

    **RE-RUNNABLE, additive.** Leaves are `ON CONFLICT DO NOTHING` (a
    card's event → one leaf, forever); each call writes a NEW checkpoint
    (a longitudinal record), because the store is INSERT-only and a fresh
    anchor is a new proof, never an edit of the old one.
    """
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_only_tx(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
    card_id = require_canonical_uuid(card_id, field="card_id")
    trusted_ca_pem = _resolve_trusted_ca_pem(
        sign, trusted_ca_pem, caller="checkpoint_card"
    )
    with _read_only_tx(conn):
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
    # Sign AND verify OUTSIDE the transaction (#2595) — openssl is slow and
    # the digest is already fixed; holding a lock across a subprocess would
    # gain nothing, and verifying before opening the transaction guarantees
    # no bogus leaf or unverified token can ever commit into INSERT-only
    # `spine.card_merkle` or `spine.checkpoints`.
    digest = checkpoint_digest(root, seq_from, seq_to)
    with _write_ca_file(trusted_ca_pem) as ca_path:
        token_b64 = _sign_and_verify_checkpoint_token(sign, digest, ca_path)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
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


#: Built-in iterators over sets and mappings (forward and reverse) whose
#: iteration order is hash-seed dependent or mapping-derived rather than an
#: explicit ordered sequence (#3152).
_UNORDERED_ITERATOR_TYPES: tuple[type, ...] = tuple(dict.fromkeys((
    type(iter(set())),
    type(iter(frozenset())),
    type(iter({})),
    type(iter({}.keys())),
    type(iter({}.values())),
    type(iter({}.items())),
    type(reversed({})),
    type(reversed({}.keys())),
    type(reversed({}.values())),
    type(reversed({}.items())),
    type(iter(OrderedDict())),
    type(reversed(OrderedDict())),
    type(iter(OrderedDict().values())),
    type(reversed(OrderedDict().values())),
    itertools.chain,
)))

_UNORDERED_GENERATOR_CODES: frozenset = frozenset({
    KeysView.__iter__.__code__,
    ValuesView.__iter__.__code__,
    ItemsView.__iter__.__code__,
    os._Environ.__iter__.__code__,
    weakref.WeakSet.__iter__.__code__,
    weakref.WeakKeyDictionary.keys.__code__,
    weakref.WeakKeyDictionary.values.__code__,
    weakref.WeakKeyDictionary.items.__code__,
    weakref.WeakValueDictionary.keys.__code__,
    weakref.WeakValueDictionary.values.__code__,
    weakref.WeakValueDictionary.items.__code__,
})


def _code_contains(outer: CodeType, target: CodeType) -> bool:
    stack = [outer]
    while stack:
        cur_code = stack.pop()
        if cur_code is target:
            return True
        for const in cur_code.co_consts:
            if isinstance(const, CodeType):
                stack.append(const)
    return False


#: What `type` itself records of a class, past what its metaclass answers.
_class_dict = type.__dict__["__dict__"].__get__
_class_mro = type.__dict__["__mro__"].__get__
_ABC_DATA: type = type(_class_dict(Mapping)["_abc_impl"])

#: The walk over the set and mapping classes meets under 200 with the whole
#: product loaded. One that comes this far has met a class whose answers have
#: no end, and refuses: what is left unread could hold the generator's code.
_MAX_WALKED = 10_000


def _is_class(obj: object) -> bool:
    return issubclass(type(obj), type)


def _answer(ask) -> list:
    """What a class answers, up to where its answer raises: the walk reads
    what `type` records as well, so an unreadable answer hides none of that."""
    told: list = []
    try:
        for item in itertools.islice(ask(), _MAX_WALKED + 1):
            told.append(item)
    except Exception:
        pass
    return told


def _recorded_registry(cls: type) -> list[type]:
    """The classes registered with an ABC, read past its own metaclass."""
    for base in _class_mro(cls):
        impl = _class_dict(base).get("_abc_impl")
        if type(impl) is _ABC_DATA:
            refs = abc._get_dump(types.SimpleNamespace(_abc_impl=impl))[0]
            return [sub for ref in refs if (sub := ref()) is not None]
    return []


def _codes_of(attr: object) -> list[object]:
    """The code of a class attribute. One that is a class itself may hold a
    function, and may refuse to say so: then its record is read alone."""
    if not _is_class(attr):
        return [getattr(getattr(attr, "__func__", attr), "__code__", None)]
    codes = _answer(lambda: [getattr(getattr(attr, "__func__", attr), "__code__", None)])
    for base in _class_mro(attr):
        names = _class_dict(base)
        codes.append(names.get("__code__"))
        held = names.get("__func__")
        if held is not None and not _is_class(held):
            codes.append(getattr(getattr(held, "__func__", held), "__code__", None))
    return codes


def _code_belongs_to_unordered_abc(code: CodeType) -> bool:
    """Whether a loaded set, mapping or view class holds this code. Classes
    this product never wrote are walked too, so each is known by identity, and
    each is read twice: as `type` records it, and as it answers, because
    Python's own `isinstance` goes by the answer. What either shows counts."""
    stack: list = [AbstractSet, Mapping, MappingView]
    seen: dict[int, object] = {}  # holds each class, so that its id stays its own
    while stack:
        if len(seen) + len(stack) > _MAX_WALKED:
            return True
        cls = stack.pop()
        if id(cls) in seen:
            continue
        seen[id(cls)] = cls
        attrs = _answer(lambda: cls.__dict__.values())
        if len(attrs) > _MAX_WALKED:
            return True
        found = _answer(lambda: cls.__subclasses__())
        found += _answer(lambda: (ref() for ref in abc._get_dump(cls)[0]))
        if _is_class(cls):
            attrs += _class_dict(cls).values()
            found += type.__subclasses__(cls)
            found += _recorded_registry(cls)
        for attr in {id(attr): attr for attr in attrs}.values():
            for held in _codes_of(attr):
                if isinstance(held, CodeType) and _code_contains(held, code):
                    return True
        stack += (sub for sub in found if sub is not None and id(sub) not in seen)
    return False


_ORDERED_ITERATOR_TYPES: tuple[type, ...] = tuple(dict.fromkeys((
    type(iter([])),
    type(reversed([])),
    type(iter(())),
    type(iter(deque())),
    type(reversed(deque())),
    type(iter(range(0))),
    type(iter(range(1 << 100))),
    type(reversed(range(0))),
)))

_TEE_ITER_TYPE: type = type(itertools.tee(())[0])


def _is_tee_dataobject(obj: object) -> bool:
    cls = type(obj)
    return cls.__module__ == "itertools" and cls.__name__ == "_tee_dataobject"


_TUPLE_WRAPPER_ITERATOR_TYPES: tuple[type, ...] = (
    map,
    zip,
    itertools.zip_longest,
)

_BUILTIN_WRAPPER_ITERATOR_TYPES: tuple[type, ...] = tuple(dict.fromkeys(
    t
    for t in (
        map,
        filter,
        zip,
        enumerate,
        reversed,
        itertools.islice,
        itertools.compress,
        itertools.takewhile,
        itertools.dropwhile,
        itertools.starmap,
        itertools.filterfalse,
        itertools.zip_longest,
        itertools.accumulate,
        itertools.cycle,
        itertools.groupby,
        itertools.pairwise,
        getattr(itertools, "batched", None),
        _TEE_ITER_TYPE,
    )
    if t is not None
))

_REFERENT_SKIP_TYPES: tuple[type, ...] = (
    type,
    types.ModuleType,
    types.FunctionType,
    types.MethodType,
    types.CodeType,
    types.BuiltinFunctionType,
    types.BuiltinMethodType,
    types.MethodDescriptorType,
    types.WrapperDescriptorType,
    types.GetSetDescriptorType,
    types.MemberDescriptorType,
    bytes,
    bytearray,
    memoryview,
    str,
    int,
    float,
    bool,
    complex,
    type(None),
)

_ITER_OR_UNORDERED_TYPES: tuple[type, ...] = (
    Iterator,
    AbstractSet,
    Mapping,
    MappingView,
)


def _has_unordered_source(
    root: object,
    *,
    max_depth: int = 8,
    max_nodes: int = 256,
    safe_codes: set[CodeType] | None = None,
) -> bool:
    """Bounded iterator-source walk detecting unordered `AbstractSet`,
    `Mapping`, `MappingView`, or set/mapping iterators wrapped inside C
    iterators (`map`, `filter`, `zip`, `enumerate`, `reversed`, `itertools.*`),
    generators, or custom iterators (#3269).

    Ordered containers (`Sequence`, `deque`, `range`) and their built-in
    iterators are terminal safe leaves: their elements and metadata attributes
    are never inspected, and arbitrary callables / bound methods (`MethodType`)
    or captured generator lookup dicts / exclusion sets are never inspected.
    """
    visited: set[int] = set()
    stack: list[tuple[object, int]] = [(root, 0)]
    nodes = 0
    while stack:
        obj, depth = stack.pop()
        oid = id(obj)
        if oid in visited:
            continue
        visited.add(oid)
        nodes += 1
        if nodes > max_nodes:
            break
        # 1. Explicit unordered containers, views, and built-in iterators.
        if isinstance(
            obj,
            (AbstractSet, Mapping, MappingView, *_UNORDERED_ITERATOR_TYPES),
        ):
            return True
        # 2. Terminal safe leaves: ordered containers & their built-in iterators.
        #    Never recurse into their elements or __dict__.
        if isinstance(obj, (Sequence, deque, range, *_ORDERED_ITERATOR_TYPES)):
            continue
        # 3. Generators (generator expressions & generator functions).
        if isinstance(obj, GeneratorType):
            code = obj.gi_code
            if safe_codes is None or code not in safe_codes:
                if code in _UNORDERED_GENERATOR_CODES or _code_belongs_to_unordered_abc(code):
                    return True
                if safe_codes is not None:
                    safe_codes.add(code)
            if depth >= max_depth:
                continue
            if obj.gi_yieldfrom is not None:
                stack.append((obj.gi_yieldfrom, depth + 1))
            frame = obj.gi_frame
            if frame is not None and code.co_name == "<genexpr>":
                # Inspect ONLY the iterated source `.0` — never captured
                # closure lookup dicts (`by_seq`) or exclusion sets (`skip`).
                src = frame.f_locals.get(".0")
                if src is not None:
                    stack.append((src, depth + 1))
            # Inspect ONLY active Iterator objects on the generator's stack
            # (catches nested loops and `for h in set` once suspended, without
            # inspecting non-iterator dict/set locals or closures).
            for ref in gc.get_referents(obj):
                if isinstance(ref, Iterator):
                    stack.append((ref, depth + 1))
            continue
        if depth >= max_depth or isinstance(obj, _REFERENT_SKIP_TYPES):
            continue
        # 4. Built-in C iterator wrappers (`map`, `filter`, `zip`, `enumerate`,
        #    `reversed`, `itertools.*`, `_tee` / `_tee_dataobject`).
        #    Never walk callables (`FunctionType`, `MethodType`, callable objs)
        #    or yielded/cached element values (e.g. `dict` rows in `zip`/
        #    `enumerate`/`_tee_dataobject` buffers).
        if isinstance(obj, _BUILTIN_WRAPPER_ITERATOR_TYPES) or _is_tee_dataobject(obj):
            is_rev = isinstance(obj, reversed)
            for ref in gc.get_referents(obj):
                if isinstance(ref, _REFERENT_SKIP_TYPES):
                    continue
                if isinstance(obj, _TUPLE_WRAPPER_ITERATOR_TYPES) and type(ref) is tuple:
                    # Use gc.get_referents(ref) rather than iterating `ref`
                    # directly: CPython's `itertools.zip_longest` stores C NULL
                    # pointers in exhausted slots of its internal `ittuple`.
                    for item in gc.get_referents(ref):
                        if isinstance(item, Iterator) or _is_tee_dataobject(item):
                            stack.append((item, depth + 1))
                    continue
                if isinstance(ref, (Sequence, deque, range, *_ORDERED_ITERATOR_TYPES)):
                    continue
                if (
                    isinstance(ref, _ITER_OR_UNORDERED_TYPES if is_rev else Iterator)
                    or _is_tee_dataobject(ref)
                ):
                    stack.append((ref, depth + 1))
            continue
        # 5. Custom Python iterators (implementing `__iter__` + `__next__`):
        #    inspect only direct iterator / unordered-container referents.
        if isinstance(obj, Iterator):
            inst_dict = None
            try:
                d = object.__getattribute__(obj, "__dict__")
                if type(d) is dict:
                    inst_dict = d
            except AttributeError:
                pass
            for ref in gc.get_referents(obj):
                if inst_dict is not None and ref is inst_dict:
                    for val in dict.values(inst_dict):
                        if isinstance(val, _ITER_OR_UNORDERED_TYPES) or _is_tee_dataobject(val):
                            stack.append((val, depth + 1))
                    continue
                if isinstance(ref, _ITER_OR_UNORDERED_TYPES) or _is_tee_dataobject(ref):
                    stack.append((ref, depth + 1))
            continue
    return False


def _is_unordered_iterable(obj: object, _seen: set[int] | None = None) -> bool:
    del _seen
    return _has_unordered_source(obj)


def _is_unordered_generator(obj: object) -> bool:
    return isinstance(obj, GeneratorType) and _has_unordered_source(obj)


def tenant_root(row_hashes: Iterable[bytes]) -> bytes:
    """The tenant checkpoint's root: RFC 6962's tree shape (split at the
    largest power of two strictly below n) over the tenant chain's
    `row_hash`es IN SEQ ORDER, leaf `sha256(0x02 ‖ row_hash)`, node
    `sha256(0x03 ‖ left ‖ right)`. Leaf i is the i-th event by seq, so a
    gap in seq leaves no empty leaf; each event's seq is bound inside its
    own row_hash (`canonical_bytes` carries it). A tenant-wide tree, not
    the head's row_hash alone, so a later card-scoped export can prove one
    event's place by an inclusion path (export format v2's residual)."""
    _unordered_msg = (
        "row_hashes must be an ordered iterable of 32-byte bytes hashes, "
        "not a bare bytes/str, set, mapping, mapping view, or set/mapping iterator"
    )
    if isinstance(
        row_hashes,
        (
            bytes,
            bytearray,
            memoryview,
            str,
            AbstractSet,
            Mapping,
            MappingView,
            *_UNORDERED_ITERATOR_TYPES,
        ),
    ):
        raise ValueError(_unordered_msg)
    is_ordered_terminal = isinstance(
        row_hashes, (Sequence, deque, range, *_ORDERED_ITERATOR_TYPES)
    )
    safe_codes: set[CodeType] = set()
    if not is_ordered_terminal and _has_unordered_source(
        row_hashes, safe_codes=safe_codes
    ):
        raise ValueError(_unordered_msg)
    try:
        if is_ordered_terminal:
            hashes = list(row_hashes)
        else:
            it = iter(row_hashes)
            if it is not row_hashes and _has_unordered_source(
                it, safe_codes=safe_codes
            ):
                raise ValueError(_unordered_msg)
            if isinstance(it, _ORDERED_ITERATOR_TYPES):
                hashes = list(it)
            else:
                hashes = []
                for h in it:
                    if _has_unordered_source(it, safe_codes=safe_codes):
                        raise ValueError(_unordered_msg)
                    hashes.append(h)
    except TypeError:
        raise ValueError(
            "row_hashes must be an iterable of 32-byte bytes hashes"
        ) from None
    if not hashes:
        raise ValueError("a tenant root over no events is not a checkpoint")
    for idx, h in enumerate(hashes):
        if type(h) is not bytes or len(h) != 32:
            raise ValueError(
                f"row_hashes[{idx}] must be an exact 32-byte bytes digest"
            )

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
                 for h in hashes])


@contextlib.contextmanager
def _write_ca_file(pem_bytes: bytes):
    """Write pre-validated PEM bytes into a scratch directory for OpenSSL."""
    with tempfile.TemporaryDirectory() as d:
        ca_path = os.path.join(d, "pin.crt")
        with open(ca_path, "wb") as f:
            f.write(pem_bytes)
        yield ca_path


@contextlib.contextmanager
def _pinned_ca_file(trusted_ca_pem: bytes | None):
    """Validate `trusted_ca_pem` and write it once into a scratch directory for
    OpenSSL, or yield None when no CA pin was provided (#2474)."""
    if trusted_ca_pem is None:
        yield None
        return
    pem_bytes = _validate_ca_pem(trusted_ca_pem)
    with _write_ca_file(pem_bytes) as ca_path:
        yield ca_path


def _decode_token(tsa1_ref) -> tuple[bytes | None, str | None]:
    """Strictly decode `tsa1_ref` as bounded non-empty base64 (matching
    `verify._defect`) and enforce `_MAX_DER_TOKEN_BYTES` + strict DER
    structure before writing to disk or spawning OpenSSL (#2726)."""
    if tsa1_ref is None:
        return None, "[tsa1_ref] null"
    if type(tsa1_ref) is not str or not tsa1_ref:
        return None, "[tsa1_ref] empty or not text"
    if len(tsa1_ref) > _MAX_B64_TOKEN_CHARS:
        return None, f"[tsa1_ref] exceeds {_MAX_DER_TOKEN_BYTES} bytes"
    try:
        token_der = base64.b64decode(tsa1_ref, validate=True)
    except (TypeError, ValueError):
        return None, "[tsa1_ref] not base64"
    if not token_der:
        return None, "[tsa1_ref] empty"
    der_refusal = _der_sequence_refusal(token_der)
    if der_refusal is not None:
        return None, f"[tsa1_ref] {der_refusal}"
    return token_der, None


def _verify_checkpoint_token(
    token_der: bytes, root_hash: bytes, seq_from: int, seq_to: int,
    ca_path: str | None,
) -> str | None:
    """Return None iff `token_der` verifies over
    `checkpoint_digest(root_hash, seq_from, seq_to)` against the pinned CA at
    `ca_path`; else a short refusal reason. Fails closed if `ca_path` is None."""
    if not ca_path:
        raise ValueError(
            "checkpoint verification requires a pinned CA (trusted_ca_pem or sign.pin)"
        )
    digest = checkpoint_digest(root_hash, seq_from, seq_to)
    return token_refusal(token_der, digest, ca_path)


def _row_syntax_check(seq_from, seq_to, root_hash, tsa1_ref):
    """Validate checkpoint row syntax before digesting or invoking OpenSSL.
    Returns `(root_bytes, token_der, None)` or `(None, None, reason)`."""
    if (type(seq_from) is not int or type(seq_to) is not int
            or not (0 <= seq_from < 2**64) or not (0 <= seq_to < 2**64)):
        return None, None, "seq range out of bounds"
    if type(root_hash) is bytes:
        root_bytes = root_hash
    elif type(root_hash) in (bytearray, memoryview):
        root_bytes = bytes(root_hash)
    else:
        return None, None, "[root_hash] not bytes"
    if len(root_bytes) != 32:
        return None, None, "[root_hash] not 32 bytes"
    token_der, refusal = _decode_token(tsa1_ref)
    if refusal is not None:
        return None, None, refusal
    return root_bytes, token_der, None


def _signed_rows_still_match(
    cur, tenant_id: str, rows, *, trusted_ca_pem: bytes | None = None,
    _ca_path: str | None = None,
) -> None:
    """Before a tenant row is signed, EVERY genuinely signed row for the
    tenant must still be over the chain the store holds.
    `rows` is the chain, `(seq, row_hash, card_id)` in
    seq order. Each row is a tenant row (its seq_from is the chain's first
    seq and its root IS `tenant_root` over the events up to its seq_to) or
    a card's own (its seq_from is the seq of that card's first event in
    the chain, and its root IS that card's Merkle root over its events up
    to its seq_to). Rows lacking a syntactically valid, verified RFC-3161
    token over `checkpoint_digest(root_hash, seq_from, seq_to)` (pinned to
    `trusted_ca_pem` when supplied) are logged as malformed and ignored,
    matching P-1/P-1b so an unsigned/stray INSERT into INSERT-only
    `spine.checkpoints` cannot DoS tenant anchoring (#2306). A genuinely
    signed row that is neither a tenant row nor a card's own means the chain
    no longer matches a row already signed: nothing is signed, and the
    `ValueError` names the row and its range, for `worker._seal` to carry
    into the beat's `errors["chain"]`.

    ponytail: it reads EVERY row of the tenant, card rows included,
    newest `seq_to` first, and one pass over the chain the caller read
    gives every root they need (the tenant root at each tenant row's
    seq_to from an RFC 6962 frontier, each card's root at each of its
    rows' seq_to from a frontier per card), so an owed beat costs
    O(n + rows log n) over the rows the product writes, each ending at an
    event of the chain (O(n + rows log rows) at most, rows inserted past
    the head included), linear in a campus's age; OpenSSL token
    verification runs only on rows whose `(seq_from, seq_to, root_hash)`
    disagrees with the chain, so an honest campus incurs zero subprocess
    overhead here. Reading every row is what closes the route of an unsigned
    row INSERTed over the rewritten chain's root with a seq_to past every
    signed row (the insert-only trigger allows it): that row matches, but
    the genuine rows behind it are read too and do not (W24).
    CEILING, parity with the card route and nothing below it: an actor
    who can rewrite an event at rest (the insert-only trigger disabled)
    and can also delete the earlier rows (`checkpoints_insert_only`
    disabled too) leaves nothing to compare, and the next beat signs, as
    the second tamper that launders a card today does (deleting its leaf
    makes `_unanchored_cards` re-sign it); an event rewritten before any
    signed row covers it (no signer configured, or the authority refused
    the beat that folded it) has nothing to be checked against; and a
    card's own event rewritten with its leaf deleted too is re-signed by
    `_seal`'s card loop before this check runs, as that card route is,
    and a verifier-side check, not built, would refuse it. A merged card (no
    product writer today) keeps its events under its own card_id, so its
    rows still match; a merge or a restore (no restore target is built)
    that left a row over events the store no longer holds would read here
    as a rewrite, and refuse."""
    from packages.spine.store.merkle import node_hash

    validated_ca: bytes | None = None
    if _ca_path is None and trusted_ca_pem is not None:
        validated_ca = _validate_ca_pem(trusted_ca_pem)

    def tenant_node(left, right):
        return hashlib.sha256(TENANT_NODE + left + right).digest()

    def push(frontier, leaf, node):
        """One leaf onto an RFC 6962 frontier: the (size, root) of each
        perfect subtree so far, largest first."""
        size = 1
        while frontier and frontier[-1][0] == size:
            leaf, size = node(frontier.pop()[1], leaf), size * 2
        frontier.append((size, leaf))

    def root(frontier, node):
        """The root over every leaf pushed: the split `tenant_root` and
        `merkle_root` make, folded from the smallest subtree up."""
        if not frontier:
            return None  # over no event: matches no row
        acc = frontier[-1][1]
        for _size, h in reversed(frontier[:-1]):
            acc = node(h, acc)
        return acc

    cur.execute("SELECT checkpoint_id::text, seq_from, seq_to, root_hash, "
                "tsa1_ref FROM spine.checkpoints WHERE tenant_id = %s "
                "ORDER BY seq_to DESC, seq_from, checkpoint_id", (tenant_id,))
    raw_rows = cur.fetchall()
    candidates = []
    for checkpoint_id, seq_from, seq_to, root_hash, tsa1_ref in raw_rows:
        root_bytes, token_der, refusal = _row_syntax_check(
            seq_from, seq_to, root_hash, tsa1_ref)
        if refusal is not None:
            log.warning(
                "ignoring malformed checkpoint %r over seq %r..%r: %s",
                checkpoint_id, seq_from, seq_to, refusal)
            continue
        candidates.append((checkpoint_id, seq_from, seq_to, root_bytes, token_der))
    if not candidates:
        return

    first, firsts = rows[0][0], {}
    for s, _h, c in rows:
        if c is not None and c not in firsts:
            firsts[c] = s  # the seq of each card's first event
    starts = {s: c for c, s in firsts.items()}
    need = {}  # None for the tenant, or a card -> the seq_tos it needs
    for _k, seq_from, seq_to, _r, _t in candidates:
        if seq_from == first:
            need.setdefault(None, set()).add(seq_to)
        if seq_from in starts:
            need.setdefault(starts[seq_from], set()).add(seq_to)
    need = {k: sorted(v, reverse=True) for k, v in need.items()}
    frontiers, got = {k: [] for k in need}, {}

    def emit(stream, below):
        """Every root `stream` needs at a seq_to below `below` (None: all
        that are left) is the root of what it holds now."""
        node = tenant_node if stream is None else node_hash
        wanted = need[stream]
        while wanted and (below is None or wanted[-1] < below):
            got[stream, wanted.pop()] = root(frontiers[stream], node)

    for s, h, c in rows:
        h = bytes(h)
        if None in need:
            emit(None, s)
            push(frontiers[None], hashlib.sha256(TENANT_LEAF + h).digest(),
                 tenant_node)
        if c is not None and c in need:
            emit(c, s)
            push(frontiers[c], leaf_hash(h), node_hash)
    for stream in need:
        emit(stream, None)

    mismatched = []
    for checkpoint_id, seq_from, seq_to, root_hash, token_der in candidates:
        if seq_from == first and root_hash == got[None, seq_to]:
            continue  # a tenant row
        if seq_from in starts and root_hash == got[starts[seq_from], seq_to]:
            continue  # a card's own row
        mismatched.append((checkpoint_id, seq_from, seq_to, root_hash, token_der))
    if not mismatched:
        return

    ca_ctx = (
        contextlib.nullcontext(_ca_path)
        if _ca_path is not None
        else (
            _write_ca_file(validated_ca)
            if validated_ca is not None
            else contextlib.nullcontext(None)
        )
    )
    with ca_ctx as ca_path:
        for checkpoint_id, seq_from, seq_to, root_hash, token_der in mismatched:
            refusal = _verify_checkpoint_token(
                token_der, root_hash, seq_from, seq_to, ca_path)
            if refusal is not None:
                log.warning(
                    "ignoring malformed checkpoint %r over seq %s..%s: %s",
                    checkpoint_id, seq_from, seq_to, refusal)
                continue
            raise ValueError(
                f"the chain no longer matches checkpoint {checkpoint_id} over "
                f"seq {seq_from}..{seq_to}, a row already signed, so no tenant "
                "checkpoint is signed over it")


def _has_verified_head_checkpoint(
    cur, tenant_id: str, seq_from: int, seq_to: int, root: bytes,
    trusted_ca_pem: bytes | None, *, _ca_path: str | None = None,
) -> bool:
    """True iff `spine.checkpoints` already holds a row over
    `(tenant_id, seq_from, seq_to, root)` carrying a valid verified RFC-3161
    token over `checkpoint_digest(root, seq_from, seq_to)` (#2306). Rows with
    NULL, malformed, or unverified `tsa1_ref` are logged and never suppress
    fresh signing."""
    validated_ca: bytes | None = None
    if _ca_path is None and trusted_ca_pem is not None:
        validated_ca = _validate_ca_pem(trusted_ca_pem)
    cur.execute(
        "SELECT checkpoint_id::text, tsa1_ref FROM spine.checkpoints "
        "WHERE tenant_id = %s AND seq_from = %s AND seq_to = %s "
        "AND root_hash = %s "
        "ORDER BY (tsa1_ref IS NULL), issued_at DESC, checkpoint_id DESC",
        (tenant_id, seq_from, seq_to, root))
    head_rows = cur.fetchall()
    if not head_rows:
        return False
    ca_ctx = (
        contextlib.nullcontext(_ca_path)
        if _ca_path is not None
        else (
            _write_ca_file(validated_ca)
            if validated_ca is not None
            else contextlib.nullcontext(None)
        )
    )
    with ca_ctx as ca_path:
        for checkpoint_id, tsa1_ref in head_rows:
            token_der, refusal = _decode_token(tsa1_ref)
            if refusal is None:
                refusal = _verify_checkpoint_token(
                    token_der, root, seq_from, seq_to, ca_path)
            if refusal is None:
                return True
            log.warning(
                "ignoring malformed head checkpoint %r over seq %s..%s: %s",
                checkpoint_id, seq_from, seq_to, refusal)
    return False


def _resolve_trusted_ca_pem(
    sign, trusted_ca_pem, *, caller: str = "checkpoint_tenant"
) -> bytes:
    """Resolve `trusted_ca_pem` (falling back to `sign.pin` when omitted) and
    strictly validate it as one or more PEM X.509 certificates (#2474, #2595)."""
    if trusted_ca_pem is None:
        pin = getattr(sign, "pin", None)
        pin_bytes = _as_exact_bytes(pin, allow_bytearray=True)
        if pin is None or (pin_bytes is not None and not pin_bytes):
            raise ValueError(
                f"{caller} requires trusted_ca_pem or sign.pin to verify checkpoints"
            )
        trusted_ca_pem = pin
    else:
        ca_bytes = _as_exact_bytes(trusted_ca_pem, allow_bytearray=True)
        if ca_bytes is not None and not ca_bytes:
            raise ValueError(
                f"{caller} requires trusted_ca_pem or sign.pin to verify checkpoints"
            )
    return _validate_ca_pem(trusted_ca_pem)


def _sign_and_verify_checkpoint_token(sign, digest: bytes, ca_path: str) -> str:
    """Ask `sign` to timestamp `make_query(digest)`, strictly verify the
    returned RFC-3161 DER reply against the query, digest, sha256 imprint
    algorithm, and pinned CA at `ca_path`, and return its ASCII base64
    encoding (#2476, #2595)."""
    query_der = make_query(digest)
    token_der = sign(query_der)
    token_bytes = _as_exact_bytes(token_der, allow_bytearray=True)
    if token_bytes is None:
        raise ValueError(
            "TSA signer returned non-bytes token; refusing to insert checkpoint"
        )
    der_refusal = _der_sequence_refusal(token_bytes)
    if der_refusal is not None:
        raise ValueError(
            f"TSA signer returned invalid checkpoint token ({der_refusal}); "
            "refusing to insert checkpoint"
        )
    token_b64 = base64.b64encode(token_bytes).decode("ascii")
    decoded_der, refusal = _decode_token(token_b64)
    if refusal is not None:
        raise ValueError(
            f"TSA signer returned invalid checkpoint token ({refusal}); "
            "refusing to insert checkpoint"
        )
    if not verify_reply(query_der, decoded_der, ca_path):
        raise ValueError(
            "TSA signer returned a token that failed query/CA verification; "
            "refusing to insert checkpoint"
        )
    alg_refusal = _imprint_algorithm_refusal(decoded_der)
    if alg_refusal is not None:
        raise ValueError(
            f"TSA signer returned a token that failed verification ({alg_refusal}); "
            "refusing to insert checkpoint"
        )
    return token_b64


def checkpoint_tenant(
    conn, *, tenant_id: str, sign, trusted_ca_pem: bytes | None = None
) -> str | None:
    """Checkpoint AND anchor the tenant's chain head in one immutable row of
    `spine.checkpoints` WHEN ONE IS OWED: `tenant_root` over every event
    from the chain's first seq to its head, signed through
    `checkpoint_digest` over that range (D-141), so a card-free event is
    covered by chain continuity plus this checkpoint, never by card
    membership, and a version 2 verdict names the newest tenant row it
    verifies as the checkpoint the export is verified as of, when one
    verifies (ARCHITECTURE.md, the forever-compatibility paragraph).
    Returns the new checkpoint_id, or None when nothing is owed.

    **OWED IS READ FROM THE RECORD: THE HEAD HAS MOVED PAST THE NEWEST ONE**,
    the chain-level form
    of `worker._unanchored_cards`' rule, anchor what is not yet anchored.
    A tenant checkpoint is owed when the chain is not empty and no row of
    `spine.checkpoints` for the tenant starts at the chain's first seq,
    ends at the chain's head seq, carries the tenant root recomputed over
    that range, AND carries a valid verified `tsa1_ref` over
    `checkpoint_digest(root, seq_from, seq_to)` (pinned against
    `trusted_ca_pem`, falling back to `sign.pin` when attached by
    `worker.assemble_signer`, #2306). So a call whose head is already under
    a verified tenant row owes nothing; a stray unsigned/unverified head row
    does not suppress fresh signing; and a head that moved owes one.

    **A ROW ALREADY SIGNED MUST STILL MATCH**: when one is owed, and before
    anything is signed,
    `_signed_rows_still_match` reads every row of the tenant, ignores
    malformed/unverified rows (logging them rather than halting anchoring),
    and raises a `ValueError` naming the first genuinely signed row it reads
    that is neither a tenant row nor a card's own over the chain as the
    store now holds it. So a rewrite at rest of an event a signed row
    already covers earns no fresh tenant signature, and the alarm lands on
    every later call that owes a row, within the ceiling that function's
    ponytail names; an event no row covered yet (folded while no signer was
    configured, or on a beat whose authority refused) has nothing to be
    checked against.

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
    number) makes it O(log n) when a campus's chain makes that matter."""
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_only_tx(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
    trusted_ca_pem = _resolve_trusted_ca_pem(sign, trusted_ca_pem)
    with _write_ca_file(trusted_ca_pem) as ca_path:
        with _read_only_tx(conn):
            with conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                cur.execute("SELECT seq, row_hash, card_id FROM spine.events "
                            "WHERE tenant_id = %s ORDER BY seq", (tenant_id,))
                rows = cur.fetchall()
                if not rows:
                    return None
                root = tenant_root([bytes(h) for _seq, h, _card in rows])
                seq_from, seq_to = rows[0][0], rows[-1][0]
                if _has_verified_head_checkpoint(
                        cur, tenant_id, seq_from, seq_to, root, trusted_ca_pem,
                        _ca_path=ca_path):
                    return None  # the head is already under a verified tenant row
                _signed_rows_still_match(
                    cur, tenant_id, rows, trusted_ca_pem=trusted_ca_pem,
                    _ca_path=ca_path)
        # signed AND verified OUTSIDE the transaction, as `checkpoint_card`
        # signs, so no DB lock is held across OpenSSL and no unverified row
        # can ever commit into INSERT-only `spine.checkpoints` (#2476).
        digest = checkpoint_digest(root, seq_from, seq_to)
        token_b64 = _sign_and_verify_checkpoint_token(sign, digest, ca_path)
    with conn.transaction(), conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "INSERT INTO spine.checkpoints (tenant_id, seq_from, seq_to, "
            "root_hash, tsa1_ref) VALUES (%s,%s,%s,%s,%s) "
            "RETURNING checkpoint_id",
            (tenant_id, seq_from, seq_to, root, token_b64))
        return str(cur.fetchone()[0])
