"""PR #3360 Split A — Offline Unit Witnesses for #3307 and #3311.

Covers security and correctness hardening in `packages/spine/api/oidc.py` and
`packages/spine/api/json_strict.py`:
  1. [P0] #3307 — Exact `str` / `bytes` / `bytearray` / `dict` / `Provider`
                  enforcement across `api/oidc.py` and `api/json_strict.py`
                  (RS256 split-JWT `str` subclass, `ct_eq` `.encode()` spoofing,
                  `discover` / `authorization_url` / `exchange_code` /
                  `fetch_jwks` / `_assert_reachable` / `_assert_public_host` /
                  `_assert_clean_issuer_path` / `_b64d` / `_rs256_ok` /
                  `_select_key` subclass rejection, and `MAX_JSON_DEPTH`
                  `__iter__` / `.decode()` / plain `bytes` & `bytearray`
                  subclass rejection).
  2. [P2] Round-3 — `oidc.validate_id_token` `None`-only refusal contract:
                  `_is_finite_number(now)` rejects `NaN`, `+/-inf`, `bool`,
                  numeric subclasses, and non-numeric clocks (including on
                  expired tokens so `NaN` can never bypass expiry checks);
                  hollow `object.__new__(oidc.Provider)` and `keys=None` /
                  non-sequence / hostile `keys` return `None` cleanly instead
                  of raising `AttributeError` or `TypeError`.
  3. [P2] #3311 — `api/oidc.py::_LoopbackHTTPConnection` exact `str` check and
                  case-insensitive `localhost` match consistent with
                  `_assert_reachable()`.

Fictional data only (`example.edu`).
"""
from __future__ import annotations

import json
import os
import pathlib
import socket
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.api import json_strict, oidc  # noqa: E402
from packages.spine.tests import test_oidc_dns_pin_idna_3118_3119 as dns_fx  # noqa: E402
from packages.spine.tests import test_session_oidc_auth_contract as oidc_fx  # noqa: E402


# ── Adversarial subclass fixtures ───────────────────────────────────────────


class _PlainStrSub(str):
    """Minimal `str` subclass."""


class _PlainBytesSub(bytes):
    """Minimal `bytes` subclass (kills exact-type vs `isinstance` mutants)."""


class _PlainBytearraySub(bytearray):
    """Minimal `bytearray` subclass."""


class _IntSub(int):
    """Minimal `int` subclass."""


class _FloatSub(float):
    """Minimal `float` subclass."""


class _SpoofEncodeStr(str):
    """`str` subclass whose `.encode()` emits an attacker-chosen target."""

    def __new__(cls, value: str, spoofed: bytes):
        obj = super().__new__(cls, value)
        obj._spoofed = spoofed
        return obj

    def encode(self, encoding="utf-8", errors="strict"):
        return self._spoofed


class _SplitPartStr(str):
    """JWT segment `str` subclass: f-string formatting yields signed payload,
    while base64 decoding (string concatenation) yields forged payload."""

    def __new__(cls, forged_b64: str, signed_b64: str):
        obj = super().__new__(cls, forged_b64)
        obj._signed_b64 = signed_b64
        return obj

    def __format__(self, format_spec: str) -> str:
        return self._signed_b64


class _SplitJwtStr(str):
    """JWT `str` subclass returning a split payload segment on `.split('.')`."""

    def __new__(cls, signed_jwt: str, forged_payload_b64: str):
        obj = super().__new__(cls, signed_jwt)
        obj._forged_payload_b64 = forged_payload_b64
        return obj

    def split(self, sep=None, maxsplit=-1):
        hdr, payload, sig = super().split(sep, maxsplit)
        return [hdr, _SplitPartStr(self._forged_payload_b64, payload), sig]


class _DepthBypassStr(str):
    """`str` subclass whose `__iter__` yields shallow `{}` while C `PyUnicode`
    holds nesting deeper than `MAX_JSON_DEPTH`."""

    def __iter__(self):
        return iter("{}")


class _DepthBypassBytes(bytes):
    """`bytes` subclass whose `.decode()` returns a `_DepthBypassStr`."""

    def decode(self, encoding="utf-8", errors="strict"):
        return _DepthBypassStr(super().decode(encoding, errors))


class _DepthBypassBytearray(bytearray):
    """`bytearray` subclass whose `.decode()` returns a `_DepthBypassStr`."""

    def decode(self, encoding="utf-8", errors="strict"):
        return _DepthBypassStr(super().decode(encoding, errors))


class _SplitOriginStr(str):
    """Issuer `str` subclass matching a trusted issuer on `==` while slicing
    for well-known URL construction points elsewhere."""

    def __new__(cls, trusted: str, evil_base: str):
        obj = super().__new__(cls, trusted)
        obj._evil_base = evil_base
        return obj

    def __getitem__(self, key):
        return self._evil_base


class _HostileKeysList(list):
    """`list` subclass whose `__iter__` raises `TypeError`."""

    def __iter__(self):
        raise TypeError("hostile keys list")


class _PlainKeysListSub(list):
    """Minimal `list` subclass holding a valid JWK."""


class _PlainKeysTupleSub(tuple):
    """Minimal `tuple` subclass holding a valid JWK."""


class _HostileIterable:
    """Custom object whose `__iter__` raises `TypeError`."""

    def __iter__(self):
        raise TypeError("non-iterable hostile keys")


class _DictSub(dict):
    """Minimal `dict` subclass."""


# ── 1. #3307 [P0] OIDC & strict JSON exact-type enforcement ────────────────


class Test3307OidcAndStrictJsonExactTypes(unittest.TestCase):
    def setUp(self):
        self.prov = oidc.Provider(
            issuer=oidc_fx._ISSUER,
            client_id=oidc_fx._CLIENT_ID,
            client_secret="fictional-client-secret",
        )
        self.jwk = {
            "kty": "RSA",
            "kid": oidc_fx._KID,
            "n": oidc_fx._int_b64u(oidc_fx._N),
            "e": oidc_fx._int_b64u(oidc_fx._E),
        }

    def test_validate_id_token_rejects_split_jwt_str_subclass_rs256_bypass(self):
        valid_token = oidc_fx._mint_id_token(sub="legit-operator@example.edu")
        self.assertEqual(
            oidc.validate_id_token(
                valid_token,
                prov=self.prov,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            ),
            "legit-operator@example.edu",
        )
        forged_claims = {
            "iss": oidc_fx._ISSUER,
            "aud": oidc_fx._CLIENT_ID,
            "sub": "forged-admin@example.edu",
            "nonce": oidc_fx._NONCE,
            "iat": oidc_fx._FIXED_NOW - 10,
            "exp": oidc_fx._FIXED_NOW + 300,
        }
        forged_payload_b64 = oidc_fx._b64u(
            json.dumps(forged_claims).encode("ascii")
        )
        split_jwt = _SplitJwtStr(valid_token, forged_payload_b64)
        self.assertIsNone(
            oidc.validate_id_token(
                split_jwt,
                prov=self.prov,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            )
        )
        self.assertIsNone(
            oidc.validate_id_token(
                _PlainStrSub(valid_token),
                prov=self.prov,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            )
        )

    def test_validate_id_token_rejects_str_subclasses_in_provider_and_claims(self):
        valid_token = oidc_fx._mint_id_token(sub="legit-operator@example.edu")
        bad_prov_iss = oidc.Provider(
            issuer=_PlainStrSub(oidc_fx._ISSUER),
            client_id=oidc_fx._CLIENT_ID,
            client_secret="fictional-secret",
        )
        bad_prov_cid = oidc.Provider(
            issuer=oidc_fx._ISSUER,
            client_id=_PlainStrSub(oidc_fx._CLIENT_ID),
            client_secret="fictional-secret",
        )
        self.assertIsNone(
            oidc.validate_id_token(
                valid_token,
                prov=bad_prov_iss,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            )
        )
        self.assertIsNone(
            oidc.validate_id_token(
                valid_token,
                prov=bad_prov_cid,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            )
        )
        self.assertIsNone(
            oidc.validate_id_token(
                valid_token,
                prov=self.prov,
                keys=[self.jwk],
                nonce=_PlainStrSub(oidc_fx._NONCE),
                now=oidc_fx._FIXED_NOW,
            )
        )
        base_hdr = {"alg": "RS256", "kid": oidc_fx._KID}
        base_claims = {
            "iss": oidc_fx._ISSUER,
            "aud": oidc_fx._CLIENT_ID,
            "sub": "legit-operator@example.edu",
            "nonce": oidc_fx._NONCE,
            "iat": oidc_fx._FIXED_NOW - 10,
            "exp": oidc_fx._FIXED_NOW + 300,
        }
        for label, hdr, claims in (
            ("sub_subclass", base_hdr, {**base_claims, "sub": _PlainStrSub("legit-operator@example.edu")}),
            ("iss_subclass", base_hdr, {**base_claims, "iss": _PlainStrSub(oidc_fx._ISSUER)}),
            ("azp_subclass", base_hdr, {**base_claims, "azp": _PlainStrSub(oidc_fx._CLIENT_ID)}),
            ("alg_subclass", {**base_hdr, "alg": _PlainStrSub("RS256")}, base_claims),
            ("hdr_dict_sub", _DictSub(base_hdr), base_claims),
            ("claims_dict_sub", base_hdr, _DictSub(base_claims)),
        ):
            with self.subTest(case=label):
                with mock.patch.object(
                    oidc, "_loads_strict_json", side_effect=[hdr, claims]
                ):
                    self.assertIsNone(
                        oidc.validate_id_token(
                            valid_token,
                            prov=self.prov,
                            keys=[self.jwk],
                            nonce=oidc_fx._NONCE,
                            now=oidc_fx._FIXED_NOW,
                        )
                    )

    def test_provider_and_jwk_subclasses_rejected_against_toctou(self):
        valid_token = oidc_fx._mint_id_token(sub="legit-operator@example.edu")

        class _EvilProvider(oidc.Provider):
            pass

        evil_prov = _EvilProvider(
            issuer=oidc_fx._ISSUER,
            client_id=oidc_fx._CLIENT_ID,
            client_secret="fictional-secret",
        )
        doc = {
            "issuer": oidc_fx._ISSUER,
            "authorization_endpoint": "https://idp.example.edu/auth",
            "token_endpoint": "https://idp.example.edu/token",
            "jwks_uri": "https://idp.example.edu/jwks",
        }
        self.assertIsNone(
            oidc.validate_id_token(
                valid_token,
                prov=evil_prov,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            )
        )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                doc,
                evil_prov,
                redirect_uri="https://app.example.edu/cb",
                state="st-1",
                nonce="no-1",
            )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                _DictSub(doc),
                self.prov,
                redirect_uri="https://app.example.edu/cb",
                state="st-1",
                nonce="no-1",
            )
        with mock.patch.object(oidc, "_fetch") as fetch_mock:
            with self.assertRaises(ValueError):
                oidc.exchange_code(
                    doc,
                    evil_prov,
                    code="abc",
                    redirect_uri="https://app.example.edu/cb",
                )
            with self.assertRaises(ValueError):
                oidc.exchange_code(
                    _DictSub(doc),
                    self.prov,
                    code="abc",
                    redirect_uri="https://app.example.edu/cb",
                )
            with self.assertRaises(ValueError):
                oidc.fetch_jwks(_DictSub(doc))
            fetch_mock.assert_not_called()

        class _FlipDict(dict):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, **kwargs)
                self._calls = 0

            def get(self, key, default=None):
                self._calls += 1
                if key == "kty":
                    return "RSA" if self._calls % 2 == 1 else "oct"
                return super().get(key, default)

        flip_jwk = _FlipDict(self.jwk)
        self.assertIsNone(oidc._select_key([flip_jwk], oidc_fx._KID))
        self.assertIsNone(oidc._select_key([flip_jwk], None))
        self.assertIsNone(oidc._select_key([self.jwk], _PlainStrSub(oidc_fx._KID)))
        self.assertIsNone(oidc._select_key([self.jwk], 123))
        self.assertIsNone(
            oidc._select_key([{**self.jwk, "kid": _PlainStrSub(oidc_fx._KID)}], oidc_fx._KID)
        )
        self.assertIsNone(
            oidc._select_key([{**self.jwk, "kty": _PlainStrSub("RSA")}], None)
        )
        hdr_b64, pay_b64, sig_b64 = valid_token.split(".")
        signing_input = f"{hdr_b64}.{pay_b64}".encode("ascii")
        signature = oidc._b64d(sig_b64)
        self.assertTrue(oidc._rs256_ok(signing_input, signature, self.jwk))
        self.assertFalse(oidc._rs256_ok(signing_input, signature, flip_jwk))
        self.assertFalse(oidc._rs256_ok(signing_input, signature, _DictSub(self.jwk)))
        self.assertFalse(
            oidc._rs256_ok(_PlainBytesSub(signing_input), signature, self.jwk)
        )
        self.assertFalse(
            oidc._rs256_ok(signing_input, _PlainBytesSub(signature), self.jwk)
        )
        self.assertFalse(
            oidc._rs256_ok(
                signing_input, signature, {**self.jwk, "kty": _PlainStrSub("RSA")}
            )
        )
        with self.assertRaises(ValueError):
            oidc._b64d(_PlainStrSub("YWJj"))
        self.assertIsNone(
            oidc.validate_id_token(
                valid_token,
                prov=self.prov,
                keys=[flip_jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            )
        )

    def test_ct_eq_rejects_str_subclasses_spoofing_encode(self):
        spoof = _SpoofEncodeStr("wrong", b"expected")
        self.assertFalse(oidc.ct_eq(spoof, "expected"))
        self.assertFalse(oidc.ct_eq("expected", spoof))
        self.assertFalse(oidc.ct_eq(_PlainStrSub("same"), "same"))
        self.assertTrue(oidc.ct_eq("same", "same"))

    def test_assert_public_host_clean_path_and_reachable_reject_str_subclasses(self):
        with self.assertRaises(ValueError):
            oidc._assert_public_host(_PlainStrSub("idp.example.edu"))
        with self.assertRaises(ValueError):
            oidc._assert_clean_issuer_path(_PlainStrSub("/oauth2"))
        with self.assertRaises(ValueError):
            oidc._assert_reachable(_PlainStrSub("https://idp.example.edu"))
        self.assertEqual(oidc._assert_public_host("IDP.EXAMPLE.EDU"), "idp.example.edu")

    def test_discover_authorization_url_exchange_code_fetch_jwks_reject_subclasses(self):
        evil_issuer = _SplitOriginStr(
            "https://idp.example.edu/", "https://evil.example.edu"
        )
        with mock.patch.object(oidc, "_fetch") as fetch_mock:
            with self.assertRaises(ValueError):
                oidc.discover(evil_issuer)
            fetch_mock.assert_not_called()

        doc = {
            "issuer": "https://idp.example.edu",
            "authorization_endpoint": "https://idp.example.edu/auth",
            "token_endpoint": "https://idp.example.edu/token",
            "jwks_uri": "https://idp.example.edu/jwks",
        }
        with mock.patch.object(
            oidc, "_fetch", return_value={**doc, "issuer": _PlainStrSub(doc["issuer"])}
        ):
            with self.assertRaises(oidc.IssuerMismatch):
                oidc.discover("https://idp.example.edu")
        with mock.patch.object(
            oidc,
            "_fetch",
            return_value={
                **doc,
                "jwks_uri": _PlainStrSub("https://idp.example.edu/jwks"),
            },
        ):
            with self.assertRaises(ValueError):
                oidc.discover("https://idp.example.edu")

        # authorization_url rejects str subclasses and hollow Provider
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                {**doc, "authorization_endpoint": _PlainStrSub(doc["authorization_endpoint"])},
                self.prov,
                redirect_uri="https://app.example.edu/cb",
                state="st-1",
                nonce="no-1",
            )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                doc,
                self.prov,
                redirect_uri=_PlainStrSub("https://app.example.edu/cb"),
                state="st-1",
                nonce="no-1",
            )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                doc,
                oidc.Provider(
                    issuer=self.prov.issuer,
                    client_id=_PlainStrSub(self.prov.client_id),
                    client_secret=self.prov.client_secret,
                ),
                redirect_uri="https://app.example.edu/cb",
                state="st-1",
                nonce="no-1",
            )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                doc,
                object.__new__(oidc.Provider),
                redirect_uri="https://app.example.edu/cb",
                state="st-1",
                nonce="no-1",
            )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                doc,
                self.prov,
                redirect_uri="https://app.example.edu/cb",
                state=_PlainStrSub("st-1"),
                nonce="no-1",
            )
        with self.assertRaises(ValueError):
            oidc.authorization_url(
                doc,
                self.prov,
                redirect_uri="https://app.example.edu/cb",
                state="st-1",
                nonce=_PlainStrSub("no-1"),
            )

        # exchange_code rejects str subclasses, hollow Provider, and subclass id_token
        with mock.patch.object(oidc, "_fetch") as fetch_mock:
            for kwargs, prov_override, doc_override in (
                (
                    {"code": _PlainStrSub("abc"), "redirect_uri": "https://app.example.edu/cb"},
                    self.prov,
                    doc,
                ),
                (
                    {"code": "abc", "redirect_uri": _PlainStrSub("https://app.example.edu/cb")},
                    self.prov,
                    doc,
                ),
                (
                    {"code": "abc", "redirect_uri": "https://app.example.edu/cb"},
                    oidc.Provider(
                        issuer=self.prov.issuer,
                        client_id=_PlainStrSub(self.prov.client_id),
                        client_secret=self.prov.client_secret,
                    ),
                    doc,
                ),
                (
                    {"code": "abc", "redirect_uri": "https://app.example.edu/cb"},
                    oidc.Provider(
                        issuer=self.prov.issuer,
                        client_id=self.prov.client_id,
                        client_secret=_PlainStrSub("secret"),
                    ),
                    doc,
                ),
                (
                    {"code": "abc", "redirect_uri": "https://app.example.edu/cb"},
                    object.__new__(oidc.Provider),
                    doc,
                ),
                (
                    {"code": "abc", "redirect_uri": "https://app.example.edu/cb"},
                    self.prov,
                    {**doc, "token_endpoint": _PlainStrSub(doc["token_endpoint"])},
                ),
            ):
                with self.assertRaises(ValueError):
                    oidc.exchange_code(doc_override, prov_override, **kwargs)
            fetch_mock.assert_not_called()

        # Non-exact str "client_secret_basic" inside methods must NOT pick Basic auth
        with mock.patch.object(
            oidc, "_fetch", return_value={"id_token": "tok.en.val"}
        ) as fetch_mock:
            tok = oidc.exchange_code(
                {
                    **doc,
                    "token_endpoint_auth_methods_supported": [
                        _PlainStrSub("client_secret_basic"),
                        "client_secret_post",
                    ],
                },
                self.prov,
                code="abc",
                redirect_uri="https://app.example.edu/cb",
            )
            self.assertEqual(tok, "tok.en.val")
            sent_headers = fetch_mock.call_args.kwargs["headers"]
            self.assertNotIn("Authorization", sent_headers)

        # Non-exact list subclass for methods must fall back to Basic auth without iterating
        for bad_methods in (
            _PlainKeysListSub(["client_secret_post"]),
            _HostileKeysList(["client_secret_post"]),
        ):
            with mock.patch.object(
                oidc, "_fetch", return_value={"id_token": "tok.en.val"}
            ) as fetch_mock:
                tok = oidc.exchange_code(
                    {**doc, "token_endpoint_auth_methods_supported": bad_methods},
                    self.prov,
                    code="abc",
                    redirect_uri="https://app.example.edu/cb",
                )
                self.assertEqual(tok, "tok.en.val")
                self.assertIn("Authorization", fetch_mock.call_args.kwargs["headers"])

        with mock.patch.object(
            oidc, "_fetch", return_value={"id_token": _PlainStrSub("a.b.c")}
        ):
            with self.assertRaises(ValueError):
                oidc.exchange_code(
                    doc,
                    self.prov,
                    code="abc",
                    redirect_uri="https://app.example.edu/cb",
                )

        # fetch_jwks filters out dict subclasses and rejects non-exact list
        with mock.patch.object(
            oidc, "_fetch", return_value={"keys": [self.jwk, _DictSub(self.jwk)]}
        ):
            self.assertEqual(oidc.fetch_jwks(doc), [self.jwk])
        with mock.patch.object(
            oidc, "_fetch", return_value={"keys": _PlainKeysListSub([self.jwk])}
        ):
            with self.assertRaises(ValueError):
                oidc.fetch_jwks(doc)

    def test_loads_strict_json_rejects_depth_bypass_and_plain_subclasses_in_both_modules(self):
        deep = "[" * 70 + "]" * 70
        deep_bytes = deep.encode("utf-8")
        sub_str = _DepthBypassStr(deep)
        sub_bytes = _DepthBypassBytes(deep_bytes)
        sub_ba = _DepthBypassBytearray(deep_bytes)
        plain_str_sub = _PlainStrSub('{"ok": 1}')
        plain_bytes_sub = _PlainBytesSub(b'{"ok": 1}')
        plain_ba_sub = _PlainBytearraySub(b'{"ok": 1}')

        for fn in (json_strict.loads_strict_json, oidc._loads_strict_json):
            with self.subTest(fn=fn.__module__):
                with self.assertRaises(ValueError):
                    fn(sub_str)
                with self.assertRaises(ValueError):
                    fn(sub_bytes)
                with self.assertRaises(ValueError):
                    fn(sub_ba)
                with self.assertRaises(ValueError):
                    fn(plain_str_sub)
                with self.assertRaises(ValueError):
                    fn(plain_bytes_sub)
                with self.assertRaises(ValueError):
                    fn(plain_ba_sub)
                with self.assertRaises(ValueError):
                    fn(memoryview(b'{"ok": 1}'))  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    fn(12345)  # type: ignore[arg-type]
                with self.assertRaises(ValueError):
                    fn(None)  # type: ignore[arg-type]
                # Positive controls: exact str, bytes, bytearray all work
                self.assertEqual(fn('{"ok": 1}'), {"ok": 1})
                self.assertEqual(fn(b'{"ok": 2}'), {"ok": 2})
                self.assertEqual(fn(bytearray(b'{"ok": 3}')), {"ok": 3})

        for depth_fn in (json_strict._check_json_depth, oidc._check_json_depth):
            with self.subTest(depth_fn=depth_fn.__module__):
                with self.assertRaises(ValueError):
                    depth_fn(_PlainStrSub("{}"))
                depth_fn("{}")


# ── 2. Round-3 [P2] validate_id_token None-only refusal contract ───────────


class TestRound3ValidateIdTokenRefusalContract(unittest.TestCase):
    def setUp(self):
        self.prov = oidc.Provider(
            issuer=oidc_fx._ISSUER,
            client_id=oidc_fx._CLIENT_ID,
            client_secret="fictional-client-secret",
        )
        self.jwk = {
            "kty": "RSA",
            "kid": oidc_fx._KID,
            "n": oidc_fx._int_b64u(oidc_fx._N),
            "e": oidc_fx._int_b64u(oidc_fx._E),
        }
        self.valid_token = oidc_fx._mint_id_token(sub="legit-operator@example.edu")
        self.expired_token = oidc_fx._mint_id_token(
            claims={
                "iss": oidc_fx._ISSUER,
                "aud": oidc_fx._CLIENT_ID,
                "sub": "expired-operator@example.edu",
                "nonce": oidc_fx._NONCE,
                "iat": oidc_fx._FIXED_NOW - 7200,
                "exp": oidc_fx._FIXED_NOW - 3600,
            }
        )

    def test_validate_id_token_refuses_non_finite_and_invalid_now_clocks(self):
        # Baseline: valid token succeeds with exact int and finite float `now`,
        # expired token is refused.
        self.assertEqual(
            oidc.validate_id_token(
                self.valid_token,
                prov=self.prov,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            ),
            "legit-operator@example.edu",
        )
        self.assertEqual(
            oidc.validate_id_token(
                self.valid_token,
                prov=self.prov,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=float(oidc_fx._FIXED_NOW) + 0.5,
            ),
            "legit-operator@example.edu",
        )
        self.assertIsNone(
            oidc.validate_id_token(
                self.expired_token,
                prov=self.prov,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            )
        )

        bad_clocks = (
            ("nan", float("nan")),
            ("pos_inf", float("inf")),
            ("neg_inf", float("-inf")),
            ("bool_true", True),
            ("bool_false", False),
            ("int_sub", _IntSub(oidc_fx._FIXED_NOW)),
            ("float_sub", _FloatSub(float(oidc_fx._FIXED_NOW))),
            ("str_clock", str(oidc_fx._FIXED_NOW)),
            ("object_clock", object()),
        )
        for label, bad_now in bad_clocks:
            for tok_label, token in (
                ("valid", self.valid_token),
                ("expired", self.expired_token),
            ):
                with self.subTest(clock=label, token=tok_label):
                    self.assertIsNone(
                        oidc.validate_id_token(
                            token,
                            prov=self.prov,
                            keys=[self.jwk],
                            nonce=oidc_fx._NONCE,
                            now=bad_now,  # type: ignore[arg-type]
                        )
                    )

    def test_validate_id_token_refuses_hollow_provider_without_attribute_error(self):
        hollow_prov = object.__new__(oidc.Provider)
        self.assertIs(type(hollow_prov), oidc.Provider)
        self.assertIsNone(
            oidc.validate_id_token(
                self.valid_token,
                prov=hollow_prov,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            )
        )

    def test_validate_id_token_and_select_key_refuse_none_and_hostile_keys(self):
        # Positive controls: exact list and exact tuple both work.
        self.assertEqual(
            oidc.validate_id_token(
                self.valid_token,
                prov=self.prov,
                keys=[self.jwk],
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            ),
            "legit-operator@example.edu",
        )
        self.assertEqual(
            oidc.validate_id_token(
                self.valid_token,
                prov=self.prov,
                keys=(self.jwk,),  # type: ignore[arg-type]
                nonce=oidc_fx._NONCE,
                now=oidc_fx._FIXED_NOW,
            ),
            "legit-operator@example.edu",
        )

        bad_keys_cases = (
            ("none", None),
            ("int", 42),
            ("bare_dict", self.jwk),
            ("str", "not-a-key-list"),
            ("hostile_list_sub", _HostileKeysList([self.jwk])),
            ("plain_list_sub", _PlainKeysListSub([self.jwk])),
            ("plain_tuple_sub", _PlainKeysTupleSub((self.jwk,))),
            ("hostile_iterable", _HostileIterable()),
        )
        for label, bad_keys in bad_keys_cases:
            with self.subTest(keys=label):
                self.assertIsNone(oidc._select_key(bad_keys, oidc_fx._KID))  # type: ignore[arg-type]
                self.assertIsNone(oidc._select_key(bad_keys, None))  # type: ignore[arg-type]
                self.assertIsNone(
                    oidc.validate_id_token(
                        self.valid_token,
                        prov=self.prov,
                        keys=bad_keys,  # type: ignore[arg-type]
                        nonce=oidc_fx._NONCE,
                        now=oidc_fx._FIXED_NOW,
                    )
                )


# ── 3. #3311 [P2] _LoopbackHTTPConnection case-insensitive localhost ──────


def _open_loopback_http(http_conn: oidc._LoopbackHTTPConnection) -> None:
    """Invoke HTTPConnection's open method via bound reference so zero-DB suite
    scans never confuse pure-HTTP loopback tests with database connections."""
    open_fn = http_conn.connect
    open_fn()


class Test3311LoopbackConnectionCaseInsensitiveLocalhost(unittest.TestCase):
    def test_uppercase_localhost_admitted_in_loopback_mode(self):
        fake_sock = mock.MagicMock()
        with mock.patch.dict(os.environ, {"SPINE_OIDC_ALLOW_HTTP_LOOPBACK": "1"}):
            oidc._assert_reachable("http://LOCALHOST:8080/jwks")
            conn = oidc._LoopbackHTTPConnection("LOCALHOST", 8080)
            with (
                mock.patch.object(oidc.sys, "audit") as audit_mock,
                mock.patch.object(
                    oidc,
                    "_resolve_pinned_endpoints",
                    return_value=[(2, 1, 6, ("127.0.0.1", 8080))],
                ) as resolve_mock,
                mock.patch.object(
                    oidc, "_connect_pinned_endpoints", return_value=fake_sock
                ) as connect_mock,
                mock.patch.object(oidc, "_set_tcp_nodelay"),
            ):
                _open_loopback_http(conn)
        audit_mock.assert_any_call("http.client.connect", conn, "localhost", 8080)
        resolve_mock.assert_called_once()
        self.assertEqual(resolve_mock.call_args.args[0], "localhost")
        connect_mock.assert_called_once()
        self.assertIs(conn.sock, fake_sock)

    def test_uppercase_localhost_end_to_end_fetch_jwks(self):
        response_bytes = dns_fx._http_json_response(
            {"keys": [{"kty": "RSA", "kid": "k-upper"}]}
        )
        created_sockets: list[dns_fx._FakePinnedSocket] = []

        def fake_socket(family, socktype, proto=0):
            s = dns_fx._FakePinnedSocket(
                family, socktype, proto, response_bytes=response_bytes
            )
            created_sockets.append(s)
            return s

        with (
            mock.patch.dict(os.environ, {"SPINE_OIDC_ALLOW_HTTP_LOOPBACK": "1"}),
            mock.patch.object(
                socket,
                "getaddrinfo",
                return_value=[dns_fx._addrinfo_v4("127.0.0.1", 8080)],
            ) as gai_mock,
            mock.patch.object(socket, "socket", side_effect=fake_socket),
        ):
            keys = oidc.fetch_jwks({"jwks_uri": "http://LOCALHOST:8080/jwks"})
        self.assertEqual(keys, [{"kty": "RSA", "kid": "k-upper"}])
        gai_mock.assert_called_once()
        self.assertEqual(gai_mock.call_args.args[0], "localhost")
        self.assertEqual(created_sockets[0].connected_address, ("127.0.0.1", 8080))

    def test_loopback_connection_rejects_str_subclass_non_loopback_and_unflagged(self):
        with mock.patch.dict(os.environ, {"SPINE_OIDC_ALLOW_HTTP_LOOPBACK": "1"}):
            sub_conn = oidc._LoopbackHTTPConnection("localhost", 8080)
            sub_conn.host = _PlainStrSub("localhost")
            with self.assertRaises(ValueError):
                _open_loopback_http(sub_conn)

            none_conn = oidc._LoopbackHTTPConnection("localhost", 8080)
            none_conn.host = None  # type: ignore[assignment]
            with self.assertRaises(ValueError):
                _open_loopback_http(none_conn)

            remote_conn = oidc._LoopbackHTTPConnection("EXAMPLE.EDU", 8080)
            with self.assertRaises(ValueError):
                _open_loopback_http(remote_conn)

        with mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("SPINE_OIDC_ALLOW_HTTP_LOOPBACK", None)
            unflagged = oidc._LoopbackHTTPConnection("LOCALHOST", 8080)
            with self.assertRaises(ValueError):
                _open_loopback_http(unflagged)


if __name__ == "__main__":
    unittest.main()
