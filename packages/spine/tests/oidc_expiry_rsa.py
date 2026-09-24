"""Public, fictional RSA fixture; never a live issuer key.

Exact lines 63–92 from packages/spine/tests/test_session_oidc.py.
Only base64/hashlib imports and this explanation are new. No DB, server,
provider configuration, secrets, entropy or external key generation.
"""
import base64
import hashlib

_P = int("d3daae77ba95f9fc71506c20a7d1ef14b7f67543251df9f15f00f72e2973b7f3"
         "2041aa943e50485f6848efa5d890d9c5ee1b9923991808b1ac709e8561604a3f"
         "902d63c5f4990d875fbd812d94ed36ecb0007896ec16b825ac2f7e82ed8cbb83"
         "ec7383f620e9787b8c5e2fa4d7fe3ebc0124da778b00c9c1be8845c9d9efa7a9", 16)
_Q = int("c7a33286d6d08a577fec96a46310f76c1aa224d8bc65a819dd7cc8ec5b5ff12a"
         "7e1e6e3580b13aa9aa14a49bed50fe4768f2fb875b49eb2887e538668ab860b5"
         "28997912f42c46c62190a1b32d775bb3066f0c5df6ca8534d78fd1b072bea7fc"
         "000f32c0cc8ee87455364878801fd01fb7d891755d06419da4925a7e7c8deb09", 16)
_E = 65537
_N = _P * _Q
_D = pow(_E, -1, (_P - 1) * (_Q - 1))
_SHA256_DIGEST_INFO = bytes.fromhex("3031300d060960864801650304020105000420")


def _b64u(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).rstrip(b"=").decode("ascii")


def _int_b64u(value: int) -> str:
    return _b64u(value.to_bytes((value.bit_length() + 7) // 8, "big"))


def _rs256_sign(signing_input: bytes) -> bytes:
    """EMSA-PKCS1-v1_5 + the private exponent — the inverse of the verifier in
    `api/oidc.py`, written independently here so a shared mistake cannot make
    both halves agree with each other and with nothing else."""
    k = (_N.bit_length() + 7) // 8
    t = _SHA256_DIGEST_INFO + hashlib.sha256(signing_input).digest()
    em = b"\x00\x01" + b"\xff" * (k - len(t) - 3) + b"\x00" + t
    return pow(int.from_bytes(em, "big"), _D, _N).to_bytes(k, "big")
