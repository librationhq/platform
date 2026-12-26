"""WIRE_GATE_CHECKLIST §4.4d — provider webhook signature verification.

Zero-DB unit witnesses for BOTH provider webhooks on `packages.spine.api.app`:
  * `POST /webhooks/sms/inbound` (`SPINE_SMS_WEBHOOK_SECRET`,
    `SPINE_SMS_WEBHOOK_URL`) — `X-Twilio-Signature` (Twilio HMAC-SHA1 with
    `bodySHA256` for JSON or sorted form params for form-encoded) AND
    `X-Libration-Signature` (`sha256=<hex>` HMAC-SHA256 over raw body bytes).
  * `POST /webhooks/email/events` (`SPINE_EMAIL_WEBHOOK_SECRET`) —
    `X-Libration-Signature` (`sha256=<hex>` HMAC-SHA256 over raw body bytes).
  * Fail-closed deployment latch (`SPINE_WEBHOOK_REQUIRE_SIGNATURE`): unset or
    blank secret fails closed (`503`) with zero DB calls. Explicitly blank
    secret also fails closed (`503`).
  * Unconfigured sandbox mode (no secret and latch unset): 100% backwards
    compatible with existing sandbox/unit fixtures.

Independent signature computation (stdlib `hmac`/`hashlib`/`base64`) drives
every test through the real FastAPI `app` public entry point. Fictional data
only (`555-01xx`, `example.edu`).
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import pathlib
import sys
import unittest
from contextlib import contextmanager
from unittest import mock
from urllib.parse import urlencode

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from fastapi.testclient import TestClient  # noqa: E402

from packages.spine.api import app as api  # noqa: E402

SMS_SECRET = "fictional-sms-webhook-signing-key-4d"
EMAIL_SECRET = "fictional-email-webhook-signing-key-4d"
OTHER_SECRET = "fictional-other-webhook-signing-key-4d"
TENANT_ID = "00000000-0000-4000-8000-000000000001"
FICTIONAL_PHONE = "+12015550140"

_WEBHOOK_ENV_KEYS = (
    "SPINE_WEBHOOK_REQUIRE_SIGNATURE",
    "SPINE_SMS_WEBHOOK_SECRET",
    "SPINE_SMS_WEBHOOK_URL",
    "SPINE_EMAIL_WEBHOOK_SECRET",
)


def _hmac_sha256_header(secret: str | bytes, raw_body: bytes) -> str:
    key = secret.encode("utf-8") if isinstance(secret, str) else secret
    digest = hmac.new(key, raw_body, hashlib.sha256).hexdigest()
    return f"sha256={digest}"


def _twilio_json_url_and_sig(
    secret: str | bytes, base_url: str, raw_body: bytes
) -> tuple[str, str]:
    key = secret.encode("utf-8") if isinstance(secret, str) else secret
    body_sha = hashlib.sha256(raw_body).hexdigest()
    sep = "&" if "?" in base_url else "?"
    full_url = f"{base_url}{sep}bodySHA256={body_sha}"
    sig = base64.b64encode(
        hmac.new(key, full_url.encode("utf-8"), hashlib.sha1).digest()
    ).decode("ascii")
    return full_url, sig


def _twilio_form_sig(
    secret: str | bytes, url: str, params: list[tuple[str, str]]
) -> str:
    key = secret.encode("utf-8") if isinstance(secret, str) else secret
    payload = url + "".join(k + v for k, v in sorted(params, key=lambda kv: kv[0]))
    return base64.b64encode(
        hmac.new(key, payload.encode("utf-8"), hashlib.sha1).digest()
    ).decode("ascii")


@contextmanager
def _clean_webhook_env(**overrides: str):
    saved = {k: os.environ.get(k) for k in (*_WEBHOOK_ENV_KEYS, "SPINE_TENANT_ID")}
    try:
        for k in _WEBHOOK_ENV_KEYS:
            os.environ.pop(k, None)
        os.environ["SPINE_TENANT_ID"] = TENANT_ID
        for k, v in overrides.items():
            os.environ[k] = v
        yield
    finally:
        for k, prev in saved.items():
            if prev is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = prev


class _FakeCursor:
    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def execute(self, *_args, **_kwargs):
        return None


class _FakeConn:
    def __enter__(self):
        return self

    def __exit__(self, *_exc):
        return False

    def cursor(self):
        return _FakeCursor()


class SmsWebhookSignatureTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api.app, raise_server_exceptions=False)

    def _raw_sms(self, body: str = "STOP", from_number: str = FICTIONAL_PHONE) -> bytes:
        return json.dumps({"from_number": from_number, "body": body}).encode("utf-8")

    def test_valid_hmac_sha256_signature_is_accepted(self):
        raw = self._raw_sms(body="STOP")
        sig = _hmac_sha256_header(SMS_SECRET, raw)
        with _clean_webhook_env(SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET):
            with mock.patch.object(api, "_sms_consent") as consent:
                r = self.client.post(
                    "/webhooks/sms/inbound",
                    content=raw,
                    headers={
                        "content-type": "application/json",
                        "X-Libration-Signature": sig,
                    },
                )
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "consent")
        consent.assert_called_once_with(TENANT_ID, FICTIONAL_PHONE, opted_out=True)

    def test_valid_twilio_signature_with_body_sha256_is_accepted(self):
        raw = self._raw_sms(body="INFO")
        full_url, sig = _twilio_json_url_and_sig(
            SMS_SECRET, "http://testserver/webhooks/sms/inbound", raw
        )
        path_with_query = full_url.removeprefix("http://testserver")
        with _clean_webhook_env(SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET):
            with mock.patch.object(api, "_conn") as opened:
                r = self.client.post(
                    path_with_query,
                    content=raw,
                    headers={
                        "content-type": "application/json",
                        "X-Twilio-Signature": sig,
                    },
                )
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "help")
        self.assertFalse(opened.called)

    def test_valid_twilio_signature_uses_configured_public_url_override(self):
        raw = self._raw_sms(body="INFO")
        public_base = "https://campus.example.edu/webhooks/sms/inbound"
        full_public_url, sig = _twilio_json_url_and_sig(SMS_SECRET, public_base, raw)
        query = full_public_url.split("?", 1)[1]
        with _clean_webhook_env(
            SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
            SPINE_SMS_WEBHOOK_URL=public_base,
        ):
            r = self.client.post(
                f"/webhooks/sms/inbound?{query}",
                content=raw,
                headers={
                    "content-type": "application/json",
                    "X-Twilio-Signature": sig,
                },
            )
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "help")

    def test_missing_signature_is_refused_with_zero_db_writes(self):
        with _clean_webhook_env(SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET):
            for text in ("STOP", "START", "STOP ALL", "INFO", "broken radiator"):
                with self.subTest(body=text):
                    raw = self._raw_sms(body=text)
                    with (
                        mock.patch.object(api, "_conn") as opened,
                        mock.patch.object(api, "_sms_consent") as consent,
                        mock.patch.object(api, "_sms_stop_all") as stop_all,
                        mock.patch.object(api, "submit_report") as submit,
                    ):
                        r = self.client.post(
                            "/webhooks/sms/inbound",
                            content=raw,
                            headers={"content-type": "application/json"},
                        )
                    self.assertEqual(r.status_code, 403, r.text)
                    self.assertFalse(opened.called, "missing sig opened DB")
                    self.assertFalse(consent.called, "missing sig mutated consent")
                    self.assertFalse(stop_all.called, "missing sig mutated stop_all")
                    self.assertFalse(submit.called, "missing sig submitted report")

    def test_invalid_malformed_wrong_secret_and_tampered_signatures_refused(self):
        raw = self._raw_sms(body="STOP")
        valid_libration = _hmac_sha256_header(SMS_SECRET, raw)
        valid_twilio_url, valid_twilio_sig = _twilio_json_url_and_sig(
            SMS_SECRET, "http://testserver/webhooks/sms/inbound", raw
        )
        valid_twilio_path = valid_twilio_url.removeprefix("http://testserver")
        tampered = self._raw_sms(body="START")
        body_sha = hashlib.sha256(raw).hexdigest()
        bare_url_twilio_sig = base64.b64encode(
            hmac.new(
                SMS_SECRET.encode("utf-8"),
                b"http://testserver/webhooks/sms/inbound",
                hashlib.sha1,
            ).digest()
        ).decode("ascii")

        cases = [
            ("bad_hex", "/webhooks/sms/inbound", raw, {"X-Libration-Signature": "sha256=" + "0" * 64}),
            ("missing_prefix", "/webhooks/sms/inbound", raw, {"X-Libration-Signature": valid_libration.removeprefix("sha256=")}),
            ("uppercase_hex", "/webhooks/sms/inbound", raw, {"X-Libration-Signature": "sha256=" + valid_libration.removeprefix("sha256=").upper()}),
            ("trailing_space", "/webhooks/sms/inbound", raw, {"X-Libration-Signature": valid_libration + " "}),
            ("wrong_secret", "/webhooks/sms/inbound", raw, {"X-Libration-Signature": _hmac_sha256_header(OTHER_SECRET, raw)}),
            ("email_secret_cross_channel", "/webhooks/sms/inbound", raw, {"X-Libration-Signature": _hmac_sha256_header(EMAIL_SECRET, raw)}),
            ("tampered_body_libration", "/webhooks/sms/inbound", tampered, {"X-Libration-Signature": valid_libration}),
            ("tampered_whitespace_libration", "/webhooks/sms/inbound", raw + b" ", {"X-Libration-Signature": valid_libration}),
            ("twilio_bad_sig", valid_twilio_path, raw, {"X-Twilio-Signature": "AAAA"}),
            ("twilio_wrong_secret", valid_twilio_path, raw, {"X-Twilio-Signature": _twilio_json_url_and_sig(OTHER_SECRET, "http://testserver/webhooks/sms/inbound", raw)[1]}),
            ("twilio_tampered_body", valid_twilio_path, tampered, {"X-Twilio-Signature": valid_twilio_sig}),
            ("twilio_missing_body_sha256_on_json", "/webhooks/sms/inbound", raw, {"X-Twilio-Signature": bare_url_twilio_sig}),
            (
                "twilio_duplicate_body_sha256",
                f"/webhooks/sms/inbound?bodySHA256={body_sha}&bodySHA256={body_sha}",
                raw,
                {
                    "X-Twilio-Signature": base64.b64encode(
                        hmac.new(
                            SMS_SECRET.encode("utf-8"),
                            f"http://testserver/webhooks/sms/inbound?bodySHA256={body_sha}&bodySHA256={body_sha}".encode("utf-8"),
                            hashlib.sha1,
                        ).digest()
                    ).decode("ascii")
                },
            ),
            (
                "dual_headers_one_bad_libration",
                valid_twilio_path,
                raw,
                {
                    "X-Twilio-Signature": valid_twilio_sig,
                    "X-Libration-Signature": "sha256=" + "f" * 64,
                },
            ),
            (
                "dual_headers_one_bad_twilio",
                valid_twilio_path,
                raw,
                {
                    "X-Twilio-Signature": "bad-sig",
                    "X-Libration-Signature": valid_libration,
                },
            ),
        ]

        refusal_details = set()
        with _clean_webhook_env(
            SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
            SPINE_EMAIL_WEBHOOK_SECRET=EMAIL_SECRET,
        ):
            for name, path, payload, extra_headers in cases:
                with self.subTest(case=name):
                    with (
                        mock.patch.object(api, "_conn") as opened,
                        mock.patch.object(api, "_sms_consent") as consent,
                    ):
                        r = self.client.post(
                            path,
                            content=payload,
                            headers={"content-type": "application/json", **extra_headers},
                        )
                    self.assertEqual(r.status_code, 403, f"{name}: {r.text}")
                    refusal_details.add(r.json().get("detail"))
                    self.assertFalse(opened.called, f"{name} opened DB")
                    self.assertFalse(consent.called, f"{name} mutated consent")
        self.assertEqual(
            len(refusal_details),
            1,
            f"anti-oracle violated: distinct refusal texts {refusal_details}",
        )

    def test_duplicate_signature_headers_are_refused(self):
        raw = self._raw_sms(body="STOP")
        valid_sig = _hmac_sha256_header(SMS_SECRET, raw)
        with _clean_webhook_env(SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET):
            with mock.patch.object(api, "_sms_consent") as consent:
                r = self.client.post(
                    "/webhooks/sms/inbound",
                    content=raw,
                    headers=[
                        ("content-type", "application/json"),
                        ("X-Libration-Signature", valid_sig),
                        ("X-Libration-Signature", "sha256=" + "0" * 64),
                    ],
                )
        self.assertEqual(r.status_code, 403, r.text)
        self.assertFalse(consent.called)

    def test_malformed_json_still_checks_signature_first(self):
        bad_raw = b'{"from_number":"+12015550140",'
        valid_sig = _hmac_sha256_header(SMS_SECRET, bad_raw)
        with _clean_webhook_env(SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET):
            with mock.patch.object(api, "_conn") as opened:
                unsigned = self.client.post(
                    "/webhooks/sms/inbound",
                    content=bad_raw,
                    headers={"content-type": "application/json"},
                )
                signed = self.client.post(
                    "/webhooks/sms/inbound",
                    content=bad_raw,
                    headers={
                        "content-type": "application/json",
                        "X-Libration-Signature": valid_sig,
                    },
                )
        self.assertEqual(unsigned.status_code, 403, unsigned.text)
        self.assertEqual(signed.status_code, 400, signed.text)
        self.assertEqual(signed.json(), {"detail": "Invalid inbound message."})
        self.assertFalse(opened.called)

    def test_required_without_secret_or_blank_secret_fails_closed_503(self):
        raw = self._raw_sms(body="STOP")
        empty_key_sig = _hmac_sha256_header(b"", raw)
        configs = [
            ("require_without_secret", {"SPINE_WEBHOOK_REQUIRE_SIGNATURE": "1"}),
            ("require_true_blank_secret", {"SPINE_WEBHOOK_REQUIRE_SIGNATURE": "true", "SPINE_SMS_WEBHOOK_SECRET": "   "}),
            ("explicit_empty_secret", {"SPINE_SMS_WEBHOOK_SECRET": ""}),
            ("explicit_whitespace_secret", {"SPINE_SMS_WEBHOOK_SECRET": " \t\n "}),
        ]
        for label, env in configs:
            with self.subTest(config=label):
                with _clean_webhook_env(**env):
                    for extra_headers in ({}, {"X-Libration-Signature": empty_key_sig}):
                        with (
                            mock.patch.object(api, "_conn") as opened,
                            mock.patch.object(api, "_sms_consent") as consent,
                        ):
                            r = self.client.post(
                                "/webhooks/sms/inbound",
                                content=raw,
                                headers={"content-type": "application/json", **extra_headers},
                            )
                        self.assertEqual(r.status_code, 503, f"{label}: {r.text}")
                        self.assertFalse(opened.called, f"{label} opened DB")
                        self.assertFalse(consent.called, f"{label} mutated consent")

    def test_unconfigured_sandbox_preserves_backwards_compatibility(self):
        raw = self._raw_sms(body="INFO")
        with _clean_webhook_env():
            with mock.patch.object(api, "_conn") as opened:
                r = self.client.post(
                    "/webhooks/sms/inbound",
                    content=raw,
                    headers={"content-type": "application/json"},
                )
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "help")
        self.assertFalse(opened.called)

    def test_root_path_and_non_ascii_header_and_dual_valid_headers(self):
        raw = self._raw_sms(body="INFO")
        libration_sig = _hmac_sha256_header(SMS_SECRET, raw)
        full_url, twilio_sig = _twilio_json_url_and_sig(
            SMS_SECRET, "http://testserver/webhooks/sms/inbound", raw
        )
        path_with_query = full_url.removeprefix("http://testserver")
        with _clean_webhook_env(SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET):
            # Both headers valid -> accepted
            both_ok = self.client.post(
                path_with_query,
                content=raw,
                headers={
                    "content-type": "application/json",
                    "X-Libration-Signature": libration_sig,
                    "X-Twilio-Signature": twilio_sig,
                },
            )
            self.assertEqual(both_ok.status_code, 200, both_ok.text)

            # Non-ASCII signature header bytes -> clean 403, never 500
            for hdr_name in (b"x-libration-signature", b"x-twilio-signature"):
                non_ascii = self.client.post(
                    path_with_query,
                    content=raw,
                    headers=[
                        (b"content-type", b"application/json"),
                        (hdr_name, b"sha256=" + b"\xe9" * 64),
                    ],
                )
                self.assertEqual(non_ascii.status_code, 403, non_ascii.text)

            # Under root_path="/spine", malformed JSON without signature still gets 403
            prefixed = TestClient(
                api.app, raise_server_exceptions=False, root_path="/spine"
            )
            bad_raw = b'{"from_number":"+12015550140",'
            r_unsigned = prefixed.post(
                "/spine/webhooks/sms/inbound",
                content=bad_raw,
                headers={"content-type": "application/json"},
            )
            self.assertEqual(r_unsigned.status_code, 403, r_unsigned.text)

    def test_partial_config_with_require_latch_isolates_missing_channel(self):
        sms_raw = self._raw_sms(body="INFO")
        sms_sig = _hmac_sha256_header(SMS_SECRET, sms_raw)
        email_raw = json.dumps(
            {"provider_ref": "SES-fake-4d-002", "event": "delivery"}
        ).encode("utf-8")
        with _clean_webhook_env(
            SPINE_WEBHOOK_REQUIRE_SIGNATURE="1",
            SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
        ):
            r_sms = self.client.post(
                "/webhooks/sms/inbound",
                content=sms_raw,
                headers={
                    "content-type": "application/json",
                    "X-Libration-Signature": sms_sig,
                },
            )
            with mock.patch.object(api, "_conn") as opened:
                r_email = self.client.post(
                    "/webhooks/email/events",
                    content=email_raw,
                    headers={"content-type": "application/json"},
                )
        self.assertEqual(r_sms.status_code, 200, r_sms.text)
        self.assertEqual(r_email.status_code, 503, r_email.text)
        self.assertFalse(opened.called)

    def test_f2_unrecognized_or_invisible_require_latch_fails_closed_503(self):
        raw = self._raw_sms(body="STOP")
        for bad_val in ("required", "enabled", "tru", "   ", "\u200b", "2"):
            with self.subTest(require_value=repr(bad_val)):
                with _clean_webhook_env(SPINE_WEBHOOK_REQUIRE_SIGNATURE=bad_val):
                    with (
                        mock.patch.object(api, "_conn") as opened,
                        mock.patch.object(api, "_sms_consent") as consent,
                    ):
                        r = self.client.post(
                            "/webhooks/sms/inbound",
                            content=raw,
                            headers={"content-type": "application/json"},
                        )
                    self.assertEqual(r.status_code, 503, f"{bad_val!r}: {r.text}")
                    self.assertFalse(opened.called)
                    self.assertFalse(consent.called)
        # Explicit falsy values + empty string keep unconfigured sandbox open
        info_raw = self._raw_sms(body="INFO")
        for off_val in ("", "0", "false", "no", "off", " FALSE "):
            with self.subTest(off_value=repr(off_val)):
                with _clean_webhook_env(SPINE_WEBHOOK_REQUIRE_SIGNATURE=off_val):
                    r = self.client.post(
                        "/webhooks/sms/inbound",
                        content=info_raw,
                        headers={"content-type": "application/json"},
                    )
                    self.assertEqual(r.status_code, 200, f"{off_val!r}: {r.text}")

    def test_f3_non_utf8_and_deep_json_still_enforce_signature_and_latch(self):
        payloads = (
            ("non_utf8", b'{"from_number":"+12015550140","body":"STOP\xff"}'),
            ("deep_json", b"[" * 50000 + b"]" * 50000),
        )
        for label, raw in payloads:
            with self.subTest(payload=label):
                # Secret configured: unsigned -> 403, validly signed -> 400
                with _clean_webhook_env(SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET):
                    r_unsigned = self.client.post(
                        "/webhooks/sms/inbound",
                        content=raw,
                        headers={"content-type": "application/json"},
                    )
                    r_signed = self.client.post(
                        "/webhooks/sms/inbound",
                        content=raw,
                        headers={
                            "content-type": "application/json",
                            "X-Libration-Signature": _hmac_sha256_header(SMS_SECRET, raw),
                        },
                    )
                self.assertEqual(r_unsigned.status_code, 403, f"{label}: {r_unsigned.text}")
                self.assertEqual(r_signed.status_code, 400, f"{label}: {r_signed.text}")

                # Require latch without secret -> 503
                with _clean_webhook_env(SPINE_WEBHOOK_REQUIRE_SIGNATURE="1"):
                    r_misconf = self.client.post(
                        "/webhooks/sms/inbound",
                        content=raw,
                        headers={"content-type": "application/json"},
                    )
                self.assertEqual(r_misconf.status_code, 503, f"{label}: {r_misconf.text}")

                # Unconfigured sandbox -> 400 unchanged
                with _clean_webhook_env():
                    r_sandbox = self.client.post(
                        "/webhooks/sms/inbound",
                        content=raw,
                        headers={"content-type": "application/json"},
                    )
                self.assertEqual(r_sandbox.status_code, 400, f"{label}: {r_sandbox.text}")

    def test_f4_sms_webhook_url_override_preserves_query_and_strips_fragment(self):
        raw = self._raw_sms(body="INFO")
        tampered = self._raw_sms(body="STOP")
        configured_with_query = "https://campus.example.edu/webhooks/sms/inbound?source=twilio"
        full_signed_url, sig = _twilio_json_url_and_sig(
            SMS_SECRET, configured_with_query, raw
        )
        wire_query = full_signed_url.split("?", 1)[1]

        for override in (configured_with_query, configured_with_query + "#frag"):
            with self.subTest(override=override):
                with _clean_webhook_env(
                    SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
                    SPINE_SMS_WEBHOOK_URL=override,
                ):
                    ok = self.client.post(
                        f"/webhooks/sms/inbound?{wire_query}",
                        content=raw,
                        headers={
                            "content-type": "application/json",
                            "X-Twilio-Signature": sig,
                        },
                    )
                    bad_query = self.client.post(
                        f"/webhooks/sms/inbound?{wire_query.replace('source=twilio', 'source=evil')}",
                        content=raw,
                        headers={
                            "content-type": "application/json",
                            "X-Twilio-Signature": sig,
                        },
                    )
                    bad_body = self.client.post(
                        f"/webhooks/sms/inbound?{wire_query}",
                        content=tampered,
                        headers={
                            "content-type": "application/json",
                            "X-Twilio-Signature": sig,
                        },
                    )
                self.assertEqual(ok.status_code, 200, ok.text)
                self.assertEqual(bad_query.status_code, 403, bad_query.text)
                self.assertEqual(bad_body.status_code, 403, bad_body.text)


class EmailWebhookSignatureTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api.app, raise_server_exceptions=False)

    def _raw_email(self, provider_ref: str = "SES-fake-4d-001", event: str = "delivery") -> bytes:
        return json.dumps({"provider_ref": provider_ref, "event": event}).encode("utf-8")

    def test_valid_hmac_sha256_signature_is_accepted(self):
        raw = self._raw_email()
        sig = _hmac_sha256_header(EMAIL_SECRET, raw)
        with _clean_webhook_env(SPINE_EMAIL_WEBHOOK_SECRET=EMAIL_SECRET):
            with (
                mock.patch.object(api, "_conn", return_value=_FakeConn()),
                mock.patch.object(api, "record_dlr") as record,
            ):
                r = self.client.post(
                    "/webhooks/email/events",
                    content=raw,
                    headers={
                        "content-type": "application/json",
                        "X-Libration-Signature": sig,
                    },
                )
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), {"disposition": "accepted"})
        record.assert_called_once()
        self.assertEqual(record.call_args.kwargs["provider_ref"], "SES-fake-4d-001")
        self.assertEqual(record.call_args.kwargs["status"], "delivered")
        self.assertEqual(record.call_args.kwargs["channel"], "email")

    def test_missing_signature_is_refused_with_zero_db_writes(self):
        raw = self._raw_email(event="complaint")
        with _clean_webhook_env(SPINE_EMAIL_WEBHOOK_SECRET=EMAIL_SECRET):
            with (
                mock.patch.object(api, "_conn") as opened,
                mock.patch.object(api, "record_dlr") as record,
            ):
                r = self.client.post(
                    "/webhooks/email/events",
                    content=raw,
                    headers={"content-type": "application/json"},
                )
        self.assertEqual(r.status_code, 403, r.text)
        self.assertFalse(opened.called, "missing sig opened DB")
        self.assertFalse(record.called, "missing sig recorded DLR")

    def test_invalid_tampered_and_wrong_secret_signatures_refused(self):
        raw = self._raw_email(event="delivery")
        valid_sig = _hmac_sha256_header(EMAIL_SECRET, raw)
        tampered = self._raw_email(event="complaint")
        twilio_url, twilio_sig = _twilio_json_url_and_sig(
            EMAIL_SECRET, "http://testserver/webhooks/email/events", raw
        )
        cases = [
            ("bad_digest", "/webhooks/email/events", raw, {"X-Libration-Signature": "sha256=" + "a" * 64}),
            ("missing_prefix", "/webhooks/email/events", raw, {"X-Libration-Signature": valid_sig.removeprefix("sha256=")}),
            ("uppercase_hex", "/webhooks/email/events", raw, {"X-Libration-Signature": "sha256=" + valid_sig.removeprefix("sha256=").upper()}),
            ("wrong_secret", "/webhooks/email/events", raw, {"X-Libration-Signature": _hmac_sha256_header(OTHER_SECRET, raw)}),
            ("sms_secret_cross_channel", "/webhooks/email/events", raw, {"X-Libration-Signature": _hmac_sha256_header(SMS_SECRET, raw)}),
            ("tampered_event", "/webhooks/email/events", tampered, {"X-Libration-Signature": valid_sig}),
            ("tampered_whitespace", "/webhooks/email/events", raw + b"\n", {"X-Libration-Signature": valid_sig}),
            ("twilio_header_rejected_on_email", twilio_url.removeprefix("http://testserver"), raw, {"X-Twilio-Signature": twilio_sig}),
        ]
        refusal_details = set()
        with _clean_webhook_env(
            SPINE_EMAIL_WEBHOOK_SECRET=EMAIL_SECRET,
            SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
        ):
            for name, path, payload, extra_headers in cases:
                with self.subTest(case=name):
                    with (
                        mock.patch.object(api, "_conn") as opened,
                        mock.patch.object(api, "record_dlr") as record,
                    ):
                        r = self.client.post(
                            path,
                            content=payload,
                            headers={"content-type": "application/json", **extra_headers},
                        )
                    self.assertEqual(r.status_code, 403, f"{name}: {r.text}")
                    refusal_details.add(r.json().get("detail"))
                    self.assertFalse(opened.called, f"{name} opened DB")
                    self.assertFalse(record.called, f"{name} recorded DLR")
        self.assertEqual(len(refusal_details), 1)

    def test_duplicate_signature_headers_refused(self):
        raw = self._raw_email()
        valid_sig = _hmac_sha256_header(EMAIL_SECRET, raw)
        with _clean_webhook_env(SPINE_EMAIL_WEBHOOK_SECRET=EMAIL_SECRET):
            with mock.patch.object(api, "_conn") as opened:
                r = self.client.post(
                    "/webhooks/email/events",
                    content=raw,
                    headers=[
                        ("content-type", "application/json"),
                        ("X-Libration-Signature", valid_sig),
                        ("X-Libration-Signature", valid_sig),
                    ],
                )
        self.assertEqual(r.status_code, 403, r.text)
        self.assertFalse(opened.called)

    def test_malformed_json_still_checks_signature_first(self):
        bad_raw = b'{"provider_ref":"SES-fake-4d-001",'
        valid_sig = _hmac_sha256_header(EMAIL_SECRET, bad_raw)
        with _clean_webhook_env(SPINE_EMAIL_WEBHOOK_SECRET=EMAIL_SECRET):
            with mock.patch.object(api, "_conn") as opened:
                unsigned = self.client.post(
                    "/webhooks/email/events",
                    content=bad_raw,
                    headers={"content-type": "application/json"},
                )
                signed = self.client.post(
                    "/webhooks/email/events",
                    content=bad_raw,
                    headers={
                        "content-type": "application/json",
                        "X-Libration-Signature": valid_sig,
                    },
                )
        self.assertEqual(unsigned.status_code, 403, unsigned.text)
        self.assertEqual(signed.status_code, 422, signed.text)
        self.assertFalse(opened.called)

    def test_required_without_secret_or_blank_secret_fails_closed_503(self):
        raw = self._raw_email()
        empty_key_sig = _hmac_sha256_header(b"", raw)
        configs = [
            ("require_without_secret", {"SPINE_WEBHOOK_REQUIRE_SIGNATURE": "1"}),
            ("require_on_blank_secret", {"SPINE_WEBHOOK_REQUIRE_SIGNATURE": "on", "SPINE_EMAIL_WEBHOOK_SECRET": "   "}),
            ("explicit_empty_secret", {"SPINE_EMAIL_WEBHOOK_SECRET": ""}),
            ("explicit_whitespace_secret", {"SPINE_EMAIL_WEBHOOK_SECRET": "\t\n"}),
        ]
        for label, env in configs:
            with self.subTest(config=label):
                with _clean_webhook_env(**env):
                    for extra_headers in ({}, {"X-Libration-Signature": empty_key_sig}):
                        with (
                            mock.patch.object(api, "_conn") as opened,
                            mock.patch.object(api, "record_dlr") as record,
                        ):
                            r = self.client.post(
                                "/webhooks/email/events",
                                content=raw,
                                headers={"content-type": "application/json", **extra_headers},
                            )
                        self.assertEqual(r.status_code, 503, f"{label}: {r.text}")
                        self.assertFalse(opened.called, f"{label} opened DB")
                        self.assertFalse(record.called, f"{label} recorded DLR")

    def test_unconfigured_sandbox_preserves_backwards_compatibility(self):
        raw = self._raw_email(event="bounce")
        with _clean_webhook_env():
            with (
                mock.patch.object(api, "_conn", return_value=_FakeConn()),
                mock.patch.object(api, "record_dlr") as record,
            ):
                r = self.client.post(
                    "/webhooks/email/events",
                    content=raw,
                    headers={"content-type": "application/json"},
                )
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json(), {"disposition": "accepted"})
        record.assert_called_once()

    def test_f2_unrecognized_or_invisible_require_latch_fails_closed_503(self):
        raw = self._raw_email()
        for bad_val in ("required", "enabled", "tru", "   ", "\u200b"):
            with self.subTest(require_value=repr(bad_val)):
                with _clean_webhook_env(SPINE_WEBHOOK_REQUIRE_SIGNATURE=bad_val):
                    with (
                        mock.patch.object(api, "_conn") as opened,
                        mock.patch.object(api, "record_dlr") as record,
                    ):
                        r = self.client.post(
                            "/webhooks/email/events",
                            content=raw,
                            headers={"content-type": "application/json"},
                        )
                    self.assertEqual(r.status_code, 503, f"{bad_val!r}: {r.text}")
                    self.assertFalse(opened.called)
                    self.assertFalse(record.called)

    def test_f3_non_utf8_and_deep_json_still_enforce_signature_and_latch(self):
        payloads = (
            ("non_utf8", b'{"provider_ref":"SES-fake-4d-001","event":"\xff"}'),
            ("deep_json", b"[" * 50000 + b"]" * 50000),
        )
        for label, raw in payloads:
            with self.subTest(payload=label):
                with _clean_webhook_env(SPINE_EMAIL_WEBHOOK_SECRET=EMAIL_SECRET):
                    r_unsigned = self.client.post(
                        "/webhooks/email/events",
                        content=raw,
                        headers={"content-type": "application/json"},
                    )
                    r_signed = self.client.post(
                        "/webhooks/email/events",
                        content=raw,
                        headers={
                            "content-type": "application/json",
                            "X-Libration-Signature": _hmac_sha256_header(EMAIL_SECRET, raw),
                        },
                    )
                self.assertEqual(r_unsigned.status_code, 403, f"{label}: {r_unsigned.text}")
                expected_parsed = (400, 422) if label == "deep_json" else (400,)
                self.assertIn(r_signed.status_code, expected_parsed, f"{label}: {r_signed.text}")

                with _clean_webhook_env(SPINE_WEBHOOK_REQUIRE_SIGNATURE="1"):
                    r_misconf = self.client.post(
                        "/webhooks/email/events",
                        content=raw,
                        headers={"content-type": "application/json"},
                    )
                self.assertEqual(r_misconf.status_code, 503, f"{label}: {r_misconf.text}")

                with _clean_webhook_env():
                    r_sandbox = self.client.post(
                        "/webhooks/email/events",
                        content=raw,
                        headers={"content-type": "application/json"},
                    )
                self.assertIn(r_sandbox.status_code, expected_parsed, f"{label}: {r_sandbox.text}")


class TwilioFormVerifierUnitTests(unittest.TestCase):
    def test_twilio_form_encoded_verification_and_tamper_resistance(self):
        from packages.spine.api import webhook_auth

        url = "https://campus.example.edu/webhooks/sms/inbound"
        params = [("To", "+12015550199"), ("From", FICTIONAL_PHONE), ("Body", "STOP")]
        body = urlencode(params).encode("utf-8")
        sig = _twilio_form_sig(SMS_SECRET, url, params)

        self.assertTrue(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET.encode("utf-8"),
                url,
                body,
                sig,
                content_type="application/x-www-form-urlencoded; charset=utf-8",
            )
        )
        # Tampered field value
        tampered_body = urlencode(
            [("To", "+12015550199"), ("From", FICTIONAL_PHONE), ("Body", "START")]
        ).encode("utf-8")
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET.encode("utf-8"),
                url,
                tampered_body,
                sig,
                content_type="application/x-www-form-urlencoded",
            )
        )
        # Wrong URL
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET.encode("utf-8"),
                "https://campus.example.edu/webhooks/sms/other",
                body,
                sig,
                content_type="application/x-www-form-urlencoded",
            )
        )
        # Non-UTF-8 body refused cleanly (no 500)
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET.encode("utf-8"),
                url,
                b"From=%2B12015550140&Body=\xff",
                sig,
                content_type="application/x-www-form-urlencoded",
            )
        )
        # Non-ASCII signature header refused cleanly (no TypeError)
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET.encode("utf-8"),
                url,
                body,
                "sig-\u00e9",
                content_type="application/x-www-form-urlencoded",
            )
        )


class SideKickR1FindingsRegressionTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(api.app, raise_server_exceptions=False)

    def test_r1_p1_1_no_module_singleton_http_exception_retains_traceback_or_secret(self):
        from packages.spine.api import webhook_auth

        bad_json = b'{"from_number":"+12015550140","body":"BROKEN-PII-PAYLOAD'
        with _clean_webhook_env(SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET):
            r403 = self.client.post(
                "/webhooks/sms/inbound",
                content=bad_json,
                headers={
                    "content-type": "application/json",
                    "X-Libration-Signature": "sha256=" + "0" * 64,
                },
            )
        self.assertEqual(r403.status_code, 403, r403.text)

        with _clean_webhook_env(SPINE_WEBHOOK_REQUIRE_SIGNATURE="1"):
            r503 = self.client.post(
                "/webhooks/sms/inbound",
                content=bad_json,
                headers={"content-type": "application/json"},
            )
        self.assertEqual(r503.status_code, 503, r503.text)

        singleton_exceptions = [
            name
            for name, val in vars(webhook_auth).items()
            if isinstance(val, BaseException)
        ]
        self.assertEqual(
            singleton_exceptions,
            [],
            f"module-level exception singletons retain tracebacks/secrets: {singleton_exceptions}",
        )

    def test_r1_p1_2_sms_webhook_url_blank_invisible_or_malformed_fails_closed_503(self):
        raw = json.dumps({"from_number": FICTIONAL_PHONE, "body": "INFO"}).encode("utf-8")
        full_url, sig = _twilio_json_url_and_sig(
            SMS_SECRET, "http://testserver/webhooks/sms/inbound", raw
        )
        path_with_query = full_url.removeprefix("http://testserver")

        bad_urls = (
            "",
            "   ",
            "\t\n",
            "\u200b",
            "/webhooks/sms/inbound",
            "campus.example.edu/webhooks/sms/inbound",
            "ftp://campus.example.edu/webhooks/sms/inbound",
            "https:///webhooks/sms/inbound",
            "https://:443/webhooks/sms/inbound",
        )
        for bad_url in bad_urls:
            with self.subTest(sms_url=repr(bad_url)):
                with _clean_webhook_env(
                    SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET,
                    SPINE_SMS_WEBHOOK_URL=bad_url,
                ):
                    with mock.patch.object(api, "_conn") as opened:
                        r = self.client.post(
                            path_with_query,
                            content=raw,
                            headers={
                                "content-type": "application/json",
                                "X-Twilio-Signature": sig,
                            },
                        )
                    self.assertEqual(r.status_code, 503, f"{bad_url!r}: {r.text}")
                    self.assertFalse(opened.called)

    def test_r1_p1_3_form_content_type_and_duplicate_content_type_refused_403(self):
        from packages.spine.api import webhook_auth

        url = "http://testserver/webhooks/sms/inbound"
        json_body = b'{"from_number":"+12015550140","body":"STOP"}'
        forged_body = b'{"from_number":"+12015550140","body":"ST=OP"}'
        # Side-Kick R1 exact forged signature computed over forged_body with '=' stripped by parse_qsl
        forged_form_sig = base64.b64encode(
            hmac.new(
                SMS_SECRET.encode("utf-8"),
                (url + json_body.decode("utf-8")).encode("utf-8"),
                hashlib.sha1,
            ).digest()
        ).decode("ascii")

        valid_form_params = [("From", FICTIONAL_PHONE), ("Body", "STOP")]
        valid_form_body = urlencode(valid_form_params).encode("utf-8")
        valid_form_sig = _twilio_form_sig(SMS_SECRET, url, valid_form_params)

        valid_json_url, valid_json_sig = _twilio_json_url_and_sig(
            SMS_SECRET, url, json_body
        )
        valid_json_path = valid_json_url.removeprefix("http://testserver")

        with _clean_webhook_env(SPINE_SMS_WEBHOOK_SECRET=SMS_SECRET):
            # 1. Forged parse_qsl signature on JSON body sent as x-www-form-urlencoded -> 403 (never 400)
            r_forged = self.client.post(
                "/webhooks/sms/inbound",
                content=json_body,
                headers={
                    "content-type": "application/x-www-form-urlencoded",
                    "X-Twilio-Signature": forged_form_sig,
                },
            )
            self.assertEqual(r_forged.status_code, 403, r_forged.text)

            # 2. Form-encoded payload without bodySHA256 on JSON-only route -> 403 (never 400)
            r_form_only = self.client.post(
                "/webhooks/sms/inbound",
                content=valid_form_body,
                headers={
                    "content-type": "application/x-www-form-urlencoded",
                    "X-Twilio-Signature": valid_form_sig,
                },
            )
            self.assertEqual(r_form_only.status_code, 403, r_form_only.text)

            # 3. Duplicate Content-Type headers with valid JSON Twilio sig -> 403
            r_dup_ct = self.client.post(
                valid_json_path,
                content=json_body,
                headers=[
                    ("content-type", "application/json"),
                    ("content-type", "application/x-www-form-urlencoded"),
                    ("X-Twilio-Signature", valid_json_sig),
                ],
            )
            self.assertEqual(r_dup_ct.status_code, 403, r_dup_ct.text)

            r_dup_json_ct = self.client.post(
                valid_json_path,
                content=json_body,
                headers=[
                    ("content-type", "application/json"),
                    ("content-type", "application/json"),
                    ("X-Twilio-Signature", valid_json_sig),
                ],
            )
            self.assertEqual(r_dup_json_ct.status_code, 403, r_dup_json_ct.text)

        # 4. Form helper itself uses strict_parsing and rejects non-form JSON bodies
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET.encode("utf-8"),
                url,
                json_body,
                forged_form_sig,
                content_type="application/x-www-form-urlencoded",
            )
        )
        self.assertFalse(
            webhook_auth.verify_twilio_signature(
                SMS_SECRET.encode("utf-8"),
                url,
                forged_body,
                forged_form_sig,
                content_type="application/x-www-form-urlencoded",
                allow_form=False,
            )
        )

    def test_r1_p2_4_email_events_docstring_is_truthful(self):
        doc = api.email_events.__doc__ or ""
        self.assertNotIn("UNAUTHENTICATED IN THE SANDBOX", doc)
        self.assertIn("SPINE_EMAIL_WEBHOOK_SECRET", doc)


if __name__ == "__main__":
    unittest.main()
