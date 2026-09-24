# THE TSA CHARTER — the proof chain's anchor to the world

RULED: the Ninth Council, D-128 ruling 10 (researched first on the
founder's order; findings and exclusions-with-reasons in the banner).
The egress itself was authorized by the Eighth Council's ruling 5.

THE TWO AUTHORITIES — the ruled pair, independence being the point of
the count (his Q7):
  · DigiCert — `http://timestamp.digicert.com` (HTTP, named exactly:
    the endpoint is effectively HTTP-only; an RFC-3161 token is
    self-authenticating signed CMS, so transport carries no trust)
  · Sectigo — `https://timestamp.sectigo.com` (the operator's TSA
    practice is audited against ETSI EN 319 421 on ≤2-year cycles)

WHAT LEAVES THIS MACHINE: a SHA-256 digest and an openssl-generated
nonce inside a DER TimeStampReq. Never content. Never names. Nothing a
digest has not already erased.
WHAT RETURNS: a signed TimeStampResp; its bytes go into the record
(`evals/records/tsa/`), with the verification transcript beside them.

VERIFICATION: `tsa.verify()` — the native `openssl ts -verify` path
(signature, chain to the CA bundle, imprint, ESS id — the nonce is not
compared as invoked; measured by the arc's door and stated exactly
rather than roundly), with a
COMPOSED fallback for the measured Sectigo/openssl ESS-id interop
wrinkle: `cms -verify` (signature + chain, timestampsign purpose) plus
byte-equality of the messageImprint. Both paths refuse a tampered
token, a wrong digest, and a broken chain — witnessed RED-first before
the first wire call, and standing in `test_tsa_charter.py` on every
oracle, offline.
2026-09-24 (P-2b, door 4494 A1): the fallback's code had compared
CONTAINMENT, not the byte-equality written above — a longer signed stamp
holding the digest passed it — and now compares equality and requires
the imprint's algorithm to be sha256, the only one the platform asks for.
2026-09-24 (P-2c, door 4501 A1 and A3): the native path now requires it
too — `ts -verify -digest` compares the imprint's bytes, never its
algorithm, so a sha3-256 or sha512-256 stamp over the digest verified
there; the verified token's own `Hash Algorithm:` line is read after
openssl's OK and must say sha256. And the CA both paths verify against is
the PIN — `SPINE_TSA_CA`, else `<SPINE_LOCAL_TSA_DIR>/ca.crt`, the one the
terminal's `verify_export` uses — never the system root bundle, which
made any publicly trusted timeStamping key a "pinned" signer; openssl's
default certificate locations are switched off beside it. The chartered
act passes `--ca` naming the bundle that holds the two authorities' roots:
an explicit override, logged as one each time it is used.

THE FIRST CHARTERED STAMP (2026-08-26): sha256 of `fix_plan.md` at the
Ninth Council tip — the campaign sealed its own ledger to the world
before it sealed anything else. Production wiring stamps sealed
exports; the standalone third-party verifier is the next arc (ruling 3).

FUTURE UPGRADE, FLAGGED NOT DEFAULTED: no free endpoint issues
eIDAS-QUALIFIED stamps; the EU burden-shift presumption is a paid QTSP
contract (Certum / Sectigo Europe) if ever wanted.
