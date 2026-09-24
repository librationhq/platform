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
performs FULL verification — signature over the token, chain to the CA
bundle, messageImprint equality — in two audited commands.
The standalone third-party verifier (ruling 3, the next arc after the 62
fires) makes this same check runnable by a stranger.

ponytail: four functions, stdlib + the openssl CLI, no daemon, no state.
"""
from __future__ import annotations

import re
import shutil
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
CA_BUNDLE = next(
    (p for p in ("/opt/homebrew/etc/openssl@3/cert.pem",
                 "/etc/ssl/certs/ca-certificates.crt",
                 "/etc/pki/tls/certs/ca-bundle.crt")
     if Path(p).exists()),
    "/etc/ssl/certs/ca-certificates.crt")


def make_query(digest_hex: str, out_tsq: Path) -> None:
    """A DER TimeStampReq for a SHA-256 digest: certReq set (the reply
    carries the signing chain), nonce set by openssl (replay-binding)."""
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
    """FULL verification. Path one is openssl's own `ts -verify` (token
    signature, chain to the CA bundle, messageImprint, ESS id — the
    nonce is NOT compared as invoked with `-digest`; a door measured
    that, and the word was removed rather than left overstating).
    Path two exists because of a MEASURED interop wrinkle (2026-08-26):
    Sectigo's tokens fail `ts -verify` at exactly ONE routine — the ESS
    certificate-id matcher (`ess_lib.c: ess cert id not found`) — while
    every substantive property verifies by other means. The composed
    path proves the same facts a different way: `cms -verify` (the
    token's SIGNATURE and CHAIN to the bundle, timestampsign purpose)
    plus a byte-equality check of the messageImprint against our digest,
    read from the VERIFIED token's own TSTInfo — never from the reply's
    `-text`, whose UNSIGNED status prints first (P-2, 2026-09-24: a status
    hexdump planted there verified a fabricated digest — door 4483 B1's
    sibling, measured by maker 4474). EQUAL, and its algorithm sha256,
    since P-2b the same day (door 4494 A1): the check had been our
    digest's hex CONTAINED in the dump, and a longer signed stamp holding
    it verified here where path one refused. (Path one, as invoked with
    `-digest`, compares the imprint's bytes, not its algorithm: a sha3-256
    stamp over our digest passes it — measured by maker 4499.) Either path
    returns a transcript naming itself; BOTH failing raises — a tampered
    token, a wrong digest, a broken chain all refuse loudly on both paths
    (witnessed RED-first)."""
    try:
        r = subprocess.run(
            [OPENSSL, "ts", "-verify", "-digest", digest_hex, "-sha256",
             "-in", str(tsr), "-CAfile", CA_BUNDLE],
            check=True, capture_output=True, text=True)
        return "path: ts-verify\n" + r.stdout + r.stderr
    except subprocess.CalledProcessError as e:
        if "ess cert id not found" not in (e.stderr or ""):
            raise
    with tempfile.TemporaryDirectory() as td:
        token = Path(td) / "token.der"
        subprocess.run(
            [OPENSSL, "ts", "-reply", "-in", str(tsr), "-token_out",
             "-out", str(token)], check=True, capture_output=True)
        r = subprocess.run(
            [OPENSSL, "cms", "-verify", "-inform", "DER", "-in",
             str(token), "-CAfile", CA_BUNDLE, "-purpose",
             "timestampsign", "-out", "/dev/null"],
            check=True, capture_output=True, text=True)
        # the SIGNED token's TSTInfo only (it starts at `Version: 1`), read
        # from the very bytes `cms -verify` just passed — `-token_out` too,
        # or openssl synthesizes a status block. NEVER `reply_text`: a
        # bundle writes the reply's unsigned statusString, and it prints
        # first — a hexdump planted there matched a digest no token signed.
        text = subprocess.run(
            [OPENSSL, "ts", "-reply", "-in", str(token), "-token_in",
             "-token_out", "-text"],
            check=True, capture_output=True, text=True).stdout
        # the imprint's own lines and nothing else: the `Hash Algorithm:`
        # line right before the FIRST `Message data:` (only fixed-form
        # lines, version and policy OID, precede it) and the dump lines
        # right after it, which openssl renders as indent + a 4-hex-digit
        # offset + " - ". Matched by that exact shape — not by `.strip()`,
        # which the corpus census (D-105) bans as an emptiness spelling
        # blind to zero-width characters.
        head, _, rest = text.partition("\nMessage data:\n")
        rows = []
        for ln in rest.splitlines():
            if not re.match(r"\s*[0-9a-fA-F]{4} - ", ln):
                break
            rows.append(ln[11:59].replace(" ", "").replace("-", ""))
        # sha256 is the only algorithm this platform ever asks a stamp for
        # (`make_query` above, `store/anchor.py`'s too), and the imprint
        # must EQUAL our digest. P-2b (door 4494 A1): this was containment
        # of our digest's hex anywhere in the dump, algorithm unread — a
        # sha512 stamp over D‖pad, pad‖D or D at a nibble offset verified.
        if not head.endswith("\nHash Algorithm: sha256"):
            raise subprocess.CalledProcessError(
                1, "imprint-check", stderr="imprint algorithm not sha256")
        if "".join(rows).lower() != digest_hex.lower():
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
    import hashlib
    import sys
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("fix_plan.md")
    outdir = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("evals/records/tsa")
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
