"""RFC-3161 trusted timestamps — the proof chain's anchor to the world.

THE CHARTER (the Ninth Council, D-128 ruling 10; the Eighth's ruling 5
authorized the egress, this module performs it):
  · exactly TWO authorities, ruled after research with the findings on
    the record: DigiCert (`timestamp.digicert.com`, HTTP — named exactly;
    the token is self-authenticating signed CMS, so transport carries no
    trust) and Sectigo (`timestamp.sectigo.com`, HTTPS; the operator's
    TSA practice is audited against ETSI EN 319 421).
  · what leaves this machine: a SHA-256 DIGEST and an openssl-generated
    nonce inside a DER TimeStampReq — never content, never names, never
    anything a digest does not already erase.
  · what returns: a signed TimeStampResp; its bytes go into the record.

WHY OPENSSL AND NOT PURE PYTHON: the environment carries no `cryptography`
package and hand-rolled CMS verification is exactly the kind of clever
this repo refuses. `openssl ts` (resolved by discovery; the measured
local instance is Homebrew 3.6.2, CI's is ubuntu's) builds the query and
performs FULL verification — signature over the token, chain to the PINNED
CA, messageImprint equality — in two audited commands.
The standalone third-party verifier (ruling 3, the next arc after the 62
fires) makes this same check runnable by a stranger.

ponytail: six functions, stdlib + the openssl CLI, no daemon, no state.
"""
from __future__ import annotations

import logging
import os
import re
import shutil
import stat
import subprocess
import tempfile
import urllib.request
from pathlib import Path

AUTHORITIES: tuple[tuple[str, str], ...] = (
    # (name, endpoint) — the ruled pair, D-128 ruling 10. HTTP for DigiCert
    # is deliberate and documented: the endpoint is effectively HTTP-only,
    # and an HTTPS-configured client fails silently. The token's trust is
    # its own signature, not the pipe's.
    ("digicert", "http://timestamp.digicert.com"),
    ("sectigo", "https://timestamp.sectigo.com"),
)
# Resolved by DISCOVERY, not hardcoded: CI's first run errored with
# FileNotFoundError on the Homebrew path — ubuntu carries openssl at
# /usr/bin and its CA bundle at /etc/ssl/certs. The preference order
# keeps the measured local instance (Homebrew 3.6.2) first where it
# exists; `ts` is present in every OpenSSL 1.1+/3.x this resolves to.
OPENSSL = next(
    (p for p in ("/opt/homebrew/bin/openssl",) if Path(p).exists()),
    None) or shutil.which("openssl") or "openssl"
# THE TRUST ANCHOR IS THE PIN, never the system root bundle (P-2c, door 4501
# A3): that bundle held 192 roots here, so any publicly trusted
# timeStamping key was a "pinned" signer. `pinned_ca()` is the pin the
# terminal's `verify_export` reads; `CA_BUNDLE` is an explicit OVERRIDE (the
# chartered act's `--ca`, which the two PUBLIC authorities' roots need) and
# is logged as one every time it is used.
CA_BUNDLE: str | None = None
log = logging.getLogger(__name__)
#: Upper bound in bytes on a DER RFC-3161 TimeStampResp read from disk
#: (matches `store/anchor.py`'s `_MAX_DER_TOKEN_BYTES`).
_MAX_TSR_BYTES = 131072
#: Upper bound in bytes on a pinned PEM CA bundle read from disk
#: (matches `store/anchor.py`'s `_MAX_CA_PEM_BYTES`).
_MAX_CA_PEM_BYTES = 1024 * 1024
_EXACT_PATH_TYPE = type(Path())
_SHA256_HEX_RE = re.compile(r"[0-9a-fA-F]{64}")


def _safe_ca_label(ca: str) -> str:
    """Escape non-printable/control characters (CR/LF, ANSI, NUL, Unicode line
    separators) in a CA path before logging or embedding in stderr (#3498)."""
    if "\r" in ca or "\n" in ca or not ca.isprintable():
        return ascii(ca)
    return ca


def _require_sha256_hex(digest_hex: object, *, cmd: str) -> str:
    """Require an exact 64-character ASCII hexadecimal SHA-256 digest before
    passing it to OpenSSL CLI argv (#3498)."""
    if (
        type(digest_hex) is not str
        or _SHA256_HEX_RE.fullmatch(digest_hex) is None
    ):
        raise subprocess.CalledProcessError(
            1, cmd, stderr="digest_hex must be a 64-character ASCII hex string"
        )
    return digest_hex


def _read_bounded_regular_file(
    path: object,
    *,
    max_bytes: int,
    nofollow: bool,
    cmd: str,
    label: str,
) -> bytes:
    """Read a regular file ONCE into memory using a non-blocking open, `fstat`
    regular-file verification, optional `O_NOFOLLOW`, and a strict byte bound
    (matching `store/anchor.py`'s `_validate_ca_file` pattern)."""
    if type(path) is str:
        raw_path = path
    elif type(path) is _EXACT_PATH_TYPE:
        raw_path = os.fspath(path)
    else:
        raise subprocess.CalledProcessError(
            1, cmd, stderr=f"{label} must be an exact Path or str"
        )
    if not raw_path or "\x00" in raw_path:
        raise subprocess.CalledProcessError(
            1, cmd, stderr=f"{label} is not a readable file"
        )
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0)
    if nofollow and hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        fd = os.open(raw_path, flags)
    except (OSError, ValueError):
        raise subprocess.CalledProcessError(
            1, cmd, stderr=f"{label} is not a readable file"
        ) from None
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise subprocess.CalledProcessError(
                1, cmd, stderr=f"{label} is not a readable file"
            )
        if st.st_size > max_bytes:
            raise subprocess.CalledProcessError(
                1, cmd, stderr=f"{label} exceeds {max_bytes} bytes"
            )
        with os.fdopen(fd, "rb") as f:
            fd = -1
            data = f.read(max_bytes + 1)
    except subprocess.CalledProcessError:
        raise
    except OSError:
        raise subprocess.CalledProcessError(
            1, cmd, stderr=f"{label} is not a readable file"
        ) from None
    finally:
        if fd >= 0:
            os.close(fd)
    if len(data) > max_bytes:
        raise subprocess.CalledProcessError(
            1, cmd, stderr=f"{label} exceeds {max_bytes} bytes"
        )
    return data


def pinned_ca() -> str | None:
    """`SPINE_TSA_CA`, else `<SPINE_LOCAL_TSA_DIR>/ca.crt` — the pin the
    worker's terminal verifies every export against (door 4460 A3) — or None
    when neither is set. Never a system path."""
    ca = os.environ.get("SPINE_TSA_CA")
    if not ca and os.environ.get("SPINE_LOCAL_TSA_DIR"):
        ca = os.path.join(os.environ["SPINE_LOCAL_TSA_DIR"], "ca.crt")
    return ca or None


def _load_anchor() -> tuple[str, bytes]:
    """Resolve and read the CA trust anchor ONCE as a bounded regular file:
    `CA_BUNDLE` (an override, logged sanitized) or `pinned_ca()`, or an
    `anchor` refusal before any openssl runs (#3498)."""
    if CA_BUNDLE is not None and type(CA_BUNDLE) is not str:
        raise subprocess.CalledProcessError(
            1, "anchor", stderr="CA must be an exact str")
    ca = CA_BUNDLE or pinned_ca()
    if CA_BUNDLE:
        log.warning("tsa: CA OVERRIDE — verifying against %s, not the pin "
                    "(SPINE_TSA_CA / SPINE_LOCAL_TSA_DIR)",
                    _safe_ca_label(CA_BUNDLE))
    if not ca:
        raise subprocess.CalledProcessError(
            1, "anchor", stderr="no pinned CA: set SPINE_TSA_CA or "
            "SPINE_LOCAL_TSA_DIR, or override with --ca")
    if type(ca) is not str:
        raise subprocess.CalledProcessError(
            1, "anchor", stderr="CA must be an exact str")
    safe_ca = _safe_ca_label(ca)
    ca_bytes = _read_bounded_regular_file(
        ca,
        max_bytes=_MAX_CA_PEM_BYTES,
        nofollow=False,
        cmd="anchor",
        label=f"CA {safe_ca}",
    )
    return ca, ca_bytes


def _anchor() -> str:
    """The CA this module verifies against: `CA_BUNDLE` (an override,
    logged) or `pinned_ca()`, and a readable file, or an `anchor` refusal
    before any openssl runs. The chartered act asks it BEFORE its egress
    (P-2d, door 4506 A1): it POSTed to DigiCert and wrote the reply, and
    only then found it had no CA to verify against."""
    ca, _ = _load_anchor()
    return ca


def _signed_imprint(*source: str) -> tuple[bool, str]:
    """The SIGNED token's messageImprint as openssl renders it: whether its
    algorithm is sha256, and its bytes as lowercase hex. `ts -reply …
    -token_out -text` prints the token's TSTInfo alone — never the reply's
    UNSIGNED status, where a planted hexdump matched a digest no token
    signed (P-2, door 4483 B1's sibling). The imprint's own lines and
    nothing else: the `Hash Algorithm:` line right before the FIRST
    `Message data:` (only fixed-form lines, version and policy OID, precede
    it) and the dump lines right after it, which openssl renders as indent +
    a 4-hex-digit offset + " - " — matched by that exact shape, not by
    `.strip()`, which the corpus census (D-105) bans as an emptiness
    spelling blind to zero-width characters. Every token-chosen text (TSA
    name, extensions) prints after `Serial number:`, which ends the block."""
    text = subprocess.run(
        [OPENSSL, "ts", "-reply", *source, "-token_out", "-text"],
        check=True, capture_output=True, text=True).stdout
    head, _, rest = text.partition("\nMessage data:\n")
    rows = []
    for ln in rest.splitlines():
        if not re.match(r"\s*[0-9a-fA-F]{4} - ", ln):
            break
        rows.append(ln[11:59].replace(" ", "").replace("-", ""))
    return head.endswith("\nHash Algorithm: sha256"), "".join(rows).lower()


def make_query(digest_hex: str, out_tsq: Path) -> None:
    """A DER TimeStampReq for a SHA-256 digest: certReq set (the reply
    carries the signing chain), nonce set by openssl (replay-binding)."""
    digest_hex = _require_sha256_hex(digest_hex, cmd="ts-query")
    subprocess.run(
        [OPENSSL, "ts", "-query", "-digest", digest_hex, "-sha256",
         "-cert", "-out", str(out_tsq)],
        check=True, capture_output=True)


def stamp(endpoint: str, tsq: Path, out_tsr: Path, timeout: int = 30) -> None:
    """THE EGRESS — one POST, the query's bytes out, the response's bytes
    into `out_tsr` verbatim. Callers hold the charter; this function only
    honors it."""
    req = urllib.request.Request(
        endpoint, data=tsq.read_bytes(),
        headers={"Content-Type": "application/timestamp-query"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        out_tsr.write_bytes(resp.read())


def verify(tsr: Path, digest_hex: str) -> str:
    """FULL verification against the PINNED CA (`pinned_ca()`; `CA_BUNDLE`
    overrides it, logged — never the system root bundle, since P-2c: door
    4501 A3). Path one is openssl's own `ts -verify` (token
    signature, chain to the CA, messageImprint bytes, ESS id — the
    nonce is NOT compared as invoked with `-digest`; a door measured
    that, and the word was removed rather than left overstating), then
    the VERIFIED token's own `Hash Algorithm:` line, which must be sha256:
    `-digest` compares the imprint's bytes, never its algorithm, and a
    sha3-256 or sha512-256 stamp over our digest passed it (measured by
    maker 4499; made strict in P-2c, door 4501 A1).
    Path two exists because of a MEASURED interop wrinkle (2026-08-26):
    Sectigo's tokens fail `ts -verify` at exactly ONE routine — the ESS
    certificate-id matcher (`ess_lib.c: ess cert id not found`) — while
    every substantive property verifies by other means. The composed
    path proves the same facts a different way: `cms -verify` (the
    token's SIGNATURE and CHAIN to the pin, timestampsign purpose)
    plus a byte-equality check of the messageImprint against our digest,
    read from the VERIFIED token's own TSTInfo — never from the reply's
    `-text`, whose UNSIGNED status prints first (P-2, 2026-09-24: a status
    hexdump planted there verified a fabricated digest — door 4483 B1's
    sibling, measured by maker 4474). EQUAL, and its algorithm sha256,
    since P-2b the same day (door 4494 A1): the check had been our
    digest's hex CONTAINED in the dump, and a longer signed stamp holding
    it verified here where path one refused. Path one decides first; only
    its ESS-id failure reaches the composed path, and a refusal on either
    raises. Either path returns a transcript naming itself — a tampered
    token, a wrong digest, a broken chain, an algorithm other than sha256
    all refuse loudly on both paths (witnessed RED-first)."""
    _, ca_bytes = _load_anchor()
    digest_hex = _require_sha256_hex(digest_hex, cmd="ts-verify")
    # Snapshot both `ca` (already read once by `_load_anchor()`) and `tsr` ONCE
    # as bounded regular files into a private TemporaryDirectory before any
    # OpenSSL subprocess runs, so swapping either caller path between
    # `ts -verify` and `_signed_imprint` (or between Path 1 and Path 2) can
    # never bypass the P-2c `Hash Algorithm: sha256` guard.
    tsr_bytes = _read_bounded_regular_file(
        tsr,
        max_bytes=_MAX_TSR_BYTES,
        nofollow=True,
        cmd="ts-verify",
        label="TSR",
    )
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        snap_tsr = td_path / "reply.tsr"
        snap_ca = td_path / "ca.crt"
        snap_tsr.write_bytes(tsr_bytes)
        snap_ca.write_bytes(ca_bytes)
        try:
            r = subprocess.run(
                [OPENSSL, "ts", "-verify", "-digest", digest_hex, "-sha256",
                 "-in", str(snap_tsr), "-CAfile", str(snap_ca)],
                check=True, capture_output=True, text=True)
        except subprocess.CalledProcessError as e:
            if "ess cert id not found" not in (e.stderr or ""):
                raise
        else:
            if not _signed_imprint("-in", str(snap_tsr))[0]:
                raise subprocess.CalledProcessError(
                    1, "ts-verify", stderr="imprint algorithm not sha256")
            return "path: ts-verify\n" + r.stdout + r.stderr
        token = td_path / "token.der"
        subprocess.run(
            [OPENSSL, "ts", "-reply", "-in", str(snap_tsr), "-token_out",
             "-out", str(token)], check=True, capture_output=True)
        # the pin ONLY: `-no-CApath -no-CAstore` keep openssl from adding
        # its default certificate directory and store beside `-CAfile` —
        # measured: without them a token chaining to a root in that
        # directory (`SSL_CERT_DIR`) passed here (P-2c)
        r = subprocess.run(
            [OPENSSL, "cms", "-verify", "-inform", "DER", "-in",
             str(token), "-CAfile", str(snap_ca), "-no-CApath", "-no-CAstore",
             "-purpose", "timestampsign", "-out", "/dev/null"],
            check=True, capture_output=True, text=True)
        # read from the very bytes `cms -verify` just passed — `-token_in`
        # and `-token_out` both, or openssl synthesizes a status block
        sha256, imprint = _signed_imprint("-in", str(token), "-token_in")
        # sha256 is the only algorithm this platform ever asks a stamp for
        # (`make_query` above, `store/anchor.py`'s too), and the imprint
        # must EQUAL our digest. P-2b (door 4494 A1): this was containment
        # of our digest's hex anywhere in the dump, algorithm unread — a
        # sha512 stamp over D‖pad, pad‖D or D at a nibble offset verified.
        if not sha256:
            raise subprocess.CalledProcessError(
                1, "imprint-check", stderr="imprint algorithm not sha256")
        if imprint != digest_hex.lower():
            raise subprocess.CalledProcessError(
                1, "imprint-check", stderr="imprint does not equal the digest")
        return ("path: cms-verify + imprint-bytes (the ESS-id wrinkle, "
                "documented above)\n" + r.stdout + r.stderr +
                "imprint == digest: OK\n")


def reply_text(tsr: Path) -> str:
    """The token, human-readable — status, policy, imprint, serial, time,
    TSA name — for the record beside the bytes. The RECORD only, never a
    verification input: its status block is unsigned and prints first."""
    r = subprocess.run(
        [OPENSSL, "ts", "-reply", "-in", str(tsr), "-text"],
        check=True, capture_output=True, text=True)
    return r.stdout


if __name__ == "__main__":  # the chartered act, run by a hand, never a gate
    import argparse
    import hashlib
    ap = argparse.ArgumentParser(description="the chartered act (D-128 r10)")
    ap.add_argument("target", nargs="?", default="fix_plan.md")
    ap.add_argument("outdir", nargs="?", default="evals/records/tsa")
    ap.add_argument("--ca", help="the CA bundle holding the two ruled "
                    "authorities' roots — an OVERRIDE of the pin, logged")
    args = ap.parse_args()
    logging.basicConfig(format="%(message)s")
    CA_BUNDLE = args.ca
    try:  # no CA, no egress: nothing sent, nothing written (P-2d)
        _anchor()
    except subprocess.CalledProcessError as no:
        raise SystemExit(f"{no.cmd}: {no.stderr}")
    target, outdir = Path(args.target), Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    print(f"digest sha256({target}) = {digest}")
    with tempfile.TemporaryDirectory() as td:
        tsq = Path(td) / "req.tsq"
        make_query(digest, tsq)
        for name, endpoint in AUTHORITIES:
            tsr = outdir / f"{name}.tsr"
            stamp(endpoint, tsq, tsr)
            print(f"  {name}: {len(tsr.read_bytes())} bytes from {endpoint}")
            print("    " + verify(tsr, digest).strip().replace("\n", "\n    "))
            (outdir / f"{name}.txt").write_text(reply_text(tsr))
    (outdir / "DIGEST.txt").write_text(
        f"sha256({target.name}) = {digest}\n")
