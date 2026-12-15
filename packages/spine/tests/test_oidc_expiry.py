"""Same signed-token obligations for the original and finite-expiry cure.

The reviewed launcher selects the full packages.spine.api.oidc module.
There is no alternate verifier, mock, DB, HTTP server or provider call here.
"""
import base64
import json
import unittest

from packages.spine.api import oidc
from packages.spine.tests.oidc_expiry_rsa import _N, _E, _b64u, _int_b64u, _rs256_sign


ISSUER = "https://idp.example.edu"
CLIENT_ID = "libration-console-sandbox"
SUBJECT = "meridian|00000000-fictional-subject-0001"
KID = "fake-idp-key-1"
NONCE = "fictional-expiry-nonce"
NOW = 1700000000
FUTURE = "1700000300"


def _mint(expiry_literal=FUTURE, *, alg="RS256", **overrides):
    """Sign exact JSON bytes, preserving exponent spelling through overflow.

    expiry_literal is an explicit test-fixture JSON fragment, not external input.
    None omits the member; the string "null" emits a present null member.
    The RSA signer is the unchanged independent existing test helper.
    """
    header = {"alg": alg, "typ": "JWT", "kid": KID}
    claims = {"iss": ISSUER, "aud": CLIENT_ID, "sub": SUBJECT,
              "nonce": NONCE, "iat": NOW}
    claims.update(overrides)
    payload = json.dumps(claims, separators=(",", ":"), allow_nan=False)
    if expiry_literal is not None:
        payload = payload[:-1] + ',"exp":' + expiry_literal + "}"
    message = (_b64u(json.dumps(header, separators=(",", ":")).encode())
               + "." + _b64u(payload.encode())).encode("ascii")
    return message.decode("ascii") + "." + _b64u(_rs256_sign(message))


class ExpiryValidation(unittest.TestCase):
    def setUp(self):
        self.prov = oidc.Provider(issuer=ISSUER, client_id=CLIENT_ID,
                                 client_secret="fictional-unused-client-secret")
        self.key = {"kty": "RSA", "kid": KID,
                    "n": _int_b64u(_N), "e": _int_b64u(_E)}

    def _signature_valid(self, token):
        header, payload, signature = token.split(".")
        raw_signature = base64.urlsafe_b64decode(
            signature + "=" * (-len(signature) % 4))
        return oidc._rs256_ok(f"{header}.{payload}".encode("ascii"),
                              raw_signature, self.key)

    def _check(self, token):
        self.assertTrue(self._signature_valid(token),
                        "The refusal fixture must have a genuine valid signature.")
        return self._validate(token)

    def _validate(self, token):
        return oidc.validate_id_token(token, prov=self.prov, keys=[self.key],
                                      nonce=NONCE, now=NOW)

    def test_signed_nonfinite_literals_are_refused(self):
        for literal in ("NaN", "Infinity", "-Infinity"):
            with self.subTest(expiry=literal):
                self.assertIsNone(self._check(_mint(literal)))

    def test_signed_exponent_overflow_is_refused(self):
        for literal in ("1e309", "-1e309", "1e10000", "-1e10000"):
            with self.subTest(expiry=literal):
                self.assertIsNone(self._check(_mint(literal)))

    def test_finite_future_expiry_is_accepted(self):
        # JSON integers remain exact; checking them via math.isfinite would
        # unnecessarily convert a valid large integer to an overflowing float.
        for literal in (FUTURE, "1700000300.5", "1.7000003e9", "1" + "0" * 400):
            with self.subTest(expiry=literal):
                self.assertEqual(self._check(_mint(literal)), SUBJECT)

    def test_finite_expired_values_are_refused(self):
        for literal in ("0", "-1", "1699999939", "1699999939.5"):
            with self.subTest(expiry=literal):
                self.assertIsNone(self._check(_mint(literal)))

    def test_existing_sixty_second_skew_is_preserved(self):
        # Tokens expiring within the 60s skew window were issued before expiry (iat < exp).
        self.assertEqual(self._check(_mint("1699999940", iat=NOW - 300)), SUBJECT)
        self.assertEqual(self._check(_mint("1699999940.25", iat=NOW - 300)), SUBJECT)
        self.assertIsNone(self._check(_mint("1699999939.75", iat=NOW - 300)))

    def test_signed_missing_or_non_numeric_expiry_is_refused(self):
        for literal in (None, "null", "true", "false", '"1700000300"',
                        '"Infinity"', "[]", "{}"):
            with self.subTest(expiry=literal):
                self.assertIsNone(self._check(_mint(literal)))

    def test_wrong_signature_is_refused(self):
        token = _mint()
        self.assertEqual(self._check(token), SUBJECT)
        header, payload, signature = token.split(".")
        raw = bytearray(base64.urlsafe_b64decode(
            signature + "=" * (-len(signature) % 4)))
        raw[-1] ^= 1
        tampered = f"{header}.{payload}." + _b64u(bytes(raw))
        self.assertFalse(self._signature_valid(tampered))
        self.assertIsNone(self._validate(tampered))

    def test_signed_wrong_issuer_is_refused(self):
        self.assertIsNone(self._check(_mint(iss="https://other.example.edu")))

    def test_signed_wrong_audience_is_refused(self):
        for audience in ("another-fictional-client", ["another-fictional-client"]):
            with self.subTest(audience=audience):
                self.assertIsNone(self._check(_mint(aud=audience)))

    def test_signed_wrong_nonce_is_refused(self):
        self.assertIsNone(self._check(_mint(nonce="another-fictional-nonce")))

    def test_rs256_algorithm_pin_is_preserved(self):
        # Genuine RS256 signatures with a lying algorithm header isolate
        # the algorithm check; no signature routine or floor is patched.
        for algorithm in ("none", "HS256", "ES256"):
            with self.subTest(algorithm=algorithm):
                self.assertIsNone(self._check(_mint(alg=algorithm)))
